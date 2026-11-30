"""
09_prompt_ablation.py
=====================
Prompt 消融实验: 用变体 2 (PROMPT_MEDIUM) 和变体 3 (PROMPT_LOOSE) 重跑
全题集主对比, 与变体 1 (PROMPT_STRICT, 04_run_comparison.py 跑的主实验) 横向对比。

【消融语义】
只控一个变量: 三系统的 prompt_template。其他设置 (检索策略、模型、temperature、
ASSUMED_CURRENT_DATE 等) 全部与 04_run_comparison.py 一致。

SystemC 用 SystemC_CA_ForecastRAG (带路由), 与主对比口径一致, 避免消融表
偏离主表口径。

【输出】
每个变体输出独立的 json, 与 04_run_comparison.py 同 schema, 可直接喂给
08_strict_eval_v3.py 重评严格指标。

文件名: prompt_ablation_{variant}_{ts}.json

【用法】
  export DEEPSEEK_API_KEY="..."
  python 09_prompt_ablation.py                  # 默认跑 medium + loose
  python 09_prompt_ablation.py --variant medium # 只跑 medium
  python 09_prompt_ablation.py --variant loose  # 只跑 loose
  python 09_prompt_ablation.py --cat A --n 5    # 调试: A 类前 5 题
  python 09_prompt_ablation.py --resume         # 续跑 (需配 --out)
"""
import os
import sys
import json
import time
import argparse
import importlib
from datetime import datetime

from config import RESULTS_DIR, LLM_API_KEY, TOP_K, CHROMA_DIR
from eval_guard import generation_failure
from run_meta import git_commit, config_fingerprint
from test_queries import get_queries
from query_metadata import carry_meta, validate_resume

os.makedirs(RESULTS_DIR, exist_ok=True)

sys_mod = importlib.import_module("03_systems")


# ============== Prompt 消融变体 ==============
# 与 03_systems.PROMPT_STRICT 同 schema (system / user 双键)。
# 占位符同样是 {assumed_date} (system), {context_or_empty} 与 {query} (user)。
# 三段式结构 (规则前导 / context / query) 全部保留, 只缩减"规则"部分的强度,
# 保证消融语义"只控数据使用强度"这一变量。

PROMPT_MEDIUM = {
    "system": """今天是 {assumed_date}。

你是一位专业的旅游推荐助手。请回答用户的旅游问题。

【数据使用规则】
1. 若上下文中有相关数据，可以引用以增强建议的可信度。
2. 若没有数据支撑，请基于常识回答，避免编造具体数字。

【回答规则】
3. 给出实用建议
4. 回答控制在 400 字左右""",
    "user": """{context_or_empty}

【用户问题】{query}""",
}

PROMPT_LOOSE = {
    "system": """今天是 {assumed_date}。

你是一位旅游推荐助手。请基于提供的资料（如有）回答用户问题，给出实用建议，回答控制在 400 字左右。""",
    "user": """{context_or_empty}

【用户问题】{query}""",
}

VARIANTS = {
    "medium": PROMPT_MEDIUM,
    "loose": PROMPT_LOOSE,
}


def make_systems(prompt_template):
    """构造三系统并把 prompt_template 注入到每个实例。
    SystemC 用带路由版, 与主对比口径一致。"""
    systems = [
        sys_mod.SystemA_PureLLM(),
        sys_mod.SystemB_StaticRAG(),
        sys_mod.SystemC_CA_ForecastRAG(),
    ]
    for s in systems:
        s.prompt_template = prompt_template
    return systems


def collect_failures(results, system_names):
    """按题序、系统顺序列出生成失败。"""
    failed = []
    for row in results:
        for name in system_names:
            reason = generation_failure((row.get("answers") or {}).get(name))
            if reason is not None:
                failed.append([row["id"], name, reason])
    return failed


def run_one_variant(queries, variant_name, prompt_template, save_path, resume=False,
                    run_id=None):
    """跑一个 prompt 变体。逻辑与 04_run_comparison.run_experiments 一致, 仅多一个 variant 标记"""
    print(f"\n{'='*60}\n变体: {variant_name}  →  {save_path}\n{'='*60}")
    if os.path.exists(save_path) and not resume:
        raise FileExistsError(f"目标已存在，须使用 --resume: {save_path}")
    system_names = ["SystemA_PureLLM", "SystemB_StaticRAG", "SystemC_CA_ForecastRAG"]
    run_meta = {
        "run_id": run_id,
        "git_commit": git_commit(),
        "systems": system_names,
        "temperature": 0.3,
        "top_k": TOP_K,
        "prompt_variant": variant_name,
        "chroma_dir": CHROMA_DIR,
        "n_queries_planned": len(queries),
        "started_at": datetime.now().isoformat(),
        "finished_at": None,
        "n_gen_failed": 0,
        "failed": [],
        "n_retry_rounds": 0,
        "retry_history": [],
        "config_fingerprint": config_fingerprint(
            system_names, variant_name, 0.3, TOP_K, run_id, [q["id"] for q in queries]),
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
        for key in ("started_at", "n_retry_rounds", "retry_history"):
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

    systems = make_systems(prompt_template)
    rows_by_id = {r["id"]: r for r in results}
    completed_ids = set(rows_by_id) - failed_ids
    n = len(queries)
    todo = [q for q in queries if q["id"] not in completed_ids]
    print(f"待跑: {len(todo)} / {n} 题\n")

    def save_checkpoint(finished=False):
        ordered_results = [rows_by_id[q["id"]] for q in queries if q["id"] in rows_by_id]
        run_meta["failed"] = collect_failures(ordered_results, system_names)
        run_meta["n_gen_failed"] = len(run_meta["failed"])
        if finished:
            run_meta["finished_at"] = datetime.now().isoformat()
        payload = {
            "timestamp": datetime.now().isoformat(),
            "model": sys_mod.LLM_MODEL,
            "variant": variant_name,
            "n_queries": len(ordered_results),
            "results": ordered_results,
            "run_meta": run_meta,
        }
        with open(save_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        return payload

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
            try:
                out = sys_inst.answer(q["query"], city=q["city"])
                reason = generation_failure(out)
                if reason is not None:
                    row["answers"][sys_inst.name] = out
                    print(f"  [{sys_inst.name}] 失败: {reason}")
                    continue
                row["answers"][sys_inst.name] = {
                    "response": out["response"],
                    "retrieved_doc_ids": [d["id"] for d in out["retrieved_docs"]],
                    "retrieved_types": [d["metadata"].get("type") for d in out["retrieved_docs"]],
                }
                preview = out["response"][:80].replace("\n", " ")
                print(f"  [{sys_inst.name[:25]:<25}] {preview}...")
                time.sleep(0.3)
            except Exception as e:
                print(f"  [{sys_inst.name}] 失败: {e}")
                row["answers"][sys_inst.name] = {"error": str(e)}

        rows_by_id[q["id"]] = row

        if (i + 1) % 5 == 0 or (i + 1) == len(todo):
            save_checkpoint()
            print(f"  [checkpoint] 已保存 {len(rows_by_id)} 题")
        print()

    payload = save_checkpoint(finished=True)
    print(f"\n变体 {variant_name} 完成, 共 {len(rows_by_id)} 题, 结果: {save_path}\n")
    if run_meta["n_gen_failed"] > 0:
        print("生成失败清单:", json.dumps(run_meta["failed"], ensure_ascii=False))
    return payload


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--variant", type=str, default="all",
                        choices=["medium", "loose", "all"],
                        help="跑哪个变体. all 表示依次跑 medium 和 loose")
    parser.add_argument("--cat", type=str, default=None,
                        help="只跑指定类别, 逗号分隔, 如 A,B,C")
    parser.add_argument("--n", type=int, default=None, help="最多跑多少题")
    parser.add_argument("--resume", action="store_true",
                        help="断点续跑 (配合 --out 或 --out-dir)")
    output_group = parser.add_mutually_exclusive_group()
    output_group.add_argument("--out", type=str, default=None,
                        help="输出文件名 (仅当 variant 为单一变体时生效, 不指定则按时间戳自动命名)")
    output_group.add_argument("--out-dir", type=str, default=None,
                              help="输出目录，须同时指定 --run-id")
    parser.add_argument("--run-id", type=int, default=None)
    args = parser.parse_args()
    if args.out_dir is not None and args.run_id is None:
        parser.error("--out-dir 必须同时指定 --run-id")

    if LLM_API_KEY.startswith("在这里") or not LLM_API_KEY:
        print("错误: 还没配置 API key. 请设置 DEEPSEEK_API_KEY 环境变量")
        sys.exit(1)

    cats = args.cat.split(",") if args.cat else None
    queries = get_queries(categories=cats, n_max=args.n)
    print(f"准备跑 {len(queries)} 题")

    variants_to_run = ["medium", "loose"] if args.variant == "all" else [args.variant]
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")

    if args.out_dir is not None:
        os.makedirs(args.out_dir, exist_ok=True)
    save_paths = {}
    for vname in variants_to_run:
        if args.out_dir is not None:
            save_path = os.path.join(
                args.out_dir, f"prompt_ablation_{vname}_run{args.run_id}.json")
        elif args.out and len(variants_to_run) == 1:
            save_path = os.path.join(RESULTS_DIR, args.out)
        else:
            save_path = os.path.join(
                RESULTS_DIR,
                f"prompt_ablation_{vname}_{ts}.json"
            )
        if os.path.exists(save_path) and not args.resume:
            raise FileExistsError(f"目标已存在，须使用 --resume: {save_path}")
        save_paths[vname] = save_path

    any_failed = False
    for vname in variants_to_run:
        payload = run_one_variant(
            queries, vname, VARIANTS[vname], save_paths[vname],
            resume=args.resume, run_id=args.run_id)
        any_failed = any_failed or payload["run_meta"]["n_gen_failed"] > 0

    print("=" * 60)
    print("全部变体跑完")
    print("=" * 60)
    if any_failed:
        sys.exit(2)
