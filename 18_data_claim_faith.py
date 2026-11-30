"""
18_data_claim_faith.py — data-claim faithfulness 变体（#7b ①，零 API）
====================================================================
定位：RAGAS faithfulness traces 的事后后处理。不调评委、不改 10 号、不新增实验。
定义（MEMO_R10 第八节，已冻结）：
  - 计算对象：traces 中评委拆出的逐句 statement + verdict
    （faithfulness.n_l_i_statement_prompt.output，
     格式 statements=[StatementFaithfulnessAnswer(statement, reason, verdict), ...]），
    解析复用 12_review_packet_from_traces.parse_verdicts。
  - data-claim 句：statement 命中  \\d+(\\.\\d+)?\\s*万  或  (同比|增长)[^']*\\d+(\\.\\d+)?%  之一
    （含具体客流量或增长率数字；只含"旺季/淡季"等定性词不计）。数字口径与 08 号 value_hit 同源。
  - 指标：data_claim_faithfulness = Σ verdict(data-claim 句) / N(data-claim 句)，statement 级 micro，
    同时报 N 与"有 data-claim 句的题数 / 总题数"。不做 per-question 宏平均。
  - 系统范围：只对 SystemC_CA_ForecastRAG 报比值；其余系统只报句数，并把 data-claim 句原文列出
    作"编造预测数字"sanity 计数（A 的 verdict 在占位符上下文下无定义，F#7）。
  - 判 0 句不剔除，逐条列出 statement + reason 供脚注标原因。
  - 解析失败 raise，不静默。

运行：
    python 18_data_claim_faith.py --traces data/results/ragas_qwenmax_50q_20260717_230420_traces.json \\
        --result-file data/results/comparison_20260429_000030.json --out-dir data/results/R10_kb150
    python 18_data_claim_faith.py --self-test --out-dir DIR        # 在 R6 traces 上回归：C 83/80、B 0 句、A 1 句
输出：<out-dir>/data_claim_faith_<ts>.json / .md（时间戳命名，已存在则 raise，不覆盖）
"""
import argparse
import importlib.util
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent

# 只对这些系统报比值；其余系统只报句数（编造 sanity）
RATIO_SYSTEMS = {"SystemC_CA_ForecastRAG"}

# data-claim 句判据（与 MEMO_R10 第八节逐字一致）
DATA_CLAIM_PATTERNS = [
    re.compile(r"\d+(?:\.\d+)?\s*万"),
    re.compile(r"(?:同比|增长)[^']*\d+(?:\.\d+)?%"),
]

# --self-test 的固定输入与期望值（R6 traces，qwen-max，50 题；2026-09-16 本机 grep 复算）
# 全部句数按 12 号修正后的引号无关正则（修正前 A 985 / B 996 / C 995，漏 20 句，data-claim 计数不受影响）
SELF_TEST_TRACES = ROOT / "data/results/ragas_qwenmax_50q_20260717_230420_traces.json"
SELF_TEST_RESULT = ROOT / "data/results/comparison_20260429_000030.json"
SELF_TEST_EXPECT = {
    "SystemA_PureLLM":        {"n_statements": 986,  "n_data_claim": 1,  "n_data_claim_v1": 1},
    "SystemB_StaticRAG":      {"n_statements": 1003, "n_data_claim": 0,  "n_data_claim_v1": 0},
    "SystemC_CA_ForecastRAG": {"n_statements": 1007, "n_data_claim": 83, "n_data_claim_v1": 80,
                               "n_questions_with_claim": 39},
}
SELF_TEST_C_ZERO_PREFIXES = [
    "桂林市为次选，客流约1400万人次",
    "结合北海3月（淡季，游客517.8万人次）和桂林12月",
    "基于现有趋势，2026年各月同比2025年增长22%",
]


def _load_parse_verdicts():
    """复用 12 号的解析函数（模块名以数字开头，只能按路径加载）。"""
    path = ROOT / "12_review_packet_from_traces.py"
    spec = importlib.util.spec_from_file_location("review_packet_mod", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.parse_verdicts


parse_verdicts = _load_parse_verdicts()


def is_data_claim(statement: str) -> bool:
    return any(p.search(statement) for p in DATA_CLAIM_PATTERNS)


def load_query_order(result_file):
    """从 comparison 文件取题目顺序（traces 按系统分组、组内与 comparison 前 N 题同序，同 12 号）。"""
    if not result_file:
        return None
    with open(result_file, encoding="utf-8") as f:
        results = json.load(f)
    if isinstance(results, dict):
        results = next(v for v in results.values() if isinstance(v, list))
    return [item.get("id", item.get("query_id", "")) for item in results]


def score_system(system, sys_traces, order):
    if order is None:
        raise RuntimeError(f"[{system}] 缺少 comparison 题序，必须提供 --result-file")
    if len(sys_traces) > len(order):
        raise RuntimeError(f"[{system}] traces 条数 {len(sys_traces)} > comparison 题数 {len(order)}")
    per_question = []
    hist = Counter()
    for i, tr in enumerate(sys_traces):
        qid = order[i]
        try:
            nli_out = tr["faithfulness"]["n_l_i_statement_prompt"]["output"]
        except (KeyError, TypeError) as e:
            raise RuntimeError(f"[{system}] 第 {i} 题（{qid}）trace 缺少 faithfulness NLI 明细: {e}")
        n_raw = nli_out.count("StatementFaithfulnessAnswer(")
        verdicts = parse_verdicts(nli_out)
        if len(verdicts) != n_raw:
            raise RuntimeError(
                f"[{system}] 第 {i} 题（{qid}）NLI 输出解析失败：文本含 {n_raw} 个 "
                f"StatementFaithfulnessAnswer，正则只解析出 {len(verdicts)} 个")
        if n_raw == 0:
            print(f"  ⚠ [{system}] {qid}: 评委未拆出任何 statement（记 0 句，不计入分母）")
        claims = [v for v in verdicts if is_data_claim(v["statement"])]
        n_v1 = sum(v["verdict"] for v in claims)
        hist[len(claims)] += 1
        per_question.append({
            "query_id": qid,
            "n_statements": len(verdicts),
            "n_data_claim": len(claims),
            "n_data_claim_v1": n_v1,
            "data_claim_statements": claims,
        })

    n_statements = sum(q["n_statements"] for q in per_question)
    n_claim = sum(q["n_data_claim"] for q in per_question)
    n_v1 = sum(q["n_data_claim_v1"] for q in per_question)
    n_q_with = sum(1 for q in per_question if q["n_data_claim"] > 0)
    zero_claims = [
        {"query_id": q["query_id"], **v}
        for q in per_question for v in q["data_claim_statements"] if v["verdict"] == 0
    ]
    if system in RATIO_SYSTEMS:
        ratio = (n_v1 / n_claim) if n_claim else None
        if n_claim == 0:
            print(f"  ⚠ [{system}] data-claim 句数为 0，比值记 null")
    else:
        ratio = None
    return {
        "ratio_defined": system in RATIO_SYSTEMS,
        "n_questions": len(per_question),
        "n_statements": n_statements,
        "n_data_claim": n_claim,
        "n_data_claim_v1": n_v1,
        "n_questions_with_claim": n_q_with,
        "data_claim_faithfulness": ratio,
        "hist_n_data_claim_per_question": {str(k): hist[k] for k in sorted(hist)},
        "zero_verdict_claims": zero_claims,
        "per_question": per_question,
    }


def to_markdown(summary, traces_path, result_file):
    L = []
    L.append("# data-claim faithfulness 变体（#7b ①，零 API 后处理）\n")
    L.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ")
    L.append(f"traces: `{traces_path}`  ")
    L.append(f"题序来源: `{result_file or '（未给 --result-file，题号用索引）'}`\n")
    L.append("定义见 docs/MEMO_R10 第八节：data-claim 句 = statement 命中 `\\d+(\\.\\d+)?\\s*万` 或 "
             "`(同比\\|增长)[^']*\\d+(\\.\\d+)?%`；statement 级 micro；只对 SystemC_CA 报比值；"
             "判 0 句不剔除、逐条列出。\n")
    L.append("## 1. 汇总\n")
    L.append("| 系统 | 题数 | 全部句 | data-claim 句 | verdict=1 | 有句题数 | data_claim_faithfulness |")
    L.append("|---|---|---|---|---|---|---|")
    for s, m in summary.items():
        r = m["data_claim_faithfulness"]
        r_s = f"**{r:.3f}**" if r is not None else ("null（无句）" if m["ratio_defined"] else "无定义（只报句数）")
        L.append(f"| {s} | {m['n_questions']} | {m['n_statements']} | {m['n_data_claim']} | "
                 f"{m['n_data_claim_v1']} | {m['n_questions_with_claim']}/{m['n_questions']} | {r_s} |")
    L.append("")
    L.append("## 2. 每题 data-claim 句数分布\n")
    for s, m in summary.items():
        h = ", ".join(f"{k} 句: {v} 题" for k, v in m["hist_n_data_claim_per_question"].items())
        L.append(f"- {s}: {h}")
    L.append("")
    L.append("## 3. 判 0 的 data-claim 句（逐条，供脚注标原因；不剔除）\n")
    for s, m in summary.items():
        if not m["ratio_defined"]:
            continue
        zs = m["zero_verdict_claims"]
        L.append(f"### {s}：{len(zs)} 句\n")
        for k, z in enumerate(zs, 1):
            L.append(f"{k}. [{z['query_id']}] **{z['statement']}**")
            L.append(f"   - 评委理由：{z['reason']}")
            L.append("   - 原因标注：[ ]\n")
    L.append("## 4. 非比值系统的 data-claim 句原文（编造预测数字 sanity；按定义应为 0 句）\n")
    for s, m in summary.items():
        if m["ratio_defined"]:
            continue
        items = [(q["query_id"], v) for q in m["per_question"] for v in q["data_claim_statements"]]
        L.append(f"### {s}：{len(items)} 句\n")
        for qid, v in items:
            L.append(f"- [{qid}] {v['statement']}（verdict={v['verdict']}，占位符/静态上下文下 verdict 无定义）")
        L.append("")
    return "\n".join(L)


def run(traces_path, result_file, out_dir):
    with open(traces_path, encoding="utf-8") as f:
        traces = json.load(f)
    if not isinstance(traces, dict):
        raise RuntimeError("traces 顶层应为 {system: [trace, ...]} 字典")
    order = load_query_order(result_file)
    summary = {}
    for system, sys_traces in traces.items():
        print(f"[INFO] {system}: {len(sys_traces)} 题")
        summary[system] = score_system(system, sys_traces, order)

    print("\n" + "=" * 78)
    print(f"{'系统':<26}{'全部句':>8}{'data-claim':>12}{'v=1':>6}{'有句题':>8}{'比值':>10}")
    print("-" * 78)
    for s, m in summary.items():
        r = m["data_claim_faithfulness"]
        r_s = f"{r:.3f}" if r is not None else ("null" if m["ratio_defined"] else "n/a")
        print(f"{s:<26}{m['n_statements']:>8}{m['n_data_claim']:>12}{m['n_data_claim_v1']:>6}"
              f"{m['n_questions_with_claim']:>5}/{m['n_questions']:<3}{r_s:>8}")

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = out_dir / f"data_claim_faith_{ts}.json"
    md_path = out_dir / f"data_claim_faith_{ts}.md"
    if json_path.exists() or md_path.exists():
        raise RuntimeError(f"输出已存在，拒绝覆盖: {json_path}")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({
            "meta": {
                "traces": str(traces_path),
                "result_file": str(result_file) if result_file else None,
                "definition": "MEMO_R10 第八节；data-claim 正则见脚本 DATA_CLAIM_PATTERNS；statement 级 micro",
                "ratio_systems": sorted(RATIO_SYSTEMS),
                "timestamp": ts,
            },
            "summary": {s: {k: v for k, v in m.items() if k != "per_question"} for s, m in summary.items()},
            "per_question": {s: m["per_question"] for s, m in summary.items()},
        }, f, ensure_ascii=False, indent=2)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(to_markdown(summary, traces_path, result_file))
    print(f"\n[OK] JSON: {json_path}\n[OK] MD:   {md_path}")
    return summary


def self_test(out_dir):
    """在 R6 traces 上回归到 2026-09-16 本机 grep 复算的数字。"""
    print(f"[SELF-TEST] traces = {SELF_TEST_TRACES}")
    summary = run(SELF_TEST_TRACES, SELF_TEST_RESULT, out_dir)
    fails = []
    for s, exp in SELF_TEST_EXPECT.items():
        if s not in summary:
            fails.append(f"缺少系统 {s}")
            continue
        for k, v in exp.items():
            got = summary[s][k]
            if got != v:
                fails.append(f"{s}.{k}: 期望 {v}，实测 {got}")
    c = summary.get("SystemC_CA_ForecastRAG", {})
    r = c.get("data_claim_faithfulness")
    if r is None or abs(r - 80 / 83) > 1e-9:
        fails.append(f"C 比值期望 {80/83:.6f}，实测 {r}")
    zero_stmts = [z["statement"] for z in c.get("zero_verdict_claims", [])]
    for p in SELF_TEST_C_ZERO_PREFIXES:
        if not any(z.startswith(p) for z in zero_stmts):
            fails.append(f"C 判 0 句缺少：{p}…")
    if len(zero_stmts) != len(SELF_TEST_C_ZERO_PREFIXES):
        fails.append(f"C 判 0 句数期望 {len(SELF_TEST_C_ZERO_PREFIXES)}，实测 {len(zero_stmts)}")
    if summary.get("SystemB_StaticRAG", {}).get("data_claim_faithfulness") is not None:
        fails.append("B 不应有比值")
    if fails:
        print("\n[FAIL] self-test:")
        for f_ in fails:
            print("  - " + f_)
        sys.exit(1)
    print("\n[PASS] self-test：C 1007/83/80（0.964）、有句题 39/50、判 0 三句原文；B 1003/0；A 986/1")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--traces", help="RAGAS traces json（10 号导出的 *_traces.json）")
    ap.add_argument("--result-file", default=None, help="comparison json，用于把 traces 索引映射到题号（非自检必填）")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--self-test", action="store_true", help="在 R6 traces 上回归到已知数字")
    args = ap.parse_args()
    if args.self_test:
        self_test(args.out_dir)
        return
    if not args.traces:
        ap.error("--traces 必填（或用 --self-test）")
    if not args.result_file:
        ap.error("--result-file 必填（或用 --self-test）")
    run(args.traces, args.result_file, args.out_dir)


if __name__ == "__main__":
    main()
