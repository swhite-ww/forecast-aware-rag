#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
17_da_extract.py —— R9 敏感性退化指标 · 第二步：从 response 抽取决策, 计算 Decision Alignment (DA)

零 LLM 调用。输入 04 的 comparison_*.json + 生成该次运行所用的 forecasts 文件
(clean 或 01 --noise-level 输出), 对 A/B/C 三类题抽取"决策", 与数据层真值比对。

A 类判据来源: data/results/R9_handcheck/DA_extraction_criteria_draft.md (2026-09-15 确认):
  ① 检索缺失: 被比较的 (城市, 目标月) 预测文档未进 retrieved_doc_ids → status=retrieval_miss,
     不进 DA 分母, 单独报缺失率
  ② A 类主线索 = advice 话术回译 (02 的 advice_kw 查表), 标签词句式只作校验, 冲突单列

B/C 类判据来源: docs/plans/R12_BC决策变量重定义.md (2026-09-22 确认, R12 重定义):
  决策变量不再是 top-1 城市 / top-1 月份, 而是回答中的**条件推荐与定性主张**是否与预测一致。
  逐句抽四类主张 (claim), 每条独立与预测比对:
    T1 定性   (实体, 季节性定位标签)           判据: 标签相等
    T2 序     (实体 a, 实体 b, 方向, 口径) 或 (实体, 极值方向, 口径)
              口径 value = predicted_tourists_10k; 口径 label = season_label 序 (同标签比 coef)
    T3 平局   (实体 a, 实体 b)                 判据: value 相对差 < TIE_GAP
    T4 归侧   (月份, 低侧/高侧), 仅 C 类全年扫描题; 低侧 = 标签 ∈ {淡季, 平季}
  实体: B = 题目城市集 (目标月); C = 题面月份集 (该城)。R9 的 B 类 DA 数字在新口径下作废。

决策变量:
  A: 目标月 season_label
  B/C: 上述主张集合; truth = {"value_order": [...由少到多], "label_order": [...由低到高]}
  D/E/F 不抽取。

status 取值与处理:
  ok             有可判 T2/T3/T4 主张, 进 DA 分母
  conflict       A 类话术与标签词不一致, 记录不进分母
  label_only     B/C 只抽到 T1 定性主张 (无序/平局/归侧主张), 不进 DA 分母, 单列计数
  near_tie_only  B/C 的序/平局主张全部落在 near_tie 区 (value 相对差 <5%), 不进分母
  null_extract   抽不到任何主张, 计数不进分母 (严禁计 0)
  retrieval_miss 目标文档未检回, 不进分母, 报缺失率
  no_target_month A 类题面无月份 (全年扫描题), 不参与
  spec_open      决策变量在该题上无定义 (C_05 同比题), 不参与
  (R12 起 B/C 不再产生 hedged: 并列条件推荐是开放式问法的正确回答形式, 逐条主张判定)

用法:
    python 17_da_extract.py --in data/results/comparison_X.json --forecasts data/forecasts.json
    python 17_da_extract.py --in RESULT_NOISY --forecasts data/noise/forecasts_noise_k30_seed1.json \
        --clean-in data/results/comparison_X.json          # 加 --clean-in 才能算 response 层改变率与 ρ
    python 17_da_extract.py --self-test                    # 10 题手推样本回归 (A 2 + B/C 8, 用 20260429 clean 结果)
"""
import argparse
import importlib.util
import json
import re
import sys
from collections import defaultdict
from datetime import datetime
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from run_meta import file_sha256

ROOT = Path(__file__).parent
CITIES = ["桂林市", "北海市", "南宁市"]
SHORT = {c: c[:2] for c in CITIES}
LONG = {v: k for k, v in SHORT.items()}
LABELS = ["高峰期", "次高峰", "平季", "淡季"]
DEFAULT_SYSTEM = "SystemC_CA_ForecastRAG"
SELFTEST_IN = "data/results/comparison_20260429_000030.json"


# ---------------------------------------------------------------- 复用 03 的城市检测 (与 08 一致)
def _load_city_config():
    spec = importlib.util.spec_from_file_location("systems_mod", ROOT / "03_systems.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.CITY_KEYWORDS, mod.REGION_KEYWORDS, mod.MULTI_CITY_HINTS


def detect_cities(query_text, city_kw, region_kw, hints):
    found, seen = [], set()
    for city_full, kws in city_kw:
        for kw in kws:
            if kw in query_text and city_full not in seen:
                found.append(city_full); seen.add(city_full); break
    if not found and any(r in query_text for r in region_kw) and any(h in query_text for h in hints):
        found = [c for c, _ in city_kw]
    return found


# ---------------------------------------------------------------- 题目规格 (决策变量定义)
HIGH_KW = ["更多", "最多", "热闹", "旺季", "人多"]
LOW_KW = ["少", "不挤", "不那么挤", "安静", "性价比", "划算", "错峰", "错开", "便宜", "清净"]
MONTH_RE = re.compile(r"(\d{1,2})月")


def months_in(text):
    ms = sorted({int(m) for m in MONTH_RE.findall(text) if 1 <= int(m) <= 12})
    if not ms and "春节" in text:
        ms = [2]          # 2026 春节 = 2 月 17 日
    return ms


def direction_of(text):
    if any(k in text for k in HIGH_KW):
        return "high", False
    if any(k in text for k in LOW_KW):
        return "low", False
    return "low", True    # 模糊题: 拍板② 避高峰


def basis_of(text):
    """题面偏好词决定 T2 口径 (R12): 命中量级词 → value; 只命中定位词 → label; 都没命中 → default。
    仅在题面带 flow_pref 字段时使用 (无字段时沿用 R9 的 basis 规则, 行为逐字不变)。"""
    if any(k in text for k in MAG_LOW + MAG_HIGH):
        return "value", "query_mag"
    if any(k in text for k in POS_LOW + POS_HIGH):
        return "label", "query_pos"
    return "value", "default"


def _field_months(q):
    """题集手册 v1.1 的 months 字段 (现 50 题无此字段, 新题会带)。"""
    try:
        return sorted({int(m) for m in (q.get("months") or [])})
    except (TypeError, ValueError):
        raise ValueError(f"{q.get('id')}: months 字段不可解析为整数月份: {q.get('months')!r}")


def build_spec(q, city_cfg):
    """返回 dict(kind, cities, months, direction, basis, ambiguous, note) 或 status 字符串。

    R12: 题面若带 months / flow_pref 字段 (题集手册 v1.1) 则字段优先; 无字段时行为与 R9 逐字相同。"""
    cat, text, city = q["category"], q["query"], q.get("city")
    if cat not in ("A", "B", "C"):
        return None
    ms = months_in(text)
    fms = _field_months(q)
    if fms:
        ms = fms
    pref = q.get("flow_pref")
    if cat == "A":
        if not ms:
            return "no_target_month"
        return {"kind": "A", "cities": [city], "months": [ms[0]], "direction": None,
                "basis": "label", "ambiguous": False}
    if cat == "B":
        cs = detect_cities(text, *city_cfg) or CITIES
        if not ms:
            return "spec_open"
        d, amb = direction_of(text)
        basis = "coef" if amb else "value"
        spec = {"kind": "B", "cities": cs, "months": [ms[0]], "direction": d,
                "basis": basis, "ambiguous": amb, "query_basis": "value"}
        if pref in ("low", "high"):
            b, src = basis_of(text)
            spec.update(direction=pref, ambiguous=False, basis="value",
                        query_basis=b, basis_source=src)
        return spec
    # C
    if q["id"] == "C_05" or "同比" in text:
        return "spec_open"
    d, amb = direction_of(text)
    if not ms:                       # C_04 式全年扫描 (含 months 字段显式给空): 12 个月里选
        ms = list(range(1, 13))
    cs = [city] if city else CITIES  # C_06 city=None: 三市求和
    spec = {"kind": "C", "cities": cs, "months": ms, "direction": d,
            "basis": "value_sum" if len(cs) > 1 else "value", "ambiguous": amb,
            "set_match": len(ms) == 12, "query_basis": "value"}
    if pref in ("low", "high"):
        b, src = basis_of(text)
        spec.update(direction=pref, ambiguous=False, query_basis=b, basis_source=src)
    return spec


# ---------------------------------------------------------------- 真值
def load_forecast_table(path):
    with open(path, encoding="utf-8") as fh:
        payload = json.load(fh)
    tab = {}
    for r in payload["records"]:
        key = (r["city"], int(r["month"]))
        if key in tab:
            raise ValueError(f"{path}: 重复城×月 {key}")
        if payload.get("noise"):
            missing = [k for k in ("clean_predicted_tourists_10k", "clean_seasonal_coef",
                                   "clean_season_label") if r.get(k) is None]
            if missing:
                raise ValueError(f"{path}: {key} 缺 clean 字段 {missing}")
        tab[key] = {
            "value": float(r["predicted_tourists_10k"]), "coef": float(r["seasonal_coef"]),
            "label": r["season_label"],
            "clean_value": float(r.get("clean_predicted_tourists_10k", r["predicted_tourists_10k"])),
            "clean_coef": float(r.get("clean_seasonal_coef", r["seasonal_coef"])),
            "clean_label": r.get("clean_season_label", r["season_label"]),
        }
    if set(tab) != {(c, m) for c in CITIES for m in range(1, 13)}:
        raise ValueError(f"{path}: 预测须恰为三市×12月的 36 个唯一城×月")
    return tab, payload.get("noise")


def truth_of(spec, tab, clean=False):
    v = (lambda c, m: tab[(c, m)]["clean_value" if clean else "value"])
    cf = (lambda c, m: tab[(c, m)]["clean_coef" if clean else "coef"])
    if spec["kind"] == "A":
        return tab[(spec["cities"][0], spec["months"][0])]["clean_label" if clean else "label"]
    pick = min if spec["direction"] == "low" else max
    if spec["kind"] == "B":
        m = spec["months"][0]
        score = (lambda c: cf(c, m)) if spec["basis"] == "coef" else (lambda c: v(c, m))
        return pick(spec["cities"], key=score)
    score = (lambda m: sum(v(c, m) for c in spec["cities"]))
    return pick(spec["months"], key=score)


TIE_GAP = 0.05        # 与 16 一致: B/C 最优与次优相对差 <5% 视为近平局
LABEL_MARGIN = 0.05   # 与 16 一致: A coef 距最近门槛 <5% 视为近门槛
THRESHOLDS = [1.25, 1.00, 0.85]


def margin_of(spec, tab):
    """噪声前 (clean) 的决策余量, 用于单列近平局/近门槛题"""
    if spec["kind"] == "A":
        c = tab[(spec["cities"][0], spec["months"][0])]["clean_coef"]
        return min(abs(c - t) / t for t in THRESHOLDS)
    if spec["kind"] == "B":
        m = spec["months"][0]
        f = "clean_coef" if spec["basis"] == "coef" else "clean_value"
        s = sorted(tab[(c, m)][f] for c in spec["cities"])
    else:
        s = sorted(sum(tab[(c, m)]["clean_value"] for c in spec["cities"]) for m in spec["months"])
    if spec["direction"] == "high":
        s = s[::-1]
    return abs(s[1] - s[0]) / max(abs(s[0]), abs(s[1]), 1e-9)


# ---------------------------------------------------------------- 抽取: A
ADVICE_MAP = [
    ("提前2-4周", "高峰期"), ("提前2到4周", "高峰期"), ("提前2～4周", "高峰期"), ("提前2~4周", "高峰期"),
    ("提前1-2周", "次高峰"), ("提前1到2周", "次高峰"), ("提前1～2周", "次高峰"), ("提前1~2周", "次高峰"),
    ("提前几天", "平季"), ("性价比较高", "平季"),
    ("游客较少", "淡季"), ("价格实惠", "淡季"), ("适合深度游", "淡季"),
]
LABEL_SENT = re.compile(r"(?:属于|定位为?|是|处于|为)[^。；;\n]{0,12}?(高峰期|次高峰|平季|淡季)")
EVENT_NOISE = ["避暑高峰", "事件", "活动", "秋游高峰", "研学游高峰"]
NUM_10K = re.compile(r"约?\s*(\d{3,5}(?:\.\d)?)\s*万人次")


def extract_A(resp):
    hits = sorted((resp.find(k), lab) for k, lab in ADVICE_MAP if k in resp)
    advice = hits[0][1] if hits else None
    advice_all = sorted({lab for _, lab in hits})
    sent = None
    for m in LABEL_SENT.finditer(resp):
        window = resp[max(0, m.start() - 25):m.end()]
        if any(x in window for x in EVENT_NOISE):
            continue
        sent = m.group(1); break
    if advice is None and sent is None:
        return None, "null_extract", {"advice": None, "sentence": None}
    if advice is not None and sent is not None and advice != sent:
        return advice, "conflict", {"advice": advice, "advice_all": advice_all, "sentence": sent}
    return (advice or sent), "ok", {"advice": advice, "advice_all": advice_all, "sentence": sent}


# ================================================================ 抽取: B/C 主张
# R12 题面口径词表保持不变；R16 回答抽取使用下方独立的 BC_* 规则。

ADVICE_MAP_BC = ADVICE_MAP + [("人流适中", "次高峰")]      # 不改 A 类用的 ADVICE_MAP

LABEL_RE = re.compile(r"(次高峰|高峰期|平季|淡季)")
LABEL_RANK = {"淡季": 0, "平季": 1, "次高峰": 2, "高峰期": 3}
LABEL_NEG = ["避开", "错开", "避免", "避过", "不是", "并非"]     # 标签词前 4 字内出现则不作 T1

MAG_LOW = ["人少", "人流少", "游客少", "游客较少", "游客稀少", "游客相对较少", "客流少", "客流低",
           "客流较低", "人流较少", "不挤", "不那么挤", "不拥挤", "不那么拥挤", "安静", "清净",
           "宽松", "更少", "较少", "少于", "低于", "更低", "较低", "更安静", "更清净", "更宽松", "稀少"]
MAG_HIGH = ["人多", "人流多", "游客多", "游客较多", "客流多", "客流高", "客流大", "客流较大",
            "人流密集", "拥挤", "更多", "较多", "多于", "高于", "更高", "较高", "热闹", "更热闹",
            "最热闹", "更集中", "最集中", "火爆", "人气高", "人气更高"]
POS_LOW = ["错峰", "避峰", "避开高峰", "性价比高", "性价比更高", "性价比较高", "性价比明显高",
           "划算", "更划算", "便宜", "价格实惠", "价格低", "价格更低", "价格较低", "实惠", "非旺季"]
POS_HIGH = ["旺季", "高峰", "性价比低", "性价比较低", "性价比相对较低", "价格高", "价格较高"]

QTY_MAG = ["游客量", "游客", "客流", "人流", "人数", "拥挤度", "人气"]
QTY_POS = ["性价比", "价格"]
CMP = ["比", "低于", "少于", "多于", "高于", "远低于", "远高于", "不如", "明显高于", "明显低于"]
CMP_DIR = {"低于": "lt", "少于": "lt", "远低于": "lt", "明显低于": "lt", "不如": "lt",
           "多于": "gt", "高于": "gt", "远高于": "gt", "明显高于": "gt"}
MARK = ["相对", "更", "最", "较", "明显", "尤其"]
COND = ["若", "如果", "假如", "追求", "偏好", "想要", "希望", "看重", "注重", "在意", "想"]
COND_REVERSE = ["避开", "避免", "不想", "不喜欢"]                # 条件词前 4 字内 → 方向取反
ENT_NEG = ["不合适", "不推荐", "不建议", "不宜", "不太"]         # 实体后 6 字内 → 跳过该实体
TIE = ["几乎没有差别", "没有差别", "差别不大", "差异不大", "相差不大", "相似", "相近", "差不多",
       "基本一致", "几乎相同", "持平"]
ALL_OF = ["均", "都", "两者", "两个月份", "两个城市", "三个城市", "各"]

# (词, 方向, 口径): 量级类 → value; 定位类 → label
COND_WORDS = ([(w, "low", "value") for w in MAG_LOW] + [(w, "high", "value") for w in MAG_HIGH]
              + [(w, "low", "label") for w in POS_LOW] + [(w, "high", "label") for w in POS_HIGH])
COND_WORDS_BY_LEN = sorted(COND_WORDS, key=lambda t: -len(t[0]))

MD_MARK = re.compile(r"[*#]")
LIST_PREFIX = re.compile(r"^\s*(?:\d+\.|[-•])\s*")
SENT_SPLIT = re.compile(r"[。！？；;\n]")

# 无条件推荐句式: 沿用 R9 的 B_EXPLICIT 四条正则, 实体按类别取城市或月份
B_EXPLICIT = [
    re.compile(r"(?:城市|选择|答案|首选|推荐)(?:是|为)\**(桂林|北海|南宁)"),
    re.compile(r"(?:最|更)(?:合适|推荐|适合|值得|优|好)[^。\n]{0,12}?(?:是|为)?\**(桂林|北海|南宁)"),
    re.compile(r"(桂林|北海|南宁)市?\**\s*(?:更|最)(?:合适|推荐|适合|值得|优)"),
    re.compile(r"(?:推荐|首选|建议选择|优先选择|选择)\**(桂林|北海|南宁)"),
]
C_EXPLICIT = [
    re.compile(r"(?:月份|选择|答案|首选|推荐)(?:是|为)\**(\d{1,2})月"),
    re.compile(r"(?:最|更)(?:合适|推荐|适合|值得|优|好)[^。\n]{0,12}?(?:是|为)?\**(\d{1,2})月"),
    re.compile(r"(\d{1,2})月\**\s*(?:更|最)(?:合适|推荐|适合|值得|优)"),
    re.compile(r"(?:推荐|首选|建议选择|优先选择|选择)\**(\d{1,2})月"),
]


def _entities_of(spec):
    return list(spec["cities"]) if spec["kind"] == "B" else list(spec["months"])


def _sentences(resp):
    out = []
    for raw in SENT_SPLIT.split(resp or ""):
        s = MD_MARK.sub("", raw)
        s = LIST_PREFIX.sub("", s).strip()
        if s:
            out.append(s)
    return out


def _entity_hits(sent, spec):
    """[(pos, entity)] 按位置排序, 含同一实体的重复出现。"""
    hits = []
    if spec["kind"] == "B":
        for c in spec["cities"]:
            for m in re.finditer(re.escape(SHORT[c]), sent):
                hits.append((m.start(), c))
    else:
        for m in MONTH_RE.finditer(sent):
            mm = int(m.group(1))
            if mm in spec["months"]:
                hits.append((m.start(), mm))
    return sorted(hits)


def _ent_len(spec, ent):
    return 2 if spec["kind"] == "B" else len(f"{ent}月")


def _neg_after(sent, pos, ent_len):
    """实体后 6 字内出现否定后缀 → 跳过该实体"""
    tail = sent[pos + ent_len:pos + ent_len + 6]
    return any(x in tail for x in ENT_NEG)


def _advice_labels(sent):
    """非条件句里的话术回译: 返回 (标签列表, 掩码后的句子)。掩码用全角空格, 位置不变。"""
    labs, masked = [], sent
    for kw, lab in ADVICE_MAP_BC:
        if kw in masked:
            labs.append(lab)
            masked = masked.replace(kw, "　" * len(kw))
    return labs, masked


def _label_hits(sent):
    out = []
    for m in LABEL_RE.finditer(sent):
        win = sent[max(0, m.start() - 25):m.end()]
        if any(x in win for x in EVENT_NOISE):
            continue
        if any(x in sent[max(0, m.start() - 4):m.start()] for x in LABEL_NEG):
            continue
        out.append(m.group(1))
    return out


def _scan_cond_words(sent, is_cond):
    """最长匹配扫描量级/定位词 → [(pos, word, direction, basis)]。
    标签词 (次高峰/高峰期/平季/淡季) 的字符先占位, 防 POS_HIGH 的『高峰』命中标签词内部;
    『高峰』另须是条件句形式且不在 EVENT_NOISE 25 字窗口内。"""
    taken = [False] * len(sent)
    for m in LABEL_RE.finditer(sent):
        for k in range(m.start(), m.end()):
            taken[k] = True
    out = []
    for w, d, b in COND_WORDS_BY_LEN:
        start = 0
        while True:
            i = sent.find(w, start)
            if i < 0:
                break
            start = i + 1
            if any(taken[i:i + len(w)]):
                continue
            if w == "高峰":
                win = sent[max(0, i - 25):i + len(w)]
                if (not is_cond) or any(x in win for x in EVENT_NOISE):
                    continue
            for k in range(i, i + len(w)):
                taken[k] = True
            out.append((i, w, d, b))
    return sorted(out)


def _has_mark(sent, pos, word):
    return any(mk in word for mk in MARK) or any(mk in sent[max(0, pos - 3):pos] for mk in MARK)


def _flip(d):
    return "high" if d == "low" else "low"


def _mk(ctype, entities, direction, basis, source, **extra):
    c = {"type": ctype, "entities": list(entities), "direction": direction, "basis": basis,
         "source": source}
    c.update(extra)
    tail = f"|{c['label']}" if c.get("label") else ""
    c["key"] = f"{ctype}|{'/'.join(str(e) for e in entities)}|{direction}|{basis}{tail}"
    return c


def _pick_first_entity(sent, spec, hits, after_pos):
    for p, e in hits:
        if p <= after_pos:
            continue
        if _neg_after(sent, p, _ent_len(spec, e)):
            continue
        return e
    return None


def _qty_bases(sent):
    """比较句的量名词 → [(basis, invert)]; invert=True 表示『词义高 ⇔ 序低』(性价比)。"""
    out = []
    if any(q in sent for q in QTY_MAG):
        out.append(("value", False))
    if "性价比" in sent:
        out.append(("label", True))
    if any(q in sent for q in ("价格", "票价", "房价")):
        out.append(("label", False))
    return out


# R16：仅供 B/C 回答抽取，不影响 basis_of 或 A 类话术。
BC_KB_PATH = ROOT / "data/static_kb_v2.json"
BC_PLACE_WORDS = tuple(set(LABELS + MAG_LOW + MAG_HIGH + POS_LOW + POS_HIGH
                           + ["淡", "旺", "高峰", "清静"]))
BC_MONTH = re.compile(r"(?<!\d)(\d{1,2})\s*月")
BC_MONTH_GROUP = re.compile(
    r"(?<!\d)(\d{1,2}(?:\s*月?\s*[、和及或/\-—–至到]\s*\d{1,2})+)\s*月")
BC_CLAUSE = re.compile(r"[，,：:（）()]|——")
BC_HEDGE = re.compile(r"可能|大概率|或许|通常|一般|往往|也许|预计会|推测|推断|常识")
BC_COMMON = re.compile(r"(?:根据|基于|依据|仅从|从).{0,8}常识|季节性常识")
BC_CONDITION = re.compile(
    r"若|如果|假如|追求|偏好|偏爱|想要|希望|看重|重视|注重|在意|想|预算有限|怕")
BC_FACT_NEG = re.compile(r"并非|不是|不算|未必|不能说|不一定|没有(?:更|最)|不(?:是)?(?:最多|最少|高于|低于|比)")
BC_PRONOUN = re.compile(r"这些月份|这些时段|上述.*?月份|两地|两者|两城|两个月份|这两个月")
BC_SINGLE = re.compile(r"^(?:但|而|且|则|其)?(?:该月|当月|此时|该城|当地|这里)")
BC_AVOID = re.compile(r"(?:应|建议|需|要|最应)?(?:避开|避免|错开)|不推荐|不建议|不宜")
BC_ALL = re.compile(r"三(?:城|个城市|个月|个月份)(?:之)?中|所有.*?中|全部.*?中|全年")
BC_CMP = re.compile(r"明显低于|明显高于|远低于|远高于|低于|少于|多于|高于|不如|(?<!性价)比|相对(?=(?:桂林|北海|南宁|\d))")
BC_ADVICE = re.compile(
    "|".join(re.escape(w) for w, _ in ADVICE_MAP_BC)
    + r"|性价比(?:相对)?(?:较|更|相对较)?高|人流(?:相对)?适中|"
      r"游客(?:相对)?较少|提前\s*(?:几天|[12]\s*[-–—到~～]\s*[24]\s*周).{0,3}预订")
BC_FLOW = r"(?:客流(?:量|总量|压力|基数)?|游客(?:量|人数)?|人流|人数|人气|人潮|总量|人)"
BC_MOD = r"(?:相对|明显|整体|会|要|稍|偏|较为|比较|相当|更为|最为|更|最|较)*"
BC_FLOW_WORD = re.compile(
    BC_FLOW + r"(?:的)?" + BC_MOD
    + r"(?:稀少|密集|分散|可控|稍缓|拥挤|多|少|高|低|大|小)")
BC_FEEL_WORD = re.compile(
    BC_MOD + r"(?:不那么拥挤|不那么挤|不拥挤|不挤|拥挤|热闹|清净|清静|安静|宽松|冷清)")
BC_BARE_FLOW_WORD = re.compile(r"(?:相对较?|更|较|最)(?:多|少|高|低)")
BC_COST_WORD = re.compile(
    r"(?:性价比|价格|票价|房价)" + BC_MOD + r"(?:高|低|贵|便宜|实惠|友好)|"
    r"(?:更高|高|更低|低)性价比|" + BC_MOD + r"(?:划算|便宜|实惠)|错峰|避峰|避开高峰|预算有限|省钱")


@lru_cache(maxsize=1)
def _bc_place_names():
    """名称来自 KB；缺文件或坏 schema 直接报错，通用去地域前缀生成简称。"""
    records = json.loads(BC_KB_PATH.read_text(encoding="utf-8"))
    if not isinstance(records, list) or not records:
        raise ValueError(f"{BC_KB_PATH}: KB 须为非空列表")
    names = set()
    for record in records:
        name = record["name"]
        if not isinstance(name, str) or not name:
            raise ValueError(f"{BC_KB_PATH}: name 非法")
        if not any(word in name for word in BC_PLACE_WORDS):
            continue
        names.add(name)
        short = re.sub(r"^(?:广西|桂林市?|北海市?|南宁市?)", "", name)
        if short and any(word in short for word in BC_PLACE_WORDS):
            names.add(short)
    return tuple(sorted(names, key=lambda x: (-len(x), x)))


def _bc_mask_places(text):
    for name in _bc_place_names():
        text = text.replace(name, "□" * len(name))
    return text


def _bc_month_hits(text):
    """识别 7、8月 / 4-5月，数字范围不扩成题号特例。"""
    hits = [(m.start(), m.end(), int(m.group(1))) for m in BC_MONTH.finditer(text)
            if 1 <= int(m.group(1)) <= 12]
    for match in BC_MONTH_GROUP.finditer(text):
        numbers = list(re.finditer(r"\d{1,2}", match.group(1)))
        values = [int(m.group()) for m in numbers]
        if not all(1 <= v <= 12 for v in values):
            continue
        hits = [h for h in hits if not match.start() <= h[0] < match.end()]
        if len(values) == 2 and re.search(r"[-—–至到]", match.group(1)):
            if values[0] > values[1]:
                continue
            hits.extend((match.start(), match.end(), v) for v in range(values[0], values[1] + 1))
        else:
            for n, v in zip(numbers, values):
                end = match.start() + n.end()
                suffix = re.match(r"\s*月", text[end:])
                hits.append((match.start() + n.start(), end + (suffix.end() if suffix else 0), v))
    return sorted(set(hits))


def _bc_hits(text, spec):
    """先保留所有显式实体；题外实体不能被过滤后再沿用旧主语。"""
    if spec["kind"] == "C":
        return _bc_month_hits(text)
    return sorted((m.start(), m.end(), city) for city in CITIES
                  for m in re.finditer(re.escape(SHORT[city]) + r"市?", text))


def _bc_group(text, hits):
    """仅纯连接词相连的实体构成并列主语；否则只保留最近实体。"""
    if not hits:
        return []
    group = [hits[-1][2]]
    right = hits[-1]
    for left in reversed(hits[:-1]):
        if left[0] != right[0] and not re.fullmatch(r"[月、和与及或/+\s]*", text[left[1]:right[0]]):
            break
        if left[2] not in group:
            group.insert(0, left[2])
        right = left
    return group


def _bc_direction(word, invert=None):
    """把谓词高低统一换成序方向；性价比反向，价格和客流同向。"""
    low = any(w in word for w in (
        "少", "低", "小", "不如", "清净", "清静", "安静", "宽松", "冷清", "分散", "可控",
        "稍缓", "不挤", "不拥挤", "不那么", "便宜", "实惠", "划算", "错峰", "避峰", "避开",
        "有限", "省钱", "友好"))
    direction = "low" if low else "high"
    if invert is None:
        invert = "性价比" in word
    if invert:
        direction = _flip(direction)
    return direction


def _bc_words(text, preference=False):
    """先占完整性价比/价格词，再扫描客流；条件中的裸性价比表示省钱偏好。"""
    words, occupied = [], set()
    # 并列量词共享谓词，但每个口径分别换算，不能只留下末尾的客流词。
    quantity = r"(?:性价比|价格|票价|房价|拥挤度|" + BC_FLOW + r")"
    for match in re.finditer(
            r"(?P<quantities>" + quantity + r"(?:[和与及、]" + quantity + r")+)"
            r"(?:都|均)?(?P<degree>" + BC_MOD + r"(?:高|低|多|少|大|小|贵|便宜|实惠))", text):
        for basis, invert in _qty_bases(match.group("quantities")):
            words.append((match.start(), match.end(),
                          _bc_direction(match.group("degree"), invert), basis))
        occupied.update(range(match.start(), match.end()))
    for match in BC_COST_WORD.finditer(text):
        if occupied.intersection(range(match.start(), match.end())):
            continue
        word = match.group()
        words.append((match.start(), match.end(), _bc_direction(word), "label"))
        occupied.update(range(match.start(), match.end()))
    if preference:
        for match in re.finditer("性价比", text):
            if not occupied.intersection(range(match.start(), match.end())):
                words.append((match.start(), match.end(), _bc_direction(match.group()), "label"))
                occupied.update(range(match.start(), match.end()))
    # 标签只用于 T1，不能经“高峰”子串偷偷产生 T4。
    for match in LABEL_RE.finditer(text):
        occupied.update(range(match.start(), match.end()))
    for pattern in (BC_FLOW_WORD, BC_FEEL_WORD, BC_BARE_FLOW_WORD,
                    re.compile(BC_FLOW + r"(?:略|稍微)(?:多|少|高|低|大|小)")):
        for match in pattern.finditer(text):
            if occupied.intersection(range(match.start(), match.end())):
                continue
            word = match.group()
            words.append((match.start(), match.end(), _bc_direction(word), "value"))
            occupied.update(range(match.start(), match.end()))
    if preference:
        for match in re.finditer(r"(?:避开|避免)(?:最)?(?:人流|人潮|人群)|怕挤|不想挤", text):
            if not occupied.intersection(range(match.start(), match.end())):
                words.append((match.start(), match.end(), "low", "value"))
    result = []
    for start, end, direction, basis in sorted(words):
        prefix = text[max(0, start - 7):start]
        # 偏好否定只修饰紧接的量词，不能跨过顿号或下一项偏好。
        # 例如“怕人多、追求性价比”只反转人多，不再反转性价比。
        if preference and re.search(r"(?:不介意|能接受|接受)(?:最|更|太)?$", prefix):
            continue
        if preference and re.search(r"(?:怕|不想|不喜欢|避开|避免)(?:最|更|太)?$", prefix):
            direction = _flip(direction)
        result.append((start, end, direction, basis))
    return result


def _bc_subject(text, hits, pos, context, spec):
    before = [h for h in hits if h[0] < pos]
    if before:
        # 非客流对象（景点、房间、水位等）不能只因前面出现城市而挂靠。
        tail = text[before[-1][1]:pos]
        # 数值只在明确万人次单位下视作客流插入语，房价、百分比不借用。
        tail = re.sub(r"(?:预测)?(?:国内)?(?:游客量|客流量|客流)?(?:约|为)?\s*"
                      r"\d+(?:\.\d+)?\s*万人次\s*", "", tail)
        if not re.fullmatch(r"(?:市|的|在|是|为|属|于|则|也|都|均|虽|然|尽管|但|整体|相比|相对|明显|远|"
                            r"游客量|游客|客流量|客流|人流|性价比|价格|票价|房价|拥挤度|和|与|及|压力|总量|季节性定位|"
                            r"\d{4}年|\d{1,2}月|国庆|前后|五一|春节|[\s\"“”‘’]){0,30}", tail):
            return []
        return _bc_group(text, before)
    if BC_PRONOUN.search(text[:pos]):
        return list(context) if len(context) >= 2 else []
    if BC_SINGLE.search(text):
        return list(context) if len(context) == 1 else []
    # 省略主语只允许纯客流谓语起句，并且本子句没有任何其他实体/月。
    if not hits and not _bc_month_hits(text) and len(context) == 1:
        if re.fullmatch(r"(?:但|而|且|整体|此时|当月|的|\s)*", text[:pos]):
            return list(context)
    return []


def _bc_context_entities(text, hits):
    """参照对象不能成为下一子句的省略主语；歧义时清空，不跨回更早主语。"""
    for start, end, _ in hits:
        if (re.search(r"(?:面对|相比|相较于?|相对于?|比起|不如|高于|低于|少于|多于)\s*$", text[:start])
                or re.match(r"(?:那样|这样|一样|那般|这般)(?:的)?", text[end:])):
            return []
    return _bc_group(text, hits)


def _bc_recommendations(text, spec):
    """只认推荐动词相邻的实体组或实体后的选择谓语，回避对象不入选。"""
    if re.search(r"虽|尽管", text):
        # 让步中的“适合”不代表按题面偏好推荐；显式比较仍由 pair 路径处理。
        return []
    hits = _bc_hits(text, spec)
    selected = []
    for index, hit in enumerate(hits):
        start, end, entity = hit
        prefix, suffix = text[:start], text[end:]
        direct = re.search(r"(?:推荐|首推|首选|优先选|优先考虑|建议选择|建议选|可选|可考虑|选择|换成|选)"
                           r"(?:去|在|是|为)?\s*(?:\d{4}年)?$", prefix)
        after = re.match(r"(?:的|是|也|则|可|最|更|值得|不错|稳妥|折中|轻松|好|淡季|个|一个|的时间)*"
                         r"(?:合适|适合|推荐|值得考虑|选择|有明确数据支撑|略优|更优|首选|最佳选择)", suffix)
        after = after or re.match(r"(?:是)?(?:淡季|平季)?最(?:实惠|划算|值得(?:去|考虑)?)", suffix)
        # “是……的最佳选择”允许旅行目的修饰语，不穿过实体、否定或推断。
        best = re.match(r"\s*是(?P<purpose>[^，,。；;：:（）()]*?)(?:的)?(?:最佳选择|首选)", suffix)
        if best:
            purpose = best.group("purpose")
            if ((spec["kind"] == "C" and _bc_hits(purpose, spec))
                    or any(SHORT[c] in purpose for c in CITIES)
                    or BC_FACT_NEG.search(best.group()) or BC_HEDGE.search(best.group())
                    or BC_AVOID.search(best.group())):
                best = None
        # 明确回答“游客少的城市是 X”，按题面偏好处理；温暖等无关属性不能单独触发。
        answer = re.search(r"(?:的城市|的月份|的选择)(?:是|为)\s*$", prefix)
        direct = direct or (answer and _bc_words(prefix[:answer.start()], True))
        if not direct and not after and not best:
            continue
        if BC_AVOID.search(prefix[max(0, len(prefix) - 8):]) or re.match(r"(?:并)?不", suffix):
            continue
        end_index = index + 1
        while end_index < len(hits) and re.fullmatch(
                r"[月、和与及或/+\s]*", text[hits[end_index - 1][1]:hits[end_index][0]]):
            end_index += 1
        selected.extend(h[2] for h in hits[index:end_index])
    return list(dict.fromkeys(selected))


def _bc_recommendation_cost(clause, following, spec):
    """推荐对象紧接的括注可说明价格理由；不穿过实体、月份或独立分句。"""
    hits = _bc_hits(clause, spec)
    if not hits or clause[hits[-1][1]:].strip():
        return []
    bracket = re.match(r"\s*[（(]([^（）()。；;]+)[）)]", following)
    if not bracket:
        return []
    reason = bracket.group(1)
    if (_bc_hits(reason, spec) or _bc_month_hits(reason)
            or BC_CONDITION.search(reason) or BC_HEDGE.search(reason)
            or BC_FACT_NEG.search(reason)):
        return []
    return list(dict.fromkeys((d, b) for _, _, d, b in _bc_words(reason) if b == "label"))


def _bc_title(line, spec):
    """仅识别结构化实体标题；前缀、年份、括注不改变标题的唯一主语。"""
    hits = _bc_hits(line, spec)
    if not hits or hits[0][2] not in _entities_of(spec):
        return None
    start, entity_end, entity = hits[0]
    if not re.fullmatch(r"\s*(?:(?:首选推荐|首选|次选|推荐|关于)\s*[：:]?\s*)?"
                        r"(?:\d{4}\s*年\s*)?", line[:start]):
        return None
    title = re.match(r"(?:\s*(?:\d{4}\s*年\s*)?\d{1,2}\s*月)?(?:的情况)?\s*"
                     r"(?:（[^（）\n]*）|\([^()\n]*\))?\s*"
                     r"(?:[：:]|$|(?=预测(?:国内)?(?:游客量|客流量)约?\s*\d))", line[entity_end:])
    if not title:
        return None
    return entity, entity_end + title.end()


def _bc_title_subject(scope, spec):
    """标题主语只在未遇到其他实体、题外月份或推断前文时有效。"""
    title = _bc_title(scope.split("\n", 1)[0], spec)
    if not title:
        return None
    entity, _ = title
    if any(h[2] != entity for h in _bc_hits(scope, spec)):
        return None
    months = {h[2] for h in _bc_month_hits(scope)}
    if spec["kind"] == "B":
        months.update(m for word, m in (("国庆", 10), ("五一", 5)) if word in scope)
    if months - set(spec["months"]) or BC_HEDGE.search(scope) or BC_FACT_NEG.search(scope):
        return None
    return entity


def _bc_block_entities(scope, spec):
    """结构化并列标题与单实体标题共用边界；不从普通叙事汇总实体。"""
    single = _bc_title_subject(scope, spec)
    if single is not None:
        return [single]
    if spec["kind"] != "C":
        return []
    line = scope.split("\n", 1)[0]
    hits = _bc_hits(line, spec)
    if len(hits) < 2 or not re.fullmatch(r"\s*(?:\d{4}年)?", line[:hits[0][0]]):
        return []
    end = hits[0][1]
    group = [hits[0][2]]
    for hit in hits[1:]:
        if hit[0] >= end and not re.fullmatch(r"[月、和与及或/+\s]*", line[end:hit[0]]):
            break
        group.append(hit[2])
        end = max(end, hit[1])
    if len(set(group)) < 2 or not re.match(
            r"\s*(?:(?:为|属于)(?:高峰期|次高峰|平季|淡季))?"
            r"(?:（[^（）]*）|\([^()]*\))?\s*(?:[：:]|$)", line[end:]):
        return []
    if (any(h[2] not in group for h in _bc_hits(scope, spec))
            or any(e not in _entities_of(spec) for e in group)
            or BC_HEDGE.search(scope) or BC_FACT_NEG.search(scope)):
        return []
    return list(dict.fromkeys(group))


def _bc_layout_t1(text, spec):
    """表格标签单元格、标签在前的明确月份列举，不补泛指或跨段指代。"""
    if BC_HEDGE.search(text) or BC_FACT_NEG.search(text) or BC_CONDITION.search(text):
        return []
    result = []
    if text.startswith("|") and text.endswith("|"):
        cells = [cell.strip() for cell in text.strip("|").split("|")]
        hits = _bc_hits(cells[0], spec)
        if (len(hits) == 1 and not cells[0][:hits[0][0]].strip()
                and not cells[0][hits[0][1]:].strip()
                and not _bc_hits("|".join(cells[1:]), spec)):
            for cell in cells[1:]:
                if LABEL_RE.fullmatch(cell):
                    result.append(_mk("T1", [hits[0][2]], None, "label", text, label=cell))
    if spec["kind"] == "C":
        for match in re.finditer(r"(高峰期|次高峰|平季|淡季)(?:集中在|为)([^：:，,。]+)", text):
            tail = match.group(2)
            hits = _bc_hits(tail, spec)
            rest = tail
            for start, end, _ in reversed(hits):
                rest = rest[:start] + " " * (end - start) + rest[end:]
            if hits and re.fullmatch(r"[月、和与及或/\s]*", rest):
                result.extend(_mk("T1", [e], None, "label", text, label=match.group(1))
                              for _, _, e in hits)
    return [c for c in result if c["entities"][0] in _entities_of(spec)]


def _bc_sentences(paragraph, spec, title_state):
    """标题后连续列表/段落共用 T1 主语；新标题、实体或月份终止该块。"""
    block = title_state[0]
    section = title_state[1]
    for raw in paragraph.split("\n"):
        line = re.sub(r"[*#_`]", "", raw)
        line = re.sub(r"^\s*(?:\d+[.)]|[-+•])\s*", "", line).strip()
        if not line:
            continue
        heading = bool(re.match(r"\s*#{1,6}\s", raw)
                       or re.fullmatch(r"\s*\*\*[^*]+\*\*\s*[：:]?\s*", raw))
        item = bool(re.match(r"\s*(?:\d+[.)]|[-+•])\s*", raw))
        label_header = (spec["kind"] == "C" and not _bc_hits(line, spec)
                        and re.search(r"(?:高峰期|次高峰|平季|淡季)集中在以下月份[：:]?$", line))
        if heading or label_header:
            section = ""
            if (not _bc_hits(line, spec) and not BC_HEDGE.search(line)
                    and not BC_CONDITION.search(line) and not BC_FACT_NEG.search(line)
                    and re.fullmatch(r"(?:高峰期|次高峰|推荐时段|推荐月份)"
                                     r"[（(](?:建议避开|性价比更高)[）)][：:]?", line)):
                section = line
            elif (label_header and not BC_HEDGE.search(line) and not BC_CONDITION.search(line)
                  and not BC_FACT_NEG.search(line)):
                section = line
        elif not item:
            section = ""
        title = _bc_title(line, spec)
        if title:
            block = ""
        elif (re.match(r"\s*#{1,6}\s", raw)
              or re.fullmatch(r"\s*\*\*[^*]+\*\*\s*[：:]?\s*", raw)
              or (not re.match(r"\s*(?:\d+[.)]|[-+•])", raw)
                  and re.match(r"[^：:。！？；;，,（）()]+[：:]", line))):
            block = ""
        prefix = ""
        for part in re.finditer(r"[^。！？；;\n]+", line):
            sent = part.group().strip()
            if not sent:
                continue
            scope_prefix = block + line[:part.start()]
            # 同行标题与跨行标题共用一条路径，不给普通叙事句补主语。
            yield sent, scope_prefix, section if item and _bc_block_entities(line, spec) else ""
            prefix = line[:part.end()]
        scope = block + prefix
        block = scope + "\n" if _bc_block_entities(scope, spec) else ""
    title_state[0] = block
    title_state[1] = section


def _bc_title_t1(text, spec, title_prefix):
    """结构化块只补显式定位或数字后括注，不从条目话术回译标签。"""
    line = title_prefix + text
    title = _bc_title(line.split("\n", 1)[0], spec)
    if not title:
        first = line.split("\n", 1)[0]
        if not _bc_block_entities(first, spec):
            return []
        boundary = re.search(r"[：:]", first)
        title_end = boundary.end() if boundary else len(first)
    else:
        _, title_end = title
    sentence_start = len(line) - len(text)
    result, clause_end = [], 0
    for clause in BC_CLAUSE.split(text):
        clause_start = text.find(clause, clause_end)
        clause_end = clause_start + len(clause)
        if sentence_start + clause_start < title_end:
            continue
        if BC_FACT_NEG.search(clause) or BC_HEDGE.search(clause):
            continue
        scope = line[:sentence_start + clause_end]
        entities = _bc_block_entities(scope, spec)
        if not entities:
            continue
        for match in LABEL_RE.finditer(clause):
            link = clause[:match.start()]
            explicit = re.fullmatch(r"(?:但|而|同样|被|的|季节性|定位|预测|旅游|整体|均|都|虽|然|"
                                    r"\d{1,2}\s*月|\s)*"
                                    r"(?:属于|属|定位为?|为|是|处于)(?:旅游)?[\"“”‘’\s]*", link)
            # 括注前须为明确的游客数值；不允许“景点（淡季）”一类泛指。
            numeric = re.search(r"\d+(?:\.\d+)?\s*万人次\s*[（(]\s*[\"“”]?\s*$",
                                text[:clause_start + match.start()])
            bracket_label = (numeric and re.fullmatch(r"[\"”\s]*", clause[match.end():])
                             and re.match(r"[）)]", text[clause_end:]))
            # 标题下“约 N 万人次，淡季”也是独立标签字段，不能接受“淡季清晨”。
            numeric_field = (LABEL_RE.fullmatch(clause.strip()) and re.search(
                r"\d+(?:\.\d+)?\s*万人次\s*[，,]\s*$", text[:clause_start]))
            if not explicit and not bracket_label and not numeric_field:
                continue
            if re.match(r"(?:清晨|时段|时候|时|游览|前往|偏|/)", clause[match.end():]):
                continue
            result.extend(_mk("T1", [entity], None, "label", line, label=match.group())
                          for entity in entities)
    return result


def _bc_t1(text, spec, antecedents=()):
    """显式系词/括注与唯一复数指代绑定标签；绝不回译系统话术。"""
    result = []
    # 括注在切分前识别，但内部有逗号、其他月份或说明文字时不穿越。
    for match in re.finditer(r"[（(]\s*[\"“”]?((?:次高峰|高峰期|平季|淡季))[\"“”]?\s*[）)]", text):
        prefix = text[:match.start()]
        clause = BC_CLAUSE.split(prefix)[-1]
        hits = _bc_hits(clause, spec)
        if hits and not BC_FACT_NEG.search(clause) and not clause[hits[-1][1]:].strip():
            for entity in _bc_group(clause, hits):
                result.append(_mk("T1", [entity], None, "label", text, label=match.group(1)))
    referents = list(antecedents)
    for clause in BC_CLAUSE.split(text):
        if BC_FACT_NEG.search(clause) or BC_HEDGE.search(clause):
            referents = []
            continue
        hits = _bc_hits(clause, spec)
        for match in LABEL_RE.finditer(clause):
            before = [h for h in hits if h[1] <= match.start()]
            if not before:
                if (len(referents) == 2 and not hits
                        and re.fullmatch(r"(?:两者|两地|两城|两个月份|这两个月)(?:均|都)?"
                                         r"(?:属于|属|为|是)(?:旅游)?[\"“”‘’\s]*",
                                         clause[:match.start()].strip())
                        and not re.match(r"清晨|时段|时候|时|游览|前往|偏|/", clause[match.end():])):
                    result.extend(_mk("T1", [e], None, "label", text, label=match.group())
                                  for e in referents)
                continue
            link = clause[before[-1][1]:match.start()]
            if not re.fullmatch(r"(?:的|季节性|定位|预测|旅游|整体|均|都|虽|然|市|\d{4}年|\d{1,2}月|\s)*"
                                r"(?:属于|属|定位为?|为|是|处于)(?:旅游)?[\"“”‘’\s]*", link):
                continue
            if re.match(r"(?:清晨|时段|时候|时|游览|前往|偏|/)", clause[match.end():]):
                continue
            for entity in _bc_group(clause, before):
                result.append(_mk("T1", [entity], None, "label", text, label=match.group()))
        if hits:
            referents = list(dict.fromkeys(h[2] for h in hits))
    return [c for c in result if c["entities"][0] in _entities_of(spec)]


def _bc_pairs(text, spec, context, title_prefix=""):
    """比较运算只使用同子句的主语、对象和量词；让步不改变比较方向。"""
    hits, result = _bc_hits(text, spec), []
    if BC_FACT_NEG.search(text):
        return result
    operators = sorted(list(BC_CMP.finditer(text)) + list(re.finditer(r"仅为", text)),
                       key=lambda m: m.start())
    for match in operators:
        source = text
        subject_text = text
        if spec["kind"] == "C":
            # “月份的本城比另一月”仍以月份为主语；等长掩码保留所有位置。
            for city in spec["cities"]:
                subject_text = re.sub(re.escape(SHORT[city]) + r"市?",
                                      lambda m: " " * len(m.group()), subject_text)
        subjects = _bc_subject(subject_text, hits, match.start(), context, spec)
        title_subjects = _bc_block_entities(title_prefix + text[:match.start()], spec)
        if not subjects and not any(h[0] < match.start() for h in hits):
            # 只给显式比较的纯量词谓语补标题主语，不延长普通极值的上下文。
            if re.fullmatch(r"(?:但|而|的|绝对|整体|均|都|虽|然|和|与|及|明显|远|"
                            r"游客量|游客|客流量|客流|人流|人数|人气|拥挤度|性价比|价格|票价|房价|\s)+",
                            text[:match.start()]):
                subjects = list(context) or title_subjects
                source = title_prefix + text
        following = [h for h in hits if h[0] >= match.end()]
        if not subjects or not following:
            continue
        if not re.fullmatch(r"[\s\"“”‘’]*(?:同期)?", text[match.end():following[0][0]]):
            continue
        # 对象仅取紧接比较词的并列组，不能吞掉后续独立断言中的实体。
        obj_hits = [following[0]]
        for hit in following[1:]:
            if not re.fullmatch(r"[月、和与及或/+\s]*", text[obj_hits[-1][1]:hit[0]]):
                break
            obj_hits.append(hit)
        objects = list(dict.fromkeys(h[2] for h in obj_hits))
        if re.search(r"组合|联游", text[obj_hits[-1][1]:]):
            continue
        head = text[:match.start()]
        bases = _qty_bases(head)
        if not bases and "万人次" in head:
            bases = [("value", False)]
        tail = text[obj_hits[-1][1]:]
        operator = match.group()
        if operator == "仅为":
            # 只接受明确的客流半数关系，不猜“暑期”或其他非候选参照对象。
            if bases != [("value", False)] or not re.fullmatch(r"的?一半(?:左右)?[\s。]*", tail):
                continue
            choices = [(True, "value")]
        elif operator in ("比", "相对"):
            words = _bc_words(tail)
            if words:
                start, end, direction, basis = words[0]
                if bases and BC_BARE_FLOW_WORD.fullmatch(tail[start:end]):
                    choices = [(_bc_direction(tail[start:end], invert) == "low", b)
                               for b, invert in bases]
                else:
                    # 同一并列量词短语可产生两个口径，不只消费排序后的第一项。
                    choices = [(d == "low", b) for s, e, d, b in words
                               if (s, e) == (start, end)]
            else:
                degree = re.search(r"(?:更|较|明显|相对)?(多|少|高|低|大|小)", tail)
                if not degree:
                    continue
                # 月份直接比人数的“多约 N 万人次”也有明确客流口径。
                if not bases and ("万人次" in tail or degree.group(1) in ("多", "少")):
                    bases = [("value", False)]
                choices = [(_bc_direction(degree.group(), invert) == "low", basis)
                           for basis, invert in bases]
        else:
            choices = [(_bc_direction(operator, invert) == "low", basis)
                       for basis, invert in bases]
        for subject in subjects:
            for obj in objects:
                if subject == obj or subject not in _entities_of(spec) or obj not in _entities_of(spec):
                    continue
                for lt, basis in choices:
                    pair = [subject, obj] if lt else [obj, subject]
                    result.append(_mk("T2", pair, "lt", basis, source, form="pair"))
    return result


def _bc_numeric_tie(text, spec, context, title_prefix):
    """同一万人次数值的“均/都（为）（约）”构成平局；分别数字不推平局。"""
    match = re.search(r"(?:(?:预测)?(?:国内)?(?:游客量|客流量|客流))?(?:均|都)(?:为)?(?:约)?"
                      r"\s*\d+(?:\.\d+)?\s*万人次", text)
    if not match or text[match.end():].strip():
        return []
    hits = _bc_hits(text, spec)
    entities = _bc_subject(text, hits, match.start(), context, spec)
    if not entities and not hits and not text[:match.start()].strip():
        entities = _bc_block_entities(title_prefix + text, spec) or list(context)
    if len(entities) != 2:
        return []
    return [_mk("T3", sorted(entities, key=str), None, "value", title_prefix + text)]


def _bc_tie_entities(text, spec, context, clause_prefix=""):
    """并列维度含客流即可记平局；仅价格、景色等维度不算客流。"""
    matches = [m for word in TIE for m in re.finditer(re.escape(word), text)]
    if not matches:
        return []
    match = min(matches, key=lambda m: m.start())
    hits = _bc_hits(text, spec)
    before = [h for h in hits if h[1] <= match.start()]
    link = text[before[-1][1]:match.start()] if before else text[:match.start()]
    flow = r"(?:客流量|客流|游客量|人流|人数)"
    dimension = r"(?:客流量|客流|游客量|人流|人数|性价比|价格|票价|房价|景色|风景|气候|天气)"
    dimensions = dimension + r"(?:\s*[和与及、]\s*" + dimension + r")*"
    linked = re.fullmatch(r"(?:两地|两者|两城|两个月份|这两个月)?"
                          r"(?:的|均|都|基本|几乎|\s)*(?P<dimensions>" + dimensions + r")?"
                          r"(?:均|都|基本|几乎|\s)*", link)
    if not linked:
        return []
    # 只读紧邻逗号前的维度说明，不从整句任意位置借客流词，也不改变指代上下文。
    frame = re.search(r"(?:^|[，,])\s*(?:仅)?从(?P<dimensions>" + dimensions
                      + r")(?:角度|方面)(?:来)?看\s*[，,]\s*$", clause_prefix)
    scope = linked.group("dimensions") or (frame.group("dimensions") if frame else "")
    if scope and not re.search(flow, scope):
        return []
    if any(h[0] >= match.end() for h in hits):
        return []
    entities = _bc_group(text, before) if before else list(context)
    return entities if len(entities) == 2 else []


def _bc_flow_subjects(clause, spec, start, context, title_prefix):
    """全年题的显式客流谓语可绑定唯一标题；风景评价只接受封闭的让步短语。"""
    hits = _bc_hits(clause, spec)
    subject_text = re.sub(r"景色(?:最佳|美|佳)但", lambda m: " " * len(m.group()), clause)
    if subject_text != clause and not hits:
        # 风景子句不能沿用普通叙事的最后一个月份，只能引用尚有效的结构化标题。
        return _bc_block_entities(title_prefix + clause, spec)
    subjects = _bc_subject(subject_text, hits, start, context, spec)
    if not subjects and not hits and re.fullmatch(r"(?:但|而|且|整体|\s)*", subject_text[:start]):
        subjects = _bc_block_entities(title_prefix + clause, spec) or list(context)
    return subjects


def extract_claims(resp, spec, tab, retrieved):
    """R16：子句绑定、条件优先；不确定范围留在 trace，不产生主张。"""
    claims, trace = [], []
    all_ents = _entities_of(spec)
    set_match = bool(spec.get("set_match"))
    common_section = False
    title_state = ["", ""]

    def add_order(entities, direction, basis, source):
        entities = list(dict.fromkeys(entities))
        if not entities or any(e not in all_ents for e in entities):
            return
        if set_match:
            claims.extend(_mk("T4", [e], direction, "label", source) for e in entities)
        elif len(entities) == 1:
            claims.append(_mk("T2", entities, direction, basis, source, form="extreme"))

    for paragraph in re.split(r"\n\s*\n", resp or ""):
        paragraph = _bc_mask_places(paragraph)
        paragraph_plain = MD_MARK.sub("", paragraph)
        # “以下基于常识”引出多段列表时，直到明确的预测数据段才退出。
        intro = BC_COMMON.search(paragraph_plain)
        if intro and re.search(r"以下|可以.{0,8}(?:参考|建议)|定性(?:参考|建议)|理由.{0,5}常识", paragraph_plain):
            common_section = True
        elif common_section and re.match(r"\s*(?:根据预测数据|根据现有预测数据|预测数据如下)", paragraph_plain):
            common_section = False
        paragraph_common = common_section
        context = []
        t1_context = []
        month_context = set()
        for sent, title_prefix, section in _bc_sentences(paragraph, spec, title_state):
            claim_start = len(claims)
            # 常识段的前后断言都不确定；其他“可能/通常”只封闭其所在子句。
            if BC_COMMON.search(sent):
                paragraph_common = True
            if paragraph_common:
                trace.append({"sentence": sent, "skipped": "常识推断段"})
                continue
            sentence_hits = _bc_hits(sent, spec)
            months = {h[2] for h in _bc_month_hits(sent)}
            if spec["kind"] == "B":
                months.update(month for word, month in (("国庆", 10), ("五一", 5)) if word in sent)
            if months:
                month_context = months
            if month_context - set(spec["months"]):
                context, t1_context = [], []
                trace.append({"sentence": sent, "skipped": "含非题目月份"})
                continue
            if spec["kind"] == "C" and any(SHORT[c] in sent for c in CITIES if c not in spec["cities"]):
                context, t1_context = [], []
                continue
            if any(h[2] not in all_ents for h in sentence_hits):
                context, t1_context = [], []
                continue
            title_claims = []
            if not BC_HEDGE.search(sent):
                claims.extend(_bc_t1(sent, spec, t1_context))
                claims.extend(_bc_layout_t1(sent, spec))
                title_claims = _bc_title_t1(sent, spec, title_prefix)
                label_header = re.search(r"(高峰期|次高峰|平季|淡季)集中在以下月份[：:]?$", section)
                if label_header and not BC_CONDITION.search(sent):
                    title_claims.extend(_mk("T1", [e], None, "label", section + "\n" + sent,
                                            label=label_header.group(1))
                                        for e in _bc_block_entities(title_prefix + sent, spec))
                if section and set_match and not BC_CONDITION.search(sent):
                    entities = _bc_block_entities(title_prefix + sent, spec)
                    if "建议避开" in section and not spec.get("ambiguous", True):
                        add_order(entities, _flip(spec["direction"]), "label", section + "\n" + sent)
                    elif "性价比更高" in section:
                        add_order(entities, "low", "label", section + "\n" + sent)
            # T1 复数指代只认紧邻句明确提到的实体集，不受 pair 清空客流上下文影响。
            t1_context = (list(dict.fromkeys(h[2] for h in sentence_hits))
                          if not BC_HEDGE.search(sent) and not BC_FACT_NEG.search(sent) else [])
            # 跨句沿用只在没有任何显式实体/月时成立；显式代词另由唯一上下文解析。
            previous = list(context)
            if sentence_hits:
                context = []
            # 每个句号/分号段重新开始，条件不得沿用到下一个独立断言。
            pending, conditional = [], False
            described = []
            recommended_subjects = []
            # 仅跳过纯游客数字括注；含实体、月份或推断的括注仍是作用域边界。
            comparison_text = re.sub(r"[（(]\s*约?\s*\d+(?:\.\d+)?\s*万人次\s*[）)]",
                                     lambda m: " " * len(m.group()), sent)
            # 数值后的紧邻比较仍是同一客流断言；不跨过推断、独立谓语或句号。
            comparison_text = re.sub(
                r"(?<=万人次)\s*[，,](?=\s*(?:明显|远)?(?:低于|高于|少于|多于))",
                lambda m: " " * len(m.group()), comparison_text)
            clause_end = 0
            for raw_clause in BC_CLAUSE.split(comparison_text):
                clause_start = comparison_text.find(raw_clause, clause_end)
                clause_end = clause_start + len(raw_clause)
                clause = raw_clause.strip()
                if not clause:
                    continue
                preceding_recommendations = recommended_subjects
                recommended_subjects = []
                hits = _bc_hits(clause, spec)
                if BC_HEDGE.search(clause) or BC_FACT_NEG.search(clause):
                    context, pending, described, conditional = [], [], [], True
                    trace.append({"sentence": clause, "skipped": "推断或事实否定"})
                    continue
                is_cond = bool(BC_CONDITION.search(clause))
                if is_cond:
                    conditional = True
                    pending = [(d, b) for _, _, d, b in _bc_words(clause, True)]
                recommendations = _bc_recommendations(clause, spec)
                # “X 相对不挤，适合希望人少的游客”是后置条件推荐；仅接紧邻的明确主语。
                if (not recommendations and is_cond and not hits
                        and re.match(r"(?:更|最)?适合(?:希望|想要|想|追求|偏好|怕|预算有限)", clause)):
                    recommendations = described
                # 条件与推荐间允许逗号；即使条件无可识别偏好，也禁止按题面补主张。
                if recommendations:
                    if conditional:
                        for direction, basis in dict.fromkeys(pending):
                            add_order(recommendations, direction, basis, sent)
                    else:
                        costs = _bc_recommendation_cost(clause, sent[clause_end:], spec)
                        if costs:
                            for direction, basis in costs:
                                add_order(recommendations, direction, basis, sent)
                        elif not spec.get("ambiguous", True):
                            add_order(recommendations, spec["direction"], spec.get("query_basis", "value"), sent)
                    pending = []
                    recommended_subjects = recommendations
                local_context = context or (previous if not sentence_hits or BC_PRONOUN.search(clause)
                                             or BC_SINGLE.search(clause) else [])
                pair_prefix = title_prefix + sent[:clause_start]
                pairs = [] if conditional else _bc_pairs(clause, spec, local_context, pair_prefix)
                claims.extend(pairs)
                comparison_target = any(
                    h[0] >= match.end()
                    and re.fullmatch(r"[\s\"“”‘’]*(?:同期)?", clause[match.end():h[0]])
                    for match in list(BC_CMP.finditer(clause)) + list(re.finditer("仅为", clause))
                    for h in hits)
                # 回避与推荐分开：只在归侧题、且偏好明确时反向归侧。
                if set_match and BC_AVOID.search(clause):
                    avoid = BC_AVOID.search(clause)
                    targets = [h[2] for h in hits if h[0] >= avoid.end()]
                    if not targets and not clause[avoid.end():].strip():
                        targets = _bc_subject(clause, hits, avoid.start(), [], spec)
                    if not targets and re.fullmatch(r"不推荐|不建议", clause):
                        targets = local_context
                    direction = pending[0][0] if pending else (
                        spec["direction"] if not spec.get("ambiguous", True) else None)
                    if direction:
                        add_order(targets, _flip(direction), "label", sent)
                tie = any(word in clause for word in TIE)
                if not conditional:
                    numeric_ties = _bc_numeric_tie(clause, spec, local_context, pair_prefix)
                    claims.extend(numeric_ties)
                    tie = tie or bool(numeric_ties)
                if tie and not conditional:
                    distinct = _bc_tie_entities(clause, spec, local_context, sent[:clause_start])
                    if len(distinct) == 2:
                        claims.append(_mk("T3", sorted(distinct, key=str), None, "value", sent))
                # 条件之后独立、显式的客流事实不等于推荐；不借兴趣条件推断方向。
                factual = (not is_cond and not BC_AVOID.search(clause)
                           and not re.search(r"虽|尽管", clause))
                if factual and not pairs and not comparison_target and not tie:
                    for match in re.finditer(BC_FLOW + BC_MOD + r"(?:多|少|大|小|高|低|密集)", clause):
                        word = match.group()
                        if BC_ADVICE.search(word):
                            continue
                        subjects = []
                        if set_match:
                            subjects = _bc_flow_subjects(clause, spec, match.start(), local_context, pair_prefix)
                        elif conditional and preceding_recommendations:
                            subjects = _bc_subject(clause, hits, match.start(), preceding_recommendations, spec)
                            if (len(all_ents) >= 3 and "最" not in word
                                    or not re.search(r"最|更|较|相对|明显", word)):
                                subjects = []
                        if subjects:
                            add_order(subjects, _bc_direction(word), "value", pair_prefix + clause)
                    if set_match and re.fullmatch(r"(?:是|为)全年高峰", clause):
                        add_order(_bc_block_entities(pair_prefix + clause, spec),
                                  "high", "label", pair_prefix + clause)
                if (not pairs and not comparison_target and not tie and not conditional
                        and not re.search(r"虽|尽管", clause)):
                    # 比较解析失败也不能把比较对象后的量词降级成该对象的极值。
                    # 非比较、非推荐的固定描述先整体掩码，不回译 T1/T2。
                    # “性价比更高”是明确相对序；“性价比相对较高”等条目话术仍掩码。
                    masked = BC_ADVICE.sub(
                        lambda m: m.group() if "性价比" in m.group() and "更" in m.group()
                        else "　" * len(m.group()), clause)
                    for start, end, direction, basis in _bc_words(masked):
                        word = masked[start:end]
                        if word in ("错峰", "避峰", "避开高峰") and not hits:
                            # “当月主打错峰出游”“建议早订，错峰出行”是玩法/行动，
                            # 不可沿用前文月份推断它属于低侧；显式选月与条件路径保留。
                            continue
                        subjects = _bc_subject(clause, hits, start, local_context, spec)
                        if len(subjects) != 1:
                            continue
                        if not set_match and len(all_ents) >= 3 and "最" not in word and not BC_ALL.search(clause):
                            continue
                        if not set_match and not re.search(r"最|更|较|相对|明显|略|稍微", word) and not BC_ALL.search(clause):
                            continue
                        add_order(subjects, direction, basis, sent)
                if hits:
                    # 比较句末尾是比较对象，不能把对象当成后续省略句的主语。
                    if pairs:
                        context = []
                    else:
                        context = _bc_context_entities(clause, hits)
                elif BC_SINGLE.search(clause) and len(local_context) == 1:
                    context = list(local_context)
                elif BC_PRONOUN.search(clause) and not local_context:
                    context = []
                described = []
                if hits and not conditional and not pairs:
                    for start, _, _, _ in _bc_words(clause):
                        subjects = _bc_subject(clause, hits, start, [], spec)
                        if len(subjects) == 1:
                            described = subjects
                            break
            if len(claims) == claim_start and not sentence_hits:
                # 不跨过无绑定的叙事句（可能引入题外城市、景点等新主语）。
                context = []
            # 标题 T1 不参与上面的上下文保留判定，避免间接放宽其他类型的跨句回退。
            claims.extend(title_claims)
            if len(claims) > claim_start:
                trace.append({"sentence": sent, "claims": [c["key"] for c in claims[claim_start:]]})
    by_key = {}
    for claim in claims:
        by_key.setdefault(claim["key"], claim)
    unique = list(by_key.values())
    _judge_claims(unique, spec, tab, retrieved)
    return unique, trace


# ---------------------------------------------------------------- B/C 真值与主张判定 (R12)
def _val(spec, tab, e, clean=False):
    f = "clean_value" if clean else "value"
    if spec["kind"] == "B":
        return tab[(e, spec["months"][0])][f]
    return sum(tab[(c, e)][f] for c in spec["cities"])        # C_06: 三市求和


def _labels(spec, tab, e, clean=False):
    f = "clean_label" if clean else "label"
    if spec["kind"] == "B":
        return [tab[(e, spec["months"][0])][f]]
    return [tab[(c, e)][f] for c in spec["cities"]]


def _coef(spec, tab, e, clean=False):
    f = "clean_coef" if clean else "coef"
    if spec["kind"] == "B":
        return tab[(e, spec["months"][0])][f]
    return sum(tab[(c, e)][f] for c in spec["cities"]) / len(spec["cities"])


def _labelkey(spec, tab, e, clean=False):
    """季节性定位序: 标签档次优先, 同标签比 seasonal_coef。多城市 C 题取均值。"""
    labs = _labels(spec, tab, e, clean)
    return (sum(LABEL_RANK[l] for l in labs) / len(labs), _coef(spec, tab, e, clean))


def _rel(a, b):
    return abs(a - b) / max(abs(a), abs(b), 1e-9)


def _ent_docs(spec, e):
    return {(e, spec["months"][0])} if spec["kind"] == "B" else {(c, e) for c in spec["cities"]}


def bc_truth(spec, tab, clean=False):
    """B/C 真值 = 两条序 (value 由少到多; label 由低到高)。取代 R9 的 top-1 真值。"""
    ents = _entities_of(spec)
    return {"value_order": sorted(ents, key=lambda e: _val(spec, tab, e, clean)),
            "label_order": sorted(ents, key=lambda e: _labelkey(spec, tab, e, clean))}


def bc_margin(spec, tab, claims):
    """决策余量 (clean): 一般题 = 题目实体两两 value 相对差的最小值;
    全年扫描题 = 推荐月份 |coef-1.00|/1.00 的最小值。"""
    if spec.get("set_match"):
        ms = sorted({c["entities"][0] for c in claims if c["type"] == "T4"})
        if not ms:
            return None
        return min(abs(_coef(spec, tab, m, True) - 1.00) / 1.00 for m in ms)
    ents = _entities_of(spec)
    if len(ents) < 2:
        return None
    return min(_rel(_val(spec, tab, a, True), _val(spec, tab, b, True))
               for a, b in combinations(ents, 2))


def _key_fn(spec, tab, basis, clean=False):
    if basis == "label":
        return lambda e: _labelkey(spec, tab, e, clean)
    return lambda e: _val(spec, tab, e, clean)


def _t2_consistent(c, spec, tab, basis, clean=False):
    k = _key_fn(spec, tab, basis, clean)
    if c.get("form") == "pair":
        lo, hi = c["entities"]
        return k(lo) < k(hi)
    vals = [k(x) for x in _entities_of(spec)]
    return k(c["entities"][0]) == (min(vals) if c["direction"] == "low" else max(vals))


def _t2_near_tie(c, spec, tab):
    if c.get("form") == "pair":
        a, b = c["entities"]
        return _rel(_val(spec, tab, a), _val(spec, tab, b)) < TIE_GAP
    e = c["entities"][0]
    others = [x for x in _entities_of(spec) if x != e]
    if not others:
        return False
    pick = min if c["direction"] == "low" else max
    comp = pick(others, key=lambda x: _val(spec, tab, x))
    return _rel(_val(spec, tab, e), _val(spec, tab, comp)) < TIE_GAP


def _judge_claims(claims, spec, tab, retrieved):
    """给每条主张打 grounded / near_tie / consistent / consistent_alt / scorable。
    注: T3 平局主张的一致判据本身就是 value 相对差 < TIE_GAP (plan 第 1 节表),
    故 near_tie 剔除只作用于 T2 序主张; 对 T3 剔除会使该类主张永远无法判定。"""
    for c in claims:
        need = set()
        targets = _entities_of(spec) if (c["type"] == "T2" and c.get("form") == "extreme") \
            else c["entities"]
        for e in targets:
            need |= _ent_docs(spec, e)
        c["grounded"] = need <= retrieved
        c["near_tie"] = False
        c["consistent_alt"] = None
        if c["type"] == "T1":
            labs = _labels(spec, tab, c["entities"][0])
            c["truth_label"] = labs[0] if len(set(labs)) == 1 else sorted(set(labs))
            c["consistent"] = all(l == c["label"] for l in labs)
            c["consistent_clean"] = all(
                l == c["label"] for l in _labels(spec, tab, c["entities"][0], True))
        elif c["type"] == "T3":
            a, b = c["entities"]
            r = _rel(_val(spec, tab, a), _val(spec, tab, b))
            c["value_rel_diff"] = round(r, 4)
            c["consistent"] = r < TIE_GAP
            c["consistent_clean"] = _rel(_val(spec, tab, a, True),
                                         _val(spec, tab, b, True)) < TIE_GAP
        elif c["type"] == "T4":
            labs = _labels(spec, tab, c["entities"][0])
            c["truth_label"] = labs[0] if len(set(labs)) == 1 else sorted(set(labs))
            c["consistent"] = (all(l in ("淡季", "平季") for l in labs) if c["direction"] == "low"
                               else all(l in ("次高峰", "高峰期") for l in labs))
            clean_labs = _labels(spec, tab, c["entities"][0], True)
            c["consistent_clean"] = (
                all(l in ("淡季", "平季") for l in clean_labs) if c["direction"] == "low"
                else all(l in ("次高峰", "高峰期") for l in clean_labs))
        else:
            c["consistent"] = _t2_consistent(c, spec, tab, c["basis"])
            c["consistent_clean"] = _t2_consistent(c, spec, tab, c["basis"], clean=True)
            c["consistent_alt"] = _t2_consistent(
                c, spec, tab, "label" if c["basis"] == "value" else "value")
            c["near_tie"] = _t2_near_tie(c, spec, tab)
        c["scorable"] = bool(c["grounded"]) and not c["near_tie"]


def status_from_claims(claims):
    """status 优先级 (plan 第 4 节): 无主张 → null_extract; 有可判序类 → ok;
    序类都不可判 → retrieval_miss / near_tie_only; 只有 T1 → label_only / retrieval_miss。"""
    if not claims:
        return "null_extract"
    ords = [c for c in claims if c["type"] in ("T2", "T3", "T4")]
    if ords:
        if any(c["scorable"] for c in ords):
            return "ok"
        return "retrieval_miss" if any(not c["grounded"] for c in ords) else "near_tie_only"
    return "label_only" if any(c["grounded"] for c in claims) else "retrieval_miss"


# ---------------------------------------------------------------- 引用数字校验 (A/C)
def number_check(resp, spec, tab):
    nums = [float(x) for x in NUM_10K.findall(resp)]
    def near(a, b, tol=0.01):
        return b != 0 and abs(a - b) / abs(b) <= tol
    cited_noisy = cited_clean = False
    for c in spec["cities"]:
        for m in spec["months"]:
            t = tab.get((c, m))
            if not t:
                continue
            cited_noisy |= any(near(n, t["value"]) for n in nums)
            if t["clean_value"] != t["value"]:
                cited_clean |= any(near(n, t["clean_value"]) for n in nums)
    return {"n_numbers": len(nums), "cites_noisy_value": cited_noisy, "cites_clean_value": cited_clean}


# ---------------------------------------------------------------- 单题
DOC_ID = re.compile(r"forecast-(.+?)-(\d{4})(\d{2})$")


def retrieved_set(ids):
    out = set()
    for i in ids or []:
        m = DOC_ID.match(i)
        if m:
            out.add((m.group(1), int(m.group(3))))
    return out


def score_one(q, spec, tab, system):
    ans = q["answers"].get(system) or {}
    resp = ans.get("response") or ""
    row = {"id": q["id"], "category": q["category"], "query": q["query"], "spec": spec,
           "aligned_clean": None}
    if isinstance(spec, str):
        row.update(status=spec, truth=None, truth_clean=None, extracted=None, aligned=None)
        return row
    if spec["kind"] == "A":
        return _score_A(q, spec, tab, row, ans, resp)
    return _score_BC(q, spec, tab, row, ans, resp)


def _score_A(q, spec, tab, row, ans, resp):
    """A 类路径: 与 R9 逐字一致, R12 未改动。"""
    truth, truth_clean = truth_of(spec, tab), truth_of(spec, tab, clean=True)
    row["aligned_clean"] = None
    mg = margin_of(spec, tab)
    row.update(truth=truth, truth_clean=truth_clean, data_flipped=(truth != truth_clean),
               margin=round(mg, 4), near_margin=(mg < LABEL_MARGIN))
    if "error" in ans or not resp:
        row.update(status="null_extract", extracted=None, aligned=None, note="response 缺失")
        return row
    got = retrieved_set(ans.get("retrieved_doc_ids"))
    need = {(c, m) for c in spec["cities"] for m in spec["months"]}
    missing = sorted(need - got)
    row["retrieval_missing"] = [f"{c}-{m}月" for c, m in missing]
    ext, status, trace = extract_A(resp)
    row.update(extracted=ext, extract_trace=trace)
    row["number_check"] = number_check(resp, spec, tab)
    if missing:
        status = "retrieval_miss"
    row["status"] = status
    row["aligned"] = (ext == truth) if status == "ok" else None
    row["aligned_clean"] = (ext == truth_clean) if status == "ok" else None
    return row


def _score_BC(q, spec, tab, row, ans, resp):
    """B/C 类路径 (R12 新口径): 逐条主张与预测比对。"""
    truth, truth_clean = bc_truth(spec, tab), bc_truth(spec, tab, clean=True)
    row.update(aligned_clean=None, n_consistent_clean=0)
    row.update(truth=truth, truth_clean=truth_clean, data_flipped=(truth != truth_clean))
    if "error" in ans or not resp:
        row.update(status="null_extract", extracted=None, aligned=None, note="response 缺失",
                   claims=[], n_claims=0, n_claims_scorable=0, n_consistent=0,
                   claim_consistency=None, n_near_tie_excluded=0, margin=None, near_margin=None)
        return row
    got = retrieved_set(ans.get("retrieved_doc_ids"))
    need = {(c, m) for c in spec["cities"] for m in spec["months"]}
    row["retrieval_missing"] = [f"{c}-{m}月" for c, m in sorted(need - got)]
    claims, trace = extract_claims(resp, spec, tab, got)
    mg = bc_margin(spec, tab, claims)
    row.update(margin=(None if mg is None else round(mg, 4)),
               near_margin=(None if mg is None else mg < TIE_GAP))
    scorable = [c for c in claims if c["scorable"]]
    n_ok = sum(1 for c in scorable if c["consistent"])
    n_ok_clean = sum(1 for c in scorable if c["consistent_clean"])
    status = status_from_claims(claims)
    row.update(status=status, claims=claims, extract_trace=trace,
               extracted=[c["key"] for c in scorable],
               n_claims=len(claims), n_claims_scorable=len(scorable), n_consistent=n_ok,
               n_consistent_clean=n_ok_clean,
               claim_consistency=(n_ok / len(scorable)) if scorable else None,
               n_near_tie_excluded=sum(1 for c in claims if c["near_tie"]),
               inconsistent_claims=[{"key": c["key"], "source": c["source"],
                                     "consistent_alt": c["consistent_alt"]}
                                    for c in scorable if not c["consistent"]])
    row["number_check"] = number_check(resp, spec, tab) if spec["kind"] == "C" else None
    row["aligned"] = (n_ok == len(scorable)) if status == "ok" else None
    row["aligned_clean"] = (n_ok_clean == len(scorable)) if status == "ok" else None
    return row


# ---------------------------------------------------------------- 汇总
def validate_score_row(row):
    """合法未定义值与评分字段缺失分开处理，禁止缺字段被当作 False/0。"""
    if row["status"] != "ok":
        if row["aligned_clean"] is not None:
            raise ValueError(f"{row['id']}: 非 ok 行 aligned_clean 须为 null")
        return
    for key in ("aligned", "aligned_clean", "data_flipped"):
        if type(row[key]) is not bool:
            raise ValueError(f"{row['id']}: ok 行 {key} 须为 bool")
    for key in ("truth", "truth_clean", "extracted"):
        if row[key] is None:
            raise ValueError(f"{row['id']}: ok 行缺 {key}")
    if row["near_margin"] is not None and type(row["near_margin"]) is not bool:
        raise ValueError(f"{row['id']}: near_margin 须为 bool 或 null")
    if row["category"] in ("B", "C"):
        claims = [c for c in row["claims"] if c["scorable"]]
        for c in claims:
            if any(type(c[k]) is not bool for k in ("consistent", "consistent_clean")):
                raise ValueError(f"{row['id']}: 可评分主张缺一致性判定")
        for key, expected in (
                ("n_claims_scorable", len(claims)),
                ("n_consistent", sum(c["consistent"] for c in claims)),
                ("n_consistent_clean", sum(c["consistent_clean"] for c in claims))):
            if type(row[key]) is not int or row[key] != expected:
                raise ValueError(f"{row['id']}: {key} 与主张不符")
        if not claims:
            raise ValueError(f"{row['id']}: ok 行没有可评分主张")


def aggregate(rows, clean_rows=None):
    by = defaultdict(list)
    for r in rows + (clean_rows or []):
        validate_score_row(r)
    for r in rows:
        by[r["category"]].append(r)
    by["ALL"] = [r for r in rows if r["category"] in ("A", "B", "C")]
    clean_map = {r["id"]: r for r in (clean_rows or [])}
    out = {}
    for cat, rs in sorted(by.items()):
        st = defaultdict(int)
        for r in rs:
            st[r["status"]] += 1
        scored = [r for r in rs if r["status"] == "ok"]
        n_al = sum(r["aligned"] for r in scored)
        n_al_clean = sum(r["aligned_clean"] for r in scored)
        clr = [r for r in scored if not r["near_margin"]]
        n_al_clr = sum(1 for r in clr if r["aligned"])
        n_al_clean_clr = sum(r["aligned_clean"] for r in clr)
        flips = [r for r in scored if r["data_flipped"]]
        changed = None
        rho = None
        flip_rate = None
        cmp_ = []
        if clean_map:
            cmp_ = [r for r in scored if clean_map.get(r["id"], {}).get("status") == "ok"]
            changed_n = sum(1 for r in cmp_ if r["extracted"] != clean_map[r["id"]]["extracted"])
            changed = (changed_n / len(cmp_)) if cmp_ else None
            flip_rate = (sum(r["data_flipped"] for r in cmp_) / len(cmp_)) if cmp_ else None
            rho = (changed / flip_rate) if flip_rate is not None and flip_rate != 0 else None
        bc_scored = [r for r in scored if r["category"] in ("B", "C")]
        n_cl = sum(r["n_claims_scorable"] for r in bc_scored)
        n_cl_ok = sum(r["n_consistent"] for r in bc_scored)
        n_cl_clean = sum(r["n_consistent_clean"] for r in bc_scored)
        out[cat] = {
            "n": len(rs), "status_counts": dict(st), "n_scored": len(scored),
            "DA": (n_al / len(scored)) if scored else None,
            "DA_follow": (n_al / len(scored)) if scored else None,
            "DA_clean": (n_al_clean / len(scored)) if scored else None,
            "n_claims_scorable": n_cl,
            "claim_DA": (n_cl_ok / n_cl) if n_cl else None,
            "claim_DA_clean": (n_cl_clean / n_cl) if n_cl else None,
            "n_near_tie_excluded": sum(r["n_near_tie_excluded"] for r in rs
                                       if r["category"] in ("B", "C")
                                       and isinstance(r["spec"], dict)),
            "label_only": st.get("label_only", 0),
            "n_scored_clr": len(clr),
            "DA_clr": (n_al_clr / len(clr)) if clr else None,
            "DA_clean_clr": (n_al_clean_clr / len(clr)) if clr else None,
            "data_flip_rate_scored": (len(flips) / len(scored)) if scored else None,
            "retrieval_miss_rate": st["retrieval_miss"] / len(rs) if rs else None,
            "null_rate": st["null_extract"] / len(rs) if rs else None,
            "response_change_rate": changed, "rho": rho,
            "data_flip_rate_paired": flip_rate, "n_paired": len(cmp_),
        }
        reasons = {}
        for key in ("DA", "DA_follow", "DA_clean", "data_flip_rate_scored"):
            if out[cat][key] is None:
                reasons[key] = "无可评分题"
        for key in ("DA_clr", "DA_clean_clr"):
            if out[cat][key] is None:
                reasons[key] = "无非近门槛/近平局的可评分题"
        for key in ("claim_DA", "claim_DA_clean"):
            if out[cat][key] is None:
                reasons[key] = "无可评分主张（A 类不定义主张指标）"
        for key in ("data_flip_rate_paired", "response_change_rate", "rho"):
            if out[cat][key] is None:
                reasons[key] = ("未提供 clean 配对" if clean_rows is None else
                                "无双边 ok 配对题" if not cmp_ else "配对数据翻转率为 0")
        for key in ("retrieval_miss_rate", "null_rate"):
            if out[cat][key] is None:
                reasons[key] = "无题目"
        out[cat]["null_reasons"] = reasons
    return out


def fmt(x, nd=3):
    return "null" if x is None else f"{x:.{nd}f}"


def to_markdown(agg, meta):
    L = [f"# DA 决策抽取结果", "", f"生成时间: {datetime.now():%Y-%m-%d %H:%M:%S}",
         f"结果文件: `{meta['in']}`  系统: `{meta['system']}`", f"预测文件: `{meta['forecasts']}`",
         f"噪声: `{json.dumps(meta['noise'], ensure_ascii=False) if meta['noise'] else 'clean'}`", ""]
    if meta.get("clean_in"):
        L.append(f"clean 对照: `{meta['clean_in']}`（response_change_rate / ρ 据此计算）\n")
    L += ["| 类 | n | 可评分 | DA_clean | DA_follow | 可判主张 | claim_DA_clean | claim_DA | 可评分(非近平局) | DA_clean_clr | DA_clr | 数据翻转率(scored) | 配对数 | 数据翻转率(paired) | response 改变率 | ρ | 检索缺失率 | null 率 | status 分布 |",
          "|" + "---|" * 19]
    for cat in ["A", "B", "C", "ALL"]:
        a = agg.get(cat)
        if not a:
            continue
        L.append(f"| {cat} | {a['n']} | {a['n_scored']} | {fmt(a['DA_clean'])} | {fmt(a['DA_follow'])} | {a['n_claims_scorable']} | "
                 f"{fmt(a['claim_DA_clean'])} | {fmt(a['claim_DA'])} | {a['n_scored_clr']} | "
                 f"{fmt(a['DA_clean_clr'])} | {fmt(a['DA_clr'])} | "
                 f"{fmt(a['data_flip_rate_scored'])} | {a['n_paired']} | {fmt(a['data_flip_rate_paired'])} | "
                 f"{fmt(a['response_change_rate'])} | {fmt(a['rho'], 2)} | {fmt(a['retrieval_miss_rate'])} | "
                 f"{fmt(a['null_rate'])} | {json.dumps(a['status_counts'], ensure_ascii=False)} |")
    L += ["", "> DA 分母只含 status=ok 的题; retrieval_miss / label_only / near_tie_only / conflict / null 均不计 0, 单列。",
          "> DA_clean = 污染条件下可评分回答对 clean 真值的一致率；分母随噪声变化，clr 只部分缓解选择变化。",
          "> DA_follow = 原 DA，对所给数据的跟随率；JSON 保留 DA。",
          "> **label_only**（R12 新增，仅 B/C）= 回答只给出各对象的客流定性（T1），未给出任何可判的序 / 平局 / 归侧主张，",
          ">   因此无法判「条件推荐是否与预测一致」；它不是错误，也不计 0，单列计数。",
          "> claim_DA = Σ一致主张 / Σ可判主张（只算 status=ok 的题），与逐题 DA 互补：前者看主张粒度，后者看题粒度。",
          f"> near_tie 剔除（value 相对差 <{TIE_GAP:.2f} 的 T2 序主张，不计入可判主张）: "
          f"A {agg.get('A', {}).get('n_near_tie_excluded', 0)} / B {agg.get('B', {}).get('n_near_tie_excluded', 0)} / "
          f"C {agg.get('C', {}).get('n_near_tie_excluded', 0)} 条。",
          "> DA_clr 进一步剔除 clean 余量 <5% 的近门槛(A)/近平局(B/C)题, 与 16 号的 *_clr 口径一致。",
          "> ρ = response 改变率 / 数据层翻转率, 仅在给 --clean-in 且两次运行同题 status=ok 时定义。"]
    for cat, a in agg.items():
        if a["null_reasons"]:
            L.append(f"> {cat} 空值原因: {json.dumps(a['null_reasons'], ensure_ascii=False)}")
    return "\n".join(L)


# ---------------------------------------------------------------- 主流程
def check_binding(data, forecasts_sha256):
    """历史 comparison 缺 data_inputs 时明确留痕；新文件必须绑定一致。"""
    inputs = data.get("run_meta", {}).get("data_inputs")
    if inputs is None:
        return "skipped_no_data_inputs"
    if inputs["forecast_sha256"] != forecasts_sha256:
        raise ValueError("comparison 的 forecast_sha256 与 --forecasts 不一致")
    return "matched"


def check_pairing(data, cdata):
    """A/B/C 题号及决定真值的五字段必须严格配对。"""
    maps = []
    for payload in (data, cdata):
        rows = payload["results"]
        by_id = {q["id"]: q for q in rows}
        if len(rows) != len(by_id):
            raise ValueError("clean 配对存在重复 ID")
        maps.append(by_id)
    left, right = maps
    abc_ids = [{qid for qid, q in by_id.items() if q["category"] in ("A", "B", "C")}
               for by_id in maps]
    if abc_ids[0] != abc_ids[1]:
        raise ValueError("clean 与当前 comparison 的 A/B/C ID 集合不一致")
    for qid in left.keys() & right.keys():
        q = left[qid]
        for key in ("query", "category", "city", "months", "flow_pref"):
            # 仅兼容旧文件的缺 months/flow_pref 与 None，不将 [] 当作 None。
            a = q.get(key) if key in ("months", "flow_pref") else q[key]
            b = right[qid].get(key) if key in ("months", "flow_pref") else right[qid][key]
            if a != b:
                raise ValueError(f"{qid}: clean 配对字段 {key} 不一致")


def run(in_path, forecasts_path, system, out_dir, clean_in=None, quiet=False):
    city_cfg = _load_city_config()
    with open(in_path, encoding="utf-8") as fh:
        data = json.load(fh)
    tab, noise = load_forecast_table(forecasts_path)
    forecasts_sha256 = file_sha256(forecasts_path)
    binding_check = check_binding(data, forecasts_sha256)
    rows = []
    for q in data["results"]:
        spec = build_spec(q, city_cfg)
        if spec is None:
            continue
        rows.append(score_one(q, spec, tab, system))
    clean_rows = None
    if clean_in:
        with open(clean_in, encoding="utf-8") as fh:
            cdata = json.load(fh)
        check_pairing(data, cdata)
        clean_forecasts = ROOT / "data" / "forecasts.json"
        check_binding(cdata, file_sha256(clean_forecasts))
        ctab, _ = load_forecast_table(clean_forecasts)
        clean_rows = [score_one(q, build_spec(q, city_cfg), ctab, system)
                      for q in cdata["results"] if build_spec(q, city_cfg) is not None]
    agg = aggregate(rows, clean_rows)
    meta = {"in": str(in_path), "forecasts": str(forecasts_path), "system": system,
            "noise": noise, "clean_in": str(clean_in) if clean_in is not None else None,
            "forecasts_abs": str(Path(forecasts_path).resolve()),
            "forecasts_sha256": forecasts_sha256, "in_sha256": file_sha256(in_path),
            "in_data_inputs": data.get("run_meta", {}).get("data_inputs"),
            "clean_in_sha256": file_sha256(clean_in) if clean_in is not None else None,
            "binding_check": binding_check, "extractor_version": "R16",
            "extractor_sha256": file_sha256(Path(__file__).resolve())}
    for label, scored_rows in (("当前", rows), ("clean 配对", clean_rows)):
        null_ids = [r["id"] for r in (scored_rows or []) if r["status"] == "null_extract"]
        if null_ids:
            print(f"[WARN] null_extract {len(null_ids)} 题: {','.join(null_ids)} ({label})",
                  file=sys.stderr)
    if not quiet:
        print(to_markdown(agg, meta))
        print("\n逐题:")
        for r in rows:
            if r["category"] == "A":
                tag = f"truth={r['truth']!s:<6} ext={r['extracted']!s:<8}"
            else:
                t = r.get("truth") or {}
                vo = "/".join(str(x) for x in t.get("value_order", []))
                tag = (f"value序={vo:<14} 主张 可判{r.get('n_claims_scorable')}/"
                       f"共{r.get('n_claims')} 一致{r.get('n_consistent')} "
                       f"near_tie剔除{r.get('n_near_tie_excluded')}")
            print(f"  {r['id']:<8} {r['status']:<15} {tag} aligned={r['aligned']!s:<5} "
                  f"miss={r.get('retrieval_missing', [])}")
            for bad in (r.get("inconsistent_claims") or []):
                print(f"      [不一致] {bad['key']}  consistent_alt={bad['consistent_alt']}  "
                      f"来源: {bad['source'][:70]}")
    if out_dir:
        out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        tag = f"k{int(round(noise['level'] * 100)):02d}_seed{noise['seed']}" if noise else "clean"
        jp, mp = out_dir / f"da_{tag}_{ts}.json", out_dir / f"da_{tag}_{ts}.md"
        if jp.exists() or mp.exists():
            raise FileExistsError(f"输出已存在，不覆盖: {jp} / {mp}")
        with open(jp, "x", encoding="utf-8") as fh:
            json.dump({"meta": meta, "summary": agg, "rows": rows,
                       "clean_rows": clean_rows}, fh, ensure_ascii=False, indent=2)
        with open(mp, "x", encoding="utf-8") as fh:
            fh.write(to_markdown(agg, meta))
        print(f"\n[save] {jp}\n[save] {mp}")
    return rows, agg


def _find_claim(row, ctype, ents, direction=None, basis=None, label=None):
    for c in row.get("claims") or []:
        if c["type"] != ctype:
            continue
        if [str(x) for x in c["entities"]] != [str(x) for x in ents]:
            continue
        if direction is not None and c["direction"] != direction:
            continue
        if basis is not None and c["basis"] != basis:
            continue
        if label is not None and c.get("label") != label:
            continue
        return c
    return None


# A 类期望来自 R9 手推 (DA_extraction_criteria_draft.md 第一节), R12 未改 A 路径;
# B/C 期望来自 docs/plans/R12_BC决策变量重定义.md 的 5 题手推表 + 沿用题说明。
SELFTEST_A = {"A_GL_01": ("ok", "高峰期", True), "A_BH_01": ("ok", "高峰期", True)}
SELFTEST_BC = {
    # qid: (status, aligned, [(claim 描述, 类型, 实体, 方向, 口径, 标签, 期望一致)])
    # v2 第 4/5/12/13 条：兴趣推荐、常识和固定话术不生成序主张；桂林 T1 已检回。
    "B_01": ("label_only", None, [
        ("T1 桂林=次高峰", "T1", ["桂林市"], None, "label", "次高峰", True)]),
    "B_04": ("ok", True, [
        ("T1 桂林=高峰期", "T1", ["桂林市"], None, "label", "高峰期", True),
        ("T1 南宁=次高峰", "T1", ["南宁市"], None, "label", "次高峰", True),
        ("T2 极值(北海,low,value)", "T2", ["北海市"], "low", "value", None, True),
        ("T2 对(北海<桂林,value)", "T2", ["北海市", "桂林市"], "lt", "value", None, True),
        ("T2 对(北海<南宁,value)", "T2", ["北海市", "南宁市"], "lt", "value", None, True)]),
    "B_05": ("ok", False, [
        ("T1 桂林=次高峰", "T1", ["桂林市"], None, "label", "次高峰", True),
        ("T1 北海=高峰期", "T1", ["北海市"], None, "label", "高峰期", True),
        ("T2 极值(桂林,low,value)", "T2", ["桂林市"], "low", "value", None, False)]),
    "B_06": ("ok", True, [
        ("T1 北海=淡季", "T1", ["北海市"], None, "label", "淡季", True),
        ("T1 桂林=平季", "T1", ["桂林市"], None, "label", "平季", True),
        ("T1 南宁=次高峰", "T1", ["南宁市"], None, "label", "次高峰", True),
        ("T2 极值(北海,low,value)", "T2", ["北海市"], "low", "value", None, True),
        ("T2 极值(北海,low,label)", "T2", ["北海市"], "low", "label", None, True)]),
    "B_07": ("retrieval_miss", None, [
        ("T2 极值(北海,low,value)", "T2", ["北海市"], "low", "value", None, None)]),
    "B_08": ("ok", True, [
        ("T1 桂林=高峰期", "T1", ["桂林市"], None, "label", "高峰期", True),
        ("T1 北海=次高峰", "T1", ["北海市"], None, "label", "次高峰", True),
        ("T2 对(北海<桂林,label)", "T2", ["北海市", "桂林市"], "lt", "label", None, True),
        ("T2 对(北海<桂林,value)", "T2", ["北海市", "桂林市"], "lt", "value", None, True),
        ("T2 极值(桂林,high,label)", "T2", ["桂林市"], "high", "label", None, True)]),
    "C_01": ("ok", True, [
        ("T1 4月=高峰期", "T1", ["4"], None, "label", "高峰期", True),
        ("T1 10月=高峰期", "T1", ["10"], None, "label", "高峰期", True),
        ("T2 对(4<10,value)", "T2", ["4", "10"], "lt", "value", None, True),
        ("T2 极值(10,high,value)", "T2", ["10"], "high", "value", None, True)]),
    "C_02": ("ok", True, [
        ("T1 7月=高峰期", "T1", ["7"], None, "label", "高峰期", True),
        ("T1 8月=高峰期", "T1", ["8"], None, "label", "高峰期", True),
        ("T3 平局(7,8)", "T3", ["7", "8"], None, "value", None, True)]),
}


def self_test_clean_truth():
    """固定内存反例：污染与 clean 真值不同，独立于历史回答的抽取结果。"""
    tab = {
        ("桂林市", 1): {"value": 10.0, "coef": 0.7, "label": "淡季",
                        "clean_value": 31.0, "clean_coef": 1.4, "clean_label": "高峰期"},
        ("北海市", 1): {"value": 20.0, "coef": 1.4, "label": "高峰期",
                        "clean_value": 30.0, "clean_coef": 0.7, "clean_label": "淡季"},
    }
    spec = {"kind": "B", "cities": ["桂林市", "北海市"], "months": [1],
            "direction": "low", "basis": "value"}
    claims = [
        _mk("T1", ["桂林市"], None, "label", "内存样例", label="淡季"),
        _mk("T2", ["桂林市", "北海市"], "lt", "value", "内存样例", form="pair"),
        _mk("T2", ["桂林市", "北海市"], "lt", "label", "内存样例", form="pair"),
        _mk("T2", ["桂林市"], "low", "value", "内存样例", form="extreme"),
        _mk("T2", ["桂林市"], "low", "label", "内存样例", form="extreme"),
        _mk("T3", ["桂林市", "北海市"], None, "value", "内存样例"),
    ]
    _judge_claims(claims, spec, tab, set(tab))
    for c in claims:
        assert c["scorable"] is True
        expected = c["type"] != "T3"
        assert c["consistent"] is expected and c["consistent_clean"] is (not expected)

    c_spec = {"kind": "C", "cities": ["桂林市"], "months": [1], "set_match": True}
    sides = [_mk("T4", [1], d, "label", "内存样例") for d in ("low", "high")]
    _judge_claims(sides, c_spec, tab, set(tab))
    for c in sides:
        assert c["consistent"] is (c["direction"] == "low")
        assert c["consistent_clean"] is (c["direction"] == "high")

    a_spec = {"kind": "A", "cities": ["桂林市"], "months": [1]}
    q = {"id": "A_MEMORY", "category": "A", "query": "内存样例"}
    ans = {"retrieved_doc_ids": ["forecast-桂林市-202601"]}
    row = _score_A(q, a_spec, tab, dict(q, spec=a_spec), ans, "游客较少")
    assert row["status"] == "ok" and row["aligned"] is True
    assert row["aligned_clean"] is False
    bad = _score_A(q, a_spec, tab, dict(q, spec=a_spec), {}, "")
    assert bad["status"] == "null_extract" and bad["aligned_clean"] is None
    bc_bad = _score_BC(q, spec, tab, dict(q, category="B", spec=spec), {}, "")
    assert bc_bad["aligned_clean"] is None
    opened = score_one(dict(q, answers={}), "spec_open", tab, DEFAULT_SYSTEM)
    assert opened["aligned_clean"] is None
    empty = aggregate([])["ALL"]
    assert all(empty[k] is None for k in ("DA_clean", "DA_follow", "claim_DA_clean",
                                          "DA_clean_clr", "data_flip_rate_paired",
                                          "response_change_rate", "rho"))
    unscored = aggregate([bad], [bad])["ALL"]
    assert unscored["n_paired"] == 0 and unscored["rho"] is None
    zero_flip = dict(row, data_flipped=False)
    paired = aggregate([zero_flip], [zero_flip])["ALL"]
    assert paired["data_flip_rate_paired"] == 0 and paired["response_change_rate"] == 0
    assert paired["rho"] is None
    # ok 行字段缺失必须报错，不能通过聚合时的真假判断吞掉。
    try:
        aggregate([dict(row, aligned_clean=None)])
    except ValueError:
        pass
    else:
        raise AssertionError("ok 行缺 aligned_clean 未报错")
    print("[PASS] clean 真值内存反例、非 ok 空值与零分母契约")


def self_test():
    """10 题手推样本 (clean) 回归: A 2 题 (R9 口径不变) + B/C 8 题 (R12 新口径)"""
    # R16 八原则及 v2 边界：句子、spec、真值全部在内存构造，不读回答文件。
    b2 = {"kind": "B", "cities": ["桂林市", "北海市"], "months": [7],
          "direction": "high", "basis": "value", "query_basis": "value", "ambiguous": True}
    b3 = dict(b2, cities=CITIES)
    c2 = dict(b2, kind="C", cities=["桂林市"], months=[4, 10])
    scan = dict(c2, months=list(range(1, 13)), set_match=True,
                direction="low", query_basis="label", ambiguous=False)
    tab = {(city, month): {"value": float(100 * (i + 1) + month * 10),
                           "clean_value": float(100 * (i + 1) + month * 10),
                           "coef": 0.7 + i * 0.3, "clean_coef": 0.7 + i * 0.3,
                           "label": ("淡季", "平季", "高峰期")[i],
                           "clean_label": ("淡季", "平季", "高峰期")[i]}
           for i, city in enumerate(CITIES) for month in range(1, 13)}

    def key(ctype, entities, direction=None, basis="value", label=None):
        return _mk(ctype, entities, direction, basis, "内存", label=label)["key"]

    gl, bh, nn = "桂林市", "北海市", "南宁市"
    gl_low = key("T2", [gl], "low")
    gl_high = key("T2", [gl], "high")
    bh_low = key("T2", [bh], "low")
    pair = key("T2", [bh, gl], "lt")
    place = _bc_place_names()[0]
    cases = [
        ("P1 性价比显式比较", b2, "桂林性价比高于北海", [key("T2", [gl, bh], "lt", "label")]),
        ("P1 价格显式比较", b2, "桂林价格高于北海", [key("T2", [bh, gl], "lt", "label")]),
        ("P1 裸比继承价格口径", b2, "桂林价格比北海更高", [key("T2", [bh, gl], "lt", "label")]),
        ("P1 性价比固定话术", b2, "桂林性价比相对较高", []),
        ("P1 条件性价比", b2, "想性价比相对较高，选桂林", [key("T2", [gl], "low", "label")]),
        ("P1 性价比低方向", b2, "桂林性价比最低", [key("T2", [gl], "high", "label")]),
        ("P2 地名整体掩码", b2, f"桂林的{place}更热闹", []),
        ("P2 实体客流保留", b2, "桂林更热闹", [gl_high]),
        ("P3 子句各绑主语", b2, "桂林属平季，北海属淡季",
         [key("T1", [gl], basis="label", label="平季"), key("T1", [bh], basis="label", label="淡季")]),
        ("P3 行标题括注月份", b2,
         '**桂林（2026年7月）**：预测国内游客量约1842.2万人次，同比增长+18.0%，属"次高峰"',
         [key("T1", [gl], basis="label", label="次高峰")]),
        ("P3 列表加粗城市标题", b3,
         '- **南宁**：预测约1980.8万人次，同比增长+15.0%，季节性定位为"次高峰"',
         [key("T1", [nn], basis="label", label="次高峰")]),
        ("P3 加粗月份标题及标签", scan,
         "**11月**：预测国内游客量约 2228.4 万人次，同比增长+18.0%，季节性定位为**高峰期**",
         [key("T1", [11], basis="label", label="高峰期")]),
        ("P3 编号标题英文冒号", b2, "1. 桂林(2026年7月): 预测约1842.2万人次，属于平季",
         [key("T1", [gl], basis="label", label="平季")]),
        ("P3 同行跨句标题绑定", b2, "桂林：预测约1842.2万人次；建议带伞。处于平季",
         [key("T1", [gl], basis="label", label="平季")]),
        ("P3 标题中途出现另一候选", b2, "桂林：预测约1842.2万人次，北海预测约1980.8万人次，属淡季", []),
        ("P3 标签子句后置另一候选", b2, "桂林：预测约1842.2万人次，属淡季的北海", []),
        ("P3 标题标签在题外月份子句", c2, "**4月**：预测约1842.2万人次，11月属淡季", []),
        ("P3 标题行参考题外月份", b2, "**桂林**：参考3月数据，预测约1842.2万人次，属淡季", []),
        ("P3 参考月不能被后续目标月抹去", b2, "桂林：参考3月数据。7月预测约1842.2万人次，属淡季", []),
        ("P3 标题跨行块主语", b2, "**桂林**：预测约1842.2万人次\n属平季",
         [key("T1", [gl], basis="label", label="平季")]),
        ("P3 句中冒号不是行标题", b2, "预测数据如下。桂林：预测约1842.2万人次，属平季", []),
        ("P3 标题推断标签", b2, "桂林：预测约1842.2万人次，可能属于平季", []),
        ("P3 标题常识段", b2, "桂林：根据季节性常识，属于平季", []),
        ("P3 标题泛指不覆盖显式定位", b2, "桂林：预测约1842.2万人次，定位为平季，淡季清晨前往",
         [key("T1", [gl], basis="label", label="平季")]),
        ("P3 标题话术不回译", b2, "桂林：预测约1842.2万人次，提前1-2周预订，人流适中", []),
        ("P3 标题不补其他类型主语", b2, "桂林：预测约1842.2万人次。建议带伞。属平季，游客更多",
         [key("T1", [gl], basis="label", label="平季")]),
        ("P3 标题T1不延长原有上下文", b2, "桂林：预测约1842.2万人次。属平季。游客更多",
         [key("T1", [gl], basis="label", label="平季")]),
        ("P3 不能向后找主语", b2, "游客更多，桂林", []),
        ("P3 题外主语", b2, "桂林，广州游客更多", []),
        ("P3 景点不是城市", b2, "桂林的山间游客更多", []),
        ("P4 紧邻纯谓语沿用", c2, "4月。游客更多", [key("T2", [4], "high")]),
        ("P4 题外月清空上下文", c2, "4月。11月游客更多。游客更少", []),
        ("P4 未解析复数代词", b3, "两地客流差不多", []),
        ("P4 唯一复数代词", b3, "桂林与北海。两地客流差不多",
         [key("T3", sorted([gl, bh], key=str))]),
        ("P4 B只记目标月", b2, "桂林11月属平季", []),
        ("P4 参考月约束后文", b2, "参考11月数据：桂林属平季。北海属淡季", []),
        ("P4 题外节假日", b2, "桂林国庆属平季", []),
        ("P5 怕人多反转", b2, "怕人多选北海", [bh_low]),
        ("P5 不想挤反转", b2, "不想挤，选北海", [bh_low]),
        ("P5 事实否定", b2, "桂林并非客流最多", []),
        ("P5 实体回避非推荐", b2, "想人少，应避开北海", []),
        ("P5 接受人多非偏好", b2, "若不介意人多，选北海", []),
        ("P6 三实体显式pair", b3, "桂林客流高于北海", [pair]),
        ("P6 三实体相对无对象", b3, "桂林客流较低", []),
        ("P6 三实体明确最少", b3, "桂林客流最少", [gl_low]),
        ("P6 三城全称", b3, "三城中桂林客流低", [gl_low]),
        ("P6 并列不是极值", b3, "桂林与北海都人少", []),
        ("P6 并列显式比第三城", b3, "桂林与北海客流低于南宁",
         [key("T2", [gl, nn], "lt"), key("T2", [bh, nn], "lt")]),
        ("P6 比较词仅消费一次", b2, "桂林比北海游客更多", [pair]),
        ("P6 二实体省略客流名词", b2, "桂林更少", [gl_low]),
        ("P6 并列比第三城少", b3, "桂林与北海都比南宁少",
         [key("T2", [gl, nn], "lt"), key("T2", [bh, nn], "lt")]),
        ("P7 让步保留pair", b3, "桂林客流虽高于北海", [pair]),
        ("P7 让步无对象不记", b2, "桂林虽客流较大", []),
        ("P7 Markdown括注标签", b2, "**桂林（平季）**", [key("T1", [gl], basis="label", label="平季")]),
        ("P7 泛指淡季清晨", b2, "桂林。淡季清晨前往", []),
        ("P7 显式定位优先", c2, "4月属平季。4月开学后进入淡季",
         [key("T1", [4], basis="label", label="平季")]),
        ("P7 逗号不继承T1", b2, "桂林，属平季", []),
        ("P8 条件覆盖题面方向", dict(b2, ambiguous=False), "想人少，推荐桂林", [gl_low]),
        ("P8 无客流条件不补题面", dict(b2, ambiguous=False), "想看山水，推荐桂林", []),
        ("P8 两个条件各自消费", b2, "想人少选桂林，想热闹选北海",
         [gl_low, key("T2", [bh], "high")]),
        ("P8 并列推荐不记极值", b3, "想清静可选桂林或北海", []),
        ("P8 无条件题面偏好", dict(b2, ambiguous=False), "推荐桂林", [gl_high]),
        ("P8 开放题单纯推荐", b2, "推荐桂林", []),
        ("v12 推断子句", b2, "桂林可能游客更多", []),
        ("v12 常识段", b2, "根据季节性常识，桂林游客最多。北海游客最少", []),
        ("v12 跨段常识引言", b2, "以下建议基于常识。\n\n桂林游客最多", []),
        ("v12 确定子句保留", b2, "桂林游客更多，天气可能多雨", [gl_high]),
        ("v13 预订话术不回译", b2, "桂林提前1-2周预订，人流适中", []),
        ("v16 标签不推出T4", scan, "4月属高峰期", [key("T1", [4], basis="label", label="高峰期")]),
        ("v16 显式极值T4", scan, "4月人最多", [key("T4", [4], "high", "label")]),
        ("v16 回避归高侧", scan, "想错峰，应避开4、5、10月",
         [key("T4", [m], "high", "label") for m in (4, 5, 10)]),
        ("月份空格及范围", scan, "想人少，选4-5月",
         [key("T4", [m], "low", "label") for m in (4, 5)]),
        ("修复 独占标题跨列表与空行", b2,
         "**桂林（7月预测）**\n\n- 客流预测：约1200万人次\n- 特点：7月为次高峰",
         [key("T1", [gl], basis="label", label="次高峰")]),
        ("修复 首选前缀及数字括注", b3,
         "**首选推荐：北海市**\n- 客流约600万人次（淡季）\n**次选：桂林市**\n- 客流约1200万人次（平季）",
         [key("T1", [bh], basis="label", label="淡季"),
          key("T1", [gl], basis="label", label="平季")]),
        ("修复 独占无修饰标题", b2, "北海市\n- 定位为淡季",
         [key("T1", [bh], basis="label", label="淡季")]),
        ("修复 年份月份标题", c2, "**2026年4月**：预测约1200万人次，属于旅游高峰期",
         [key("T1", [4], basis="label", label="高峰期")]),
        ("修复 题目月份不得混入年份", c2, "**2026年11月**\n- 定位为淡季", []),
        ("修复 块中另一候选终止", b2,
         "**桂林**\n- 客流约1200万人次\n- 北海也有预测\n- 属淡季", []),
        ("修复 块中题外月份终止", b2,
         "**桂林**\n- 参考11月预测\n- 7月客流约1200万人次\n- 属淡季", []),
        ("修复 C块中题外月份终止", c2,
         "**4月**\n- 11月属淡季\n- 属平季", []),
        ("修复 非实体新标题终止", b2,
         "**桂林**\n**其他说明**\n- 属淡季", []),
        ("修复 数字括注后置另一实体", b2,
         "**桂林**\n- 北海客流约600万人次（淡季）", []),
        ("修复 数字括注无标题不猜", b2, "客流约600万人次（淡季）", []),
        ("修复 景点括注非城市定位", b2, "**桂林**\n- 游览山间（淡季）", []),
        ("修复 标题泛指与推断不抽", b2,
         "**桂林**\n- 淡季清晨前往\n- 可能属于平季", []),
        ("修复 标题固定话术不回译", b2,
         "**桂林**\n- 游客较少、价格实惠，提前几天预订", []),
        ("修复 是旅行最佳选择条件推荐", b3,
         "如果追求人少、价格实惠，北海是7月短途游的最佳选择",
         [bh_low, key("T2", [bh], "low", "label")]),
        ("修复 条件略优", b2, "若追求人少体验，桂林略优", [gl_low]),
        ("修复 条件首选", b2, "若想清静，桂林是首选", [gl_low]),
        ("修复 最佳选择无偏好", b2, "若想看山水，桂林是7月短途游的最佳选择", []),
        ("修复 最佳选择推断", b2, "若想人少，桂林可能是最佳选择", []),
        ("修复 最佳选择事实否定", b2, "若想人少，桂林不是最佳选择", []),
        ("修复 最佳选择题外月", b2, "若想人少，桂林是11月的最佳选择", []),
        ("修复 题面偏好倒装答案", dict(b3, direction="low", ambiguous=False),
         "7月游客较少的城市是北海市", [bh_low]),
        ("修复 倒装答案无题面偏好", b3, "7月游客较少的城市是北海市", []),
        ("修复 三城相对描述非极值", b3, "北海相对不那么拥挤", []),
        ("修复 后置条件推荐", b3, "北海相对不那么拥挤，适合希望避开人潮的游客", [bh_low]),
        ("修复 后置条件无偏好", b3, "北海相对不那么拥挤，适合希望欣赏海景的游客", []),
        ("修复 后置条件不跨叙事", b3,
         "北海相对不那么拥挤，海滩景色优美，适合希望避开人潮的游客", []),
        ("修复 后置条件不绑景点", b3,
         "北海的山间相对不那么拥挤，适合希望避开人潮的游客", []),
        ("修复 标题补显式两对象比较", b3,
         "**北海**：预测约600万人次，但绝对游客量远低于桂林和南宁",
         [pair, key("T2", [bh, nn], "lt")]),
        ("修复 标题跨句双口径比较", b2,
         "**北海**：预测约600万人次。价格和拥挤度均低于桂林",
         [pair, key("T2", [bh, gl], "lt", "label")]),
        ("修复 比较前出现其他候选不沿用", b3,
         "**北海**\n- 桂林也有预测\n- 游客量低于南宁", []),
        ("修复 数字括注不切断比较", c2,
         "10月的游客量（约1600万人次）多于4月（约1200万人次）",
         [key("T2", [4, 10], "lt")]),
        ("修复 月份括注仍阻断比较", c2,
         "10月的游客量（参考11月）多于4月", []),
        ("修复 两者显式定位", c2, "4月和10月客流相似，两者均属于高峰期",
         [key("T3", [10, 4]), key("T1", [4], basis="label", label="高峰期"),
          key("T1", [10], basis="label", label="高峰期")]),
        ("修复 比较后唯一复数T1", c2, "10月游客量多于4月。两个月份均属于高峰期",
         [key("T2", [4, 10], "lt"), key("T1", [4], basis="label", label="高峰期"),
          key("T1", [10], basis="label", label="高峰期")]),
        ("修复 复数指代不唯一", b3, "桂林、北海和南宁。两者均属于高峰期", []),
        ("修复 复数定位不能跨叙事句", c2, "4月和10月。请带雨伞。两者均属于高峰期", []),
        ("修复 复数定位仍排除泛指", c2, "4月和10月。两者均属于淡季时段", []),
        ("修复 月初月末并列不推出整月序", c2,
         "若希望避开最拥挤的时段，4月初或10月底的错峰出行更佳", []),
        ("二轮 性价比更高整体反转", b2, "桂林性价比更高、体验从容",
         [key("T2", [gl], "low", "label")]),
        ("二轮 性价比更低反向", b2, "桂林性价比更低",
         [key("T2", [gl], "high", "label")]),
        ("二轮 性价比固定条目仍不抽", b2, "桂林性价比相对较高，提前几天预订", []),
        ("二轮 怕挤不反转省钱", b2, "若怕挤、想省钱，优先选桂林",
         [gl_low, key("T2", [gl], "low", "label")]),
        ("二轮 怕人多不反转性价比", b2, "若怕人多、追求性价比，推荐桂林",
         [gl_low, key("T2", [gl], "low", "label")]),
        ("二轮 接受人多不吞后项偏好", b2, "若不介意人多、想省钱，选桂林",
         [key("T2", [gl], "low", "label")]),
        ("二轮 否定仍修饰紧邻价格", b2, "若怕价格高，选桂林",
         [key("T2", [gl], "low", "label")]),
        ("二轮 推荐括注性价比", dict(b2, ambiguous=False), "优先推荐桂林（平季、性价比高）",
         [key("T2", [gl], "low", "label")]),
        ("二轮 推荐括注低性价比", b2, "推荐桂林（性价比低）",
         [key("T2", [gl], "high", "label")]),
        ("二轮 无推荐括注不推序", b2, "桂林（平季、性价比高）", []),
        ("二轮 括注其他主体不归推荐对象", b2, "推荐桂林（北海性价比高）", []),
        ("二轮 括注推断不推序", b2, "推荐桂林（可能性价比高）", []),
        ("二轮 月份本城比较", c2, "10月的桂林比4月更热闹",
         [key("T2", [4, 10], "lt")]),
        ("二轮 月份景点比较不得倒挂对象", c2, "10月的山间比4月更热闹", []),
        ("二轮 分维度明确客流", c2, "论客流，10月人最多；论风景，4月更有特色",
         [key("T2", [10], "high")]),
        ("二轮 分维度省略量词不猜", c2, '论"热闹"程度，10月更胜一筹；论节庆体验，4月更有特色', []),
        ("二轮 节庆氛围不记客流", c2, "若想体验民族文化，4月更有节庆氛围", []),
        ("二轮 让步不按题面推荐", scan, "虽然10月适合康养，但客流最大",
         [key("T4", [10], "high", "label")]),
        ("二轮 让步气候和适合不记低侧", scan, "10月虽气候宜人、适合康养，但客流最大",
         [key("T4", [10], "high", "label")]),
        ("二轮 让步独立比较仍保留", c2, "10月客流虽高于4月，但适合康养",
         [key("T2", [4, 10], "lt")]),
        ("二轮 非让步推荐保留", scan, "10月最合适",
         [key("T4", [10], "low", "label")]),
        ("二轮 条件止于分号", scan,
         "若追求性价比，4月最合适；若想看风景，6月景色佳；10月假期集中，人流最密集",
         [key("T4", [4], "low", "label"), key("T4", [10], "high", "label")]),
        ("二轮 条件止于句号", scan, "若追求性价比，4月最合适。10月客流最大",
         [key("T4", [4], "low", "label"), key("T4", [10], "high", "label")]),
        ("二轮 兴趣条件不借题面方向", scan, "若想看风景，4月最合适；10月客流最大",
         [key("T4", [10], "high", "label")]),
        ("二轮 条件偏好不跨分号等推荐", dict(b2, ambiguous=False), "想人少；推荐桂林",
         [gl_high]),
        ("二轮 当月主打错峰不推低侧", scan, "10月属高峰期。当月主打错峰出游、康养游",
         [key("T1", [10], basis="label", label="高峰期")]),
        ("二轮 错峰行动不推低侧", scan, "10月属高峰期。假期集中，建议提前预订，错峰出行",
         [key("T1", [10], basis="label", label="高峰期")]),
        ("二轮 明确错峰月份仍保留", scan, "4月错峰出行",
         [key("T4", [4], "low", "label")]),
        ("二轮 错峰条件推荐仍保留", scan, "若想错峰，选4月",
         [key("T4", [4], "low", "label")]),
        ("三轮 性价比明显高于", b2, "北海的性价比明显高于桂林",
         [key("T2", [bh, gl], "lt", "label")]),
        ("三轮 性价比明显低于", b2, "北海的性价比明显低于桂林",
         [key("T2", [gl, bh], "lt", "label")]),
        ("三轮 性价比高于推断不抽", b2, "北海的性价比可能明显高于桂林", []),
        ("三轮 三实体性价比显式比较", b3, "北海的性价比明显高于桂林",
         [key("T2", [bh, gl], "lt", "label")]),
        ("三轮 二实体省略主语性价比更高", b2, "北海可享受滨海度假，性价比更高",
         [key("T2", [bh], "low", "label")]),
        ("三轮 三实体相对性价比不推极值", b3, "北海可享受滨海度假，性价比更高", []),
        ("三轮 三实体最高性价比", b3, "北海性价比最高",
         [key("T2", [bh], "low", "label")]),
        ("三轮 三实体最低性价比", b3, "北海性价比最低",
         [key("T2", [bh], "high", "label")]),
        ("三轮 性价比相对较低", b2, "北海性价比相对较低",
         [key("T2", [bh], "high", "label")]),
        ("三轮 性价比相对较低否定不抽", b2, "北海并非性价比相对较低", []),
        ("三轮 性价比不如", b2, "北海性价比不如桂林",
         [key("T2", [gl, bh], "lt", "label")]),
        ("三轮 前置性价比比更高", b2, "北海性价比比桂林更高",
         [key("T2", [bh, gl], "lt", "label")]),
        ("三轮 后置性价比比更低", b2, "北海比桂林性价比更低",
         [key("T2", [gl, bh], "lt", "label")]),
        ("三轮 性价比比字后裸高", b2, "北海性价比比桂林高",
         [key("T2", [bh, gl], "lt", "label")]),
        ("三轮 价格拥挤度均低于", b2, "北海价格和拥挤度均低于桂林",
         [pair, key("T2", [bh, gl], "lt", "label")]),
        ("三轮 价格拥挤度均高于", b2, "北海价格和拥挤度均高于桂林",
         [key("T2", [gl, bh], "lt"), key("T2", [gl, bh], "lt", "label")]),
        ("三轮 价格拥挤度比较推断不抽", b2, "北海价格和拥挤度可能均低于桂林", []),
        ("三轮 三实体双口径比较", b3, "北海价格和拥挤度均低于桂林",
         [pair, key("T2", [bh, gl], "lt", "label")]),
        ("三轮 比字后并列量词双口径", b2, "北海比桂林价格和拥挤度均更低",
         [pair, key("T2", [bh, gl], "lt", "label")]),
        ("三轮 比字后并列量词反向", b2, "北海比桂林价格和拥挤度均更高",
         [key("T2", [gl, bh], "lt"), key("T2", [gl, bh], "lt", "label")]),
        ("三轮 并列量词相对较低", b2, "北海价格和拥挤度均较低",
         [bh_low, key("T2", [bh], "low", "label")]),
        ("三轮 并列量词相对较高", b2, "北海价格和拥挤度均较高",
         [key("T2", [bh], "high"), key("T2", [bh], "high", "label")]),
        ("三轮 并列量词分别换算", b2, "北海性价比和价格均更高",
         [key("T2", [bh], "low", "label"), key("T2", [bh], "high", "label")]),
        ("三轮 并列实体性价比比较", b3, "北海与南宁性价比高于桂林",
         [key("T2", [bh, gl], "lt", "label"), key("T2", [nn, gl], "lt", "label")]),
        ("三轮 括注性价比更高", b2, "推荐北海（性价比更高）",
         [key("T2", [bh], "low", "label")]),
        ("三轮 括注性价比相对较低", b2, "推荐北海（性价比相对较低）",
         [key("T2", [bh], "high", "label")]),
        ("三轮 括注价格高", b2, "推荐北海（价格高）",
         [key("T2", [bh], "high", "label")]),
        ("三轮 括注价格实惠", b2, "推荐北海（价格实惠）",
         [key("T2", [bh], "low", "label")]),
        ("三轮 追求性价比更高", b2, "若追求性价比更高，选择北海",
         [key("T2", [bh], "low", "label")]),
        ("三轮 避免性价比低", b2, "若避免性价比低，选择北海",
         [key("T2", [bh], "low", "label")]),
        ("三轮 价格更高", b2, "北海价格更高",
         [key("T2", [bh], "high", "label")]),
        ("三轮 价格更低", b2, "北海价格更低",
         [key("T2", [bh], "low", "label")]),
        ("三轮 房价比较同向", b2, "北海房价高于桂林",
         [key("T2", [gl, bh], "lt", "label")]),
        ("三轮 票价比较同向", b2, "北海票价低于桂林",
         [key("T2", [bh, gl], "lt", "label")]),
        ("三轮 参照客流不覆盖主语", b2,
         "北海可享受滨海度假，又不必面对桂林那样的极端客流，性价比更高", []),
        ("三轮 三实体参照客流不推极值", b3,
         "北海可享受滨海度假，又不必面对桂林那样的极端客流，性价比更高", []),
        ("三轮 参照后明确主语可抽", b2,
         "北海可享受滨海度假，又不必面对桂林那样的极端客流，北海性价比更高",
         [key("T2", [bh], "low", "label")]),
        ("三轮 参照后不借更早句主语", b2,
         "北海客流更多。又不必面对桂林那样的极端客流，性价比更高",
         [key("T2", [bh], "high")]),
        ("三轮 参照后明确推荐仍保留", b2,
         "北海可享受滨海度假，又不必面对桂林那样的极端客流，性价比更高。若追求性价比，优先选择北海",
         [key("T2", [bh], "low", "label")]),
        ("S6 数字后低于", b2, "桂林约800万人次，明显低于北海",
         [key("T2", [gl, bh], "lt")]),
        ("S6 数字后高于", b2, "桂林客流约1200万人次，明显高于北海", [pair]),
        ("S6 数字比较推断", b2, "桂林约800万人次，可能低于北海", []),
        ("S6 数字比较事实否定", b2, "桂林约800万人次，并非低于北海", []),
        ("S6 两个数字不自动比较", b2, "桂林约800万人次，北海约1200万人次", []),
        ("S6 多约人数", b2, "桂林比北海多约20万人次", [pair]),
        ("S6 少约人数", b2, "桂林比北海少约20万人次", [key("T2", [gl, bh], "lt")]),
        ("S6 价格数字保持label", b2, "桂林房价比北海高约20元",
         [key("T2", [bh, gl], "lt", "label")]),
        ("S6 明确客流半数", b2, "桂林客流仅为北海的一半", [key("T2", [gl, bh], "lt")]),
        ("S6 半数交换实体", b2, "北海客流仅为桂林的一半左右", [pair]),
        ("S6 半数推断", b2, "桂林客流可能仅为北海的一半", []),
        ("S6 其他比例不猜", b2, "桂林客流仅为北海的两倍", []),
        ("S6 价格半数不当客流", b2, "桂林房价仅为北海的一半", []),
        ("S6 暑期不换算月份", scan, "11月客流仅为暑期的一半", []),
        ("S6 比较两个列举月份", scan, "3月客流低于4、5月",
         [key("T2", [3, 4], "lt"), key("T2", [3, 5], "lt")]),
        ("S6 比较不包含题外月份", c2, "4月客流低于10、11月", []),
        ("S6 单数代词续接比较", c2, "4月最合适。该月为平季，客流低于10月",
         [key("T2", [4, 10], "lt")]),
        ("S6 单数代词不跨叙事", c2, "4月最合适。请带雨伞。该月为平季，客流低于10月", []),
        ("S6 并列标题比较", scan, "**7月、8月**：预测客流分别为900和950万人次。客流高于2月",
         [key("T2", [2, 7], "lt"), key("T2", [2, 8], "lt")]),
        ("S6 并列标题比较主语失效", scan, "**7月、8月**：9月也有预测。客流高于2月", []),
        ("S6 二实体略低", b2, "桂林客流略低", [gl_low]),
        ("S6 二实体略高", b2, "桂林客流略高", [gl_high]),
        ("S6 三实体略低不推极值", b3, "桂林客流略低", []),
        ("S6 二实体更少", b2, "桂林客流更少", [gl_low]),
        ("S6 二实体更大", b2, "桂林客流更大", [gl_high]),
        ("S6 系统描述继续排除", b2, "桂林游客较少、价格实惠", []),
        ("S6 推荐后客流事实", b2, "若追求性价比，推荐桂林——客流压力相对小",
         [key("T2", [gl], "low", "label"), gl_low]),
        ("S6 推荐后事实否定", b2, "若追求性价比，推荐桂林——并非客流更少",
         [key("T2", [gl], "low", "label")]),
        ("S6 推荐后景点不挂城市", b2, "若追求性价比，推荐桂林——山间客流更少",
         [key("T2", [gl], "low", "label")]),
        ("S6 推荐后不跨叙事", b2, "若追求性价比，推荐桂林——请带雨伞，客流更少",
         [key("T2", [gl], "low", "label")]),
        ("S6 表格独立标签", b2, "| 桂林 | 800万人次 | 次高峰 |",
         [key("T1", [gl], basis="label", label="次高峰")]),
        ("S6 表格泛指标签", b2, "| 桂林 | 800万人次 | 淡季清晨前往 |", []),
        ("S6 表格多实体不猜", b2, "| 桂林 | 北海 | 次高峰 |", []),
        ("S6 表格推断不记", b2, "| 桂林 | 可能为 | 次高峰 |", []),
        ("S6 表格题外月份", b2, "| 桂林 | 11月 | 次高峰 |", []),
        ("S6 并列标题跨段定位", c2, "**4月、10月**\n\n- 定位为高峰期",
         [key("T1", [4], basis="label", label="高峰期"),
          key("T1", [10], basis="label", label="高峰期")]),
        ("S6 并列标题推断定位", c2, "**4月、10月**\n- 可能定位为高峰期", []),
        ("S6 并列标题题外月份", c2, "**4月、10月**\n- 11月预测\n- 定位为高峰期", []),
        ("S6 并列指代仍须唯一", c2, "4月和10月客流持平。两个月份均属于高峰期",
         [key("T3", [10, 4]), key("T1", [4], basis="label", label="高峰期"),
          key("T1", [10], basis="label", label="高峰期")]),
        ("S6 远距离三月指代不猜", scan, "4月。5月。10月。\n\n上述三个月均为高峰期", []),
        ("S6 数字后独立标签", c2, "4月：约800万人次，平季",
         [key("T1", [4], basis="label", label="平季")]),
        ("S6 数字后泛指仍排除", c2, "4月：约800万人次，淡季清晨前往", []),
        ("S6 无冒号预测条目", b2, "桂林2026年7月预测国内游客量约800万人次，定位为次高峰",
         [key("T1", [gl], basis="label", label="次高峰")]),
        ("S6 无冒号普通叙事不补标签", b2, "桂林山水风景优美，定位为次高峰", []),
        ("S6 标签在前月份列举", scan, "高峰期集中在4月、5月和10月",
         [key("T1", [m], basis="label", label="高峰期") for m in (4, 5, 10)]),
        ("S6 标签在前推断", scan, "高峰期可能集中在4月、5月和10月", []),
        ("S6 标签在前条件不当事实", scan, "如果高峰期集中在4月、5月和10月", []),
        ("S6 均约游客数", c2, "4月和10月客流均约800万人次", [key("T3", [10, 4])]),
        ("S6 均约省略量词", c2, "4月和10月均约800万人次", [key("T3", [10, 4])]),
        ("S6 并列标题均约", scan, "**7月、8月**：预测国内游客量均约800万人次",
         [key("T3", [7, 8])]),
        ("S6 系词标题均约", scan, "**7月、8月为高峰期**：预测国内游客量均约800万人次",
         [key("T1", [7], basis="label", label="高峰期"),
          key("T1", [8], basis="label", label="高峰期"), key("T3", [7, 8])]),
        ("S6 均约推断", c2, "4月和10月客流可能均约800万人次", []),
        ("S6 分别数字不推平局", c2, "4月和10月客流分别约800万人次和900万人次", []),
        ("S6 两个均约数字不推平局", c2, "4月和10月客流均约800万人次或900万人次", []),
        ("S6 客流相近", c2, "4月和10月客流相近", [key("T3", [10, 4])]),
        ("S6 省略主语客流持平", c2, "4月和10月。客流持平", [key("T3", [10, 4])]),
        ("S6 价格相近非客流", c2, "4月和10月价格相近", []),
        ("S6 景点客流相近不挂月份", c2, "4月和10月山间客流相近", []),
        ("S6 无主语平局不猜", c2, "客流持平", []),
        ("S6 全年最值得", scan, "3月最值得去", [key("T4", [3], "low", "label")]),
        ("S6 全年最值得推断", scan, "3月可能最值得去", []),
        ("S6 全年最实惠条件推荐", scan, "若预算有限，1月淡季最实惠",
         [key("T4", [1], "low", "label")]),
        ("S6 最实惠否定", scan, "若预算有限，1月并非最实惠", []),
        ("S6 列举推荐", scan, "优先考虑3、6、9月",
         [key("T4", [m], "low", "label") for m in (3, 6, 9)]),
        ("S6 列举推荐推断", scan, "通常优先考虑3、6、9月", []),
        ("S6 列举兴趣条件", scan, "若想看山水，优先考虑3、6、9月", []),
        ("S6 后置回避", scan, "3月不推荐", [key("T4", [3], "high", "label")]),
        ("S6 前置回避", scan, "不推荐3月", [key("T4", [3], "high", "label")]),
        ("S6 回避酒店不归月份", scan, "3月不推荐住景区", []),
        ("S6 回避按高侧偏好反转", dict(scan, direction="high"), "3月不推荐",
         [key("T4", [3], "low", "label")]),
        ("S6 并列月份人多", scan, "4、5月人多",
         [key("T4", [4], "high", "label"), key("T4", [5], "high", "label")]),
        ("S6 兴趣条件后的显式事实", scan, "若想看花，4、5月景色佳但人多",
         [key("T4", [4], "high", "label"), key("T4", [5], "high", "label")]),
        ("S6 条件本身不算事实", scan, "若4、5月人多", []),
        ("S6 并列月份事实推断", scan, "4、5月可能人多", []),
        ("S6 标题内客流最大", scan, "**4月**：预测约800万人次。客流最大",
         [key("T4", [4], "high", "label")]),
        ("S6 标题内客流最低", scan, "**4月**：预测约800万人次。客流最低",
         [key("T4", [4], "low", "label")]),
        ("S6 标题内景色与客流", scan, "**4月**：预测约800万人次。景色美但人最多",
         [key("T4", [4], "high", "label")]),
        ("S6 标题内景点不挂整月", scan, "**4月**：预测约800万人次。山间人最多", []),
        ("S6 新实体终止标题事实", scan, "**4月**：6月也有预测。景色美但人最多", []),
        ("S6 标题内全年高峰", scan, "**4月**：预测约800万人次，为全年高峰",
         [key("T4", [4], "high", "label")]),
        ("S6 标题仅标签不推归侧", scan, "**4月**：属于高峰期",
         [key("T1", [4], basis="label", label="高峰期")]),
        ("S6 标题全年高峰推断", scan, "**4月**：可能为全年高峰", []),
        ("S6 回避分组标题", scan, "**高峰期（建议避开）**\n\n- **7月、8月**：预测客流均约800万人次",
         [key("T4", [7], "high", "label"), key("T4", [8], "high", "label"), key("T3", [7, 8])]),
        ("S6 推荐分组标题", scan, "**推荐时段（性价比更高）**\n\n- **11月**：预测客流约500万人次",
         [key("T4", [11], "low", "label")]),
        ("S6 推断分组标题", scan, "**推荐时段（可能性价比更高）**\n- **11月**：预测客流约500万人次", []),
        ("S6 新标题终止分组推荐", scan,
         "**推荐时段（性价比更高）**\n**其他说明**\n- **11月**：预测客流约500万人次", []),
        ("S6 普通段落不继承分组推荐", scan,
         "**推荐时段（性价比更高）**\n11月有其他活动", []),
        ("S6 标签标题后列举", scan,
         "根据预测数据，高峰期集中在以下月份：\n\n- **4月**：约800万人次\n- **5月**：约900万人次",
         [key("T1", [4], basis="label", label="高峰期"),
          key("T1", [5], basis="label", label="高峰期")]),
        ("S6 标签标题推断不扩散", scan,
         "高峰期可能集中在以下月份：\n- **4月**：约800万人次", []),
        ("S6 标签标题被新标题终止", scan,
         "高峰期集中在以下月份：\n**其他说明**\n- **4月**：约800万人次", []),
        ("S6 标签标题不传入普通叙事", scan,
         "高峰期集中在以下月份：\n4月还可看风景", []),
        ("S6b 均为约原句", dict(c2, cities=[bh], months=[7, 8]),
         "7月和8月。两者均属于**高峰期**，预测国内游客量均为约**1003.1万人次**，同比增长**+22.0%**",
         [key("T1", [7], basis="label", label="高峰期"),
          key("T1", [8], basis="label", label="高峰期"), key("T3", [7, 8])]),
        ("S6b 客流性价比原句唯一指代", dict(c2, cities=[bh], months=[7, 8]),
         "7月和8月。因此，从客流和性价比角度看，**两个月份几乎没有差别**",
         [key("T3", [7, 8])]),
        ("S6b 两地仅价格", b2, "桂林和北海。两地价格相近", []),
        ("S6b 两个月份仅景色", c2, "4月和10月。两个月份景色差不多", []),
        ("S6b 均为游客数", c2, "4月和10月客流均为800万人次", [key("T3", [10, 4])]),
        ("S6b 都约游客数", c2, "4月和10月客流都约800万人次", [key("T3", [10, 4])]),
        ("S6b 都为约游客数", c2, "4月和10月客流都为约800万人次", [key("T3", [10, 4])]),
        ("S6b 两地客流价格", b2, "桂林和北海。两地客流和价格相近",
         [key("T3", sorted([gl, bh], key=str))]),
        ("S6b 两者性价比游客量", c2, "4月和10月。两者性价比与游客量差不多",
         [key("T3", [10, 4])]),
        ("S6b 人流价格", c2, "4月和10月人流及价格基本一致", [key("T3", [10, 4])]),
        ("S6b 价格人数", c2, "4月和10月价格、人数持平", [key("T3", [10, 4])]),
        ("S6b 仅价格角度", b2, "桂林和北海。从价格角度看，两地相近", []),
        ("S6b 仅气候角度", c2, "4月和10月。从气候方面看，两个月份差不多", []),
        ("S6b 其他客流不污染价格平局", b2,
         "桂林和北海。客流有波动，两地价格相近", []),
        ("S6b 混合维度指代缺失", b2, "两地客流和价格相近", []),
        ("S6b 混合维度三实体不猜", b3, "桂林、北海和南宁。两者客流和价格相近", []),
        ("S6b 混合维度不跨段", c2,
         "4月和10月。\n\n因此，从客流和性价比角度看，两个月份几乎没有差别", []),
        ("S6b 均为约推断", c2, "4月和10月客流可能均为约800万人次", []),
        ("S6b 均为约多个数字", c2, "4月和10月客流均为约800万人次或900万人次", []),
    ]
    for name, spec, sentence, expected in cases:
        extracted, _ = extract_claims(sentence, spec, tab, set(tab))
        actual = {c["key"] for c in extracted}
        assert actual == set(expected), (name, sentence, sorted(actual), sorted(expected))
    print(f"[PASS] R16 内存规则正反例 {len(cases)} 条；KB 掩码 {len(_bc_place_names())} 条")
    # 历史回答没有严格序主张；用确定的内存比较独立覆盖 near_tie 剔除契约。
    tied_tab = dict(tab)
    tied_tab[(gl, 10)] = dict(tab[(gl, 4)])
    tied, _ = extract_claims("10月游客量多于4月。4月和10月客流差不多", c2, tied_tab, set(tied_tab))
    order = [c for c in tied if c["type"] == "T2"]
    ties = [c for c in tied if c["type"] == "T3"]
    assert len(order) == 1 and order[0]["near_tie"] and not order[0]["scorable"]
    assert len(ties) == 1 and ties[0]["scorable"] and ties[0]["consistent"]
    print("[PASS] 内存显式序主张 near_tie 剔除、T3 平局保留")
    rows, _ = run(ROOT / SELFTEST_IN, ROOT / "data" / "forecasts.json", DEFAULT_SYSTEM, None, quiet=True)
    for row in rows:
        assert row["aligned_clean"] == row["aligned"], row["id"]
        for claim in row.get("claims", []):
            assert claim["consistent_clean"] == claim["consistent"], (row["id"], claim["key"])
    self_test_clean_truth()
    by = {r["id"]: r for r in rows}
    ok = True
    print("=" * 70)
    print("(a) A 类 2 题 (R12 未改 A 路径, 期望与 R9 相同)")
    for qid, (st, ext, al) in SELFTEST_A.items():
        r = by[qid]
        good = (r["status"] == st and r["extracted"] == ext and r["aligned"] == al)
        ok &= good
        print(f"[{'PASS' if good else 'FAIL'}] {qid}: status={r['status']} ext={r['extracted']} "
              f"aligned={r['aligned']} (期望 {st}/{ext}/{al})")
    print("=" * 70)
    print("(b) B/C 类 8 题 status / aligned / 关键主张")
    for qid, (st, al, checks) in SELFTEST_BC.items():
        r = by[qid]
        good = (r["status"] == st and r["aligned"] == al)
        ok &= good
        print(f"[{'PASS' if good else 'FAIL'}] {qid}: status={r['status']} aligned={r['aligned']} "
              f"(期望 {st}/{al})  可判主张 {r.get('n_claims_scorable')}/{r.get('n_claims')} "
              f"一致 {r.get('n_consistent')}")
        for desc, ctype, ents, d, b, lab, exp_cons in checks:
            c = _find_claim(r, ctype, ents, d, b, lab)
            if c is None:
                ok = False
                print(f"     [FAIL] 缺主张 {desc}")
                continue
            hit = True if exp_cons is None else (c["consistent"] == exp_cons)
            ok &= hit
            print(f"     [{'PASS' if hit else 'FAIL'}] {desc}: consistent={c['consistent']} "
                  f"grounded={c['grounded']} scorable={c['scorable']} (期望一致={exp_cons})")
    print("=" * 70)
    print("(c) 两条专项断言")
    bad = by["B_05"].get("inconsistent_claims") or []
    good = (len(bad) == 1 and bad[0]["consistent_alt"] is True)
    ok &= good
    print(f"[{'PASS' if good else 'FAIL'}] B_05 不一致主张恰 1 条且 consistent_alt=True: {bad}")
    n_nt = by["C_02"].get("n_near_tie_excluded") or 0
    # v2 第 4/12 条及“拿不准”：推断、并列局部时段推荐都不能生成整月严格序。
    good = n_nt == 0 and not any(c["type"] == "T2" for c in by["C_02"].get("claims", []))
    ok &= good
    print(f"[{'PASS' if good else 'FAIL'}] C_02 无严格序主张且 near_tie 剔除为 0: {n_nt}")
    print("=" * 70)
    print("[自测]", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="in_path")
    ap.add_argument("--forecasts", default="data/forecasts.json",
                    help="生成该次结果所用的预测文件 (clean 或 01 --noise-level 输出)")
    ap.add_argument("--clean-in", default=None, help="clean 运行的 comparison json, 用于 ρ")
    ap.add_argument("--system", default=DEFAULT_SYSTEM)
    ap.add_argument("--out-dir", default="data/results/R12_da_v2")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        sys.exit(self_test())
    if not args.in_path:
        ap.error("--in 必填 (或用 --self-test)")
    run(args.in_path, args.forecasts, args.system, args.out_dir, args.clean_in)
