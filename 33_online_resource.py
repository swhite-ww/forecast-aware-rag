#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""T14：生成论文 Online Resource 1（中文原文：系统 prompt、上下文格式、消融变体、judge prompt、事实卡样例）。

零 API、CPU、只读。中文原文一律取自源码常量与运行时函数，不手抄：
  - PROMPT_STRICT（03_systems.py）、PROMPT_MEDIUM / PROMPT_LOOSE（09_prompt_ablation.py）用 ast 读取字面量；
  - 上下文块的固定文字是 03_systems.py 方法体内的字面量，此处列出并逐条断言其在源码中出现；
  - judge system message 由 20_eval_rubric.render_judge_messages 渲染（v1.2 = 锚点 + 衔接句 + 补充说明）；
  - 事实卡由 20_eval_rubric.build_fact_card 按 R14 run1 题目与 data/forecasts.json 生成。
输出 paper/supplementary/online_resource_1.tex，用 xelatex 编译（期刊主稿仍为 pdflatex，不含中文）。

用法（AutoDL）：python 33_online_resource.py && cd paper/supplementary && xelatex online_resource_1.tex（两遍）
"""
import ast
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "paper/supplementary/online_resource_1.tex"
QUESTIONS = ROOT / "data/results/R14_main/run1/comparison_run1.json"
FACT_CARD_IDS = ("A_GL_01", "B_05")
ARTICLE_TITLE = ("Forecast-aware retrieval-augmented generation for time-sensitive "
                 "travel recommendation with large language models")

# 03_systems.py 方法体内的上下文块字面量（英译见论文附录 A）。
CONTEXT_LITERALS = [
    ("Pure-LLM", "（无外部资料，仅基于常识回答）"),
    ("Static-RAG / Advanced-RAG：标题", "【知识库资料】"),
    ("Static-RAG / Advanced-RAG：每条前缀（i 从 1 起）", "[资料{i+1}]"),
    ("Static-RAG / Advanced-RAG：检索为空", "（未检索到相关资料）"),
    ("Ours：预测组标题", "【未来客流预测数据】(基于模型预测, 用于时效性建议)"),
    ("Ours：预测组每条前缀", "[预测{i+1}]"),
    ("Ours：静态组标题", "【景点参考资料】"),
    ("Ours：静态组每条前缀", "[景点{i+1}]"),
    ("Ours：两组均为空", "（检索结果为空）"),
]


def literal_assign(path, name):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == name for t in node.targets):
            return ast.literal_eval(node.value)
    raise RuntimeError(f"{path.name} 中找不到 {name}")


def load_module(filename, modname):
    spec = importlib.util.spec_from_file_location(modname, ROOT / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def verbatim(text):
    if r"\end{Verbatim}" in text:
        raise RuntimeError("原文含 \\end{Verbatim}，无法原样排版")
    return "\\begin{Verbatim}\n" + text.rstrip("\n") + "\n\\end{Verbatim}\n"


def main():
    systems_src = (ROOT / "03_systems.py").read_text(encoding="utf-8")
    strict = literal_assign(ROOT / "03_systems.py", "PROMPT_STRICT")
    medium = literal_assign(ROOT / "09_prompt_ablation.py", "PROMPT_MEDIUM")
    loose = literal_assign(ROOT / "09_prompt_ablation.py", "PROMPT_LOOSE")
    if not (strict["user"] == medium["user"] == loose["user"]):
        raise RuntimeError("三个 prompt 变体的 user 模板不一致，与论文附录 A 的表述冲突")
    for _label, text in CONTEXT_LITERALS:
        if text not in systems_src:
            raise RuntimeError(f"03_systems.py 中找不到上下文字面量：{text}")

    rubric = load_module("20_eval_rubric.py", "eval_rubric_mod")
    if rubric.RUBRIC_VERSION != "v1.2":
        raise RuntimeError(f"rubric 版本为 {rubric.RUBRIC_VERSION}，论文按 v1.2 写")
    questions, _systems = rubric.load_questions(QUESTIONS)
    by_id = {q["id"]: q for q in questions}
    tab = rubric.load_forecast_tab()
    fdoc = rubric.load_vectordb_module().forecast_to_document
    cards = []
    for qid in FACT_CARD_IDS:
        q = by_id[qid]
        cards.append((qid, q["query"], rubric.build_fact_card(q, tab, fdoc)))
    first = by_id[FACT_CARD_IDS[0]]
    judge_system, _user = rubric.render_judge_messages(first, "", cards[0][2], [])

    L = [r"""%% 由 33_online_resource.py 生成，勿手改。xelatex 编译。
\documentclass[10pt,a4paper]{article}
\usepackage[margin=2.2cm]{geometry}
\usepackage{fontspec}
\usepackage{xeCJK}
\setCJKmainfont{Noto Serif CJK SC}
\setCJKsansfont{Noto Sans CJK SC}
\setCJKmonofont{Noto Sans CJK SC}
\usepackage{fvextra}
\fvset{breaklines=true,breakanywhere=true,fontsize=\small,frame=single,framesep=6pt}
\usepackage[hidelinks]{hyperref}
\setlength{\parindent}{0pt}
\setlength{\parskip}{6pt}
\begin{document}
""",
         r"{\Large\textbf{Online Resource 1}}\par",
         r"\textbf{Article:} " + ARTICLE_TITLE + r"\par",
         r"\textbf{Journal:} Applied Intelligence\par",
         r"%% TODO（研究者）：作者姓名、单位、通讯作者邮箱",
         r"\textbf{Authors:} TODO\par",
         r"\bigskip",
         r"This file gives the verbatim Chinese texts used in the experiments: the system prompts, "
         r"the context blocks of the user message, the LLM-judge prompt (rubric v1.2, including the "
         r"clarification notes given to the human raters) and two example fact cards. English "
         r"translations are in Appendices A and B of the article; where they differ, the Chinese "
         r"text below is authoritative. Text in braces is filled in at run time; "
         r"\verb|{assumed_date}| is 2026-04-24.",
         r"\section*{S1\quad System prompt, strict variant (main experiments)}",
         verbatim(strict["system"]),
         r"\section*{S2\quad User message (identical for all systems and prompt variants)}",
         verbatim(strict["user"]),
         r"Fixed strings of the context block \verb|{context_or_empty}|; \verb|{i+1}| is the 1-based position:",
         verbatim("\n".join(f"{label}：{text}" for label, text in CONTEXT_LITERALS)),
         r"\section*{S3\quad Prompt-strength ablation: system prompts}",
         r"Medium variant:",
         verbatim(medium["system"]),
         r"Loose variant:",
         verbatim(loose["system"]),
         r"\section*{S4\quad LLM-judge system message (rubric " + rubric.RUBRIC_VERSION + r")}",
         r"The scoring anchors and the clarification notes in this message are the texts the human raters received.",
         verbatim(judge_system),
         r"\section*{S5\quad LLM-judge user message template}",
         verbatim(rubric.JUDGE_USER_TEMPLATE),
         r"\section*{S6\quad Example fact cards}",
         ]
    for qid, query, card in cards:
        L.append(r"\textbf{" + qid.replace("_", r"\_") + r"}")
        L.append(verbatim("题面：" + query + "\n\n" + card))
    L.append(r"\end{document}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"写出 {OUT.relative_to(ROOT)}；事实卡 {', '.join(FACT_CARD_IDS)}；rubric {rubric.RUBRIC_VERSION}")


if __name__ == "__main__":
    main()
