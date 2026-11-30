#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
25_query_expand_controlled.py —— T4 · 题集受控扩展: 种子 → 槽位替换扩展 → v2 候选集

零 API、零模型、纯 CPU（只用 json / re）。输入三份文件:
  1. data/query_pool/seeds_manual_v1.json         31 条真实采集种子（母本）
  2. data/query_pool/expansion_rules_v1.json      T4 规则文件（模板 18 条 / 扩展 26 条 / D 类 9 条）
  3. data/query_pool/T3_dureader/candidates.jsonl T3 的 DuReader 候选池（D 类原句来源）
另加 test_queries.TEST_QUERIES 的现有 50 题。

"受控"的含义（docs/plans/T4_题集受控扩展.md，研究者已确认）:
  - 扩展只替换题面里的**月份槽或城市槽**，其余文字逐字保留，不调 LLM、不做同义改写；
  - 模板、槽值、新 id、月份与城市标注全部由规则文件逐条写死，本脚本只做确定性渲染 + 校验 + 合并 + 报告；
  - 现有 50 题 dict **逐字节拷贝、不加任何键**；种子只加 origin="seed_real"；
  - 不改 test_queries.py / seeds_manual_v1.json / 17 / 20 / 24 号脚本，不重归类旧题。

纪律:
  - 缺输入、模板回放不等于母本、槽值未在模板中出现、transform 与槽位差不符、id 冲突：一律 raise，不静默跳过。
  - 三个内容文件（expanded.json / queryset_v2_candidate.json / report.md）两次运行逐字节相同；
    时间戳只进 run_meta.json。

用法:
    python 25_query_expand_controlled.py --self-test
    python 25_query_expand_controlled.py [--seeds PATH] [--rules PATH] [--dureader PATH] [--out-dir DIR]
"""
import argparse
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from collections import Counter, OrderedDict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent
DEFAULT_SEEDS = ROOT / "data/query_pool/seeds_manual_v1.json"
DEFAULT_RULES = ROOT / "data/query_pool/expansion_rules_v1.json"
DEFAULT_DUREADER = ROOT / "data/query_pool/T3_dureader/candidates.jsonl"
DEFAULT_OUT_DIR = ROOT / "data/query_pool/T4_expand"

CATEGORY_ORDER = ["A", "B", "C", "D", "E", "F"]
ORIGIN_ORDER = ["legacy_v1", "seed_real", "dureader_D", "expanded"]
TYPE_BY_CATEGORY = {"A": "time_sensitive", "B": "comparative", "C": "cross_period",
                    "D": "static", "E": "adversarial", "F": "persona"}
CITIES = ["桂林市", "北海市", "南宁市"]
CHINESE_MONTH = {1: "一", 2: "二", 3: "三", 4: "四", 5: "五", 6: "六",
                 7: "七", 8: "八", 9: "九", 10: "十", 11: "十一", 12: "十二"}
CITY_SLOT_PREFIX = "C"
MONTH_SLOT_PREFIX = "M"
TIME_WORD_RE = re.compile(r"几月|什么时候")


# ---------------------------------------------------------------- 模块复用（与 24 号同法）
def _load_module(filename, modname):
    spec = importlib.util.spec_from_file_location(modname, ROOT / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


DA = _load_module("17_da_extract.py", "da_extract_mod")
POOL = _load_module("24_query_pool_from_dureader.py", "query_pool_mod")
TQ = _load_module("test_queries.py", "test_queries_mod")

build_spec = DA.build_spec
detect_cities = DA.detect_cities
months_in = DA.months_in
MONTH_RE = DA.MONTH_RE
SEASON_PATTERN = POOL.SEASON_PATTERN          # 复用 24 号常量，不复制粘贴
SEASON_RE = re.compile(SEASON_PATTERN)
LEGACY_QUERIES = TQ.TEST_QUERIES_V1


# ---------------------------------------------------------------- 工具
def warn(msg):
    print(f"[WARN] {msg}", file=sys.stderr)


def git_head():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=str(ROOT), stderr=subprocess.DEVNULL
        ).decode().strip()
    except Exception:
        return None


def md5_of(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def require_file(path, what):
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"缺输入：{what} 不存在或不是文件: {p}")
    return p


def dump_json(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"


# ---------------------------------------------------------------- 渲染
def month_text(value, month_form):
    """月份槽渲染。int → 按 month_form 渲染；str（节假日原词）→ 逐字沿用（只用于回放母本）。"""
    if isinstance(value, bool):
        raise ValueError(f"月份槽值不能是布尔: {value!r}")
    if isinstance(value, int):
        if not 1 <= value <= 12:
            raise ValueError(f"月份槽值越界: {value!r}")
        if month_form == "arabic":
            return f"{value}月"
        if month_form == "chinese":
            return f"{CHINESE_MONTH[value]}月"
        raise ValueError(f"月份槽为整数但模板未声明 month_form: {month_form!r}")
    if isinstance(value, str):
        return value
    raise ValueError(f"月份槽值类型不支持: {value!r}")


def slot_text(key, value, month_form):
    if key.startswith(MONTH_SLOT_PREFIX):
        return month_text(value, month_form)
    if key.startswith(CITY_SLOT_PREFIX):
        if not isinstance(value, str):
            raise ValueError(f"城市槽值必须是字符串: {key}={value!r}")
        return value
    raise ValueError(f"未知槽位前缀: {key!r}")


def render(template, slots, month_form):
    text = template
    for key in sorted(slots):
        holder = "{" + key + "}"
        if holder not in template:
            raise ValueError(f"槽值未在模板中出现: {holder} 不在模板 {template!r} 里")
        text = text.replace(holder, slot_text(key, slots[key], month_form))
    left = re.findall(r"\{[^{}]*\}", text)
    if left:
        raise ValueError(f"模板渲染后仍有未填槽位 {left}: {text!r}")
    return text


def slot_order_key(key):
    """transform 串的槽位顺序：城市槽在前，月份槽在后，同类按键名排序。"""
    return (0 if key.startswith(CITY_SLOT_PREFIX) else 1, key)


def derive_transform(parent_slots, slots, month_form):
    """从槽位差推出 transform 串，用于与规则文件写死的值对比（不符即 raise）。"""
    parts = []
    for key in sorted(slots, key=slot_order_key):
        old, new = parent_slots[key], slots[key]
        if old == new:
            continue
        kind = "city" if key.startswith(CITY_SLOT_PREFIX) else "month"
        parts.append(f"{kind}: {slot_text(key, old, month_form)}→{slot_text(key, new, month_form)}")
    return "; ".join(parts)


# ---------------------------------------------------------------- 输入
def load_seeds(path):
    with open(require_file(path, "种子文件"), encoding="utf-8") as fh:
        seeds = json.load(fh)
    if not isinstance(seeds, list) or not seeds:
        raise ValueError(f"种子文件格式异常: {path}")
    return seeds


def load_rules(path):
    with open(require_file(path, "规则文件"), encoding="utf-8") as fh:
        rules = json.load(fh)
    for key in ("rules_version", "templates", "expansions", "dureader_D",
                "dureader_D_excluded", "legacy_noncompliant_v1_1", "acceptance_targets"):
        if key not in rules:
            raise ValueError(f"规则文件缺字段 {key}: {path}")
    return rules


def load_pool(path):
    recs = OrderedDict()
    with open(require_file(path, "DuReader 候选池"), encoding="utf-8") as fh:
        for i, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except Exception as exc:
                raise ValueError(f"{path} 第 {i} 行解析失败: {exc}")
            recs[obj["pool_id"]] = obj
    if not recs:
        raise ValueError(f"DuReader 候选池为空: {path}")
    return recs


# ---------------------------------------------------------------- 构建
def replay_templates(rules, seed_by_id):
    """18 个模板用 parent_slots 回放，必须与母本 query 逐字相等。返回逐条结果。"""
    results = []
    for pid, tpl in rules["templates"].items():
        if pid not in seed_by_id:
            raise KeyError(f"模板母本不在种子文件中: {pid}")
        got = render(tpl["template"], tpl["parent_slots"], tpl.get("month_form"))
        want = seed_by_id[pid]["query"]
        results.append((pid, got, want, got == want))
    return results


def build_expansions(rules, seed_by_id):
    out = []
    for item in rules["expansions"]:
        pid = item["parent_id"]
        if pid not in rules["templates"]:
            raise KeyError(f"{item['id']}: 母本 {pid} 没有模板")
        tpl = rules["templates"][pid]
        parent = seed_by_id[pid]
        form = tpl.get("month_form")
        slots = dict(tpl["parent_slots"])
        for k, v in item["slots"].items():
            if k not in slots:
                raise KeyError(f"{item['id']}: 槽位 {k} 不在母本 {pid} 的 parent_slots 中")
            slots[k] = v
        query = render(tpl["template"], slots, form)
        derived = derive_transform(tpl["parent_slots"], item["slots"], form)
        if derived != item["transform"]:
            raise ValueError(f"{item['id']}: transform 与槽位差不符，"
                             f"规则写 {item['transform']!r}，由槽位差推出 {derived!r}")
        cat = item["id"].split("_")[0]
        if cat not in TYPE_BY_CATEGORY:
            raise ValueError(f"{item['id']}: 无法从 id 判定类别")
        out.append(OrderedDict([
            ("id", item["id"]),
            ("category", cat),
            ("type", TYPE_BY_CATEGORY[cat]),
            ("city", item["city"]),
            ("query_original", parent["query_original"]),
            ("query", query),
            ("months", list(item["months"])),
            ("flow_pref", None),
            ("persona", None),
            ("rationale", f"受控扩展自 {pid}（{item['transform']}）；" + parent["rationale"]),
            ("source", f"受控扩展自 {pid}；母本来源：" + parent["source"]),
            ("source_url", parent["source_url"]),
            ("notes", ""),
            ("origin", "expanded"),
            ("parent_id", pid),
            ("transform", item["transform"]),
        ]))
    return out


def build_dureader_d(rules, pool):
    out = []
    for item in rules["dureader_D"]:
        pid = item["pool_id"]
        if pid not in pool:
            raise KeyError(f"{item['id']}: pool_id {pid} 不在候选池中")
        rec = pool[pid]
        src = rec["source"]
        split = src.split("/", 1)[1] if "/" in src else src
        out.append(OrderedDict([
            ("id", item["id"]),
            ("category", "D"),
            ("type", "static"),
            ("city", item["city"]),
            ("pool_id", pid),
            ("query_original", rec["question"]),
            ("query", rec["question"]),
            ("months", []),
            ("flow_pref", None),
            ("persona", None),
            ("rationale", "DuReader 真实提问，纯静态，考注入预测后不劣化"),
            ("source", f"DuReader 2.0 {split}/{rec['source_id']}"),
            ("source_url", None),
            ("origin", "dureader_D"),
        ]))
    return out


def merge_all(legacy, seeds, dureader, expanded):
    """合并顺序：类别 A/B/C/D/E/F；同类内 旧题 → 种子 → D → 扩展，各自保持原顺序。"""
    groups = {"legacy_v1": legacy, "seed_real": seeds,
              "dureader_D": dureader, "expanded": expanded}
    merged = []
    for cat in CATEGORY_ORDER:
        for origin in ORIGIN_ORDER:
            for q in groups[origin]:
                if q["category"] == cat:
                    merged.append(q)
    n_in = sum(len(v) for v in groups.values())
    if len(merged) != n_in:
        raise ValueError(f"合并丢题：输入 {n_in} 条，合并后 {len(merged)} 条（类别字段异常？）")
    ids = [q["id"] for q in merged]
    dup = [i for i, c in Counter(ids).items() if c > 1]
    if dup:
        raise ValueError(f"id 冲突: {sorted(dup)}")
    return merged


# ---------------------------------------------------------------- 统计
def origin_of(q):
    return q.get("origin") or "legacy_v1"


def months_of(q):
    """题面月份：months 字段优先（手册 v1.1），无字段/空则回落到题面正则。"""
    ms = q.get("months")
    if ms:
        return sorted({int(m) for m in ms})
    return months_in(q["query"])


def city_cfg():
    return DA._load_city_config()


def b_city_set(q, cfg):
    return set(detect_cities(q["query"], *cfg))


def compute_stats(merged, rules, cfg, pool=None):
    by_cat = Counter(q["category"] for q in merged)
    by_origin = Counter(origin_of(q) for q in merged)
    cat_origin = Counter((q["category"], origin_of(q)) for q in merged)

    a_by_city = Counter(q["city"] for q in merged if q["category"] == "A")
    coverage = {}
    for city in CITIES:
        ms = set()
        for q in merged:
            if q["category"] == "A" and q["city"] == city:
                ms |= set(months_of(q))
        coverage[city] = sorted(ms)

    gl_nn, three_city = [], []
    for q in merged:
        if q["category"] != "B":
            continue
        cs = b_city_set(q, cfg)
        if cs == {"桂林市", "南宁市"}:
            gl_nn.append(q["id"])
        if len(cs) == 3:
            three_city.append(q["id"])

    specs = []
    for q in merged:
        if q["category"] not in ("A", "B", "C"):
            continue
        spec = build_spec(q, cfg)
        if isinstance(spec, str):
            specs.append((q["id"], origin_of(q), spec, None))
        elif isinstance(spec, dict):
            specs.append((q["id"], origin_of(q), "dict", bool(spec.get("set_match"))))
        else:
            specs.append((q["id"], origin_of(q), f"UNEXPECTED:{type(spec).__name__}", None))

    pool_unique, accounting_ok = [], None
    if pool is not None:
        pool_unique = [pid for pid, r in pool.items() if r.get("dup_of") is None]
        selected = {it["pool_id"] for it in rules["dureader_D"]}
        excluded = set(rules["dureader_D_excluded"])
        accounting_ok = (selected | excluded) == set(pool_unique) and not (selected & excluded)
        if not accounting_ok:
            warn("D 类挑选 + 排除清单 与候选池去重后全集不相等，"
                 f"选入 {len(selected)} / 排除 {len(excluded)} / 去重后 {len(pool_unique)}")
    return {
        "by_cat": by_cat, "by_origin": by_origin, "cat_origin": cat_origin,
        "a_by_city": a_by_city, "coverage": coverage,
        "gl_nn": gl_nn, "three_city": three_city, "specs": specs,
        "pool_unique": pool_unique, "pool_accounting_ok": accounting_ok,
    }


def acceptance_rows(merged, stats, rules):
    """手册第六节整体验收，逐项 (项, 实测, 目标, 通过)。"""
    tg = rules["acceptance_targets"]
    total = len(merged)
    abc = sum(stats["by_cat"][c] for c in ("A", "B", "C"))
    lo, hi = tg["total_range"]
    rows = [
        ("总题数", total, f"{lo}–{hi}", lo <= total <= hi),
        ("A+B+C", abc, f">= {tg['abc_min']}", abc >= tg["abc_min"]),
        ("B 类桂林-南宁对", len(stats["gl_nn"]), f">= {tg['gl_nn_pair_min']}",
         len(stats["gl_nn"]) >= tg["gl_nn_pair_min"]),
        ("B 类三城题", len(stats["three_city"]), f">= {tg['three_city_min']}",
         len(stats["three_city"]) >= tg["three_city_min"]),
    ]
    for city in CITIES:
        n = len(stats["coverage"][city])
        rows.append((f"{city} A 类月份覆盖", f"{n}/12", f">= {tg['a_month_coverage_min']}",
                     n >= tg["a_month_coverage_min"]))
    for cat in CATEGORY_ORDER:
        target = tg["category_targets"][cat]
        got = stats["by_cat"][cat]
        dev = (got - target) / target
        rows.append((f"{cat} 类计数偏差", f"{got}/{target} = {dev:+.1%}",
                     f"|偏差| <= {tg['category_dev_max']:.0%}",
                     abs(dev) <= tg["category_dev_max"] + 1e-9))
    return rows


# ---------------------------------------------------------------- 报告
def render_report(merged, stats, rules, replay, expanded, dureader, cfg):
    L = []
    L.append("# T4 题集受控扩展报告 · v2 候选集（未定稿）\n")
    L.append(f"- 规则版本: {rules['rules_version']}；本文件不含时间戳（时间戳见 run_meta.json）")
    L.append("- 扩展方式: 只替换母本题面的月份槽 / 城市槽，其余文字逐字保留，不调 LLM")
    L.append(f"- 模板回放: {sum(1 for r in replay if r[3])}/{len(replay)} 条与母本逐字相等\n")

    L.append("## 1. 类别 × 来源计数\n")
    L.append("| 类别 | " + " | ".join(ORIGIN_ORDER) + " | 小计 |")
    L.append("|---" * (len(ORIGIN_ORDER) + 2) + "|")
    for cat in CATEGORY_ORDER:
        cells = [str(stats["cat_origin"][(cat, o)]) for o in ORIGIN_ORDER]
        L.append(f"| {cat} | " + " | ".join(cells) + f" | {stats['by_cat'][cat]} |")
    L.append("| **合计** | " + " | ".join(str(stats["by_origin"][o]) for o in ORIGIN_ORDER)
             + f" | {len(merged)} |")
    L.append("")
    L.append("A 类按市: " + "；".join(f"{c} {stats['a_by_city'][c]}" for c in CITIES) + "\n")

    L.append("## 2. A 类每市 12 个月覆盖矩阵\n")
    L.append("| 城市 | " + " | ".join(f"{m}月" for m in range(1, 13)) + " | 覆盖数 |")
    L.append("|---" * 14 + "|")
    for city in CITIES:
        got = set(stats["coverage"][city])
        cells = ["✓" if m in got else "·" for m in range(1, 13)]
        L.append(f"| {city} | " + " | ".join(cells) + f" | {len(got)}/12 |")
    L.append("")
    for city in CITIES:
        miss = [m for m in range(1, 13) if m not in set(stats["coverage"][city])]
        L.append(f"- {city} 缺月: {miss}")
    L.append("")

    L.append("## 3. B 类桂林-南宁对与三城题\n")
    L.append(f"- 桂林-南宁对 {len(stats['gl_nn'])} 条: {', '.join(stats['gl_nn'])}")
    L.append(f"- 三城题 {len(stats['three_city'])} 条: {', '.join(stats['three_city'])}\n")

    L.append("## 4. 手册第六节整体验收\n")
    L.append("| 项 | 实测 | 目标 | 判定 |")
    L.append("|---|---|---|---|")
    n_fail = 0
    for name, got, want, ok in acceptance_rows(merged, stats, rules):
        n_fail += (not ok)
        L.append(f"| {name} | {got} | {want} | {'PASS' if ok else 'FAIL'} |")
    L.append(f"\n验收不通过项: {n_fail}\n")

    L.append("## 5. 全部 A/B/C 的 17 号 build_spec 状态\n")
    L.append("| id | 来源 | build_spec | set_match |")
    L.append("|---|---|---|---|")
    for qid, origin, status, sm in stats["specs"]:
        L.append(f"| {qid} | {origin} | {status} | {'—' if sm is None else sm} |")
    non_dict = [(q, o, s) for q, o, s, _ in stats["specs"] if s != "dict"]
    set_match_all = [q for q, _, _, sm in stats["specs"] if sm]
    set_match_new = [q for q, o, _, sm in stats["specs"] if sm and o != "legacy_v1"]
    L.append(f"\n- 非 dict 状态 {len(non_dict)} 条: "
             + "；".join(f"{q}（{o}）→ {s}" for q, o, s in non_dict))
    L.append(f"- set_match=True（全体 A/B/C）{len(set_match_all)} 条: {', '.join(set_match_all)}")
    L.append(f"- set_match=True（仅非旧题）{len(set_match_new)} 条: {', '.join(set_match_new)}\n")

    L.append("## 6. 旧 50 题在手册 v1.1 下的不合规条目（原样保留，定稿时裁定）\n")
    for qid, why in rules["legacy_noncompliant_v1_1"].items():
        L.append(f"- `{qid}`: {why}")
    L.append("")

    L.append("## 7. 26 条扩展清单\n")
    L.append("| 新 id | 母本 | transform | 题面 | months | city |")
    L.append("|---|---|---|---|---|---|")
    for q in expanded:
        L.append(f"| {q['id']} | {q['parent_id']} | {q['transform']} | {q['query']} | "
                 f"{q['months']} | {q['city']} |")
    L.append("")

    L.append("## 8. D 类 DuReader 挑选与排除\n")
    L.append("| 新 id | pool_id | 原句 | city | source |")
    L.append("|---|---|---|---|---|")
    for q in dureader:
        L.append(f"| {q['id']} | {q['pool_id']} | {q['query']} | {q['city']} | {q['source']} |")
    pool_uniq = [r for r in stats["pool_unique"]]
    n_sel, n_exc = len(dureader), len(rules["dureader_D_excluded"])
    L.append(f"\n候选池去重后（dup_of is None）{len(pool_uniq)} 条 = 选入 {n_sel} + 排除 {n_exc}"
             f"；两者并集是否等于去重后全集: {stats['pool_accounting_ok']}\n")
    L.append("| pool_id | 原因 |")
    L.append("|---|---|")
    for pid, why in rules["dureader_D_excluded"].items():
        L.append(f"| {pid} | {why} |")
    L.append("")
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- 主流程
def build_all(args):
    seeds = load_seeds(args.seeds)
    rules = load_rules(args.rules)
    pool = load_pool(args.dureader)
    seed_by_id = {q["id"]: q for q in seeds}
    if len(seed_by_id) != len(seeds):
        raise ValueError("种子文件内 id 重复")

    replay = replay_templates(rules, seed_by_id)
    bad = [(pid, got, want) for pid, got, want, ok in replay if not ok]
    if bad:
        lines = "\n".join(f"  {pid}: 回放 {got!r} != 母本 {want!r}" for pid, got, want in bad)
        raise ValueError("模板回放不等于母本（规则文件抄录有误，须回报研究者，不得自行改动）:\n" + lines)

    legacy = [json.loads(json.dumps(q, ensure_ascii=False)) for q in LEGACY_QUERIES]
    seeds_out = []
    for q in seeds:
        item = OrderedDict(q)
        item["origin"] = "seed_real"
        seeds_out.append(item)
    expanded = build_expansions(rules, seed_by_id)
    dureader = build_dureader_d(rules, pool)

    known = {q["id"] for q in legacy} | {q["id"] for q in seeds_out}
    for q in expanded + dureader:
        if q["id"] in known:
            raise ValueError(f"新 id 与旧题 / 种子冲突: {q['id']}")
        known.add(q["id"])

    merged = merge_all(legacy, seeds_out, dureader, expanded)
    return {"seeds": seeds, "rules": rules, "pool": pool, "replay": replay,
            "legacy": legacy, "seeds_out": seeds_out, "expanded": expanded,
            "dureader": dureader, "merged": merged}


def run(args):
    art = build_all(args)
    merged, rules = art["merged"], art["rules"]
    cfg = city_cfg()
    stats = compute_stats(merged, rules, cfg, art["pool"])

    inputs = OrderedDict([
        ("seeds", {"path": str(args.seeds), "md5": md5_of(args.seeds)}),
        ("rules", {"path": str(args.rules), "md5": md5_of(args.rules)}),
        ("dureader", {"path": str(args.dureader), "md5": md5_of(args.dureader)}),
        ("legacy", {"path": "test_queries.py", "md5": md5_of(ROOT / "test_queries.py")}),
    ])
    head = git_head()

    meta = OrderedDict([
        ("script", "25_query_expand_controlled.py"),
        ("round", "T4"),
        ("status", "候选集，未定稿；test_queries.py 未改"),
        ("rules_version", rules["rules_version"]),
        ("generated_from", OrderedDict([("git_head", head), ("inputs", inputs)])),
        ("n_total", len(merged)),
        ("counts_by_category", {c: stats["by_cat"][c] for c in CATEGORY_ORDER}),
        ("counts_by_origin", {o: stats["by_origin"][o] for o in ORIGIN_ORDER}),
        ("counts_by_category_origin",
         {c: {o: stats["cat_origin"][(c, o)] for o in ORIGIN_ORDER} for c in CATEGORY_ORDER}),
        ("a_class_by_city", {c: stats["a_by_city"][c] for c in CITIES}),
        ("a_month_coverage", stats["coverage"]),
        ("gl_nn_pair_ids", stats["gl_nn"]),
        ("three_city_ids", stats["three_city"]),
        ("legacy_noncompliant_v1_1", sorted(rules["legacy_noncompliant_v1_1"])),
        ("dureader_pool", OrderedDict([
            ("n_records", len(art["pool"])),
            ("n_unique", len(stats["pool_unique"])),
            ("n_selected", len(art["dureader"])),
            ("n_excluded", len(rules["dureader_D_excluded"])),
            ("accounting_ok", stats["pool_accounting_ok"]),
        ])),
    ])

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "expanded.json").write_text(dump_json(art["expanded"]), encoding="utf-8")
    (out_dir / "queryset_v2_candidate.json").write_text(
        dump_json(OrderedDict([("meta", meta), ("questions", merged)])), encoding="utf-8")
    (out_dir / "report.md").write_text(
        render_report(merged, stats, rules, art["replay"], art["expanded"], art["dureader"], cfg),
        encoding="utf-8")

    run_meta = OrderedDict([
        ("script", "25_query_expand_controlled.py"),
        ("round", "T4"),
        ("generated_at", datetime.now().isoformat(timespec="seconds")),
        ("git_head", head),
        ("args", {"seeds": str(args.seeds), "rules": str(args.rules),
                  "dureader": str(args.dureader), "out_dir": str(out_dir)}),
        ("inputs", inputs),
        ("rules_version", rules["rules_version"]),
        ("n_total", len(merged)),
        ("n_legacy", len(art["legacy"])), ("n_seeds", len(art["seeds_out"])),
        ("n_dureader_D", len(art["dureader"])), ("n_expanded", len(art["expanded"])),
        ("counts_by_category", {c: stats["by_cat"][c] for c in CATEGORY_ORDER}),
        ("counts_by_origin", {o: stats["by_origin"][o] for o in ORIGIN_ORDER}),
        ("n_template_replay_ok", sum(1 for r in art["replay"] if r[3])),
        ("n_templates", len(art["replay"])),
        ("reused_modules", {"17_da_extract.py": ["build_spec", "detect_cities",
                                                 "months_in", "MONTH_RE", "_load_city_config"],
                            "24_query_pool_from_dureader.py": ["SEASON_PATTERN"],
                            "test_queries.py": ["TEST_QUERIES"]}),
    ])
    (out_dir / "run_meta.json").write_text(dump_json(run_meta), encoding="utf-8")

    rows = acceptance_rows(merged, stats, rules)
    print("-" * 68)
    print(f"[merge ] 总数 {len(merged)} = 旧题 {len(art['legacy'])} + 种子 "
          f"{len(art['seeds_out'])} + D {len(art['dureader'])} + 扩展 {len(art['expanded'])}")
    print("[cat   ] " + " ".join(f"{c}={stats['by_cat'][c]}" for c in CATEGORY_ORDER))
    print("[A/city] " + " ".join(f"{c}={stats['a_by_city'][c]}" for c in CITIES))
    print("[cover ] " + " ".join(f"{c}={len(stats['coverage'][c])}/12" for c in CITIES))
    print(f"[B     ] 桂林-南宁对={len(stats['gl_nn'])} 三城题={len(stats['three_city'])}")
    non_dict = [(q, s) for q, _, s, _ in stats["specs"] if s != "dict"]
    print(f"[spec  ] A/B/C {len(stats['specs'])} 条；非 dict {len(non_dict)} 条: "
          + "；".join(f"{q}→{s}" for q, s in non_dict))
    for name, got, want, ok in rows:
        print(f"[{'PASS' if ok else 'FAIL'}] {name} = {got} (目标 {want})")
    n_fail = sum(1 for *_x, ok in rows if not ok)
    if n_fail:
        warn(f"验收不通过 {n_fail} 项")
    print(f"[save  ] {out_dir}")
    return 0


# ---------------------------------------------------------------- self-test
EXPECTED_EXPANSIONS = [
    ("A_GL_11", "A_GL_07", "2026年1月到桂林，穿什么衣服合适呢？", [1], "桂林市"),
    ("A_GL_12", "A_GL_09", "2026年六月末去桂林可以吗？", [6], "桂林市"),
    ("A_GL_13", "A_GL_10", "2026年八月底去桂林推荐吗？", [8], "桂林市"),
    ("A_GL_14", "A_GL_07", "2026年11月到桂林，穿什么衣服合适呢？", [11], "桂林市"),
    ("A_BH_11", "A_BH_08", "2026年一月份去北海，人多不多？", [1], "北海市"),
    ("A_BH_12", "A_BH_09", "2026年4月去北海，人会不会暴多？", [4], "北海市"),
    ("A_BH_13", "A_BH_07",
     "2026年5月去北海三天两晚，有必要花一天时间去涠洲岛吗？当天去当天回", [5], "北海市"),
    ("A_BH_14", "A_BH_08", "2026年七月份去北海，人多不多？", [7], "北海市"),
    ("A_NN_10", "A_NN_07", "2026年2月出发去南宁，有什么必须要带的东西？", [2], "南宁市"),
    ("A_NN_11", "A_NN_08", "2026年6月去南宁，有什么推荐嘛？", [6], "南宁市"),
    ("A_NN_12", "A_NN_09", "2026年10月8号去南宁，人会不会很挤啊？", [10], "南宁市"),
    ("B_16", "B_10", "2026年11月想去广西，桂林和南宁去哪个最推荐？", [11], None),
    ("B_17", "B_14", "2026年10月想去广西玩，推荐南宁还是桂林？", [10], None),
    ("B_18", "B_15", "2026年2月想去广西，南宁和桂林哪个更值得去？", [2], None),
    ("B_19", "B_11", "2026年6月想去广西，更推荐去南宁还是桂林？", [6], None),
    ("B_20", "B_12", "2026年12月想去广西，南宁市、桂林市哪个更值得去？", [12], None),
    ("B_21", "B_10", "2026年1月想去广西，桂林和南宁去哪个最推荐？", [1], None),
    ("B_22", "B_11", "2026年1月想去广西，更推荐去北海还是桂林？", [1], None),
    ("B_23", "B_12", "2026年4月想去广西，北海市、桂林市哪个更值得去？", [4], None),
    ("B_24", "B_13",
     "2026年十二月要去广西玩，打算在南宁、桂林和北海挑两个，最推荐玩哪两个城市啊？", [12], None),
    ("B_25", "B_13",
     "2026年三月要去广西玩，打算在南宁、桂林和北海挑两个，最推荐玩哪两个城市啊？", [3], None),
    ("C_11", "C_07", "2026年去南宁，4和9月哪月最推荐呢？", [4, 9], "南宁市"),
    ("C_12", "C_08", "2026年去桂林，适合八月去还是十月去呀？", [8, 10], "桂林市"),
    ("C_13", "C_08", "2026年去北海，适合二月去还是六月去呀？", [2, 6], "北海市"),
    ("C_14", "C_09", "2026年去广西桂林什么时候最合适？", [], "桂林市"),
    ("C_15", "C_09", "2026年去广西北海什么时候最合适？", [], "北海市"),
]

EXPECTED_B_CITIES = {
    "B_16": {"桂林市", "南宁市"}, "B_17": {"桂林市", "南宁市"}, "B_18": {"桂林市", "南宁市"},
    "B_19": {"桂林市", "南宁市"}, "B_20": {"桂林市", "南宁市"}, "B_21": {"桂林市", "南宁市"},
    "B_22": {"北海市", "桂林市"}, "B_23": {"北海市", "桂林市"},
    "B_24": set(CITIES), "B_25": set(CITIES),
}

EXPECTED_LEGACY_SPEC = {"A_GL_04": "no_target_month", "A_BH_03": "no_target_month",
                        "A_NN_02": "no_target_month", "C_05": "spec_open"}
EXPECTED_SET_MATCH_NEW = {"C_09", "C_10", "C_14", "C_15"}


def self_test(args):
    ok = True
    art = build_all(args)
    merged, rules = art["merged"], art["rules"]
    expanded, dureader = art["expanded"], art["dureader"]
    cfg = city_cfg()

    # (a) 18 个模板回放 == 母本 query
    replay = art["replay"]
    a_ok = len(replay) == 18 and all(r[3] for r in replay)
    ok &= a_ok
    for pid, got, want, good in replay:
        if not good:
            print(f"    <> {pid}: 回放 {got!r} != 母本 {want!r}")
    print(f"[{'PASS' if a_ok else 'FAIL'}] (a) 模板回放与母本逐字相等 "
          f"{sum(1 for r in replay if r[3])}/{len(replay)}（应 18/18）")

    # (b) 26 条扩展渲染 / months / city 与 plan 表格逐字一致
    b_ok = len(expanded) == 26
    if not b_ok:
        print(f"    <> 扩展条数 {len(expanded)} != 26")
    by_id = {q["id"]: q for q in expanded}
    for qid, pid, query, months, city in EXPECTED_EXPANSIONS:
        q = by_id.get(qid)
        if q is None:
            b_ok = False
            print(f"    <> 缺扩展条目 {qid}")
            continue
        for field, got, want in (("parent_id", q["parent_id"], pid),
                                 ("query", q["query"], query),
                                 ("months", q["months"], months),
                                 ("city", q["city"], city)):
            if got != want:
                b_ok = False
                print(f"    <> {qid}.{field}: {got!r} != {want!r}")
    ok &= b_ok
    print(f"[{'PASS' if b_ok else 'FAIL'}] (b) 26 条扩展的题面 / months / city 与 plan 表格一致")

    # (c) id 唯一 + 新 id 不冲突 + 旧 50 题与 TEST_QUERIES 逐键相等
    ids = [q["id"] for q in merged]
    c1 = len(ids) == len(set(ids)) == 116
    legacy_ids = {q["id"] for q in LEGACY_QUERIES}
    seed_ids = {q["id"] for q in art["seeds_out"]}
    new_ids = {q["id"] for q in expanded + dureader}
    c2 = not (new_ids & (legacy_ids | seed_ids))
    c3 = True
    lg = {q["id"]: q for q in merged if q["id"] in legacy_ids and "origin" not in q}
    for src in LEGACY_QUERIES:
        got = lg.get(src["id"])
        if got is None or got != src or list(got.keys()) != list(src.keys()):
            c3 = False
            print(f"    <> 旧题 {src['id']} 与 TEST_QUERIES 不逐键相等: {got!r}")
    c_ok = c1 and c2 and c3
    ok &= c_ok
    print(f"[{'PASS' if c1 else 'FAIL'}] (c1) id 唯一且总数 116（实测 {len(ids)}，唯一 {len(set(ids))}）")
    print(f"[{'PASS' if c2 else 'FAIL'}] (c2) 新 id 不与旧题 / 种子冲突（交集 {sorted(new_ids & (legacy_ids | seed_ids))}）")
    print(f"[{'PASS' if c3 else 'FAIL'}] (c3) 旧 50 题 dict 与 TEST_QUERIES 逐键相等（未加任何键）")

    # (d) 17 号 build_spec
    d1_bad, set_match_new, legacy_status = [], set(), {}
    n_new_abc = 0
    for q in merged:
        if q["category"] not in ("A", "B", "C"):
            continue
        spec = build_spec(q, cfg)
        if origin_of(q) == "legacy_v1":
            legacy_status[q["id"]] = spec if isinstance(spec, str) else "dict"
            continue
        n_new_abc += 1
        if not isinstance(spec, dict):
            d1_bad.append((q["id"], spec))
        elif spec.get("set_match"):
            set_match_new.add(q["id"])
    d1 = (n_new_abc == 47 and not d1_bad)
    d2 = (set_match_new == EXPECTED_SET_MATCH_NEW)
    got_legacy = {k: v for k, v in legacy_status.items() if v != "dict"}
    d3 = (got_legacy == EXPECTED_LEGACY_SPEC)
    d_ok = d1 and d2 and d3
    ok &= d_ok
    print(f"[{'PASS' if d1 else 'FAIL'}] (d1) 47 条非旧题 A/B/C 全返回 dict"
          f"（实测 {n_new_abc} 条，异常 {d1_bad}）")
    print(f"[{'PASS' if d2 else 'FAIL'}] (d2) 非旧题中 set_match=True 恰为 "
          f"{sorted(EXPECTED_SET_MATCH_NEW)}（实测 {sorted(set_match_new)}）")
    print(f"[{'PASS' if d3 else 'FAIL'}] (d3) 旧题状态串恰为 {EXPECTED_LEGACY_SPEC}"
          f"（实测 {got_legacy}）")

    # (e) detect_cities 对 B_16–B_25
    e_ok = True
    for qid, want in EXPECTED_B_CITIES.items():
        got = b_city_set(by_id[qid], cfg)
        if got != want:
            e_ok = False
            print(f"    <> {qid}: detect_cities {sorted(got)} != {sorted(want)}")
    ok &= e_ok
    print(f"[{'PASS' if e_ok else 'FAIL'}] (e) B_16–B_25 的 detect_cities 与设计一致")

    # (f) 15 条 D 题面无月份 / 季节 / 时效词
    d_qs = [q for q in merged if q["category"] == "D"]
    f_ok = len(d_qs) == 15
    if not f_ok:
        print(f"    <> D 类 {len(d_qs)} 条 != 15")
    for q in d_qs:
        hits = []
        if MONTH_RE.search(q["query"]):
            hits.append("MONTH_RE")
        if SEASON_RE.search(q["query"]):
            hits.append("SEASON_PATTERN")
        if TIME_WORD_RE.search(q["query"]):
            hits.append("几月|什么时候")
        if hits:
            f_ok = False
            print(f"    <> {q['id']} 命中 {hits}: {q['query']}")
    ok &= f_ok
    print(f"[{'PASS' if f_ok else 'FAIL'}] (f) 15 条 D 题面对 MONTH_RE / SEASON_PATTERN / "
          f"几月|什么时候 三者均无命中")

    # (g) 手册验收逐项
    stats = compute_stats(merged, rules, cfg)
    rows = acceptance_rows(merged, stats, rules)
    g_ok = all(r[3] for r in rows)
    ok &= g_ok
    for name, got, want, good in rows:
        print(f"    {'  ' if good else '<>'} {name} = {got} (目标 {want})")
    print(f"[{'PASS' if g_ok else 'FAIL'}] (g) 手册第六节整体验收全部通过")

    print("\n[PASS]" if ok else "\n[FAIL]")
    return 0 if ok else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default=str(DEFAULT_SEEDS))
    ap.add_argument("--rules", default=str(DEFAULT_RULES))
    ap.add_argument("--dureader", default=str(DEFAULT_DUREADER))
    ap.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR))
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    sys.exit(self_test(args) if args.self_test else run(args))
