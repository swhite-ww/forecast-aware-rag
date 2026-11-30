"""
12_review_packet_from_traces.py — 低分归因审查包 v2（利用 traces 逐句明细）

从 traces 文件中抽出指定题目的评委逐句判定（statement / reason / verdict），
verdict=0 的句子留空白分类栏，人工标注：
  (a) 真编造或归因错误  (b) 合法常识建议被误伤  (c) 判分/解析错误

运行：
    python 12_review_packet_from_traces.py
输出：
    data/results/review_packet_R6_v2.md
"""

import json
import re

RESULT_FILE = "data/results/comparison_20260429_000030.json"
RAGAS_FILE  = "data/results/ragas_qwenmax_50q_20260717_230420.json"
TRACES_FILE = "data/results/ragas_qwenmax_50q_20260717_230420_traces.json"
OUT_FILE    = "data/results/review_packet_R6_v2.md"

SYSTEM = "SystemC_CA_ForecastRAG"

# B_07 / E_03 已在对话中人工分类完毕，此处保留供复核
REVIEW_IDS = ["B_07", "A_NN_05",               # (a) 嫌疑
              "F_01", "F_03", "D_01", "B_02",  # (b) 假设
              "E_03", "E_06"]                  # (c) 假设


def parse_verdicts(nli_output: str):
    """从 traces 的 n_l_i_statement_prompt.output 字符串里解析逐句判定。
    格式：StatementFaithfulnessAnswer(statement='...', reason='...', verdict=0)

    2026-09-16 修正（18 号 self-test 发现）：字段值含单引号时 Python repr 改用双引号
    （reason="…'最佳'…"），旧正则只认单引号，R6 traces 三系统共漏 20 句（C 12 / B 7 / A 1；
    其中 C 判 0 的 4 句：D_02 1、D_04 2、F_03 1 → F#9 的 146 句应为 147）。现按引号类型回溯匹配。"""
    pattern = re.compile(
        r"StatementFaithfulnessAnswer\(statement=(['\"])(.*?)\1,\s*reason=(['\"])(.*?)\3,\s*verdict=(\d)\)",
        re.S)
    return [{"statement": s, "reason": r, "verdict": int(v)}
            for _, s, _, r, v in pattern.findall(nli_output)]


def main():
    with open(RESULT_FILE, encoding="utf-8") as f:
        results = json.load(f)
    if isinstance(results, dict):
        results = next(v for v in results.values() if isinstance(v, list))
    order = [item.get("id", item.get("query_id", "")) for item in results]

    with open(RAGAS_FILE, encoding="utf-8") as f:
        ragas = json.load(f)
    scores = {r["query_id"]: r for r in ragas["per_question"][SYSTEM]}

    with open(TRACES_FILE, encoding="utf-8") as f:
        traces_all = json.load(f)
    # traces 按系统分组，组内按题目顺序排列（与 comparison 前 N 题一致）
    sys_traces = traces_all[SYSTEM] if isinstance(traces_all, dict) else traces_all
    id2trace = {order[i]: t for i, t in enumerate(sys_traces) if i < len(order)}

    lines = [
        "# R6 低分归因审查包 v2（SystemC / qwen-max，基于 traces 逐句明细）\n",
        "每个 verdict=0 的句子后标注：**a** 编造/归因错误 | **b** 常识误伤 | **c** 判分错误\n",
        "（B_07、E_03 已在对话中完成分类，此处保留供复核）\n",
    ]

    for qid in REVIEW_IDS:
        sc = scores.get(qid, {})
        faith = sc.get("faithfulness")
        rel = sc.get("answer_relevancy")
        head = f"faithfulness={faith:.2f} / relevancy={rel:.2f}" if faith is not None else ""
        lines.append(f"\n---\n\n## {qid}　{head}\n")

        trace = id2trace.get(qid)
        if trace is None:
            lines.append("⚠ traces 中未找到此题（检查 traces 文件结构后告诉 Claude）\n")
            continue

        try:
            nli_out = trace["faithfulness"]["n_l_i_statement_prompt"]["output"]
        except (KeyError, TypeError):
            lines.append("⚠ 此题 trace 缺少 NLI 明细\n")
            continue

        # 从 NLI input 中抽出评委实际看到的上下文，作分类对照
        try:
            nli_in = trace["faithfulness"]["n_l_i_statement_prompt"]["input"]
            m_ctx = re.search(r"context='(.*?)'\s*statements=", nli_in, re.S)
            if m_ctx:
                ctx = m_ctx.group(1).replace("\\n", "\n")
                lines.append("**评委看到的上下文**：\n")
                lines.append("```\n" + ctx + "\n```\n")
        except (KeyError, TypeError):
            pass

        verdicts = parse_verdicts(nli_out)
        if not verdicts:
            lines.append("⚠ NLI 输出解析失败，原文如下（人工读）：\n")
            lines.append(f"```\n{nli_out[:3000]}\n```\n")
            continue

        n0 = sum(1 for v in verdicts if v["verdict"] == 0)
        lines.append(f"共 {len(verdicts)} 句，判 0 的 {n0} 句：\n")
        for i, v in enumerate(verdicts, 1):
            if v["verdict"] == 0:
                lines.append(f"{i}. **{v['statement']}**")
                lines.append(f"   - 评委理由：{v['reason']}")
                lines.append(f"   - 分类：[ ]\n")

        # relevancy 的 noncommittal 标记
        try:
            rel_out = trace["answer_relevancy"]["response_relevance_prompt"]["output"]
            m = re.search(r"noncommittal=(\d)", rel_out)
            if m:
                lines.append(f"relevancy 判定 noncommittal={m.group(1)}"
                             f"{'　← 拒答被机制性判 0' if m.group(1) == '1' else ''}\n")
        except (KeyError, TypeError):
            pass

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"审查包 v2 已生成：{OUT_FILE}（{len(REVIEW_IDS)} 题）")
    print("其中 B_07、E_03 已有分类结论，重点标注其余 6 题。")


if __name__ == "__main__":
    main()
