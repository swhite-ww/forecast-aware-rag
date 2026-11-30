# -*- coding: utf-8 -*-
"""
13_build_reference_contexts.py — 规则生成 Context Recall 的 reference contexts（A/B/C 类, R7）

规则（本轮定稿）:
- 城市: 有 city 字段用 city; city=None 时字面匹配 桂林/北海/南宁, 零命中且含"广西" → 三市全集
  （与 03_systems._detect_cities 主路径同口径; 本脚本全量打印 A/B/C 题解析结果供人工核对,
   若与检索侧实际行为不一致, 以 03_systems 为准, 回报修正本脚本）
- 月份: ① 区间 "7-8月/7~8月/7至8月" 展开; ② 单月 "N月"（正则要求数字后跟"月", 年份不会误伤）;
  ③ 节假日词映射 HOLIDAY_MONTHS（仅无显式 months 的历史输入走此回退）。
  优先级: 人工 override > 显式 months > 原回退；缺城市、月份或预测文档即失败
- reference = 城市 × 月份 → doc_id "forecast-{city}-{YYYYMM}" → forecast_docs.json 原文。
  逐字取原文, 保证与检索侧 context 完全一致, NonLLMContextRecall 字符串匹配必可命中

放在 rag_prototype/ 根目录运行: python 13_build_reference_contexts.py --out 本轮目录/reference_contexts.json
输出: 必须显式指定新文件，不覆写历史 reference
"""
import argparse
import json
import re
from pathlib import Path

from test_queries import TEST_QUERIES

FORECAST_DOCS = Path("data/forecast_docs.json")
LEGACY_OUT_PATH = Path("data/references/reference_contexts.json")
YEAR   = 2026
BUDGET = 3                       # SystemC 检索预算, 用于 recall 上限封顶(capped)标记
CITIES = ["桂林市", "北海市", "南宁市"]
ALIAS  = {"桂林": "桂林市", "北海": "北海市", "南宁": "南宁市"}

# 节假日/时间词 → 月份映射。只收录问题集中实际出现的词, 新词按告警补录。
HOLIDAY_MONTHS = {
    "春节": [1, 2],   # KB 实况: 202601 标"春节假期(部分)", 202602 为春节主月 → 取并集, 待人工核对
    "暑假": [7, 8],
    "国庆": [10], "十一": [10],
    "五一": [5], "劳动节": [5],
    "清明": [4], "端午": [6], "中秋": [9],
    "元旦": [1], "寒假": [1, 2],
}

# 规则解析失败/reference 不可定义的题在此人工指定。
# 形如: "X_01": {"months": [3], "cities": ["桂林市"], "note": "..."}
#   或: "X_01": {"exclude": True, "note": "..."}
# 以下旧 ID override 仅用于历史 V1 输入，不映射到新 ID。
MANUAL_OVERRIDES = {
    "C_05": {
        "exclude": True,
        "note": "全年同比题(2026 vs 2024, query 无月份): 北海任一 2026 文档均含同比字段, "
                "reference 集不可唯一定义 → 剔除出 recall, 仅评 precision。",
    },
    # 以下 4 题同一剔除类: 全年扫描找最优月份, reference 严格=12 条全年文档,
    # 预算 3 下 recall 上限 0.25 无信息量; 若只取淡季文档作 reference 则把答案知识
    # 注入 reference 定义(与答案正确性混淆)。统一剔除, 仅评 precision。
    "A_GL_04": {"exclude": True, "note": "全年扫描题(找淡季拍摄月), 同 C_05 剔除逻辑"},
    "A_BH_03": {"exclude": True, "note": "全年扫描题(涠洲岛最佳时段), 同 C_05 剔除逻辑"},
    "A_NN_02": {"exclude": True, "note": "全年扫描题(找低客流低价月), 同 C_05 剔除逻辑"},
    "C_04":    {"exclude": True, "note": "全年扫描题(错峰最划算月), 同 C_05 剔除逻辑"},
}

# 正式题集全年扫描固定排除；不按预测值选择 reference。
ANNUAL_EXCLUDED = {"C_04", "C_09", "C_10", "C_14", "C_15",
                   "C_16", "C_17", "C_18", "C_19", "C_20"}
for _qid in ANNUAL_EXCLUDED:
    MANUAL_OVERRIDES[_qid] = {
        "exclude": True,
        "note": "全年扫描需12条 reference，预算3下仅评 precision，不定义 recall",
    }


def validate_months(months, qid):
    if (not isinstance(months, list)
            or any(type(m) is not int or not 1 <= m <= 12 for m in months)
            or len(set(months)) != len(months)):
        raise ValueError(f"{qid}: 非法月份 {months!r}")
    return months


RANGE_PAT = re.compile(r"(\d{1,2})\s*[-~—至到]\s*(\d{1,2})\s*月")
MONTH_PAT = re.compile(r"(\d{1,2})\s*月")


def detect_cities(query: str):
    hits = {ALIAS[a] for a in ALIAS if a in query}
    ordered = [c for c in CITIES if c in hits]
    if ordered:
        return ordered
    if "广西" in query:
        return list(CITIES)
    return []


def detect_months(query: str):
    months, used_spans = set(), []
    for m in RANGE_PAT.finditer(query):
        a, b = int(m.group(1)), int(m.group(2))
        if 1 <= a <= 12 and a <= b <= 12:
            months.update(range(a, b + 1))
            used_spans.append(m.span())

    def covered(pos):
        return any(s <= pos < e for s, e in used_spans)

    for m in MONTH_PAT.finditer(query):
        if covered(m.start()):
            continue
        v = int(m.group(1))
        if 1 <= v <= 12:
            months.add(v)
    for word, ms in HOLIDAY_MONTHS.items():
        if word in query:
            months.update(ms)
    return sorted(months)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True, type=Path, help="本轮新 reference 路径")
    args = parser.parse_args()
    out_path = args.out
    if out_path.resolve() == LEGACY_OUT_PATH.resolve():
        raise ValueError("禁止覆写历史 reference_contexts.json")
    if out_path.exists():
        raise FileExistsError(f"输出已存在，拒绝覆盖: {out_path}")
    with open(FORECAST_DOCS, encoding="utf-8") as f:
        docs = json.load(f)
    id2text = {d["id"]: d["text"] for d in docs}
    print(f"forecast 文档 {len(id2text)} 条")

    refs, rows, warn_qids = {}, [], []
    for q in TEST_QUERIES:
        if q["category"] not in ("A", "B", "C"):
            continue
        qid, query = q["id"], q["query"]
        ov = MANUAL_OVERRIDES.get(qid, {})

        if "months" in q:
            validate_months(q["months"], qid)
        if "months" in ov:
            validate_months(ov["months"], qid)

        if ov.get("exclude"):
            rows.append((qid, "-", "-", 0, "EXCLUDE(人工): " + ov["note"][:36] + "…"))
            continue

        cities = ov.get("cities") or ([q["city"]] if q.get("city") else detect_cities(query))
        if "months" in ov:
            months = ov["months"]
        elif "months" in q:
            months = q["months"]
        else:
            months = detect_months(query)
        validate_months(months, qid)

        flags = []
        if not cities:
            flags.append("WARN:城市解析为空")
        if not months:
            flags.append("WARN:月份解析为空→进MANUAL_OVERRIDES")

        doc_ids, texts, miss = [], [], []
        for c in cities:
            for mth in months:
                did = f"forecast-{c}-{YEAR}{mth:02d}"
                if did in id2text:
                    doc_ids.append(did)
                    texts.append(id2text[did])
                else:
                    miss.append(did)
        if miss:
            flags.append(f"WARN:doc缺失{miss}")
        capped = len(doc_ids) > BUDGET
        if capped:
            flags.append(f"CAP:refs{len(doc_ids)}>预算{BUDGET}, recall理论上限≈{BUDGET}/{len(doc_ids)}")

        has_warn = any(x.startswith("WARN") for x in flags)
        if has_warn:
            warn_qids.append(qid)
        elif doc_ids:
            refs[qid] = {
                "cities": cities, "months": months,
                "doc_ids": doc_ids, "reference_contexts": texts,
                "n_refs": len(doc_ids), "capped": capped,
                "source": "manual" if ov else "rule",
            }
        rows.append((qid, "/".join(c[:2] for c in cities) or "-",
                     ",".join(map(str, months)) or "-", len(doc_ids), "; ".join(flags)))

    # 全量打印（不抽样）—— 这是人工核对步骤, 逐行看
    print(f"\n{'qid':<10}{'cities':<14}{'months':<12}{'refs':<6}flags")
    for r in rows:
        print(f"{r[0]:<10}{r[1]:<14}{r[2]:<12}{r[3]:<6}{r[4]}")

    if warn_qids:
        raise ValueError(f"reference 存在未解释遗漏，拒绝写出: {warn_qids}")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "x", encoding="utf-8") as f:
        json.dump(refs, f, ensure_ascii=False, indent=2)
    print(f"\n✓ 写出 {len(refs)} 题 reference → {out_path}")
    if warn_qids:
        print(f"⚠ {len(warn_qids)} 题需人工处理(未写入): {warn_qids}")
        print("  → 在 MANUAL_OVERRIDES 补 months/cities 或 exclude, 然后重跑本脚本")
    n_cap = sum(1 for v in refs.values() if v["capped"])
    if n_cap:
        print(f"ℹ {n_cap} 题 refs 超检索预算({BUDGET}), recall 有结构性上限, capped 已逐题落盘, 论文须注明")


if __name__ == "__main__":
    main()