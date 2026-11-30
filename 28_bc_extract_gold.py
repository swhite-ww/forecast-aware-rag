#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""R16：生成 B/C 盲标包、校验金标准、评估抽取器并汇总 DA 对照；零 API。

在仓库根目录运行，所有相对数据路径均相对于 REPO：
  python 28_bc_extract_gold.py --make-packets --set dev --out-dir DIR
  python 28_bc_extract_gold.py --check --set dev --packets-dir DIR \
      --gold GOLD.jsonl --extractor-path 17_da_extract.py --out-dir OUT --tag new
  python 28_bc_extract_gold.py --summarize --check-files F1 F2 F3 --out-dir DIR
私有 *_inputs.json 不属于标注材料。已有输出一律报错，不覆盖。
"""
import argparse
import hashlib
import importlib.util
import json
import sys
from datetime import datetime, timezone
from math import lcm
from pathlib import Path


REPO = Path(__file__).resolve().parent
SYSTEM = "SystemC_CA_ForecastRAG"
DEV_QIDS = (
    "B_01 B_02 B_09 B_11 B_12 B_14 B_16 B_19 B_20 B_21 B_24 B_25 B_26 "
    "C_01 C_03 C_04 C_07 C_09 C_10 C_14 C_16 C_20"
).split()
TEST_QIDS = (
    "B_03 B_04 B_05 B_06 B_07 B_08 B_10 B_13 B_15 B_17 B_18 B_22 B_23 "
    "C_02 C_08 C_11 C_12 C_13 C_15 C_17 C_18 C_19"
).split()
SETS = {
    "dev": (DEV_QIDS, ("r14_run1", "r14_run2", "r14_run3"), 66),
    "test1": (TEST_QIDS, ("r14_run1", "r14_run2", "k10_seed1", "k30_seed1", "k70_seed1"), 110),
    "test2": (TEST_QIDS, ("r14_run3", "k10_seed2", "k30_seed2", "k70_seed2"), 88),
}
LABELS = ("高峰期", "次高峰", "平季", "淡季")
TYPES = ("T1", "T2", "T3", "T4")
STATUSES = ("ok", "label_only", "near_tie_only", "null_extract", "retrieval_miss")
PACKET_FIELDS = {
    "set", "answer_id", "source_tag", "qid", "category", "query", "entities",
    "set_match", "response", "response_sha256",
}
INPUT_FIELDS = {
    "comparison", "comparison_sha256", "forecasts", "forecasts_sha256",
    "retrieved_doc_ids", "response_sha256",
}
GOLD_FIELDS = {"set", "answer_id", "qid", "claims", "ambiguous"}
CLAIM_FIELDS = {"type", "entities", "direction", "basis", "form", "label", "quote"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def repo_path(path):
    path = Path(path)
    return (path if path.is_absolute() else REPO / path).resolve()


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def file_sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def unique_object(pairs):
    """JSON 对象重键也是输入损坏，不能让 json 静默覆盖。"""
    result = {}
    for key, value in pairs:
        require(key not in result, f"JSON 对象含重复字段 {key}")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"JSON 含非法常量 {value}")


def parse_json(text, source):
    try:
        return json.loads(text, object_pairs_hook=unique_object, parse_constant=reject_constant)
    except ValueError as exc:
        raise ValueError(f"{source}: {exc}") from exc


def read_json(path):
    return parse_json(Path(path).read_text(encoding="utf-8"), path)


def read_jsonl(path):
    rows = []
    with Path(path).open(encoding="utf-8") as fh:
        for lineno, line in enumerate(fh, 1):
            require(bool(line.strip()), f"{path}:{lineno}: 空行")
            row = parse_json(line, f"{path}:{lineno}")
            require(isinstance(row, dict), f"{path}:{lineno}: 须为 JSON 对象")
            rows.append(row)
    return rows


def load_extractor(path):
    path = repo_path(path)
    require(path.is_file(), f"抽取器文件不存在: {path}")
    spec = importlib.util.spec_from_file_location("r16_bc_extractor", path)
    require(spec is not None and spec.loader is not None, f"无法加载抽取器: {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    require(mod.ROOT.resolve() == REPO, f"抽取器 ROOT 不等于 REPO: {mod.ROOT} != {REPO}")
    return mod


def expected_answers(set_name):
    qids, tags, count = SETS[set_name]
    answer_ids = [f"{tag}:{qid}" for tag in tags for qid in qids]
    require(len(answer_ids) == len(set(answer_ids)) == count, f"{set_name}: 固定划分行数错误")
    return answer_ids


def source_paths(tag):
    if tag.startswith("r14_run"):
        run = tag.removeprefix("r14_run")
        return (REPO / f"data/results/R14_main/run{run}/comparison_run{run}.json",
                REPO / "data/forecasts.json")
    seed = tag.split("_seed")[1]
    root = REPO / "data/results/R15_sensitivity"
    return (root / tag / f"comparison_run{seed}.json",
            root / "noise_inputs" / f"forecasts_noise_{tag}.json")


def check_binding(data, forecast_hash, source):
    meta = data.get("run_meta", {})
    require(isinstance(meta, dict), f"{source}: run_meta 须为对象")
    inputs = meta.get("data_inputs")
    if inputs is not None:
        require(isinstance(inputs, dict), f"{source}: data_inputs 须为对象")
        if "forecast_sha256" in inputs:
            require(inputs["forecast_sha256"] == forecast_hash,
                    f"{source}: comparison 的 forecast_sha256 与所用 forecasts 不一致")


def question_spec(mod, question, city_cfg, answer_id):
    category = question.get("category")
    require(category == question["id"][0] and category in ("B", "C"),
            f"{answer_id}: category 与 qid 不符")
    require(isinstance(question.get("query"), str) and bool(question["query"].strip()),
            f"{answer_id}: 题面缺失")
    # 17:134–148 会将 B 多月截为首月，必须在 build_spec 前检查有效月份。
    months = mod._field_months(question) or mod.months_in(question["query"])
    require(category != "B" or len(months) <= 1, f"{answer_id}: B 题含多个月份 {months}")
    spec = mod.build_spec(question, city_cfg)
    require(isinstance(spec, dict) and spec.get("kind") == category,
            f"{answer_id}: 无有效 B/C spec: {spec}")
    require(category != "B" or len(spec["months"]) == 1,
            f"{answer_id}: B spec 必须恰有一个月份")
    return spec


def collect_dataset(mod, set_name, bound_inputs=None):
    """按固定来源读回答；check 时路径及哈希先与私有映射逐条核验。"""
    answer_ids = expected_answers(set_name)
    if bound_inputs is not None:
        require(isinstance(bound_inputs, dict) and set(bound_inputs) == set(answer_ids),
                f"{set_name}: inputs 的 answer_id 集合不符")
    city_cfg = mod._load_city_config()
    sources, packets, inputs, contexts = {}, [], {}, {}
    for answer_id in answer_ids:
        tag, qid = answer_id.split(":")
        comparison_path, forecasts_path = source_paths(tag)
        bound = None if bound_inputs is None else bound_inputs[answer_id]
        if bound_inputs is not None:
            require(isinstance(bound, dict) and set(bound) == INPUT_FIELDS,
                    f"{answer_id}: inputs 字段不符")
            for field, expected in (("comparison", comparison_path), ("forecasts", forecasts_path)):
                require(isinstance(bound[field], str) and bool(bound[field]),
                        f"{answer_id}: inputs 缺 {field} 路径")
                require(repo_path(bound[field]) == expected.resolve(),
                        f"{answer_id}: inputs 的 {field} 不属于固定来源")
            comparison_path, forecasts_path = repo_path(bound["comparison"]), repo_path(bound["forecasts"])
        if tag not in sources:
            comparison_hash, forecast_hash = file_sha256(comparison_path), file_sha256(forecasts_path)
            data = read_json(comparison_path)
            require(isinstance(data, dict) and isinstance(data.get("results"), list),
                    f"{comparison_path}: 缺 results 列表")
            by_id = {}
            for question in data["results"]:
                require(isinstance(question, dict) and isinstance(question.get("id"), str),
                        f"{comparison_path}: 题目缺 id")
                require(question["id"] not in by_id, f"{comparison_path}: 重复题号 {question['id']}")
                by_id[question["id"]] = question
            check_binding(data, forecast_hash, comparison_path)
            sources[tag] = (by_id, comparison_hash, forecast_hash)
        by_id, comparison_hash, forecast_hash = sources[tag]
        if bound is not None:
            require(bound["comparison_sha256"] == comparison_hash, f"{answer_id}: comparison 哈希不符")
            require(bound["forecasts_sha256"] == forecast_hash, f"{answer_id}: forecasts 哈希不符")
        require(qid in by_id, f"{answer_id}: comparison 缺题目")
        question = by_id[qid]
        answers = question.get("answers")
        require(isinstance(answers, dict) and isinstance(answers.get(SYSTEM), dict),
                f"{answer_id}: 缺 {SYSTEM} 回答")
        answer = answers[SYSTEM]
        response = answer.get("response")
        require("error" not in answer and isinstance(response, str) and bool(response.strip()),
                f"{answer_id}: 回答缺失、为空或带 error")
        retrieved_ids = answer.get("retrieved_doc_ids")
        require(isinstance(retrieved_ids, list) and all(isinstance(x, str) for x in retrieved_ids),
                f"{answer_id}: retrieved_doc_ids 须为字符串列表")
        spec = question_spec(mod, question, city_cfg, answer_id)
        response_hash = sha256_text(response)
        if bound is not None:
            require(bound["response_sha256"] == response_hash, f"{answer_id}: response 哈希不符")
            require(bound["retrieved_doc_ids"] == retrieved_ids, f"{answer_id}: retrieved_doc_ids 不符")
        packets.append({
            "set": set_name, "answer_id": answer_id, "source_tag": tag, "qid": qid,
            "category": spec["kind"], "query": question["query"],
            "entities": list(spec["cities"] if spec["kind"] == "B" else spec["months"]),
            "set_match": bool(spec.get("set_match")), "response": response,
            "response_sha256": response_hash,
        })
        inputs[answer_id] = {
            "comparison": str(comparison_path.relative_to(REPO)), "comparison_sha256": comparison_hash,
            "forecasts": str(forecasts_path.relative_to(REPO)), "forecasts_sha256": forecast_hash,
            "retrieved_doc_ids": retrieved_ids, "response_sha256": response_hash,
        }
        contexts[answer_id] = {"spec": spec, "forecasts": forecasts_path}
    require(len(packets) == SETS[set_name][2], f"{set_name}: 回答行数不符")
    return packets, inputs, contexts


def new_outputs(paths):
    require(not any(p.exists() or p.is_symlink() for p in paths), f"输出已存在，不覆盖: {paths}")


def write_text(path, text):
    with path.open("x", encoding="utf-8") as fh:
        fh.write(text)


def json_text(value):
    return json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n"


def packets_markdown(packets):
    lines = []
    for packet in packets:
        lines += [f"## {packet['answer_id']}", ""]
        for key, value in packet.items():
            if key != "response":
                lines.append(f"- {key}: {json.dumps(value, ensure_ascii=False)}")
        # 缩进代码块保留回答原文，回答自带 Markdown 不会破坏每条回答的分节。
        lines += ["", "response:", ""] + ["    " + line for line in packet["response"].split("\n")]
        lines.append("")
    return "\n".join(lines) + "\n"


def make_packets(set_name, out_dir):
    paths = [out_dir / f"{set_name}{suffix}" for suffix in (".jsonl", ".md", "_inputs.json")]
    new_outputs(paths)
    mod = load_extractor(REPO / "17_da_extract.py")
    packets, inputs, _ = collect_dataset(mod, set_name)
    jsonl = "".join(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n" for row in packets)
    contents = (jsonl, packets_markdown(packets), json_text(inputs))
    out_dir.mkdir(parents=True, exist_ok=True)
    for path, content in zip(paths, contents):
        write_text(path, content)
        print(f"[OK] {path}")


def index_packets(rows, set_name):
    expected = set(expected_answers(set_name))
    packets = {}
    for row in rows:
        answer_id = row.get("answer_id")
        require(isinstance(answer_id, str), "packets: answer_id 缺失或不是字符串")
        require(answer_id in expected and answer_id not in packets, f"{answer_id}: packets 额外或重复行")
        require(set(row) == PACKET_FIELDS, f"{answer_id}: packets 字段不符或夹带额外信息")
        tag, qid = answer_id.split(":")
        require((row["set"], row["source_tag"], row["qid"], row["category"])
                == (set_name, tag, qid, qid[0]), f"{answer_id}: packets 身份字段不符")
        entities = row["entities"]
        require(isinstance(entities, list) and bool(entities), f"{answer_id}: packets 实体缺失")
        require(all(type(e) is (str if qid[0] == "B" else int) for e in entities),
                f"{answer_id}: packets 实体类型错误")
        require(len(entities) == len(set(entities)), f"{answer_id}: packets 实体重复")
        require(type(row["set_match"]) is bool, f"{answer_id}: set_match 须为 bool")
        response = row["response"]
        require(isinstance(response, str) and bool(response.strip()), f"{answer_id}: packets 回答缺失")
        require(row["response_sha256"] == sha256_text(response), f"{answer_id}: packets 回答哈希不符")
        packets[answer_id] = row
    require(set(packets) == expected, f"packets 缺 answer_id: {sorted(expected - set(packets))}")
    return packets


def validate_claim(claim, packet, mod, index):
    source = f"{packet['answer_id']}: claims[{index}]"
    require(isinstance(claim, dict) and set(claim) == CLAIM_FIELDS, f"{source}: 主张字段不符")
    ctype, entities = claim["type"], claim["entities"]
    direction, basis, form, label = (claim[k] for k in ("direction", "basis", "form", "label"))
    require(ctype in TYPES, f"{source}: 未知 type {ctype}")
    require(isinstance(entities, list), f"{source}: entities 须为列表")
    entity_type = str if packet["category"] == "B" else int
    require(all(type(e) is entity_type and e in packet["entities"] for e in entities),
            f"{source}: 实体须为 spec 内的完整城市名或整数月份")
    require(len(entities) == len(set(entities)), f"{source}: 同一主张实体重复")
    require(isinstance(claim["quote"], str) and bool(claim["quote"].strip()),
            f"{source}: quote 须为非空字符串")
    extra = {}
    if ctype == "T1":
        require(len(entities) == 1 and direction is None and basis == "label"
                and label in LABELS and form is None, f"{source}: T1 约束不符")
        extra["label"] = label
    elif ctype == "T2":
        require(form in ("extreme", "pair") and basis in ("value", "label") and label is None,
                f"{source}: T2 form/basis/label 约束不符")
        if form == "extreme":
            require(not packet["set_match"], f"{source}: set_match 题不允许 T2 extreme")
            require(len(entities) == 1 and direction in ("low", "high"),
                    f"{source}: T2 extreme 实体/方向不符")
        else:
            require(len(entities) == 2 and direction == "lt", f"{source}: T2 pair 须为 [lo,hi]、lt")
        extra["form"] = form
    elif ctype == "T3":
        require(len(entities) == 2 and entities == sorted(entities, key=str)
                and direction is None and basis == "value" and form is None and label is None,
                f"{source}: T3 须有两个按 sorted(key=str) 排列的实体及规定空字段")
    else:
        require(packet["set_match"] and len(entities) == 1 and direction in ("low", "high")
                and basis == "label" and form is None and label is None, f"{source}: T4 约束不符")
    return mod._mk(ctype, entities, direction, basis, source=claim["quote"], **extra)


def validate_gold(rows, packets, mod):
    gold = {}
    for row in rows:
        answer_id = row.get("answer_id")
        require(isinstance(answer_id, str), "gold: answer_id 缺失或不是字符串")
        require(answer_id in packets, f"{answer_id}: gold 额外 answer_id")
        require(answer_id not in gold, f"{answer_id}: gold 重复 answer_id")
        require(set(row) == GOLD_FIELDS, f"{answer_id}: gold 字段不符")
        packet = packets[answer_id]
        require(row["set"] == packet["set"] and row["qid"] == packet["qid"],
                f"{answer_id}: gold 的 qid/set 与 packets 不符")
        require(isinstance(row["claims"], list) and isinstance(row["ambiguous"], list),
                f"{answer_id}: claims/ambiguous 须为列表")
        claims = {}
        for index, raw in enumerate(row["claims"]):
            claim = validate_claim(raw, packet, mod, index)
            claims.setdefault(claim["key"], claim)
        for index, ambiguous in enumerate(row["ambiguous"]):
            require(isinstance(ambiguous, dict) and set(ambiguous) == {"quote", "reason"},
                    f"{answer_id}: ambiguous[{index}] 字段不符")
            require(all(isinstance(v, str) and bool(v.strip()) for v in ambiguous.values()),
                    f"{answer_id}: ambiguous[{index}] quote/reason 须为非空字符串")
        gold[answer_id] = {"claims": list(claims.values()), "ambiguous_count": len(row["ambiguous"])}
    require(set(gold) == set(packets), f"gold 缺 answer_id: {sorted(set(packets) - set(gold))}")
    return gold


def score_claims(mod, claims, answer_id):
    # 与 17_da_extract.py:832–847 的 _score_BC 对齐：同一 scorable 集合，
    # status==ok 时全部 consistent / consistent_clean 才 aligned；其余为 None。
    for claim in claims:
        require(all(type(claim.get(k)) is bool for k in ("scorable", "consistent", "consistent_clean")),
                f"{answer_id}: 主张缺合法判定字段")
    scorable = [c for c in claims if c["scorable"]]
    n_ok = sum(1 for c in scorable if c["consistent"])
    n_ok_clean = sum(1 for c in scorable if c["consistent_clean"])
    status = mod.status_from_claims(claims)
    require(status in STATUSES, f"{answer_id}: 未知 B/C status {status}")
    require(status != "ok" or bool(scorable), f"{answer_id}: ok 却没有可评分主张")
    return {"status": status, "aligned": (n_ok == len(scorable)) if status == "ok" else None,
            "aligned_clean": (n_ok_clean == len(scorable)) if status == "ok" else None,
            "claims": claims}


def relaxed_key(claim):
    # _mk 的 key 第四段为 basis；其余段逐字保留，T2 pair 实体顺序不变。
    parts = claim["key"].split("|")
    return tuple(parts[:3] + parts[4:])


def comparison_claims(claims, packet, mod):
    """仅生成集合比对副本；原始主张的判定、status 与 aligned 均不变。"""
    entities = packet["entities"]
    if packet["set_match"] or len(entities) != 2:
        return [dict(c) for c in claims]
    normalized = {}
    for claim in claims:
        copied = dict(claim)
        if claim["type"] == "T2" and claim.get("form") == "extreme":
            entity = claim["entities"][0]
            other = next(e for e in entities if e != entity)
            pair = [entity, other] if claim["direction"] == "low" else [other, entity]
            copied.update(mod._mk("T2", pair, "lt", claim["basis"], claim["source"], form="pair"))
        previous = normalized.get(copied["key"])
        if previous is None:
            normalized[copied["key"]] = copied
        else:
            # 同键原始主张任一可评分即纳入 P/R 分母，不重新判定规范化主张。
            previous["scorable"] = previous["scorable"] or copied["scorable"]
    return list(normalized.values())


def metric(numerator, denominator, qids, reason):
    return {"numerator": numerator, "denominator": denominator,
            "value": numerator / denominator if denominator else None,
            "n_questions": len(set(qids)), "min_step": 1 / denominator if denominator else None,
            "reason": None if denominator else reason}


def answer_metric(rows, value, reason):
    return metric(sum(value(r) for r in rows), len(rows), [r["qid"] for r in rows], reason)


def claim_metric(rows, side, scorable=False, ctype=None, relaxed=False):
    numerator, denominator, qids = 0, 0, set()
    other = "gold" if side == "extractor" else "extractor"
    key = relaxed_key if relaxed else lambda c: c["key"]
    for row in rows:
        claims = [c for c in row[side]["comparison_claims"] if (not scorable or c["scorable"])
                  and (ctype is None or c["type"] == ctype)]
        # 命中集合不做 scorable 过滤：P 对金标准全部键，R 对抽取器全部键。
        other_keys = {key(c) for c in row[other]["comparison_claims"]}
        numerator += sum(key(c) in other_keys for c in claims)
        denominator += len(claims)
        if claims:
            qids.add(row["qid"])
    return metric(numerator, denominator, qids, f"{side} 没有符合该指标条件的主张")


def summarize(rows):
    common = [r for r in rows if r["gold"]["status"] == r["extractor"]["status"] == "ok"]
    gold_ok = [r for r in rows if r["gold"]["status"] == "ok"]
    extractor_ok = [r for r in rows if r["extractor"]["status"] == "ok"]
    dropped = [r for r in gold_ok if r["extractor"]["status"] != "ok"]
    result = {
        "n_answers": len(rows), "n_questions": len({r["qid"] for r in rows}),
        "P": claim_metric(rows, "extractor", scorable=True),
        "R": claim_metric(rows, "gold", scorable=True),
        "relaxed_P": claim_metric(rows, "extractor", scorable=True, relaxed=True),
        "semantic_P": claim_metric(rows, "extractor"), "semantic_R": claim_metric(rows, "gold"),
        "semantic_by_type": {ctype: {"P": claim_metric(rows, "extractor", ctype=ctype),
                                      "R": claim_metric(rows, "gold", ctype=ctype)} for ctype in TYPES},
        "ok_retention": answer_metric(gold_ok, lambda r: r["extractor"]["status"] == "ok", "金标准无 ok 回答"),
        "dropped_gold_DA_clean": answer_metric(dropped, lambda r: r["gold"]["aligned_clean"], "无被丢回答"),
        "dropped_answer_ids": [r["answer_id"] for r in dropped],
        "coverage": {side: answer_metric(rows, lambda r: r[side]["status"] == "ok", "该层无回答")
                     for side in ("gold", "extractor")},
        "ambiguous_count": sum(r["ambiguous_count"] for r in rows),
        "agreement": {}, "paired": {}, "own_ok": {}, "status_transitions": {},
    }
    for name, field in (("DA_clean", "aligned_clean"), ("DA_follow", "aligned")):
        result["agreement"][field] = answer_metric(
            common, lambda r: r["extractor"][field] == r["gold"][field], "双方无共同 ok 回答")
        result["paired"][name] = {
            side: answer_metric(common, lambda r: r[side][field], "双方无共同 ok 回答")
            for side in ("gold", "extractor")}
        result["paired"][name]["delta"] = answer_metric(
            common, lambda r: int(r["extractor"][field]) - int(r["gold"][field]), "双方无共同 ok 回答")
        own = {"gold": answer_metric(gold_ok, lambda r: r["gold"][field], "金标准无 ok 回答"),
               "extractor": answer_metric(extractor_ok, lambda r: r["extractor"][field], "抽取器无 ok 回答")}
        g, e = own["gold"], own["extractor"]
        # 各自 ok 集合不同，以两分母的最小公倍数通分；不是配对样本数。
        denominator = lcm(e["denominator"], g["denominator"])
        numerator = (e["numerator"] * (denominator // e["denominator"])
                     - g["numerator"] * (denominator // g["denominator"])) if denominator else 0
        own["delta"] = metric(
            numerator, denominator, [r["qid"] for r in gold_ok + extractor_ok],
            "金标准或抽取器无 ok 回答；各自 ok 集合差值不可计算")
        result["own_ok"][name] = own
    for gold_status in STATUSES:
        result["status_transitions"][gold_status] = {}
        for extractor_status in STATUSES:
            cell = [r for r in rows if (r["gold"]["status"], r["extractor"]["status"])
                    == (gold_status, extractor_status)]
            result["status_transitions"][gold_status][extractor_status] = {
                **metric(len(cell), len(rows), [r["qid"] for r in rows], "该层无回答"),
                "count": len(cell), "cell_n_questions": len({r["qid"] for r in cell})}
    return result


def stratify(rows):
    groups = {"overall": rows}
    for category in ("B", "C"):
        groups[category] = [r for r in rows if r["category"] == category]
        for level in ("clean", "k10", "k30", "k70"):
            groups[f"{category}/{level}"] = [r for r in groups[category] if r["level"] == level]
    return {name: summarize(group) for name, group in groups.items()}


def evaluate_gate(strata):
    checks = [
        ("P", strata["overall"]["P"], ">=", 0.90),
        ("agreement_aligned_clean", strata["overall"]["agreement"]["aligned_clean"], ">=", 0.90),
    ]
    for category in ("B", "C"):
        checks.append((f"{category}_paired_delta_DA_clean", strata[category]["paired"]["DA_clean"]["delta"],
                       "abs<=", 0.05))
        checks.append((f"{category}_ok_retention", strata[category]["ok_retention"], ">=", 0.70))
    gate = {}
    for name, value, operator, threshold in checks:
        # 用分子/分母直接比较；空分母必须不通过，不能把 null 当成 0。
        passed = False
        if value["denominator"]:
            numerator = abs(value["numerator"]) if operator == "abs<=" else value["numerator"]
            boundary = threshold * value["denominator"]
            passed = numerator <= boundary if operator == "abs<=" else numerator >= boundary
        gate[name] = {**value, "operator": operator, "threshold": threshold, "pass": passed}
    return gate, all(item["pass"] for item in gate.values())


def metric_entries(node, prefix=""):
    if isinstance(node, dict):
        if "numerator" in node and "denominator" in node:
            yield prefix, node
        else:
            for key, value in node.items():
                yield from metric_entries(value, f"{prefix}/{key}" if prefix else key)


def report_markdown(report):
    lines = [f"# R16 B/C 抽取校验：{report['meta']['set']} / {report['meta']['tag']}", "",
             f"总通过：{report['pass']}", "", "## 输入与口径", "", "```json",
             json_text(report["meta"]).rstrip(), "```", ""]
    lines.extend(f"- {note}" for note in report["notes"])
    lines += ["", "## 门槛", "", "| 项目 | 值 | 分子/分母 | 独立题数 | 最小步长 | 门槛 | 通过 | 原因 |",
              "|---|---|---|---|---|---|---|---|"]
    for name, item in report["gate"].items():
        lines.append(f"| {name} | {json.dumps(item['value'])} | {item['numerator']}/{item['denominator']} | "
                     f"{item['n_questions']} | {json.dumps(item['min_step'])} | {item['operator']} {item['threshold']} | "
                     f"{item['pass']} | {item['reason'] or ''} |")
    for name, data in report["strata"].items():
        lines += ["", f"## {name}", "", f"回答数 {data['n_answers']}；独立题数 {data['n_questions']}；"
                  f"ambiguous 条数 {data['ambiguous_count']}。", "",
                  "| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |",
                  "|---|---|---|---|---|---|---|"]
        for metric_name, item in metric_entries(data):
            lines.append(f"| {metric_name} | {json.dumps(item['value'])} | {item['numerator']} | {item['denominator']} | "
                         f"{item['n_questions']} | {json.dumps(item['min_step'])} | {item['reason'] or ''} |")
        lines += ["", "被丢回答：" + json.dumps(data["dropped_answer_ids"], ensure_ascii=False)]
    lines += ["", "## 逐回答诊断", ""]
    for row in report["rows"]:
        lines += [f"### {row['answer_id']}", "", "```json", json_text(row).rstrip(), "```", ""]
    return "\n".join(lines) + "\n"


def check(set_name, packets_dir, gold_path, extractor_path, out_dir, tag):
    outputs = [out_dir / f"check_{set_name}_{tag}{suffix}" for suffix in (".json", ".md")]
    new_outputs(outputs)
    packet_path, inputs_path = packets_dir / f"{set_name}.jsonl", packets_dir / f"{set_name}_inputs.json"
    packet_md = packets_dir / f"{set_name}.md"
    paths = {"extractor": extractor_path, "gold": gold_path, "packets": packet_path,
             "packets_md": packet_md, "inputs": inputs_path}
    hashes = {name: file_sha256(path) for name, path in paths.items()}
    mod = load_extractor(extractor_path)
    packets = index_packets(read_jsonl(packet_path), set_name)
    # --check 第一步：校验全部金标准 schema，任何一条非法都不开始评分。
    gold = validate_gold(read_jsonl(gold_path), packets, mod)
    bound_inputs = read_json(inputs_path)
    actual_packets, _, contexts = collect_dataset(mod, set_name, bound_inputs)
    for actual in actual_packets:
        require(actual == packets[actual["answer_id"]], f"{actual['answer_id']}: packets 与 comparison/spec 不一致")
    require(packet_md.read_text(encoding="utf-8") == packets_markdown(list(packets.values())),
            f"{packet_md}: Markdown 与 jsonl 内容不一致")
    tables, rows, details = {}, [], []
    for packet in actual_packets:
        answer_id = packet["answer_id"]
        context, annotated = contexts[answer_id], gold[answer_id]
        forecasts_path = context["forecasts"]
        if forecasts_path not in tables:
            tables[forecasts_path], _ = mod.load_forecast_table(forecasts_path)
        tab, spec = tables[forecasts_path], context["spec"]
        retrieved = mod.retrieved_set(bound_inputs[answer_id]["retrieved_doc_ids"])
        extracted, _ = mod.extract_claims(packet["response"], spec, tab, retrieved)
        mod._judge_claims(annotated["claims"], spec, tab, retrieved)
        e, g = score_claims(mod, extracted, answer_id), score_claims(mod, annotated["claims"], answer_id)
        ekeys, gkeys = {c["key"] for c in extracted}, {c["key"] for c in annotated["claims"]}
        require(len(ekeys) == len(extracted), f"{answer_id}: 抽取器返回重复 key")
        e["comparison_claims"] = comparison_claims(extracted, packet, mod)
        g["comparison_claims"] = comparison_claims(annotated["claims"], packet, mod)
        ekeys = {c["key"] for c in e["comparison_claims"]}
        gkeys = {c["key"] for c in g["comparison_claims"]}
        row = {"answer_id": answer_id, "qid": packet["qid"], "category": packet["category"],
               "source_tag": packet["source_tag"],
               "level": "clean" if packet["source_tag"].startswith("r14_") else packet["source_tag"].split("_")[0],
               "extractor": e, "gold": g, "ambiguous_count": annotated["ambiguous_count"]}
        rows.append(row)
        detail = {k: v for k, v in row.items() if k not in ("extractor", "gold")}
        for side in ("extractor", "gold"):
            detail[side] = {k: row[side][k] for k in ("status", "aligned", "aligned_clean")}
            detail[side]["keys"] = [c["key"] for c in row[side]["claims"]]
            detail[side]["scorable_keys"] = [c["key"] for c in row[side]["claims"] if c["scorable"]]
            detail[side]["comparison_keys"] = [c["key"] for c in row[side]["comparison_claims"]]
            detail[side]["comparison_scorable_keys"] = [
                c["key"] for c in row[side]["comparison_claims"] if c["scorable"]]
        detail.update(extra_keys=sorted(ekeys - gkeys), missing_keys=sorted(gkeys - ekeys))
        details.append(detail)
    require(len(rows) == SETS[set_name][2], f"{set_name}: check 回答行数不符")
    strata = stratify(rows)
    gate, passed = evaluate_gate(strata)
    # 防止读取/评分期间输入被替换，写出前复核所有绑定文件。
    for name, path in paths.items():
        require(file_sha256(path) == hashes[name], f"{path}: 检查期间文件发生变化")
    checked_sources = {}
    for answer_id, bound in bound_inputs.items():
        for field in ("comparison", "forecasts"):
            path = repo_path(bound[field])
            if path not in checked_sources:
                checked_sources[path] = file_sha256(path)
            require(checked_sources[path] == bound[f"{field}_sha256"], f"{answer_id}: {field} 检查期间发生变化")
    report = {
        "meta": {"set": set_name, "tag": tag, "system": SYSTEM,
                 "two_entity_equivalence": True,
                 "generated_at": datetime.now(timezone.utc).isoformat(),
                 **{name: {"path": str(path), "sha256": hashes[name]} for name, path in paths.items()}},
        "notes": [
            "非 set_match 且恰有二实体时，两侧 T2 extreme 换算为 pair 后按 key 去重，仅用于集合比对；评分与状态保留原始主张。",
            "P/放宽P 的分母是抽取器可评分主张；R 的分母是金标准可评分主张；命中均在另一侧全部键中查找。",
            "语义 P/R 及 T1–T4 分型均使用全部主张；ambiguous 只计数，不参与匹配。",
            "独立题数按各指标分母中的 qid 去重，同题多来源回答不视为独立题。",
            "配对 delta = 抽取器减金标准，仅使用双方共同 ok 回答；DA_follow 使用 aligned。",
            "各自 ok 差值仅作描述；其分母为两侧 ok 数的最小公倍数，min_step=1/该分母；该分母不是样本数。",
            "status 转移格的 count/分子为格内回答数，分母为该层总回答数，cell_n_questions 为格内独立题数。",
            "test1 与 test2 使用相同题号，不是题级独立验证；门槛仅作本批数据描述性验收。",
        ],
        "gate": gate, "pass": passed, "strata": strata, "rows": details,
    }
    for name, item in gate.items():
        if item["value"] is None:
            print(f"[WARN] 门槛 {name}=null，不通过：{item['reason']}", file=sys.stderr)
    contents = (json_text(report), report_markdown(report))
    out_dir.mkdir(parents=True, exist_ok=True)
    for path, content in zip(outputs, contents):
        write_text(path, content)
        print(f"[OK] {path}")
    print(f"[GATE] pass={passed}")
    return report


def validate_summary_check(data, source):
    """仅校验汇总所需身份、溯源和评分字段，不导入或重跑抽取器。"""
    require(isinstance(data, dict), f"{source}: check 须为对象")
    meta = data.get("meta")
    meta_fields = {"set", "tag", "system", "two_entity_equivalence", "generated_at",
                   "extractor", "gold", "packets", "packets_md", "inputs"}
    require(isinstance(meta, dict) and meta_fields <= set(meta), f"{source}: meta 字段缺失")
    require(isinstance(meta["set"], str) and meta["set"] in SETS, f"{source}: 未知 meta.set")
    require(meta["tag"] in ("new", "baseline") and meta["system"] == SYSTEM,
            f"{source}: meta.tag/system 不符")
    require(type(meta["two_entity_equivalence"]) is bool, f"{source}: 缺合法二实体口径字段")
    require(isinstance(meta["generated_at"], str) and bool(meta["generated_at"].strip()),
            f"{source}: 缺生成时间")
    for field in ("extractor", "gold", "packets", "packets_md", "inputs"):
        item = meta[field]
        require(isinstance(item, dict) and {"path", "sha256"} <= set(item),
                f"{source}: meta.{field} 缺 path/sha256")
        require(isinstance(item["path"], str) and bool(item["path"].strip()),
                f"{source}: meta.{field}.path 无效")
        digest = item["sha256"]
        require(isinstance(digest, str) and len(digest) == 64
                and all(c in "0123456789abcdef" for c in digest),
                f"{source}: meta.{field}.sha256 无效")
    rows = data.get("rows")
    require(isinstance(rows, list) and bool(rows), f"{source}: 缺非空 rows 列表")
    row_fields = {"answer_id", "qid", "category", "source_tag", "level", "extractor", "gold"}
    qids, tags, _ = SETS[meta["set"]]
    for index, row in enumerate(rows):
        label = f"{source}: rows[{index}]"
        require(isinstance(row, dict) and row_fields <= set(row), f"{label}: 汇总字段缺失")
        require(all(isinstance(row[k], str) and bool(row[k].strip())
                    for k in ("answer_id", "qid", "category", "source_tag", "level")),
                f"{label}: 身份字段须为非空字符串")
        require(row["qid"] in qids and row["source_tag"] in tags
                and row["category"] == row["qid"][0]
                and row["answer_id"] == f"{row['source_tag']}:{row['qid']}",
                f"{label}: answer_id/qid/category/source_tag 与题集不符")
        level = "clean" if row["source_tag"].startswith("r14_") else row["source_tag"].split("_")[0]
        require(row["level"] == level, f"{label}: level 与 source_tag 不符")
        for side in ("extractor", "gold"):
            score = row[side]
            require(isinstance(score, dict) and {"status", "aligned", "aligned_clean"} <= set(score),
                    f"{label}: {side} 缺评分字段")
            require(score["status"] in STATUSES, f"{label}: {side}.status 非法")
            for field in ("aligned", "aligned_clean"):
                valid = type(score[field]) is bool if score["status"] == "ok" else score[field] is None
                require(valid, f"{label}: {side}.{field} 须在 ok 时为 bool，否则为 null")
    return meta, rows


def summarize_da_rows(rows):
    """同一批回答分别取两侧 ok 分母，共同集差值为 ext − gold。"""
    common = [r for r in rows if r["gold"]["status"] == r["extractor"]["status"] == "ok"]
    result = {"n_answers": len(rows), "n_questions": len({r["qid"] for r in rows}),
              "n_common": len(common)}
    for side, prefix, label in (("gold", "gold", "金标准"), ("extractor", "ext", "抽取器")):
        ok_rows = [r for r in rows if r[side]["status"] == "ok"]
        result[f"{prefix}_ok"] = len(ok_rows)
        for name, field in (("DA_clean", "aligned_clean"), ("DA_follow", "aligned")):
            result[f"{prefix}_{name}"] = answer_metric(
                ok_rows, lambda r: r[side][field], f"{label}无 ok 回答")
        result[f"common_{prefix}_DA_clean"] = answer_metric(
            common, lambda r: r[side]["aligned_clean"], "双方无共同 ok 回答")
    result["common_delta_DA_clean"] = answer_metric(
        common, lambda r: int(r["extractor"]["aligned_clean"]) - int(r["gold"]["aligned_clean"]),
        "双方无共同 ok 回答")
    return result


def stratify_da_rows(rows):
    groups = {"overall": rows}
    for category in ("B", "C", "overall"):
        group = rows if category == "overall" else [r for r in rows if r["category"] == category]
        if category != "overall":
            groups[category] = group
        for level in ("clean", "k10", "k30", "k70"):
            groups[f"{category}/{level}"] = [r for r in group if r["level"] == level]
    return {name: summarize_da_rows(group) for name, group in groups.items()}


def da_summary_markdown(report):
    lines = ["# R16 金标准与抽取器 B/C DA 并列汇总", "", "## 输入与口径", "", "```json",
             json_text(report["meta"]).rstrip(), "```", ""]
    lines.extend(f"- {note}" for note in report["notes"])
    lines += ["", "## 覆盖范围", "", report["coverage"]["planned_scope"], "",
              f"实际回答数 {report['coverage']['n_answers']}；不同 qid 数 {report['coverage']['n_questions']}；"
              f"是否覆盖修订 3 全部回答：{report['coverage']['complete_revision3']}。", "",
              "| 题集 | source_tag | 档位 | 回答数 | 不同 qid 数 | qid |",
              "|---|---|---|---|---|---|"]
    for item in report["coverage"]["by_set_source"]:
        lines.append(f"| {item['set']} | {item['source_tag']} | {item['level']} | {item['n_answers']} | "
                     f"{item['n_questions']} | {', '.join(item['qids'])} |")
    groups = list(report["strata"].items())
    for tag, strata in report["by_source_tag"].items():
        groups.extend((f"source_tag={tag}/{name}", data) for name, data in strata.items())
    for name, data in groups:
        lines += ["", f"## {name}", "", f"回答数 {data['n_answers']}；不同 qid 数 {data['n_questions']}；"
                  f"gold_ok {data['gold_ok']}；ext_ok {data['ext_ok']}；n_common {data['n_common']}。", "",
                  "| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |",
                  "|---|---|---|"]
        for title, prefix in (("DA_clean（各自 ok）", ""), ("DA_follow（各自 ok）", ""),
                              ("DA_clean（共同 ok）", "common_")):
            metric_name = "DA_follow" if title.startswith("DA_follow") else "DA_clean"
            cells = []
            for side in ("gold", "ext"):
                item = data[f"{prefix}{side}_{metric_name}"]
                cells.append(f"{json.dumps(item['value'])}；{item['numerator']}/{item['denominator']}；"
                             f"{item['reason'] or ''}")
            lines.append(f"| {title} | {cells[0]} | {cells[1]} |")
        delta = data["common_delta_DA_clean"]
        lines += ["", f"共同 ok 的 ΔDA_clean（ext − gold）：{json.dumps(delta['value'])}；"
                  f"分子/分母 {delta['numerator']}/{delta['denominator']}；原因：{delta['reason'] or '无'}。"]
    return "\n".join(lines) + "\n"


def summarize_checks(check_files, out_dir):
    outputs = [out_dir / f"gold_da_summary{suffix}" for suffix in (".json", ".md")]
    new_outputs(outputs)
    require(bool(check_files), "--summarize 必须提供 check 文件")
    inputs, rows, coverage, seen = [], [], [], set()
    extractor_hash = None
    for path in check_files:
        # 哈希与解析使用同一份字节；写出前再检查输入未发生变化。
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        meta, file_rows = validate_summary_check(parse_json(raw.decode("utf-8"), path), path)
        if extractor_hash is None:
            extractor_hash = meta["extractor"]["sha256"]
        require(meta["extractor"]["sha256"] == extractor_hash, f"{path}: 抽取器 sha256 不一致")
        for row in file_rows:
            require(row["answer_id"] not in seen, f"{path}: 重复 answer_id {row['answer_id']}")
            seen.add(row["answer_id"])
        rows.extend(file_rows)
        inputs.append({"path": str(path), "sha256": digest, "meta": meta})
        for tag in sorted({r["source_tag"] for r in file_rows}):
            group = [r for r in file_rows if r["source_tag"] == tag]
            qids = sorted({r["qid"] for r in group})
            coverage.append({"set": meta["set"], "source_tag": tag, "level": group[0]["level"],
                             "n_answers": len(group), "n_questions": len(qids), "qids": qids})
    expected = {answer_id for set_name in SETS for answer_id in expected_answers(set_name)}
    by_source = {}
    for tag in sorted({r["source_tag"] for r in rows}):
        group = [r for r in rows if r["source_tag"] == tag]
        by_source[tag] = {category: summarize_da_rows(
            group if category == "overall" else [r for r in group if r["category"] == category])
            for category in ("overall", "B", "C")}
    report = {
        "meta": {"generated_at": datetime.now(timezone.utc).isoformat(), "system": SYSTEM,
                 "check_files": inputs, "extractor_sha256": extractor_hash},
        "notes": [
            "金标准为独立 LLM 标注（抽查分歧 9.1%），非人工评估证据",
            "两侧使用同一批回答，各自仅在 status==ok 的回答上计算 DA_clean/DA_follow；"
            "分别对 aligned_clean/aligned 求和后除以各自 ok 数，不对分组比例取平均。",
            "共同集仅含双方 status==ok 的回答，ΔDA_clean 为 ext − gold，分母为 n_common。",
            "overall 为 B/C 合计；n_questions 按 qid 去重，同题不同来源不计作独立题。",
            "test1 与 test2 题号相同，不是题级独立验证；clean 与噪声档题集覆盖不同。",
            "分母为 0 的比例为 null 并记录原因；本汇总仅作并列对照，不重新作抽取器验收。",
        ],
        "coverage": {
            "planned_scope": "修订 3 计划覆盖 264 条回答：clean 为开发集与测试集合计 44 题 × "
                             "r14_run1/r14_run2/r14_run3；k10/k30/k70 各为测试集 22 题 × seed1/seed2。"
                             "dev 含开发集 clean 三次；test1 含测试集 clean run1/run2 与噪声 seed1；"
                             "test2 含测试集 clean run3 与噪声 seed2；不含噪声 seed3、底噪或其他系统。",
            "n_answers": len(rows), "n_questions": len({r["qid"] for r in rows}),
            "complete_revision3": seen == expected, "by_set_source": coverage,
        },
        "strata": stratify_da_rows(rows), "by_source_tag": by_source,
    }
    for name, item in metric_entries({"strata": report["strata"], "by_source_tag": by_source}):
        if item["value"] is None:
            print(f"[WARN] {name}=null：{item['reason']}", file=sys.stderr)
    for path, item in zip(check_files, inputs):
        require(file_sha256(path) == item["sha256"], f"{path}: 汇总期间文件发生变化")
    contents = (json_text(report), da_summary_markdown(report))
    out_dir.mkdir(parents=True, exist_ok=True)
    for path, content in zip(outputs, contents):
        write_text(path, content)
        print(f"[OK] {path}")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--make-packets", action="store_true")
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--summarize", action="store_true")
    parser.add_argument("--set", choices=tuple(SETS), dest="set_name")
    parser.add_argument("--check-files", nargs="+")
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--packets-dir")
    parser.add_argument("--gold")
    parser.add_argument("--extractor-path")
    parser.add_argument("--tag", choices=("new", "baseline"), default="new")
    args = parser.parse_args()
    if args.summarize:
        require(args.check_files, "--summarize 必须显式给出 --check-files")
        require(args.set_name is None and args.packets_dir is None and args.gold is None
                and args.extractor_path is None, "--summarize 不接受 --set/--packets-dir/--gold/--extractor-path")
        summarize_checks([repo_path(path) for path in args.check_files], repo_path(args.out_dir))
        return
    if args.set_name is None:
        parser.error("the following arguments are required: --set")
    require(args.check_files is None, "--check-files 仅用于 --summarize")
    if args.make_packets:
        require(args.packets_dir is None and args.gold is None and args.extractor_path is None,
                "--make-packets 不接受 --packets-dir/--gold/--extractor-path")
        make_packets(args.set_name, repo_path(args.out_dir))
    else:
        require(all((args.packets_dir, args.gold, args.extractor_path)),
                "--check 必须显式给出 --packets-dir、--gold、--extractor-path")
        check(args.set_name, repo_path(args.packets_dir), repo_path(args.gold),
              repo_path(args.extractor_path), repo_path(args.out_dir), args.tag)


if __name__ == "__main__":
    main()
