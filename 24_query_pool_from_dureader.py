#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
24_query_pool_from_dureader.py —— T3 · 题集候选池: 从 DuReader 公开语料筛三市真实用户提问

零 API、零模型、纯 CPU。输入两份公开语料(DuReader 2.0 原始集 / DuReader-Retrieval 查询集),
输出桂林 / 北海 / 南宁三市真实旅游提问的候选池与计数报告, 回答一个问题:
"按《题集采集手册 v1》六类粗分后, A+B+C 种子够不够 30 条"。

纪律(手册第一节第 2 条「采集时不看知识库」):
  - 本脚本的全部词表只来自行政区划名、通用旅游词与手册第三节原词,
    运行过程不打开 data/ 目录下任何知识库文件; run_meta.json 里 kb_files_opened 恒为 []。
  - coarse_category 是"非约束性预分类", 只用于粗看候选池结构, 不是题目最终类别;
    题目定稿(改写、定 months / flow_pref、写入 test_queries.py)不在本脚本职责内。
  - 解析失败的行计入 n_parse_fail 并在 stdout 告警, 不静默丢弃。
  - 近重复只打 dup_of 标记, 记录一律保留, 报告里按 dup_of is None 计数。
  - 主流程不 import 03_systems.py(会拉起 chromadb / openai); 城市常量在本文件内逐字复制,
    --self-test 用 importlib 加载 03 断言两处相等。

用法:
    python 24_query_pool_from_dureader.py --self-test
    python 24_query_pool_from_dureader.py --dureader-raw DIR --dureader-retrieval DIR \
        [--raw-zip PATH] [--limit N] [--out-dir DIR]
"""
import argparse
import gzip
import hashlib
import importlib.util
import json
import random
import re
import subprocess
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).parent
DEFAULT_OUT_DIR = ROOT / "data/query_pool/T3_dureader"

SAMPLE_SEED = 20260922          # summary.md 每类样例抽样种子
SAMPLES_PER_CATEGORY = 10       # 每类样例条数
NEAR_DUP_RATIO = 0.90           # 同城市桶内近重复阈值
ABC_TARGET = 30                 # 本轮判定线: A+B+C 去重后是否 >= 30
SELFTEST_MIN_AGREE = 40         # self-test (b): 50 题粗分一致数下限

DUREADER_RAW_URL = "https://dataset-bj.cdn.bcebos.com/dureader/dureader_raw.zip"
DUREADER_RETRIEVAL_REPO = "zyznull/dureader-retrieval-ranking"
DUREADER_RETRIEVAL_URL = "https://hf-mirror.com/datasets/zyznull/dureader-retrieval-ranking"
RETRIEVAL_SPLITS = ["train", "dev"]

CATEGORY_ORDER = ["A", "B", "C", "D", "E", "F", "unsorted"]


# ============== 城市检测配置: 逐字复制 03_systems.py:42-54 ==============
CITY_KEYWORDS = [
    ("桂林市", ["桂林"]),
    ("北海市", ["北海"]),
    ("南宁市", ["南宁"]),
]

REGION_KEYWORDS = ["广西", "三市", "三个城市", "三个市"]
MULTI_CITY_HINTS = [
    "哪个", "哪一个", "哪里", "哪座", "哪边",
    "三个", "三市", "三座",
    "排序", "排名", "对比", "比较",
    "选一个", "选哪", "怎么选",
]


# ============== 词表(plan T3 逐字写死, 跑完不回头调整) ==============
# 歧义排除词: 命中即整条丢弃(题面里的"北海"等实为他物)
AMBIGUOUS_PATTERN = "北海道|北海公园|北海舰队|北海油田|北海银行|北海布伦特|桂林路|桂林公园|桂林米粉店|南宁铁路局"
# 旅游门控词: 至少命中一个才进候选池
TOURISM_PATTERN = (
    "旅游|旅行|游玩|去玩|玩几天|景点|景区|攻略|几月|什么时候|什么时间|哪个月|旺季|淡季|"
    "人多|人少|拥挤|挤不挤|值得|好玩|自驾|住宿|酒店|民宿|门票|机票|路线|行程|自由行|跟团|"
    "蜜月|穷游|摄影|拍照|团建|度假|避暑|避寒|过冬|海边|漂流|爬山|带孩子|带小孩|带老人|带父母|带宝宝"
)
# 季节 / 节假日词(同一张表, D 类要求二者皆无)
SEASON_PATTERN = "春天|春季|夏天|夏季|秋天|秋季|冬天|冬季|春节|国庆|五一|十一|暑假|寒假|清明|端午|中秋|元旦"
# 人群标签(F 类线索)
PERSONA_PATTERN = "老人|父母|长辈|老年|蜜月|情侣|新婚|学生|穷游|摄影|拍照|团建|亲子|孩子|小孩|宝宝|带娃|残疾|孕妇"
# E 类线索: 广西非三市城市 / 非 2026 年份 / 预测不可能有的量
E_CITY_PATTERN = "柳州|贺州|崇左|梧州|钦州|防城港|玉林|百色|河池|来宾|贵港"
E_MISC_PATTERN = "每天|某天|具体人数|GDP|房价|多少钱一晚|历史.{0,4}(数据|增长)"
YEAR_PATTERN = r"20\d\d年"
CURRENT_YEAR_TOKEN = "2026年"

AMBIGUOUS_RE = re.compile(AMBIGUOUS_PATTERN)
TOURISM_RE = re.compile(TOURISM_PATTERN)
SEASON_RE = re.compile(SEASON_PATTERN)
PERSONA_RE = re.compile(PERSONA_PATTERN)
E_CITY_RE = re.compile(E_CITY_PATTERN)
E_MISC_RE = re.compile(E_MISC_PATTERN)
YEAR_RE = re.compile(YEAR_PATTERN)
CITY_SUBSTRINGS = [kw for _, kws in CITY_KEYWORDS for kw in kws]


# ============== 复用 17_da_extract.py(顶层无副作用) ==============
def _load_module(filename, modname):
    spec = importlib.util.spec_from_file_location(modname, ROOT / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


DA = _load_module("17_da_extract.py", "da_extract_mod")
months_in = DA.months_in            # "4月" -> [4]; 含"春节"补 2 月
direction_of = DA.direction_of      # -> (dir, ambiguous)
detect_cities = DA.detect_cities
HIGH_KW = DA.HIGH_KW
LOW_KW = DA.LOW_KW


# ---------------------------------------------------------------- 工具
def warn(msg):
    print(f"[WARN] {msg}", file=sys.stderr)


def normalize(text):
    """规范化: 全角转半角(NFKC) + 小写 + 去空白与标点"""
    s = unicodedata.normalize("NFKC", text).lower()
    out = []
    for ch in s:
        if ch.isspace():
            continue
        if unicodedata.category(ch).startswith("P"):
            continue
        out.append(ch)
    return "".join(out)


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


def new_stat(path):
    return {"path": path, "n_lines": 0, "n_blank": 0, "n_parse_fail": 0,
            "n_missing_question": 0, "n_city_hit": 0, "n_not_ambiguous": 0,
            "n_tourism_gate": 0}


# ---------------------------------------------------------------- 粗分
def find_e_cues(text):
    cues = []
    cues.extend(sorted(set(E_CITY_RE.findall(text))))
    for y in sorted(set(YEAR_RE.findall(text))):
        if y != CURRENT_YEAR_TOKEN:
            cues.append(y)
    cues.extend(sorted({m.group(0) for m in E_MISC_RE.finditer(text)}))
    return cues


def classify(text):
    """非约束性预分类, 优先级 E > F > B > C > A > D, 其余 unsorted"""
    cities = detect_cities(text, CITY_KEYWORDS, REGION_KEYWORDS, MULTI_CITY_HINTS)
    months = months_in(text)
    seasons = sorted(set(SEASON_RE.findall(text)))
    personas = sorted(set(PERSONA_RE.findall(text)))
    e_cues = find_e_cues(text)
    d, amb = direction_of(text)
    pref = "none" if amb else d
    region_multi = (any(r in text for r in REGION_KEYWORDS)
                    and any(h in text for h in MULTI_CITY_HINTS))

    if e_cues:
        cat = "E"
    elif personas:
        cat = "F"
    elif (len(cities) >= 2 or region_multi) and (months or seasons):
        cat = "B"
    elif len(cities) == 1 and len(months) >= 2:
        cat = "C"
    elif len(cities) == 1 and (months or seasons):
        cat = "A"
    elif len(cities) == 1 and not months and not seasons:
        cat = "D"
    else:
        cat = "unsorted"

    return {
        "matched_cities": cities,
        "months": months,
        "season_terms": seasons,
        "pref": pref,
        "persona_tags": personas,
        "e_cues": e_cues,
        "gl_nn_pair": set(cities) == {"桂林市", "南宁市"},
        "coarse_category": cat,
    }


def city_key(cities):
    return "|".join(cities) if cities else "(无城市)"


# ---------------------------------------------------------------- 漏斗
def funnel(question, stat):
    """逐级打标, 任何一级不通过即停在该级。返回 classify 结果或 None"""
    if not any(kw in question for kw in CITY_SUBSTRINGS):
        return None
    stat["n_city_hit"] += 1
    if AMBIGUOUS_RE.search(question):
        return None
    stat["n_not_ambiguous"] += 1
    if not TOURISM_RE.search(question):
        return None
    stat["n_tourism_gate"] += 1
    return classify(question)


# ---------------------------------------------------------------- 输入解析
def iter_raw(dirpath, limit, stats):
    """DuReader 2.0 原始集: DIR 下所有 *.json, 逐行 JSON"""
    files = sorted(Path(dirpath).rglob("*.json"))
    if not files:
        warn(f"DuReader 2.0 目录下没有 *.json: {dirpath}")
    for fp in files:
        src = f"DuReader2.0/{fp.stem}"
        stat = stats.setdefault(src, new_stat(str(fp)))
        with open(fp, encoding="utf-8", errors="replace") as fh:
            for i, line in enumerate(fh):
                if limit and i >= limit:
                    break
                stat["n_lines"] += 1
                line = line.strip()
                if not line:
                    stat["n_blank"] += 1
                    continue
                try:
                    obj = json.loads(line)
                except Exception as exc:
                    stat["n_parse_fail"] += 1
                    if stat["n_parse_fail"] <= 3:
                        warn(f"{src} 第 {i + 1} 行解析失败: {exc}")
                    continue
                q = obj.get("question")
                if not isinstance(q, str) or not q.strip():
                    stat["n_missing_question"] += 1
                    continue
                yield {
                    "source": src,
                    "source_id": obj.get("question_id"),
                    "question": q.strip(),
                    "question_type": obj.get("question_type"),
                    "fact_or_opinion": obj.get("fact_or_opinion"),
                }, stat


def _detect_keys(obj):
    """返回 (query_key, id_key); query_key 找不到则 raise"""
    qk = None
    for cand in ("query", "question", "query_text", "text"):
        if isinstance(obj.get(cand), str):
            qk = cand
            break
    if qk is None:
        for k, v in obj.items():
            if isinstance(v, str) and v.strip():
                qk = k
                break
    if qk is None:
        raise ValueError(f"无法在首行里找到 query 字段, 键为: {sorted(obj.keys())}")
    ik = None
    for cand in ("query_id", "qid", "question_id", "id"):
        if cand in obj:
            ik = cand
            break
    return qk, ik


def iter_retrieval(dirpath, limit, stats, meta):
    """DuReader-Retrieval: train.jsonl.gz / dev.jsonl.gz, query 键名运行时探测"""
    for split in RETRIEVAL_SPLITS:
        fp = Path(dirpath) / f"{split}.jsonl.gz"
        if not fp.exists():
            warn(f"DuReader-Retrieval 缺文件: {fp}")
            meta.setdefault("missing_files", []).append(str(fp))
            continue
        src = f"DuReader-Retrieval/{split}"
        stat = stats.setdefault(src, new_stat(str(fp)))
        qk = ik = None
        with gzip.open(fp, "rt", encoding="utf-8", errors="replace") as fh:
            for i, line in enumerate(fh):
                if limit and i >= limit:
                    break
                stat["n_lines"] += 1
                line = line.strip()
                if not line:
                    stat["n_blank"] += 1
                    continue
                try:
                    obj = json.loads(line)
                except Exception as exc:
                    stat["n_parse_fail"] += 1
                    if stat["n_parse_fail"] <= 3:
                        warn(f"{src} 第 {i + 1} 行解析失败: {exc}")
                    continue
                if qk is None:
                    qk, ik = _detect_keys(obj)
                    meta.setdefault("query_key", {})[src] = qk
                    meta.setdefault("id_key", {})[src] = ik
                    print(f"[info] {src} query 键名 = {qk!r}, id 键名 = {ik!r}")
                q = obj.get(qk)
                if not isinstance(q, str) or not q.strip():
                    stat["n_missing_question"] += 1
                    continue
                yield {
                    "source": src,
                    "source_id": obj.get(ik) if ik else None,
                    "question": q.strip(),
                    "question_type": None,
                    "fact_or_opinion": None,
                }, stat


# ---------------------------------------------------------------- 去重
def mark_duplicates(records):
    """全局精确去重 + 同城市桶内近重复(ratio >= 0.90); 只打 dup_of, 不删记录"""
    seen_exact = {}
    buckets = defaultdict(list)
    n_exact = n_near = 0
    for rec in records:
        norm = normalize(rec["question"])
        if norm in seen_exact:
            rec["dup_of"] = seen_exact[norm]
            n_exact += 1
            continue
        key = city_key(rec["matched_cities"])
        hit = None
        for pid, other in buckets[key]:
            sm = SequenceMatcher(None, norm, other)
            if (sm.real_quick_ratio() >= NEAR_DUP_RATIO
                    and sm.quick_ratio() >= NEAR_DUP_RATIO
                    and sm.ratio() >= NEAR_DUP_RATIO):
                hit = pid
                break
        if hit is not None:
            rec["dup_of"] = hit
            n_near += 1
        else:
            rec["dup_of"] = None
            seen_exact[norm] = rec["pool_id"]
            buckets[key].append((rec["pool_id"], norm))
    return n_exact, n_near


# ---------------------------------------------------------------- 报告
def build_summary(records, stats, n_exact, n_near):
    total = new_stat("(合计)")
    total.pop("path")
    for st in stats.values():
        for k in total:
            total[k] += st[k]

    uniq = [r for r in records if r["dup_of"] is None]
    table = defaultdict(Counter)
    for r in uniq:
        table[city_key(r["matched_cities"])][r["coarse_category"]] += 1
    cat_totals = Counter(r["coarse_category"] for r in uniq)
    abc = sum(cat_totals[c] for c in ("A", "B", "C"))

    monotonic = all(st["n_city_hit"] >= st["n_not_ambiguous"] >= st["n_tourism_gate"]
                    for st in stats.values())
    return {
        "funnel_by_source": {k: dict(v) for k, v in sorted(stats.items())},
        "funnel_total": total,
        "funnel_monotonic": monotonic,
        "n_candidates": len(records),
        "n_dup_exact": n_exact,
        "n_dup_near": n_near,
        "n_unique": len(uniq),
        "city_category_table": {k: dict(v) for k, v in sorted(table.items())},
        "city_category_sum": sum(sum(v.values()) for v in table.values()),
        "category_totals_unique": {c: cat_totals[c] for c in CATEGORY_ORDER},
        "gl_nn_pair_unique": sum(1 for r in uniq if r["gl_nn_pair"]),
        "gl_nn_pair_all": sum(1 for r in records if r["gl_nn_pair"]),
        "n_parse_fail": total["n_parse_fail"],
        "abc_unique": abc,
        "abc_target": ABC_TARGET,
        "abc_pass": abc >= ABC_TARGET,
    }, uniq


def render_md(summary, uniq, args):
    L = []
    L.append("# T3 候选池摘要 · DuReader → 桂林 / 北海 / 南宁真实提问\n")
    L.append(f"- 生成时间: {datetime.now().isoformat(timespec='seconds')}")
    L.append(f"- 参数: --dureader-raw {args.dureader_raw} --dureader-retrieval "
             f"{args.dureader_retrieval} --limit {args.limit}")
    L.append(f"- 近重复阈值 ratio >= {NEAR_DUP_RATIO}; 样例抽样种子 {SAMPLE_SEED}")
    L.append("- coarse_category 为非约束性预分类, 不是题目最终类别\n")

    L.append("## 1. 漏斗(按来源文件)\n")
    L.append("| 来源 | 读入行 | 空行 | 解析失败 | 无 question | 含城市 | 排歧后 | 旅游门控后 |")
    L.append("|---|---|---|---|---|---|---|---|")
    for src, st in summary["funnel_by_source"].items():
        L.append(f"| {src} | {st['n_lines']} | {st['n_blank']} | {st['n_parse_fail']} | "
                 f"{st['n_missing_question']} | {st['n_city_hit']} | {st['n_not_ambiguous']} | "
                 f"{st['n_tourism_gate']} |")
    t = summary["funnel_total"]
    L.append(f"| **合计** | {t['n_lines']} | {t['n_blank']} | {t['n_parse_fail']} | "
             f"{t['n_missing_question']} | {t['n_city_hit']} | {t['n_not_ambiguous']} | "
             f"{t['n_tourism_gate']} |")
    L.append(f"\n漏斗单调不增: {summary['funnel_monotonic']}\n")

    L.append("## 2. 去重\n")
    L.append(f"- 候选池(过旅游门控)条数: {summary['n_candidates']}")
    L.append(f"- 精确重复: {summary['n_dup_exact']}; 近重复(同城市桶, ratio >= "
             f"{NEAR_DUP_RATIO}): {summary['n_dup_near']}")
    L.append(f"- 去重后(dup_of is None): {summary['n_unique']}\n")

    L.append("## 3. 城市 × 粗分类别(去重后)\n")
    L.append("| 城市组合 | " + " | ".join(CATEGORY_ORDER) + " | 小计 |")
    L.append("|---" * (len(CATEGORY_ORDER) + 2) + "|")
    for ck, row in summary["city_category_table"].items():
        cells = [str(row.get(c, 0)) for c in CATEGORY_ORDER]
        L.append(f"| {ck} | " + " | ".join(cells) + f" | {sum(row.values())} |")
    tot = summary["category_totals_unique"]
    L.append("| **合计** | " + " | ".join(str(tot[c]) for c in CATEGORY_ORDER)
             + f" | {summary['city_category_sum']} |")
    L.append("")

    L.append("## 4. 判定\n")
    verdict = "达标" if summary["abc_pass"] else "不达标"
    L.append(f"- **A+B+C(去重后) = {summary['abc_unique']}，判定线 {ABC_TARGET} → {verdict}**")
    L.append(f"- gl_nn_pair(桂林+南宁两城对比, 去重后) = {summary['gl_nn_pair_unique']} "
             f"(手册 B 类要求 >= 8)")
    L.append(f"- n_parse_fail = {summary['n_parse_fail']}\n")

    L.append(f"## 5. 每类样例(种子 {SAMPLE_SEED}, 每类至多 {SAMPLES_PER_CATEGORY} 条, 去重后抽)\n")
    rnd = random.Random(SAMPLE_SEED)
    by_cat = defaultdict(list)
    for r in uniq:
        by_cat[r["coarse_category"]].append(r)
    for cat in CATEGORY_ORDER:
        pool = sorted(by_cat.get(cat, []), key=lambda r: r["pool_id"])
        L.append(f"### {cat} (去重后 {len(pool)} 条)\n")
        if not pool:
            L.append("(无)\n")
            continue
        picks = rnd.sample(pool, min(SAMPLES_PER_CATEGORY, len(pool)))
        for r in picks:
            L.append(f"- `{r['pool_id']}` [{r['source']}] {r['question']}  "
                     f"（城市={city_key(r['matched_cities'])} 月份={r['months']} "
                     f"季节={r['season_terms']} pref={r['pref']} 人群={r['persona_tags']} "
                     f"E线索={r['e_cues']}）")
        L.append("")
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- 主流程
FIELDS = ["pool_id", "source", "source_id", "question", "question_type", "fact_or_opinion",
          "matched_cities", "months", "season_terms", "pref", "persona_tags", "e_cues",
          "gl_nn_pair", "coarse_category", "dup_of"]


def run(args):
    stats = {}
    records = []
    src_meta = {
        "dureader_raw": {"status": "unavailable", "url": DUREADER_RAW_URL,
                         "dir": args.dureader_raw, "zip": None, "zip_md5": None},
        "dureader_retrieval": {"status": "unavailable", "repo": DUREADER_RETRIEVAL_REPO,
                               "url": DUREADER_RETRIEVAL_URL, "dir": args.dureader_retrieval},
    }
    n = 0

    def take(it):
        nonlocal n
        for rec, stat in it:
            tags = funnel(rec["question"], stat)
            if tags is None:
                continue
            n += 1
            rec["pool_id"] = f"T3-{n:06d}"
            rec.update(tags)
            records.append(rec)

    if args.dureader_raw:
        if Path(args.dureader_raw).is_dir():
            src_meta["dureader_raw"]["status"] = "ok"
            take(iter_raw(args.dureader_raw, args.limit, stats))
        else:
            warn(f"DuReader 2.0 目录不存在, 标 unavailable: {args.dureader_raw}")
    if args.raw_zip and Path(args.raw_zip).is_file():
        src_meta["dureader_raw"]["zip"] = args.raw_zip
        src_meta["dureader_raw"]["zip_md5"] = md5_of(args.raw_zip)
        src_meta["dureader_raw"]["zip_bytes"] = Path(args.raw_zip).stat().st_size

    if args.dureader_retrieval:
        if Path(args.dureader_retrieval).is_dir():
            src_meta["dureader_retrieval"]["status"] = "ok"
            take(iter_retrieval(args.dureader_retrieval, args.limit, stats,
                                src_meta["dureader_retrieval"]))
        else:
            warn(f"DuReader-Retrieval 目录不存在, 标 unavailable: {args.dureader_retrieval}")

    if not records and not stats:
        raise SystemExit("[FAIL] 两份语料都不可用, 没有读到任何行")

    for rec in records:
        rec.setdefault("dup_of", None)
    n_exact, n_near = mark_duplicates(records)
    summary, uniq = build_summary(records, stats, n_exact, n_near)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "candidates.jsonl", "w", encoding="utf-8") as fh:
        for r in records:
            fh.write(json.dumps({k: r.get(k) for k in FIELDS}, ensure_ascii=False) + "\n")
    (out_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out_dir / "summary.md").write_text(render_md(summary, uniq, args), encoding="utf-8")

    for name, st in stats.items():
        src_key = "dureader_raw" if name.startswith("DuReader2.0") else "dureader_retrieval"
        src_meta[src_key].setdefault("files", {})[name] = {
            "path": st["path"], "n_lines": st["n_lines"]}
    meta = {
        "script": "24_query_pool_from_dureader.py",
        "round": "T3",
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "git_head": git_head(),
        "kb_files_opened": [],
        "sources": src_meta,
        "args": {"dureader_raw": args.dureader_raw,
                 "dureader_retrieval": args.dureader_retrieval,
                 "raw_zip": args.raw_zip, "limit": args.limit, "out_dir": str(out_dir)},
        "params": {"near_dup_ratio": NEAR_DUP_RATIO, "sample_seed": SAMPLE_SEED,
                   "samples_per_category": SAMPLES_PER_CATEGORY, "abc_target": ABC_TARGET},
        "reused_from_17": {"HIGH_KW": HIGH_KW, "LOW_KW": LOW_KW,
                           "functions": ["months_in", "direction_of", "detect_cities"]},
        "word_lists": {"ambiguous": AMBIGUOUS_PATTERN, "tourism": TOURISM_PATTERN,
                       "season": SEASON_PATTERN, "persona": PERSONA_PATTERN,
                       "e_city": E_CITY_PATTERN, "e_misc": E_MISC_PATTERN,
                       "year": YEAR_PATTERN},
    }
    (out_dir / "run_meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    t = summary["funnel_total"]
    print("-" * 68)
    print(f"[funnel] 读入行 {t['n_lines']} | 解析失败 {t['n_parse_fail']} | "
          f"无 question {t['n_missing_question']}")
    print(f"[funnel] city_hit {t['n_city_hit']} -> not_ambiguous {t['n_not_ambiguous']} "
          f"-> tourism_gate {t['n_tourism_gate']} (单调不增={summary['funnel_monotonic']})")
    print(f"[dedup ] 候选 {summary['n_candidates']} | 精确重复 {summary['n_dup_exact']} | "
          f"近重复 {summary['n_dup_near']} | 去重后 {summary['n_unique']}")
    print(f"[cat   ] " + " ".join(f"{c}={summary['category_totals_unique'][c]}"
                                  for c in CATEGORY_ORDER))
    print(f"[verdict] A+B+C(去重后) = {summary['abc_unique']} / 判定线 {ABC_TARGET} "
          f"-> {'达标' if summary['abc_pass'] else '不达标'}")
    print(f"[verdict] gl_nn_pair(去重后) = {summary['gl_nn_pair_unique']} (手册要求 >= 8)")
    if summary["n_parse_fail"]:
        warn(f"解析失败共 {summary['n_parse_fail']} 行, 已计入 n_parse_fail, 未静默丢弃")
    print(f"[save] {out_dir}")
    return 0


# ---------------------------------------------------------------- self-test
def self_test():
    ok = True

    # (a) 城市常量与 03_systems.py 相等
    ck, rk, mh = DA._load_city_config()
    a_ok = (ck == CITY_KEYWORDS and rk == REGION_KEYWORDS and mh == MULTI_CITY_HINTS)
    ok &= a_ok
    print(f"[{'PASS' if a_ok else 'FAIL'}] (a) 三个城市常量与 03_systems.py 逐字相等")

    # (b) 50 题粗分与人工类别的一致数
    tq = _load_module("test_queries.py", "test_queries_mod")
    agree = 0
    diffs = []
    print("\n(b) 50 题粗分对照 (id / 人工 category / coarse_category):")
    for q in tq.TEST_QUERIES_V1:
        c = classify(q["query"])["coarse_category"]
        same = (c == q["category"])
        agree += same
        mark = "  " if same else "<>"
        print(f"  {mark} {q['id']:<9} {q['category']} -> {c}")
        if not same:
            diffs.append((q["id"], q["category"], c, q["query"]))
    b_ok = agree >= SELFTEST_MIN_AGREE
    ok &= b_ok
    if diffs:
        print("\n  差异表:")
        for qid, cat, c, text in diffs:
            print(f"    {qid:<9} {cat} -> {c}  | {text}")
    print(f"\n[{'PASS' if b_ok else 'FAIL'}] (b) 一致数 {agree}/50 (下限 {SELFTEST_MIN_AGREE})")

    # (c) 歧义排除
    st1 = new_stat("(self-test)")
    r1 = funnel("北海道几月去好", st1)
    c1_ok = (r1 is None and st1["n_city_hit"] == 1 and st1["n_not_ambiguous"] == 0)
    st2 = new_stat("(self-test)")
    r2 = funnel("北海几月去好", st2)
    c2_ok = (r2 is not None and st2["n_city_hit"] == 1
             and r2["coarse_category"] == "A")
    c_ok = c1_ok and c2_ok
    ok &= c_ok
    print(f"[{'PASS' if c1_ok else 'FAIL'}] (c1) '北海道几月去好' 被歧义排除 "
          f"(city_hit={st1['n_city_hit']}, not_ambiguous={st1['n_not_ambiguous']})")
    print(f"[{'PASS' if c2_ok else 'FAIL'}] (c2) '北海几月去好' city_hit 且粗分 A "
          f"(实际 {r2['coarse_category'] if r2 else 'None'})")

    # (d) 去重: 两条只差标点
    st3 = new_stat("(self-test)")
    texts = ["桂林几月去旅游人少?", "桂林几月去旅游人少"]
    recs = []
    for i, t in enumerate(texts, 1):
        tags = funnel(t, st3)
        assert tags is not None, t
        rec = {"pool_id": f"T3-{i:06d}", "question": t}
        rec.update(tags)
        recs.append(rec)
    mark_duplicates(recs)
    d_ok = (recs[0]["dup_of"] is None and recs[1]["dup_of"] == "T3-000001")
    ok &= d_ok
    print(f"[{'PASS' if d_ok else 'FAIL'}] (d) 只差标点的第二条 dup_of="
          f"{recs[1]['dup_of']}")

    print("\n[PASS]" if ok else "\n[FAIL]")
    return 0 if ok else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dureader-raw", default=None, help="DuReader 2.0 原始集解压目录")
    ap.add_argument("--dureader-retrieval", default=None,
                    help="DuReader-Retrieval 目录(含 train.jsonl.gz / dev.jsonl.gz)")
    ap.add_argument("--raw-zip", default=None, help="dureader_raw.zip 路径, 仅用于记 md5")
    ap.add_argument("--limit", type=int, default=0, help="每个文件只读前 N 行, 0=全量")
    ap.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR))
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        sys.exit(self_test())
    if not args.dureader_raw and not args.dureader_retrieval:
        ap.error("至少给一个语料目录 (--dureader-raw / --dureader-retrieval), 或用 --self-test")
    sys.exit(run(args))
