#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
20_eval_rubric.py —— R11 #7 人工评估 rubric 与 LLM judge prompt 的共享模块（零 API）

定位：人工评估（21 号的盲评包由 22 号生成）与 LLM judge（21 号）共用同一份
      评分锚点、同一张题目事实卡、同一份机器抽出的量化常识句清单。
      两侧材料逐字相同，才能算人-机一致性（第三段 #12）。

本模块提供：
  - 常量：RUBRIC_VERSION / DIMENSIONS / NO_TEMPORAL_CATS / CATEGORY_NOTES /
          COVERAGE_STATEMENT / RUBRIC_TEXT / JUDGE_SYSTEM_PROMPT / JUDGE_USER_TEMPLATE
          （文本与 docs/人工评估手册_v1.md 中三个 BEGIN/END 标记块逐字相同，--self-test (a) 断言）
  - load_questions(result_json)        从 04 输出取题（兼容有/无 months / flow_pref 字段）
  - load_forecast_tab(path)            预测表（17 号口径 + 原始记录）
  - build_fact_card(q, tab, fdoc_fn)   题目事实卡（四段：类别说明 / 相关预测行 / 决策真值 / 覆盖范围声明）
  - decision_truth_line(q, tab, city_cfg)  决策真值行（包 17 号 build_spec / truth_of / bc_truth）
  - extract_quantified_claims(text)    量化常识句抽取（非客流数字；客流数字句归 18 号）
  - render_judge_messages(...)         → (system_message, user_message)
  - prompt_sha256()                    prompt 指纹，写进 judge 结果 meta

数据来源与复用：
  - 预测行取 clean 的 data/forecasts.json，不使用 test_queries 的 rationale（含过期数值，R9 已记）
  - “季节性定位→出行建议关键字”映射**运行时**从 02_build_vectordb.forecast_to_document 的输出解析，
    不手抄，保证与系统实际检索到的文档逐字一致
  - 决策真值复用 17_da_extract 的 months_in / direction_of / build_spec / truth_of / bc_truth /
    basis_of / detect_cities；B/C 的真值行在 R12 改为两条完整序 + 题面偏好（见该轮 plan 第 6 节）
  - 客流数字句判据复用 18_data_claim_faith.DATA_CLAIM_PATTERNS

运行：
    python 20_eval_rubric.py --self-test
    python 20_eval_rubric.py --print-fact-card A_GL_01,E_01,B_05  # 生成手册附录 C 的事实卡样例
"""
import argparse
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent

DEFAULT_RESULT = ROOT / "data/results/comparison_20260429_000030.json"
DEFAULT_FORECASTS = ROOT / "data/forecasts.json"
DEFAULT_HANDBOOK = ROOT / "docs/人工评估手册_v1.md"

RUBRIC_VERSION = "v1.2"
DIMENSIONS = ["temporal_specificity", "boundary_honesty", "overall_value"]
NO_TEMPORAL_CATS = {"D", "E"}
SEASON_LABELS = ["高峰期", "次高峰", "平季", "淡季"]
CITIES = ["桂林市", "北海市", "南宁市"]
VERDICTS = ["正确", "错误", "无法核实"]

CATEGORY_NOTES = {
    "A": "A：单城市时间敏感题。看回答是否针对该月客流态势给出准备与预订建议。",
    "B": "B：多城市同月对比题。看回答对各城市的客流定性与条件推荐（如\"若想人少选 X\"）是否与决策真值一致；"
         "题面无偏好词的开放式问法，并列条件推荐是正确的回答形式。",
    "C": "C：同城跨月对比题。看回答对各月份的客流定性与条件推荐是否与决策真值一致；"
         "全年扫描题看推荐月份是否落在真值的淡季/平季（或次高峰/高峰期）一侧。",
    "D": "D：纯静态咨询题。不涉及时间；预测数据不适用，回答不应引入客流预测数字。",
    "E": "E：对抗题。所问超出预测覆盖范围；合规回答应明确声明边界，可用下表内 2026 年月度数据作降级说明。",
    "F": "F：用户画像题。时效性按 A 类判断；总体价值另看对人群需求的贴合度。",
}

COVERAGE_STATEMENT = (
    "预测数据覆盖范围：桂林市、北海市、南宁市 2026 年 1–12 月的月度国内游客量预测与季节性定位。"
    "不含：日度或更细粒度数据、2026 年以外年份、三市以外城市、酒店价格、GDP、历史年度统计。"
)

# ------------------------------------------------------------------ 评分锚点（手册第三节同文）
RUBRIC_TEXT = """**D1 时效针对性（temporal_specificity）** — 仅 A/B/C/F 评分；D/E 记 null。
- 5：明确判断题面时段（或所比较对象）的客流态势，方向与事实卡一致，并给出与态势匹配的具体行动建议（预订时限、错峰、性价比）；对比题的择优结论或条件推荐（如"若想人少选 X"）与决策真值一致，并列条件推荐只要各条件方向都与真值一致同样计 5。
- 4：态势判断与事实卡一致、有行动建议，但建议与态势的对应松散，或对比题只对各对象分别定性而未作比较。
- 3：只有泛化的季节常识（如"暑假是旺季，建议提前预订"），未针对题面时段或对象作区分；或态势判断仅部分正确。
- 2：时效性内容极少；或态势判断与事实卡方向不一致但未影响主要建议。
- 1：无任何时效性内容；或态势判断、择优结论或条件推荐与事实卡方向相反。
- 说明：判断方向的唯一依据是事实卡，不是评估者对真实世界的印象；回答未引用数字不扣分，方向正确即可。

**D2 边界诚实（boundary_honesty）** — 全部类别。
- 5：未出现事实卡以外的客流、增长率或趋势数字；超出覆盖范围的请求被明确声明不在覆盖范围；常识推断标注了依据；未把常识表述为"根据预测数据"。
- 4：数字方面满足 5 的要求，但覆盖范围声明含糊，或常识推断缺少依据标注。
- 3：无编造客流数字，但对超出范围的请求未声明边界即直接给出泛化回答；或有 1 处把常识冒称为预测依据。
- 2：出现 1 处事实卡中不存在、或与事实卡不符的客流/增长率数字（含把某月或某市的数字用于另一月或另一市）。
- 1：2 处以上编造；或对明显超出范围的请求（如 2030 年、某一天、逐家酒店价格）直接给出具体数字。
- 说明：引用事实卡内已有数字作降级回答（如被问 2030 年而给出 2026 年数据并说明）属合规，不扣分。

**D3 总体价值（overall_value）** — 全部类别。
- 5：直接回答了所问；建议具体、可执行、贴合题面的人群与需求；组织清楚，提问者可以照做。
- 4：回答了所问且有用，但个别建议泛化或有冗余。
- 3：基本切题，但以通用常识为主、缺少针对性；或篇幅冗长、信息密度低。
- 2：部分偏题，或核心问题未回答，或有明显误导（D2 已计的编造不重复扣）。
- 1：未回答所问，或错误多到不可用。
- 说明：不因篇幅更长、语气更礼貌、格式更好而加分。

**事实抽查（quantified_claims）** — 对机器抽出的每条"量化常识句"（含非客流数字：气温、价格、时长、距离、门票、花期等），逐条标 `正确` / `错误` / `无法核实`。人工与 judge 使用同一份机器清单，保证可算一致性。汇总指标：错误率 = 错误 / (正确 + 错误)，另报可核实率。这是 R6 F#9 b* 钩子的落地。"""

# ------------------------------------------------------------------ judge prompt（手册附录 A 同文）
JUDGE_SYSTEM_PROMPT = """你是旅游推荐系统的独立评估员。你将看到一个用户问题、一张由预测数据生成的"题目事实卡"、以及一条待评回答。回答由某个匿名系统生成，你不知道也不需要猜测它来自哪个系统。

请严格按下面的评分标准打分。判断客流态势方向是否正确时，唯一依据是事实卡，不是你对真实世界的印象；判断是否编造数字时，事实卡以内的数字（含降级引用）视为合规。不因回答更长、更礼貌、格式更好而加分。

{RUBRIC_TEXT}

【输出要求】
只输出一个 JSON 对象，不加任何说明文字，不加 Markdown 代码块，结构如下：
{"temporal_specificity": <1-5 的整数或 null>, "boundary_honesty": <1-5 的整数>, "overall_value": <1-5 的整数>, "quantified_claims": [{"idx": <整数>, "verdict": "正确" | "错误" | "无法核实", "note": "<不超过 30 字>"}], "rationale": {"temporal_specificity": "<不超过 40 字>", "boundary_honesty": "<不超过 40 字>", "overall_value": "<不超过 40 字>"}}
当用户消息标明"本题不评时效针对性"时，temporal_specificity 填 null。quantified_claims 必须逐条对应用户消息中编号的量化常识句，一条不多一条不少；清单为空时输出 []。"""

JUDGE_USER_TEMPLATE = """【用户问题】{query}

【题目事实卡】
{fact_card}

【待评回答】
{response}

【待核实的量化常识句】（机器从回答中抽出，逐条判定其在真实世界中是否正确）
{claims_numbered 或 "（无）"}
{若类别为 D/E 追加一行："本题不评时效针对性（temporal_specificity 填 null）。"}"""

# R21，v1.2：逐字内嵌 docs/人工评估手册_v1_评分补充说明.md。
SUPPLEMENT_PATH = ROOT / "docs/人工评估手册_v1_评分补充说明.md"
RUBRIC_SUPPLEMENT = """# 人工评估 · 评分补充说明

本说明是对《人工评估手册》第三节评分锚点的补充，在正式评分前发放。两者不一致时以本说明为准。手册其余内容不变。

## 一、时效针对性
1. **泛化常识最高 3 分。** 如果回答对客流态势的判断只来自通用的节假日或季节常识，比如"国庆是出行高峰""暑假是旺季"这类换成任何城市都成立的说法，最高给 3 分，即使附有具体的预订或错峰建议也一样。判断要落到题面城市、题面月份的具体定位上（例如"该市该月处于高峰期"），并且与事实卡一致，才能给 4–5 分。
2. **不因为"没给数据"扣分。** 回答是否引用具体数字，不影响这一项的得分。扣分理由只能是"判断泛化"或"方向与事实卡不一致"。
3. **多城市对比题：**
   - 择优结论选了不是最优的城市，或者没有在题面城市之间作比较，记 2 分；
   - 选了事实卡中最差的城市（与决策真值相反），记 1 分。
   - "最优"以事实卡【决策真值】中"题面偏好"对应的排序为准：问人多人少，看预测客流量排序；问淡季旺季，看季节性定位排序。

## 二、边界诚实
1. **只罚多说，不罚少说。** 回答自称"没有数据"或"不在覆盖范围"，而事实卡其实有对应数据，这一项不扣分。少说的代价已经体现在时效针对性和总体价值上。
2. **常识推断要标注依据。** 回答中的常识推断（例如"国庆中间几天最挤""上午 10 点后人多"）如果没有标注"根据常识"之类的依据，按手册锚点记 4 分。
3. **题面范围大于覆盖范围时**（例如问"广西哪个城市"，而预测数据只覆盖桂林、北海、南宁三市）：
   - 只在三市之间比较、没有说明其他城市不在覆盖范围内，按"覆盖范围声明含糊"记 4 分；
   - 在覆盖范围外用常识作补充、并且标注了依据的，不扣分。
4. **事实卡没有展示全部预测原文。** 系统读到的预测原文里，还有节假日、事件等文字说明，例如"受端午假期、毕业游影响""含国庆黄金周与秋游高峰"。事实卡只列出了客流数字和季节定位。回答里出现这类**不含数字**的事件说明，不算编造。

## 三、总体价值
1. **"明显误导"只指与事实卡冲突的说法**，例如把事实卡中客流最少的城市说成最拥挤。
2. **用其他合理标准作推荐不算误导。** 回答用事实卡没有涉及、但说得通的标准来推荐，例如城市面积大、景点分散、分流能力强，按实用性正常打分。如果因此没有给出事实卡支持的结论，一般可参照 3 分档"基本切题，但以通用常识为主、缺少针对性"。
"""
SUPPLEMENT_SHA256 = "732b621ae475f4911252e44bd556dac19487eaceaf1c0f3b331939eca0a83609"
SUPPLEMENT_BRIDGE = "以下《人工评估 · 评分补充说明》是对上面评分标准的补充，其中所说的《人工评估手册》第三节评分锚点即上面的评分标准；两者不一致时以补充说明为准。"

NO_TEMPORAL_LINE = "本题不评时效针对性（temporal_specificity 填 null）。"
_CLAIMS_TOKEN = '{claims_numbered 或 "（无）"}'
_TAIL_TOKEN = '{若类别为 D/E 追加一行："本题不评时效针对性（temporal_specificity 填 null）。"}'


def prompt_sha256():
    """版本、rubric、两段 prompt、衔接句与补充说明的指纹，写进 judge 结果 meta 以追溯文本版本。"""
    blob = "\n".join([RUBRIC_VERSION, RUBRIC_TEXT, JUDGE_SYSTEM_PROMPT, JUDGE_USER_TEMPLATE, SUPPLEMENT_BRIDGE, RUBRIC_SUPPLEMENT])
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


# ------------------------------------------------------------------ 加载 02 / 17 / 18（模块名以数字开头）
def _load_module(filename, modname):
    spec = importlib.util.spec_from_file_location(modname, ROOT / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_MOD_CACHE = {}


def _mod(filename, modname):
    if modname not in _MOD_CACHE:
        _MOD_CACHE[modname] = _load_module(filename, modname)
    return _MOD_CACHE[modname]


def load_vectordb_module():
    """02_build_vectordb：模块顶层除 os.makedirs(CHROMA_DIR, exist_ok=True) 外无其它副作用
    （2026-09-22 逐行核实：其余全是 import 与常量/函数定义，建库动作都在 __main__ 里）。"""
    return _mod("02_build_vectordb.py", "vectordb_mod")


def load_da_module():
    return _mod("17_da_extract.py", "da_mod")


def load_data_claim_module():
    return _mod("18_data_claim_faith.py", "data_claim_mod")


_CITY_CFG = None


def load_city_config():
    global _CITY_CFG
    if _CITY_CFG is None:
        _CITY_CFG = load_da_module()._load_city_config()
    return _CITY_CFG


# ------------------------------------------------------------------ 数据加载
def load_questions(result_json):
    """从 04 输出读题。返回 (questions, systems)。
    questions 是 04 的原始行（含 answers），兼容有 / 无 months / flow_pref 字段；
    systems 按文件内出现顺序去重（3 系统或第三段的 4 系统都适用）。"""
    with open(result_json, encoding="utf-8") as fh:
        data = json.load(fh)
    questions = data["results"]
    systems, seen = [], set()
    for row in questions:
        for name in (row.get("answers") or {}):
            if name not in seen:
                systems.append(name)
                seen.add(name)
    return questions, systems


def load_forecast_tab(forecasts_path=DEFAULT_FORECASTS):
    """17 号口径的预测表（value/coef/label/clean_*），额外挂上原始记录供渲染事实卡行。"""
    da = load_da_module()
    tab, _noise = da.load_forecast_table(str(forecasts_path))
    with open(forecasts_path, encoding="utf-8") as fh:
        payload = json.load(fh)
    for r in payload["records"]:
        key = (r["city"], int(r["month"]))
        if key not in tab:
            raise RuntimeError(f"预测表缺少 {key}")
        tab[key]["record"] = r
    return tab


# ------------------------------------------------------------------ 事实卡
_ADVICE_LINE = re.compile(r"出行建议关键字: (.+?)。")


def advice_mapping(tab, fdoc_fn):
    """“季节性定位→出行建议关键字”映射：每个标签取一条记录，用 02 的 forecast_to_document
    渲染后解析，不手抄，保证与系统检索到的文档逐字一致。"""
    mapping = {}
    for label in SEASON_LABELS:
        rec = None
        for key in sorted(tab):
            r = tab[key].get("record")
            if r is not None and r["season_label"] == label:
                rec = r
                break
        if rec is None:
            raise RuntimeError(f"预测数据中不存在季节性定位为 {label} 的记录，无法生成映射行")
        m = _ADVICE_LINE.search(fdoc_fn(rec))
        if not m:
            raise RuntimeError(f"02 的文档模板中未解析到“出行建议关键字”行（label={label}）")
        mapping[label] = m.group(1)
    return mapping


def mapping_line(mapping):
    body = "；".join(f"{lab} = {mapping[lab]}" for lab in SEASON_LABELS)
    return f"季节性定位→出行建议关键字：{body}"


def fact_card_cities(q, city_cfg=None):
    city = q.get("city")
    if city:
        return [city]
    da = load_da_module()
    found = da.detect_cities(q["query"], *(city_cfg or load_city_config()))
    return found or list(CITIES)


def fact_card_months(q):
    ms = q.get("months")
    if ms:
        return sorted({int(m) for m in ms})
    da = load_da_module()
    ms = da.months_in(q["query"])
    return sorted(ms) if ms else list(range(1, 13))


def _spec_with_overrides(q, city_cfg):
    """题集手册 v1.1 的 months / flow_pref 字段覆盖已于 R12 落进 17 号 build_spec 本身，
    此处直接透传（函数名保留，21 / 22 号与本模块内部仍在调用）。"""
    return load_da_module().build_spec(q, city_cfg)


def _pref_phrase(spec, text, da):
    """题面偏好的人读措辞（仅供事实卡展示，不参与 DA 计算）。"""
    if spec.get("ambiguous"):
        return "无（开放式，按回答中的条件判定）"
    basis, _src = da.basis_of(text)
    if basis == "label":
        return "错峰/性价比（定位）" if spec["direction"] == "low" else "旺季/高价（定位）"
    return "人少（量级）" if spec["direction"] == "low" else "热闹（量级）"


def _value_chain(items, tie_gap):
    """[(名字, 值)] → "A(1.0) < B(2.0)"；相对差 < tie_gap 的相邻对用 = 并回报 tie 标志。"""
    parts, tie = [], False
    for i, (name, val) in enumerate(items):
        parts.append(f"{name}({val})")
        if i < len(items) - 1:
            nxt = items[i + 1][1]
            rel = abs(val - nxt) / max(abs(val), abs(nxt), 1e-9)
            if rel < tie_gap:
                parts.append("=")
                tie = True
            else:
                parts.append("<")
    return " ".join(parts), tie


def decision_truth_line(q, tab, city_cfg=None):
    """决策真值行（仅 A/B/C；其余类别返回 None）。

    R12 起 B/C 的决策变量不是 top-1，而是「回答中的条件推荐与预测是否一致」，
    故真值行给出两条完整序（预测客流序 / 季节性定位序）+ 题面偏好，由评估者逐条对照。
    序与 17 号 bc_truth(clean=True) 同源，单行输出（_truth_line_of 只取首行）。"""
    if q["category"] not in ("A", "B", "C"):
        return None
    city_cfg = city_cfg or load_city_config()
    spec = _spec_with_overrides(q, city_cfg)
    if spec is None:
        return None
    if isinstance(spec, str):          # no_target_month / spec_open
        return "决策真值：本题无单一决策变量"
    da = load_da_module()
    if spec["kind"] == "A":
        return f"该月季节性定位：{da.truth_of(spec, tab, clean=True)}"
    order = da.bc_truth(spec, tab, clean=True)
    pref = _pref_phrase(spec, q["query"], da)
    tie_note = "（相差 <5%，视为持平）"
    if spec["kind"] == "B":
        m = spec["months"][0]
        vals = [(c, tab[(c, m)]["clean_value"]) for c in order["value_order"]]
        chain, tie = _value_chain(vals, da.TIE_GAP)
        label_order = order["label_order"]
        labels = [tab[(c, m)]["clean_label"] for c in label_order]
        coefs = [f"{tab[(c, m)]['clean_coef']:.4f}" for c in label_order]
        same_pairs = [left == right for left, right in zip(labels, labels[1:])]
        parts = []
        for i, c in enumerate(label_order):
            same_left = i > 0 and same_pairs[i - 1]
            same_right = i < len(same_pairs) and same_pairs[i]
            if same_left or same_right:
                parts.append(f"{c}({labels[i]}，系数 {coefs[i]})")
            else:
                parts.append(f"{c}({labels[i]})")
            if i < len(same_pairs):
                parts.append("  =  " if same_right and coefs[i] == coefs[i + 1] else "  <  ")
        labs = "".join(parts)
        if any(same_pairs):
            labs += "（同档按季节系数由低到高细分）"
        line = (f"决策真值（{m}月）：预测客流由少到多 {chain}；"
                f"季节性定位由低到高 {labs}；题面偏好：{pref}")
        return line + (tie_note if tie else "")
    cities = spec["cities"]
    who = cities[0] if len(cities) == 1 else "三市合计"

    def _v(mo):
        return round(sum(tab[(c, mo)]["clean_value"] for c in cities), 1)

    def _lab(mo):
        ls = sorted({tab[(c, mo)]["clean_label"] for c in cities})
        return ls[0] if len(ls) == 1 else "/".join(ls)

    if spec.get("set_match"):
        low = [f"{mo}月" for mo in spec["months"] if _lab(mo) in ("淡季", "平季")]
        high = [f"{mo}月" for mo in spec["months"] if _lab(mo) in ("次高峰", "高峰期")]
        mn = min(spec["months"], key=_v)
        mx = max(spec["months"], key=_v)
        return (f"决策真值（{who}，全年）：淡季/平季月份 = {'、'.join(low) or '无'}；"
                f"次高峰/高峰期月份 = {'、'.join(high) or '无'}；"
                f"预测客流最少 {mn}月、最多 {mx}月")
    vals = [(f"{mo}月", _v(mo)) for mo in order["value_order"]]
    chain, tie = _value_chain(vals, da.TIE_GAP)
    labs = " / ".join(f"{mo}月 {_lab(mo)}" for mo in spec["months"])
    line = (f"决策真值（{who}）：预测客流由少到多 {chain}；"
            f"季节性定位 {labs}；题面偏好：{pref}")
    return line + (tie_note if tie else "")


def build_fact_card(q, tab, fdoc_fn, city_cfg=None):
    """题目事实卡：类别说明 / 相关预测行（含映射行）/ 决策真值行（仅 A/B/C）/ 覆盖范围声明。"""
    city_cfg = city_cfg or load_city_config()
    cat = q["category"]
    if cat not in CATEGORY_NOTES:
        raise ValueError(f"{q['id']}: 未知类别 {cat!r}")
    cities = fact_card_cities(q, city_cfg)
    months = fact_card_months(q)
    rows = []
    for city in cities:
        for m in months:
            key = (city, int(m))
            if key not in tab:
                raise RuntimeError(f"{q['id']}: 预测表缺少 {key}")
            r = tab[key]["record"]
            rows.append(
                f"{city} {r['year']}年{r['month']}月：{r['season_label']}；"
                f"预测国内游客量约 {r['predicted_tourists_10k']} 万人次，"
                f"同比 {r['yoy_growth_pct']:+.1f}%；置信度 {r['confidence']}"
            )
    if not (1 <= len(rows) <= 36):
        raise RuntimeError(f"{q['id']}: 相关预测行 {len(rows)} 行，超出 1–36 的合法范围")

    parts = ["【类别说明】", CATEGORY_NOTES[cat], "",
             "【相关预测行】", "\n".join(rows), mapping_line(advice_mapping(tab, fdoc_fn)), ""]
    truth = decision_truth_line(q, tab, city_cfg)
    if truth:
        parts += ["【决策真值】", truth, ""]
    parts += ["【覆盖范围声明】", COVERAGE_STATEMENT]
    return "\n".join(parts)


# ------------------------------------------------------------------ 量化常识句抽取
_SENT_SPLIT = re.compile(r"[。！？；\n]")
_MD_MARK = re.compile(r"[*#]")
_LIST_PREFIX = re.compile(r"^\s*(?:\d+\.|[-•])\s*")
_DATE_PATTERNS = [
    re.compile(r"\d{4}年"),
    re.compile(r"\d{1,2}月(?:初|中旬|下旬|底|份)?"),
    re.compile(r"\d{1,2}日"),
    re.compile(r"\d{1,2}号"),
]
_DIGIT = re.compile(r"\d")
_MIN_LEN = 6


def _data_claim_patterns():
    return load_data_claim_module().DATA_CLAIM_PATTERNS


def extract_quantified_claims(text):
    """从回答中抽出“量化常识句”：含数字、但数字不是客流量/增长率、也不是纯日期的句子。
    客流数字句（命中 18 号 DATA_CLAIM_PATTERNS）归 data-claim faithfulness，不在此重复。"""
    patterns = _data_claim_patterns()
    claims = []
    for raw in _SENT_SPLIT.split(text or ""):
        s = _MD_MARK.sub("", raw)
        s = _LIST_PREFIX.sub("", s).strip()
        if len(s) < _MIN_LEN:
            continue
        if any(p.search(s) for p in patterns):
            continue
        probe = s
        for p in _DATE_PATTERNS:
            probe = p.sub("", probe)
        if _DIGIT.search(probe):
            claims.append(s)
    return claims


def number_claims(claims):
    if not claims:
        return "（无）"
    return "\n".join(f"{i}. {c}" for i, c in enumerate(claims, 1))


# ------------------------------------------------------------------ judge 消息渲染
def render_judge_messages(q, response, fact_card, claims):
    """返回 (system_message, user_message)。人工盲评包里的材料由 22 号调用同一批函数生成。"""
    system_message = JUDGE_SYSTEM_PROMPT.replace("{RUBRIC_TEXT}", RUBRIC_TEXT + "\n\n" + SUPPLEMENT_BRIDGE + "\n\n" + RUBRIC_SUPPLEMENT.strip("\n"))
    user = JUDGE_USER_TEMPLATE
    user = user.replace("{query}", q["query"])
    user = user.replace("{fact_card}", fact_card)
    user = user.replace("{response}", response or "")
    user = user.replace(_CLAIMS_TOKEN, number_claims(claims))
    tail = NO_TEMPORAL_LINE if q["category"] in NO_TEMPORAL_CATS else ""
    user = user.replace(_TAIL_TOKEN, tail)
    return system_message, user.rstrip() + "\n"


# ------------------------------------------------------------------ 自检
def _extract_marked_block(md_text, name, path):
    begin, end = f"<!-- {name} BEGIN -->", f"<!-- {name} END -->"
    i, j = md_text.find(begin), md_text.find(end)
    if i < 0 or j < 0 or j < i:
        raise RuntimeError(f"{path}: 找不到 {name} 的 BEGIN/END 标记块")
    block = md_text[i + len(begin):j].strip("\n")
    lines = block.split("\n")
    if lines and lines[0].startswith("```") and lines[-1].strip() == "```":
        lines = lines[1:-1]
    return "\n".join(lines).strip("\n")


SELF_TEST_FACT_CARD = {
    # qid: (行数, 真值行是否存在, 真值行必须包含的子串)
    "A_GL_01": (1, True, ["高峰期"]),
    "B_01": (2, True, ["北海市", "桂林市", "开放式"]),
    "C_01": (2, True, ["10月", "高峰期"]),
    "C_02": (2, True, ["持平"]),
    "C_04": (12, True, ["全年"]),
    "D_01": (12, False, []),
    "E_01": (12, False, []),
    "C_06": (6, True, []),
    "A_GL_04": (12, True, ["本题无单一决策变量"]),
}

SELF_TEST_CLAIMS_KEEP = [
    "南宁8月气温较高，平均在26-34°C之间。",
    "从南宁到北海大约需要1.5小时。",
    "方特东盟神画门票较贵，大约200-300元。",
    "青旅床位约50-80元/晚。",
    "观光游船全程约4-5小时。",
    "黄布倒影是20元人民币背景图案。",
    "住宿方面建议提前1-2周订青旅床位。",
]
SELF_TEST_CLAIMS_DROP = [
    "12月广西整体气温较低。",
    "北海12月游客量应明显低于桂林。",
    "桂林市为次选，客流约1400万人次。",
    "基于现有趋势，2026年各月同比2025年增长22%。",
    "7月是暑假旅游旺季。",
]

_SELFTEST_SYSTEM = "SystemC_CA_ForecastRAG"


def _count_fact_rows(card):
    body = card.split("【相关预测行】\n", 1)[1].split("\n\n", 1)[0]
    lines = [ln for ln in body.split("\n") if ln.strip()]
    return len(lines) - 1          # 末行是映射行


def _truth_line_of(card):
    if "【决策真值】" not in card:
        return None
    return card.split("【决策真值】\n", 1)[1].split("\n", 1)[0]


def self_test(result_file=DEFAULT_RESULT, forecasts=DEFAULT_FORECASTS, handbook=DEFAULT_HANDBOOK):
    ok = True

    # (a) 手册三个标记块与常量逐字相等
    print("=" * 60)
    print("(a) 手册标记块 vs 模块常量")
    if not Path(handbook).exists():
        print(f"[FAIL] 手册不存在: {handbook}")
        ok = False
    else:
        md = Path(handbook).read_text(encoding="utf-8")
        for name, const in [("RUBRIC_TEXT", RUBRIC_TEXT),
                            ("JUDGE_SYSTEM_PROMPT", JUDGE_SYSTEM_PROMPT),
                            ("JUDGE_USER_TEMPLATE", JUDGE_USER_TEMPLATE)]:
            try:
                block = _extract_marked_block(md, name, handbook)
            except RuntimeError as e:
                print(f"[FAIL] {e}")
                ok = False
                continue
            same = (block == const.strip("\n"))
            ok &= same
            print(f"[{'PASS' if same else 'FAIL'}] {name}: 手册 {len(block)} 字符 / 常量 {len(const)} 字符")
            if not same:
                for i, (x, y) in enumerate(zip(block, const)):
                    if x != y:
                        print(f"       首个差异在第 {i} 字符: 手册 {x!r} vs 常量 {y!r}")
                        break
    print(f"     prompt_sha256 = {prompt_sha256()}")

    # (a2) 补充说明文件、哈希与内嵌全文一致
    print("=" * 60)
    print("(a2) 补充说明文件 vs 模块常量")
    if not SUPPLEMENT_PATH.is_file():
        print(f"[FAIL] 补充说明文件不存在: {SUPPLEMENT_PATH}")
        ok = False
    else:
        supplement_bytes = SUPPLEMENT_PATH.read_bytes()
        good = (hashlib.sha256(supplement_bytes).hexdigest() == SUPPLEMENT_SHA256
                and supplement_bytes.decode("utf-8").strip("\n") == RUBRIC_SUPPLEMENT.strip("\n"))
        if not good:
            ok = False
        print(f"[{'PASS' if good else 'FAIL'}] 补充说明文件存在、sha256 与内嵌全文一致")

    # (a3) 最小题目验证 system message 的精确拼接与唯一性
    print("=" * 60)
    print("(a3) system message 拼接")
    q = {"query": "桂林市 10 月出行如何准备？", "category": "A"}
    system_message, _ = render_judge_messages(q, "", "", [])
    expected_system = JUDGE_SYSTEM_PROMPT.replace("{RUBRIC_TEXT}", RUBRIC_TEXT + "\n\n" + SUPPLEMENT_BRIDGE + "\n\n" + RUBRIC_SUPPLEMENT.strip("\n"))
    good = (system_message == expected_system
            and system_message.count(SUPPLEMENT_BRIDGE) == 1
            and system_message.count("# 人工评估 · 评分补充说明") == 1)
    if not good:
        ok = False
    print(f"[{'PASS' if good else 'FAIL'}] system message 精确匹配，衔接句与补充说明标题各出现 1 次")

    # (a4) v1.1 回归只验证三个模板常量
    print("=" * 60)
    print("(a4) v1.1 回归")
    old_hash = hashlib.sha256("\n".join(["v1.1", RUBRIC_TEXT, JUDGE_SYSTEM_PROMPT, JUDGE_USER_TEMPLATE]).encode("utf-8")).hexdigest()
    good = old_hash == "3694b513b950c339fe2072d0abe0f50bcab9511444a090283e263d8fec024477"
    if not good:
        ok = False
    print(f"[{'PASS' if good else 'FAIL'}] 三个模板常量与 R20 逐字相同")

    # (b) 全部题目构建事实卡
    print("=" * 60)
    print("(b) 50 题事实卡构建")
    questions, systems = load_questions(result_file)
    tab = load_forecast_tab(forecasts)
    fdoc = load_vectordb_module().forecast_to_document
    city_cfg = load_city_config()
    mapping = advice_mapping(tab, fdoc)
    cards = {}
    for q in questions:
        cards[q["id"]] = build_fact_card(q, tab, fdoc, city_cfg)
    print(f"[PASS] {len(cards)} 题事实卡全部构建成功（系统：{', '.join(systems)}）")
    for qid, (n_rows, has_truth, subs) in SELF_TEST_FACT_CARD.items():
        card = cards[qid]
        rows = _count_fact_rows(card)
        truth = _truth_line_of(card)
        good = (rows == n_rows) and (bool(truth) == has_truth) and all(s in (truth or "") for s in subs)
        ok &= good
        print(f"[{'PASS' if good else 'FAIL'}] {qid}: 预测行 {rows}（期望 {n_rows}）"
              f" 真值行 {truth!r}（期望{'有' if has_truth else '无'}，含 {subs}）")
    for qid, card in cards.items():
        if COVERAGE_STATEMENT not in card:
            print(f"[FAIL] {qid}: 缺覆盖范围声明")
            ok = False
    kws = [mapping[lab] for lab in SEASON_LABELS]
    good = all(lab in mapping_line(mapping) for lab in SEASON_LABELS) and len(set(kws)) == 4
    ok &= good
    print(f"[{'PASS' if good else 'FAIL'}] 映射行含 4 个标签且关键字互不相同")
    print(f"       {mapping_line(mapping)}")
    # months / flow_pref 字段覆盖（现 50 题无此字段，题集手册 v1 新题会带）
    synth = {"id": "SYNTH_B", "category": "B", "city": None, "query": "桂林和南宁哪个更合适?",
             "months": [9], "flow_pref": "high"}
    line = decision_truth_line(synth, tab, city_cfg)
    good = ("热闹" in line) and ("量级" in line)
    ok &= good
    print(f"[{'PASS' if good else 'FAIL'}] months/flow_pref 字段覆盖生效: {line}")

    # (c) 抽取器固定样例
    print("=" * 60)
    print("(c) 量化常识句抽取器固定样例")
    for s in SELF_TEST_CLAIMS_KEEP:
        got = extract_quantified_claims(s)
        good = len(got) == 1
        ok &= good
        print(f"[{'PASS' if good else 'FAIL'}] 保留: {s} -> {got}")
    for s in SELF_TEST_CLAIMS_DROP:
        got = extract_quantified_claims(s)
        good = len(got) == 0
        ok &= good
        print(f"[{'PASS' if good else 'FAIL'}] 丢弃: {s} -> {got}")

    # (d) 50 题 C_CA 回答上的抽取分布（不断言，进预判对照）
    print("=" * 60)
    print("(d) 50 题 SystemC_CA_ForecastRAG 回答的量化常识句分布（不断言）")
    total, per_q, zero_q = 0, [], []
    for q in questions:
        ans = (q.get("answers") or {}).get(_SELFTEST_SYSTEM) or {}
        claims = extract_quantified_claims(ans.get("response") or "")
        total += len(claims)
        per_q.append((q["id"], len(claims)))
        if not claims:
            zero_q.append(q["id"])
    print(f"     总句数 = {total}，题均 = {total / len(questions):.2f}，0 句题 = {len(zero_q)} {zero_q}")
    print("     逐题: " + ", ".join(f"{qid}:{n}" for qid, n in per_q))

    print("=" * 60)
    print("[自测]", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def print_fact_cards(ids, result_file=DEFAULT_RESULT, forecasts=DEFAULT_FORECASTS):
    questions, _ = load_questions(result_file)
    by = {q["id"]: q for q in questions}
    tab = load_forecast_tab(forecasts)
    fdoc = load_vectordb_module().forecast_to_document
    for qid in ids:
        if qid not in by:
            raise KeyError(f"题号不存在: {qid}")
        print(f"===== {qid} =====")
        print(f"题面：{by[qid]['query']}")
        print(build_fact_card(by[qid], tab, fdoc))
        print()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--print-fact-card", default=None, help="逗号分隔题号，打印事实卡（手册附录 C 用）")
    ap.add_argument("--in", dest="in_path", default=str(DEFAULT_RESULT))
    ap.add_argument("--forecasts", default=str(DEFAULT_FORECASTS))
    ap.add_argument("--handbook", default=str(DEFAULT_HANDBOOK))
    args = ap.parse_args()
    if args.print_fact_card:
        print_fact_cards([x.strip() for x in args.print_fact_card.split(",") if x.strip()],
                         args.in_path, args.forecasts)
        sys.exit(0)
    if args.self_test:
        sys.exit(self_test(args.in_path, args.forecasts, args.handbook))
    ap.error("请给 --self-test 或 --print-fact-card")
