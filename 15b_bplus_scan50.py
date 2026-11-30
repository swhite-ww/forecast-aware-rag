"""
15b_bplus_scan50.py
====================
Advanced-RAG baseline (SystemBplus) 的正式题集全量验收。题数取当前输入。
独立文件, 不改动 15 号。

Part 1 (默认, 缓存未命中时调用改写 API): 检索层全量扫描
  - 逐题比对 SystemB vs SystemBplus 的检索文档集
  - 条数一致性硬断言(全题集)
  - Jaccard 分类汇总
  - 多城市 query 的实体覆盖率(复用 R4/R5 retrieved_target_coverage 的定义:
    检测到的目标城市中, 有多少个至少命中 1 条文档)
  ⚠️ R8 时 KB 仅 12 条, 那批数字是原型期观察, 不作对照基准。
     R10 起 KB 为 150 条 (static_kb_v2), 汇总段新增"集合全同题数"总计, 输出 json 带 kb_meta。

Part 2 (--live, 每题一次 LLM 调用): B+ 全量生成 smoke
  - 验证 D/E/F 各类不崩、无格式回归
  - 输出 json 与 04_run_comparison.py 的 schema 一致, 下游 05/08 号脚本可直接读

用法:
  python 15b_bplus_scan50.py --out-dir DIR  # 检索层扫描
  python 15b_bplus_scan50.py --out-dir DIR --live  # 追加生成（R13 不使用）
"""
import os
import json
import time
import argparse
import importlib
from collections import defaultdict
from datetime import datetime

from config import RESULTS_DIR
from query_metadata import carry_meta, queryset_sha256, file_sha256
from test_queries import get_queries

sys_mod = importlib.import_module("03_systems")
os.makedirs(RESULTS_DIR, exist_ok=True)


def _coverage(doc_ids, cities, id2city):
    """检测到的城市中有多少个至少命中 1 条文档。"""
    if not cities:
        return None
    hit = {id2city.get(d) for d in doc_ids}
    return sum(1 for c in cities if c in hit) / len(cities)


def _checked_model_name(raw, expected):
    # HF 离线缓存会把模型名写成 snapshots 路径，仍须核对仓库标识。
    normalized = str(raw).replace("\\", "/")
    cache_repo = "models--" + expected.replace("/", "--")
    if normalized != expected and cache_repo not in normalized.split("/"):
        raise RuntimeError(f"实际模型不符: {raw!r}，要求 {expected}")
    return {"name": expected, "loaded_from": normalized}


def assert_models(b, bp):
    from sentence_transformers import SentenceTransformer
    from rerank_wrapper import CrossEncoderSelector

    info = {}
    for label, system in (("B", b), ("B+", bp)):
        if not isinstance(system.embedder, SentenceTransformer):
            raise RuntimeError(f"{label} embedder 不是 SentenceTransformer")
        raw = system.embedder._first_module().auto_model.config._name_or_path
        info[label] = {"class": type(system.embedder).__name__,
                       **_checked_model_name(raw, "BAAI/bge-small-zh-v1.5")}
    selector = bp.selector
    if (not isinstance(selector, CrossEncoderSelector)
            or selector.strategy != "cross_encoder"
            or selector.model_name != "BAAI/bge-reranker-v2-m3"
            or bp.selector_info.get("strategy") != "cross_encoder"
            or bp.selector_info.get("rerank_model") != "BAAI/bge-reranker-v2-m3"):
        raise RuntimeError(f"B+ selector 不满足正式模型要求: {bp.selector_info}")
    raw = selector.model.model.config._name_or_path
    info["selector"] = {"class": type(selector).__name__, "strategy": selector.strategy,
                        **_checked_model_name(raw, "BAAI/bge-reranker-v2-m3")}
    return info


def scan_retrieval(b, bp, queries, out_dir=RESULTS_DIR):
    models = assert_models(b, bp)
    cache_before = file_sha256(bp.rewriter.cache_path)
    print("=" * 70)
    print("Part 1 · 检索层全量扫描 (缓存缺失会调用改写 API)")
    print("=" * 70)

    # doc_id -> city 映射, 直接从 collection 拿, 不假设命名规则
    raw = b.collection.get(include=["metadatas"])
    id2city = {i: m.get("city") for i, m in zip(raw["ids"], raw["metadatas"])}
    n_kb = b.collection.count()
    kb_meta = dict(b.collection.metadata or {})   # 02 写入的 build meta (R10 起有; 旧库为空)
    print(f"KB 条数 = {n_kb}  kb_meta = {kb_meta}")

    rows, n_fail = [], 0
    for q in queries:
        b_docs = b.retrieve(q["query"], city_filter=q.get("city"))
        bp_docs, meta = bp._retrieve_advanced(q["query"], city=q.get("city"))
        b_ids = [d["id"] for d in b_docs]
        bp_ids = [d["id"] for d in bp_docs]

        ok = (len(b_ids) == len(bp_ids)) and (len(set(bp_ids)) == len(bp_ids))
        if not ok:
            n_fail += 1
            print(f"  ✗ FAIL [{q['id']}] B={len(b_ids)} B+={len(bp_ids)} dup={len(bp_ids)-len(set(bp_ids))}")

        cities = b._detect_cities(q["query"]) if not q.get("city") else []
        multi = len(cities) >= 2
        inter, union = len(set(b_ids) & set(bp_ids)), len(set(b_ids) | set(bp_ids))

        rows.append({
            "id": q["id"], "category": q["category"], "city": q.get("city"),
            "type": q["type"], "query": q["query"],
            **carry_meta(q),
            "rewritten_queries": meta["rewritten_queries"],
            "n_docs": len(b_ids),
            "b_ids": b_ids, "bp_ids": bp_ids,
            "jaccard": inter / union if union else 1.0,
            "same_order": b_ids == bp_ids,
            "n_candidates_union": meta["n_candidates_union"],
            "detected_cities": cities,
            "b_coverage": _coverage(b_ids, cities, id2city) if multi else None,
            "bp_coverage": _coverage(bp_ids, cities, id2city) if multi else None,
        })

    # ---- 分类汇总 ----
    by_cat = defaultdict(list)
    for r in rows:
        by_cat[r["category"]].append(r)

    print(f"\n条数/去重断言: {len(rows)-n_fail}/{len(rows)} PASS"
          f"{'  ← 有 FAIL, 停下排查' if n_fail else ''}")

    # ---- 总计: B+ 与 B 的差异题数 (R8 时 12 条 KB 下带 city 题全部数学等价) ----
    with_city = [r for r in rows if r["city"]]
    no_city = [r for r in rows if not r["city"]]
    n_same = sum(1 for r in rows if r["jaccard"] == 1.0)
    n_same_wc = sum(1 for r in with_city if r["jaccard"] == 1.0)
    n_same_nc = sum(1 for r in no_city if r["jaccard"] == 1.0)
    n_same_order = sum(1 for r in rows if r["same_order"])
    jac_all = sum(r["jaccard"] for r in rows) / len(rows)
    summary = {
        "n_kb": n_kb, "n_queries": len(rows), "n_fail": n_fail,
        "n_set_equal": n_same, "n_set_equal_with_city": n_same_wc,
        "n_with_city": len(with_city), "n_set_equal_no_city": n_same_nc,
        "n_no_city": len(no_city), "n_order_equal": n_same_order,
        "jaccard_mean": jac_all,
    }
    print(f"\n总计 (KB {n_kb} 条): 集合全同 {n_same}/{len(rows)} 题"
          f" (带 city {n_same_wc}/{len(with_city)}, city=null {n_same_nc}/{len(no_city)});"
          f" 顺序也全同 {n_same_order}/{len(rows)}; 整体 Jaccard 均值 {jac_all:.3f}")
    print(f"  → B+ 与 B 检索集合有差异的题: {len(rows) - n_same}/{len(rows)}")
    print("\n分类 Jaccard(B, B+):")
    print(f"  {'类':<4}{'n':>4}{'均值':>9}{'最小':>9}{'集合全同占比':>14}")
    for cat in sorted(by_cat):
        js = [r["jaccard"] for r in by_cat[cat]]
        same = sum(1 for j in js if j == 1.0) / len(js)
        print(f"  {cat:<4}{len(js):>4}{sum(js)/len(js):>9.3f}{min(js):>9.3f}{same:>13.0%}")

    multi_rows = [r for r in rows if r["bp_coverage"] is not None]
    if multi_rows:
        bcov = sum(r["b_coverage"] for r in multi_rows) / len(multi_rows)
        pcov = sum(r["bp_coverage"] for r in multi_rows) / len(multi_rows)
        print(f"\n多城市 query 实体覆盖率 (n={len(multi_rows)}):")
        print(f"  SystemB  = {bcov:.3f}")
        print(f"  SystemB+ = {pcov:.3f}   ({'下降' if pcov < bcov else '持平/上升'})")
        drops = [r for r in multi_rows if r["bp_coverage"] < r["b_coverage"]]
        if drops:
            print(f"  覆盖下降的题 ({len(drops)}):")
            for r in drops:
                print(f"    {r['id']}: {r['b_coverage']:.2f} -> {r['bp_coverage']:.2f}"
                      f"  cities={r['detected_cities']}")

    os.makedirs(out_dir, exist_ok=True)
    rewrite_report = bp.rewriter.report()
    if rewrite_report["parse_fail"] or rewrite_report["api_fail"]:
        raise RuntimeError(f"改写失败: {rewrite_report}")
    out = os.path.join(
        out_dir, f"bplus_scan50_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    with open(out, "x", encoding="utf-8") as f:
        json.dump({"note": f"检索层扫描, KB {n_kb} 条, 单次运行",
                   "timestamp": datetime.now().isoformat(),
                   "kb_meta": kb_meta,
                   "meta": {"queryset_sha256": queryset_sha256(queries),
                            "kb_meta": kb_meta, "models": models,
                            "rewriter": rewrite_report,
                            "cache_path": str(bp.rewriter.cache_path),
                            "cache_sha256_before": cache_before,
                            "cache_sha256_after": file_sha256(bp.rewriter.cache_path)},
                   "n_final": bp.n_final,
                   "n_candidates_per_query": bp.n_candidates_per_query,
                   "selector": bp.selector_info,
                   "summary": summary,
                   "rows": rows}, f, ensure_ascii=False, indent=2)
    print(f"\n逐题明细 -> {out}")
    return n_fail == 0


def live_all(bp, queries, out_dir=RESULTS_DIR):
    print("\n" + "=" * 70)
    print(f"Part 2 · B+ 全量生成 smoke ({len(queries)} 次调用)")
    print("=" * 70)
    results, n_err = [], 0
    for i, q in enumerate(queries):
        row = {"id": q["id"], "category": q["category"], "type": q["type"],
               "city": q["city"], "query": q["query"],
               "rationale": q.get("rationale", ""), **carry_meta(q), "answers": {}}
        try:
            out = bp.answer(q["query"], city=q["city"])
            row["rewritten_queries"] = out["retrieval_meta"]["rewritten_queries"]
            row["answers"][bp.name] = {
                "response": out["response"],
                "retrieved_doc_ids": [d["id"] for d in out["retrieved_docs"]],
                "retrieved_types": [d["metadata"].get("type") for d in out["retrieved_docs"]],
            }
            print(f"  [{i+1}/{len(queries)}] {q['id']} ok "
                  f"({len(out['response'])} 字)")
            time.sleep(0.3)
        except Exception as e:
            n_err += 1
            row["answers"][bp.name] = {"error": f"{type(e).__name__}: {e}"}
            print(f"  [{i+1}/{len(queries)}] {q['id']} ✗ {type(e).__name__}: {e}")
        results.append(row)

    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(
        out_dir, f"bplus_live50_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    with open(out_path, "x", encoding="utf-8") as f:
        json.dump({"note": f"B+ 生成 smoke, KB {bp.collection.count()} 条, 不作对照基准",
                   "timestamp": datetime.now().isoformat(),
                   "kb_meta": dict(bp.collection.metadata or {}),
                   "model": sys_mod.LLM_MODEL,
                   "n_queries": len(results), "results": results},
                  f, ensure_ascii=False, indent=2)
    print(f"\n失败 {n_err}/{len(queries)}  -> {out_path}")

    lens = [len(r["answers"][bp.name]["response"])
            for r in results if "response" in r["answers"][bp.name]]
    if lens:
        print(f"回答长度: min={min(lens)} 中位={sorted(lens)[len(lens)//2]} max={max(lens)}"
              f"  (PROMPT 规则 5 要求 400 字左右)")
    return n_err == 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true", help="追加全题集真实生成（R13 不使用）")
    ap.add_argument("--out-dir", required=True, help="本轮独立输出目录")
    args = ap.parse_args()

    queries = get_queries()
    print(f"题数: {len(queries)}\n")

    b = sys_mod.SystemB_StaticRAG()
    bp = sys_mod.SystemBplus_AdvancedRAG()
    print(f"n_final={bp.n_final} n_candidates_per_query={bp.n_candidates_per_query} "
          f"use_city_filter={bp.use_city_filter}\n")

    ok = scan_retrieval(b, bp, queries, out_dir=args.out_dir)
    if args.live:
        if not ok:
            print("检索层断言未过, 拒绝 live。")
            raise SystemExit(1)
        ok = live_all(bp, queries, out_dir=args.out_dir)
    raise SystemExit(0 if ok else 1)
