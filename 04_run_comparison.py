"""
04_run_comparison.py
=====================
跑四系统对比实验, 支持:
- 从 test_queries.py 读取正式问题集
- 按类别筛选 (--cat A,B,C)
- 限制题数 (--n 10) 用于调试
- 断点续跑 (--resume) 避免中途失败重跑全部

【v5 改动】
- 主对比的 SystemC 改为 SystemC_CA_ForecastRAG (带路由), 与 PROJECT_STATE
  第三节"论文里 SystemC 默认带路由"的口径一致。
  无路由版 SystemC_ForecastRAG 仅在 06_ablation_b_class.py 中作为路由消融对照出现。
- prompt 已在 03_systems.py 中统一为 PROMPT_STRICT (变体 1)。

需要 API key:
  export DEEPSEEK_API_KEY="sk-..."
"""
import os
import sys
import json
import time
import argparse
import importlib
from datetime import datetime
from pathlib import Path

from config import RESULTS_DIR, LLM_API_KEY, TOP_K, CHROMA_DIR, FORECAST_PATH, DOCS_PATH
from eval_guard import generation_failure
from query_rewriter import CACHE_PATH
from run_meta import git_commit, file_sha256, config_fingerprint
from test_queries import get_queries
from query_metadata import carry_meta, validate_resume

os.makedirs(RESULTS_DIR, exist_ok=True)

sys_mod = importlib.import_module("03_systems")
SYSTEM_NAMES = [
    "SystemA_PureLLM", "SystemB_StaticRAG", "SystemBplus_AdvancedRAG",
    "SystemC_CA_ForecastRAG",
]


def selected_systems(systems):
    """校验正式名并按 A/B/B+/C_CA 排序；默认保持四系统。"""
    if systems is None:
        return list(SYSTEM_NAMES)
    names = systems.split(",") if isinstance(systems, str) else list(systems)
    if not names or any(n not in SYSTEM_NAMES for n in names):
        raise ValueError(f"--systems 须为正式系统名的逗号列表: {names!r}")
    return [n for n in SYSTEM_NAMES if n in names]


def collect_data_inputs():
    """绑定实际输入；污染预测只能使用同源的独立向量库。"""
    forecast_path, docs_path, chroma_dir = [
        Path(p).resolve() for p in (FORECAST_PATH, DOCS_PATH, CHROMA_DIR)]
    with forecast_path.open(encoding="utf-8") as f:
        noise = json.load(f).get("noise")
    forecast_sha256 = file_sha256(forecast_path)
    meta_path = chroma_dir / "build_meta.json"
    build_meta = None
    if meta_path.exists():
        with meta_path.open(encoding="utf-8") as f:
            build_meta = json.load(f)
    if noise:
        if chroma_dir == Path("./data/chroma_db").resolve():
            raise ValueError("噪声预测禁止使用默认 chroma 目录")
        if not build_meta or build_meta.get("forecast_sha256") != forecast_sha256:
            raise ValueError("噪声预测与 chroma build_meta.forecast_sha256 不一致")
    return {
        "forecast_path": str(forecast_path), "docs_path": str(docs_path),
        "chroma_dir": str(chroma_dir), "forecast_sha256": forecast_sha256,
        "docs_sha256": file_sha256(docs_path), "noise": noise,
        "chroma_build_meta": build_meta,
    }


def collect_failures(results, system_names):
    """按题序、系统顺序列出生成失败，缺失系统也必须重跑。"""
    failed = []
    for row in results:
        for name in system_names:
            reason = generation_failure((row.get("answers") or {}).get(name))
            if reason is not None:
                failed.append([row["id"], name, reason])
    return failed


def run_experiments(queries, save_path, resume=False, run_id=None, systems=None):
    """跑实验, 支持断点续跑。"""
    if os.path.exists(save_path) and not resume:
        raise FileExistsError(f"目标已存在，须使用 --resume: {save_path}")
    system_names = selected_systems(systems)
    has_bplus = "SystemBplus_AdvancedRAG" in system_names
    data_inputs = collect_data_inputs()
    extra = ({"forecast_sha256": data_inputs["forecast_sha256"],
              "noise": data_inputs["noise"]} if data_inputs["noise"] else None)
    run_meta = {
        "run_id": run_id,
        "git_commit": git_commit(),
        "systems": system_names,
        "temperature": 0.3,
        "top_k": TOP_K,
        "prompt_variant": "strict",
        "rewrite_cache_sha256_start": file_sha256(CACHE_PATH) if has_bplus else None,
        "rewrite_cache_sha256_end": None,
        "rewrite_cache_misses": 0 if has_bplus else None,
        "bplus_selector_info": None,
        "chroma_dir": CHROMA_DIR,
        "data_inputs": data_inputs,
        "n_queries_planned": len(queries),
        "started_at": datetime.now().isoformat(),
        "finished_at": None,
        "n_gen_failed": 0,
        "failed": [],
        "n_retry_rounds": 0,
        "retry_history": [],
        "config_fingerprint": config_fingerprint(
            system_names, "strict", 0.3, TOP_K, run_id, [q["id"] for q in queries],
            extra=extra),
    }
    results = []
    failed_ids = set()
    if resume and os.path.exists(save_path):
        with open(save_path, "r", encoding="utf-8") as f:
            old = json.load(f)
        old_meta = old.get("run_meta", {})
        if old_meta.get("config_fingerprint") != run_meta["config_fingerprint"]:
            raise ValueError(f"resume 配置指纹不一致: {save_path}")
        results = old.get("results", [])
        validate_resume(results, queries)
        for key in ("started_at", "rewrite_cache_sha256_start", "rewrite_cache_misses",
                    "n_retry_rounds", "retry_history"):
            run_meta[key] = old_meta[key]
        failed = collect_failures(results, system_names)
        failed_ids = {item[0] for item in failed}
        if failed_ids:
            run_meta["n_retry_rounds"] += 1
            run_meta["retry_history"].append({
                "attempt": run_meta["n_retry_rounds"],
                "failed": failed,
                "replaced_rows": [r for r in results if r["id"] in failed_ids],
            })
        print(f"[resume] 已有 {len(results)} 题，其中 {len(failed_ids)} 题整行重跑")

    print("初始化系统...")
    systems = [getattr(sys_mod, name)() for name in system_names]
    bplus = systems[system_names.index("SystemBplus_AdvancedRAG")] if has_bplus else None
    run_meta["bplus_selector_info"] = bplus.selector_info if has_bplus else None
    previous_misses = run_meta["rewrite_cache_misses"]
    initial_misses = bplus.rewriter.stats["miss"] if has_bplus else None
    rows_by_id = {r["id"]: r for r in results}
    completed_ids = set(rows_by_id) - failed_ids
    n = len(queries)
    todo = [q for q in queries if q["id"] not in completed_ids]
    print(f"待跑: {len(todo)} / {n} 题\n")

    def save_checkpoint(finished=False):
        # 替换整行而非修改旧行，确保 retry_history 中的原行完整保留。
        ordered_results = [rows_by_id[q["id"]] for q in queries if q["id"] in rows_by_id]
        run_meta["failed"] = collect_failures(ordered_results, system_names)
        run_meta["n_gen_failed"] = len(run_meta["failed"])
        run_meta["rewrite_cache_misses"] = (
            previous_misses + bplus.rewriter.stats["miss"] - initial_misses
            if has_bplus else None)
        if finished:
            run_meta["finished_at"] = datetime.now().isoformat()
            run_meta["rewrite_cache_sha256_end"] = file_sha256(CACHE_PATH) if has_bplus else None
        payload = {
            "timestamp": datetime.now().isoformat(),
            "model": sys_mod.LLM_MODEL,
            "n_queries": len(ordered_results),
            "results": ordered_results,
            "run_meta": run_meta,
        }
        with open(save_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        return payload

    # 在首次重试前落盘审计记录；零待跑题也会完成最终写盘。
    save_checkpoint()
    for i, q in enumerate(todo):
        print(f"[{i+1}/{len(todo)}] {q['id']} ({q['category']}/{q['type']}): {q['query'][:50]}...")

        row = {
            "id": q["id"],
            "category": q["category"],
            "type": q["type"],
            "city": q["city"],
            "query": q["query"],
            "rationale": q.get("rationale", ""),
            **carry_meta(q),
            "answers": {},
        }

        for sys_inst in systems:
            misses_before = bplus.rewriter.stats["miss"] if has_bplus else None
            try:
                out = sys_inst.answer(q["query"], city=q["city"])
            except Exception as e:
                print(f"  [{sys_inst.name}] 失败: {e}")
                row["answers"][sys_inst.name] = {"error": str(e)}
                continue

            reason = generation_failure(out)
            if reason is not None:
                # 保留原回答的失败类型，不把非字符串或空白回答误记为成功。
                row["answers"][sys_inst.name] = out
                print(f"  [{sys_inst.name}] 失败: {reason}")
                continue

            # 硬断言置于生成异常捕获之外，违反检索约束必须立即终止。
            docs = out["retrieved_docs"]
            doc_ids = [d["id"] for d in docs]
            if sys_inst.name in ("SystemB_StaticRAG", "SystemBplus_AdvancedRAG"):
                if len(docs) != TOP_K or len(set(doc_ids)) != len(doc_ids):
                    raise RuntimeError(f"{q['id']} {sys_inst.name}: 检索须为 {TOP_K} 条且 id 不重复")
            if sys_inst is bplus:
                if bplus.selector_info.get("degraded") is not False:
                    raise RuntimeError(f"{q['id']} B+ selector 已降级")
                if bplus.rewriter.stats["miss"] != misses_before:
                    raise RuntimeError(f"{q['id']} B+ 改写缓存发生 miss")
            row["answers"][sys_inst.name] = {
                "response": out["response"],
                "retrieved_doc_ids": doc_ids,
                "retrieved_types": [d["metadata"].get("type") for d in docs],
            }
            if sys_inst is bplus:
                row["answers"][sys_inst.name]["retrieval_meta"] = json.loads(
                    json.dumps(out["retrieval_meta"], ensure_ascii=False))
            preview = out["response"][:80].replace("\n", " ")
            print(f"  [{sys_inst.name[:25]:<25}] {preview}...")
            time.sleep(0.3)

        rows_by_id[q["id"]] = row

        # 每5题保存一次checkpoint
        if (i + 1) % 5 == 0 or (i + 1) == len(todo):
            save_checkpoint()
            print(f"  [checkpoint] 已保存 {len(rows_by_id)} 题")
        print()

    payload = save_checkpoint(finished=True)
    print(f"\n全部完成, 共 {len(rows_by_id)} 题, 结果: {save_path}")
    if run_meta["n_gen_failed"] > 0:
        print("生成失败清单:", json.dumps(run_meta["failed"], ensure_ascii=False))
        sys.exit(2)
    return payload


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cat", type=str, default=None,
                        help="只跑指定类别, 逗号分隔, 如 A,B,C")
    parser.add_argument("--n", type=int, default=None,
                        help="最多跑多少题, 用于调试")
    parser.add_argument("--resume", action="store_true",
                        help="断点续跑")
    output_group = parser.add_mutually_exclusive_group()
    output_group.add_argument("--out", type=str, default=None,
                        help="输出文件名")
    output_group.add_argument("--out-dir", type=str, default=None,
                              help="输出目录，须同时指定 --run-id")
    parser.add_argument("--run-id", type=int, default=None)
    parser.add_argument("--systems", default=None, help="正式系统名，逗号分隔；默认四系统")
    args = parser.parse_args()
    try:
        system_names = selected_systems(args.systems)
    except ValueError as exc:
        parser.error(str(exc))
    if args.out_dir is not None and args.run_id is None:
        parser.error("--out-dir 必须同时指定 --run-id")

    if LLM_API_KEY.startswith("在这里") or not LLM_API_KEY:
        print("错误: 还没配置 API key. 请设置 DEEPSEEK_API_KEY 环境变量")
        sys.exit(1)

    cats = args.cat.split(",") if args.cat else None
    queries = get_queries(categories=cats, n_max=args.n)
    print(f"准备跑 {len(queries)} 题")

    if args.out_dir is not None:
        os.makedirs(args.out_dir, exist_ok=True)
        save_path = os.path.join(args.out_dir, f"comparison_run{args.run_id}.json")
    elif args.out:
        save_path = os.path.join(RESULTS_DIR, args.out)
    else:
        save_path = os.path.join(
            RESULTS_DIR,
            f"comparison_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )

    run_experiments(queries, save_path, resume=args.resume, run_id=args.run_id,
                    systems=system_names)
