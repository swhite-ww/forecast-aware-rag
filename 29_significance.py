#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""R19 配对显著性检验：严格执行 docs/plans/R19_显著性检验.md 修订 1。

在仓库根目录运行；只依赖标准库与 numpy，不调用模型，不覆盖输出目录。
--self-test 只用内存合成数据，不读取项目数据或题库。
"""
import argparse
import copy
import csv
import io
import json
import math
import tempfile
from pathlib import Path

import numpy as np

from run_meta import file_sha256, git_commit

REPO = Path(__file__).absolute().parent
SEED = 19
B = 10000
TOLERANCE = 1e-12
SYSTEM_A = "SystemA_PureLLM"
SYSTEM_B = "SystemB_StaticRAG"
SYSTEM_BPLUS = "SystemBplus_AdvancedRAG"
SYSTEM_CA = "SystemC_CA_ForecastRAG"
SYSTEM_C = "SystemC_ForecastRAG"
SYSTEMS = (SYSTEM_A, SYSTEM_B, SYSTEM_BPLUS, SYSTEM_CA)
DIMENSIONS = ("temporal_specificity", "boundary_honesty", "overall_value")
CALIBRATION_IDS = {"A_GL_03", "B_04", "D_01", "E_02"}
RAGAS_PATH = "data/results/R18_ragas_full/main/ragas_qwenmax_116q_20261014_125640.json"
COMPARISON_PATHS = {
    run: f"data/results/R14_main/run{run}/comparison_run{run}.json"
    for run in (1, 2, 3)
}
KEY_PATH = "data/results/R17_human_eval_pack/formal_v2/key.json"
# 完整摘要取自计划指定的已验收文件，前缀与预注册文本一致。
FROZEN_SHA256 = {
    KEY_PATH: "07fd99ff02c354e902fb99f268952604e4d217157902d693f0641bf0dba02480",
    RAGAS_PATH: "df66b8ec6ef0c1be1090bd5e85505d267a29e54ce4bf29bcf8198337d5223603",
    COMPARISON_PATHS[1]: "77029ab7135a3fa75395491e0ab448e7bf494112e85bcff63cbc855f25ee5f78",
    COMPARISON_PATHS[2]: "61ea28f357cee872e9af7382c64739dd5e81c7d08479c72aa00c6e701c98565c",
    COMPARISON_PATHS[3]: "e36a99c75b45043d67e37c906365b8f73350bc835bf755a4d5f59080ddc8989e",
}
REGISTRY = [
    {"family": "P", "test_id": "P1", "metric": "overall_value",
     "comparison": [SYSTEM_CA, SYSTEM_BPLUS], "categories": ["A", "B", "C"],
     "question_set": "A/B/C 80 题（54 家族）",
     "source": "judge", "rule": "双侧 p<0.05 且差>0"},
    {"family": "S", "test_id": "S1", "metric": "overall_value",
     "comparison": [SYSTEM_CA, SYSTEM_BPLUS], "categories": ["A", "B", "C"],
     "question_set": "正式包 A/B/C 19 题（18 家族）",
     "source": "human", "rule": "三位评估者双侧有效；P1 通过且双侧 p<0.05 且差>0 才称人工确认"},
    {"family": "NI", "test_id": "N1", "metric": "overall_value",
     "comparison": [SYSTEM_CA, SYSTEM_BPLUS], "categories": ["D", "E"],
     "question_set": "D/E 27 题（27 家族）",
     "source": "judge", "rule": "95% 区间下限 > −0.5"},
    {"family": "E1", "test_id": "E1a", "metric": "faithfulness",
     "comparison": [SYSTEM_CA, SYSTEM_B], "categories": list("ABCDEF"),
     "question_set": "全 116 题（90 家族）", "input": RAGAS_PATH,
     "source": "ragas", "rule": "族内 Holm（4）"},
    {"family": "E1", "test_id": "E1b", "metric": "faithfulness",
     "comparison": [SYSTEM_CA, SYSTEM_BPLUS], "categories": list("ABCDEF"),
     "question_set": "全 116 题（90 家族）", "input": RAGAS_PATH,
     "source": "ragas", "rule": "族内 Holm（4）"},
    {"family": "E1", "test_id": "E1c", "metric": "answer_relevancy",
     "comparison": [SYSTEM_CA, SYSTEM_B], "categories": list("ABCDEF"),
     "question_set": "全 116 题（90 家族）", "input": RAGAS_PATH,
     "source": "ragas", "rule": "族内 Holm（4）"},
    {"family": "E1", "test_id": "E1d", "metric": "answer_relevancy",
     "comparison": [SYSTEM_CA, SYSTEM_BPLUS], "categories": list("ABCDEF"),
     "question_set": "全 116 题（90 家族）", "input": RAGAS_PATH,
     "source": "ragas", "rule": "族内 Holm（4）"},
    {"family": "E2", "test_id": "E2a", "metric": "value_hit_rate",
     "comparison": ["loose", "strict"], "system": SYSTEM_CA,
     "question_set": "全 116 题 × run1–3",
     "input": "data/results/R14_main/run{1,2,3}/eval/08/{main,loose}/v3_strict_*.json",
     "categories": list("ABCDEF"), "source": "ablation", "rule": "族内 Holm（3）"},
    {"family": "E2", "test_id": "E2b", "metric": "value_hit_rate",
     "comparison": ["medium", "strict"], "system": SYSTEM_CA,
     "question_set": "全 116 题 × run1–3",
     "input": "data/results/R14_main/run{1,2,3}/eval/08/{main,medium}/v3_strict_*.json",
     "categories": list("ABCDEF"), "source": "ablation", "rule": "族内 Holm（3）"},
    {"family": "E2", "test_id": "E2c", "metric": "city_value_hit_rate",
     "comparison": [SYSTEM_CA, SYSTEM_C], "categories": ["B"],
     "question_set": "B 类 26 题 × run1–3（16 家族）",
     "input": "data/results/R14_main/run{1,2,3}/eval/07/ablation_b_*_strict.json",
     "source": "ablation", "rule": "族内 Holm（3）"},
    {"family": "E3", "test_id": "E3a", "metric": "overall_value",
     "comparison": [SYSTEM_CA, SYSTEM_A], "categories": ["A", "B", "C"],
     "question_set": "A/B/C 80 题",
     "source": "judge", "rule": "族内 Holm（4）"},
    {"family": "E3", "test_id": "E3b", "metric": "overall_value",
     "comparison": [SYSTEM_CA, SYSTEM_B], "categories": ["A", "B", "C"],
     "question_set": "A/B/C 80 题",
     "source": "judge", "rule": "族内 Holm（4）"},
    {"family": "E3", "test_id": "E3c", "metric": "temporal_specificity",
     "comparison": [SYSTEM_CA, SYSTEM_BPLUS], "categories": ["A", "B", "C"],
     "question_set": "A/B/C 80 题",
     "source": "judge", "rule": "族内 Holm（4）"},
    {"family": "E3", "test_id": "E3d", "metric": "boundary_honesty",
     "comparison": [SYSTEM_CA, SYSTEM_BPLUS], "categories": list("ABCDEF"),
     "question_set": "全 116 题",
     "source": "judge", "rule": "族内 Holm（4）"},
    {"family": "描述", "test_id": "DESC_JUDGE_F_D1", "metric": "temporal_specificity",
     "comparison": [SYSTEM_CA, SYSTEM_BPLUS], "categories": ["F"],
     "source": "judge", "rule": "仅点估计、区间与题数；无 p、不进 Holm"},
    {"family": "描述", "test_id": "DESC_JUDGE_F_D3", "metric": "overall_value",
     "comparison": [SYSTEM_CA, SYSTEM_BPLUS], "categories": ["F"],
     "source": "judge", "rule": "仅点估计、区间与题数；无 p、不进 Holm"},
    {"family": "描述", "test_id": "DESC_HUMAN_DE_D3", "metric": "overall_value",
     "comparison": [SYSTEM_CA, SYSTEM_BPLUS], "categories": ["D", "E"],
     "question_set": "人工正式包 D/E 8 题",
     "source": "human", "rule": "仅点估计、区间与题数；无 p、不进 Holm"},
]
INTERPRETATION = '''1. **确认关系**：P1 是唯一主检验。S1 始终报告，但仅当 P1 通过、且 S1 双侧 p<0.05 且差>0 时称"人工确认"。N1 只支持"D/E 合并 27 题等权 D3 差高于 −0.5"的不劣化结论，不表示 D、E 分别通过，也不替代 E 类编造风险证据。探索族不能替代失败的主检验；不宣称全部检验共同控制在 0.05。
2. P1 显著不自动授权"人工认为更有价值"；解释继续受《人工评估手册 v1》第 23 行（人机一致性低时只报人工小样本结论）与第 184 行（人际 ordinal α<0.667 时只作方向性表述）约束。"人机一致性高"的具体判据在 #12 方案中锁定并由 R19 引用。低一致性不得通过更换维度、评估者或比较对象补救。
3. 符号翻转以家族间独立、零假设下家族差向量联合中心对称为假设，该假设不由评分尺度或盲评标签随机化自动保证；结果不宣称为无分布假设的精确均值检验。P1 54、S1 18、E2c 16、人工 D/E 8 个家族，后几项区间尾部覆盖较不稳定。
4. 区间反映既定生成与评分重复汇总后的题目家族变异；不单独估计共同 run 效应、评估者总体变异或模型版本变化。人工结果针对本次三名评估者与既定分层样本（ABC 配额 8/6/5，非全量 36/26/18 比例），S1 不解释为全量 80 题均值差的无偏估计。
5. judge 与人工均用匿名标识，但输出内容可能提示系统类型（MEMO_R17 F#38），不宣称完全盲法；比较估计的是既定完整系统及其信息条件的差异，不单独识别预测信息、路由、排列或评委偏好的因果贡献；保留原回答，不改写。'''


def require(condition, message):
    if not condition:
        raise ValueError(message)


def warn(warnings, message):
    warnings.append(message)


def check_tree(value, context):
    """任何层级的降级标记与非有限数值均拒绝。"""
    if isinstance(value, dict):
        for key, item in value.items():
            require(not (key == "degraded" and item is True), f"{context}: degraded=True")
            check_tree(item, f"{context}/{key}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            check_tree(item, f"{context}/{index}")
    elif isinstance(value, float):
        require(math.isfinite(value), f"{context}: 非有限数值")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"JSON 重复键: {key}")
        result[key] = value
    return result


def parse_json(text, context):
    payload = json.loads(text, object_pairs_hook=unique_object)
    check_tree(payload, context)
    return payload


def read_json(path, hashes, frozen=None):
    path = Path(path)
    digest = file_sha256(path)
    if frozen is not None:
        require(digest == frozen, f"{path}: 输入 SHA-256 身份不符")
    payload = parse_json(path.read_text(encoding="utf-8"), str(path))
    require(file_sha256(path) == digest, f"{path}: 读取期间文件改变")
    hashes[str(path)] = digest
    return payload


def path_token(value):
    """接受仓库相对路径或本仓库绝对路径，不按 basename 猜来源。"""
    require(isinstance(value, str) and bool(value), "来源路径必须是非空字符串")
    path = Path(value)
    if path.is_absolute():
        try:
            path = path.relative_to(REPO)
        except ValueError as exc:
            raise ValueError(f"不在冻结仓库内的来源路径: {value}") from exc
    require(".." not in path.parts, f"来源路径含上级目录: {value}")
    return path.as_posix()


def same_source(actual, expected, context):
    require(path_token(actual) == expected, f"{context}: source 身份不符: {actual}")


def unique_file(directory, pattern):
    paths = sorted(directory.glob(pattern))
    require(len(paths) == 1 and paths[0].is_file(),
            f"{directory}/{pattern}: 候选须恰为一个文件，实际 {paths}")
    return paths[0]


def index_rows(rows, expected, context, id_field="id", category_required=False):
    require(isinstance(rows, list), f"{context}: 记录必须为列表")
    indexed = {}
    for row in rows:
        qid = row[id_field]
        require(qid in expected, f"{context}: 未知或不在预定题集的题号 {qid}")
        require(qid not in indexed, f"{context}: 重复题号 {qid}")
        if category_required or "category" in row:
            require(row["category"] == expected[qid]["category"], f"{context}/{qid}: 类别不符")
        indexed[qid] = row
    require(set(indexed) == set(expected), f"{context}: 题集缺失，不完整输入不能视为 null")
    return indexed


def check_systems(actual, expected, context):
    require(isinstance(actual, (dict, list, tuple)) and len(actual) == len(expected)
            and set(actual) == set(expected), f"{context}: 系统缺失、重复或未知")


def score_value(value, context, warnings, ordinal=False):
    if value is None:
        warn(warnings, f"{context}: null，不计 0、不进有效配对分母")
        return None
    if ordinal:
        require(type(value) is int and 1 <= value <= 5, f"{context}: 分数须为 1–5 整数或 null")
    else:
        require(type(value) in (int, float) and math.isfinite(value), f"{context}: 须为有限数值或 null")
    return value


def load_comparisons(expected, hashes):
    for run, relative in COMPARISON_PATHS.items():
        payload = read_json(REPO / relative, hashes, FROZEN_SHA256[relative])
        require(type(payload["run_meta"]["run_id"]) is int
                and payload["run_meta"]["run_id"] == run, f"{relative}: run_id 不符")
        check_systems(payload["run_meta"]["systems"], SYSTEMS, relative)
        rows = index_rows(payload["results"], expected, relative, category_required=True)
        for qid, row in rows.items():
            check_systems(row["answers"], SYSTEMS, f"{relative}/{qid}")


def load_ragas(expected, hashes, warnings):
    payload = read_json(REPO / RAGAS_PATH, hashes, FROZEN_SHA256[RAGAS_PATH])
    same_source(payload["meta"]["result_file"], COMPARISON_PATHS[1], RAGAS_PATH)
    check_systems(payload["meta"]["systems"], SYSTEMS, RAGAS_PATH)
    check_systems(payload["per_question"], SYSTEMS, RAGAS_PATH)
    values = {}
    for system in SYSTEMS:
        rows = index_rows(payload["per_question"][system], expected, RAGAS_PATH, "query_id")
        for qid, row in rows.items():
            for metric in ("faithfulness", "answer_relevancy"):
                values[(1, qid, system, metric)] = score_value(
                    row[metric], f"RAGAS/{qid}/{system}/{metric}", warnings)
    return {"values": values, "runs": [1], "questions": set(expected)}


def load_ablation(expected, hashes, warnings):
    values = {}
    b_questions = {qid: q for qid, q in expected.items() if q["category"] == "B"}
    for run in (1, 2, 3):
        root = REPO / f"data/results/R14_main/run{run}"
        for variant, directory in (("strict", "main"), ("loose", "loose"), ("medium", "medium")):
            path = unique_file(root / "eval/08" / directory, "v3_strict_*.json")
            payload = read_json(path, hashes)
            source = (COMPARISON_PATHS[run] if variant == "strict" else
                      f"data/results/R14_main/run{run}/prompt_ablation_{variant}_run{run}.json")
            same_source(payload["source"], source, str(path))
            systems = SYSTEMS if variant == "strict" else (SYSTEM_A, SYSTEM_B, SYSTEM_CA)
            check_systems(payload["system_names"], systems, str(path))
            rows = index_rows(payload["results"], expected, str(path), category_required=True)
            for qid, row in rows.items():
                check_systems(row["systems"], systems, f"{path}/{qid}")
                for system, scores in row["systems"].items():
                    value = score_value(scores["value_hit_rate"],
                                        f"{path}/{qid}/{system}/value_hit_rate", warnings)
                    if system == SYSTEM_CA:
                        values[(run, qid, variant, "value_hit_rate")] = value
        path = unique_file(root / "eval/07", "ablation_b_*_strict.json")
        payload = read_json(path, hashes)
        source = f"data/results/R14_main/run{run}/{path.name.removesuffix('_strict.json')}.json"
        same_source(payload["source"], source, str(path))
        rows = index_rows(payload["strict_results"], b_questions, str(path))
        for qid, row in rows.items():
            check_systems(row["systems"], (SYSTEM_C, SYSTEM_CA), f"{path}/{qid}")
            for system, scores in row["systems"].items():
                values[(run, qid, system, "city_value_hit_rate")] = score_value(
                    scores["city_value_hit_rate"], f"{path}/{qid}/{system}/city_value_hit_rate", warnings)
    return {"values": values, "runs": [1, 2, 3], "questions": set(expected)}


def validate_judge_payloads(payloads, expected, warnings):
    """纯内存校验；rows.run 是 judge 重复序号，绝非生成 run。"""
    require(len(payloads) == 3, "judge 文件数必须恰为 3")
    values, seen_sources, seen_keys, counts = {}, set(), set(), {}
    source_runs = {path: run for run, path in COMPARISON_PATHS.items()}
    for payload in payloads:
        check_tree(payload, "judge")
        meta = payload["meta"]
        source = path_token(meta["source_file"])
        require(source in source_runs, f"judge source_file 不在冻结清单: {source}")
        require(source not in seen_sources, f"judge source_file 重复: {source}")
        seen_sources.add(source)
        run = source_runs[source]
        require(meta["judge"] == "qwen-max", "judge 评委须为 qwen-max")
        require(type(meta["repeat"]) is int and meta["repeat"] == 1, "judge repeat 须为 1")
        require(type(meta["temperature"]) in (int, float) and meta["temperature"] == 0,
                "judge temperature 须为 0")
        check_systems(meta["systems"], SYSTEMS, source)
        require(len(meta["ids"]) == 116 and set(meta["ids"]) == set(expected), "judge meta.ids 不符")
        rows = payload["rows"]
        require(len(rows) == 116 * 4, f"{source}: judge 每文件须恰为 116×4 行")
        file_keys = set()
        count = {"n_failed": 0, "n_gen_failed": 0, "n_error_nonempty": 0, "n_forced_null": 0}
        for row in rows:
            qid, system, repeat = row["id"], row["system"], row["run"]
            require(qid in expected, f"judge 未知题号: {qid}")
            require(system in SYSTEMS, f"judge 未知系统: {system}")
            require(row["category"] == expected[qid]["category"], f"judge/{qid}: 类别不符")
            require(type(repeat) is int and repeat == 1, f"judge/{qid}: judge 重复序号须为 1")
            key = (run, qid, system, repeat)
            require(key not in seen_keys, f"judge 重复键: {key}")
            seen_keys.add(key)
            file_keys.add((qid, system))
            error, gen_failed = row["error"], row.get("gen_failed", False)
            require(error is None or isinstance(error, str), f"judge/{key}: error 类型不符")
            require(type(gen_failed) is bool, f"judge/{key}: gen_failed 须为布尔值")
            scores = row["scores"]
            require(set(scores) == set(DIMENSIONS), f"judge/{key}: 分数列缺失或未知")
            require(not (error or gen_failed) or all(v is None for v in scores.values()),
                    f"judge/{key}: error/gen_failed 与非空分数冲突")
            count["n_error_nonempty"] += bool(error)
            count["n_gen_failed"] += gen_failed
            count["n_failed"] += bool(error) and not gen_failed
            for metric in DIMENSIONS:
                value = scores[metric]
                if metric == "temporal_specificity" and row["category"] in ("D", "E"):
                    require(value is None, f"judge/{key}: D/E D1 必须强制 null")
                    count["n_forced_null"] += 1
                else:
                    value = score_value(value, f"judge/{key}/{metric}", warnings, ordinal=True)
                values[(run, qid, system, metric)] = value
        require(file_keys == {(qid, system) for qid in expected for system in SYSTEMS},
                f"{source}: judge 题目×系统网格不完整")
        counts[str(run)] = count
    require(seen_sources == set(source_runs), "judge 冻结输入不完整")
    return {"values": values, "runs": [1, 2, 3], "questions": set(expected), "counts": counts}


def parse_human_csv(text):
    reader = csv.DictReader(io.StringIO(text))
    fields = ["qid", "label", *DIMENSIONS]
    require(reader.fieldnames is not None and len(reader.fieldnames) == len(fields)
            and set(reader.fieldnames) == set(fields), "人工 CSV 列缺失、重复或未知")
    rows = list(reader)
    require(all(set(row) == set(fields) and all(v is not None for v in row.values()) for row in rows),
            "人工 CSV 行字段数不符")
    return rows


def validate_human_rows(rows, evaluator_key, expected, evaluator, warnings):
    require(len(rows) == 120, f"评估者 {evaluator}: 人工行数必须为 120")
    order, assignment = evaluator_key["order"], evaluator_key["assignment"]
    require(len(order) == len(set(order)) == 30 and set(assignment) == set(order),
            f"评估者 {evaluator}: key 题集须为 30 题且 assignment 完整")
    require(not (set(order) & CALIBRATION_IDS), "人工 key 出现校准题")
    require(set(order) <= set(expected), "人工 key 出现未知题号")
    for qid in order:
        require(len(assignment[qid]) == 4, f"人工 key/{qid}: 标签数须为 4")
        check_systems(list(assignment[qid].values()), SYSTEMS, f"人工 key/{qid}")
    values, seen = {}, set()
    for row in rows:
        qid, label = row["qid"], row["label"]
        require(qid not in CALIBRATION_IDS, f"人工出现校准题: {qid}")
        require(qid in expected and qid in assignment, f"人工未知或不在 key 中的题号: {qid}")
        require(label in assignment[qid], f"人工/{qid}: 未知标签 {label}")
        require((qid, label) not in seen, f"人工重复键: {(qid, label)}")
        seen.add((qid, label))
        system = assignment[qid][label]
        for metric in DIMENSIONS:
            raw = row[metric].strip()
            require(raw == "" or raw in ("1", "2", "3", "4", "5"),
                    f"人工/{evaluator}/{qid}/{label}/{metric}: 须为 1–5 整数或空白")
            value = int(raw) if raw else None
            values[(evaluator, qid, system, metric)] = score_value(
                value, f"人工/{evaluator}/{qid}/{label}/{metric}", warnings, ordinal=True)
    require(seen == {(qid, label) for qid in order for label in assignment[qid]},
            f"评估者 {evaluator}: CSV 题集/标签与 key 不符")
    return values


def load_human(directory, key_path, expected, hashes, warnings):
    key = read_json(key_path, hashes, frozen=FROZEN_SHA256[KEY_PATH])
    same_source(key["source_file"], COMPARISON_PATHS[1], "人工 key")
    check_systems(key["systems"], SYSTEMS, "人工 key")
    require(set(key["evaluators"]) == {"1", "2", "3"}, "人工 key 须有三位评估者")
    paths = [Path(directory) / f"evaluator_{run}_scores.csv" for run in (1, 2, 3)]
    require(all(path.is_file() for path in paths), "人工评估者文件缺失，不降为两人均值")
    values, questions = {}, None
    for evaluator, path in enumerate(paths, 1):
        digest = file_sha256(path)
        rows = parse_human_csv(path.read_text(encoding="utf-8-sig"))
        require(file_sha256(path) == digest, f"{path}: 读取期间文件改变")
        hashes[str(path)] = digest
        evaluator_key = key["evaluators"][str(evaluator)]
        values.update(validate_human_rows(rows, evaluator_key, expected, evaluator, warnings))
        current = set(evaluator_key["order"])
        if questions is not None:
            require(current == questions, "人工三位评估者题集不一致")
        questions = current
    return {"values": values, "runs": [1, 2, 3], "questions": questions}


def paired_differences(values, runs, qids, comparison, metric, warnings, context, complete=False):
    """先在同一 run/评估者内配对，再按题汇总；缺记录与记录值 null 严格区分。"""
    differences, dropped, reasons = {}, [], {}
    by_run = {run: {} for run in sorted(runs)}
    for qid in sorted(qids):
        paired, missing = [], []
        for run in sorted(runs):
            keys = [(run, qid, system, metric) for system in comparison]
            require(all(key in values for key in keys), f"{context}/{qid}/{run}: 缺少预定记录")
            left, right = [values[key] for key in keys]
            if left is None or right is None:
                missing.append(run)
                warn(warnings, f"{context}/{qid}/run{run}: 双侧未同时有效，不计 0、不进配对分母")
                continue
            require(all(type(v) in (int, float) and math.isfinite(v) for v in (left, right)),
                    f"{context}/{qid}/{run}: 非有限配对分数")
            difference = float(left - right)
            require(math.isfinite(difference), f"{context}/{qid}/{run}: 配对差非有限")
            paired.append(difference)
            by_run[run][qid] = difference
        if not paired or (complete and missing):
            dropped.append(qid)
            reasons[qid] = (f"三位评估者双侧评分未齐全，缺失评估者 {missing}" if complete
                            else f"无任何双侧有效 run，缺失 run {missing}")
            warn(warnings, f"{context}/{qid}: 整题剔除；{reasons[qid]}")
        else:
            differences[qid] = sum(paired) / len(paired)
    per_run = {}
    for run in sorted(runs):
        # 人工逐评估者描述亦限定为正式纳入的完整题集。
        valid = [value for qid, value in by_run[run].items() if qid in differences]
        per_run[str(run)] = sum(valid) / len(valid) if valid else None
        if not valid:
            warn(warnings, f"{context}/run{run}: 无有效配对，逐 run 差记 null")
    return differences, dropped, reasons, per_run


def cluster_samples(differences, families, inferential=True):
    qids = sorted(differences)
    require(bool(qids), "检验 n=0，拒绝输出")
    groups = {}
    for qid in qids:
        groups.setdefault(families[qid], []).append(differences[qid])
    family_ids = sorted(groups)
    sums = np.array([sum(groups[family]) for family in family_ids], dtype=float)
    sizes = np.array([len(groups[family]) for family in family_ids], dtype=int)
    n_families = len(family_ids)
    # 抽中家族的所有题等权；重复家族按重数计入分子、分母。
    rng = np.random.default_rng(SEED)
    draws = rng.integers(0, n_families, size=(B, n_families))
    bootstrap = sums[draws].sum(axis=1) / sizes[draws].sum(axis=1)
    flips = None
    if inferential:
        rng = np.random.default_rng(SEED)
        signs = rng.choice(np.array([-1, 1]), size=(B, n_families))
        flips = (signs * sums).sum(axis=1) / len(qids)
    return bootstrap, flips, n_families


def statistics(differences, families, inferential=True):
    bootstrap, flips, n_families = cluster_samples(differences, families, inferential)
    values = [differences[qid] for qid in sorted(differences)]
    mean_diff = sum(values) / len(values)
    ci_low, ci_high = np.percentile(bootstrap, [2.5, 97.5], method="linear")
    p_raw = None
    if inferential:
        count = int(np.count_nonzero(np.abs(flips) >= abs(mean_diff) - TOLERANCE))
        p_raw = (1 + count) / (B + 1)
    return {"n_questions": len(values), "n_families": n_families,
            "mean_diff": mean_diff, "ci_low": float(ci_low), "ci_high": float(ci_high),
            "p_raw": p_raw, "p_holm": None,
            "up": sum(v > 0 for v in values), "tie": sum(v == 0 for v in values),
            "down": sum(v < 0 for v in values)}


def holm(p_values):
    require(all(type(p) in (int, float) and math.isfinite(p) and 0 <= p <= 1 for p in p_values),
            "Holm 输入必须为有限概率")
    adjusted, previous = [None] * len(p_values), 0.0
    for rank, index in enumerate(sorted(range(len(p_values)), key=lambda i: (p_values[i], i))):
        previous = min(1.0, max(previous, (len(p_values) - rank) * p_values[index]))
        adjusted[index] = previous
    return adjusted


def build_results(datasets, expected, warnings):
    results = []
    families = {qid: q.get("parent_id", qid) for qid, q in expected.items()}
    for entry in REGISTRY:
        if entry["source"] not in datasets:
            continue
        data = datasets[entry["source"]]
        qids = sorted(qid for qid in data["questions"] if expected[qid]["category"] in entry["categories"])
        differences, dropped, reasons, per_run = paired_differences(
            data["values"], data["runs"], qids, entry["comparison"], entry["metric"],
            warnings, entry["test_id"], complete=entry["source"] == "human")
        require(bool(differences), f"{entry['test_id']}: n=0，拒绝输出")
        result = dict(entry)
        result.update(statistics(differences, families, inferential=entry["family"] != "描述"))
        result.update(n_dropped_null=len(dropped), dropped_null_ids=dropped,
                      dropped_null_reasons=reasons, question_ids=sorted(differences),
                      per_question_diff={qid: differences[qid] for qid in sorted(differences)},
                      per_run_diff=per_run if len(data["runs"]) > 1 else None, decision=None)
        if entry["test_id"] == "P1":
            result["decision"] = "pass" if result["p_raw"] < 0.05 and result["mean_diff"] > 0 else "fail"
        elif entry["test_id"] == "N1":
            result["decision"] = "noninferior" if result["ci_low"] > -0.5 else "not"
        results.append(result)
    for family, size in (("E1", 4), ("E2", 3), ("E3", 4)):
        selected = [result for result in results if result["family"] == family]
        if selected:
            require(len(selected) == size, f"{family}: 族内检验不完整")
            for result, adjusted in zip(selected, holm([r["p_raw"] for r in selected])):
                result["p_holm"] = adjusted
    primary = next((r for r in results if r["test_id"] == "P1"), None)
    for result in results:
        if result["test_id"] == "S1":
            result["confirmation"] = (
                "未联合输入 P1，不能判定人工确认" if primary is None else
                "人工确认" if primary["decision"] == "pass" and result["p_raw"] < 0.05
                and result["mean_diff"] > 0 else "未满足人工确认条件")
    return results


def to_markdown(report):
    def fmt(value):
        return "null" if value is None else f"{value:.9g}"

    lines = ["# R19 配对显著性检验", "",
             "| 检验 | 族 | 指标 | 比较（左−右） | 题数/家族数 | 剔除 null 题数 | 均值差 | 95% 区间 | p | Holm p | 升/平/降 | 判定 |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in report["results"]:
        decision = r.get("confirmation", r["decision"]) or "—"
        lines.append(f"| {r['test_id']} | {r['family']} | {r['metric']} | {' − '.join(r['comparison'])} | "
                     f"{r['n_questions']}/{r['n_families']} | {r['n_dropped_null']} | {fmt(r['mean_diff'])} | "
                     f"[{fmt(r['ci_low'])}, {fmt(r['ci_high'])}] | {fmt(r['p_raw'])} | {fmt(r['p_holm'])} | "
                     f"{r['up']}/{r['tie']}/{r['down']} | {decision} |")
    lines += ["", "## 逐 run 差与剔除题号", ""]
    for r in report["results"]:
        details = {"per_run_diff": r["per_run_diff"], "dropped_null_reasons": r["dropped_null_reasons"]}
        lines.append(f"- {r['test_id']}: {json.dumps(details, ensure_ascii=False, allow_nan=False)}")
    if "judge_counts" in report["meta"]:
        lines += ["", "judge 失败计数（评估失败与生成失败分开）：",
                  json.dumps(report["meta"]["judge_counts"], ensure_ascii=False)]
    lines += ["", "## 告警", ""]
    lines += [f"- {message}" for message in report["warnings"]] or ["无"]
    lines += ["", "## 解释约束（预注册原文）", "", INTERPRETATION, ""]
    return "\n".join(lines)


def run(args):
    require(args.sources is not None, "必须指定 --sources")
    sources = [source.strip() for source in args.sources.split(",")]
    require(bool(sources) and len(sources) == len(set(sources))
            and set(sources) <= {"ragas", "ablation", "judge", "human"}, "未知或重复 source")
    require(args.out_dir is not None, "--out-dir 必填")
    out_dir = Path(args.out_dir)
    require(not out_dir.exists() and not out_dir.is_symlink(), f"输出目录已存在，拒绝覆盖: {out_dir}")
    if "judge" in sources:
        require(args.judge_files is not None and len(args.judge_files) == 3, "--judge-files 必须恰为 3 个文件")
    else:
        require(args.judge_files is None, "--judge-files 需要 --sources judge")
    require("human" not in sources or args.human_dir is not None, "human 必须指定 --human-dir")
    # 自检分支不导入题库；正式运行只取 id/category/parent_id。
    from test_queries import TEST_QUERIES

    expected = {q["id"]: {key: q[key] for key in ("id", "category", "parent_id") if key in q}
                for q in TEST_QUERIES}
    require(len(expected) == len(TEST_QUERIES) == 116, "正式题集须为 116 个唯一题号")
    require(len({q.get("parent_id", qid) for qid, q in expected.items()}) == 90, "正式题集须为 90 个家族")
    warnings, hashes, datasets = [], {}, {}
    hashes[str(REPO / "test_queries.py")] = file_sha256(REPO / "test_queries.py")
    load_comparisons(expected, hashes)
    if "ragas" in sources:
        datasets["ragas"] = load_ragas(expected, hashes, warnings)
    if "ablation" in sources:
        datasets["ablation"] = load_ablation(expected, hashes, warnings)
    if "judge" in sources:
        payloads = [read_json(path, hashes) for path in args.judge_files]
        datasets["judge"] = validate_judge_payloads(payloads, expected, warnings)
    if "human" in sources:
        datasets["human"] = load_human(args.human_dir, args.key, expected, hashes, warnings)
    # 即使 n=0 随后抛错，也让已发现的 null 告警可见。
    try:
        results = build_results(datasets, expected, warnings)
    finally:
        for message in warnings:
            print(f"[告警] {message}")
    meta = {"git_commit": git_commit(), "input_sha256": dict(sorted(hashes.items())),
            "numpy_version": np.__version__, "seed": SEED, "B": B, "REGISTRY": REGISTRY,
            "sources": sorted(sources), "frozen_sha256": FROZEN_SHA256}
    if "judge" in datasets:
        meta["judge_counts"] = datasets["judge"]["counts"]
    report = {"meta": meta, "results": results, "warnings": warnings}
    serialized = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    markdown = to_markdown(report)
    out_dir.mkdir(parents=True, exist_ok=False)
    with (out_dir / "significance.json").open("x", encoding="utf-8") as handle:
        handle.write(serialized)
    with (out_dir / "significance.md").open("x", encoding="utf-8") as handle:
        handle.write(markdown)
    print(f"[完成] {out_dir / 'significance.json'}\n[完成] {out_dir / 'significance.md'}")
    return 0


def self_test():
    """八项均调用正式统计或装载校验函数；仅哈希反例读临时文件，不调用 git。"""
    def check(condition, message):
        require(condition, message)

    def raises(function, text):
        try:
            function()
        except ValueError as exc:
            check(text in str(exc), f"异常原因不符: {exc}")
        else:
            raise AssertionError(f"应拒绝: {text}")

    def case_one():
        result = statistics({"q1": 0.0, "q2": 0.0}, {"q1": "g", "q2": "h"})
        check(result["p_raw"] == 1 and result["ci_low"] == result["ci_high"] == 0, "零差失败")
        result = statistics({"q1": 0.5}, {"q1": "g"})
        check(result["p_raw"] == 1, "单家族非零差失败")

    def case_two():
        differences = {f"q{i:02}": 0.5 for i in range(12)}
        result = statistics(differences, {qid: qid for qid in differences})
        check(result["p_raw"] < 0.002 and result["ci_low"] == result["ci_high"] == 0.5,
              "12 家族同向差失败")

    def case_three():
        differences = {"q1": 1.0, "q2": 1.0, "q3": -1.0}
        families = {"q1": "g", "q2": "g", "q3": "h"}
        bootstrap, flips, _ = cluster_samples(differences, families)
        result = statistics(differences, families)
        check(result["mean_diff"] == 1 / 3 and result["p_raw"] == 1, "已知点估计/p 失败")
        check(set(bootstrap.tolist()) == {1.0, 1 / 3, -1.0}, "bootstrap 题目权重错误")
        check(set(flips.tolist()) == {1 / 3, -1 / 3, 1.0, -1.0}, "翻转统计量错误")

    def case_four():
        values = {(run, qid, system, "m"): None
                  for run in (1, 2, 3) for qid in ("q1", "q2") for system in ("X", "Y")}
        for run, left, right in ((1, 4, 1), (2, None, 5), (3, 2, 1)):
            values[(run, "q1", "X", "m")] = left
            values[(run, "q1", "Y", "m")] = right
        warnings = []
        differences, dropped, reasons, per_run = paired_differences(
            values, [1, 2, 3], ["q1", "q2"], ["X", "Y"], "m", warnings, "合成")
        check(differences == {"q1": 2.0} and dropped == ["q2"] and "q2" in reasons
              and per_run == {"1": 3.0, "2": None, "3": 1.0} and bool(warnings), "非对称缺失失败")
        complete, dropped, _, _ = paired_differences(
            values, [1, 2, 3], ["q1", "q2"], ["X", "Y"], "m", [], "人工", complete=True)
        check(not complete and dropped == ["q1", "q2"], "S1 完整三人规则失败")

    def case_five():
        for actual, wanted in (([0.01, 0.04, 0.03], [0.03, 0.06, 0.06]),
                               ([0.04, 0.01, 0.03], [0.06, 0.03, 0.06]),
                               ([0.02, 0.02], [0.04, 0.04]), ([0.6, 0.7], [1.0, 1.0])):
            check(holm(actual) == wanted, f"Holm 失败: {actual}")

    def case_six():
        differences = {f"q{i:02}": (i - 8) / 7 for i in range(19)}
        families = {qid: f"g{i // 3}" for i, qid in enumerate(sorted(differences))}
        first = statistics(differences, families)
        statistics({"other": 2.0}, {"other": "g"})
        second = statistics(dict(reversed(list(differences.items()))), families)
        check(json.dumps(first, sort_keys=True) == json.dumps(second, sort_keys=True), "重复/顺序不变性失败")
        first_samples = cluster_samples(differences, families)
        second_samples = cluster_samples(differences, families)
        check(all(np.array_equal(a, b) for a, b in zip(first_samples[:2], second_samples[:2])),
              "随机样本逐位复现失败")

    def case_seven():
        expected = {f"Q{i:03}": {"category": "A"} for i in range(116)}
        payloads = []
        for run in (1, 2, 3):
            rows = [{"id": qid, "category": "A", "system": system, "run": 1,
                     "scores": {metric: 3 for metric in DIMENSIONS}, "error": None}
                    for qid in expected for system in SYSTEMS]
            payloads.append({"meta": {"source_file": COMPARISON_PATHS[run], "judge": "qwen-max",
                                      "repeat": 1, "temperature": 0, "systems": list(SYSTEMS),
                                      "ids": list(expected)}, "rows": rows, "summary": {}})
        valid = validate_judge_payloads(payloads, expected, [])
        check(len(valid["values"]) == 3 * 116 * 4 * 3, "judge 合法对照失败")
        broken = copy.deepcopy(payloads)
        broken[0]["rows"][1] = copy.deepcopy(broken[0]["rows"][0])
        raises(lambda: validate_judge_payloads(broken, expected, []), "重复键")
        unknown = copy.deepcopy(payloads)
        unknown[0]["meta"]["source_file"] = "data/results/unknown.json"
        raises(lambda: validate_judge_payloads(unknown, expected, []), "不在冻结清单")
        raises(lambda: validate_judge_payloads(payloads[:2], expected, []), "文件数")
        order = sorted(expected)[:30]
        labels = ["甲", "乙", "丙", "丁"]
        key = {"order": order, "assignment": {qid: dict(zip(labels, SYSTEMS)) for qid in order}}
        text = ",".join(["qid", "label", *DIMENSIONS]) + "\n"
        text += "\n".join(f"{qid},{label},3,3,3" for qid in order for label in labels)
        rows = parse_human_csv(text)
        check(len(validate_human_rows(rows, key, expected, 1, [])) == 120 * 3, "人工合法对照失败")
        calibration = copy.deepcopy(rows)
        calibration[0]["qid"] = "A_GL_03"
        raises(lambda: validate_human_rows(calibration, key, expected, 1, []), "校准题")
        raises(lambda: validate_human_rows(rows[:-1], key, expected, 1, []), "行数")

    def case_eight():
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "key.json"
            path.write_text('{"key": 1}\n', encoding="utf-8")
            digest = file_sha256(path)
            changed = ("0" if digest[0] != "0" else "1") + digest[1:]
            raises(lambda: read_json(path, {}, frozen=changed), "SHA-256")

    failures = 0
    for label, function in zip("①②③④⑤⑥⑦⑧", (case_one, case_two, case_three, case_four,
                                                case_five, case_six, case_seven, case_eight)):
        try:
            function()
            print(f"{label} PASS")
        except Exception as exc:
            failures += 1
            print(f"{label} FAIL: {type(exc).__name__}: {exc}")
    return 1 if failures else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", help="逗号分隔：ragas,ablation,judge,human")
    parser.add_argument("--judge-files", nargs="+")
    parser.add_argument("--human-dir")
    parser.add_argument("--key", default=KEY_PATH)
    parser.add_argument("--out-dir", help="正式运行必填；目录存在即拒绝")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    return self_test() if args.self_test else run(args)


if __name__ == "__main__":
    raise SystemExit(main())
