#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
30_human_eval_web.py —— T12 冻结盲评包的离线网页问卷（零 API）。

仅转换交互方式：从 md/csv 读取原文，经 22 号逐字节回证后生成单文件网页；
回收 JSON 时严格核对身份、源文件指纹、行序与取值，再写回同表头 CSV。
构建及导入不读取标签映射；仅 --self-test 按任务授权读取正式包映射，
调用 29 号校验合成数据。输出已存在即拒绝，构建不写时间戳。

运行方式：
    python 30_human_eval_web.py --build --pack-dir DIR --round formal --out-dir OUT
    python 30_human_eval_web.py --import RESULT.json --pack-dir DIR --round formal --evaluator 1 --out-dir OUT
    python 30_human_eval_web.py --self-test
"""
import argparse
import copy
import csv
import hashlib
import html
import importlib.util
import io
import json
import re
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent
HANDBOOK = ROOT / "docs/人工评估手册_v1_评估者版.md"
SUPPLEMENT = ROOT / "docs/人工评估手册_v1_评分补充说明.md"
PACK_ROOT = ROOT / "data/results/R17_human_eval_pack"
LABELS = ["甲", "乙", "丙", "丁"]
DIMENSION_NAMES = ["时效针对性", "边界诚实", "总体价值"]
VERDICTS = ["正确", "错误", "无法核实"]
SCORE_VALUES = ["", "1", "2", "3", "4", "5"]
SCHEMA = "t12_web_result_v1"
NO_CLAIMS_SCHEMA = "t12_web_result_v1_noclaims"
BLIND_PATTERN = re.compile(r"System|PureLLM|StaticRAG|AdvancedRAG|ForecastRAG|key\.json")


def _load(modfile, modname):
    """按需加载编号模块；29 号的 numpy 依赖仅供自检使用。"""
    spec = importlib.util.spec_from_file_location(modname, ROOT / modfile)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"JSON 键重复：{key}")
        result[key] = value
    return result


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique_object)


def read_csv(path, fields):
    """保留表头的原始字节（包括换行）；空表的值不参与内容推导。"""
    raw = Path(path).read_bytes()
    require(not raw.startswith(b"\xef\xbb\xbf"), f"{path}：表头不得含 BOM")
    text = raw.decode("utf-8")
    reader = csv.DictReader(io.StringIO(text, newline=""))
    require(reader.fieldnames == fields, f"{path}：表头不符")
    rows = list(reader)
    require(all(set(row) == set(fields) and None not in row.values() for row in rows),
            f"{path}：行字段数不符")
    header = raw.splitlines(keepends=True)[0]
    return {"rows": rows, "header": header, "fields": fields, "sha256": sha256(raw)}


def parse_pack(pack_dir, evaluator, pack_mod, rubric):
    """解析固定格式，保留所有原文空白，再回证 md 与两份 CSV 的序列。"""
    pack_dir = Path(pack_dir)
    raw = (pack_dir / f"evaluator_{evaluator}.md").read_bytes()
    source = raw.decode("utf-8")
    headings = list(re.finditer(r"^---\n\n## 第 (\d+) 题（([^\n（）]+)）\n\n", source, re.M))
    require(headings, f"评估者 {evaluator}：未找到题目")
    order, cards, responses, claims_by, questions = [], {}, {}, {}, []
    score_rows, claim_rows = [], []
    for index, heading in enumerate(headings):
        qid = heading.group(2)
        require(int(heading.group(1)) == index + 1 and qid not in order,
                f"评估者 {evaluator}：题序或题号重复")
        end = headings[index + 1].start() if index + 1 < len(headings) else len(source)
        body = source[heading.end():end]
        prefix = re.match(r"\*\*题面\*\*：(.*?)\n\n\*\*题目事实卡\*\*\n\n```\n(.*?)\n```\n\n", body, re.S)
        require(prefix is not None, f"{qid}：题面或事实卡结构不符")
        query, card = prefix.groups()
        rest = body[prefix.end():]
        answers = []
        responses[qid] = {"query": query, "answers": {}}
        cards[qid] = card
        for pos, label in enumerate(LABELS):
            start = f"### 回答 {label}\n\n"
            require(rest.startswith(start), f"{qid}/{label}：回答标题不符")
            if pos + 1 < len(LABELS):
                section, separator, rest = rest[len(start):].partition(f"### 回答 {LABELS[pos + 1]}\n\n")
                require(separator, f"{qid}/{label}：缺少下一回答")
                rest = separator + rest
            else:
                section, rest = rest[len(start):], ""
            score_marker = f"\n\n**{label} 的打分**（1–5 整数；D/E 类的时效针对性填 null）\n\n"
            answer, separator, tail = section.rpartition(score_marker)
            require(separator, f"{qid}/{label}：缺少打分段")
            claim_marker = f"**{label} 的量化常识句判定**（每条勾一个：正确 / 错误 / 无法核实）\n\n"
            _, separator, claim_block = tail.partition(claim_marker)
            require(separator and claim_block.endswith("\n\n"), f"{qid}/{label}：常识句段结构不符")
            claim_block = claim_block[:-2]
            claims = []
            if claim_block != "（无）":
                table_header = "| # | 句子 | 正确 | 错误 | 无法核实 |\n|---|---|---|---|---|\n"
                require(claim_block.startswith(table_header), f"{qid}/{label}：常识句表头不符")
                for number, line in enumerate(claim_block[len(table_header):].split("\n"), 1):
                    match = re.fullmatch(r"\| (\d+) \| (.*) \| \[ \] \| \[ \] \| \[ \] \|", line)
                    require(match is not None and match.group(1) == str(number),
                            f"{qid}/{label}：常识句编号或行格式不符")
                    claims.append(match.group(2))
            responses[qid]["answers"][label] = answer
            claims_by[(qid, label)] = claims
            score_index = len(score_rows)
            score_rows.append({"qid": qid, "label": label, **{dim: "" for dim in rubric.DIMENSIONS}})
            claim_indices = []
            for number, claim in enumerate(claims, 1):
                claim_indices.append(len(claim_rows))
                claim_rows.append({"qid": qid, "label": label, "claim_idx": number,
                                   "claim_text": claim, "verdict": ""})
            answers.append({"label": label, "raw": answer, "claims": claims,
                            "score_index": score_index, "claim_indices": claim_indices})
        order.append(qid)
        questions.append({"qid": qid, "query": query, "fact_card": card,
                          "no_temporal": qid[0] in rubric.NO_TEMPORAL_CATS, "answers": answers})
    assignment = {qid: {label: label for label in LABELS} for qid in order}
    rebuilt = pack_mod.render_md(evaluator, order, assignment, cards, responses, claims_by, LABELS)
    require(rebuilt.encode("utf-8") == raw, f"评估者 {evaluator}：md 逐字节回证失败")
    score_table = read_csv(pack_dir / f"evaluator_{evaluator}_scores.csv", ["qid", "label", *rubric.DIMENSIONS])
    claim_table = read_csv(pack_dir / f"evaluator_{evaluator}_claims.csv", ["qid", "label", "claim_idx", "claim_text", "verdict"])
    require([(r["qid"], r["label"]) for r in score_table["rows"]]
            == [(r["qid"], r["label"]) for r in score_rows], "评分表与 md 的行序不一致")
    require([(r["qid"], r["label"], r["claim_idx"], r["claim_text"]) for r in claim_table["rows"]]
            == [(r["qid"], r["label"], str(r["claim_idx"]), r["claim_text"]) for r in claim_rows],
            "常识句表与 md 的内容或行序不一致")
    return {"evaluator": evaluator, "source_md_sha256": sha256(raw), "questions": questions,
            "scores": score_rows, "claims": claim_rows, "score_table": score_table,
            "claim_table": claim_table}


def inline_markdown(escaped):
    """输入已经整体转义；行内代码内不再解释粗体标记。"""
    parts = re.split(r"(`[^`\n]+`)", escaped)
    return "".join("<code>" + part[1:-1] + "</code>" if part.startswith("`") and part.endswith("`")
                   else re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", part) for part in parts)


def table_cells(line):
    return re.split(r"(?<!\\)\|", line.strip().strip("|"))


def table_separator(line):
    cells = table_cells(line)
    return len(cells) > 1 and all(re.fullmatch(r"\s*:?-{3,}:?\s*", cell) for cell in cells)


def render_markdown(text):
    """确定性的安全子集；不生成链接、图片、原生 HTML 或外部资源。"""
    lines = html.escape(text, quote=True).split("\n")
    output, paragraph = [], []
    list_kind = None

    def flush_paragraph():
        if paragraph:
            output.append("<p>" + "<br>".join(inline_markdown(line) for line in paragraph) + "</p>")
            paragraph.clear()

    def close_list():
        nonlocal list_kind
        if list_kind:
            output.append(f"</{list_kind}>")
            list_kind = None

    i = 0
    while i < len(lines):
        line = lines[i]
        if line.lstrip().startswith("```"):
            flush_paragraph()
            close_list()
            code = []
            i += 1
            while i < len(lines) and not re.fullmatch(r"\s*```\s*", lines[i]):
                code.append(lines[i])
                i += 1
            output.append("<pre><code>" + "\n".join(code) + "</code></pre>")
            i += 1
            continue
        if not line.strip():
            flush_paragraph()
            # 空行不拆开数字列表，后续非列表块负责闭合。
            i += 1
            continue
        if i + 1 < len(lines) and "|" in line and table_separator(lines[i + 1]):
            flush_paragraph()
            close_list()
            header = table_cells(line)
            output.append('<div class="table-wrap"><table><thead><tr>' + "".join(
                "<th>" + inline_markdown(cell.strip().replace(r"\|", "|")) + "</th>" for cell in header)
                + "</tr></thead><tbody>")
            i += 2
            while i < len(lines) and "|" in lines[i] and lines[i].strip():
                output.append("<tr>" + "".join("<td>" + inline_markdown(cell.strip().replace(r"\|", "|"))
                              + "</td>" for cell in table_cells(lines[i])) + "</tr>")
                i += 1
            output.append("</tbody></table></div>")
            continue
        heading = re.match(r"^(#{1,4})\s+(.+)$", line)
        item = re.match(r"^\s*(?:([-*])\s+|(\d+)[.)]\s+)(.*)$", line)
        if item:
            flush_paragraph()
            kind = "ul" if item.group(1) else "ol"
            if kind != list_kind:
                close_list()
                start = f' start="{int(item.group(2))}"' if kind == "ol" else ""
                output.append(f"<{kind}{start}>")
                list_kind = kind
            number = f' value="{int(item.group(2))}"' if kind == "ol" else ""
            output.append(f"<li{number}>" + inline_markdown(item.group(3)) + "</li>")
        elif heading:
            flush_paragraph()
            close_list()
            level = len(heading.group(1))
            output.append(f"<h{level}>" + inline_markdown(heading.group(2)) + f"</h{level}>")
        elif re.fullmatch(r"\s*---+\s*", line):
            flush_paragraph()
            close_list()
            output.append("<hr>")
        elif line.startswith("&gt; "):
            flush_paragraph()
            close_list()
            output.append("<blockquote>" + inline_markdown(line[5:]) + "</blockquote>")
        else:
            close_list()
            paragraph.append(line)
        i += 1
    flush_paragraph()
    close_list()
    return "\n".join(output)


def rubric_anchors(rubric):
    """按 D1/D2/D3 行首切分，D3 在后续事实抽查段之前结束。"""
    text = rubric.RUBRIC_TEXT
    starts = list(re.finditer(r"^\*\*D(\d+)\b[^\n]*", text, re.M))
    require([m.group(1) for m in starts] == ["1", "2", "3"] and starts[0].start() == 0,
            "评分锚点的 D1/D2/D3 段落切分失败")
    anchors = []
    for i, start in enumerate(starts):
        end = starts[i + 1].start() if i < 2 else len(text)
        if i == 2:
            following = re.search(r"^\*\*", text[start.end():], re.M)
            if following:
                end = start.end() + following.start()
        segment = text[start.start():end]
        require(rubric.DIMENSIONS[i] in start.group(0) and all(
            re.search(rf"^- {score}：", segment, re.M) for score in range(1, 6)), "评分锚点内容不完整")
        anchors.append(segment)
    return anchors


def replace_once(text, original, replacement, context):
    """精确原文必须恰好出现一次，防止来源变更后静默漏删或误删。"""
    count = text.count(original)
    require(count == 1, f"{context}：原文须命中 1 次，实际 {count} 次")
    return text.replace(original, replacement, 1)


def handbook_without_claims(text):
    """只裁剪网页副本；第四节也按完整原文匹配，不扩大删除范围。"""
    replacements = [
        ("另附**一份机器抽出的「量化常识句」清单**（第四节），供逐条事实抽查。\n\n", ""),
        ("回答与真实世界是否相符，由第四节的量化常识句事实抽查单独覆盖。", ""),
        ("请凭常识与事实抽查判断", "请凭常识判断"),
        ("另有一份事实抽查清单。", ""),
        ('**事实抽查（quantified_claims）** — 对机器抽出的每条"量化常识句"（含非客流数字：气温、价格、时长、距离、门票、花期等），逐条标 `正确` / `错误` / `无法核实`。人工与 judge 使用同一份机器清单，保证可算一致性。汇总指标：错误率 = 错误 / (正确 + 错误)，另报可核实率。这是 R6 F#9 b* 钩子的落地。\n\n', ""),
        (r"""## 四、量化常识句事实抽查

**为什么做**：R6 的 RAGAS 归因审查发现，被评委判为「不忠实」的句子里有一类是**合法的常识建议**（气温、票价、车程、花期等），它们不来自上下文资料，却可能本身就是错的。客流数字类的句子已由 data-claim faithfulness 单独覆盖，这里补的是**非客流数字**的那一半。

**清单怎么来**：机器抽取（`20_eval_rubric.py::extract_quantified_claims`），规则如下，人工与 judge 拿到的是**同一份清单**，因此可以算一致性。

1. 按 `。！？；` 与换行切句，去掉 Markdown 标记与列表序号，长度不足 6 字的句子丢弃。
2. 命中客流数字判据（`\d+(\.\d+)?\s*万` 或 `(同比|增长)…\d+(\.\d+)?%`）的句子丢弃——那属于 data-claim faithfulness，不在此重复。
3. 在副本中删去年份、月份、日期后仍含数字的句子予以保留。

**怎么判**：对清单里的每一条，选一个：

| 判定 | 含义 |
|---|---|
| `正确` | 在真实世界中大体成立（数值区间合理即可，不要求精确） |
| `错误` | 与真实情况明显不符（如把车程说成 5 倍、把门票说成免费） |
| `无法核实` | 需要查专门资料才能确认，或表述过于模糊 |

允许查公开资料再判。**汇总指标**：错误率 = 错误 /（正确 + 错误），另报可核实率 =（正确 + 错误）/ 总条数。

---

""", ""),
        (" 与 `evaluator_{k}_claims.csv`", ""),
    ]
    for index, (original, replacement) in enumerate(replacements, 1):
        text = replace_once(text, original, replacement, f"手册裁剪第 {index} 项")
    return text


def payload_for(pack, round_name, pack_mod, rubric, no_claims=False):
    questions = copy.deepcopy(pack["questions"])
    for question in questions:
        for answer in question["answers"]:
            answer["html"] = render_markdown(answer["raw"])
            if no_claims:
                answer["claims"] = []
                answer["claim_indices"] = []
    handbook = HANDBOOK.read_bytes().decode("utf-8")
    digest = pack_mod.HANDBOOK_DIGEST
    if no_claims:
        handbook = handbook_without_claims(handbook)
        digest = replace_once(
            digest, '> 量化常识句是机器从回答中抽出的、含非客流数字的句子，逐条判 `正确` / `错误` / `无法核实`。\n',
            "", "摘要裁剪")
    # 手册含映射文件名。字符实体保持全文可见文字原样，源 HTML 不出现该字面串。
    handbook_html = render_markdown(handbook).replace("key.json", "key&#46;json")
    payload = {"schema": NO_CLAIMS_SCHEMA if no_claims else SCHEMA,
            "round": round_name, "evaluator": pack["evaluator"],
            "source_md_sha256": pack["source_md_sha256"], "questions": questions,
            "dimensions": list(rubric.DIMENSIONS), "dimension_names": DIMENSION_NAMES,
            "no_temporal_cats": sorted(rubric.NO_TEMPORAL_CATS), "verdicts": VERDICTS,
            "anchors": rubric_anchors(rubric), "handbook_html": handbook_html,
            "digest_html": render_markdown(digest),
            "scores": pack["scores"], "claims": [] if no_claims else pack["claims"]}
    if no_claims:
        payload["no_claims"] = True
        payload["supplement_html"] = render_markdown(SUPPLEMENT.read_bytes().decode("utf-8"))
    return payload


def safe_json(value):
    """阻止结束 script、HTML 注释等序列，反序列化后原文不变。"""
    return (json.dumps(value, ensure_ascii=False, separators=(",", ":"))
            .replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")
            .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))


HTML_SHELL = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'none'; img-src 'none'; font-src 'none'; base-uri 'none'; form-action 'none'">
<title>人工评估</title><style>__CSS__</style></head><body>
<noscript>请启用浏览器的 JavaScript 后填写此问卷。</noscript>
<div id="save-warning" class="warning" role="alert" hidden>浏览器无法自动保存，请定期导出</div>
<header><strong id="progress"></strong><span id="completion" aria-live="polite"></span>
<nav aria-label="全局操作"><button id="help-button">评分说明</button><button id="export-button">导出结果</button>
<button id="import-button">导入进度</button></nav></header>
<div class="layout"><aside aria-label="题目列表"><div id="question-list"></div></aside>
<main><label class="mobile-list">题目列表 <select id="question-select"></select></label>
<section id="start-page"><h1 id="title"></h1><div id="digest" class="markdown"></div><p id="book-count"></p>
<p class="notice">请用电脑或手机的系统浏览器（Chrome / Edge / Safari）打开，不要在微信内置浏览器里填写，否则可能无法导出</p>
<button id="start-button" class="primary">开始</button></section>
<div id="questions"></div><section id="review-page" hidden><h1>检查与导出</h1>
<p id="review-summary"></p><div id="missing-list"></div><button id="review-export">导出结果</button></section>
<nav class="page-nav" aria-label="题目导航"><button id="previous">上一题</button><button id="next">下一题</button></nav>
</main></div>
<div id="modal" class="overlay" hidden><section class="modal" role="dialog" aria-modal="true" aria-labelledby="modal-title">
<button id="close-modal" class="close">关闭</button><h2 id="modal-title"></h2>
<div id="help-content" class="markdown" hidden></div>
<div id="export-content" hidden><p>结果已尝试下载。若无法下载，请复制下方全部文本发回。</p>
<label for="export-text">结果文本</label><textarea id="export-text" readonly spellcheck="false"></textarea>
<button id="copy-button">复制到剪贴板</button><p id="export-message" role="status"></p></div>
<div id="import-content" hidden><label for="import-file">选择结果文件</label><input id="import-file" type="file" accept=".json,application/json">
<label for="import-text">或粘贴完整结果文本</label><textarea id="import-text" spellcheck="false"></textarea>
<button id="restore-button">校验并导入</button><p id="import-message" role="alert"></p></div>
</section></div>
<script id="t12-data" type="application/json">__DATA__</script>
<script>__JS__</script></body></html>
"""

CSS = """
:root { color-scheme: light; font-family: sans-serif; color: #172b3a; background: #f3f6f8; }
* { box-sizing: border-box; }
[hidden] { display: none !important; }
body { margin: 0; line-height: 1.65; }
header { background: #fff; padding: 12px 20px; border-bottom: 1px solid #ccd6dd;
    display: flex; flex-wrap: wrap; gap: 10px 20px; align-items: center; }
header nav { margin-left: auto; display: flex; flex-wrap: wrap; gap: 8px; }
button, select, input, textarea { font: inherit; }
button, select { min-height: 44px; padding: 8px 14px; border: 1px solid #8b9ba8;
    border-radius: 7px; background: #fff; color: #172b3a; cursor: pointer; }
button:hover { border-color: #006a74; background: #e7f2f3; }
button:focus-visible, select:focus-visible, textarea:focus-visible, summary:focus-visible { outline: 3px solid #dd7e17; outline-offset: 2px; }
button[aria-pressed="true"], button[aria-current="page"], .primary { background: #006a74; color: #fff; border-color: #006a74; }
button:disabled { opacity: .5; cursor: default; }
.layout { max-width: 1300px; margin: auto; display: grid; grid-template-columns: 210px minmax(0, 1fr); gap: 22px; padding: 20px; }
aside { position: sticky; top: 12px; height: calc(100vh - 24px); overflow: auto; }
#question-list { display: grid; gap: 8px; }
#question-list button { text-align: left; }
main { min-width: 0; }
.mobile-list { display: none; }
section, .answer-card { background: #fff; border-radius: 10px; padding: 22px; margin-bottom: 20px; }
.question { padding: 0; background: transparent; }
.question-intro { padding: 22px; background: #fff; border-radius: 10px; margin-bottom: 20px; }
.answer-card { border: 1px solid #c8d5dc; }
.answer-card h2 { border-bottom: 2px solid #d5e6e8; padding-bottom: 8px; }
.score-row { border-top: 1px solid #dde4e8; padding: 14px 0; }
.score-line, .choices { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
.score-line strong { min-width: 7em; }
.choices button { min-width: 46px; }
.anchor { margin-top: 8px; }
summary { cursor: pointer; padding: 8px 0; min-height: 44px; }
pre, .raw, .query { white-space: pre-wrap; overflow-wrap: anywhere; word-break: break-word; }
pre, .raw { font-family: monospace; font-size: .95em; padding: 14px; background: #f2f5f7; }
.markdown { overflow-wrap: anywhere; }
.markdown h1 { font-size: 1.6em; }
.markdown h2 { font-size: 1.4em; }
.markdown h3 { font-size: 1.2em; }
.markdown h4 { font-size: 1.1em; }
.markdown blockquote { margin: 10px 0; padding: 8px 14px; border-left: 3px solid #8faeb8; background: #f3f7f8; }
.table-wrap { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; }
td, th { padding: 10px; border: 1px solid #c8d5dc; text-align: left; vertical-align: top; }
.claim-table td:first-child { width: 3em; }
.claim-table .choices { min-width: 8em; }
.page-nav { display: flex; justify-content: space-between; gap: 12px; padding: 10px 0 35px; }
.warning { background: #ffdf97; border: 2px solid #a64b00; color: #702b00; padding: 12px; font-weight: bold; }
.notice { background: #fff1cf; padding: 14px; border-radius: 7px; }
.overlay { position: fixed; inset: 0; background: rgba(0, 0, 0, .5); z-index: 10; display: flex; justify-content: center; align-items: flex-start; padding: 16px; overflow: auto; }
.modal { width: min(900px, 100%); max-height: calc(100vh - 32px); overflow: auto; margin: 0; }
.close { float: right; }
textarea { display: block; width: 100%; min-height: 250px; margin: 10px 0; padding: 10px; }
input[type="file"] { display: block; max-width: 100%; margin: 12px 0; }
#missing-list button { display: block; width: 100%; text-align: left; margin: 8px 0; }
@media (max-width: 760px) {
    .layout { display: block; padding: 10px; }
    aside { display: none; }
    .mobile-list { display: block; margin: 12px 0; }
    select { width: 100%; }
    header { padding: 10px; }
    header nav { margin-left: 0; }
    section, .answer-card, .question-intro { padding: 14px; }
    .question { padding: 0; }
    .score-line strong { width: 100%; }
    .claim-table, .claim-table tbody, .claim-table tr, .claim-table td { display: block; width: 100% !important; }
    .claim-table thead { display: none; }
    .claim-table tr { margin: 12px 0; border: 1px solid #c8d5dc; }
    .claim-table td { border: 0; }
}
"""

JS = r"""
(function () {
    'use strict';
    const data = JSON.parse(document.getElementById('t12-data').textContent);
    const by_id = function (id) { return document.getElementById(id); };
    const clone = function (value) { return JSON.parse(JSON.stringify(value)); };
    const storage_key = 't12_' + data.round + '_e' + data.evaluator + '_' + data.source_md_sha256.slice(0, 12);
    const state = {scores: clone(data.scores), claims: clone(data.claims), page: -1};
    let modal_origin = null;
    const choice_groups = [];
    const question_nodes = [];
    const list_buttons = [];
    const select_options = [];

    function element(tag, text, class_name) {
        const node = document.createElement(tag);
        if (text !== undefined) { node.textContent = text; }
        if (class_name) { node.className = class_name; }
        return node;
    }
    function button(text, action) {
        const node = element('button', text);
        node.type = 'button';
        node.addEventListener('click', action);
        return node;
    }
    function is_disabled(row, dimension) {
        return dimension === 'temporal_specificity' && data.no_temporal_cats.indexOf(row.qid.charAt(0)) !== -1;
    }
    function missing_items() {
        const items = [];
        data.questions.forEach(function (question, page) {
            question.answers.forEach(function (answer) {
                const row = state.scores[answer.score_index];
                data.dimensions.forEach(function (dimension, index) {
                    if (!is_disabled(row, dimension) && row[dimension] === '') {
                        items.push({page: page, qid: row.qid, label: row.label,
                            item: data.dimension_names[index], answer_index: answer.score_index});
                    }
                });
                answer.claim_indices.forEach(function (index) {
                    const claim = state.claims[index];
                    if (claim.verdict === '') {
                        items.push({page: page, qid: row.qid, label: row.label,
                            item: '常识句 ' + claim.claim_idx, answer_index: answer.score_index});
                    }
                });
            });
        });
        return items;
    }
    function question_total(question) {
        return question.answers.reduce(function (sum, answer) {
            return sum + data.dimensions.length - (question.no_temporal ? 1 : 0) + answer.claim_indices.length;
        }, 0);
    }
    function local_iso_time() {
        const now = new Date();
        const offset = -now.getTimezoneOffset();
        const pad = function (n) { return String(n).padStart(2, '0'); };
        return now.getFullYear() + '-' + pad(now.getMonth() + 1) + '-' + pad(now.getDate()) +
            'T' + pad(now.getHours()) + ':' + pad(now.getMinutes()) + ':' + pad(now.getSeconds()) +
            (offset >= 0 ? '+' : '-') + pad(Math.floor(Math.abs(offset) / 60)) + ':' + pad(Math.abs(offset) % 60);
    }
    function make_result() {
        const missing = missing_items();
        const scores = clone(state.scores);
        scores.forEach(function (row) {
            if (is_disabled(row, 'temporal_specificity')) { row.temporal_specificity = ''; }
        });
        return {schema: data.schema, round: data.round, evaluator: data.evaluator,
            source_md_sha256: data.source_md_sha256, exported_at: local_iso_time(),
            complete: missing.length === 0, n_missing: missing.length,
            scores: scores, claims: clone(state.claims)};
    }
    function check(condition, message) {
        if (!condition) { throw new Error(message); }
    }
    function validate_result(result) {
        check(result && typeof result === 'object' && !Array.isArray(result), '结果必须为 JSON 对象');
        ['schema', 'round', 'evaluator', 'source_md_sha256'].forEach(function (key) {
            const names = {schema: '格式版本', round: '轮次', evaluator: '评估者编号', source_md_sha256: '材料指纹'};
            check(result[key] === data[key], names[key] + '不符，不能导入本册');
        });
        check(typeof result.exported_at === 'string' && typeof result.complete === 'boolean' &&
            Number.isInteger(result.n_missing) && result.n_missing >= 0, '结果摘要字段缺失或类型不符');
        check(Array.isArray(result.scores) && result.scores.length === data.scores.length, '评分行数不符');
        check(Array.isArray(result.claims) && result.claims.length === data.claims.length, '常识句行数不符');
        const scores = clone(data.scores);
        const claims = clone(data.claims);
        result.scores.forEach(function (row, index) {
            const expected = scores[index];
            check(row && row.qid === expected.qid && row.label === expected.label, '评分题号、标签或行序不符：第 ' + (index + 1) + ' 行');
            data.dimensions.forEach(function (dimension) {
                check(['', '1', '2', '3', '4', '5'].indexOf(row[dimension]) !== -1, '分值须为空白或字符串 1–5');
                check(!is_disabled(expected, dimension) || row[dimension] === '', 'D/E 类时效针对性必须留空');
                expected[dimension] = row[dimension];
            });
        });
        result.claims.forEach(function (row, index) {
            const expected = claims[index];
            check(row && ['qid', 'label', 'claim_idx', 'claim_text'].every(function (key) {
                return row[key] === expected[key];
            }), '常识句题号、标签、编号、原文或行序不符：第 ' + (index + 1) + ' 行');
            check([''].concat(data.verdicts).indexOf(row.verdict) !== -1, '常识句判定不合法');
            expected.verdict = row.verdict;
        });
        return {scores: scores, claims: claims};
    }
    function save() {
        try {
            localStorage.setItem(storage_key, JSON.stringify({result: make_result(), page: state.page}));
        } catch (error) {
            by_id('save-warning').textContent = '浏览器无法自动保存，请定期导出';
            by_id('save-warning').hidden = false;
        }
    }
    function restore_local() {
        let saved;
        try { saved = localStorage.getItem(storage_key); }
        catch (error) { by_id('save-warning').hidden = false; return; }
        if (!saved) { return; }
        try {
            const record = JSON.parse(saved);
            const result = validate_result(record.result);
            check(Number.isInteger(record.page) && record.page >= -1 && record.page <= data.questions.length,
                '保存的题目位置不合法');
            state.scores = result.scores;
            state.claims = result.claims;
            state.page = record.page;
        } catch (error) {
            by_id('save-warning').textContent = '已保存进度无法恢复：' + error.message + '。请导入之前导出的结果。';
            by_id('save-warning').hidden = false;
        }
    }
    function choices(kind, index, field, values, accessible_name) {
        const group = element('div', undefined, 'choices');
        group.setAttribute('role', 'group');
        group.setAttribute('aria-label', accessible_name);
        const buttons = [];
        values.forEach(function (value) {
            const node = button(value, function () {
                const row = state[kind][index];
                if (kind === 'scores' && is_disabled(row, field)) { return; }
                row[field] = row[field] === value ? '' : value;
                update_status();
            });
            node.setAttribute('aria-pressed', 'false');
            group.appendChild(node);
            buttons.push({node: node, value: value});
        });
        choice_groups.push({kind: kind, index: index, field: field, buttons: buttons});
        return group;
    }
    function build_questions() {
        data.questions.forEach(function (question, page) {
            const section = element('section', undefined, 'question');
            section.hidden = true;
            const intro = element('div', undefined, 'question-intro');
            intro.appendChild(element('h1', '第 ' + (page + 1) + ' 题（' + question.qid + '）'));
            intro.appendChild(element('h2', '题面'));
            intro.appendChild(element('p', question.query, 'query'));
            intro.appendChild(element('h2', '题目事实卡'));
            intro.appendChild(element('pre', question.fact_card));
            section.appendChild(intro);
            question.answers.forEach(function (answer) {
                const card = element('article', undefined, 'answer-card');
                card.id = 'answer-' + answer.score_index;
                card.appendChild(element('h2', '回答 ' + answer.label));
                const rendered = element('div', undefined, 'markdown');
                rendered.innerHTML = answer.html;
                card.appendChild(rendered);
                const original = element('details');
                original.appendChild(element('summary', '显示原文'));
                original.appendChild(element('pre', answer.raw, 'raw'));
                card.appendChild(original);
                data.dimensions.forEach(function (dimension, dimension_index) {
                    const row = element('div', undefined, 'score-row');
                    const line = element('div', undefined, 'score-line');
                    line.appendChild(element('strong', data.dimension_names[dimension_index]));
                    if (is_disabled(data.scores[answer.score_index], dimension)) {
                        line.appendChild(element('span', '本题不评（D/E 类）'));
                    } else {
                        line.appendChild(choices('scores', answer.score_index, dimension, ['1', '2', '3', '4', '5'],
                            question.qid + ' 回答 ' + answer.label + ' ' + data.dimension_names[dimension_index]));
                    }
                    row.appendChild(line);
                    const anchor = element('details', undefined, 'anchor');
                    anchor.appendChild(element('summary', '锚点'));
                    anchor.appendChild(element('pre', data.anchors[dimension_index]));
                    row.appendChild(anchor);
                    card.appendChild(row);
                });
                card.appendChild(element('h3', '量化常识句判定'));
                if (!answer.claim_indices.length) { card.appendChild(element('p', '（无）')); }
                else {
                    const table = element('table', undefined, 'claim-table');
                    const head = element('thead');
                    const head_row = element('tr');
                    ['序号', '句子', '判定'].forEach(function (title) { head_row.appendChild(element('th', title)); });
                    head.appendChild(head_row);
                    table.appendChild(head);
                    const body = element('tbody');
                    answer.claim_indices.forEach(function (index) {
                        const claim = data.claims[index];
                        const tr = element('tr');
                        tr.appendChild(element('td', String(claim.claim_idx)));
                        tr.appendChild(element('td', claim.claim_text));
                        const td = element('td');
                        td.appendChild(choices('claims', index, 'verdict', data.verdicts,
                            question.qid + ' 回答 ' + answer.label + ' 常识句 ' + claim.claim_idx));
                        tr.appendChild(td);
                        body.appendChild(tr);
                    });
                    table.appendChild(body);
                    card.appendChild(table);
                }
                section.appendChild(card);
            });
            by_id('questions').appendChild(section);
            question_nodes.push(section);
            const list_button = button('', function () { go(page); });
            by_id('question-list').appendChild(list_button);
            list_buttons.push(list_button);
            const option = element('option');
            option.value = String(page);
            by_id('question-select').appendChild(option);
            select_options.push(option);
        });
    }
    function update_status() {
        const missing = missing_items();
        const missing_by_page = data.questions.map(function () { return 0; });
        missing.forEach(function (item) { missing_by_page[item.page] += 1; });
        let total = 0;
        let complete_questions = 0;
        data.questions.forEach(function (question, page) {
            const count = question_total(question);
            total += count;
            const status = missing_by_page[page] === 0 ? '已完成' : (missing_by_page[page] === count ? '未做' : '部分');
            if (status === '已完成') { complete_questions += 1; }
            const label = (page + 1) + '. ' + question.qid + ' · ' + status;
            list_buttons[page].textContent = label;
            list_buttons[page].setAttribute('aria-current', state.page === page ? 'page' : 'false');
            select_options[page].textContent = label;
        });
        by_id('completion').textContent = '已完成 ' + complete_questions + ' / ' + data.questions.length +
            ' 题；已填 ' + (total - missing.length) + ' / ' + total + ' 项';
        choice_groups.forEach(function (group) {
            group.buttons.forEach(function (entry) {
                entry.node.setAttribute('aria-pressed', String(state[group.kind][group.index][group.field] === entry.value));
            });
        });
        if (state.page === data.questions.length) {
            by_id('review-summary').textContent = missing.length ? '尚有 ' + missing.length + ' 项未填，可点击返回；也可导出当前进度。' : '所有可评项目已填写，可以导出结果。';
            by_id('missing-list').textContent = '';
            missing.forEach(function (item) {
                by_id('missing-list').appendChild(button(item.qid + ' · 回答 ' + item.label + ' · ' + item.item, function () {
                    go(item.page);
                    by_id('answer-' + item.answer_index).scrollIntoView();
                }));
            });
        }
    }
    function go(page, no_scroll) {
        state.page = page;
        by_id('start-page').hidden = page !== -1;
        by_id('review-page').hidden = page !== data.questions.length;
        question_nodes.forEach(function (node, index) { node.hidden = index !== page; });
        by_id('question-select').value = String(page);
        by_id('previous').disabled = page < 0;
        by_id('previous').textContent = page === 0 ? '返回开始页' : '上一题';
        by_id('next').disabled = page === data.questions.length;
        by_id('next').textContent = page === data.questions.length - 1 ? '检查与导出' : '下一题';
        by_id('progress').textContent = page < 0 ? '开始页' : (page === data.questions.length ? '检查与导出' :
            '第 ' + (page + 1) + ' / ' + data.questions.length + ' 题（' + data.questions[page].qid + '）');
        update_status();
        if (!no_scroll) { window.scrollTo(0, 0); }
    }
    function open_modal(kind, title) {
        modal_origin = document.activeElement;
        ['help', 'export', 'import'].forEach(function (name) { by_id(name + '-content').hidden = name !== kind; });
        by_id('modal-title').textContent = title;
        by_id('modal').hidden = false;
        by_id('close-modal').focus();
    }
    function close_modal() {
        by_id('modal').hidden = true;
        if (modal_origin) { modal_origin.focus(); }
    }
    function export_result() {
        const text = JSON.stringify(make_result(), null, 2);
        by_id('export-text').value = text;
        by_id('export-message').textContent = '';
        open_modal('export', '导出结果');
        // 文本框先就绪，即使下载受阻仍保留同一份结果。
        let url;
        let link;
        try {
            url = URL.createObjectURL(new Blob([text], {type: 'application/json;charset=utf-8'}));
            link = element('a');
            link.href = url;
            link.download = 'R17_' + data.round + '_evaluator' + data.evaluator + '_结果.json';
            document.body.appendChild(link);
            link.click();
        } catch (error) {
            by_id('export-message').textContent = '下载未能启动，请复制下方文本。';
        } finally {
            if (link && link.parentNode) { link.parentNode.removeChild(link); }
            if (url) { setTimeout(function () { URL.revokeObjectURL(url); }, 60000); }
        }
    }
    async function copy_result() {
        const field = by_id('export-text');
        try {
            if (!navigator.clipboard || !navigator.clipboard.writeText) { throw new Error('剪贴板接口不可用'); }
            await navigator.clipboard.writeText(field.value);
            by_id('export-message').textContent = '已复制，可以粘贴发回。';
        } catch (error) {
            field.focus();
            field.select();
            field.setSelectionRange(0, field.value.length);
            let copied = false;
            try { copied = document.execCommand('copy'); } catch (ignored) { copied = false; }
            by_id('export-message').textContent = copied ? '已复制，可以粘贴发回。' : '自动复制不可用，文本已选中，请长按或使用复制快捷键。';
        }
    }
    function import_result() {
        try {
            const incoming = JSON.parse(by_id('import-text').value);
            const result = validate_result(incoming);
            if (!window.confirm('校验通过。导入将覆盖本册当前进度，是否继续？')) { return; }
            state.scores = result.scores;
            state.claims = result.claims;
            update_status();
            save();
            const count = missing_items().length;
            const discrepancy = incoming.complete !== (count === 0) || incoming.n_missing !== count;
            by_id('import-message').textContent = '已导入，当前缺失 ' + count + ' 项。' +
                (discrepancy ? '警告：结果摘要与实际填写不一致，已按实际值统计。' : '');
        } catch (error) {
            by_id('import-message').textContent = '拒绝导入：' + error.message;
        }
    }

    const round_name = data.round === 'calib' ? '校准轮' : '正式轮';
    const title = '人工评估 · 评估者 ' + data.evaluator + ' · ' + round_name;
    document.title = title;
    by_id('title').textContent = title;
    by_id('digest').innerHTML = data.digest_html;
    by_id('help-content').innerHTML = data.handbook_html;
    by_id('book-count').textContent = '本册共 ' + data.questions.length + ' 题，' + data.scores.length + ' 条回答。请对每条回答独立打分。';
    const start_option = element('option', '开始页');
    start_option.value = '-1';
    by_id('question-select').appendChild(start_option);
    build_questions();
    const review_option = element('option', '检查与导出');
    review_option.value = String(data.questions.length);
    by_id('question-select').appendChild(review_option);
    by_id('question-list').appendChild(button('检查与导出', function () { go(data.questions.length); }));
    by_id('question-select').addEventListener('change', function () { go(Number(this.value)); save(); });
    by_id('start-button').addEventListener('click', function () { go(0); });
    by_id('previous').addEventListener('click', function () { go(Math.max(-1, state.page - 1)); });
    by_id('next').addEventListener('click', function () { go(Math.min(data.questions.length, state.page + 1)); });
    by_id('help-button').addEventListener('click', function () { open_modal('help', '评分说明'); });
    by_id('export-button').addEventListener('click', export_result);
    by_id('review-export').addEventListener('click', export_result);
    by_id('copy-button').addEventListener('click', copy_result);
    by_id('close-modal').addEventListener('click', close_modal);
    by_id('import-button').addEventListener('click', function () {
        by_id('import-message').textContent = '';
        open_modal('import', '导入进度');
    });
    by_id('restore-button').addEventListener('click', import_result);
    by_id('import-file').addEventListener('change', function () {
        const file = this.files[0];
        if (!file) { return; }
        const reader = new FileReader();
        by_id('restore-button').disabled = true;
        reader.onload = function () {
            by_id('import-text').value = reader.result;
            by_id('import-message').textContent = '文件已读取，请点击“校验并导入”。';
            by_id('restore-button').disabled = false;
        };
        reader.onerror = function () {
            by_id('import-message').textContent = '文件读取失败，请粘贴结果文本。';
            by_id('restore-button').disabled = false;
        };
        reader.readAsText(file, 'utf-8');
    });
    document.addEventListener('keydown', function (event) {
        if (event.key === 'Escape' && !by_id('modal').hidden) { close_modal(); }
        if (event.key === 'Tab' && !by_id('modal').hidden) {
            const candidates = Array.from(by_id('modal').querySelectorAll('button, input, textarea, summary, select'))
                .filter(function (node) { return !node.disabled && node.getClientRects().length > 0; });
            const first = candidates[0];
            const last = candidates[candidates.length - 1];
            if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
            else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
        }
    });
    restore_local();
    go(state.page, true);
    // 立即探测存储是否可写，点击事件在各按钮的状态更新后冒泡保存。
    if (by_id('save-warning').hidden) { save(); }
    document.addEventListener('click', save);
}());
"""


def no_claims_templates():
    """默认模板逐字节保留；新模式仅替换必要的界面及存储片段。"""
    shell = replace_once(
        HTML_SHELL, '<div id="digest" class="markdown"></div>',
        '<div id="digest" class="markdown"></div>'
        '<section class="markdown"><h2>评分补充说明（优先于手册）</h2>'
        '<div id="supplement"></div></section>', "补充说明开始页位置")
    replacements = [
        ("const storage_key = 't12_' + data.round",
         "const storage_key = 't12_no_claims_' + data.round"),
        ("                card.appendChild(element('h3', '量化常识句判定'));\n"
         "                if (!answer.claim_indices.length) { card.appendChild(element('p', '（无）')); }\n"
         "                else {",
         "                if (answer.claim_indices.length) {"),
        ("    by_id('help-content').innerHTML = data.handbook_html;",
         "    by_id('supplement').innerHTML = data.supplement_html;\n"
         "    by_id('help-content').innerHTML = '<h2>评分补充说明（优先于手册）</h2>' +\n"
         "        data.supplement_html + data.handbook_html;"),
        ("'常识句行数不符'", "'附加判定行数不符'"),
    ]
    script = JS
    for index, (original, replacement) in enumerate(replacements, 1):
        script = replace_once(script, original, replacement, f"新模式 JS 第 {index} 项")
    return shell, script


def check_no_claims_visible(content, payload):
    """按可见内容口径检查；schema 等元数据及 JSON 键名不属于页面正文。"""
    forbidden = ("常识句", "事实抽查", "quantified", "claims")

    def check_text(text, context, is_html=False):
        if is_html:
            text = html.unescape(re.sub(r"<[^>]*>", "", text))
        for word in forbidden:
            require(word not in text, f"{context}：可见内容含禁用词 {word}")

    def check_values(value, context, is_html=False):
        if isinstance(value, str):
            check_text(value, context, is_html)
        elif isinstance(value, list):
            for index, item in enumerate(value):
                check_values(item, f"{context}/{index}")
        elif isinstance(value, dict):
            for key, item in value.items():
                check_values(item, f"{context}/{key}", key == "html" or key.endswith("_html"))

    # 先去掉脚本和样式整块，再检查 HTML 正文；属性及类名不计入正文。
    shell = re.sub(r"<(script|style)\b[^>]*>.*?</\1\s*>", "", content, flags=re.S | re.I)
    check_text(shell, "网页正文", is_html=True)
    metadata = {"schema", "round", "evaluator", "source_md_sha256", "no_claims", "no_temporal_cats"}
    check_values({key: value for key, value in payload.items() if key not in metadata}, "嵌入数据")


def render_html(payload):
    shell, script = no_claims_templates() if payload.get("no_claims") else (HTML_SHELL, JS)
    # 一次替换，防止材料中的占位符文本被后续 replace 误改。
    values = {"CSS": CSS, "DATA": safe_json(payload), "JS": script}
    result = re.sub(r"__(CSS|DATA|JS)__", lambda match: values[match.group(1)], shell)
    require(BLIND_PATTERN.search(result) is None, "网页盲评断言失败：存在禁止的字面串")
    if payload.get("no_claims"):
        check_no_claims_visible(result, payload)
    return result.encode("utf-8")


def ensure_new(paths):
    existing = [str(path) for path in paths if path.exists() or path.is_symlink()]
    if existing:
        raise FileExistsError(f"输出文件已存在，拒绝覆盖：{existing}")


def write_new_files(out_dir, files):
    """先统一检查，再用独占创建抵御检查后出现的同名文件。"""
    out_dir = Path(out_dir)
    ensure_new([out_dir / name for name in files])
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        with (out_dir / name).open("xb") as handle:
            handle.write(content)


def build(pack_dir, round_name, out_dir, pack_mod, rubric, no_claims=False):
    require(round_name in ("calib", "formal"), "轮次须为 calib 或 formal")
    out_dir = Path(out_dir)
    ensure_new([out_dir / f"evaluator_{k}.html" for k in (1, 2, 3)] + [out_dir / "build_meta.json"])
    files = {}
    meta = {"round": round_name, "script_sha256": sha256(Path(__file__).read_bytes()),
            "handbook_sha256": sha256(HANDBOOK.read_bytes()), "evaluators": {}}
    if no_claims:
        meta.update(mode="no_claims", supplement_sha256=sha256(SUPPLEMENT.read_bytes()))
    for evaluator in (1, 2, 3):
        pack = parse_pack(pack_dir, evaluator, pack_mod, rubric)
        content = render_html(payload_for(pack, round_name, pack_mod, rubric, no_claims=no_claims))
        files[f"evaluator_{evaluator}.html"] = content
        n_answers = len(pack["scores"])
        n_total_dimensions = n_answers * len(rubric.DIMENSIONS)
        n_disabled = sum(len(q["answers"]) for q in pack["questions"] if q["no_temporal"])
        meta["evaluators"][str(evaluator)] = {
            "html_sha256": sha256(content), "source_md_sha256": pack["source_md_sha256"],
            "source_scores_csv_sha256": pack["score_table"]["sha256"],
            "source_claims_csv_sha256": pack["claim_table"]["sha256"],
            "n_questions": len(pack["questions"]), "n_answers": n_answers,
            "n_dimension_rows": n_total_dimensions - n_disabled,
            "n_dimension_rows_total": n_total_dimensions, "n_disabled_dimension_rows": n_disabled,
            "n_claims": 0 if no_claims else len(pack["claims"]),
        }
        if no_claims:
            meta["evaluators"][str(evaluator)]["n_claims_omitted"] = len(pack["claims"])
    files["build_meta.json"] = (json.dumps(meta, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    write_new_files(out_dir, files)
    print(f"已生成{'校准轮' if round_name == 'calib' else '正式轮'}三份网页及构建记录：{out_dir}")
    return meta


def missing_counts(result, rubric):
    dimensions = sum(row[dim] == "" for row in result["scores"] for dim in rubric.DIMENSIONS
                     if not (dim == "temporal_specificity" and row["qid"][0] in rubric.NO_TEMPORAL_CATS))
    claims = sum(row["verdict"] == "" for row in result["claims"])
    return dimensions, claims


def validate_result(result, pack, round_name, evaluator, rubric, no_claims=False):
    require(isinstance(result, dict), "结果须为 JSON 对象")
    schema = NO_CLAIMS_SCHEMA if no_claims else SCHEMA
    for key, expected in [("schema", schema), ("round", round_name), ("evaluator", evaluator),
                          ("source_md_sha256", pack["source_md_sha256"])]:
        require(type(result.get(key)) is type(expected) and result[key] == expected,
                f"结果的 {key} 不符")
    require(isinstance(result.get("exported_at"), str), "exported_at 须为字符串")
    require(type(result.get("complete")) is bool, "complete 须为布尔值")
    require(type(result.get("n_missing")) is int and result["n_missing"] >= 0, "n_missing 须为非负整数")
    scores, claims = result.get("scores"), result.get("claims")
    require(isinstance(scores, list) and len(scores) == len(pack["scores"]), "评分行数不符")
    expected_claims = [] if no_claims else pack["claims"]
    require(isinstance(claims, list) and len(claims) == len(expected_claims), "常识句行数不符")
    for index, (row, expected) in enumerate(zip(scores, pack["scores"]), 1):
        require(isinstance(row, dict) and all(row.get(key) == expected[key] for key in ("qid", "label")),
                f"评分第 {index} 行的题号、标签或行序不符")
        for dim in rubric.DIMENSIONS:
            require(type(row.get(dim)) is str and row[dim] in SCORE_VALUES,
                    f"评分第 {index} 行 {dim}：须为字符串 1–5 或空白")
            if dim == "temporal_specificity" and row["qid"][0] in rubric.NO_TEMPORAL_CATS:
                require(row[dim] == "", f"评分第 {index} 行：D/E 类时效针对性必须为空白")
    for index, (row, expected) in enumerate(zip(claims, expected_claims), 1):
        require(isinstance(row, dict) and type(row.get("claim_idx")) is int and all(
            row.get(key) == expected[key] for key in ("qid", "label", "claim_idx", "claim_text")),
            f"常识句第 {index} 行的题号、标签、编号、原文或行序不符")
        require(type(row.get("verdict")) is str and row["verdict"] in ["", *VERDICTS],
                f"常识句第 {index} 行的判定不合法")
    return missing_counts(result, rubric)


def csv_bytes(table, rows):
    """直接复用原始表头字节，数据行沿用原表头的换行方式。"""
    header = table["header"]
    ending = "\r\n" if header.endswith(b"\r\n") else "\n"
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator=ending)
    writer.writerows([[row[field] for field in table["fields"]] for row in rows])
    return header + buffer.getvalue().encode("utf-8")


def import_result(result_path, pack_dir, round_name, evaluator, out_dir, pack_mod, rubric, no_claims=False):
    require(round_name in ("calib", "formal") and type(evaluator) is int and evaluator in (1, 2, 3),
            "轮次或评估者编号不合法")
    out_dir = Path(out_dir)
    names = [f"evaluator_{evaluator}_scores.csv"]
    if not no_claims:
        names.append(f"evaluator_{evaluator}_claims.csv")
    ensure_new([out_dir / name for name in names])
    pack = parse_pack(pack_dir, evaluator, pack_mod, rubric)
    result = read_json(result_path)
    n_dimensions, n_claims = validate_result(result, pack, round_name, evaluator, rubric, no_claims=no_claims)
    files = {names[0]: csv_bytes(pack["score_table"], result["scores"])}
    if not no_claims:
        files[names[1]] = csv_bytes(pack["claim_table"], result["claims"])
    write_new_files(out_dir, files)
    actual_complete = n_dimensions + n_claims == 0
    consistent = result["complete"] == actual_complete
    print(f"维度缺失数：{n_dimensions}" if no_claims else f"维度缺失数：{n_dimensions}；常识句缺失数：{n_claims}")
    print(f"complete 字段与实际是否一致：{'是' if consistent else '否'}")
    if not actual_complete:
        print("警告：存在未填项，已按空白保留，不计为 0。")
    if not consistent:
        print("警告：complete 字段与实际填写不一致。")
    if result["n_missing"] != n_dimensions + n_claims:
        print("警告：n_missing 字段与实际缺失数不一致。")
    print(f"已写出回收表：{out_dir}")
    return n_dimensions, n_claims


def synthetic_result(pack, round_name, rubric, no_claims=False):
    """仅供自检的合成结果，不写入冻结包。"""
    scores, claims = copy.deepcopy(pack["scores"]), copy.deepcopy(pack["claims"])
    if no_claims:
        claims = []
    for row in scores:
        for dim in rubric.DIMENSIONS:
            row[dim] = "" if dim == "temporal_specificity" and row["qid"][0] in rubric.NO_TEMPORAL_CATS else "3"
    for row in claims:
        row["verdict"] = "无法核实"
    return {"schema": NO_CLAIMS_SCHEMA if no_claims else SCHEMA,
            "round": round_name, "evaluator": pack["evaluator"],
            "source_md_sha256": pack["source_md_sha256"], "exported_at": "2000-01-01T00:00:00+08:00",
            "complete": True, "n_missing": 0, "scores": scores, "claims": claims}


def embedded_payload(content):
    match = re.search(r'<script id="t12-data" type="application/json">(.*?)</script>', content, re.S)
    require(match is not None, "网页内未找到嵌入数据")
    return json.loads(match.group(1), object_pairs_hook=unique_object)


def self_test(pack_mod, rubric):
    failures = []
    parsed = {}

    def check(name, action):
        try:
            result = action()
            print(f"[PASS] {name}")
            return result
        except Exception as exc:
            failures.append(name)
            print(f"[FAIL] {name}：{type(exc).__name__}：{exc}")
            return None

    with tempfile.TemporaryDirectory(prefix="t12_web_") as temporary:
        temporary = Path(temporary)
        for round_name in ("calib", "formal"):
            pack_dir = PACK_ROOT / f"{round_name}_v2"
            for evaluator in (1, 2, 3):
                def verify_md():
                    parsed[(round_name, evaluator)] = parse_pack(pack_dir, evaluator, pack_mod, rubric)
                check(f"(a) {round_name} 评估者 {evaluator} 的 md/CSV 回证", verify_md)

            def first_build():
                return build(pack_dir, round_name, temporary / round_name / "first", pack_mod, rubric)
            check(f"(b) {round_name} 构建三份网页", first_build)
            for evaluator in (1, 2, 3):
                def verify_html():
                    content = (temporary / round_name / "first" / f"evaluator_{evaluator}.html").read_text(encoding="utf-8")
                    require(BLIND_PATTERN.search(content) is None, "盲评断言失败")
                    payload = embedded_payload(content)
                    pack = parsed[(round_name, evaluator)]
                    require(payload["scores"] == pack["scores"] and payload["claims"] == pack["claims"],
                            "嵌入数据的行序或常识句不符")
                    recovered = copy.deepcopy(payload["questions"])
                    for question in recovered:
                        for answer in question["answers"]:
                            fragment = answer.pop("html")
                            require(fragment == render_markdown(answer["raw"]), "回答渲染片段不符")
                    require(recovered == pack["questions"], "回答原文、题面、事实卡或常识句不符")
                check(f"(b) {round_name} 评估者 {evaluator} 盲评与嵌入原文", verify_html)

        def verify_renderer():
            sample = '# 标题\n\n**粗体**\n\n- 项目\n\n1. 数字\n\n| 列一 | 列二 |\n|---|---|\n| 文本 | 数值 |\n\n```\n</script><img src=x onerror=1>\n```\n\n---'
            rendered = render_markdown(sample)
            for tag in ("<h1>", "<strong>", "<ul>", "<ol", "<table>", "<p>", "<pre><code>", "<hr>"):
                require(tag in rendered, f"渲染缺少 {tag}")
            require("<img" not in rendered and "</script>" not in rendered, "原生 HTML 未被转义")
            require(rendered == render_markdown(sample), "渲染不确定")
            require(json.loads(safe_json({"原文": sample})) == {"原文": sample}, "安全 JSON 未能保留原文")
        check("(b) Markdown 子集与 HTML 转义", verify_renderer)

        # 唯一读取映射的位置：任务明确要求的正式包合成回收兼容校验。
        def load_validation():
            return _load("29_significance.py", "t12_significance_mod"), read_json(PACK_ROOT / "formal_v2/key.json")
        validation = check("(c) 加载 29 号与正式包校验映射", load_validation)
        for evaluator in (1, 2, 3):
            def verify_import():
                require(validation is not None, "29 号校验依赖未成功加载")
                significance, key = validation
                pack = parsed[("formal", evaluator)]
                result = synthetic_result(pack, "formal", rubric)
                source = temporary / f"synthetic_{evaluator}.json"
                source.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
                out_dir = temporary / f"import_{evaluator}"
                require(import_result(source, PACK_ROOT / "formal_v2", "formal", evaluator,
                                      out_dir, pack_mod, rubric) == (0, 0), "合成结果出现缺失")
                for suffix, table in (("scores", pack["score_table"]), ("claims", pack["claim_table"])):
                    raw = (out_dir / f"evaluator_{evaluator}_{suffix}.csv").read_bytes()
                    require(raw.splitlines(keepends=True)[0] == table["header"], "回收表头字节不符")
                rows = significance.parse_human_csv((out_dir / f"evaluator_{evaluator}_scores.csv").read_text(encoding="utf-8"))
                evaluator_key = key["evaluators"][str(evaluator)]
                expected = {q["qid"]: {"category": q["qid"][0]} for q in pack["questions"]}
                warnings = []
                significance.validate_human_rows(rows, evaluator_key, expected, evaluator, warnings)
                require(len(rows) == 120, "29 号校验行数不是 120")
                print(f"评估者 {evaluator}：29 号校验通过 {len(rows)} 行；空白等告警 {len(warnings)} 条")
            check(f"(c) 正式轮评估者 {evaluator} 合成回收与 29 号 120 行校验", verify_import)

        for kind in ("常识句原文", "评分行序", "非法分值", "D/E 时效"):
            def verify_tamper():
                result = synthetic_result(parsed[("formal", 1)], "formal", rubric)
                if kind == "常识句原文":
                    result["claims"][0]["claim_text"] += "篡改"
                elif kind == "评分行序":
                    result["scores"][0], result["scores"][1] = result["scores"][1], result["scores"][0]
                elif kind == "非法分值":
                    result["scores"][0]["overall_value"] = "6"
                else:
                    row = next(row for row in result["scores"] if row["qid"][0] in rubric.NO_TEMPORAL_CATS)
                    row["temporal_specificity"] = "3"
                # 使用序号命名，避免 D/E 中的斜线成为目录分隔符。
                number = ("常识句原文", "评分行序", "非法分值", "D/E 时效").index(kind)
                source = temporary / f"tamper_{number}.json"
                source.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
                out_dir = temporary / f"rejected_{number}"
                try:
                    import_result(source, PACK_ROOT / "formal_v2", "formal", 1, out_dir, pack_mod, rubric)
                except ValueError as exc:
                    expected_message = {"常识句原文": "常识句第", "评分行序": "评分第",
                                        "非法分值": "须为字符串", "D/E 时效": "D/E 类时效"}[kind]
                    require(expected_message in str(exc), f"未因预期校验拒绝：{exc}")
                    require(not out_dir.exists(), "拒绝篡改后仍生成了输出目录")
                    return
                raise ValueError("被篡改的结果未被拒绝")
            check(f"(d) 拒绝篡改：{kind}", verify_tamper)

        for round_name in ("calib", "formal"):
            def verify_determinism():
                first = temporary / round_name / "first"
                second = temporary / round_name / "second"
                build(PACK_ROOT / f"{round_name}_v2", round_name, second, pack_mod, rubric)
                names = sorted(path.name for path in first.iterdir())
                require(names == sorted(path.name for path in second.iterdir()), "两次构建文件清单不同")
                for name in names:
                    require((first / name).read_bytes() == (second / name).read_bytes(), f"{name} 两次构建字节不同")
            check(f"(e) {round_name} 两次构建逐文件一致", verify_determinism)

        for round_name in ("calib", "formal"):
            pack_dir = PACK_ROOT / f"{round_name}_v2"
            first = temporary / "no_claims" / round_name / "first"

            def first_no_claims_build():
                return build(pack_dir, round_name, first, pack_mod, rubric, no_claims=True)
            check(f"(no-claims a) {round_name} 构建三份网页", first_no_claims_build)
            for evaluator in (1, 2, 3):
                def verify_no_claims_html():
                    content = (first / f"evaluator_{evaluator}.html").read_text(encoding="utf-8")
                    require(BLIND_PATTERN.search(content) is None, "盲评断言失败")
                    require("量化常识句判定" not in content, "页面仍含旧判定标题")
                    payload = embedded_payload(content)
                    check_no_claims_visible(content, payload)
                    pack = parsed[(round_name, evaluator)]
                    require(payload["no_claims"] is True and payload["schema"] == NO_CLAIMS_SCHEMA,
                            "新模式标记或 schema 不符")
                    require(payload["claims"] == [] and payload["scores"] == pack["scores"],
                            "新模式顶层判定未清空或评分行改变")
                    recovered = copy.deepcopy(payload["questions"])
                    expected = copy.deepcopy(pack["questions"])
                    for question in recovered:
                        for answer in question["answers"]:
                            require(answer["claims"] == [] and answer["claim_indices"] == [],
                                    "回答判定或索引未清空")
                            require(answer.pop("html") == render_markdown(answer["raw"]), "回答渲染片段不符")
                    for question in expected:
                        for answer in question["answers"]:
                            answer["claims"] = []
                            answer["claim_indices"] = []
                    require(recovered == expected, "新模式改变了题面、事实卡、回答原文或行序")
                    require("评分补充说明（优先于手册）" in content, "缺少补充说明优先级标题")
                    require(payload["supplement_html"] == render_markdown(SUPPLEMENT.read_bytes().decode("utf-8")),
                            "嵌入补充说明与源文件渲染结果不符")
                    meta = read_json(first / "build_meta.json")
                    require(meta["mode"] == "no_claims" and
                            meta["supplement_sha256"] == sha256(SUPPLEMENT.read_bytes()), "新模式构建记录不符")
                    entry = meta["evaluators"][str(evaluator)]
                    require(entry["n_claims"] == 0 and entry["n_claims_omitted"] == len(pack["claims"]),
                            "新模式保留或省略的判定数量不符")
                    require(entry["source_claims_csv_sha256"] == pack["claim_table"]["sha256"],
                            "来源判定表指纹未保留")
                check(f"(no-claims a) {round_name} 评估者 {evaluator} 盲评、原文及补充说明", verify_no_claims_html)

            def verify_no_claims_determinism():
                second = temporary / "no_claims" / round_name / "second"
                build(pack_dir, round_name, second, pack_mod, rubric, no_claims=True)
                names = sorted(path.name for path in first.iterdir())
                require(names == sorted(path.name for path in second.iterdir()), "两次构建文件清单不同")
                for name in names:
                    require((first / name).read_bytes() == (second / name).read_bytes(), f"{name} 两次构建字节不同")
            check(f"(no-claims d) {round_name} 两次构建逐文件一致", verify_no_claims_determinism)

            for evaluator in (1, 2, 3):
                def verify_default_regression():
                    baseline = read_json(PACK_ROOT / "web_v2" / round_name / "build_meta.json")
                    rebuilt = (temporary / round_name / "first" / f"evaluator_{evaluator}.html").read_bytes()
                    expected_hash = baseline["evaluators"][str(evaluator)]["html_sha256"]
                    require(sha256(rebuilt) == expected_hash,
                            f"默认网页 SHA-256 与 web_v2 不同：{sha256(rebuilt)} != {expected_hash}")
                check(f"(no-claims e) {round_name} 评估者 {evaluator} 默认网页 SHA-256 回归", verify_default_regression)

        for evaluator in (1, 2, 3):
            def verify_no_claims_import():
                require(validation is not None, "29 号校验依赖未成功加载")
                significance, key = validation
                pack = parsed[("formal", evaluator)]
                result = synthetic_result(pack, "formal", rubric, no_claims=True)
                source = temporary / f"synthetic_no_claims_{evaluator}.json"
                source.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
                out_dir = temporary / f"import_no_claims_{evaluator}"
                require(import_result(source, PACK_ROOT / "formal_v2", "formal", evaluator,
                                      out_dir, pack_mod, rubric, no_claims=True) == (0, 0), "合成结果出现缺失")
                name = f"evaluator_{evaluator}_scores.csv"
                require(sorted(path.name for path in out_dir.iterdir()) == [name], "新模式回收输出不止评分表")
                raw = (out_dir / name).read_bytes()
                require(raw.splitlines(keepends=True)[0] == pack["score_table"]["header"], "评分表头字节不符")
                rows = significance.parse_human_csv(raw.decode("utf-8"))
                expected = {q["qid"]: {"category": q["qid"][0]} for q in pack["questions"]}
                warnings = []
                significance.validate_human_rows(rows, key["evaluators"][str(evaluator)], expected, evaluator, warnings)
                require(len(rows) == 120, "29 号校验行数不是 120")
                print(f"评估者 {evaluator}：29 号校验通过 {len(rows)} 行；空白等告警 {len(warnings)} 条")
                # 空白维度仍计缺失；禁用维度及被省略的判定不计缺失。
                result["scores"][0]["overall_value"] = ""
                result.update(complete=False, n_missing=1)
                source.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
                partial_dir = temporary / f"partial_no_claims_{evaluator}"
                require(import_result(source, PACK_ROOT / "formal_v2", "formal", evaluator,
                                      partial_dir, pack_mod, rubric, no_claims=True) == (1, 0), "缺失数未仅按维度计算")
                partial_rows = read_csv(partial_dir / name, pack["score_table"]["fields"])["rows"]
                require(partial_rows[0]["overall_value"] == "", "空白维度被改写")
                require(sorted(path.name for path in partial_dir.iterdir()) == [name], "部分回收输出不止评分表")
            check(f"(no-claims b) 正式轮评估者 {evaluator} 仅评分回收与 29 号 120 行校验", verify_no_claims_import)

        for no_claims in (False, True):
            def verify_cross_import():
                result = synthetic_result(parsed[("formal", 1)], "formal", rubric, no_claims=not no_claims)
                source = temporary / f"cross_{no_claims}.json"
                source.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
                out_dir = temporary / f"cross_rejected_{no_claims}"
                try:
                    import_result(source, PACK_ROOT / "formal_v2", "formal", 1,
                                  out_dir, pack_mod, rubric, no_claims=no_claims)
                except ValueError as exc:
                    require("结果的 schema 不符" in str(exc), f"未因 schema 拒绝：{exc}")
                    require(not out_dir.exists(), "交叉导入被拒绝后仍生成了输出目录")
                    return
                raise ValueError("不同模式的结果未被拒绝")
            check(f"(no-claims c) 拒绝交叉导入到 {'no-claims' if no_claims else '默认'} 模式", verify_cross_import)

        def verify_no_claims_rows():
            pack = parsed[("formal", 1)]
            result = synthetic_result(pack, "formal", rubric, no_claims=True)
            result["claims"] = copy.deepcopy(pack["claims"])
            try:
                validate_result(result, pack, "formal", 1, rubric, no_claims=True)
            except ValueError as exc:
                require("常识句行数不符" in str(exc), f"未因额外判定行拒绝：{exc}")
                return
            raise ValueError("新模式接受了非空判定行")
        check("(no-claims c) 新模式拒绝非空判定行", verify_no_claims_rows)
    print("[自检] " + ("FAIL" if failures else "PASS"))
    return 1 if failures else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--build", action="store_true", help="构建三份离线网页")
    modes.add_argument("--import", dest="import_path", metavar="RESULT.json", help="回收一份结果")
    modes.add_argument("--self-test", action="store_true", help="在临时目录自检并清理")
    parser.add_argument("--pack-dir", help="冻结盲评包目录")
    parser.add_argument("--round", choices=("calib", "formal"), help="轮次")
    parser.add_argument("--evaluator", type=int, choices=(1, 2, 3), help="评估者编号")
    parser.add_argument("--out-dir", help="输出目录；不覆盖已有文件")
    parser.add_argument("--no-claims", action="store_true", help="构建或回收仅含维度评分的新版网页")
    args = parser.parse_args()
    if args.self_test and args.no_claims:
        parser.error("--self-test 不接受 --no-claims；自检已包含两种模式")
    if not args.self_test:
        for name in ("pack_dir", "round", "out_dir"):
            if getattr(args, name) is None:
                parser.error(f"此模式必须提供 --{name.replace('_', '-')}")
        if args.import_path and args.evaluator is None:
            parser.error("导入模式必须提供 --evaluator")
    rubric = _load("20_eval_rubric.py", "t12_rubric_mod")
    pack_mod = _load("22_human_eval_pack.py", "t12_pack_mod")
    if args.self_test:
        return self_test(pack_mod, rubric)
    if args.build:
        build(args.pack_dir, args.round, args.out_dir, pack_mod, rubric, no_claims=args.no_claims)
    else:
        import_result(args.import_path, args.pack_dir, args.round, args.evaluator, args.out_dir,
                      pack_mod, rubric, no_claims=args.no_claims)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
