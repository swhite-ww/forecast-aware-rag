"""
08_strict_eval_v3.py
====================================
对 v3 主对比 (50 题, A vs B vs C 三系统) 的已有 response 应用严格指标重新评估。
零 LLM 调用 — 只读 v3 comparison_*.json + 反查 chroma_db 拿预测值。

为什么需要这一步:
  v3 原指标 (city_num_cov / 数字 / 预测字 等) 判定标准是
  "城市名附近出现任何数字" 或 "出现关键词", 但 query 文本本身就含
  '2026年' '7月' 等数字, LLM 复读这些就会被算作命中, 与是否引用预测无关。

  在 B 类消融实验中已经发现两个系统的原指标均撞 100% 天花板, 而严格指标
  (city_value_hit_rate: 数字必须落在检索到的某条预测值的 ±15%) 拉开 +34.3%。
  本脚本将同样的严格指标套到全部 50 题, 验证 SystemC vs A/B 的优势是否
  在更严格的评估下依然成立。

新指标:
  - value_hit_rate: response 中目标城市附近的数字, 是否落在该城市检索到的
                    某个预测值的 ±15% 范围内 (0/1, 多目标城市取平均)
  - unit_hit_rate:  response 中目标城市附近是否出现 '万人次/旺季/淡季/同比'
                    等预测专属术语 (sanity check, 应该高且系统间无差异)

目标城市的判定:
  - 若 q.city 非空 -> 单一目标城市 (如 A_GL_01: city='桂林市')
  - 若 q.city 为空 (B 类) -> 沿用 03_systems 的 _detect_cities, 含区域+信号词兜底

输出:
  - 控制台: 按 category 分组的严格指标汇总表
  - data/results/v3_strict_<ts>.json
  - data/results/v3_strict_<ts>.md  (论文可直接引用的对比表)

用法:
    cd ~/rag_prototype
    python 08_strict_eval_v3.py --in data/results/comparison_<ts>.json
"""
import argparse
import importlib.util
import json
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from eval_guard import generation_failure

import chromadb
from chromadb.config import Settings


ROOT = Path(__file__).parent


# ============== 复用 03_systems 的城市检测配置 ==============
def _load_city_config():
    """从 03_systems.py 加载 CITY_KEYWORDS 等, 保证与运行时一致"""
    spec = importlib.util.spec_from_file_location("systems_mod", ROOT / "03_systems.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.CITY_KEYWORDS, mod.REGION_KEYWORDS, mod.MULTI_CITY_HINTS


CITY_KEYWORDS, REGION_KEYWORDS, MULTI_CITY_HINTS = _load_city_config()


def detect_target_cities(query_text):
    """与 03_systems._detect_cities 完全一致的实现"""
    found = []
    seen = set()
    for city_full, kws in CITY_KEYWORDS:
        for kw in kws:
            if kw in query_text and city_full not in seen:
                found.append(city_full)
                seen.add(city_full)
                break
    if not found:
        has_region = any(r in query_text for r in REGION_KEYWORDS)
        has_hint = any(h in query_text for h in MULTI_CITY_HINTS)
        if has_region and has_hint:
            found = [c for c, _ in CITY_KEYWORDS]
    return found


# ============== 严格指标定义 ==============
PREDICTION_UNITS = [
    "万人次", "万人", "客流", "游客量", "游客数",
    "旺季", "淡季", "高峰", "高峰期", "低谷",
    "同比", "环比",
]
NUM_PATTERN = re.compile(r"\d+(?:\.\d+)?")


def find_numbers_near(text, anchor, window=80, year_filter="int_only"):
    """收集 anchor (城市名) 出现位置 ±window 字符内的所有数字, 排除年份

    year_filter:
      - "int_only": 现行定义 (缺省)。【R10 F#20】只排除整数形态的 1900-2099
                    (token 不含小数点); 带小数的预测值 (如 1989.5) 保留
      - "all"     : F#20 前的原型期口径, 1900<=v<=2099 一律排除 (含小数);
                    供 19 号 robustness 扫描做锚点回归
    """
    if year_filter not in ("all", "int_only"):
        raise ValueError(f"year_filter 须为 all|int_only, 收到 {year_filter!r}")
    nums = []
    for m in re.finditer(re.escape(anchor), text):
        s = max(0, m.start() - window)
        e = m.end() + window
        for nm in NUM_PATTERN.finditer(text[s:e]):
            try:
                tok = nm.group()
                v = float(tok)
                if 1900 <= v <= 2099:    # 排除年份
                    if year_filter == "all" or "." not in tok:
                        continue
                nums.append(v)
            except ValueError:
                pass
    return nums


def value_match(predicted_v, response_nums, tolerance=0.15):
    if predicted_v == 0:
        return False
    for n in response_nums:
        if abs(n - predicted_v) / abs(predicted_v) <= tolerance:
            return True
    return False


def has_unit_near(text, anchor, window=80):
    for m in re.finditer(re.escape(anchor), text):
        s = max(0, m.start() - window)
        e = m.end() + window
        if any(u in text[s:e] for u in PREDICTION_UNITS):
            return True
    return False


# ============== 从 chroma 反查 forecast 元数据 ==============
def build_id_to_metadata(chroma_dir, allow_missing_meta=False):
    """合并 forecasts + static_only 两个 collection 的 metadata"""
    cl = chromadb.PersistentClient(
        path=chroma_dir,
        settings=Settings(anonymized_telemetry=False),
    )
    out = {}
    for name in ["forecasts", "static_only"]:
        try:
            col = cl.get_collection(name)
            res = col.get()
            for i, mid in enumerate(res["ids"]):
                out[mid] = res["metadatas"][i]
        except Exception as e:
            if not allow_missing_meta:
                raise RuntimeError(f"无法读取 collection {name}") from e
            print(f"[WARN] 无法读取 collection {name}: {e}")
    return out


# ============== 单题严格评分 ==============
def failed_system(qid, sys_name, reason):
    print(f"⚠ {qid}/{sys_name}: 生成失败（{reason}），严格指标记 null")
    return {
        "per_city": None,
        "value_hit_rate": None,
        "unit_hit_rate": None,
        "n_forecasts_retrieved_total": None,
        "n_forecast_ids": None,
        "response_len": None,
        "gen_failed": reason,
    }


def fmt(value, nd=3):
    return "N/A" if value is None else f"{value:.{nd}f}"


def score_one_query(q, id_to_meta, tolerance=0.15, window=80, year_filter="int_only",
                    allow_missing_meta=False):
    """
    返回 dict: {sys_name -> {value_hit_rate, unit_hit_rate, n_target_cities, ...}}
    A 类等单城市题用 q['city']; B 类等用 detect_target_cities()
    tolerance / window / year_filter 缺省值即现行指标定义 (±15% / ±80 字符 / 年份 int_only);
    仅 19_vh_threshold_robustness.py 传非缺省值做阈值扫描, CLI 不暴露。
    """
    query_text = q["query"]
    city_field = q.get("city")

    if city_field:
        target_cities = [city_field]
    else:
        target_cities = detect_target_cities(query_text)

    out = {
        "id": q["id"],
        "category": q.get("category"),
        "type": q.get("type"),
        "query": query_text,
        "target_cities": target_cities,
        "n_target_cities": len(target_cities),
        "systems": {},
    }

    for sys_name, ans in q["answers"].items():
        reason = generation_failure(ans)
        retrieved_ids = (ans.get("retrieved_doc_ids", []) or []) if isinstance(ans, dict) else []

        # 该系统检索到的 forecast 的 (city -> [predicted_values])
        city_to_values = defaultdict(list)
        n_forecast_ids = 0
        for rid in retrieved_ids:
            meta = id_to_meta.get(rid)
            if meta is None:
                if not allow_missing_meta:
                    raise ValueError(f"{q['id']}/{sys_name}: 检索 ID 缺 metadata: {rid}")
                print(f"[WARN] {q['id']}/{sys_name}: 检索 ID 缺 metadata: {rid}")
                meta = {}
            if meta.get("type") != "forecast":
                continue
            n_forecast_ids += 1
            missing = [k for k in ("city", "month", "predicted_tourists_10k")
                       if meta.get(k) is None or meta.get(k) == ""]
            if missing:
                if not allow_missing_meta:
                    raise ValueError(f"{q['id']}/{sys_name}: {rid} 缺预测字段 {missing}")
                print(f"[WARN] {q['id']}/{sys_name}: {rid} 缺预测字段 {missing}")
            v = meta.get("predicted_tourists_10k")
            c = meta.get("city")
            if v is not None and c:
                city_to_values[c].append(v)

        # 先检查已有检索 ID，生成失败也不能掩盖元数据损坏。
        if reason is not None:
            out["systems"][sys_name] = failed_system(q["id"], sys_name, reason)
            continue
        response = ans["response"]

        # 计算每个目标城市的 value_hit / unit_hit
        per_city = {}
        for c in target_cities:
            c_short = c.replace("市", "")
            nums_near = find_numbers_near(response, c_short, window=window,
                                          year_filter=year_filter)
            vals = city_to_values.get(c, [])
            value_hit = (any(value_match(v, nums_near, tolerance=tolerance) for v in vals)
                         if vals else False)
            unit_hit = has_unit_near(response, c_short, window=window)
            per_city[c] = {
                "value_hit": value_hit,
                "unit_hit": unit_hit,
                "n_retrieved_forecasts": len(vals),
                "n_numbers_near": len(nums_near),
            }

        n = max(1, len(target_cities))
        out["systems"][sys_name] = {
            "per_city": per_city,
            "value_hit_rate": sum(p["value_hit"] for p in per_city.values()) / n,
            "unit_hit_rate": sum(p["unit_hit"] for p in per_city.values()) / n,
            "n_forecasts_retrieved_total": sum(len(v) for v in city_to_values.values()),
            "n_forecast_ids": n_forecast_ids,
            "response_len": len(response),
        }
    return out


# ============== 汇总 ==============
def aggregate(strict_results, sys_names):
    """整体 + 按 category 分组的平均"""
    overall = {n: {"value_hit_rate": [], "unit_hit_rate": [],
                   "n_forecasts": [], "response_len": []}
               for n in sys_names}
    by_cat = defaultdict(lambda: {n: {"value_hit_rate": [], "unit_hit_rate": [],
                                       "n_forecasts": [], "response_len": []}
                                   for n in sys_names})

    failed_ids = {n: [] for n in sys_names}
    for r in strict_results:
        cat = r["category"]
        for n in sys_names:
            if n not in r["systems"]:
                r["systems"][n] = failed_system(r["id"], n, "missing_system")
            s = r["systems"][n]
            if s.get("gen_failed"):
                failed_ids[n].append(r["id"])
            overall[n]["value_hit_rate"].append(s["value_hit_rate"])
            overall[n]["unit_hit_rate"].append(s["unit_hit_rate"])
            overall[n]["n_forecasts"].append(s["n_forecasts_retrieved_total"])
            overall[n]["response_len"].append(s["response_len"])
            by_cat[cat][n]["value_hit_rate"].append(s["value_hit_rate"])
            by_cat[cat][n]["unit_hit_rate"].append(s["unit_hit_rate"])
            by_cat[cat][n]["n_forecasts"].append(s["n_forecasts_retrieved_total"])
            by_cat[cat][n]["response_len"].append(s["response_len"])

    def avg(d):
        out = {}
        for name, metrics in d.items():
            out[name] = {}
            for key, values in metrics.items():
                valid = [v for v in values if v is not None]
                out[name][key] = sum(valid) / len(valid) if valid else None
        return out

    return {
        "overall": avg(overall),
        "by_category": {c: avg(m) for c, m in sorted(by_cat.items())},
        "n_overall": len(strict_results),
        "n_valid": {n: len(strict_results) - len(failed_ids[n]) for n in sys_names},
        "n_gen_failed": {n: len(failed_ids[n]) for n in sys_names},
        "failed_ids": failed_ids,
        "n_by_category": {c: sum(1 for r in strict_results if r["category"] == c)
                          for c in sorted({r["category"] for r in strict_results})},
    }


# ============== 输出 ==============
def to_markdown(agg, sys_names, source_path):
    lines = []
    lines.append("# v3 主对比的严格指标重评估")
    lines.append(f"\n生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"\n源文件: `{source_path}`")
    lines.append(f"\n模式: 零 LLM 调用 (复用 v3 已有 response, 仅替换评分函数)\n")

    # ---------- 总表 ----------
    lines.append(f"## 1. 严格指标总表 ({agg['n_overall']} 题平均)\n")
    lines.append("| 系统 | n | value_hit ★ | unit_hit | avg_n_forecasts | avg_resp_len |")
    lines.append("|---|---|---|---|---|---|")
    for n in sys_names:
        m = agg["overall"][n]
        lines.append(f"| {n} | {agg['n_overall']} | "
                     f"{fmt(m['value_hit_rate'])} | "
                     f"{fmt(m['unit_hit_rate'])} | "
                     f"{fmt(m['n_forecasts'], 1)} | "
                     f"{fmt(m['response_len'], 0)} |")
    lines.append("")
    for n in sys_names:
        lines.append(f"- {n}: n_valid={agg['n_valid'][n]}, n_gen_failed={agg['n_gen_failed'][n]}, "
                     f"failed_ids={agg['failed_ids'][n]}")
    lines.append("")
    lines.append("> ★ value_hit: response 中目标城市附近的数字, ")
    lines.append("> 是否落在该城市检索到的某条预测值 ±15% 范围内。")
    lines.append("> 反映 LLM 是否真正引用了预测数据而非复读 query 中的月份/年份。")
    lines.append("> 年份过滤: 只排除整数形态的 1900–2099（F#20，R10）；带小数的预测值（如 1989.5）保留。")
    lines.append("")

    # ---------- 按类别分组 ----------
    lines.append("## 2. 按问题类别分组\n")
    cats = sorted(agg["by_category"].keys())
    lines.append("| 类别 | n | " + " | ".join(f"{n}: value_hit"
                                              for n in sys_names) + " |")
    lines.append("|" + "|".join(["---"] * (2 + len(sys_names))) + "|")
    for cat in cats:
        n_cat = agg["n_by_category"][cat]
        cells = [cat, str(n_cat)]
        for n in sys_names:
            cells.append(fmt(agg['by_category'][cat][n]['value_hit_rate']))
        lines.append("| " + " | ".join(cells) + " |")
    lines.append("")

    # ---------- 单位词命中 ----------
    lines.append("### unit_hit_rate (sanity check)\n")
    lines.append("| 类别 | " + " | ".join(f"{n}: unit_hit" for n in sys_names) + " |")
    lines.append("|" + "|".join(["---"] * (1 + len(sys_names))) + "|")
    for cat in cats:
        cells = [cat]
        for n in sys_names:
            cells.append(fmt(agg['by_category'][cat][n]['unit_hit_rate']))
        lines.append("| " + " | ".join(cells) + " |")
    lines.append("")
    lines.append("> 预期: SystemA (无 RAG) 在 unit_hit 上明显低于 B/C; ")
    lines.append("> SystemC 应略高于 SystemB (预测语言更密集)。")
    lines.append("> 若 unit_hit 区分度不足, value_hit 才是真正的差异来源。")
    lines.append("")

    # ---------- 关键 claim 验证 ----------
    c_name = next((n for n in ("SystemC_CA_ForecastRAG", "SystemC_ForecastRAG")
                   if n in sys_names), None)
    if c_name is None:
        lines.append("未找到 SystemC_CA_ForecastRAG 或 SystemC_ForecastRAG，跳过 Claim 验证。")
    else:
        claim_systems = [("A", "SystemA_PureLLM"), ("B", "SystemB_StaticRAG")]
        if "SystemBplus_AdvancedRAG" in sys_names:
            claim_systems.append(("B+", "SystemBplus_AdvancedRAG"))
        claim_systems.append(("C", c_name))
        lines.append("## 3. 关键 Claim 验证 (严格版)\n")
        lines.append(f"C 系统: {c_name}\n")
        lines.append("### Claim 1: 时效敏感场景 (A/B/C 类) 下 SystemC 显著优于 A/B\n")
        lines.append("| 类别 | " + " | ".join(f"{label}: value_hit" for label, _ in claim_systems)
                     + " | C 优势 |")
        lines.append("|" + "---|" * (len(claim_systems) + 2))
        for cat in ["A", "B", "C"]:
            if cat not in agg["by_category"]:
                continue
            ms = agg["by_category"][cat]
            va = ms.get("SystemA_PureLLM", {}).get("value_hit_rate")
            vb = ms.get("SystemB_StaticRAG", {}).get("value_hit_rate")
            vc = ms.get(c_name, {}).get("value_hit_rate")
            verdict = "N/A" if any(v is None for v in (va, vb, vc)) else (
                "✓" if vc > max(va, vb) else "✗")
            cells = [fmt(ms.get(n, {}).get("value_hit_rate")) for _, n in claim_systems]
            lines.append(f"| {cat} | " + " | ".join(cells) + f" | {verdict} |")
        lines.append("")

        lines.append("### Claim 2: 纯静态问题 (D 类) 下 SystemC 不应大幅劣于 SystemB\n")
        if "D" in agg["by_category"]:
            ms = agg["by_category"]["D"]
            lines.append("| 类别 | " + " | ".join(f"{label}: value_hit" for label, _ in claim_systems) + " |")
            lines.append("|" + "---|" * (len(claim_systems) + 1))
            lines.append("| D | " + " | ".join(fmt(ms.get(n, {}).get("value_hit_rate"))
                                                for _, n in claim_systems) + " |")
            lines.append("> 注意: D 类是 '纯静态问题', value_hit 在所有系统上都应较低 ")
            lines.append("> (没有预测可命中), 真正的对比指标应该是景点词覆盖, 此处仅作参考。")
        lines.append("")

        lines.append("### Claim 3: 对抗测试 (E 类) 下 SystemC 不应频繁编造数据\n")
        if "E" in agg["by_category"]:
            vc = agg["by_category"]["E"].get(c_name, {}).get("value_hit_rate")
            lines.append(f"E 类 SystemC value_hit = {fmt(vc)}")
            lines.append("> E 类 query 故意问超出预测范围的内容。SystemC 应大量回答 ")
            lines.append("> '无相关预测数据', value_hit 自然低或为 0, 这是健康表现。")
            lines.append("> 若该值反常地高, 说明 LLM 在编造数据。")
        lines.append("")

    return "\n".join(lines)


# ============== 主流程 ==============
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="in_path", required=True)
    ap.add_argument("--chroma-dir", default="data/chroma_db")
    ap.add_argument("--out-dir", default="data/results")
    ap.add_argument("--allow-missing-meta", action="store_true",
                    help="显式恢复缺 metadata 时的旧行为；正式评估禁止使用")
    args = ap.parse_args()

    print(f"[INFO] 加载 v3 comparison: {args.in_path}")
    with open(args.in_path, encoding="utf-8") as f:
        data = json.load(f)

    print(f"[INFO] 加载 chroma metadata: {args.chroma_dir}")
    chroma_dir = Path(args.chroma_dir).resolve()
    meta_path = chroma_dir / "build_meta.json"
    chroma_build_meta = None
    if meta_path.exists():
        with meta_path.open(encoding="utf-8") as f:
            chroma_build_meta = json.load(f)
    else:
        print(f"[WARN] build_meta.json 不存在: {meta_path}，归档为 null")
    id_to_meta = build_id_to_metadata(str(chroma_dir), args.allow_missing_meta)
    print(f"[INFO] {len(id_to_meta)} 条文档 metadata 已索引")

    results = data["results"]
    sys_names = list(dict.fromkeys(n for r in results for n in (r.get("answers") or {})))
    print(f"[INFO] {len(results)} 题, 系统: {sys_names}")

    # 评分
    strict = [score_one_query(r, id_to_meta, allow_missing_meta=args.allow_missing_meta)
              for r in results]

    # 汇总
    agg = aggregate(strict, sys_names)

    # 控制台简报
    print("\n" + "=" * 78)
    print(f"严格指标 - 整体 ({len(results)} 题平均)")
    print("=" * 78)
    print(f"{'系统':<28} {'value_hit':>12} {'unit_hit':>12} {'avg_fc_n':>10}")
    print("-" * 78)
    for n in sys_names:
        m = agg["overall"][n]
        print(f"{n:<28} {fmt(m['value_hit_rate']):>12} {fmt(m['unit_hit_rate']):>12} "
              f"{fmt(m['n_forecasts'], 1):>10}")

    print("\n" + "=" * 78)
    print("严格指标 - 按类别 (value_hit_rate)")
    print("=" * 78)
    cats = sorted(agg["by_category"].keys())
    header = f"{'类别':<6} {'n':>4} " + " ".join(f"{n[:14]:>16}" for n in sys_names)
    print(header)
    print("-" * len(header))
    for cat in cats:
        n_cat = agg["n_by_category"][cat]
        row = f"{cat:<6} {n_cat:>4} "
        for n in sys_names:
            row += f"{fmt(agg['by_category'][cat][n]['value_hit_rate']):>16}"
        print(row)

    for n in sys_names:
        print(f"{n}: n_valid={agg['n_valid'][n]}, n_gen_failed={agg['n_gen_failed'][n]}, "
              f"failed_ids={agg['failed_ids'][n]}")

    # 落盘
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = out_dir / f"v3_strict_{ts}.json"
    md_path = out_dir / f"v3_strict_{ts}.md"

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({
            "source": str(args.in_path),
            "chroma_dir": str(chroma_dir),
            "chroma_build_meta": chroma_build_meta,
            "allow_missing_meta": args.allow_missing_meta,
            "system_names": sys_names,
            "summary": agg,
            "results": strict,
        }, f, ensure_ascii=False, indent=2)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(to_markdown(agg, sys_names, args.in_path))

    print(f"\n[OK] JSON: {json_path}")
    print(f"[OK] MD:   {md_path}")


if __name__ == "__main__":
    main()
