#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""R22 人机一致性：严格执行 docs/plans/R22_人机一致性.md 修订 1。

只依赖标准库与 numpy，不调用模型，不覆盖输出目录。
--self-test 只用内存合成数据，不读取数据文件或题库，不调用 git 或网络。
"""
import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np

from run_meta import git_commit

ROOT = Path(__file__).resolve().parent


def _load(modfile, modname):
    """按需加载编号模块，复用 29 号的冻结输入校验。"""
    spec = importlib.util.spec_from_file_location(modname, ROOT / modfile)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


SIGNIFICANCE = _load("29_significance.py", "significance_for_agreement")
require = SIGNIFICANCE.require
read_json = SIGNIFICANCE.read_json
file_sha256 = SIGNIFICANCE.file_sha256
load_human = SIGNIFICANCE.load_human
check_systems = SIGNIFICANCE.check_systems
score_value = SIGNIFICANCE.score_value
path_token = SIGNIFICANCE.path_token
SYSTEMS = SIGNIFICANCE.SYSTEMS
DIMENSIONS = SIGNIFICANCE.DIMENSIONS
KEY_PATH = SIGNIFICANCE.KEY_PATH
FROZEN_SHA256 = SIGNIFICANCE.FROZEN_SHA256
SYSTEM_CA = SIGNIFICANCE.SYSTEM_CA
SYSTEM_BPLUS = SIGNIFICANCE.SYSTEM_BPLUS
D1, D2, D3 = DIMENSIONS
DIMENSION_NAMES = dict(zip(DIMENSIONS, ("D1 时效针对性", "D2 边界诚实", "D3 总体价值")))
JUDGE_PATH = "data/results/R21_judge_v12/run1/judge_run1_qwenmax_20261026_010334.json"
JUDGE_SHA256 = "097b64ecbbd085b9fdce47e741314ddb54b902bebe7e3640b3ac25bf06744b22"
SUPPLEMENT_SHA256 = "732b621ae475f4911252e44bd556dac19487eaceaf1c0f3b331939eca0a83609"
SAMPLE_PATH = "data/results/R17_human_eval_pack/formal_v2/sample_ids.json"
SOURCE_PATH = "data/results/R14_main/run1/comparison_run1.json"
QUOTAS = {"A": 8, "B": 6, "C": 5, "D": 3, "E": 5, "F": 3}
CRITERIA_SOURCE = "docs/plans/R20_judge全量.md 第 25–35 行；docs/plans/R22_人机一致性.md"
JUDGE_SELF_CONSISTENCY = "引用 R21 judge 自一致性：D3 0.833；本脚本不重算。"
PASS = "满足"
FAIL = "不满足"
UNDETERMINED = "不可判定"


def load_sample(expected, hashes):
    sample = read_json(ROOT / SAMPLE_PATH, hashes)
    qids = sample["ids"]
    require(isinstance(qids, list) and len(qids) == len(set(qids)) == 30,
            "sample_ids 须为 30 个唯一题号")
    require(set(qids) <= set(expected), "sample_ids 出现未知题号")
    require(sample["n_total"] == 30 and sample["per_cat"] == QUOTAS,
            "sample_ids 声明的题数或配额不符")
    require(path_token(sample["source_file"]) == SOURCE_PATH, "sample_ids 来源不符")
    check_systems(sample["systems"], SYSTEMS, "sample_ids")
    require(set(sample["ids_by_category"]) == set(QUOTAS), "sample_ids 类别不完整")
    for category, count in QUOTAS.items():
        actual = {qid for qid in qids if expected[qid]["category"] == category}
        declared = sample["ids_by_category"][category]
        require(len(actual) == count and len(declared) == count and set(declared) == actual,
                f"sample_ids/{category}: 实测配额或分类题集不符")
    key = read_json(ROOT / KEY_PATH, hashes, frozen=FROZEN_SHA256[KEY_PATH])
    require(set(key["evaluators"]) == {"1", "2", "3"}, "人工 key 须有三位评估者")
    for evaluator, evaluator_key in key["evaluators"].items():
        order = evaluator_key["order"]
        require(len(order) == 30 and set(order) == set(qids),
                f"sample_ids 与评估者 {evaluator} 的 key.order 题集不符")
    return sorted(qids)


def load_judge(expected, hashes, warnings):
    payload = read_json(ROOT / JUDGE_PATH, hashes, frozen=JUDGE_SHA256)
    meta = payload["meta"]
    for field, wanted in (("judge", "qwen-max"), ("rubric_version", "v1.2"),
                          ("supplement_sha256", SUPPLEMENT_SHA256)):
        require(meta[field] == wanted, f"judge meta.{field} 不符")
    require(path_token(meta["source_file"]) == SOURCE_PATH, "judge source_file 不符")
    for field, wanted in (("repeat", 1), ("n_failed", 0), ("n_gen_failed", 0)):
        require(type(meta[field]) is int and meta[field] == wanted,
                f"judge meta.{field} 须为 {wanted}")
    require(type(meta["temperature"]) in (int, float) and meta["temperature"] == 0,
            "judge temperature 须为 0")
    check_systems(meta["systems"], SYSTEMS, "judge meta")
    require(len(meta["ids"]) == 116 and set(meta["ids"]) == set(expected),
            "judge meta.ids 不符")
    rows = payload["rows"]
    require(isinstance(rows, list) and len(rows) == 464, "judge 须恰为 464 行")
    values, seen = {}, set()
    for row in rows:
        qid, system = row["id"], row["system"]
        require(qid in expected and system in SYSTEMS, "judge 出现未知题号或系统")
        require(row["category"] == expected[qid]["category"], f"judge/{qid}: 类别不符")
        require(type(row["run"]) is int and row["run"] == 1,
                f"judge/{qid}: 重复序号须为 1")
        require((qid, system) not in seen, f"judge 重复键: {(qid, system)}")
        seen.add((qid, system))
        error = row["error"]
        gen_failed = row.get("gen_failed", False)
        require(type(gen_failed) is bool, f"judge/{qid}/{system}: gen_failed 须为布尔值")
        require(error is None and gen_failed is False,
                f"judge/{qid}/{system}: error 须为 None 且 gen_failed 须为 False")
        require(set(row["scores"]) == set(DIMENSIONS), "judge 分数列缺失或未知")
        for metric in DIMENSIONS:
            value = row["scores"][metric]
            if metric == D1 and row["category"] in ("D", "E"):
                require(value is None, f"judge/{qid}/{system}: D/E D1 必须为 null")
            else:
                value = score_value(value, f"judge/{qid}/{system}/{metric}", warnings, ordinal=True)
            values[(qid, system, metric)] = value
    require(seen == {(qid, system) for qid in expected for system in SYSTEMS},
            "judge 的 116×4 网格不完整")
    return values


def complete_median(values):
    """三人该维度均为有效整数才取中位数；不以两人补算。"""
    if len(values) != 3 or not all(type(value) is int and 1 <= value <= 5 for value in values):
        return None
    return sorted(values)[1]


def human_medians(values, qids, expected, warnings):
    medians = {}
    for qid in qids:
        for system in SYSTEMS:
            for metric in DIMENSIONS:
                scores = [values[(evaluator, qid, system, metric)] for evaluator in (1, 2, 3)]
                # D/E 的 D1 是设计性空白，不进入该维度的统计。
                designed_null = metric == D1 and expected[qid]["category"] in ("D", "E")
                median = None if designed_null else complete_median(scores)
                if median is None and not designed_null:
                    warnings.append(f"人工中位数/{qid}/{system}/{metric}: 三人有效分未齐，记 null")
                medians[(qid, system, metric)] = median
    return medians


def average_ranks(values):
    values = np.asarray(values, dtype=float)
    order = np.argsort(values, kind="stable")
    ranks = np.empty(len(values), dtype=float)
    start = 0
    while start < len(values):
        end = start + 1
        while end < len(values) and values[order[end]] == values[order[start]]:
            end += 1
        ranks[order[start:end]] = (start + 1 + end) / 2
        start = end
    return ranks


def spearman(left, right, warnings, context):
    """先筛双方有效配对，再在子集上取平均秩；描述项不设 100 门槛。"""
    require(len(left) == len(right), f"{context}: 双方长度不符")
    pairs = [(x, y) for x, y in zip(left, right) if x is not None and y is not None]
    n = len(pairs)
    if n < 2:
        warnings.append(f"{context}: 有效配对不足 2，ρ 记 null")
        return {"rho": None, "n": n}
    x = average_ranks([pair[0] for pair in pairs])
    y = average_ranks([pair[1] for pair in pairs])
    x, y = x - x.mean(), y - y.mean()
    denominator = float(np.sqrt(np.dot(x, x) * np.dot(y, y)))
    if denominator == 0:
        warnings.append(f"{context}: 任一侧为常数向量，ρ 记 null")
        return {"rho": None, "n": n}
    return {"rho": float(np.clip(np.dot(x, y) / denominator, -1, 1)), "n": n}


def krippendorff_alpha(units, warnings, context, metric="ordinal"):
    """单元为题目×系统；无配对单元先剔除，ordinal 距离再使用矩阵边际。"""
    require(metric in ("nominal", "ordinal", "interval"), "未知 α 度量")
    coincidence = np.zeros((5, 5), dtype=float)
    n_pairable = 0
    for unit in units:
        valid = [value for value in unit if value is not None]
        require(all(type(value) is int and 1 <= value <= 5 for value in valid),
                f"{context}: α 输入须为 1–5 整数或 null")
        m = len(valid)
        if m < 2:
            continue
        n_pairable += 1
        counts = np.array([valid.count(value) for value in range(1, 6)], dtype=float)
        coincidence += (np.outer(counts, counts) - np.diag(counts)) / (m - 1)
    marginals = coincidence.sum(axis=1)
    n_values = float(marginals.sum())
    result = {"alpha": None, "metric": metric, "n_units": len(units),
              "n_pairable_units": n_pairable, "n_dropped_units": len(units) - n_pairable,
              "n_pairable_values": int(round(n_values)), "d_observed": None, "d_expected": None}
    if n_pairable == 0:
        warnings.append(f"{context}: 无可配对单元，α 记 null")
        return result
    distances = np.zeros((5, 5), dtype=float)
    for c in range(5):
        for k in range(c + 1, 5):
            if metric == "nominal":
                distance = 1.0
            elif metric == "interval":
                distance = float((c - k) ** 2)
            else:
                distance = float((marginals[c:k + 1].sum() - (marginals[c] + marginals[k]) / 2) ** 2)
            distances[c, k] = distances[k, c] = distance
    observed = float((coincidence * distances).sum() / n_values)
    expected = float((np.outer(marginals, marginals) * distances).sum() / (n_values * (n_values - 1)))
    result.update(d_observed=observed, d_expected=expected)
    if expected == 0:
        warnings.append(f"{context}: D_e=0，α 记 null")
        return result
    result["alpha"] = float(1 - observed / expected)
    return result


def condition_one(n, rho):
    if n < 100 or rho is None:
        return UNDETERMINED
    return PASS if rho >= 0.50 else FAIL


def condition_two(n, judge_diff, human_diff):
    if n < 15 or judge_diff is None or human_diff is None:
        return UNDETERMINED
    return PASS if ((judge_diff > 0 and human_diff > 0)
                    or (judge_diff < 0 and human_diff < 0)) else FAIL


def condition_three(n, judge_means, human_means):
    if n == 0:
        return UNDETERMINED
    return PASS if all(means[SYSTEM_CA] > means[system]
                       for means in (judge_means, human_means)
                       for system in SYSTEMS if system != SYSTEM_CA) else FAIL


def overall_decision(states):
    require(len(states) == 3 and set(states) <= {PASS, FAIL, UNDETERMINED}, "三条件状态不符")
    if FAIL in states:
        return "一致性低"
    return "不可判定" if UNDETERMINED in states else "一致性高"


def mean_or_none(values):
    return sum(values) / len(values) if values else None


def common_questions(qids, judge, human, systems):
    return [qid for qid in sorted(qids) if all(data[(qid, system, D3)] is not None
            for data in (judge, human) for system in systems)]


def direction(value):
    return None if value is None else "正" if value > 0 else "负" if value < 0 else "零"


def paired_direction(qids, judge, human):
    common = common_questions(qids, judge, human, (SYSTEM_CA, SYSTEM_BPLUS))
    result = {"n": len(common), "question_ids": common,
              "dropped_question_ids": sorted(set(qids) - set(common))}
    for name, data in (("judge", judge), ("human", human)):
        differences = {qid: data[(qid, SYSTEM_CA, D3)] - data[(qid, SYSTEM_BPLUS, D3)]
                       for qid in common}
        mean_diff = mean_or_none(list(differences.values()))
        result[name] = {"mean_diff": mean_diff, "direction": direction(mean_diff),
                        "per_question_diff": differences}
    return result


def system_ranking(means):
    """并列共享名次；空题集不生成虚假的完整排序。"""
    if any(value is None for value in means.values()):
        return None
    return [{"system": system, "mean": means[system],
             "rank": 1 + sum(value > means[system] for value in means.values())}
            for system in sorted(SYSTEMS, key=lambda system: (-means[system], SYSTEMS.index(system)))]


def four_system_summary(qids, judge, human):
    common = common_questions(qids, judge, human, SYSTEMS)
    result = {"n": len(common), "question_ids": common,
              "dropped_question_ids": sorted(set(qids) - set(common))}
    for name, data in (("judge", judge), ("human", human)):
        means = {system: mean_or_none([data[(qid, system, D3)] for qid in common])
                 for system in SYSTEMS}
        result[name] = {"means": means, "ranking": system_ranking(means)}
    return result


def build_criteria(qids, expected, judge, human, warnings):
    keys = [(qid, system, D3) for qid in qids for system in SYSTEMS]
    first = spearman([judge[key] for key in keys], [human[key] for key in keys], warnings, "条件①/D3")
    first.update(status=condition_one(first["n"], first["rho"]),
                 rule="D3 双方有效条目≥100、非常数，Spearman ρ≥0.50",
                 valid_items=[{"qid": key[0], "system": key[1]} for key in keys
                              if judge[key] is not None and human[key] is not None])
    abc = [qid for qid in qids if expected[qid]["category"] in ("A", "B", "C")]
    second = paired_direction(abc, judge, human)
    second.update(status=condition_two(second["n"], second["judge"]["mean_diff"],
                                       second["human"]["mean_diff"]),
                  rule="A/B/C 共同题集≥15，双方 C_CA−B+ 等权均值差同号且各自≠0；零差题计入")
    # 不因条件②题数不足或均值差为零而跳过③；③仅沿用其共同题集继续筛选。
    third = four_system_summary(second["question_ids"], judge, human)
    third.update(status=condition_three(third["n"], third["judge"]["means"], third["human"]["means"]),
                 rule="沿用②题集再筛双方四系统有效题；双方 C_CA 均严格第一；空集不可判定")
    conditions = {"1": first, "2": second, "3": third}
    for number, condition in conditions.items():
        if condition["status"] == UNDETERMINED:
            warnings.append(f"条件{number}: 不可判定（n={condition['n']}）；{condition['rule']}")
    return {"overall": overall_decision([item["status"] for item in conditions.values()]),
            "conditions": conditions}


def below_alpha_threshold(alpha):
    return None if alpha is None else alpha < 0.667


def score_summary(values, designed_null, warnings, context):
    valid = [value for value in values if value is not None]
    if not valid:
        warnings.append(f"{context}: 无有效值，均值记 null")
    return {"mean": mean_or_none(valid), "n": len(valid), "n_null": len(values) - len(valid),
            "n_design_null": designed_null}


def build_descriptions(qids, expected, judge, human, raw_human, warnings):
    dimensions, paper_table = {}, []
    for metric in DIMENSIONS:
        eligible = [qid for qid in qids if metric != D1 or expected[qid]["category"] in ("A", "B", "C", "F")]
        keys = [(qid, system, metric) for qid in eligible for system in SYSTEMS]
        correlation = spearman([judge[key] for key in keys], [human[key] for key in keys],
                               warnings, f"描述/{metric}")
        human_units = [[raw_human[(evaluator, *key)] for evaluator in (1, 2, 3)] for key in keys]
        # judge 缺失只缺第 4 个值，不删该单元中仍可配对的人工评分。
        four_units = [unit + [judge[key]] for unit, key in zip(human_units, keys)]
        alpha_three = krippendorff_alpha(human_units, warnings, f"三人/{metric}")
        alpha_four = krippendorff_alpha(four_units, warnings, f"四评分者/{metric}")
        dimensions[metric] = {"spearman": correlation, "alpha_three": alpha_three,
                              "alpha_four": alpha_four,
                              "human_alpha_below_0_667": below_alpha_threshold(alpha_three["alpha"])}
        for system in SYSTEMS:
            designed_null = len(qids) - len(eligible)
            row = {"metric": metric, "system": system}
            for name, data in (("human", human), ("judge", judge)):
                row[name] = score_summary([data[(qid, system, metric)] for qid in qids],
                                          designed_null, warnings, f"论文表/{name}/{system}/{metric}")
            paper_table.append(row)
    all_direction = paired_direction(qids, judge, human)
    all_ranking = four_system_summary(qids, judge, human)
    if all_direction["n"] == 0:
        warnings.append("30 题描述方向: 无双方共同有效题，均值差与方向记 null")
    if all_ranking["n"] == 0:
        warnings.append("30 题描述排序: 无双方四系统共同有效题，均值与排序记 null")
    return {"dimensions": dimensions, "paper_table": paper_table,
            "all_30_direction": all_direction, "all_30_ranking": all_ranking,
            "judge_d1_null_abcf": sum(judge[(qid, system, D1)] is None for qid in qids
                                      if expected[qid]["category"] in ("A", "B", "C", "F")
                                      for system in SYSTEMS),
            "judge_self_consistency_reference": JUDGE_SELF_CONSISTENCY,
            "notes": ["D/E 的 D1 null 是设计使然；D1 的 ρ 与 α 仅含 A/B/C/F。",
                      "论文表双方各自按该格有效值计算均值，n 与 null 数分别列示。",
                      "30 题 D3 方向用双方 C_CA、B+ 共同有效题；排序用双方四系统共同有效题，无题数门槛。",
                      "四评分者 α 含纯人工配对，仅作描述，不解释为纯人机一致性指标。",
                      "三人 α<0.667 时该维度人工结果只报方向，不报精确均值差；null 标记仍为 null。",
                      "描述项不参与三条件判定；本判据不替代 S1。"]}


def to_markdown(report):
    def fmt(value):
        if value is None:
            return "null"
        if type(value) is bool:
            return "是" if value else "否"
        return f"{value:.9g}"

    def ranking_text(ranking):
        if ranking is None:
            return "null"
        return "；".join(f"{row['rank']}. {row['system']} ({fmt(row['mean'])})" for row in ranking)

    conditions = report["criteria"]["conditions"]
    first, second, third = (conditions[str(number)] for number in (1, 2, 3))
    descriptions = report["descriptions"]
    lines = ["# R22 人机一致性", "", f"总判定：**{report['criteria']['overall']}**", "",
             f"判据出处：{CRITERIA_SOURCE}", "",
             "①②③全部满足为一致性高；任一不满足为一致性低（即使另一条不可判定）；其余为不可判定。",
             "一致性高时 P1 可作主要依据；一致性低时论文以人工小样本为主，P1 不作主要依据；不可判定交研究者。", "",
             "| 条件 | 有效 n | 取值 | 状态 |", "|---|---:|---|---|",
             f"| ① | {first['n']} 条 | D3 ρ={fmt(first['rho'])} | {first['status']} |",
             f"| ② | {second['n']} 题 | judge 差={fmt(second['judge']['mean_diff'])}；"
             f"人工差={fmt(second['human']['mean_diff'])} | {second['status']} |",
             f"| ③ | {third['n']} 题 | 双方系统均值及排序见下 | {third['status']} |", ""]
    for number, condition in conditions.items():
        lines.append(f"- 条件{number}：{condition['rule']}")
    lines += ["", f"②共同题集：{', '.join(second['question_ids']) or '空'}",
              f"③共同题集：{', '.join(third['question_ids']) or '空'}",
              f"③ judge：{ranking_text(third['judge']['ranking'])}",
              f"③ 人工：{ranking_text(third['human']['ranking'])}", "",
              "## 描述性一致性", "",
              "| 维度 | ρ | 配对 n | 三人 ordinal α | 四评分者 ordinal α | 三人 α<0.667 |",
              "|---|---:|---:|---:|---:|---|"]
    for metric, row in descriptions["dimensions"].items():
        lines.append(f"| {DIMENSION_NAMES[metric]} | {fmt(row['spearman']['rho'])} | {row['spearman']['n']} | "
                     f"{fmt(row['alpha_three']['alpha'])} | {fmt(row['alpha_four']['alpha'])} | "
                     f"{fmt(row['human_alpha_below_0_667'])} |")
    lines += ["", "## 论文表骨架（各格分别给出有效 n 与 null 数）", "",
              "| 维度 | 系统 | 人工中位数均值 | 人工 n | 人工 null | judge 均值 | judge n | judge null | 其中各方设计 null |",
              "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for row in descriptions["paper_table"]:
        human, judge = row["human"], row["judge"]
        lines.append(f"| {DIMENSION_NAMES[row['metric']]} | {row['system']} | {fmt(human['mean'])} | "
                     f"{human['n']} | {human['n_null']} | {fmt(judge['mean'])} | {judge['n']} | "
                     f"{judge['n_null']} | {human['n_design_null']} |")
    all_direction, all_ranking = descriptions["all_30_direction"], descriptions["all_30_ranking"]
    lines += ["", "## 30 题全体 D3 描述", "",
              f"C_CA−B+ 共同有效题数：{all_direction['n']}；题集：{', '.join(all_direction['question_ids']) or '空'}。",
              f"四系统共同有效题数：{all_ranking['n']}；题集：{', '.join(all_ranking['question_ids']) or '空'}。", "",
              "| 来源 | C_CA−B+ 均值差 | 方向 | 四系统完整排序（并列同名次） |",
              "|---|---:|---|---|"]
    for name, label in (("judge", "judge"), ("human", "人工中位数")):
        lines.append(f"| {label} | {fmt(all_direction[name]['mean_diff'])} | "
                     f"{all_direction[name]['direction'] or 'null'} | {ranking_text(all_ranking[name]['ranking'])} |")
    lines += ["", f"judge D1 在 30 题 A/B/C/F 中的 null 数：{descriptions['judge_d1_null_abcf']}。",
              "", descriptions["judge_self_consistency_reference"], ""]
    lines += [f"- {note}" for note in descriptions["notes"]]
    lines += ["", "## 告警", ""]
    lines += [f"- {message}" for message in report["warnings"]] or ["无"]
    return "\n".join(lines) + "\n"


def run(args):
    require(args.human_dir is not None, "--human-dir 必填")
    require(args.out_dir is not None, "--out-dir 必填")
    out_dir = Path(args.out_dir)
    require(not out_dir.exists() and not out_dir.is_symlink(), f"输出目录已存在，拒绝覆盖: {out_dir}")
    from test_queries import TEST_QUERIES

    expected = {q["id"]: {key: q[key] for key in ("id", "category", "parent_id") if key in q}
                for q in TEST_QUERIES}
    require(len(expected) == len(TEST_QUERIES) == 116, "正式题集须为 116 个唯一题号")
    require(len({q.get("parent_id", qid) for qid, q in expected.items()}) == 90, "正式题集须为 90 个家族")
    warnings, hashes = [], {}
    hashes[str(ROOT / "test_queries.py")] = file_sha256(ROOT / "test_queries.py")
    try:
        # 全部输入校验先于统计；输入失败直接抛出，不写任何判定结果。
        try:
            qids = load_sample(expected, hashes)
            judge = load_judge(expected, hashes, warnings)
            loaded_human = load_human(args.human_dir, ROOT / KEY_PATH, expected, hashes, warnings)
            require(loaded_human["questions"] == set(qids), "人工题集与 sample_ids 不符")
        except Exception:
            warnings.append("输入级校验失败：整体不可判定，停止统计并抛出原始异常")
            raise
        human = human_medians(loaded_human["values"], qids, expected, warnings)
        criteria = build_criteria(qids, expected, judge, human, warnings)
        descriptions = build_descriptions(qids, expected, judge, human, loaded_human["values"], warnings)
    finally:
        for message in warnings:
            print(f"[告警] {message}")
    report = {"meta": {"git_commit": git_commit(), "input_sha256": dict(sorted(hashes.items())),
                       "numpy_version": np.__version__, "criteria_source": CRITERIA_SOURCE,
                       "frozen_sha256": {KEY_PATH: FROZEN_SHA256[KEY_PATH], JUDGE_PATH: JUDGE_SHA256},
                       "question_ids": qids},
              "criteria": criteria, "descriptions": descriptions, "warnings": warnings}
    serialized = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    markdown = to_markdown(report)
    out_dir.mkdir(parents=True, exist_ok=False)
    with (out_dir / "agreement.json").open("x", encoding="utf-8") as handle:
        handle.write(serialized)
    with (out_dir / "agreement.md").open("x", encoding="utf-8") as handle:
        handle.write(markdown)
    print(f"[完成] {out_dir / 'agreement.json'}\n[完成] {out_dir / 'agreement.md'}")
    return 0


def self_test():
    """只调用纯内存统计函数；不读数据文件、题库或调用 git/API。"""
    def case_a():
        # Krippendorff 2011 的 4 观察者×12 单元原例，点号以 None 表示。
        ratings = [
            [1, 2, 3, 3, 2, 1, 4, 1, 2, None, None, None],
            [1, 2, 3, 3, 2, 2, 4, 1, 2, 5, None, 3],
            [None, 3, 3, 3, 2, 3, 4, 2, 2, 5, 1, None],
            [1, 2, 3, 3, 2, 4, 4, 1, 2, 5, 1, None],
        ]
        for metric, wanted in (("nominal", 0.743), ("ordinal", 0.815), ("interval", 0.849)):
            actual = krippendorff_alpha(list(zip(*ratings)), [], "2011 原例", metric)["alpha"]
            require(actual is not None and abs(actual - wanted) <= 0.0005,
                    f"2011 原例/{metric}: {actual} 与 {wanted} 不符，停止；不得改数据凑数")

    def case_b():
        result = spearman([1, 2, 2, 3], [1, 3, 2, 4], [], "并列秩")
        require(result["n"] == 4 and abs(result["rho"] - 0.948683) <= 1e-6, "Spearman 并列秩失败")
        filtered = spearman([1, 2, 2, 3, 2], [1, 3, 2, 4, None], [], "先筛后排秩")
        require(filtered == result, "缺失筛选必须先于排秩")
        require(spearman([2] * 100, [1, 2] * 50, [], "常数")["rho"] is None, "常数应为 null")

    def case_c():
        require(condition_one(99, 1.0) == UNDETERMINED, "① 99 条边界失败")
        require(condition_one(100, 0.50) == PASS and condition_one(100, 0.49) == FAIL,
                "① ρ 阈值边界失败")
        require(condition_one(120, None) == UNDETERMINED, "① 常数边界失败")
        require(condition_two(14, 1, 1) == UNDETERMINED, "② 14 题边界失败")
        for judge_diff, human_diff in ((0, 1), (1, 0), (0, 0), (1, -1), (-1, 1)):
            require(condition_two(15, judge_diff, human_diff) == FAIL, "② 零差或异号失败")
        for judge_diff, human_diff in ((1, 2), (-1, -2)):
            require(condition_two(15, judge_diff, human_diff) == PASS, "② 同号边界失败")
        means = {system: 3 if system != SYSTEM_CA else 4 for system in SYSTEMS}
        tied = dict(means)
        tied[SYSTEMS[0]] = 4
        require(condition_three(1, means, means) == PASS, "③ 不得增设题数门槛")
        require(condition_three(19, tied, means) == FAIL
                and condition_three(19, means, tied) == FAIL, "③ 任一侧并列应不满足")
        require(condition_three(0, {}, {}) == UNDETERMINED, "③ 空集失败")
        require(overall_decision([PASS, PASS, PASS]) == "一致性高", "全满足失败")
        require(overall_decision([FAIL, UNDETERMINED, PASS]) == "一致性低", "混合状态失败一")
        require(overall_decision([PASS, PASS, UNDETERMINED]) == UNDETERMINED, "混合状态失败二")
        for first in (PASS, FAIL, UNDETERMINED):
            for second in (PASS, FAIL, UNDETERMINED):
                for third in (PASS, FAIL, UNDETERMINED):
                    states = [first, second, third]
                    wanted = ("一致性低" if FAIL in states else UNDETERMINED
                              if UNDETERMINED in states else "一致性高")
                    require(overall_decision(states) == wanted, f"总判定优先级失败: {states}")
        # 用正式题集筛选函数确认零差计入、③沿用②且八个均值同题集、D1 null 不删 D3。
        qids = [f"Q{i:02}" for i in range(30)]
        expected = {qid: {"category": "A" if index < 19 else "F"} for index, qid in enumerate(qids)}
        judge = {(qid, system, metric): (None if metric == D1 else 4 if system == SYSTEM_CA else 3)
                 for qid in qids for system in SYSTEMS for metric in DIMENSIONS}
        human = dict(judge)
        judge[(qids[0], SYSTEM_CA, D3)] = human[(qids[0], SYSTEM_CA, D3)] = 3
        judge[(qids[1], SYSTEM_BPLUS, D3)] = None
        human[(qids[2], SYSTEMS[0], D3)] = None
        result = build_criteria(qids, expected, judge, human, [])
        first, second, third = (result["conditions"][str(i)] for i in (1, 2, 3))
        require(first["n"] == 118, "① 错按 D1 缺失删行")
        require(second["n"] == 18 and second["judge"]["mean_diff"] == 17 / 18,
                "② 零差题未计入分母")
        require(third["n"] == 17 and qids[1] not in third["question_ids"]
                and qids[2] not in third["question_ids"], "③ 共同题集筛选失败")
        require(third["judge"]["means"][SYSTEM_CA] == third["human"]["means"][SYSTEM_CA] == 67 / 17,
                "③ 八个均值未用同一题集")

    def case_d():
        require(complete_median([1, 5, 3]) == 3, "完整三人中位数失败")
        for values in ([1, None, 5], [None, 1, 5], [1, 5, None], [None] * 3,
                       [1, 5], [1, 0, 5], [True, 2, 3], [1, 2.0, 3]):
            require(complete_median(values) is None, "缺失或无效中位数不得补算或计 0")

    def case_e():
        for units in ([[3, 3, 3], [3, 3, 3]], [[1, None, None]], []):
            warnings = []
            result = krippendorff_alpha(units, warnings, "退化")
            require(result["alpha"] is None and warnings, "退化 α 须为 null 并告警")
            require(below_alpha_threshold(result["alpha"]) is None, "null α 不得被当作通过")
        require(below_alpha_threshold(0.666) is True and below_alpha_threshold(0.667) is False,
                "三人 α 标记阈值失败")
        units = [[1, 2, 3], [2, 3, 4]]
        base = krippendorff_alpha(units, [], "三人")
        fourth_missing = krippendorff_alpha([unit + [None] for unit in units], [], "judge 缺失")
        require(base == fourth_missing, "judge 缺失不得删人工配对")
        singleton = krippendorff_alpha(units + [[5, None, None]], [], "单值单元")
        require(singleton["alpha"] == base["alpha"], "不可配对单元不得进入 ordinal 边际")

    # 原例 (a) 不符立即停止；其他失败亦非零退出，不读取实际输入求证。
    for label, function in (("a", case_a), ("b", case_b), ("c", case_c), ("d", case_d), ("e", case_e)):
        try:
            function()
        except Exception as exc:
            print(f"{label} FAIL: {type(exc).__name__}: {exc}")
            return 1
        print(f"{label} PASS")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--human-dir", help="正式三人 CSV 目录，正式运行必填")
    parser.add_argument("--out-dir", help="正式运行必填；目录存在即拒绝")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    return self_test() if args.self_test else run(args)


if __name__ == "__main__":
    raise SystemExit(main())
