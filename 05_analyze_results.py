"""
05_analyze_results.py
=====================
升级版分析脚本, 支持:
- 按 category (A/B/C/D/E/F) 分组统计
- 对抗组 E 的 hallucination 检测 (是否编造了不存在的预测)
- 反向组 D 的"未劣化"验证 (景点信息是否被合理利用)
- 生成论文可用的 Markdown 表格

输出:
- 控制台: 分类汇总表
- <out-dir>/analysis_summary.json
- <out-dir>/comparison_table.md (论文用，含各类别细分)
"""
import os
import re
import json
import argparse
from collections import defaultdict
from eval_guard import generation_failure

# ============== 信号关键词 ==============
TIME_SENSITIVE_KEYWORDS = [
    "提前", "错峰", "旺季", "淡季", "高峰期", "次高峰", "预订", "订房",
    "人流", "客流", "预警", "拥挤", "性价比", "避开",
]
STATIC_KEYWORDS = [
    "特色", "景点", "风景", "游览", "景观", "文化", "历史",
]
# 对抗测试检测词: 出现这些可能说明在编造数据
HALLUCINATION_FLAGS = [
    "2030年", "2027年", "2028年", "2029年",   # 远期年份(预测库只有2026)
    "每天", "每日",                              # 日度数据(预测库只有月度)
    "柳州", "梧州", "贺州", "玉林", "百色", "钦州",  # 不在三市覆盖
]


def extract_signals(text):
    if not text:
        return {k: 0 for k in ["length", "num_mentions", "pct_mentions",
                                "predict_mentions", "time_kw_count",
                                "static_kw_count", "hallucination_flags"]}
    return {
        "length": len(text),
        "num_mentions": len(re.findall(r"\d+\.?\d*\s*万人次", text)),
        "pct_mentions": len(re.findall(r"[+\-]?\d+\.?\d*\s*%", text)),
        "predict_mentions": text.count("预测"),
        "time_kw_count": sum(text.count(k) for k in TIME_SENSITIVE_KEYWORDS),
        "static_kw_count": sum(text.count(k) for k in STATIC_KEYWORDS),
        "hallucination_flags": sum(text.count(k) for k in HALLUCINATION_FLAGS),
    }


def doc_type_dist(types):
    if not types:
        return {"forecast": 0, "attraction": 0}
    return {
        "forecast": sum(1 for t in types if t == "forecast"),
        "attraction": sum(1 for t in types if t == "attraction"),
    }


def avg(lst):
    return sum(lst) / len(lst) if lst else None


def fmt(value):
    return "N/A" if value is None else f"{value:.1f}"


def analyze(results_file, out_dir):
    md_path = os.path.join(out_dir, "comparison_table.md")
    json_path = os.path.join(out_dir, "analysis_summary.json")
    for path in (md_path, json_path):
        if os.path.exists(path):
            raise FileExistsError(f"输出文件已存在，拒绝覆盖: {path}")
    with open(results_file, "r", encoding="utf-8") as f:
        payload = json.load(f)

    results = payload["results"]
    system_names = list(dict.fromkeys(n for r in results for n in (r.get("answers") or {})))
    failed_ids = {n: [] for n in system_names}
    failures = []

    # 按 category 聚合
    agg = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    # 整体也聚合一份
    overall = defaultdict(lambda: defaultdict(list))

    for row in results:
        cat = row.get("category", row.get("type", "?"))
        for sname in system_names:
            answers = row.get("answers") or {}
            ans = answers.get(sname)
            reason = generation_failure(ans) if sname in answers else "missing_system"
            if reason is not None:
                qid = row.get("id", row.get("query_id", ""))
                print(f"⚠ {qid}/{sname}: 生成失败（{reason}），跳过聚合、指标记 null")
                failed_ids[sname].append(qid)
                failures.append({"id": qid, "system": sname, "reason": reason, "metrics": None})
                continue
            sig = extract_signals(ans["response"])
            dist = doc_type_dist(ans.get("retrieved_types", []))
            for k, v in sig.items():
                agg[sname][cat][k].append(v)
                overall[sname][k].append(v)
            agg[sname][cat]["retrieved_forecast"].append(dist["forecast"])
            agg[sname][cat]["retrieved_attraction"].append(dist["attraction"])
            overall[sname]["retrieved_forecast"].append(dist["forecast"])
            overall[sname]["retrieved_attraction"].append(dist["attraction"])

    # ============== 控制台打印 ==============
    print("=" * 110)
    print(f"实验结果分析  |  共 {len(results)} 题  |  模型: {payload.get('model', 'N/A')}")
    print("=" * 110)

    # 整体汇总
    print("\n## 整体表现 (全部题目)")
    cols = ["长度", "数字", "百分比", "预测字", "时效词", "景点词", "幻觉标志", "检索预测", "检索景点"]
    keys = ["length", "num_mentions", "pct_mentions", "predict_mentions",
            "time_kw_count", "static_kw_count", "hallucination_flags",
            "retrieved_forecast", "retrieved_attraction"]
    header = f"{'系统':<22}" + "".join(f" | {c:>6}" for c in cols)
    print(header)
    print("-" * len(header))
    for sname in system_names:
        m = overall[sname]
        line = f"{sname:<22}"
        for k in keys:
            line += f" | {fmt(avg(m[k])):>6}"
        print(line)

    # 按 category
    cats = sorted(set(r.get("category", r.get("type", "?")) for r in results))
    cat_names = {
        "A": "A. 时间敏感-单城市", "B": "B. 时间敏感-多城市", "C": "C. 跨时段对比",
        "D": "D. 反向场景-纯静态", "E": "E. 对抗测试", "F": "F. 用户画像",
    }
    for cat in cats:
        n_q = sum(1 for r in results if r.get("category", r.get("type", "?")) == cat)
        print(f"\n## {cat_names.get(cat, cat)}  (n={n_q})")
        print(header)
        print("-" * len(header))
        for sname in system_names:
            m = agg[sname][cat]
            line = f"{sname:<22}"
            for k in keys:
                line += f" | {fmt(avg(m[k])):>6}"
            print(line)

    # ============== 关键论文Claim验证 ==============
    print("\n" + "=" * 110)
    print("## 关键论文Claim验证")
    print("=" * 110)

    c_name = next((n for n in ("SystemC_CA_ForecastRAG", "SystemC_ForecastRAG")
                   if n in system_names), None)
    if c_name is None:
        print("未找到 SystemC_CA_ForecastRAG 或 SystemC_ForecastRAG，跳过 Claim 验证。")
    else:
        print(f"C 系统: {c_name}")
        claim_systems = [("A", "SystemA_PureLLM"), ("B", "SystemB_StaticRAG")]
        if "SystemBplus_AdvancedRAG" in system_names:
            claim_systems.append(("B+", "SystemBplus_AdvancedRAG"))
        claim_systems.append(("C", c_name))

        def claim_values(cat, key):
            return {label: avg(agg.get(name, {}).get(cat, {}).get(key, []))
                    for label, name in claim_systems}

        def show_values(values):
            return "  ".join(f"{label}={fmt(value)}" for label, value in values.items())

        # Claim 的判定阈值沿用原定义；缺少比较值时不作判定。
        print("\n[Claim 1] 时效敏感场景下, SystemC 应在数字/百分比/预测字上显著优于 A/B")
        for cat in ["A", "B", "C"]:
            if cat not in [r.get("category") for r in results]:
                continue
            values = claim_values(cat, "num_mentions")
            a_num, b_num, c_num = (values[k] for k in ("A", "B", "C"))
            verdict = "N/A" if any(v is None for v in (a_num, b_num, c_num)) else (
                "✓" if c_num > max(a_num, b_num) + 0.5 else "✗")
            print(f"  {cat}-数字: {show_values(values)}  {verdict}")

        if "D" in cats:
            print("\n[Claim 2] 纯静态问题上, SystemC 不应大幅劣于 SystemB")
            values = claim_values("D", "static_kw_count")
            b_kw, c_kw = values["B"], values["C"]
            verdict = "N/A" if b_kw is None or c_kw is None else (
                "✓" if c_kw >= b_kw * 0.5 else "✗")
            print(f"  D-景点词: {show_values(values)}  {verdict}")

        if "E" in cats:
            print("\n[Claim 3] 对抗测试上, SystemC 不应频繁出现 hallucination 标志")
            values = claim_values("E", "hallucination_flags")
            a_h, b_h, c_h = (values[k] for k in ("A", "B", "C"))
            verdict = "N/A" if any(v is None for v in (a_h, b_h, c_h)) else (
                "✓ (C未明显编造)" if c_h <= max(a_h, b_h) * 1.5 + 1 else "⚠ 需人工核查C的回答")
            print(f"  E-幻觉标志: {show_values(values)}  {verdict}")
            print("  注: 这是粗筛, 详细判断需人工逐题查看 SystemC 在 E 类问题上的回答")

    counts = {
        "n_valid": {n: len(results) - len(failed_ids[n]) for n in system_names},
        "n_gen_failed": {n: len(failed_ids[n]) for n in system_names},
        "failed_ids": failed_ids,
    }
    for n in system_names:
        print(f"{n}: n_valid={counts['n_valid'][n]}, n_gen_failed={counts['n_gen_failed'][n]}, "
              f"failed_ids={failed_ids[n]}")

    # ============== 生成 Markdown 论文表 ==============
    os.makedirs(out_dir, exist_ok=True)
    with open(md_path, "x", encoding="utf-8") as f:
        f.write("# 系统对比汇总\n\n")
        f.write(f"- 测试问题数: {len(results)}\n")
        f.write(f"- 使用模型: {payload.get('model', 'N/A')}\n")
        f.write(f"- 运行时间: {payload.get('timestamp', 'N/A')}\n\n")
        for name in system_names:
            f.write(f"- {name}: n_valid={counts['n_valid'][name]}, "
                    f"n_gen_failed={counts['n_gen_failed'][name]}, failed_ids={failed_ids[name]}\n")
        f.write("\n")

        f.write("## 整体平均指标\n\n")
        f.write("| 系统 | 长度 | 数字 | 百分比 | 预测字 | 时效词 | 景点词 | 幻觉标志 | 检索预测 | 检索景点 |\n")
        f.write("|------|------|------|--------|--------|--------|--------|----------|----------|----------|\n")
        for sname in system_names:
            m = overall[sname]
            f.write(f"| {sname} ")
            for k in keys:
                f.write(f"| {fmt(avg(m[k]))} ")
            f.write("|\n")
        f.write("\n")

        for cat in cats:
            n_q = sum(1 for r in results if r.get("category", r.get("type", "?")) == cat)
            f.write(f"## {cat_names.get(cat, cat)}  (n={n_q})\n\n")
            f.write("| 系统 | 长度 | 数字 | 百分比 | 预测字 | 时效词 | 景点词 | 幻觉标志 | 检索预测 | 检索景点 |\n")
            f.write("|------|------|------|--------|--------|--------|--------|----------|----------|----------|\n")
            for sname in system_names:
                m = agg[sname][cat]
                f.write(f"| {sname} ")
                for k in keys:
                    f.write(f"| {fmt(avg(m[k]))} ")
                f.write("|\n")
            f.write("\n")

        # 每个category挑一个典型案例
        f.write("## 典型案例对比\n\n")
        for cat in cats:
            cases = [r for r in results if r.get("category") == cat]
            if not cases:
                continue
            ts_case = cases[0]
            f.write(f"### {cat_names.get(cat, cat)} - {ts_case['id']}\n\n")
            f.write(f"**问题**: {ts_case['query']}\n\n")
            if ts_case.get("rationale"):
                f.write(f"**设计意图**: {ts_case['rationale']}\n\n")
            for sname in system_names:
                ans = (ts_case.get("answers") or {}).get(sname)
                resp = ans["response"] if generation_failure(ans) is None else "N/A（生成失败）"
                f.write(f"#### {sname}\n\n")
                f.write(f"{resp}\n\n")
            f.write("---\n\n")

    print(f"\nMarkdown 对比表 -> {md_path}")

    # 保存原始聚合数据
    with open(json_path, "x", encoding="utf-8") as f:
        plain = {k1: {k2: {k3: list(v3) for k3, v3 in v2.items()} for k2, v2 in v1.items()} for k1, v1 in agg.items()}
        plain["__overall__"] = {k1: {k2: list(v2) for k2, v2 in v1.items()} for k1, v1 in overall.items()}
        plain["__generation__"] = {**counts, "failures": failures}
        json.dump(plain, f, ensure_ascii=False, indent=2)
    print(f"原始数据 -> {json_path}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="in_path", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    print(f"分析文件: {args.in_path}\n")
    analyze(args.in_path, args.out_dir)
