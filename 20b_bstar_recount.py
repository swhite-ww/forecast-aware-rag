#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
20b_bstar_recount.py —— R11 F#22：在 R6 审查包 8 题上重建 b* 候选清单（零 API）

背景：R6 F#9 的 b*（含非客流数字的常识句，11 句）只存在于当时对话，
`review_packet_R6_v2.md` 的 146 处分类栏全部空白，无法从文件取得。
本脚本用 20 号的量化常识句抽取器，在同 8 题 SystemC_CA 的 RAGAS 逐句判定中，
对 verdict=0 的 statement 重新抽取，得到机器口径的 b* 候选清单。

数据与复用：
  - traces / 结果文件 / 题号 / 系统：与 12_review_packet_from_traces.py 的常量完全一致
    （traces 按系统分组、组内按 comparison 题序排列；解析用 12 号 parse_verdicts，引号无关）
  - 抽取器：20_eval_rubric.extract_quantified_claims

运行：
    python 20b_bstar_recount.py                      # stdout 打印逐题清单与合计
    python 20b_bstar_recount.py --out PATH           # 另存一份（已存在则 raise）
回归口径（2026-09-22，R11 试跑期用临时代码首次算出）：8 题判 0 句 147 句，候选 14 条。
"""
import argparse
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent
EXPECT_ZERO = 147      # 8 题 verdict=0 的 statement 数（R10 修正 12 号引号解析后的口径）
EXPECT_CANDIDATES = 14  # 命中抽取器的候选数（R11 首次重建）


def _load(filename, modname):
    spec = importlib.util.spec_from_file_location(modname, ROOT / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def recount():
    m12 = _load("12_review_packet_from_traces.py", "review_packet_mod")
    m20 = _load("20_eval_rubric.py", "eval_rubric_mod")

    with open(ROOT / m12.RESULT_FILE, encoding="utf-8") as f:
        results = json.load(f)
    if isinstance(results, dict):
        results = next(v for v in results.values() if isinstance(v, list))
    order = [item.get("id", item.get("query_id", "")) for item in results]

    with open(ROOT / m12.TRACES_FILE, encoding="utf-8") as f:
        traces_all = json.load(f)
    sys_traces = traces_all[m12.SYSTEM] if isinstance(traces_all, dict) else traces_all
    id2trace = {order[i]: t for i, t in enumerate(sys_traces) if i < len(order)}

    lines, n_zero_total, n_hit_total, n_cand_total = [], 0, 0, 0
    for qid in m12.REVIEW_IDS:
        trace = id2trace.get(qid)
        if trace is None:
            raise RuntimeError(f"traces 中未找到 {qid}")
        nli_out = trace["faithfulness"]["n_l_i_statement_prompt"]["output"]
        verdicts = m12.parse_verdicts(nli_out)
        if not verdicts:
            raise RuntimeError(f"{qid}: NLI 输出解析失败（0 句）")
        zero = [v["statement"] for v in verdicts if v["verdict"] == 0]
        cands = []
        n_hit = 0
        for st in zero:
            got = m20.extract_quantified_claims(st)
            if got:
                n_hit += 1
                cands.extend(got)
        n_zero_total += len(zero)
        n_hit_total += n_hit
        n_cand_total += len(cands)
        lines.append(f"{qid}: 判0句 {len(zero)} 句 -> 量化常识句候选 {len(cands)} 条")
        lines.extend(f"    - {c}" for c in cands)
    lines.append("")
    lines.append(f"合计：{len(m12.REVIEW_IDS)} 题判 0 句 {n_zero_total} 句；"
                 f"命中抽取器的判 0 句 {n_hit_total} 句；候选 {n_cand_total} 条")
    lines.append(f"对照 F#9：当时人工在这 {len(m12.REVIEW_IDS)} 题上标出的 b*（合法常识建议被误伤）为 11 句")
    ok = (n_zero_total == EXPECT_ZERO and n_cand_total == EXPECT_CANDIDATES)
    lines.append(f"[{'PASS' if ok else 'FAIL'}] 回归口径：判 0 句 {n_zero_total}（期望 {EXPECT_ZERO}）、"
                 f"候选 {n_cand_total}（期望 {EXPECT_CANDIDATES}）")
    return "\n".join(lines), ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="另存路径（已存在则 raise，不覆盖）")
    args = ap.parse_args()
    text, ok = recount()
    print(text)
    if args.out:
        p = Path(args.out)
        if p.exists():
            raise FileExistsError(f"输出文件已存在，拒绝覆盖: {p}")
        p.write_text(text + "\n", encoding="utf-8")
        print(f"[save] {p}")
    sys.exit(0 if ok else 1)
