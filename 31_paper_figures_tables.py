#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""T14：只读冻结产物，生成论文矢量图与 LaTeX 表（零 API、CPU）。

无参数生成全部；--only fig2,tab4 仅限制输出，仍执行完整台账自检。
所有输入均为下列显式白名单，不跟随 JSON 中的路径，不扫描最新文件。
先验证全部数据与 EXPECTED，再创建输出目录；台账冲突不得绕过。
"""
import argparse
import ast
import hashlib
import json
import math
import subprocess
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from pathlib import Path


ROOT = Path(__file__).resolve().parent
QUERY_FILE = "test_queries.py"
MANIFEST = "data/query_pool/R13_finalize/change_manifest.json"
REFERENCES = "data/results/R13_queryset_finalize/20261009T092935Z/reference_contexts.json"
VH_FILES = {
    "strict": (
        "data/results/R14_main/run1/eval/08/main/v3_strict_20261010_122553.json",
        "data/results/R14_main/run2/eval/08/main/v3_strict_20261010_122616.json",
        "data/results/R14_main/run3/eval/08/main/v3_strict_20261010_122639.json",
    ),
    "medium": (
        "data/results/R14_main/run1/eval/08/medium/v3_strict_20261010_122554.json",
        "data/results/R14_main/run2/eval/08/medium/v3_strict_20261010_122617.json",
        "data/results/R14_main/run3/eval/08/medium/v3_strict_20261010_122641.json",
    ),
    "loose": (
        "data/results/R14_main/run1/eval/08/loose/v3_strict_20261010_122556.json",
        "data/results/R14_main/run2/eval/08/loose/v3_strict_20261010_122619.json",
        "data/results/R14_main/run3/eval/08/loose/v3_strict_20261010_122818.json",
    ),
}
ROUTING_FILES = (
    "data/results/R14_main/run1/ablation_b_20261010_115319.json",
    "data/results/R14_main/run2/ablation_b_20261010_115346.json",
    "data/results/R14_main/run3/ablation_b_20261010_122001.json",
)
ROUTING_STRICT_FILES = (
    "data/results/R14_main/run1/eval/07/ablation_b_20261010_115319_strict.json",
    "data/results/R14_main/run2/eval/07/ablation_b_20261010_115346_strict.json",
    "data/results/R14_main/run3/eval/07/ablation_b_20261010_122001_strict.json",
)
JUDGE_FILES = (
    "data/results/R21_judge_v12/run1/judge_run1_qwenmax_20261026_010334.json",
    "data/results/R21_judge_v12/run2/judge_run2_qwenmax_20261026_013705.json",
    "data/results/R21_judge_v12/run3/judge_run3_qwenmax_20261026_013706.json",
)
FORECAST_FILES = ("data/forecasts.json",)
# 第 4 节敏感性协议正文的扰动幅度句（三档 k × 三个种子），顺序 k10 s1–3、k30 s1–3、k70 s1–3。
NOISE_FILES = tuple(f"data/results/R15_sensitivity/noise_inputs/forecasts_noise_k{k}_seed{s}.json"
                    for k in ("10", "30", "70") for s in (1, 2, 3))
SENSITIVITY = "data/results/R15_sensitivity/summary.json"
GOLD = "data/results/R16_bc_extract/gold_da_summary.json"
RAGAS = "data/results/R18_ragas_full/main/ragas_qwenmax_116q_20261014_125640.json"
CONTEXT = "data/results/R18_ragas_full/context/context_metrics_20261014_132826.json"
ROUTING_RECALL = "data/results/R18_ragas_full/ablation_recall/context_metrics_20261014_132841.json"
SIGNIFICANCE = "data/results/R19_significance/existing/significance.json"
JUDGE_SIGNIFICANCE = "data/results/R21_judge_v12/significance_judge/significance.json"
OLD_JUDGE_SIGNIFICANCE = "data/results/R20_judge_full/significance_judge/significance.json"
HUMAN = "data/results/R22_human_agreement/agreement/agreement.json"
HUMAN_SIGNIFICANCE = "data/results/R22_human_agreement/significance_human/significance.json"
GRID = "data/results/R14_main/run2/eval/19/vh_robustness_20261010_122622.json"
EXTRACTOR_FILES = (
    "data/results/R16_bc_extract/checks_test1/check_test1_new.json",
    "data/results/R16_bc_extract/checks_test2/check_test2_new.json",
)
INPUT_FILES = (
    QUERY_FILE, MANIFEST, REFERENCES, SENSITIVITY, GOLD, RAGAS, CONTEXT,
    ROUTING_RECALL, SIGNIFICANCE, JUDGE_SIGNIFICANCE, OLD_JUDGE_SIGNIFICANCE,
    HUMAN, HUMAN_SIGNIFICANCE, GRID,
    *FORECAST_FILES, *NOISE_FILES, *ROUTING_FILES, *ROUTING_STRICT_FILES, *JUDGE_FILES,
    *EXTRACTOR_FILES, *(p for paths in VH_FILES.values() for p in paths),
)

A = "SystemA_PureLLM"
B = "SystemB_StaticRAG"
BP = "SystemBplus_AdvancedRAG"
OURS = "SystemC_CA_ForecastRAG"
NO_ROUTING = "SystemC_ForecastRAG"
SYSTEMS = (A, B, BP, OURS)
SYSTEM_LABELS = {
    A: "Pure-LLM", B: "Static-RAG", BP: "Advanced-RAG",
    OURS: "Forecast-aware RAG (Ours)", NO_ROUTING: "w/o routing",
}
COMPARISON_LABELS = {**SYSTEM_LABELS, OURS: "Ours",
                     "strict": "strict", "medium": "medium", "loose": "loose"}
CATEGORIES = tuple("ABCDEF")
ORIGINS = {
    "author_constructed": "author-constructed", "seed_real": "real-seed",
    "controlled_expansion": "controlled-expansion", "dureader": "DuReader",
}
DIMENSIONS = {
    "temporal_specificity": "D1 temporal specificity",
    "boundary_honesty": "D2 boundary honesty",
    "overall_value": "D3 overall value",
}
METRIC_LABELS = {**DIMENSIONS, "faithfulness": "faithfulness",
                 "answer_relevancy": "answer relevancy",
                 "value_hit_rate": "value_hit", "city_value_hit_rate": "city_value_hit"}
CITIES = {"桂林市": "Guilin", "北海市": "Beihai", "南宁市": "Nanning"}
SEASONS = {"高峰期": "peak", "次高峰": "sub-peak",
           "平季": "regular", "淡季": "off-season"}  # 12/05：与正文 3.2 节季节标签一致
LEVELS = ("0", "10", "30", "70")
LEVEL_LABELS = ("clean", "0.1", "0.3", "0.7")
GOLD_LEVELS = ("clean", "k10", "k30", "k70")
# Okabe–Ito；系统颜色在所有图中固定，分布图的轮廓和刻度使用系统色。
PALETTE = ("#000000", "#E69F00", "#56B4E9", "#009E73",
           "#F0E442", "#0072B2", "#D55E00", "#CC79A7")
SYSTEM_COLORS = {A: PALETTE[0], B: PALETTE[1], BP: PALETTE[5],
                 OURS: PALETTE[3], NO_ROUTING: PALETTE[7]}
FIGURE_WIDTH_MM = {"fig2": 174, "fig3": 174, "fig4": 84,
                   "fig6": 174, "figA1": 174}
OUTPUT_NAMES = {
    "fig2": "fig2_forecasts.pdf", "fig3": "fig3_valuehit_prompt.pdf",
    "fig4": "fig4_sensitivity.pdf",
    "fig6": "fig6_judge_dist.pdf", "figA1": "figA1_vh_grid.pdf",
    "tab2": "tab2_queryset.tex", "tab4": "tab4_main.tex",
    "tab5": "tab5_ablation.tex", "tab6": "tab6_sensitivity.tex",
    "tab7": "tab7_human.tex", "tabA1": "tabA1_e3c.tex",
    "tabA2": "tabA2_r20_r21.tex", "tabA3": "tabA3_extractor.tex",
    "tab8": "tab8_significance.tex",
}
# 定义性空缺逐项列明，不以通用 None -> 0/--- 掩盖数据异常。
DEFINED_ABSENCES = {
    (A, "value_hit"): "a", (B, "value_hit"): "a", (BP, "value_hit"): "a",
    (A, "faithfulness"): "b", (A, "context_precision"): "b",
    (A, "context_recall"): "b",
}
# 图 3 的冻结六类均有定义、均有字段；不得自动跳过缺失类别。
UNSCORABLE_VH_CATEGORIES = ()
# judge 原始 null 按任务的 Fig. 6 / Table 4 特例排除并显式报告。
FORCED_NULL_DIMENSION = "temporal_specificity"
FORCED_NULL_CATEGORIES = ("D", "E")

# 每个叶子为一个自检量；浮点数一律以台账三位小数 ROUND_HALF_UP 比较。
# 元组字段顺序见调用处；43/60、41/78 是按题等权均值的约分表示，非样本量。
# BP precision 原值 0.5694588122373054：MEMO_R18/PROJECT_STATE/素材台账的 0.570 系 0.5695 二次舍入所致，按原值取 0.569。
EXPECTED = {
    "vh_main_runs": (0.737, 0.750, 0.754),
    "vh_prompt_means": (0.747, 0.760, 0.694),
    "routing_coverage": (0.949, 1.000),
    "routing_recall": (0.526, 0.526),
    "routing_recall_fraction": (41, 78, 41, 78),
    "ragas_faithfulness": (0.643, 0.597, 0.718),
    "ragas_relevancy": (0.386, 0.154, 0.148, 0.522),
    "context_precision": (0.586, 0.569, 0.667),
    "context_recall": 0.717,
    "context_recall_fraction": (43, 60),
    "P1": (0.704, 0.544, 0.881, 80, 54),
    "N1": (-0.012, -0.123, 0.086, 27, 27),
    "E3a": (0.475, 80, 54),
    "E3b": (0.696, 80, 54),
    "E3d": (-0.191, -0.395, 0.004, 116, 90),
    "E3c": (1.343, 1.085, 1.593, 67, 51),
    "E1a": (0.076, 0.027, 0.124),
    "E1b": (0.121, 0.073, 0.168),
    "E1c": (0.368, 0.274, 0.461),
    "E1d": (0.374, 0.283, 0.466),
    "E2a": (-0.053, -0.124, 0.017),
    "E2b": (0.012, -0.039, 0.063),
    "E2c": (0.004, -0.046, 0.051),
    "a_da_clean": (1.000, 0.857, 0.522, 0.298),
    "a_da_follow_nine": (1.000, 1.000, 1.000, 1.000, 1.000, 1.000,
                         1.000, 1.000, 1.000),
    "a_n_scored_nine": 250,
    "overall_vh_noise": (0.747, 0.721, 0.682, 0.743),
    "a_vh_noise": (0.870, 0.824, 0.815, 0.870),
    "gold_b_counts": (22, 29, 5, 11, 0, 11, 0, 12),
    "gold_c_counts": (41, 44, 8, 11, 2, 12, 1, 16),
    "human_alpha": (-0.088, -0.014, 0.379),
    "human_d3_rho_n": (0.280, 120),
    "query_categories": (36, 26, 18, 15, 12, 9),
    "query_origins": (48, 31, 26, 11),
    "query_total": 116,
    "r20_diffs": (0.708, -0.086, 0.533, 0.671, 1.285, -0.161),
    "extractor_agreement": (36, 41, 35, 40),
    "grid_run2_loose_range": (0.601, 0.724),
    # 扰动后月度值相对干净值的平均绝对相对偏离、季节标签改变条数（/36）；正文 4.4–4.7% 等取自此处。
    "noise_mean_abs_dev": (0.044, 0.046, 0.047, 0.132, 0.138, 0.143, 0.307, 0.327, 0.344),
    "noise_season_changes": (5, 6, 5, 15, 17, 21, 24, 24, 27),
}


def require(condition, source, message):
    if not condition:
        raise ValueError(f"{source}: {message}")


def finite(value, source):
    require(isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value), source, "数值缺失、null 或非有限数")
    return value


def mean(values, source):
    require(len(values) > 0, source, "均值分母为零")
    return sum(finite(v, source) for v in values) / len(values)


def fmt(value, digits=3):
    finite(value, "格式化")
    return str(Decimal(str(value)).quantize(Decimal(1).scaleb(-digits),
                                          rounding=ROUND_HALF_UP))


def p_text(value, latex=True):
    finite(value, "p 值")
    require(0 <= value <= 1, "p 值", "超出 [0, 1]")
    return (r"$<$0.001" if latex else "<0.001") if value < 0.001 else fmt(value)


class Source:
    """携带来源的严格字段访问；缺失与 null 均报文件:字段。"""

    def __init__(self, path, data):
        self.path = path
        self.data = data

    def location(self, *keys):
        return self.path + ":" + ".".join(map(str, keys))

    def at(self, *keys, nullable=False):
        value = self.data
        try:
            for key in keys:
                value = value[key]
        except (KeyError, IndexError, TypeError) as exc:
            raise ValueError(f"{self.location(*keys)}: 所需字段不存在") from exc
        require(nullable or value is not None, self.location(*keys), "所需字段为 null")
        return value

    def num(self, *keys):
        return finite(self.at(*keys), self.location(*keys))


class Ledger:
    def __init__(self):
        self.checked = set()
        self.count = 0

    def check(self, name, actual, sources):
        require(name in EXPECTED and name not in self.checked, name, "台账项未知或重复")
        expected = EXPECTED[name]
        want = expected if isinstance(expected, tuple) else (expected,)
        got = actual if isinstance(actual, (list, tuple)) else (actual,)
        require(len(want) == len(got) == len(sources), name, "台账值/来源条数不一致")
        for index, (e, a, source) in enumerate(zip(want, got, sources)):
            finite(a, source)
            ok = (type(a) is int and a == e) if type(e) is int else fmt(a) == fmt(e)
            if not ok:
                message = (f"EXPECTED_CHECK_FAILED 量名={name}[{index}] "
                           f"期望={e} 实得={a} 来源={source}")
                print(message, flush=True)
                raise ValueError(message)
            self.count += 1
        self.checked.add(name)

    def finish(self):
        require(self.checked == set(EXPECTED), "EXPECTED", "存在未核对的台账项")
        print(f"EXPECTED_CHECK_OK n={self.count}", flush=True)


def load_inputs():
    sources, hashes = {}, {}
    for path in INPUT_FILES:
        raw = (ROOT / path).read_bytes()
        hashes[path] = hashlib.sha256(raw).hexdigest()
        if path == QUERY_FILE:
            # 只解析数据字面量，不执行项目模块，避免 import 的副作用和缓存写入。
            tree = ast.parse(raw.decode("utf-8"), filename=path)
            assignments = [node for node in tree.body if isinstance(node, ast.Assign)
                           and any(isinstance(t, ast.Name) and t.id == "TEST_QUERIES"
                                   for t in node.targets)]
            require(len(assignments) == 1, path, "TEST_QUERIES 必须是唯一字面量赋值")
            data = ast.literal_eval(assignments[0].value)
        else:
            data = json.loads(raw)
        if path == HUMAN_SIGNIFICANCE:
            # 只保留 S1 的符号与 n；不让人工效应量、区间或 p 进入绘表数据结构。
            doc = Source(path, data)
            matches = [i for i, row in enumerate(doc.at("results"))
                       if row["test_id"] == "S1"]
            require(len(matches) == 1, path, "S1 必须唯一")
            index = matches[0]
            signs = {}
            for evaluator in ("1", "2", "3"):
                value = doc.num("results", index, "per_run_diff", evaluator)
                signs[evaluator] = "+" if value > 0 else ("−" if value < 0 else "0")
            data = {"signs": signs,
                    "n_questions": doc.num("results", index, "n_questions"),
                    "n_families": doc.num("results", index, "n_families")}
        if path == HUMAN:
            doc = Source(path, data)
            # 不使用 paper_table、人工精确均值或 alpha_four。
            data = {dim: {"alpha_three": doc.at("descriptions", "dimensions", dim, "alpha_three"),
                          "spearman": doc.at("descriptions", "dimensions", dim, "spearman")}
                    for dim in DIMENSIONS}
        sources[path] = Source(path, data)
    return sources, hashes


def check_ids(rows, key, expected_ids, source):
    require(isinstance(rows, list), source, "观测容器不是列表")
    ids = [row[key] for row in rows]
    require(len(ids) == len(expected_ids) and set(ids) == set(expected_ids),
            source, "题号缺失、重复或条数与预期不符")


def build_queries(sources, ledger):
    queries = sources[QUERY_FILE].data
    require(len(queries) == 116, QUERY_FILE, "应为 116 题")
    by_id = {q["id"]: q for q in queries}
    require(len(by_id) == 116, QUERY_FILE, "题号重复")
    manifest = sources[MANIFEST]
    entries = manifest.at("entries")
    check_ids(entries, "formal_id", by_id, MANIFEST + ":entries")
    canonical = json.dumps(queries, ensure_ascii=False, sort_keys=True,
                           separators=(",", ":")).encode("utf-8")
    require(hashlib.sha256(canonical).hexdigest() == manifest.at("queryset_sha256"),
            MANIFEST, "正式题集规范化 sha256 不符")
    for row in entries:
        q = by_id[row["formal_id"]]
        require(q["origin"] == row["origin"] and q["origin"] in ORIGINS,
                MANIFEST + ":entries.origin", "来源字段与正式题集冲突")
        require(q["category"] in CATEGORIES, QUERY_FILE, "未知题型")
    counts = Counter((q["category"], q["origin"]) for q in queries)
    ledger.check("query_categories", [sum(counts[c, o] for o in ORIGINS) for c in CATEGORIES],
                 [QUERY_FILE + f":TEST_QUERIES[].category={c}" for c in CATEGORIES])
    ledger.check("query_origins", [sum(counts[c, o] for c in CATEGORIES) for o in ORIGINS],
                 [QUERY_FILE + f":TEST_QUERIES[].origin={o}; " + MANIFEST + ":entries.origin"
                  for o in ORIGINS])
    ledger.check("query_total", len(queries), [QUERY_FILE + ":TEST_QUERIES"])
    return by_id, counts


def build_value_hit(sources, queries, ledger):
    output = {}
    for prompt, paths in VH_FILES.items():
        output[prompt] = {cat: [] for cat in ("overall", *CATEGORIES)}
        for path in paths:
            doc = sources[path]
            rows = doc.at("results")
            check_ids(rows, "id", queries, doc.location("results"))
            require(doc.num("summary", "n_overall") == 116, path, "n_overall 不符")
            systems = SYSTEMS if prompt == "strict" else (A, B, OURS)
            require(set(doc.at("system_names")) == set(systems), path, "系统列表不符")
            for system in systems:
                require(doc.num("summary", "n_valid", system) == 116
                        and doc.num("summary", "n_gen_failed", system) == 0,
                        path, "严格评分存在失败或缺失")
                for index, row in enumerate(rows):
                    require(row["category"] == queries[row["id"]]["category"], path, "题型不符")
                    doc.num("results", index, "systems", system, "value_hit_rate")
                doc.num("summary", "overall", system, "value_hit_rate")
            for cat in ("overall", *CATEGORIES):
                keys = ("summary", "overall", OURS, "value_hit_rate") if cat == "overall" else (
                    "summary", "by_category", cat, OURS, "value_hit_rate")
                output[prompt][cat].append(doc.num(*keys))
            for cat in CATEGORIES:
                require(doc.num("summary", "n_by_category", cat)
                        == sum(q["category"] == cat for q in queries.values()), path, "题型计数不符")
            # 定义性零值在表中屏蔽，但仍检查其无预测文档的依据。
            if prompt == "strict":
                for system in (A, B, BP):
                    require(doc.num("summary", "overall", system, "n_forecasts") == 0
                            and doc.num("summary", "overall", system, "value_hit_rate") == 0,
                            path, "无预测文档基线的定义性零值不成立")
    ledger.check("vh_main_runs", output["strict"]["overall"],
                 [p + ":summary.overall." + OURS + ".value_hit_rate" for p in VH_FILES["strict"]])
    ledger.check("vh_prompt_means", [mean(output[p]["overall"], p) for p in VH_FILES],
                 ["; ".join(paths) + ":summary.overall." + OURS + ".value_hit_rate (run mean)"
                  for paths in VH_FILES.values()])
    return output


def recall_fraction(doc, system, reference_ids):
    """按题等权精确分数均值；约分结果绝不冒充 pooled 文档命中计数。"""
    values = []
    for qid in reference_ids:
        base = ("per_question", system, qid)
        n_refs = doc.num(*base, "n_refs")
        hits = doc.at(*base, "ref_hit_ids")
        misses = doc.at(*base, "ref_miss_ids")
        require(type(n_refs) is int and n_refs > 0 and len(hits) + len(misses) == n_refs,
                doc.location(*base), "reference 数量不符")
        require(doc.at(*base, "recall_capped") is False, doc.location(*base), "出现未预期 capped 题")
        value = Fraction(len(hits), n_refs)
        require(math.isclose(float(value), doc.num(*base, "context_recall"), abs_tol=1e-12),
                doc.location(*base), "逐题 recall 与已冻结命中计数不符")
        values.append(value)
    require(values, doc.path, "recall 有效题为空")
    value = sum(values, Fraction(0)) / len(values)
    require(math.isclose(float(value), doc.num("summary", system, "context_recall", "overall"),
                         abs_tol=1e-12), doc.path, "recall 按题均值与汇总不符")
    return value


def build_routing(sources, queries, ledger):
    ids = {qid for qid, q in queries.items() if q["category"] == "B"}
    output = {s: {"coverage": [], "vh": []} for s in (NO_ROUTING, OURS)}
    for raw_path, strict_path in zip(ROUTING_FILES, ROUTING_STRICT_FILES):
        raw, strict = sources[raw_path], sources[strict_path]
        check_ids(raw.at("results"), "id", ids, raw_path)
        check_ids(strict.at("strict_results"), "id", ids, strict_path)
        for system in output:
            require(strict.num("summary", "n_valid", system) == 26
                    and strict.num("summary", "n_gen_failed", system) == 0,
                    strict_path, "路由消融失败或缺失")
            coverage = raw.num("summary", system, "avg_retrieved_target_coverage")
            output[system]["coverage"].append(coverage)
            scores = [strict.num("strict_results", i, "systems", system, "city_value_hit_rate")
                      for i in range(26)]
            output[system]["vh"].append(mean(scores, strict_path))
    recall = sources[ROUTING_RECALL]
    fractions = []
    for system in output:
        require(set(recall.at("per_question", system)) == ids, ROUTING_RECALL, "recall 题号不符")
        require(recall.num("summary", system, "context_recall", "n") == 26,
                ROUTING_RECALL, "recall n 不符")
        fraction = recall_fraction(recall, system, ids)
        fractions.extend((fraction.numerator, fraction.denominator))
        output[system]["recall"] = recall.num("summary", system, "context_recall", "overall")
    ledger.check("routing_coverage", [mean(output[s]["coverage"], s) for s in output],
                 ["; ".join(ROUTING_FILES) + f":summary.{s}.avg_retrieved_target_coverage" for s in output])
    ledger.check("routing_recall", [output[s]["recall"] for s in output],
                 [ROUTING_RECALL + f":summary.{s}.context_recall.overall" for s in output])
    ledger.check("routing_recall_fraction", fractions,
                 [ROUTING_RECALL + ":per_question.*.{n_refs,ref_hit_ids}, equal-question mean"] * 4)
    return output


def build_ragas(sources, queries, ledger):
    main, context = sources[RAGAS], sources[CONTEXT]
    refs = sources[REFERENCES].data
    require(len(refs) == 70 and set(refs) <= set(queries), REFERENCES, "reference 应覆盖 70 题")
    output = {}
    for system in SYSTEMS:
        check_ids(main.at("per_question", system), "query_id", queries, RAGAS)
        output[system] = {}
        for metric in ("faithfulness", "answer_relevancy"):
            if (system, metric) in DEFINED_ABSENCES:
                continue
            require(main.num("summary", system, "n_failed", metric) == 0, RAGAS, "RAGAS 失败")
            for i in range(116):
                main.num("per_question", system, i, metric)
            output[system][metric] = main.num("summary", system, metric)
        if system == A:
            continue
        require(set(context.at("per_question", system)) == set(queries), CONTEXT, "题号不符")
        for metric, n in (("context_precision", 116), ("context_recall", 70)):
            require(context.num("summary", system, metric, "n") == n, CONTEXT, "指标 n 不符")
            for qid in (queries if metric == "context_precision" else refs):
                context.num("per_question", system, qid, metric)
            output[system][metric] = context.num("summary", system, metric, "overall")
        if system in (B, BP):
            require(output[system]["context_recall"] == 0, CONTEXT, "设计性零 recall 不符")
    fraction = recall_fraction(context, OURS, refs)
    ledger.check("ragas_faithfulness", [output[s]["faithfulness"] for s in (B, BP, OURS)],
                 [RAGAS + f":summary.{s}.faithfulness" for s in (B, BP, OURS)])
    ledger.check("ragas_relevancy", [output[s]["answer_relevancy"] for s in SYSTEMS],
                 [RAGAS + f":summary.{s}.answer_relevancy" for s in SYSTEMS])
    ledger.check("context_recall", output[OURS]["context_recall"],
                 [CONTEXT + f":summary.{OURS}.context_recall.overall"])
    ledger.check("context_recall_fraction", (fraction.numerator, fraction.denominator),
                 [CONTEXT + f":per_question.{OURS}.{{n_refs,ref_hit_ids}}, equal-question mean"] * 2)
    # 取冻结 overall 原值按三位舍入比对，不用 by_category 加权结果替换。
    ledger.check("context_precision", [output[s]["context_precision"] for s in (B, BP, OURS)],
                 [CONTEXT + f":summary.{s}.context_precision.overall" for s in (B, BP, OURS)])
    return output


def build_significance(sources, ledger):
    output = {}
    for path, expected_rows in ((SIGNIFICANCE, 7), (JUDGE_SIGNIFICANCE, 8),
                                (OLD_JUDGE_SIGNIFICANCE, 8)):
        doc = sources[path]
        rows = doc.at("results")
        require(len(rows) == expected_rows, path, "检验条数不符")
        mapping = {r["test_id"]: i for i, r in enumerate(rows)}
        require(len(mapping) == expected_rows, path, "检验编号重复")
        # 显式选择，不使用文件中的 F 类描述性检验。
        selected = (("E1a", "E1b", "E1c", "E1d", "E2a", "E2b", "E2c")
                    if path == SIGNIFICANCE else ("P1", "N1", "E3a", "E3b", "E3c", "E3d"))
        output[path] = {}
        for test_id in selected:
            require(test_id in mapping, path, f"缺少 {test_id}")
            i = mapping[test_id]
            # R20 只取附录描述性对照所需字段，不读取其 CI/p 用于正式推断。
            fields = ("mean_diff",) if path == OLD_JUDGE_SIGNIFICANCE else (
                "mean_diff", "ci_low", "ci_high", "n_questions", "n_families", "n_dropped_null", "p_raw")
            row = {key: doc.num("results", i, key) for key in fields}
            for key in ("comparison", "metric", "categories"):
                row[key] = doc.at("results", i, key)
            require(len(row["comparison"]) == 2 and all(s in COMPARISON_LABELS for s in row["comparison"]),
                    path, "比较方向或系统名未知")
            require(row["metric"] in METRIC_LABELS, path, "未知指标")
            if path != OLD_JUDGE_SIGNIFICANCE:
                require(row["ci_low"] <= row["mean_diff"] <= row["ci_high"], path, "区间不包含点估计")
                # P1/N1 的 p_holm 在冻结文件中定义为空；图中明确使用 p_raw。
                if test_id not in ("P1", "N1"):
                    row["p_holm"] = doc.num("results", i, "p_holm")
                require(len(doc.at("results", i, "question_ids")) == row["n_questions"], path, "检验 n 不符")
                if test_id in ("E3a", "E3b"):
                    check_fields = ("mean_diff", "n_questions", "n_families")
                elif path == SIGNIFICANCE:
                    check_fields = ("mean_diff", "ci_low", "ci_high")
                else:
                    check_fields = ("mean_diff", "ci_low", "ci_high", "n_questions", "n_families")
                ledger.check(test_id, [row[k] for k in check_fields],
                             [doc.location("results", i, k) for k in check_fields])
            output[path][test_id] = row
        if path == OLD_JUDGE_SIGNIFICANCE:
            ledger.check("r20_diffs", [output[path][t]["mean_diff"] for t in selected],
                         [doc.location("results", mapping[t], "mean_diff") for t in selected])
    return output


def build_judge(sources, queries):
    # 每题先平均有效运行，再对题等权；分布则计所有有效原始评分。
    output = {s: {d: {"scores_by_question": {q: [] for q in queries},
                       "counts": Counter(), "forced": 0, "unexpected": 0}
                  for d in DIMENSIONS} for s in SYSTEMS}
    for path in JUDGE_FILES:
        doc = sources[path]
        require(doc.at("meta", "rubric_version") == "v1.2"
                and doc.at("meta", "judge") == "qwen-max", path, "judge 版本不符")
        rows = doc.at("rows")
        require(len(rows) == 464, path, "应为 464 条 judge 评分")
        seen = set()
        n_forced, n_unexpected_rows = 0, 0
        for i, row in enumerate(rows):
            qid, system = doc.at("rows", i, "id"), doc.at("rows", i, "system")
            require(qid in queries and system in SYSTEMS and (qid, system) not in seen,
                    path, "judge 题号/系统未知或重复")
            seen.add((qid, system))
            require(doc.at("rows", i, "category") == queries[qid]["category"], path, "judge 题型不符")
            require(doc.at("rows", i, "error", nullable=True) is None, path, "judge 存在评估失败")
            forced = doc.at("rows", i, "forced_null")
            unexpected = doc.at("rows", i, "unexpected_null")
            require(type(forced) is bool and forced == (queries[qid]["category"] in FORCED_NULL_CATEGORIES),
                    path, "forced_null 与定义不符")
            require(isinstance(unexpected, list) and len(set(unexpected)) == len(unexpected)
                    and set(unexpected) <= set(DIMENSIONS), path, "unexpected_null 标记非法")
            n_forced += int(forced)
            n_unexpected_rows += int(bool(unexpected))
            for dim in DIMENSIONS:
                value = doc.at("rows", i, "scores", dim, nullable=True)
                cell = output[system][dim]
                forced_dim = forced and dim == FORCED_NULL_DIMENSION
                if value is None:
                    require(forced_dim != (dim in unexpected), doc.location("rows", i, "scores", dim),
                            "null 无对应标记或两类标记重叠")
                    cell["forced" if forced_dim else "unexpected"] += 1
                else:
                    require(type(value) is int and 1 <= value <= 5 and not forced_dim and dim not in unexpected,
                            doc.location("rows", i, "scores", dim), "评分值/缺失标记不符")
                    cell["scores_by_question"][qid].append(value)
                    cell["counts"][value] += 1
        require(len(seen) == 464 and doc.num("summary", "n_forced_null") == n_forced
                and doc.num("summary", "n_unexpected_null_rows") == n_unexpected_rows,
                path, "judge 缺失计数与汇总不符")
        require(doc.num("meta", "n_failed") == doc.num("meta", "n_gen_failed") == 0,
                path, "judge 失败计数非零")
    for system in SYSTEMS:
        for dim, cell in output[system].items():
            valid = [values for values in cell["scores_by_question"].values() if values]
            cell["n_questions"] = len(valid)
            cell["n_ratings"] = sum(cell["counts"].values())
            require(cell["n_ratings"] + cell["forced"] + cell["unexpected"] == 348,
                    "; ".join(JUDGE_FILES), "评分总数不符")
            cell["mean"] = mean([mean(values, dim) for values in valid], dim)
            print(f"JUDGE_VALID {system}/{dim}: n_questions={cell['n_questions']} "
                  f"n_ratings={cell['n_ratings']} forced_null={cell['forced']} "
                  f"unexpected_null={cell['unexpected']}", flush=True)
            if cell["unexpected"]:
                print(f"[WARN] {system}/{dim}: 冻结 unexpected_null 排除，不计 0", flush=True)
    return output


def build_sensitivity(sources, ledger):
    doc, gold = sources[SENSITIVITY], sources[GOLD]
    require(set(doc.at("levels")) == set(LEVELS), SENSITIVITY, "噪声档不符")
    output = []
    for level, gold_level in zip(LEVELS, GOLD_LEVELS):
        a_base = ("levels", level, "decision", "A")
        row = {}
        for metric in ("DA_clean", "DA_follow", "n_scored"):
            require(doc.num(*a_base, metric, "n_valid") == 3
                    and set(doc.at(*a_base, metric, "by_seed")) == {"1", "2", "3"},
                    doc.location(*a_base, metric), "有效 seed 不足三次")
            values = [doc.num(*a_base, metric, "by_seed", seed) for seed in ("1", "2", "3")]
            row[metric] = doc.num(*a_base, metric, "mean")
            if metric == "n_scored":
                require(all(type(v) is int and 0 < v <= 36 for v in values), SENSITIVITY, "A 类计数非法")
                row["n_by_seed"] = values
        for category in ("overall", "A"):
            base = ("levels", level, "value_hit", category)
            require(doc.num(*base, "n_valid") == 3, SENSITIVITY, "value_hit 缺失运行")
            row[category + "_vh"] = doc.num(*base, "mean")
        for category in ("B", "C"):
            base = ("strata", f"{category}/{gold_level}", "gold_DA_clean")
            row[category] = {key: gold.num(*base, key) for key in ("numerator", "denominator", "value")}
            require(row[category]["denominator"] > 0
                    and row[category]["denominator"] == gold.num("strata", f"{category}/{gold_level}", "gold_ok"),
                    gold.location(*base), "金标准分母与 gold_ok 不符")
        output.append(row)
    ledger.check("a_da_clean", [r["DA_clean"] for r in output],
                 [doc.location("levels", k, "decision", "A", "DA_clean", "mean") for k in LEVELS])
    follow = [doc.num("levels", k, "decision", "A", "DA_follow", "by_seed", seed)
              for k in LEVELS[1:] for seed in ("1", "2", "3")]
    ledger.check("a_da_follow_nine", follow,
                 [doc.location("levels", k, "decision", "A", "DA_follow", "by_seed", seed)
                  for k in LEVELS[1:] for seed in ("1", "2", "3")])
    ledger.check("a_n_scored_nine", sum(sum(r["n_by_seed"]) for r in output[1:]),
                 [SENSITIVITY + ":levels.{10,30,70}.decision.A.n_scored.by_seed (sum)"])
    for key, category in (("overall_vh_noise", "overall"), ("a_vh_noise", "A")):
        ledger.check(key, [r[category + "_vh"] for r in output],
                     [doc.location("levels", k, "value_hit", category, "mean") for k in LEVELS])
    for category in ("B", "C"):
        ledger.check(f"gold_{category.lower()}_counts",
                     [r[category][f] for r in output for f in ("numerator", "denominator")],
                     [gold.location("strata", f"{category}/{k}", "gold_DA_clean", f)
                      for k in GOLD_LEVELS for f in ("numerator", "denominator")])
    # 脚注从 coverage 的题号集合与 source_tag 推导覆盖，不硬编码 22 题/seed1–2。
    require(gold.at("coverage", "complete_revision3") is True, GOLD, "金标准覆盖不完整")
    coverage_notes = []
    coverage = gold.at("coverage", "by_set_source")
    require(len(coverage) == 12, GOLD, "coverage 条数不符")
    for level, label in zip(GOLD_LEVELS, LEVEL_LABELS):
        selected = [r for r in coverage if r["level"] == level]
        require(selected, GOLD, "coverage 缺失噪声档")
        qids, repeats = set(), set()
        for item in selected:
            require(len(item["qids"]) == item["n_questions"] == item["n_answers"], GOLD, "coverage 计数不符")
            qids.update(item["qids"])
            tag = item["source_tag"]
            prefix = "r14_run" if level == "clean" else level + "_seed"
            require(tag.startswith(prefix) and tag[len(prefix):].isdigit(), GOLD, "coverage source_tag 格式不符")
            repeats.add(int(tag[len(prefix):]))
        repeat_label = "runs" if level == "clean" else "seeds"
        coverage_notes.append(f"{label}: {len(qids)} questions, {repeat_label} "
                              + ", ".join(map(str, sorted(repeats))))
    return output, coverage_notes


def build_human(sources, ledger):
    doc, signs = sources[HUMAN], sources[HUMAN_SIGNIFICANCE]
    output = {}
    for dim in DIMENSIONS:
        require(doc.at(dim, "alpha_three", "metric") == "ordinal", HUMAN, "alpha 类型不符")
        output[dim] = {"alpha": doc.num(dim, "alpha_three", "alpha"),
                       "n_units": doc.num(dim, "alpha_three", "n_units"),
                       "rho": doc.num(dim, "spearman", "rho"),
                       "n": doc.num(dim, "spearman", "n")}
        require(output[dim]["n_units"] == (88 if dim == "temporal_specificity" else 120),
                HUMAN, "人工单元数不符")
        require(output[dim]["n"] == (71 if dim == "temporal_specificity" else 120), HUMAN, "相关性 n 不符")
    ledger.check("human_alpha", [output[d]["alpha"] for d in DIMENSIONS],
                 [HUMAN + f":descriptions.dimensions.{d}.alpha_three.alpha" for d in DIMENSIONS])
    ledger.check("human_d3_rho_n", (output["overall_value"]["rho"], output["overall_value"]["n"]),
                 [HUMAN + f":descriptions.dimensions.overall_value.spearman.{f}" for f in ("rho", "n")])
    require(signs.num("n_questions") == 19 and signs.num("n_families") == 18,
            HUMAN_SIGNIFICANCE, "S1 比较集合 n 不符")
    return output, signs.data


def build_grid(sources, ledger):
    doc = sources[GRID]
    tolerances, windows = doc.at("grid", "tolerances"), doc.at("grid", "windows")
    require(tolerances == [0.1, 0.15, 0.2] and windows == [60, 80, 100], GRID, "阈值网格不符")
    output = {}
    for prompt in ("main", "loose"):
        require(doc.num("files", prompt, "n_queries") == 116
                and len(doc.at("files", prompt, "cells")) == 18, GRID, "网格样本/格数不符")
        matrix = []
        for tol in tolerances:
            values = []
            for window in windows:
                key = f"tol={tol:.2f},win={window},yf=int_only"
                base = ("files", prompt, "cells", key)
                require(doc.at(*base, "year_filter") == "int_only"
                        and doc.num(*base, "tolerance") == tol
                        and doc.num(*base, "window") == window, GRID, "网格键与字段冲突")
                values.append(doc.num(*base, "overall", OURS))
            matrix.append(values)
        output[prompt] = matrix
    values = [v for row in output["loose"] for v in row]
    ledger.check("grid_run2_loose_range", (min(values), max(values)),
                 [GRID + ":files.loose.cells[yf=int_only].overall." + OURS + " (min/max)"] * 2)
    return output, tolerances, windows


def build_extractor(sources, ledger):
    output, counts, locations = [], [], []
    for path, n in zip(EXTRACTOR_FILES, (110, 88)):
        doc = sources[path]
        require(len(doc.at("rows")) == n, path, "验收回答数不符")
        require(type(doc.at("pass")) is bool, path, "pass 类型错误")
        gates = {}
        for name in ("P", "agreement_aligned_clean", "B_paired_delta_DA_clean",
                     "B_ok_retention", "C_paired_delta_DA_clean", "C_ok_retention"):
            gate = {k: doc.num("gate", name, k) for k in ("numerator", "denominator", "value", "threshold")}
            gate["pass"] = doc.at("gate", name, "pass")
            gate["operator"] = doc.at("gate", name, "operator")
            require(type(gate["pass"]) is bool and gate["denominator"] > 0, path, "gate 格式不符")
            gates[name] = gate
        output.append({"pass": doc.at("pass"), "gates": gates})
        for field in ("numerator", "denominator"):
            counts.append(doc.num("gate", "agreement_aligned_clean", field))
            locations.append(doc.location("gate", "agreement_aligned_clean", field))
    ledger.check("extractor_agreement", counts, locations)
    return output


def parse_forecast_table(sources, path):
    expected_keys = {(city, month) for city in CITIES for month in range(1, 13)}
    doc = sources[path]
    rows = doc.at("records")
    require(len(rows) == 36, path, "预测表应为 36 行")
    records = {}
    for i in range(36):
        city, month = doc.at("records", i, "city"), doc.num("records", i, "month")
        require((city, month) in expected_keys and (city, month) not in records, path, "城市/月重复或未知")
        require(doc.num("records", i, "year") == 2026, path, "预测年份不符")
        season = doc.at("records", i, "season_label")
        require(season in SEASONS, path, "季节标签未知")
        value = doc.num("records", i, "predicted_tourists_10k")
        require(value > 0, path, "预测值须为正")
        records[city, month] = (value, season)
    require(set(records) == expected_keys, path, "预测表覆盖不完整")
    return records


def build_forecasts(sources):
    return parse_forecast_table(sources, FORECAST_FILES[0])


def build_noise_stats(sources, clean, ledger):
    deviations, changes = [], []
    for path in NOISE_FILES:
        noisy = parse_forecast_table(sources, path)
        deviations.append(sum(abs(noisy[key][0] / clean[key][0] - 1) for key in clean) / len(clean))
        changes.append(sum(noisy[key][1] != clean[key][1] for key in clean))
    refs = [f"{path} vs {FORECAST_FILES[0]}:records[].predicted_tourists_10k" for path in NOISE_FILES]
    ledger.check("noise_mean_abs_dev", deviations, refs)
    ledger.check("noise_season_changes", changes,
                 [r.replace("predicted_tourists_10k", "season_label") for r in refs])


def configure_plotting():
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import font_manager, pyplot as plt
    import numpy as np

    font = None
    for candidate in ("Arial", "Helvetica", "Liberation Sans"):
        try:
            font_manager.findfont(font_manager.FontProperties(family=candidate), fallback_to_default=False)
        except ValueError:
            continue
        font = candidate
        break
    require(font is not None, "字体", "Arial / Helvetica / Liberation Sans 均不可用")
    # Springer 图稿规范：Arial/Helvetica，字高 2–3 mm（≥8 pt），线宽 ≥0.1 mm（0.6 pt ≈ 0.21 mm）。
    matplotlib.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": [font], "font.size": 8,
        "axes.labelsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8,
        "legend.fontsize": 8, "pdf.fonttype": 42, "ps.fonttype": 42,
        "text.usetex": False, "axes.spines.top": False, "axes.spines.right": False,
        "axes.linewidth": 0.6, "axes.edgecolor": "#333333", "axes.facecolor": "white",
        "xtick.color": "#333333", "ytick.color": "#333333",
        "figure.facecolor": "white", "savefig.facecolor": "white",
        "axes.grid": True, "axes.axisbelow": True, "grid.color": "#E3E3E3",
        "grid.linewidth": 0.5, "grid.alpha": 1.0, "lines.linewidth": 1.0,
        "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "xtick.major.size": 2.5, "ytick.major.size": 2.5, "legend.frameon": False,
        "savefig.bbox": None,
    })
    return plt, np, matplotlib.__version__, font


def new_figure(plt, name, height_mm, *args, **kwargs):
    return plt.subplots(*args, figsize=(FIGURE_WIDTH_MM[name] / 25.4, height_mm / 25.4), **kwargs)


def draw_forecasts(plt, data):
    from matplotlib.patches import Patch

    # 季节有序（淡季 → 高峰期）：单色相由浅到深；浅色柱靠深色描边保证对比度。
    season_order = ("淡季", "平季", "次高峰", "高峰期")
    season_colors = dict(zip(season_order, ("#FDD0A2", "#FD8D3C", "#D94801", "#7F2704")))
    edge = "#5A2A0A"
    fig, axes = new_figure(plt, "fig2", 62, 1, 3)
    months = list(range(1, 13))
    for ax, (city, label) in zip(axes, CITIES.items()):
        heights = [data[city, m][0] for m in months]
        ax.bar(months, heights, width=0.72,
               color=[season_colors[data[city, m][1]] for m in months],
               edgecolor=edge, linewidth=0.4, zorder=2)
        ax.text(0.02, 0.98, label, transform=ax.transAxes, va="top", ha="left", fontweight="bold",
                bbox=dict(facecolor="white", edgecolor="none", pad=0.8))
        ax.set_xticks(months)
        ax.set_xlim(0.4, 12.6)
        # 纵轴上端留约 10% 余量，避免最高柱贴边（T16）。
        ax.set_ylim(0, max(heights) * 1.1)
        ax.set_xlabel("Month (2026)")
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("Visitors (10$^4$)")
    handles = [Patch(facecolor=season_colors[s], edgecolor=edge, linewidth=0.4, label=SEASONS[s])
               for s in season_order]
    axes[2].legend(handles=handles, ncol=4, loc="lower right", bbox_to_anchor=(1.0, 1.02),
                   handlelength=1.0, handleheight=0.9, columnspacing=1.2, borderaxespad=0)
    fig.subplots_adjust(left=0.085, right=0.995, top=0.88, bottom=0.17, wspace=0.24)
    return fig


def draw_value_hit(plt, np, data):
    # prompt 强度有序（strict > medium > loose）：单色相由深到浅，浅色柱加深色描边；
    # 三次运行统一画白底圆点（从左到右为 run 1/2/3），只表达离散程度。
    colors = dict(zip(VH_FILES, ("#08306B", "#2171B5", "#6BAED6")))
    edge = "#08306B"
    fig, ax = new_figure(plt, "fig3", 62)
    x = np.arange(len(CATEGORIES))
    for j, prompt in enumerate(VH_FILES):
        positions = x + (j - 1) * 0.265
        heights = [mean(data[prompt][cat], prompt) for cat in CATEGORIES]
        ax.bar(positions, heights, width=0.24, color=colors[prompt], edgecolor=edge,
               linewidth=0.5, label=prompt, zorder=2)
        for k, cat in enumerate(CATEGORIES):
            runs = data[prompt][cat]
            ax.scatter(positions[k] + (np.arange(len(runs)) - 1) * 0.055, runs, s=9,
                       facecolors="white", edgecolors="#222222", linewidths=0.6, zorder=3,
                       label="individual run" if (j == 0 and k == 0) else None)
    ax.set_xticks(x, CATEGORIES)
    ax.set_xlim(-0.6, len(x) - 0.4)
    ax.set_xlabel("Query category")
    ax.set_ylabel("value_hit")
    ax.set_ylim(0, 1.0)
    ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.grid(axis="x", visible=False)
    ax.tick_params(axis="x", length=0)
    handles, labels = ax.get_legend_handles_labels()
    order = [labels.index(name) for name in (*VH_FILES, "individual run")]
    ax.legend([handles[i] for i in order], [labels[i] for i in order], ncol=4, loc="lower left",
              bbox_to_anchor=(0, 1.0), borderaxespad=0.3, handlelength=1.2, handleheight=0.9,
              columnspacing=1.6)
    fig.subplots_adjust(left=0.075, right=0.995, top=0.88, bottom=0.17)
    return fig


def draw_sensitivity(plt, data):
    # 半栏 84 mm；各档可评分答案数见 Table 6，不再塞进横轴刻度。
    fig, ax = new_figure(plt, "fig4", 70)
    x = list(range(4))
    blue, orange, pink = "#0072B2", "#E69F00", "#CC79A7"
    curves = (
        ([r["DA_follow"] for r in data], "A: DA_follow", blue, "--", "s"),
        ([r["DA_clean"] for r in data], "A: DA_clean", blue, "-", "o"),
        ([r["B"]["value"] for r in data], "B: DA_clean (gold)", orange, "-", "^"),
        ([r["C"]["value"] for r in data], "C: DA_clean (gold)", pink, "-", "v"),
    )
    for values, label, color, style, marker in curves:
        ax.plot(x, values, label=label, color=color, linestyle=style, linewidth=1.2,
                marker=marker, markersize=4, markeredgecolor="white", markeredgewidth=0.5,
                clip_on=False, zorder=3)
    ax.set_xticks(x, LEVEL_LABELS)
    ax.set_xlim(-0.25, 3.25)
    ax.set_ylim(0, 1.0)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1])
    ax.set_ylabel("Decision agreement")
    ax.set_xlabel("Noise level k")
    ax.grid(axis="x", visible=False)
    fig.legend(handles=ax.get_legend_handles_labels()[0], ncol=2, loc="upper left",
               bbox_to_anchor=(0.02, 0.995), handlelength=2.2, columnspacing=1.0, borderaxespad=0)
    fig.subplots_adjust(left=0.15, right=0.96, top=0.78, bottom=0.17)
    return fig


def comparison_text(row):
    # 方向严格来自冻结 comparison[0] - comparison[1]。
    return " − ".join(COMPARISON_LABELS[s] for s in row["comparison"])


def draw_judge(plt, np, data):
    from matplotlib.patches import Patch

    # 1–5 分为有序量表：发散配色（低分红、3 分中性灰、高分蓝）；横向 100% 堆叠条。
    score_colors = ("#CA0020", "#F4A582", "#D9D9D9", "#92C5DE", "#0571B0")
    fig, axes = new_figure(plt, "fig6", 100, 3, 1, sharex=True)
    y = np.arange(len(SYSTEMS))
    for ax, (dim, label) in zip(axes, DIMENSIONS.items()):
        lefts = np.zeros(len(SYSTEMS))
        for score, color in zip(range(1, 6), score_colors):
            values = np.array([100 * data[s][dim]["counts"][score] / data[s][dim]["n_ratings"]
                               for s in SYSTEMS])
            ax.barh(y, values, left=lefts, color=color, height=0.68, edgecolor="white", linewidth=0.6)
            lefts += values
        for i, system in enumerate(SYSTEMS):
            cell = data[system][dim]
            ax.text(102, i, f"{cell['n_ratings']}", va="center", ha="left")
            ax.text(115, i, f"{cell['forced']} / {cell['unexpected']}", va="center", ha="left")
        ax.set_yticks(y, [SYSTEM_LABELS[s] for s in SYSTEMS])
        ax.invert_yaxis()
        ax.set_xlim(0, 100)
        ax.set_xticks([0, 25, 50, 75, 100])
        ax.tick_params(axis="y", length=0)
        ax.spines["left"].set_visible(False)
        ax.grid(axis="y", visible=False)
        ax.text(0, 1.04, label, transform=ax.transAxes, fontweight="bold", va="bottom")
    axes[0].text(102, -0.75, "valid\nn", ha="left", va="bottom", color="#555555")
    axes[0].text(115, -0.75, "null\nforced / unexp.", ha="left", va="bottom", color="#555555")
    axes[-1].set_xlabel("Valid ratings (%)")
    names = ("1 (lowest)", "2", "3", "4", "5 (highest)")
    handles = [Patch(facecolor=c, label=n) for n, c in zip(names, score_colors)]
    fig.legend(handles=handles, ncol=5, loc="upper left", bbox_to_anchor=(0.215, 0.995),
               handlelength=1.2, handleheight=0.9, columnspacing=1.0, borderaxespad=0)
    fig.subplots_adjust(left=0.215, right=0.78, top=0.87, bottom=0.10, hspace=0.48)
    return fig


def draw_grid(plt, np, data):
    from matplotlib.colors import LinearSegmentedColormap

    # 单色相顺序色阶（0–1 固定刻度）；格内数字按底色深浅取黑/白，保证对比度。
    matrices, tolerances, windows = data
    fig, axes = new_figure(plt, "figA1", 62, 1, 2)
    cmap = LinearSegmentedColormap.from_list("blues", ["#F7FBFF", "#9ECAE1", "#2171B5", "#08306B"])
    for ax, prompt in zip(axes, ("main", "loose")):
        matrix = np.array(matrices[prompt])
        mesh = ax.pcolormesh(np.arange(4), np.arange(4), matrix, cmap=cmap,
                             vmin=0, vmax=1, edgecolors="white", linewidth=1.0, rasterized=False)
        ax.set_xticks(np.arange(3) + 0.5, windows)
        ax.set_yticks(np.arange(3) + 0.5, [fmt(t, 2) for t in tolerances])
        ax.tick_params(length=0)
        ax.invert_yaxis()
        ax.set_xlabel("Window (characters)")
        ax.set_ylabel("Tolerance")
        ax.grid(False)
        for spine in ax.spines.values():
            spine.set_visible(False)
        # 子图标题不用代码缩写；run 2 与年份过滤方式写在图注中（T16）。
        ax.text(0, 1.04, "Strict prompt (main)" if prompt == "main" else "Loose prompt",
                transform=ax.transAxes, fontweight="bold", va="bottom")
        for i in range(3):
            for j in range(3):
                ax.text(j + 0.5, i + 0.5, fmt(matrix[i, j]), ha="center", va="center",
                        color="white" if matrix[i, j] >= 0.55 else "#222222")
    fig.subplots_adjust(left=0.08, right=0.88, top=0.88, bottom=0.19, wspace=0.35)
    cax = fig.add_axes([0.905, 0.19, 0.015, 0.69])
    bar = fig.colorbar(mesh, cax=cax, label="value hit")
    bar.outline.set_visible(False)
    return fig


def tex_escape(value):
    replacements = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%",
                    "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{",
                    "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    return "".join(replacements.get(char, char) for char in str(value))


def tex_cell(cell):
    # 负数用数学负号，不用连字符。
    text = str(cell)
    return "$-$" + text[1:] if len(text) > 1 and text[0] == "-" and text[1].isdigit() else text


def tex_row(cells):
    return " & ".join(map(tex_cell, cells)) + r" \\"


def tex_note(text):
    # sn-jnl 表注写法：置于 tabular 之后、由正文的 table 环境包裹，不撑宽表格。
    return r"\footnotetext{" + text + "}"


def tabular(headers, rows, n_columns, notes=(), groups=(), rules=(), alignment=None):
    # 缩小列间距靠 tabular 列格式实现；不输出 table/caption/label 或外层字号命令。
    alignment = alignment or ("@{}l" + (r"@{\hspace{4pt}}r" * (n_columns - 1)) + "@{}")
    lines = [r"\begin{tabular}{" + alignment + "}", r"\toprule", *groups,
             tex_row(headers), r"\midrule"]
    for i, row in enumerate(rows):
        if i in rules:
            lines.append(r"\midrule")
        lines.append(tex_row(row))
    lines.append(r"\bottomrule")
    lines.append(r"\end{tabular}")
    lines.extend(tex_note(note) for note in notes)
    return "\n".join(lines) + "\n"


def table_queryset(counts):
    rows = [[cat, *(counts[cat, origin] for origin in ORIGINS),
             sum(counts[cat, o] for o in ORIGINS)] for cat in CATEGORIES]
    rows.append(["Total", *(sum(counts[c, o] for c in CATEGORIES) for o in ORIGINS), sum(counts.values())])
    headers = ["Category", *(r"\shortstack{" + label.replace("-", r"-\\", 1) + "}" for label in ORIGINS.values()), "Total"]
    return tabular(headers, rows, 6, rules=(6,))


def absent(system, metric):
    require((system, metric) in DEFINED_ABSENCES, metric, "未登记的定义性空缺")
    return "---$^{" + DEFINED_ABSENCES[system, metric] + "}$"


def table_main(vh, ragas, judge):
    rows = []
    for system in SYSTEMS:
        name = (r"\shortstack[l]{Forecast-aware RAG\\(Ours)}" if system == OURS else SYSTEM_LABELS[system])
        values = ([fmt(v) for v in vh["strict"]["overall"]]
                  + [fmt(mean(vh["strict"]["overall"], "strict"))]) if system == OURS else [absent(system, "value_hit")] * 4
        metrics = []
        for metric in ("faithfulness", "answer_relevancy", "context_precision", "context_recall"):
            value = absent(system, metric) if (system, metric) in DEFINED_ABSENCES else fmt(ragas[system][metric])
            if metric == "context_recall" and system in (B, BP):
                value += "$^{c}$"
            metrics.append(value)
        rows.append([name, *values, *metrics, *(fmt(judge[system][dim]["mean"], 2) for dim in DIMENSIONS)])
    notes = [
        r"$^{a}$ No forecast documents: value\_hit is zero by construction and is not a quality comparison.",
        "$^{b}$ No retrieval: faithfulness is undefined; context precision/recall are not applicable.",
        "$^{c}$ Static-RAG and Advanced-RAG recall is zero by design. RAGAS uses generation run 1 only.",
        "F: faithfulness; AR: answer relevancy; CP: context precision; CR: exact context recall.",
        "Judge means: average valid runs within each question, then weight questions equally; null scores excluded.",
    ]
    for system in SYSTEMS:
        ns = [f"D{i}: {judge[system][dim]['n_questions']}/{judge[system][dim]['n_ratings']}"
              for i, dim in enumerate(DIMENSIONS, 1)]
        notes.append(tex_escape(SYSTEM_LABELS[system]) + ": effective questions/ratings, " + "; ".join(ns) + ".")
    groups = [tex_row(["", r"\multicolumn{4}{c}{value\_hit}", r"\multicolumn{4}{c}{RAGAS}",
                       r"\multicolumn{3}{c}{LLM judge}"]),
              r"\cmidrule(lr){2-5}\cmidrule(lr){6-9}\cmidrule(lr){10-12}"]
    headers = ["System", "run1", "run2", "run3", "mean",
               r"\shortstack{F\\$n=116$}", r"\shortstack{AR\\$n=116$}",
               r"\shortstack{CP\\$n=116$}", r"\shortstack{CR\\$n=70$}", "D1", "D2", "D3"]
    return tabular(headers, rows, 12, notes, groups)


def table_ablation(vh, routing):
    rows = []
    for system in (OURS, NO_ROUTING):
        values = routing[system]
        rows.append([SYSTEM_LABELS[system], fmt(mean(values["coverage"], system)),
                     *(fmt(v) for v in values["vh"]), fmt(mean(values["vh"], system)), fmt(values["recall"])])
    # 下半采用跨列单元格，prompt 无检索覆盖列，不冒充定义性缺失。
    rows.append([r"\multicolumn{7}{@{}l}{Prompt (116 questions): Forecast-aware RAG (Ours) value\_hit}"])
    rows.append([r"\multicolumn{2}{@{}l}{Prompt}", "run1", "run2", "run3", "mean", ""])
    for prompt in VH_FILES:
        values = vh[prompt]["overall"]
        rows.append([r"\multicolumn{2}{@{}l}{" + prompt + "}", *(fmt(v) for v in values), fmt(mean(values, prompt)), ""])
    groups = [tex_row([r"\multicolumn{7}{@{}l}{Routing (26 category-B questions)}"]),
              tex_row(["", "", r"\multicolumn{4}{c}{city\_value\_hit}", ""])]
    return tabular(["System", "Coverage", "run1", "run2", "run3", "mean", "Context recall"], rows, 7,
                   ["Coverage and city_value_hit means weight questions equally within each run, then average runs."
                    .replace("city_value_hit", r"city\_value\_hit"),
                    "Context recall uses run 1 (26 questions); the two arms have identical frozen recall."],
                   groups, rules=(2, 4))


def ratio_text(cell):
    return f"{cell['numerator']}/{cell['denominator']} = {fmt(cell['value'])}"


def table_sensitivity(data, coverage_notes):
    rows = []
    for label, row in zip(LEVEL_LABELS, data):
        rows.append([label, fmt(row["DA_clean"]), fmt(row["DA_follow"]),
                     "/".join(map(str, row["n_by_seed"])), fmt(row["A_vh"]),
                     ratio_text(row["B"]), ratio_text(row["C"]), fmt(row["overall_vh"])])
    groups = [tex_row(["", r"\multicolumn{4}{c}{A}", "B gold", "C gold", "Overall"]),
              r"\cmidrule(lr){2-5}"]
    headers = ["Noise k", r"DA\_clean", r"DA\_follow", r"$n_{\rm scored}^{a}$", r"value\_hit",
               r"DA\_clean", r"DA\_clean", r"value\_hit"]
    notes = ["$^{a}$ A counts are shown separately for seeds/runs 1/2/3; rates are the frozen three-run means.",
             "B/C: gold reference from independent model annotation; fractions count scorable answers, not independent questions.",
             "B/C coverage: " + "; ".join(coverage_notes) + "."]
    return tabular(headers, rows, 8, notes, groups)


def table_human(data, signs):
    rows = []
    for dim, label in DIMENSIONS.items():
        cell = data[dim]
        direction = [r"\multicolumn{3}{c}{Not reported$^{a}$}"]
        if dim == "overall_value":
            direction = ["$" + signs["signs"][str(i)].replace("−", "-") + "$" for i in range(1, 4)]
        rows.append([label, fmt(cell["alpha"]), cell["n_units"], fmt(cell["rho"]), cell["n"], *direction])
    notes = ["$^{a}$ Only D3 directions are reported; no human effect magnitude or interval is shown.",
             f"D3 signs: Ours minus Advanced-RAG, {signs['n_questions']} A/B/C questions / "
             f"{signs['n_families']} families per evaluator. Alpha uses the three human evaluators."]
    groups = [tex_row(["", r"\multicolumn{2}{c}{Human ordinal $\alpha$}",
                       r"\multicolumn{2}{c}{\shortstack{Human--judge\\Spearman $\rho$}}",
                       r"\multicolumn{3}{c}{\shortstack{D3 sign:\\Ours $-$ Advanced-RAG}}"])]
    return tabular(["Dimension", r"$\alpha$", "Units", r"$\rho$", "n", "Rater 1", "Rater 2", "Rater 3"],
                   rows, 8, notes, groups)


def table_e3c(data):
    row = data[JUDGE_SIGNIFICANCE]["E3c"]
    return tabular(["Test", "n questions", "n families", "Dropped", "Mean diff.", r"95\% CI", "p", "Holm p"],
                   [["E3c", row["n_questions"], row["n_families"], row["n_dropped_null"], fmt(row["mean_diff"]),
                     f"[{fmt(row['ci_low'])}, {fmt(row['ci_high'])}]", p_text(row["p_raw"]), p_text(row["p_holm"])]], 8,
                   ["D1 temporal specificity: " + tex_escape(comparison_text(row)).replace("−", "$-$") + ".",
                    "Selective D1 missingness: estimates apply only to the retained question set."])


def category_text(categories):
    letters = list(categories)
    require(letters and all(c in CATEGORIES for c in letters), "categories", "题型未知")
    index = [CATEGORIES.index(c) for c in letters]
    if len(letters) > 2 and index == list(range(index[0], index[0] + len(index))):
        return f"{letters[0]}--{letters[-1]}"
    return "/".join(letters)


def table_significance(data):
    # 原 fig5 森林图改为表（11/25 研究者定）；E3c 仍在附录 Table A1。
    families = ((JUDGE_SIGNIFICANCE, ("P1", "N1", "E3a", "E3b", "E3d"), "LLM judge (qwen-max, rubric v1.2)"),
                (SIGNIFICANCE, ("E1a", "E1b", "E1c", "E1d"), "RAGAS (generation run 1)"),
                (SIGNIFICANCE, ("E2a", "E2b", "E2c"), r"value\_hit ablations"))
    rows, rules = [], []
    for path, tests, title in families:
        if rows:
            rules.append(len(rows))
        rows.append([r"\multicolumn{8}{@{}l}{\textit{" + title + "}}"])
        for test_id in tests:
            row = data[path][test_id]
            p_key = "p_raw" if test_id == "P1" else "p_holm"
            rows.append([test_id, tex_escape(METRIC_LABELS[row["metric"]]),
                         tex_escape(comparison_text(row)).replace("−", "$-$"),
                         category_text(row["categories"]),
                         f"{row['n_questions']}/{row['n_families']}",
                         fmt(row["mean_diff"]),
                         f"[{tex_cell(fmt(row['ci_low']))}, {tex_cell(fmt(row['ci_high']))}]",
                         # N1 按 CI 下限对 -0.5 判定，零差异双侧 p 与判据无关，不显示（T16）。
                         "---" if test_id == "N1" else p_text(row[p_key])])
    headers = ["Test", "Metric", "Comparison", "Cat.", r"$n_q/n_f$", "Diff.", r"95\% CI", "$p$"]
    alignment = r"@{}l@{\hspace{4pt}}l@{\hspace{4pt}}l@{\hspace{4pt}}l@{\hspace{4pt}}r@{\hspace{4pt}}r@{\hspace{4pt}}r@{\hspace{4pt}}r@{}"
    notes = [r"Diff.: paired mean difference (first minus second), with 95\% family-clustered bootstrap "
             r"interval; $n_q/n_f$: questions/families; Cat.: query categories.",
             r"$p$: raw for the primary test P1; Holm-adjusted within each exploratory family (E1, E2, E3) otherwise. "
             r"N1 is a non-inferiority test judged by whether the lower 95\% CI bound exceeds the margin $-0.5$; "
             r"no $p$ value is reported for it."]
    return tabular(headers, rows, 8, notes, rules=tuple(rules), alignment=alignment)


def table_versions(data):
    rows = []
    for test_id in ("P1", "N1", "E3a", "E3b", "E3c", "E3d"):
        old, new = data[OLD_JUDGE_SIGNIFICANCE][test_id], data[JUDGE_SIGNIFICANCE][test_id]
        require(old["comparison"] == new["comparison"] and old["metric"] == new["metric"], test_id, "版本对照对象不符")
        comparison = tex_escape(comparison_text(new)).replace("−", "$-$")
        rows.append([test_id, comparison, fmt(old["mean_diff"]), fmt(new["mean_diff"])])
    return tabular(["Test", "Comparison", "Rubric v1.1", "Rubric v1.2"], rows, 4,
                   ["Frozen LLM judge mean differences; version comparison is descriptive only. No between-version test.",
                    "E3c uses each version's retained D1 question set; these sets differ."])


def table_extractor(data):
    gate_labels = {"P": "Reading precision", "agreement_aligned_clean": "DA\\_clean agreement",
                   "B_paired_delta_DA_clean": "B paired DA difference", "B_ok_retention": "B retention",
                   "C_paired_delta_DA_clean": "C paired DA difference", "C_ok_retention": "C retention"}
    rows = []
    for name, label in gate_labels.items():
        first, second = (item["gates"][name] for item in data)
        require(first["operator"] == second["operator"] and first["threshold"] == second["threshold"],
                "extractor gates", "两批 gate 门槛不同")
        operator = {">=": r"$\geq$", "abs<=": r"$|\cdot|\leq$"}[first["operator"]]
        row = [label, operator + fmt(first["threshold"])]
        for cell in (first, second):
            row += [ratio_text(cell), "Pass" if cell["pass"] else "Fail"]
        rows.append(row)
    rows.append(["All gates", "", "", "Pass" if data[0]["pass"] else "Fail",
                 "", "Pass" if data[1]["pass"] else "Fail"])
    groups = [tex_row(["", "", r"\multicolumn{2}{c}{test1}", r"\multicolumn{2}{c}{test2}"])]
    return tabular(["Gate", "Threshold", "Value", "Pass/fail", "Value", "Pass/fail"], rows, 6,
                   ["Frozen gate decisions; the extractor did not pass acceptance. Test1/test2 share question IDs.",
                    "Paired DA-difference fractions are exact arithmetic representations, not independent sample counts."],
                   groups, rules=(6,))


PRODUCT_SOURCES = {
    "fig2": FORECAST_FILES,
    "fig3": tuple(p for paths in VH_FILES.values() for p in paths),
    "fig4": (SENSITIVITY, GOLD),
    "fig6": JUDGE_FILES,
    "figA1": (GRID,),
    "tab2": (QUERY_FILE, MANIFEST),
    "tab4": (*VH_FILES["strict"], RAGAS, CONTEXT, *JUDGE_FILES),
    "tab5": (*ROUTING_FILES, *ROUTING_STRICT_FILES, ROUTING_RECALL,
             *(p for paths in VH_FILES.values() for p in paths)),
    "tab6": (SENSITIVITY, GOLD),
    "tab7": (HUMAN, HUMAN_SIGNIFICANCE),
    "tabA1": (JUDGE_SIGNIFICANCE,),
    "tabA2": (OLD_JUDGE_SIGNIFICANCE, JUDGE_SIGNIFICANCE),
    "tabA3": EXTRACTOR_FILES,
    "tab8": (SIGNIFICANCE, JUDGE_SIGNIFICANCE),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", help="逗号分隔产物编号，例如 fig2,tab4；仍运行全量台账自检")
    args = parser.parse_args()
    selected = list(OUTPUT_NAMES) if args.only is None else args.only.split(",")
    require(len(selected) == len(set(selected)) and set(selected) <= set(OUTPUT_NAMES),
            "--only", "编号未知、为空或重复")

    sources, hashes = load_inputs()
    ledger = Ledger()
    queries, queryset = build_queries(sources, ledger)
    vh = build_value_hit(sources, queries, ledger)
    routing = build_routing(sources, queries, ledger)
    significance = build_significance(sources, ledger)
    judge = build_judge(sources, queries)
    sensitivity, coverage_notes = build_sensitivity(sources, ledger)
    human, signs = build_human(sources, ledger)
    grid = build_grid(sources, ledger)
    extractor = build_extractor(sources, ledger)
    forecasts = build_forecasts(sources)
    build_noise_stats(sources, forecasts, ledger)
    ragas = build_ragas(sources, queries, ledger)
    ledger.finish()

    # 所有校验在任何图表写入之前完成，包括部分输出模式。
    plt, np, matplotlib_version, font = configure_plotting()
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, check=True,
                            capture_output=True, text=True).stdout.strip()
    require(len(commit) == 40, "git rev-parse HEAD", "提交哈希格式不符")
    renderers = {
        "fig2": lambda: draw_forecasts(plt, forecasts),
        "fig3": lambda: draw_value_hit(plt, np, vh),
        "fig4": lambda: draw_sensitivity(plt, sensitivity),
        "fig6": lambda: draw_judge(plt, np, judge),
        "figA1": lambda: draw_grid(plt, np, grid),
        "tab2": lambda: table_queryset(queryset),
        "tab4": lambda: table_main(vh, ragas, judge),
        "tab5": lambda: table_ablation(vh, routing),
        "tab6": lambda: table_sensitivity(sensitivity, coverage_notes),
        "tab7": lambda: table_human(human, signs),
        "tabA1": lambda: table_e3c(significance),
        "tabA2": lambda: table_versions(significance),
        "tabA3": lambda: table_extractor(extractor),
        "tab8": lambda: table_significance(significance),
    }
    artifacts = []
    for name in selected:
        filename = OUTPUT_NAMES[name]
        result = renderers[name]()
        if name.startswith("fig"):
            path = ROOT / "paper/figures" / filename
            preview = ROOT / "paper/figures/_preview" / (Path(filename).stem + ".png")
            path.parent.mkdir(parents=True, exist_ok=True)
            preview.parent.mkdir(parents=True, exist_ok=True)
            # 不使用 bbox_inches=tight，保持 PDF 物理宽度严格为 84/174 mm。
            result.savefig(path, format="pdf", metadata={"Creator": "31_paper_figures_tables.py"})
            result.savefig(preview, dpi=200)
            plt.close(result)
            artifacts.extend([str(path.relative_to(ROOT)), str(preview.relative_to(ROOT))])
        else:
            path = ROOT / "paper/tables" / filename
            path.parent.mkdir(parents=True, exist_ok=True)
            header = ("% generated by 31_paper_figures_tables.py; do not edit by hand; sources: "
                      + ", ".join(PRODUCT_SOURCES[name]) + "\n")
            path.write_text(header + result, encoding="utf-8")
            artifacts.append(str(path.relative_to(ROOT)))
        print(f"[OK] {path.relative_to(ROOT)}", flush=True)

    meta_path = ROOT / "paper/figures_tables_meta.json"
    artifacts.append(str(meta_path.relative_to(ROOT)))
    meta = {
        "generated_at": datetime.now(timezone.utc).isoformat(), "git_commit": commit,
        "matplotlib_version": matplotlib_version, "numpy_version": np.__version__, "font": font,
        "inputs": [{"path": path, "sha256": hashes[path]} for path in INPUT_FILES],
        "artifacts": artifacts, "selected": selected, "expected_check_count": ledger.count,
        "figure_width_mm": {k: FIGURE_WIDTH_MM[k] for k in selected if k in FIGURE_WIDTH_MM},
        "product_sources": {k: PRODUCT_SOURCES[k] for k in selected},
        "grid_selection": "run2; main/loose; year_filter=int_only; C08",
        "judge_aggregation": "equal question weight after within-question valid-run mean; null excluded",
        "judge_valid_counts": {s: {d: {k: judge[s][d][k] for k in (
            "n_questions", "n_ratings", "forced", "unexpected")} for d in DIMENSIONS} for s in SYSTEMS},
        "partial_output": args.only is not None,
    }
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[OK] {meta_path.relative_to(ROOT)}", flush=True)


if __name__ == "__main__":
    main()
