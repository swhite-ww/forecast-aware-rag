"""
06_ablation_b_class.py
====================================
B 类(多城市对比)消融实验:
对比 SystemC vs SystemC_CA(City-Aware Routing) 在 B 类问题上的表现。

新增的 B 类专用指标:
- city_coverage:           response 中提到的目标城市数 / 目标城市总数
- city_number_coverage:    response 中"城市名 ±50 字符内出现数字"的目标城市数 / 目标城市总数
                           (核心指标: 反映是否引用了具体的预测数字)
- retrieved_target_coverage: 检索到的预测文档覆盖了几个目标城市
- forecasts_per_city:       检索到的预测文档在目标城市间的分布

输出:
- data/results/ablation_b_<timestamp>.json   (详细结果)
- data/results/ablation_b_<timestamp>.md     (对比表)

用法:
    cd ~/rag_prototype
    python 06_ablation_b_class.py
    # 可选: 限定题号范围 / 跳过已有结果
    python 06_ablation_b_class.py --n 3       # 只跑前 3 道 B 题快速验证
    python 06_ablation_b_class.py --no-llm    # 只跑检索, 不调 LLM, 验证路由
"""
import argparse
import importlib.util
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

# ----------- 动态加载 03_systems.py (文件名以数字开头, 不能直接 import) -----------
ROOT = Path(__file__).parent

def _load_module(filename, mod_name):
    spec = importlib.util.spec_from_file_location(mod_name, ROOT / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

systems_mod = _load_module("03_systems.py", "systems_mod")
SystemC_ForecastRAG = systems_mod.SystemC_ForecastRAG
SystemC_CA_ForecastRAG = systems_mod.SystemC_CA_ForecastRAG
CITY_KEYWORDS = systems_mod.CITY_KEYWORDS
REGION_KEYWORDS = systems_mod.REGION_KEYWORDS
MULTI_CITY_HINTS = systems_mod.MULTI_CITY_HINTS

# test_queries.py 文件名合规, 直接 import
from test_queries import TEST_QUERIES  # noqa: E402
from query_metadata import carry_meta  # noqa: E402
from eval_guard import generation_failure  # noqa: E402
from run_meta import git_commit  # noqa: E402


# ============== B 类问题筛选 ==============
def filter_b_class(queries):
    """
    兼容多种标注方式:
    - 优先 category == 'B'
    - 否则 id 以 'B' 开头
    """
    out = []
    for q in queries:
        cat = q.get("category") or q.get("cat")
        qid = q.get("id", "")
        if cat == "B" or (isinstance(qid, str) and qid.upper().startswith("B")):
            out.append(q)
    return out


# ============== 城市检测 (与 systems 保持一致, 含区域+信号词兜底) ==============
def detect_target_cities(query_text):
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


# ============== B 类专用指标 ==============
def compute_b_metrics(query_text, response, retrieved_docs, target_cities):
    """
    target_cities: e.g. ["桂林市", "北海市"]
    """
    metrics = {
        "target_cities": list(target_cities),
        "n_target_cities": len(target_cities),
    }
    if not target_cities:
        # 不应该出现, B 类按定义都是多城市
        metrics.update({
            "city_coverage": None,
            "city_number_coverage": None,
            "retrieved_target_coverage": None,
        })
        return metrics

    # response-level: 城市覆盖
    resp = response or ""
    mentioned = []
    for c in target_cities:
        c_short = c.replace("市", "")
        if c_short in resp:
            mentioned.append(c)
    metrics["city_coverage"] = len(mentioned) / len(target_cities)
    metrics["mentioned_cities"] = mentioned

    # response-level: 城市名 ±50 字符内是否出现数字 (核心指标)
    cities_with_number = []
    for c in target_cities:
        c_short = c.replace("市", "")
        positions = [m.start() for m in re.finditer(re.escape(c_short), resp)]
        for pos in positions:
            window = resp[max(0, pos - 50): pos + len(c_short) + 50]
            # 排除单纯的"2026年""7月"等时间数字, 但保留任何数字仍是有信号的
            if re.search(r"\d", window):
                cities_with_number.append(c)
                break
    metrics["city_number_coverage"] = len(cities_with_number) / len(target_cities)
    metrics["cities_with_number"] = cities_with_number

    # retrieval-level: 检索到的预测文档覆盖了几个目标城市
    forecast_cities = [d["metadata"].get("city")
                       for d in retrieved_docs
                       if d["metadata"].get("type") == "forecast"]
    fc_counter = Counter(forecast_cities)
    target_in_retrieved = [c for c in target_cities if fc_counter.get(c, 0) > 0]
    metrics["retrieved_target_coverage"] = len(target_in_retrieved) / len(target_cities)
    metrics["n_forecasts_retrieved"] = len(forecast_cities)
    metrics["forecasts_per_target_city"] = {c: fc_counter.get(c, 0) for c in target_cities}
    metrics["forecasts_per_other_city"] = {c: n for c, n in fc_counter.items()
                                           if c not in target_cities}
    return metrics


# ============== 单题对比 ==============
def run_one_query(systems, q_item, no_llm=False, failed=None):
    """
    systems: dict[name -> system instance]
    返回每个系统的 response + 指标；failed 可收集逐系统生成失败清单。
    """
    query_text = q_item["query"]
    target_cities = detect_target_cities(query_text)

    out = {
        "id": q_item.get("id"),
        "category": q_item.get("category") or q_item.get("cat"),
        "query": query_text,
        "city_param": q_item.get("city"),
        "target_cities_detected": target_cities,
        **carry_meta(q_item),
        "systems": {},
    }

    if failed is None:
        failed = []
    for name, sys_obj in systems.items():
        try:
            if no_llm:
                # 只跑检索, 不调 LLM (验证路由策略)
                docs = sys_obj._retrieve_for_query(query_text, q_item.get("city"))
                response = ""
            else:
                res = sys_obj.answer(query_text, q_item.get("city"))
                response = res.get("response")
                reason = generation_failure({"response": response})
                if reason is None:
                    docs = res["retrieved_docs"]
        except Exception as e:
            if no_llm:
                raise
            reason = generation_failure({"error": str(e)})

        if not no_llm and reason is not None:
            failed.append({"id": q_item.get("id"), "system": name, "reason": reason})
            print(f"    [ERR] {q_item.get('id')} {name}: {reason}")
            continue

        m = compute_b_metrics(query_text, response, docs, target_cities)
        out["systems"][name] = {
            "response": response,
            "response_len": len(response),
            "n_retrieved": len(docs),
            "retrieved_summary": [
                {
                    "type": d["metadata"].get("type"),
                    "city": d["metadata"].get("city"),
                    "id": d["id"],
                }
                for d in docs
            ],
            "metrics": m,
        }
    return out


# ============== 汇总 ==============
def summarize(results, system_names):
    """对每个系统汇总平均指标"""
    summary = {}
    for name in system_names:
        recs = [r["systems"][name]["metrics"] for r in results
                if r["systems"][name]["metrics"].get("city_coverage") is not None]
        if not recs:
            summary[name] = {}
            continue
        n = len(recs)
        summary[name] = {
            "n_queries": n,
            "avg_city_coverage": sum(r["city_coverage"] for r in recs) / n,
            "avg_city_number_coverage": sum(r["city_number_coverage"] for r in recs) / n,
            "avg_retrieved_target_coverage": sum(r["retrieved_target_coverage"] for r in recs) / n,
            "avg_n_forecasts_retrieved": sum(r["n_forecasts_retrieved"] for r in recs) / n,
            # 完美命中: 城市数字覆盖 = 1.0
            "n_perfect_number_coverage": sum(1 for r in recs if r["city_number_coverage"] == 1.0),
            "rate_perfect_number_coverage": sum(1 for r in recs if r["city_number_coverage"] == 1.0) / n,
        }
        # 平均回答长度 (单独算, 不用 metrics)
        lens = [r["systems"][name]["response_len"]
                for r in results if r["systems"][name]["response_len"] > 0]
        if lens:
            summary[name]["avg_response_len"] = sum(lens) / len(lens)
    return summary


# ============== Markdown 输出 ==============
def to_markdown(results, summary, system_names, no_llm):
    lines = []
    lines.append(f"# B 类消融实验: City-Aware Retrieval Routing")
    lines.append(f"\n生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"\n问题数: {len(results)}  |  模式: {'仅检索' if no_llm else '完整 (含 LLM)'}\n")

    # -------- 总表 --------
    lines.append("## 1. 总体平均指标")
    lines.append("")
    headers = ["系统", "n", "city_cov", "city_num_cov ★", "ret_target_cov", "avg_fc_n"]
    if not no_llm:
        headers.insert(2, "resp_len")
    headers += ["perfect_rate"]
    lines.append("| " + " | ".join(headers) + " |")
    lines.append("|" + "|".join(["---"] * len(headers)) + "|")
    for name in system_names:
        s = summary.get(name, {})
        if not s:
            # 无有效题时无可报告均值，避免把失败后的空汇总展示为零分。
            lines.append("| " + " | ".join([name] + ["N/A"] * (len(headers) - 1)) + " |")
            continue
        row = [name, str(s.get("n_queries", "-"))]
        if not no_llm:
            row.append(f"{s.get('avg_response_len', 0):.0f}")
        row += [
            f"{s.get('avg_city_coverage', 0):.2f}",
            f"{s.get('avg_city_number_coverage', 0):.2f}",
            f"{s.get('avg_retrieved_target_coverage', 0):.2f}",
            f"{s.get('avg_n_forecasts_retrieved', 0):.1f}",
            f"{s.get('rate_perfect_number_coverage', 0):.2f}",
        ]
        lines.append("| " + " | ".join(row) + " |")
    lines.append("")
    lines.append("> ★ `city_num_cov` 是核心指标: 每个目标城市附近(±50字符)是否出现数字, ")
    lines.append("> 反映 response 是否真正引用了该城市的预测信号。")
    lines.append("> `perfect_rate` = 全部目标城市都命中数字的题目比例。")
    lines.append("")

    # -------- 逐题对比 --------
    lines.append("## 2. 逐题对比 (检索层)")
    lines.append("")
    lines.append("| ID | Query | 目标城市 | " +
                 " | ".join([f"{n}: 预测分布" for n in system_names]) + " |")
    lines.append("|" + "|".join(["---"] * (3 + len(system_names))) + "|")
    for r in results:
        targets = "/".join(c.replace("市", "") for c in r["target_cities_detected"])
        q_short = r["query"][:30].replace("|", "丨").replace("\n", " ")
        cells = [r["id"], q_short, targets or "-"]
        for name in system_names:
            m = r["systems"][name]["metrics"]
            dist = m.get("forecasts_per_target_city", {})
            other = m.get("forecasts_per_other_city", {})
            dist_str = ", ".join(f"{c.replace('市','')}:{n}" for c, n in dist.items())
            if other:
                dist_str += " (+其他: " + ", ".join(f"{c.replace('市','')}:{n}"
                                                    for c, n in other.items()) + ")"
            cells.append(dist_str or "-")
        lines.append("| " + " | ".join(cells) + " |")
    lines.append("")

    # -------- 逐题对比: response 指标 --------
    if not no_llm:
        lines.append("## 3. 逐题对比 (response 指标)")
        lines.append("")
        lines.append("| ID | 目标城市 | " +
                     " | ".join([f"{n}: city_cov / num_cov"
                                 for n in system_names]) + " |")
        lines.append("|" + "|".join(["---"] * (2 + len(system_names))) + "|")
        for r in results:
            targets = "/".join(c.replace("市", "") for c in r["target_cities_detected"])
            cells = [r["id"], targets or "-"]
            for name in system_names:
                m = r["systems"][name]["metrics"]
                cells.append(f"{m.get('city_coverage', 0):.2f} / {m.get('city_number_coverage', 0):.2f}")
            lines.append("| " + " | ".join(cells) + " |")
        lines.append("")

    # -------- 关键提升 --------
    if len(system_names) == 2 and "SystemC_ForecastRAG" in summary and "SystemC_CA_ForecastRAG" in summary:
        s_base = summary["SystemC_ForecastRAG"]
        s_ca = summary["SystemC_CA_ForecastRAG"]
        if s_base and s_ca:
            lines.append("## 4. City-Aware 带来的提升")
            lines.append("")
            def _delta(k):
                a = s_ca.get(k, 0)
                b = s_base.get(k, 0)
                return a - b, (a - b) / b * 100 if b else float("inf")
            for k, label in [
                ("avg_city_coverage", "city_coverage"),
                ("avg_city_number_coverage", "city_number_coverage ★"),
                ("avg_retrieved_target_coverage", "retrieved_target_coverage"),
                ("rate_perfect_number_coverage", "perfect_rate"),
            ]:
                d, pct = _delta(k)
                arrow = "↑" if d > 0 else ("↓" if d < 0 else "—")
                pct_str = f"{pct:+.1f}%" if pct != float('inf') else "∞"
                lines.append(f"- **{label}**: {s_base.get(k,0):.3f} → {s_ca.get(k,0):.3f}  {arrow} ({pct_str})")
            lines.append("")

    return "\n".join(lines)


# ============== 主流程 ==============
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=None,
                    help="只跑前 N 道 B 题 (调试用)")
    ap.add_argument("--no-llm", action="store_true",
                    help="只跑检索环节, 不调用 LLM (快速验证路由)")
    ap.add_argument("--out-dir", type=str, default="data/results")
    ap.add_argument("--run-id", type=int, default=None)
    args = ap.parse_args()
    commit = git_commit()

    # 1. 选 B 类
    b_queries = filter_b_class(TEST_QUERIES)
    if args.n:
        b_queries = b_queries[: args.n]
    print(f"[INFO] B 类问题数: {len(b_queries)}  |  no-llm: {args.no_llm}")
    if not b_queries:
        print("[ERR] 未找到 B 类问题, 请检查 test_queries.py 的 category/id 标注")
        sys.exit(1)

    # 关键: B 类按定义是多城市对比, 强制忽略 city 字段。
    # 否则若 city 被填成具体城市, retrieve_city_aware 的 city_filter 分支
    # 会优先触发并退化为 retrieve_balanced, 多城市路由永远不会执行,
    # SystemC 与 SystemC_CA 输出会完全一致, 消融实验静默失效。
    overrides = 0
    for q in b_queries:
        if q.get("city"):
            print(f"  [override] {q.get('id')} city={q.get('city')!r} -> None")
            q["city"] = None
            overrides += 1
    if overrides:
        print(f"[INFO] 强制将 {overrides} 道 B 题的 city 字段置 None (多城市对比定义)")

    # 2. 实例化系统
    print("[INFO] 实例化 SystemC ...")
    sys_c = SystemC_ForecastRAG()
    print("[INFO] 实例化 SystemC_CA ...")
    sys_ca = SystemC_CA_ForecastRAG()
    systems = {
        "SystemC_ForecastRAG": sys_c,
        "SystemC_CA_ForecastRAG": sys_ca,
    }
    system_names = list(systems.keys())

    # 3. 跑题
    results = []
    failed = []
    for i, q in enumerate(b_queries, 1):
        print(f"\n[{i}/{len(b_queries)}] {q.get('id')} | {q['query'][:40]}...")
        query_failed = []
        r = run_one_query(systems, q, no_llm=args.no_llm, failed=query_failed)
        failed.extend(query_failed)
        if query_failed:
            continue
        results.append(r)
        # 即时打印关键对比
        for name in system_names:
            m = r["systems"][name]["metrics"]
            dist = m.get("forecasts_per_target_city", {})
            dist_str = ", ".join(f"{c.replace('市','')}:{n}" for c, n in dist.items())
            cn_cov = m.get("city_number_coverage", 0) or 0
            print(f"    {name:30s}  target_dist=[{dist_str}]  num_cov={cn_cov:.2f}")

    # 4. 汇总
    summary = summarize(results, system_names)

    # 5. 输出
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    suffix = "_noLLM" if args.no_llm else ""
    json_path = out_dir / f"ablation_b_{ts}{suffix}.json"
    md_path = out_dir / f"ablation_b_{ts}{suffix}.md"

    n_gen_failed = len({item["id"] for item in failed})
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({
            "config": {
                "no_llm": args.no_llm,
                "n_queries": len(results),
                "system_names": system_names,
                "run_id": args.run_id,
                "git_commit": commit,
                "n_queries_planned": len(b_queries),
                "n_queries_valid": len(results),
                "n_gen_failed": n_gen_failed,
                "failed": failed,
            },
            "summary": summary,
            "results": results,
        }, f, ensure_ascii=False, indent=2)

    md = to_markdown(results, summary, system_names, args.no_llm)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md)

    print(f"\n[OK] JSON: {json_path}")
    print(f"[OK] MD:   {md_path}")

    # 6. 终端简报
    print("\n" + "=" * 60)
    print("汇总")
    print("=" * 60)
    for name in system_names:
        s = summary.get(name, {})
        print(f"\n{name}")
        for k in ["avg_city_coverage", "avg_city_number_coverage",
                  "avg_retrieved_target_coverage", "rate_perfect_number_coverage",
                  "avg_n_forecasts_retrieved", "avg_response_len"]:
            if k in s:
                print(f"  {k:35s} = {s[k]:.3f}")

    if n_gen_failed > 0:
        print("生成失败清单:", json.dumps(failed, ensure_ascii=False))
        sys.exit(2)


if __name__ == "__main__":
    main()
