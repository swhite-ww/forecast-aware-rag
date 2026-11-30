#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""R15 敏感性汇总：零 API，先核验输入绑定，再汇总已评分结果。

读取约定（在 AutoDL 仓库根目录运行）：
  ROOT/k{10,30,70}_seed{1,2,3}/comparison_run{S}.json
  ROOT/k*_seed*/eval/v3_strict_*.json（每格恰 1 个）
  ROOT/da/k{KK}_seed{S}/da_*.json
  ROOT/da/clean_run{R}/da_*.json
  ROOT/da/floor_run{A}_vs_run{B}/da_*.json（A|B 为 2|1、3|2、1|3）
  ROOT/noise_inputs/forecasts_noise_k{KK}_seed{S}.json
  ROOT/noise_inputs/build_meta_k{KK}_seed{S}.json
  CLEAN_ROOT/run{R}/eval/08/main/v3_strict_*.json
  CLEAN_ROOT/run{R}/comparison_run{R}.json
所有通配路径须恰有 1 个文件；输出 ROOT/summary.json 与 ROOT/summary.md，禁止覆盖。
"""
import argparse
import importlib
import json
import math
from pathlib import Path

from run_meta import file_sha256
from test_queries import TEST_QUERIES

REPO = Path(__file__).resolve().parent
SYSTEM = "SystemC_CA_ForecastRAG"
CATEGORIES = ("A", "B", "C", "ALL")
METRICS = (
    "n_scored", "n_scored_clr", "n_claims_scorable", "n_near_tie_excluded",
    "DA_clean", "DA_follow", "claim_DA_clean", "DA_clean_clr",
    "data_flip_rate_paired", "n_paired", "response_change_rate", "rho",
    "retrieval_miss_rate", "null_rate",
)
PAIR_METRICS = ("data_flip_rate_paired", "n_paired", "response_change_rate", "rho")
FIELDS = ("query", "category", "city", "months", "flow_pref")
NOTES = [
    "DA_clean = 污染条件下可评分回答对 clean 真值的一致率；分母随噪声变化，clr 只部分缓解选择变化。",
    "DA_follow = 原 DA，对所给污染数据的跟随率。A 类不定义 claim_DA_clean。",
    "seed s 与 clean run{s} 是预先固定的运行索引配对，不是共享 LLM 随机种子；服务端时间漂移不能排除。",
    "k=0 的配对指标来自 floor：run1|run3、run2|run1、run3|run2；三组复用同三次运行，非独立样本。",
    "floor 是历史 clean 回答的抽取变化参照，不做底噪相减；ρ 只是两种粗粒度变化率之比，ρ<1 不直接表示抑制传播。",
    "value_hit 衡量对所给数据的引用匹配，不衡量 clean 决策正确性。",
    "静态检索有序列表变化只报告，作为端到端扰动的伴随因素；仅 C_CA 曲线不能证明相对 Static-RAG 的优势消失。",
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def unique_file(directory, pattern):
    paths = sorted(Path(directory).glob(pattern))
    require(len(paths) == 1, f"{directory}/{pattern}: 须恰 1 个文件，实际 {paths}")
    return paths[0]


def index_rows(rows, expected, source):
    by_id = {r["id"]: r for r in rows}
    require(len(rows) == len(by_id) == len(expected) and set(by_id) == set(expected),
            f"{source}: 题号须唯一且与预期 {len(expected)} 题一致")
    return by_id


def same_path(actual, expected, source):
    require(isinstance(actual, str) and bool(actual), f"{source}: 缺路径")
    require(Path(actual).resolve() == Path(expected).resolve(),
            f"{source}: 路径不一致: {actual} != {expected}")


def check_fields(row, expected, source):
    for key in FIELDS:
        a = row.get(key) if key in ("months", "flow_pref") else row[key]
        b = expected.get(key) if key in ("months", "flow_pref") else expected[key]
        require(a == b, f"{source}/{row['id']}: {key} 不一致")


def split_retrieval(row):
    ans = row["answers"][SYSTEM]
    ids, types = ans["retrieved_doc_ids"], ans["retrieved_types"]
    require(len(ids) == len(types), f"{row['id']}: retrieved_doc_ids/types 长度不等")
    require(all(t in ("forecast", "attraction") for t in types),
            f"{row['id']}: 未知检索类型")
    return ([i for i, t in zip(ids, types) if t == "forecast"],
            [i for i, t in zip(ids, types) if t != "forecast"])


def check_comparison(path, run_id, expected, noisy=False):
    data = read_json(path)
    rows = index_rows(data["results"], expected, path)
    meta = data["run_meta"]
    require(data["n_queries"] == meta["n_queries_planned"] == 116,
            f"{path}: 题数不是 116")
    require(meta["run_id"] == run_id, f"{path}: run_id 与目录不一致")
    require(meta["n_gen_failed"] == 0 and meta["failed"] == [], f"{path}: 有生成失败")
    if noisy:
        require(meta["systems"] == [SYSTEM], f"{path}: 噪声格须仅 C_CA")
    for qid, row in rows.items():
        check_fields(row, expected[qid], path)
        if noisy:
            require(set(row["answers"]) == {SYSTEM}, f"{path}/{qid}: 系统列表错误")
        ans = row["answers"][SYSTEM]
        require("error" not in ans and isinstance(ans["response"], str)
                and bool(ans["response"].strip()), f"{path}/{qid}: C_CA 生成失败")
        split_retrieval(row)
    return data, rows


def check_da(path, comparison_path, comparison, expected, forecast_hash, da,
             clean_path=None, clean_rows=None):
    payload = read_json(path)
    rows = index_rows(payload["rows"], expected, path)
    meta = payload["meta"]
    require(meta["system"] == SYSTEM, f"{path}: 17 系统错误")
    same_path(meta["in"], comparison_path, f"{path}: in")
    require(meta["in_sha256"] == file_sha256(comparison_path), f"{path}: comparison 哈希错误")
    require(meta["forecasts_sha256"] == forecast_hash, f"{path}: forecasts 哈希错误")
    inputs = comparison["run_meta"].get("data_inputs")
    require(meta["in_data_inputs"] == inputs, f"{path}: data_inputs 未原样绑定")
    require(meta["binding_check"] == ("matched" if inputs is not None else "skipped_no_data_inputs"),
            f"{path}: binding_check 错误")
    if inputs is not None:
        require(inputs["forecast_sha256"] == forecast_hash, f"{path}: 预测绑定错误")
        same_path(meta["forecasts_abs"], inputs["forecast_path"], f"{path}: forecasts_abs")
    else:
        same_path(meta["forecasts_abs"], REPO / "data/forecasts.json", f"{path}: forecasts_abs")
    same_path(meta["forecasts"], meta["forecasts_abs"], f"{path}: forecasts")
    for qid, row in rows.items():
        require(row["category"] == expected[qid]["category"]
                and row["query"] == expected[qid]["query"], f"{path}/{qid}: DA 题目不一致")
        da.validate_score_row(row)
    if clean_path is None:
        require(meta["clean_in"] is None and meta["clean_in_sha256"] is None
                and payload["clean_rows"] is None, f"{path}: clean 基线不应含配对")
    else:
        same_path(meta["clean_in"], clean_path, f"{path}: clean_in")
        require(meta["clean_in_sha256"] == file_sha256(clean_path), f"{path}: 配对哈希错误")
        paired = index_rows(payload["clean_rows"], expected, f"{path}: clean_rows")
        require(paired == clean_rows, f"{path}: 配对评分行与 clean 基线不一致")
    # 从逐题判定重算汇总，防止缺字段或陈旧 summary 被直接纳入均值。
    computed = da.aggregate(payload["rows"], payload["clean_rows"])
    require(payload["summary"] == computed, f"{path}: summary 与 rows 重算不一致")
    return payload, rows


def check_eval(path, comparison_path, comp_rows, noisy=False, chroma_dir=None,
               forecast_hash=None, build_meta=None):
    payload = read_json(path)
    same_path(payload["source"], comparison_path, f"{path}: source")
    rows = index_rows(payload["results"], comp_rows, path)
    if noisy:
        require(payload["allow_missing_meta"] is False, f"{path}: 禁用 allow_missing_meta")
        same_path(payload["chroma_dir"], chroma_dir, f"{path}: chroma_dir")
        require(payload["chroma_build_meta"] == build_meta, f"{path}: build_meta 未原样绑定")
        require(payload["chroma_build_meta"]["forecast_sha256"] == forecast_hash,
                f"{path}: 评估库预测哈希错误")
    summary = payload["summary"]
    require(summary["n_gen_failed"][SYSTEM] == 0 and summary["n_valid"][SYSTEM] == 116,
            f"{path}: 08 有评分失败")
    for qid, row in rows.items():
        require(row["query"] == comp_rows[qid]["query"]
                and row["category"] == comp_rows[qid]["category"], f"{path}/{qid}: 题面/类别不一致")
        score = row["systems"][SYSTEM]
        if noisy:
            require(score["n_forecast_ids"] == len(split_retrieval(comp_rows[qid])[0]),
                    f"{path}/{qid}: 08 与 comparison 预测检索数不符")
        v = score["value_hit_rate"]
        require(type(v) in (int, float) and math.isfinite(v) and 0 <= v <= 1,
                f"{path}/{qid}: value_hit 非法或评分失败")
    values = {}
    for cat in ("overall", "A", "B", "C", "D", "E", "F"):
        selected = [r for r in payload["results"] if cat == "overall" or r["category"] == cat]
        require(bool(selected), f"{path}: 缺类别 {cat}")
        value = sum(r["systems"][SYSTEM]["value_hit_rate"] for r in selected) / len(selected)
        stored = (summary["overall"][SYSTEM] if cat == "overall"
                  else summary["by_category"][cat][SYSTEM])["value_hit_rate"]
        require(value == stored, f"{path}/{cat}: value_hit 汇总不一致")
        values[cat] = value
    return values


def retrieval_rates(rows, clean_rows):
    counts = {"static_ordered_equal": 0, "forecast_set_different": 0,
              "forecast_same_set_different_order": 0}
    for qid, row in rows.items():
        forecast, static = split_retrieval(row)
        clean_forecast, clean_static = split_retrieval(clean_rows[qid])
        counts["static_ordered_equal"] += static == clean_static
        counts["forecast_set_different"] += set(forecast) != set(clean_forecast)
        counts["forecast_same_set_different_order"] += (
            set(forecast) == set(clean_forecast) and forecast != clean_forecast)
    return {key: count / len(rows) for key, count in counts.items()}


def seed_stats(values, reasons=None, clean=False):
    """只对有效值求均值与极差，null 逐 seed 解释，绝不补零。"""
    require(len(values) == 3, "每档必须有三个运行索引")
    reasons = reasons if reasons is not None else [None] * 3
    valid = []
    for value, reason in zip(values, reasons):
        if value is None:
            require(bool(reason), "null 必须有原因")
        else:
            require(type(value) in (int, float) and math.isfinite(value), "指标须为有限数值")
            valid.append(value)
    label = f"{len(valid)} 个有效{'运行' if clean else 'seed'}的均值"
    if not clean and len(valid) == 3:
        label = "三 seed 均值"
    return {
        "by_seed": {str(s): v for s, v in enumerate(values, 1)},
        "n_valid": len(valid), "mean_label": label,
        "mean": sum(valid) / len(valid) if valid else None,
        "min": min(valid) if valid else None, "max": max(valid) if valid else None,
        "range": max(valid) - min(valid) if valid else None,
        "null_reasons": {str(s): reason for s, reason in enumerate(reasons, 1) if values[s - 1] is None},
    }


def summarize_level(cells, clean=False):
    result = {"decision": {}, "value_hit": {}, "label_flip_count": seed_stats(
        [c["label_flip_count"] for c in cells], clean=clean)}
    for cat in CATEGORIES:
        summaries = [c["decision"][cat] for c in cells]
        result["decision"][cat] = {
            metric: seed_stats([a[metric] for a in summaries],
                               [a["null_reasons"].get(metric) for a in summaries], clean)
            for metric in METRICS}
        statuses = sorted({status for a in summaries for status in a["status_counts"]})
        result["decision"][cat]["status_counts"] = {
            status: seed_stats([a["status_counts"].get(status, 0) for a in summaries], clean=clean)
            for status in statuses}
    for cat in ("overall", "A", "B", "C", "D", "E", "F"):
        result["value_hit"][cat] = seed_stats([c["value_hit"][cat] for c in cells], clean=clean)
    if not clean:
        result["retrieval"] = {key: seed_stats([c["retrieval"][key] for c in cells])
                               for key in cells[0]["retrieval"]}
    return result


def to_markdown(report):
    lines = ["# R15 敏感性全量汇总", ""] + [f"> {note}" for note in NOTES]
    for level, data in report["levels"].items():
        lines += ["", f"## k={level}", "",
                  "| 类/层 | 指标 | 索引1 | 索引2 | 索引3 | 均值 | 极差 | 有效数 | 均值口径 / null 原因 |",
                  "|---|---|---|---|---|---|---|---|---|"]
        entries = []
        for cat, metrics in data["decision"].items():
            for name, value in metrics.items():
                if name == "status_counts":
                    entries.extend((cat, f"status:{status}", stats) for status, stats in value.items())
                else:
                    entries.append((cat, name, value))
        entries.extend(("value_hit", cat, stats) for cat, stats in data["value_hit"].items())
        entries.extend(("检索", key, stats) for key, stats in data.get("retrieval", {}).items())
        entries.append(("36城×月", "标签翻转数", data["label_flip_count"]))
        for cat, name, stats in entries:
            def fmt(value):
                return "null" if value is None else f"{value:.6g}"
            values = [fmt(stats["by_seed"][str(s)]) for s in (1, 2, 3)]
            note = stats["mean_label"] + "；" + json.dumps(stats["null_reasons"], ensure_ascii=False)
            lines.append(f"| {cat} | {name} | " + " | ".join(values)
                         + f" | {fmt(stats['mean'])} | {fmt(stats['range'])} | {stats['n_valid']} | {note} |")
    return "\n".join(lines) + "\n"


def run(root, clean_root, da_root=None, out_dir=None):
    root, clean_root = Path(root).resolve(), Path(clean_root).resolve()
    check_extractor = da_root is not None
    da_root = Path(da_root).resolve() if check_extractor else root / "da"
    out_dir = Path(out_dir).resolve() if out_dir is not None else root
    outputs = [out_dir / "summary.json", out_dir / "summary.md"]
    require(not any(p.exists() for p in outputs), f"输出已存在，不覆盖: {outputs}")
    expected = {q["id"]: q for q in TEST_QUERIES}
    abc = {qid: q for qid, q in expected.items() if q["category"] in ("A", "B", "C")}
    require(len(TEST_QUERIES) == len(expected) == 116 and len(abc) == 80, "正式题集大小不符")
    da = importlib.import_module("17_da_extract")
    clean_forecasts = REPO / "data/forecasts.json"
    da.load_forecast_table(clean_forecasts)
    clean_hash = file_sha256(clean_forecasts)
    clean_records = {(r["city"], r["month"]): r for r in read_json(clean_forecasts)["records"]}
    clean_data, clean_rows, clean_da, clean_da_rows, clean_paths, clean_values = {}, {}, {}, {}, {}, {}
    sources = {}
    extractor_metas = []
    for s in (1, 2, 3):
        path = clean_root / f"run{s}/comparison_run{s}.json"
        clean_paths[s] = path
        clean_data[s], clean_rows[s] = check_comparison(path, s, expected)
        dp = unique_file(da_root / f"clean_run{s}", "da_*.json")
        clean_da[s], clean_da_rows[s] = check_da(dp, path, clean_data[s], abc, clean_hash, da)
        extractor_metas.append(clean_da[s]["meta"])
        require(clean_da[s]["meta"]["noise"] is None, f"{dp}: clean 含噪声")
        for row in clean_da_rows[s].values():
            require(row["aligned_clean"] == row["aligned"], f"{dp}: clean 两口径不一致")
            for claim in row.get("claims", []):
                require(claim["consistent_clean"] == claim["consistent"], f"{dp}: clean 主张不一致")
        ep = unique_file(clean_root / f"run{s}/eval/08/main", "v3_strict_*.json")
        clean_values[s] = check_eval(ep, path, clean_rows[s])
        sources[f"clean_run{s}"] = {"comparison": str(path), "da": str(dp), "eval": str(ep)}

    cells = {"0": []}
    for a, b in ((1, 3), (2, 1), (3, 2)):
        dp = unique_file(da_root / f"floor_run{a}_vs_run{b}", "da_*.json")
        floor, floor_rows = check_da(dp, clean_paths[a], clean_data[a], abc, clean_hash,
                                    da, clean_paths[b], clean_da_rows[b])
        extractor_metas.append(floor["meta"])
        require(floor_rows == clean_da_rows[a] and floor["meta"]["noise"] is None,
                f"{dp}: floor 当前行与 clean 不一致")
        decision = {}
        for cat in CATEGORIES:
            decision[cat] = dict(clean_da[a]["summary"][cat])
            decision[cat]["null_reasons"] = dict(decision[cat]["null_reasons"])
            for metric in PAIR_METRICS:
                decision[cat][metric] = floor["summary"][cat][metric]
                decision[cat]["null_reasons"].pop(metric, None)
                if metric in floor["summary"][cat]["null_reasons"]:
                    decision[cat]["null_reasons"][metric] = floor["summary"][cat]["null_reasons"][metric]
        cells["0"].append({"seed": a, "paired_clean_run": b, "decision": decision,
                           "value_hit": clean_values[a], "label_flip_count": 0})
        sources[f"floor_run{a}_vs_run{b}"] = str(dp)

    for kk in (10, 30, 70):
        cells[str(kk)] = []
        for s in (1, 2, 3):
            tag = f"k{kk}_seed{s}"
            path = root / tag / f"comparison_run{s}.json"
            data, rows = check_comparison(path, s, expected, noisy=True)
            fp = root / "noise_inputs" / f"forecasts_noise_{tag}.json"
            bp = root / "noise_inputs" / f"build_meta_{tag}.json"
            forecast, build_meta = read_json(fp), read_json(bp)
            da.load_forecast_table(fp)
            forecast_hash = file_sha256(fp)
            noise = forecast["noise"]
            require((noise["level"], noise["seed"], noise["w"]) == (kk / 100, s, 0),
                    f"{fp}: level/seed/w 与目录不符")
            inputs = data["run_meta"]["data_inputs"]
            require(inputs["noise"] == noise, f"{path}: noise 与预测文件不一致")
            require(inputs["forecast_sha256"] == build_meta["forecast_sha256"] == forecast_hash,
                    f"{tag}: comparison/归档输入/build_meta 预测哈希不一致")
            require(inputs["chroma_build_meta"] == build_meta, f"{tag}: build_meta 未原样绑定")
            forecast_path = REPO / "data/noise" / f"forecasts_noise_{tag}.json"
            docs_path = REPO / "data/noise" / f"forecast_docs_{tag}.json"
            chroma_dir = REPO / "data/noise" / f"chroma_{tag}"
            for record, field, expected_path in (
                    (inputs, "forecast_path", forecast_path), (build_meta, "forecast_path", forecast_path),
                    (inputs, "docs_path", docs_path), (build_meta, "docs_path", docs_path),
                    (inputs, "chroma_dir", chroma_dir), (build_meta, "chroma_dir", chroma_dir)):
                same_path(record[field], expected_path, f"{tag}: {field}")
            n_flips = 0
            for record in forecast["records"]:
                original = clean_records[(record["city"], record["month"])]
                for field in ("predicted_tourists_10k", "seasonal_coef", "season_label"):
                    require(record[f"clean_{field}"] == original[field],
                            f"{fp}: {record['city']}/{record['month']} clean_{field} 不符")
                n_flips += record["season_label"] != original["season_label"]
            require(n_flips == noise["n_label_flips"], f"{fp}: 标签翻转计数不符")
            da.check_pairing(data, clean_data[s])
            dp = unique_file(da_root / tag, "da_*.json")
            decision, _ = check_da(dp, path, data, abc, forecast_hash, da,
                                   clean_paths[s], clean_da_rows[s])
            extractor_metas.append(decision["meta"])
            require(decision["meta"]["noise"] == noise, f"{dp}: noise 不一致")
            ep = unique_file(root / tag / "eval", "v3_strict_*.json")
            values = check_eval(ep, path, rows, True, chroma_dir, forecast_hash, build_meta)
            cells[str(kk)].append({"seed": s, "paired_clean_run": s,
                                   "decision": decision["summary"], "value_hit": values,
                                   "retrieval": retrieval_rates(rows, clean_rows[s]),
                                   "label_flip_count": n_flips})
            sources[tag] = {"comparison": str(path), "da": str(dp), "eval": str(ep),
                            "forecast": str(fp), "build_meta": str(bp),
                            "forecast_sha256": forecast_hash}
            print(f"[PASS] {tag}: 116 题 / 80 DA 行 / 输入绑定 / 08 预测数；标签翻转 {n_flips}/36")
    report = {"root": str(root), "clean_root": str(clean_root), "system": SYSTEM,
              "notes": NOTES, "sources": sources, "cells": cells,
              "levels": {k: summarize_level(v, clean=k == "0") for k, v in cells.items()}}
    if check_extractor:
        hashes = [m.get("extractor_sha256") for m in extractor_metas]
        require(len(hashes) == 15 and all(isinstance(h, str) and bool(h) for h in hashes),
                "15 组 DA 必须全部含非空 extractor_sha256")
        require(len(set(hashes)) == 1, "15 组 DA 的 extractor_sha256 不一致")
        versions = [m.get("extractor_version") for m in extractor_metas]
        require(all(isinstance(v, str) and bool(v) for v in versions)
                and len(set(versions)) == 1, "15 组 DA 的 extractor_version 缺失或不一致")
        report["meta"] = {"extractor_sha256": hashes[0], "extractor_version": versions[0]}
    markdown = to_markdown(report)
    out_dir.mkdir(parents=True, exist_ok=True)
    with outputs[0].open("x", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")
    with outputs[1].open("x", encoding="utf-8") as f:
        f.write(markdown)
    print(f"[OK] {outputs[0]}\n[OK] {outputs[1]}")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default="data/results/R15_sensitivity")
    parser.add_argument("--clean-root", default="data/results/R14_main")
    parser.add_argument("--da-root", default=None, help="DA 目录，默认 ROOT/da；显式指定时校验抽取器版本")
    parser.add_argument("--out-dir", default=None, help="summary 输出目录，默认 ROOT；禁止覆盖")
    args = parser.parse_args()
    run(args.root, args.clean_root, args.da_root, args.out_dir)
