"""
07_strict_eval_b.py
====================================
对已有 ablation_b_*.json 做严格指标重评估。
不重跑 LLM, 只读 JSON 中已有的 response + 从 chroma_db 取 forecast metadata。

新增严格指标 (相对原 city_num_cov 的"任何数字"宽松判定):
- city_value_hit_rate:  response 城市名附近的数字, 是否落在该城市某个预测值的 ±15%
                        反映 response 是否"真引用"了预测数字 (而非复读 query 中的月份)
- city_unit_hit_rate:   城市名附近是否出现 "万人/客流/旺季/淡季/同比" 等预测专属词
                        过滤了单纯月份/年份数字带来的虚假命中

用法:
    python 07_strict_eval_b.py --in data/results/ablation_b_<ts>.json
"""
import argparse
import json
import re
from pathlib import Path

from eval_guard import generation_failure

import chromadb
from chromadb.config import Settings


# 预测专属单位/术语词 (LLM 引用预测时大概率出现, query 中很少出现)
PREDICTION_UNITS = [
    "万人次", "万人", "客流", "游客量", "游客数",
    "旺季", "淡季", "高峰", "高峰期", "低谷",
    "同比", "环比", "增长", "下降",
]

# 数字匹配模式: 整数或小数, 排除年份四位数纯数字 (放在容忍范围里处理)
NUM_PATTERN = re.compile(r"\d+(?:\.\d+)?")


def build_id_to_metadata(chroma_dir, collection_name="forecasts"):
    cl = chromadb.PersistentClient(
        path=chroma_dir,
        settings=Settings(anonymized_telemetry=False),
    )
    col = cl.get_collection(collection_name)
    res = col.get()  # 全量
    return dict(zip(res["ids"], res["metadatas"]))


def find_numbers_near(text, anchor, window=80, year_filter="int_only"):
    """收集 anchor (城市名) 出现位置 ±window 字符内的所有数字

    year_filter:
      - "int_only": 现行定义 (缺省)。【R10 F#20】只排除整数形态的 1900-2099
                    (token 不含小数点); 带小数的预测值 (如 1989.5) 保留
      - "all"     : F#20 前的原型期口径, 1900-2099 一律排除 (含小数);
                    供 19 号 robustness 扫描做锚点回归
    """
    if year_filter not in ("all", "int_only"):
        raise ValueError(f"year_filter 须为 all|int_only, 收到 {year_filter!r}")
    nums = []
    for m in re.finditer(re.escape(anchor), text):
        s = max(0, m.start() - window)
        e = m.end() + window
        chunk = text[s:e]
        for nm in NUM_PATTERN.finditer(chunk):
            try:
                tok = nm.group()
                v = float(tok)
                # 过滤明显的年份/月份: 1900-2099 范围或 1-12 单独出现
                # 但保留 "约 958" "1020 万" 等 — 简化: 排除 1900-2099 范围
                if 1900 <= v <= 2099:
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
        chunk = text[s:e]
        if any(u in chunk for u in PREDICTION_UNITS):
            return True
    return False


def failed_system(qid, sys_name, reason):
    print(f"⚠ {qid}/{sys_name}: 生成失败（{reason}），严格指标记 null")
    return {
        "city_value_hits": None,
        "city_value_hit_rate": None,
        "city_unit_hits": None,
        "city_unit_hit_rate": None,
        "retrieved_city_values": None,
        "gen_failed": reason,
    }


def metric_mean(strict, sys_name, metric):
    values = [s["systems"][sys_name][metric] for s in strict
              if s["systems"][sys_name][metric] is not None]
    return sum(values) / len(values) if values else None


def fmt(value):
    return "N/A" if value is None else f"{value:.3f}"


def compute_strict(r, id_to_meta, tolerance=0.15, window=80, year_filter="int_only"):
    """缺省参数 = 现行指标定义 (±15% / ±80 字符 / 年份 int_only); 非缺省仅供 19 号扫描"""
    target_cities = r["target_cities_detected"]
    out = {
        "id": r["id"],
        "target_cities": target_cities,
        "n_target": len(target_cities),
        "systems": {},
    }
    for sys_name, sys_res in r["systems"].items():
        reason = generation_failure(sys_res)
        if reason is not None:
            out["systems"][sys_name] = failed_system(r["id"], sys_name, reason)
            continue
        response = sys_res["response"]
        retrieved_summary = sys_res.get("retrieved_summary", [])

        # 该系统检索到的 forecast 的具体预测值, 按城市分组
        city_to_values = {}
        for item in retrieved_summary:
            if item.get("type") != "forecast":
                continue
            meta = id_to_meta.get(item.get("id"), {})
            v = meta.get("predicted_tourists_10k")
            c = meta.get("city")
            if v is not None and c:
                city_to_values.setdefault(c, []).append(v)

        # value_hit: 城市名附近数字是否匹配该城市某个预测值
        value_hits = {}
        for c in target_cities:
            c_short = c.replace("市", "")
            nums_near = find_numbers_near(response, c_short, window=window,
                                          year_filter=year_filter)
            vals = city_to_values.get(c, [])
            hit = (any(value_match(v, nums_near, tolerance=tolerance) for v in vals)
                   if vals else False)
            value_hits[c] = hit

        # unit_hit: 城市名附近是否出现预测单位词
        unit_hits = {}
        for c in target_cities:
            c_short = c.replace("市", "")
            unit_hits[c] = has_unit_near(response, c_short, window=window)

        n = max(1, len(target_cities))
        out["systems"][sys_name] = {
            "city_value_hits": value_hits,
            "city_value_hit_rate": sum(value_hits.values()) / n,
            "city_unit_hits": unit_hits,
            "city_unit_hit_rate": sum(unit_hits.values()) / n,
            "retrieved_city_values": city_to_values,
        }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="in_path", required=True)
    ap.add_argument("--chroma-dir", default="data/chroma_db")
    ap.add_argument("--out-dir", default=None,
                    help="输出目录; 缺省 None = 落在输入文件旁边 (原行为)")
    args = ap.parse_args()

    with open(args.in_path, encoding="utf-8") as f:
        data = json.load(f)

    if data.get("config", {}).get("no_llm"):
        raise RuntimeError("config.no_llm=True：仅检索模式无回答，严格指标未定义")

    id_to_meta = build_id_to_metadata(args.chroma_dir)
    print(f"[INFO] 加载 {len(id_to_meta)} 条 forecast metadata")

    strict = [compute_strict(r, id_to_meta) for r in data["results"]]
    sys_names = list(dict.fromkeys(n for r in data["results"] for n in r["systems"]))
    for row in strict:
        for name in sys_names:
            if name not in row["systems"]:
                row["systems"][name] = failed_system(row["id"], name, "missing_system")
    failed_ids = {n: [s["id"] for s in strict if s["systems"][n].get("gen_failed")]
                  for n in sys_names}
    summary = {
        "n_valid": {n: len(strict) - len(failed_ids[n]) for n in sys_names},
        "n_gen_failed": {n: len(failed_ids[n]) for n in sys_names},
        "failed_ids": failed_ids,
    }

    # 用于保存到 Markdown 文件的内容列表
    md_lines = []
    
    # ---------- 汇总 ----------
    md_lines.append("# 严格指标评估报告\n")
    md_lines.append("> 对已有 response 重新评分, 未重跑 LLM\n\n")
    
    md_lines.append("## 严格指标汇总\n")
    
    # 构造 Markdown 表格头
    header = "| 指标 | " + " | ".join(sys_names) + " |"
    md_lines.append(header)
    md_lines.append("| :--- | " + " | ".join([":---:"] * len(sys_names)) + " |")
    
    for metric in ["city_value_hit_rate", "city_unit_hit_rate"]:
        vals = [metric_mean(strict, n, metric) for n in sys_names]
        row = f"| **{metric}** | " + " | ".join(fmt(v) for v in vals) + " |"
        md_lines.append(row)
    md_lines.append("\n")

    for n in sys_names:
        md_lines.append(f"- {n}: n_valid={summary['n_valid'][n]}, "
                        f"n_gen_failed={summary['n_gen_failed'][n]}, failed_ids={failed_ids[n]}")
    md_lines.append("\n")

    # ---------- 逐题 value_hit ----------
    md_lines.append("## 逐题 city_value_hit\n")
    md_lines.append("> ✓ = response 引用了该城市预测值的 ±15% 范围内的数字\n")
    md_lines.append("> 年份过滤: 只排除整数形态的 1900–2099（F#20，R10）；带小数的预测值（如 1989.5）保留。\n\n")
    
    for s in strict:
        targets = [c.replace("市", "") for c in s["target_cities"]]
        md_lines.append(f"### ID: `{s['id']}` (目标={targets})\n")
        
        for n in sys_names:
            if s["systems"][n].get("gen_failed"):
                md_lines.append(f"- **{n}**: N/A（生成失败: {s['systems'][n]['gen_failed']}）")
                continue
            hits = s["systems"][n]["city_value_hits"]
            vals = s["systems"][n]["retrieved_city_values"]
            hit_str = ", ".join(
                f"{c.replace('市','')}: {'✓' if h else '✗'} ({len(vals.get(c,[]))}条记录)"
                for c, h in hits.items()
            )
            md_lines.append(f"- **{n}**: {hit_str}")
        md_lines.append("\n")

    # ---------- 提升对比 ----------
    if len(sys_names) == 2:
        a, b = sys_names  # a = baseline (SystemC), b = SystemC_CA
        md_lines.append(f"## 提升对比: {a} → {b}\n")
        
        # 构造对比用的 Markdown 表格
        md_lines.append("| 指标 | 基线 (Baseline) | 新系统 (New) | 趋势 | 提升幅度 |")
        md_lines.append("| :--- | :---: | :---: | :---: | :---: |")
        
        for metric in ["city_value_hit_rate", "city_unit_hit_rate"]:
            va = metric_mean(strict, a, metric)
            vb = metric_mean(strict, b, metric)
            if va is None or vb is None:
                md_lines.append(f"| **{metric}** | {fmt(va)} | {fmt(vb)} | N/A | N/A |")
                continue
            d = vb - va
            pct = (d / va * 100) if va > 0 else float("inf")
            arrow = "↑" if d > 0 else ("↓" if d < 0 else "—")
            pct_str = f"{pct:+.1f}%" if pct != float("inf") else "(基线为 0)"
            
            md_lines.append(f"| **{metric}** | {va:.3f} | {vb:.3f} | {arrow} | {pct_str} |")
        md_lines.append("\n")

    # 将所有内容先打印到控制台 (保持原有终端预览体验)
    print("\n".join(md_lines))

    # ---------- 输出路径 ----------
    # --out-dir 缺省 None 时行为与原先逐字符相同 (落在输入文件旁边);
    # 指定 --out-dir 时只改目录, 文件名规则不变 (防止覆盖 2026-04-29 归档)
    if args.out_dir is None:
        md_out_path = Path(args.in_path).with_name(Path(args.in_path).stem + "_strict_report.md")
        json_out_path = Path(args.in_path).with_name(Path(args.in_path).stem + "_strict.json")
    else:
        out_dir = Path(args.out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        stem = Path(args.in_path).stem
        md_out_path = out_dir / (stem + "_strict_report.md")
        json_out_path = out_dir / (stem + "_strict.json")

    # ---------- 保存 Markdown 文件 ----------
    with open(md_out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines))
    print(f"[OK] Markdown 报告已保存至: {md_out_path}")

    # ---------- 保存 JSON 数据 ----------
    with open(json_out_path, "w", encoding="utf-8") as f:
        json.dump({
            "source": str(args.in_path),
            "strict_results": strict,
            "summary": summary,
        }, f, ensure_ascii=False, indent=2)
    print(f"[OK] 评估数据 JSON 已保存至: {json_out_path}\n")


if __name__ == "__main__":
    main()