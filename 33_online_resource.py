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
import os
import re
from pathlib import Path

# 12/05 预览版：可用环境变量指定仓库根目录与输出路径，避免在 AutoDL 仓库内写文件。
ROOT = Path(os.environ.get("RAG_ROOT", Path(__file__).resolve().parent))
OUT = Path(os.environ.get("OR1_OUT", ROOT / "paper/supplementary/online_resource_1.tex"))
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


# 消融变体 system prompt 的英译（12/05 自原论文附录 A 移入；与上方中文原文逐句对应）。
ABLATION_EN = {
    "medium": (
        "Today is {assumed_date}.\n\n"
        "You are a professional travel recommendation assistant. Please answer the user's travel question.\n\n"
        "[Data use rules]\n"
        "1. If the context contains relevant data, you may quote it to make the advice more credible.\n"
        "2. If there is no supporting data, answer based on common knowledge and avoid inventing specific numbers.\n\n"
        "[Answer rules]\n"
        "3. Give practical advice.\n"
        "4. Keep the answer to about 400 Chinese characters."
    ),
    "loose": (
        "Today is {assumed_date}.\n\n"
        "You are a travel recommendation assistant. Answer the user's question based on the material "
        "provided (if any), give practical advice, and keep the answer to about 400 Chinese characters."
    ),
}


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


def source_block(path, start_marker, end_marker):
    """按起止标记从源码中截取原文（不手抄），并断言标记各出现一次。"""
    text = path.read_text(encoding="utf-8")
    if text.count(start_marker) != 1 or text.count(end_marker) != 1:
        raise RuntimeError(f"{path.name} 中起止标记不唯一：{start_marker!r} / {end_marker!r}")
    i = text.index(start_marker)
    j = text.index(end_marker, i)
    return text[i:j].rstrip() + "\n"


def table_from_file(path):
    """读取 31 号生成的表格 .tex：去掉注释行，\\footnotetext 改为表下注释行。"""
    rows, notes = [], []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("%"):
            continue
        m = re.match(r"\\footnotetext\{(.*)\}\s*$", line)
        if m:
            notes.append(m.group(1))
        else:
            rows.append(line)
    out = "\\begin{center}\n" + "\n".join(rows) + "\n\\end{center}\n"
    if notes:
        out += "{\\small " + " ".join(notes) + "}\\par\n"
    return out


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
\usepackage{booktabs}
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
         r"Sections S1--S6 give the verbatim Chinese texts used in the experiments: the system prompts, "
         r"the context blocks of the user message, the LLM-judge prompt (rubric v1.2, including the "
         r"clarification notes given to the human raters) and two example fact cards. English "
         r"translations of the main prompt and scoring anchors are in Appendices A and B of the article, "
         r"and those of the ablation prompts are given in S3; "
         r"where they differ, the Chinese text is authoritative. Text in braces is filled in at run time; "
         r"\verb|{assumed_date}| is 2026-04-24. Sections S7--S10 give supplementary material referenced "
         r"in the article: the extraction rule for quantified common-sense sentences, the offline rating "
         r"pages, the comparison of rubric versions v1.1 and v1.2, and the evaluation of the rule-based "
         r"claim extractor.",
         r"\section*{S1\quad System prompt, strict variant (main experiments)}",
         verbatim(strict["system"]),
         r"\section*{S2\quad User message (identical for all systems and prompt variants)}",
         verbatim(strict["user"]),
         r"Fixed strings of the context block \verb|{context_or_empty}|; \verb|{i+1}| is the 1-based position:",
         verbatim("\n".join(f"{label}：{text}" for label, text in CONTEXT_LITERALS)),
         r"\section*{S3\quad Prompt-strength ablation: system prompts}",
         r"Medium variant:",
         verbatim(medium["system"]),
         r"English translation:",
         verbatim(ABLATION_EN["medium"]),
         r"Loose variant:",
         verbatim(loose["system"]),
         r"English translation:",
         verbatim(ABLATION_EN["loose"]),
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

    # ---------------- S7–S10（12/05 补充：论文附录精简后移入的材料）
    claim_patterns = source_block(ROOT / "18_data_claim_faith.py",
                                  "DATA_CLAIM_PATTERNS = [", "# --self-test 的固定输入")
    claim_rule = source_block(ROOT / "20_eval_rubric.py",
                              "_SENT_SPLIT = re.compile", "def number_claims(")
    L += [
        r"\section*{S7\quad Extraction of quantified common-sense sentences}",
        r"Before each judge call, sentences that contain numbers other than visitor figures and dates "
        r"are extracted from the answer by a fixed rule and passed to the judge as a numbered list for "
        r"verification (Appendix B of the article). The rule splits the answer at the Chinese full stop, "
        r"exclamation mark, question mark and semicolon and at line breaks, removes Markdown markers and "
        r"list prefixes, and skips fragments shorter than six characters. Sentences that state visitor "
        r"figures or growth rates (the patterns below) are excluded, because visitor figures are covered "
        r"by boundary honesty (D2) and by the numeric-claim check in Section 6.3 of the article. Dates "
        r"(years, months and days) are then removed, and a sentence is kept if any digit remains. The "
        r"source code follows verbatim.",
        r"\par",
        r"Visitor-figure patterns (\verb|18_data_claim_faith.py|):",
        verbatim(claim_patterns),
        r"\par",
        r"Extraction rule (\verb|20_eval_rubric.py|):",
        verbatim(claim_rule),

        r"\section*{S8\quad Offline rating pages}",
        r"Each rater received one self-contained HTML file per round: a calibration round with four "
        r"queries (16 answers) and a formal round with 30 queries (120 answers). The pages open in a "
        r"standard web browser without installation or network access and load no external resources. "
        r"A trimmed copy of the rater guideline and the clarification notes is embedded on the start "
        r"and help pages. For every query, the page shows the question, the fact card and the four "
        r"anonymized answers; each answer is scored directly below it on D1--D3 by selecting a value "
        r"from 1 to 5, and D1 is disabled for categories D and E.",
        r"\par",
        r"Answers are labelled with the Chinese ordinal characters 甲, 乙, 丙 and 丁. The assignment of "
        r"labels to systems was drawn at random for each query and each rater, without balancing, and "
        r"the order of queries was shuffled separately for each rater. The pages contain no system "
        r"names and do not include the key file that maps labels to systems; the key was kept by the "
        r"first author. Progress is stored locally in the browser. Raters exported their scores as a JSON "
        r"file, which was checked against the material fingerprint, row order and permitted values and "
        r"converted to CSV; unfilled items stay blank and are never counted as zero. The pages "
        r"distributed to the raters did not include the check of quantified common-sense sentences, so "
        r"the raters did not verify these sentences.",

        r"\section*{S9\quad Rubric v1.1 and v1.2}",
        r"The first judge run used rubric v1.1, which contains the scoring anchors without the "
        r"clarification notes. Rubric v1.2 adds the clarification notes given to the human raters "
        r"(S4) and leaves the instructions, fact cards and sentence lists unchanged; all answers of the "
        r"three generation runs were scored again under v1.2, which is used throughout the article. "
        r"Table S1 lists the mean differences under both versions (test codes as defined in Section 4.6 "
        r"of the article; Ours denotes the proposed system). Under v1.1, the judge's D1 nulls in "
        r"categories A--C and F numbered 127, 139 and 126 in the three runs, D3 matched on 98 of the 120 "
        r"answers scored twice, and E3c was computed on 52 retained queries. The comparison is "
        r"descriptive: no test between versions was run, and changes in the evaluator service between "
        r"the two runs cannot be ruled out.",
        r"\par\medskip\textbf{Table S1.} LLM-judge mean differences under rubric v1.1 (first judge run) and "
        r"rubric v1.2 (used in the article).",
        table_from_file(ROOT / "paper/tables/tabA2_r20_r21.tex"),

        r"\section*{S10\quad Rule-based claim extractor for categories B and C}",
        r"Before the independent annotation became the reference for categories B and C, decision "
        r"agreement was computed with a rule-based claim extractor. It splits an answer into clauses, "
        r"binds each clause to a city or month, filters inferences, generic phrasing and months outside "
        r"the query, and maps the remaining statements to the four claim types of Section 4.5 of the "
        r"article. The 44 B/C queries were randomly split into a development half and a test half, and "
        r"the independent annotation covers 264 answers: 66 development answers (clean runs) and two "
        r"test sets of 110 and 88 answers on the same 22 test queries (test~1: noise seed~1 and clean "
        r"runs 1--2; test~2: noise seed~2 and clean run~3). The rules were revised on the development "
        r"set only; after test~1 failed, one further development round was allowed, so test~2 is not an "
        r"independent question-level validation.",
        r"\par",
        r"The acceptance criteria were fixed in advance (Table S2):",
        r"\begin{itemize}",
        r"\item \emph{reading precision}, the share of the extractor's scorable claims that match an "
        r"annotated claim, at least 0.90;",
        r"\item \emph{\texttt{DA\_clean} agreement}, the share of answers scored by both on which the two "
        r"\texttt{DA\_clean} verdicts agree, at least 0.90;",
        r"\item \emph{paired DA difference}, the difference in \texttt{DA\_clean} between extractor and "
        r"annotation on those answers, at most 0.05 in absolute value, separately for B and C;",
        r"\item \emph{retention}, the share of answers scored by the annotation that the extractor also "
        r"scores, at least 0.70, separately for B and C.",
        r"\end{itemize}",
        r"Reading precision passed in both tests and retention passed in test~2, but \texttt{DA\_clean} "
        r"agreement and both paired differences failed in both tests, so the extractor was not accepted. "
        r"The main cause was missed claims (recall 0.60--0.66).",
        r"\par\medskip\textbf{Table S2.} Acceptance criteria of the rule-based claim extractor on the two "
        r"test sets.",
        table_from_file(ROOT / "paper/tables/tabA3_extractor.tex"),
        r"\par",
        r"Applied to all 44 B/C queries, the extractor gives \texttt{DA\_clean} of 0.736, 0.681, 0.143 "
        r"and 0.048 for category B and 1.000, 0.766, 0.356 and 0.168 for category C at the clean level "
        r"and at $k=0.1$, $0.3$ and $0.7$ (three-run or three-seed means, with about 6--8 of 26 B answers "
        r"and 11--13 of 18 C answers scorable per setting). The decline with perturbation matches the "
        r"annotation reference (sensitivity table in Section 5.5 of the article), but the extractor "
        r"overestimates agreement on perturbed answers. On the annotated noisy answers that both scored, "
        r"its \texttt{DA\_clean} exceeded the annotation's in five of six category-by-level cells and "
        r"equaled it in the sixth. Of the 18 noisy answers that the annotation scored and the extractor "
        r"did not, the annotation judged 17 as disagreeing with the clean forecast. These results are "
        r"therefore reported only as a supplement.",
    ]
    L.append(r"\end{document}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"写出 {OUT}；事实卡 {', '.join(FACT_CARD_IDS)}；rubric {rubric.RUBRIC_VERSION}")


if __name__ == "__main__":
    main()
