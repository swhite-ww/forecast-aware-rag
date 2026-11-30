"""
15_advanced_baseline_smoke.py
==============================
Advanced-RAG baseline (SystemBplus) 的单元测试 + smoke test。
编号 15: 11 号弃用不复用, 13/14 已被 R7 占用。

分两段跑:
  python 15_advanced_baseline_smoke.py            # T1-T5 全部不调生成 LLM(改写会调,走缓存)
  python 15_advanced_baseline_smoke.py --live 3   # 追加 T6: 真跑 3 题, 三系统并排

T1 条数对齐(硬断言)   : 逐题 len(B+) == len(B)  <- R5 混淆变量复发点
T2 选择器 sanity(硬断言): 无重复 id / 分数降序 / 条数不超 n_final
T3 集合重叠(报告, 不断言): B vs B+ 的 doc id Jaccard, 量化当前 KB 下的退化程度
T4 真实性检查(硬断言) : embedder 非 hash, selector 非 rrf_fallback
T5 prompt 一致性(硬断言): 喂同一批 docs 时, B 与 B+ 产出的 system/user prompt 完全相同
T6 live smoke(可选)   : 真实调用, 打印 response 与检索 id
"""
import sys
import argparse
import importlib

sys_mod = importlib.import_module("03_systems")
from test_queries import get_queries


def _pick_cases():
    """挑覆盖两种 city 情形的题: 带 city(候选池被 city filter 限制) 与 city=null(全库)。"""
    qs = get_queries()
    with_city = [q for q in qs if q.get("city")][:4]
    without_city = [q for q in qs if not q.get("city")][:4]
    return with_city + without_city


# ---------------- T1 / T2 / T3 ----------------
def test_counts_and_selector(b, bp, cases):
    print("=" * 66)
    print("T1 条数对齐 / T2 选择器 sanity / T3 集合重叠")
    print("=" * 66)
    all_pass, jaccards = True, []

    for q in cases:
        b_docs = b.retrieve(q["query"], city_filter=q.get("city"))
        bp_docs, meta = bp._retrieve_advanced(q["query"], city=q.get("city"))

        b_ids = [d["id"] for d in b_docs]
        bp_ids = [d["id"] for d in bp_docs]

        # T1
        ok_n = (len(bp_ids) == len(b_ids))
        # T2
        ok_dup = (len(set(bp_ids)) == len(bp_ids))
        scores = [d["rerank_score"] for d in bp_docs]
        ok_sorted = all(scores[i] >= scores[i + 1] for i in range(len(scores) - 1))
        ok_cap = (len(bp_ids) <= bp.n_final)
        # T3
        inter = len(set(b_ids) & set(bp_ids))
        union = len(set(b_ids) | set(bp_ids))
        jac = inter / union if union else 1.0
        jaccards.append(jac)

        ok = ok_n and ok_dup and ok_sorted and ok_cap
        all_pass = all_pass and ok
        flag = "✓" if ok else "✗ FAIL"

        print(f"\n[{q['id']}] city={q.get('city')} | {q['query'][:34]}...")
        print(f"  B  ({len(b_ids)}): {b_ids}")
        print(f"  B+ ({len(bp_ids)}): {bp_ids}")
        print(f"  候选并集={meta['n_candidates_union']} 改写={len(meta['rewritten_queries'])} 路")
        print(f"  条数一致={ok_n} 无重复={ok_dup} 分数降序={ok_sorted} 不超上限={ok_cap}  {flag}")
        print(f"  Jaccard(B,B+) = {jac:.3f}   顺序相同={b_ids == bp_ids}")

    avg = sum(jaccards) / len(jaccards)
    print("\n" + "-" * 66)
    print(f"[T3 报告] 平均 Jaccard = {avg:.3f}"
          f"  (仅报告不断言; R8 12 条 KB 时带 city 题恒 1.000, KB 扩充后应普遍 <1, 见 SystemBplus docstring)")
    print("[T1/T2] " + ("PASS" if all_pass else "FAIL"))
    return all_pass


# ---------------- T4 ----------------
def test_no_degradation(bp):
    print("\n" + "=" * 66)
    print("T4 真实性检查")
    print("=" * 66)
    emb = type(bp.embedder).__name__
    strat = bp.selector_info.get("strategy")
    model = bp.selector_info.get("rerank_model")
    ok_emb = (emb != "HashEmbedding")
    ok_sel = (strat == "cross_encoder")
    print(f"  embedder = {emb}          {'✓' if ok_emb else '✗ FAIL (hash 伪 embedding)'}")
    print(f"  selector = {strat} / {model}  {'✓' if ok_sel else '✗ FAIL (降级路径)'}")
    print(f"  改写器缓存统计 = {bp.rewriter.report()}")
    print("[T4] " + ("PASS" if (ok_emb and ok_sel) else "FAIL"))
    return ok_emb and ok_sel


# ---------------- T5 ----------------
def test_prompt_identity(b, bp):
    """
    喂同一批 docs, 比较 B 与 B+ 最终送进 LLM 的 prompt。
    做法: monkeypatch 掉检索与 _call_llm, 零 API 成本, 端到端真比较。
    """
    print("\n" + "=" * 66)
    print("T5 prompt 逐字符一致性 (消融语义验证)")
    print("=" * 66)

    fake_docs = [
        {"id": "static-guilin-01", "text": "【桂林市景点: 漓江】\n漓江示例正文。",
         "metadata": {"type": "attraction", "city": "桂林市"}, "distance": 0.1},
        {"id": "static-beihai-01", "text": "【北海市景点: 银滩】\n银滩示例正文。",
         "metadata": {"type": "attraction", "city": "北海市"}, "distance": 0.2},
    ]
    q = "2026年7月去广西玩, 有什么推荐?"
    captured = {}

    def mk_capture(tag):
        def _cap(system_prompt, user_prompt, temperature=0.3):
            captured[tag] = (system_prompt, user_prompt, temperature)
            return "(stub)"
        return _cap

    b.retrieve = lambda *a, **kw: list(fake_docs)
    b._call_llm = mk_capture("B")
    bp._retrieve_advanced = lambda *a, **kw: (
        [dict(d, rerank_score=1.0) for d in fake_docs], {"rewritten_queries": [q],
                                                         "n_candidates_union": 2,
                                                         "selector": bp.selector_info})
    bp._call_llm = mk_capture("B+")

    b.answer(q, city=None)
    bp.answer(q, city=None)

    sp_ok = captured["B"][0] == captured["B+"][0]
    up_ok = captured["B"][1] == captured["B+"][1]
    t_ok = captured["B"][2] == captured["B+"][2]
    print(f"  system_prompt 相同 = {sp_ok}")
    print(f"  user_prompt   相同 = {up_ok}")
    print(f"  temperature   相同 = {t_ok} ({captured['B'][2]})")
    if not up_ok:
        print("  --- B  user_prompt ---\n" + captured["B"][1][:400])
        print("  --- B+ user_prompt ---\n" + captured["B+"][1][:400])
    ok = sp_ok and up_ok and t_ok
    print("[T5] " + ("PASS" if ok else "FAIL"))
    return ok


# ---------------- T6 ----------------
def live_smoke(n, cats=None):
    print("\n" + "=" * 66)
    print(f"T6 live smoke: 真实调用 {n} 题 (A/B/B+ 三系统)")
    print("=" * 66)
    systems = [sys_mod.SystemB_StaticRAG(), sys_mod.SystemBplus_AdvancedRAG()]
    for q in get_queries(categories=cats, n_max=n):
        print(f"\n[{q['id']}] {q['query']}")
        for s in systems:
            out = s.answer(q["query"], city=q.get("city"))
            ids = [d["id"] for d in out["retrieved_docs"]]
            print(f"  --- {s.name} | docs={ids}")
            print("      " + out["response"][:160].replace("\n", " ") + "...")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", type=int, default=0, help="追加真实调用 N 题")
    ap.add_argument("--allow-fallback", action="store_true",
                    help="允许 embedder/reranker 降级(仅离线开发, 严禁产论文数据)")
    ap.add_argument("--live-cat", type=str, default=None)
    args = ap.parse_args()

    print("初始化 SystemB / SystemBplus ...")
    b = sys_mod.SystemB_StaticRAG()
    bp = sys_mod.SystemBplus_AdvancedRAG(allow_fallback=args.allow_fallback)
    print(f"  n_final={bp.n_final}  n_candidates_per_query={bp.n_candidates_per_query}"
          f"  use_city_filter={bp.use_city_filter}\n")

    cases = _pick_cases()
    r1 = test_counts_and_selector(b, bp, cases)
    r4 = test_no_degradation(bp)
    r5 = test_prompt_identity(b, bp)   # 会 monkeypatch, 放最后

    print("\n" + "=" * 66)
    print(f"总结: T1/T2={'PASS' if r1 else 'FAIL'}  "
          f"T4={'PASS' if r4 else 'FAIL'}  T5={'PASS' if r5 else 'FAIL'}")
    print("=" * 66)

    if args.live:
        if not (r1 and r4 and r5):
            print("离线测试未全过, 拒绝 live smoke。")
            sys.exit(1)
        live_smoke(args.live, args.live_cat)
