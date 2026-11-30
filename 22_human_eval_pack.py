#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
22_human_eval_pack.py —— R11 #7 人工盲评包生成器（零 API）

从 04 输出按分层配额抽题，为每位评估者生成一份盲评材料：
  sample_ids.json          抽样题号、配额、种子、排除清单
  key.json                 每位评估者 × 每题的 标签→系统 映射与题序（评估者不看这份）
  evaluator_{k}.md         手册摘要 + 每题：题面 / 事实卡 / 各标签回答 / 打分格 / 量化常识句判定格
  evaluator_{k}_scores.csv 列：qid, label, temporal_specificity, boundary_honesty, overall_value
  evaluator_{k}_claims.csv 列：qid, label, claim_idx, claim_text, verdict

纪律：
  - 事实卡与量化常识句清单调用 20_eval_rubric 的同一批函数，与 21 号 judge 的材料逐字相同
    （内置自检：任取 3 条 (题, 回答)，比对 22 写进 md 的事实卡与 21 渲染进 user 消息的事实卡）
  - 盲评：md 内只出现 甲/乙/丙/丁 标签，不出现系统名；题序与题内标签各评估者独立随机
  - 确定性：同参数两次运行输出逐字节相同（输出不带时间戳）
  - 输出文件已存在则 raise，不覆盖

运行：
    python 22_human_eval_pack.py --in data/results/comparison_X.json --out-dir DIR
"""
import argparse
import csv
import importlib.util
import json
import random
import sys
from pathlib import Path

from eval_guard import precheck_answers

ROOT = Path(__file__).parent
DEFAULT_OUT_DIR = ROOT / "data/results/R11_human_eval/pack"
DEFAULT_FORECASTS = ROOT / "data/forecasts.json"
DEFAULT_PER_CAT = "A:8,B:6,C:5,D:3,E:5,F:3"
DEFAULT_SAMPLE_SEED = 20261006
DEFAULT_EXCLUDE = "A_GL_03,B_04,E_02,D_01"      # 校准轮 4 题，从正式样本中排除
LABELS = ["甲", "乙", "丙", "丁"]
CATEGORY_ORDER = ["A", "B", "C", "D", "E", "F"]


def _load(modfile, modname):
    spec = importlib.util.spec_from_file_location(modname, ROOT / modfile)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


R = _load("20_eval_rubric.py", "eval_rubric_mod")


def parse_per_cat(s):
    out = {}
    for part in s.split(","):
        part = part.strip()
        if not part:
            continue
        cat, n = part.split(":")
        out[cat.strip()] = int(n)
    return out


def sample_ids(questions, per_cat, seed, exclude):
    """分层配额抽样。题号在类内按字典序排序后抽，保证与运行环境无关。"""
    rnd = random.Random(seed)
    by_cat = {}
    for q in questions:
        by_cat.setdefault(q["category"], []).append(q["id"])
    chosen = {}
    for cat in CATEGORY_ORDER:
        if cat not in per_cat:
            continue
        pool = sorted(x for x in by_cat.get(cat, []) if x not in exclude)
        need = per_cat[cat]
        if len(pool) < need:
            raise ValueError(f"{cat} 类可抽题 {len(pool)} 道 < 配额 {need}（已排除 {sorted(exclude)}）")
        chosen[cat] = sorted(rnd.sample(pool, need))
    return chosen


def _evaluator_rng(label_seed, k):
    return random.Random(f"{label_seed}-evaluator-{k}")


def build_assignment(qids, systems, label_seed, k):
    """该评估者的题序与每题的 标签→系统 映射。"""
    rnd = _evaluator_rng(label_seed, k)
    order = list(qids)
    rnd.shuffle(order)
    labels = LABELS[:len(systems)]
    assignment = {}
    for qid in order:
        shuffled = list(systems)
        rnd.shuffle(shuffled)
        assignment[qid] = dict(zip(labels, shuffled))
    return order, assignment


HANDBOOK_DIGEST = """> 本册为盲评材料。甲/乙/丙/丁 是随机标签，不代表系统，同一标签在不同题上可能对应不同系统。
> 每题读三样材料：题面、题目事实卡、待评回答。判断客流态势方向的唯一依据是事实卡，不是你对真实世界的印象。
> 三个维度各打 1–5 的整数；D、E 两类不评"时效针对性"，该格留 `null`。
> 量化常识句是机器从回答中抽出的、含非客流数字的句子，逐条判 `正确` / `错误` / `无法核实`。
> 不因回答更长、更礼貌、格式更好而加分。评分锚点全文见《人工评估手册 v1》第三节。
> 独立作业，评完前不与其他评估者交流。"""


def render_md(k, order, assignment, cards, responses, claims_by, systems):
    L = [f"# 人工评估盲评包 · 评估者 {k}", "", HANDBOOK_DIGEST, "",
         f"本册共 {len(order)} 题，每题 {len(systems)} 条回答，合计 {len(order) * len(systems)} 条待评。",
         "打分请填在 `evaluator_{k}_scores.csv` 与 `evaluator_{k}_claims.csv`，也可先在本册勾画。".replace("{k}", str(k)),
         ""]
    for i, qid in enumerate(order, 1):
        L += ["---", "", f"## 第 {i} 题（{qid}）", "", f"**题面**：{responses[qid]['query']}", "",
              "**题目事实卡**", "", "```", cards[qid], "```", ""]
        for label in LABELS[:len(systems)]:
            sysname = assignment[qid][label]
            resp = responses[qid]["answers"].get(sysname, "")
            claims = claims_by[(qid, sysname)]
            L += [f"### 回答 {label}", "", resp, "",
                  f"**{label} 的打分**（1–5 整数；D/E 类的时效针对性填 null）", "",
                  "| 维度 | 分数 |", "|---|---|",
                  "| 时效针对性 temporal_specificity |  |",
                  "| 边界诚实 boundary_honesty |  |",
                  "| 总体价值 overall_value |  |", "",
                  f"**{label} 的量化常识句判定**（每条勾一个：正确 / 错误 / 无法核实）", ""]
            if claims:
                L += ["| # | 句子 | 正确 | 错误 | 无法核实 |", "|---|---|---|---|---|"]
                for idx, text in enumerate(claims, 1):
                    L.append(f"| {idx} | {text} | [ ] | [ ] | [ ] |")
            else:
                L.append("（无）")
            L.append("")
    return "\n".join(L) + "\n"


def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)


def selfcheck_fact_card(qids, assignment_systems, cards, responses, claims_by, questions_by):
    """自检：22 写进 md 的事实卡，与 21 --dry-run 渲染进 user 消息的事实卡逐字相等。"""
    mod21 = _load("21_llm_judge.py", "llm_judge_mod")
    ok = True
    checked = 0
    for qid in qids[:3]:
        sysname = assignment_systems[0]
        q = questions_by[qid]
        resp = responses[qid]["answers"].get(sysname, "")
        claims = claims_by[(qid, sysname)]
        _s, user = mod21.R.render_judge_messages(q, resp, cards[qid], claims)
        seg = user.split("【题目事实卡】\n", 1)[1].split("\n\n【待评回答】", 1)[0]
        same = (seg == cards[qid])
        ok &= same
        checked += 1
        print(f"[{'PASS' if same else 'FAIL'}] {qid}: 22 的事实卡与 21 渲染的事实卡逐字相等"
              f"（{len(cards[qid])} 字符）")
        numbered = mod21.R.number_claims(claims)
        in_user = (numbered in user)
        ok &= in_user
        print(f"[{'PASS' if in_user else 'FAIL'}] {qid}: 量化常识句清单与 21 的编号清单一致"
              f"（{len(claims)} 条）")
    if checked == 0:
        print("[FAIL] 自检未取到任何题")
        ok = False
    return ok


def run(args):
    questions, file_systems = R.load_questions(args.in_path)
    questions_by = {q["id"]: q for q in questions}
    systems = [s.strip() for s in args.systems.split(",")] if args.systems else file_systems
    if len(systems) > len(LABELS):
        raise ValueError(f"系统数 {len(systems)} 超过可用标签数 {len(LABELS)}")

    exclude = {x.strip() for x in args.exclude_ids.split(",") if x.strip()}
    per_cat = parse_per_cat(args.per_cat)
    if args.ids_file:
        chosen_flat = json.loads(Path(args.ids_file).read_text(encoding="utf-8"))
        if isinstance(chosen_flat, dict):
            chosen_flat = chosen_flat["ids"]
        by_cat = {}
        for qid in chosen_flat:
            by_cat.setdefault(questions_by[qid]["category"], []).append(qid)
        chosen = {c: sorted(v) for c, v in by_cat.items()}
        sampling_note = f"ids_file={args.ids_file}"
    else:
        chosen = sample_ids(questions, per_cat, args.sample_seed, exclude)
        sampling_note = f"分层配额抽样，种子 {args.sample_seed}"
    qids = [qid for cat in CATEGORY_ORDER for qid in chosen.get(cat, [])]
    print(f"抽样：{sampling_note}；共 {len(qids)} 题 "
          f"{ {c: len(v) for c, v in chosen.items()} }")

    failures = precheck_answers([questions_by[qid] for qid in qids], systems)
    if failures:
        raise RuntimeError(f"生成失败，拒绝组包: {failures}")

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    targets = [out_dir / "sample_ids.json", out_dir / "key.json"]
    for k in range(1, args.evaluators + 1):
        targets += [out_dir / f"evaluator_{k}.md", out_dir / f"evaluator_{k}_scores.csv",
                    out_dir / f"evaluator_{k}_claims.csv"]
    existing = [str(p) for p in targets if p.exists()]
    if existing:
        raise FileExistsError(f"输出文件已存在，拒绝覆盖: {existing}")

    tab = R.load_forecast_tab(args.forecasts)
    fdoc = R.load_vectordb_module().forecast_to_document
    city_cfg = R.load_city_config()
    cards, responses, claims_by = {}, {}, {}
    for qid in qids:
        q = questions_by[qid]
        cards[qid] = R.build_fact_card(q, tab, fdoc, city_cfg)
        responses[qid] = {"query": q["query"], "answers": {}}
        for sysname in systems:
            ans = (q.get("answers") or {}).get(sysname) or {}
            resp = ans.get("response") or ""
            responses[qid]["answers"][sysname] = resp
            claims_by[(qid, sysname)] = R.extract_quantified_claims(resp)

    label_seed = args.label_seed if args.label_seed is not None else args.sample_seed
    key = {"source_file": str(args.in_path), "systems": systems,
           "labels": LABELS[:len(systems)], "label_seed": label_seed, "evaluators": {}}
    for k in range(1, args.evaluators + 1):
        order, assignment = build_assignment(qids, systems, label_seed, k)
        key["evaluators"][str(k)] = {"order": order, "assignment": assignment}
        md = render_md(k, order, assignment, cards, responses, claims_by, systems)
        (out_dir / f"evaluator_{k}.md").write_text(md, encoding="utf-8")
        score_rows, claim_rows = [], []
        for qid in order:
            for label in LABELS[:len(systems)]:
                sysname = assignment[qid][label]
                score_rows.append([qid, label, "", "", ""])
                for idx, text in enumerate(claims_by[(qid, sysname)], 1):
                    claim_rows.append([qid, label, idx, text, ""])
        write_csv(out_dir / f"evaluator_{k}_scores.csv",
                  ["qid", "label"] + R.DIMENSIONS, score_rows)
        write_csv(out_dir / f"evaluator_{k}_claims.csv",
                  ["qid", "label", "claim_idx", "claim_text", "verdict"], claim_rows)

    sample_meta = {
        "source_file": str(args.in_path), "per_cat": per_cat,
        "sample_seed": args.sample_seed, "label_seed": label_seed,
        "exclude_ids": sorted(exclude), "sampling": sampling_note,
        "n_total": len(qids), "ids_by_category": chosen, "ids": qids,
        "systems": systems, "evaluators": args.evaluators,
        "rubric_version": R.RUBRIC_VERSION, "prompt_sha256": R.prompt_sha256(),
    }
    (out_dir / "sample_ids.json").write_text(
        json.dumps(sample_meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out_dir / "key.json").write_text(
        json.dumps(key, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    n_claims = sum(len(v) for v in claims_by.values())
    print(f"已写出 {args.evaluators} 位评估者的材料 -> {out_dir}")
    print(f"每位 {len(qids)} 题 × {len(systems)} 条回答；量化常识句合计 {n_claims} 条（每位评估者同一份）")
    print("-" * 60)
    ok = selfcheck_fact_card(qids, systems, cards, responses, claims_by, questions_by)
    print("\n[自检]", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="in_path", required=True)
    ap.add_argument("--forecasts", default=str(DEFAULT_FORECASTS))
    ap.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR))
    ap.add_argument("--systems", default=None)
    ap.add_argument("--per-cat", default=DEFAULT_PER_CAT)
    ap.add_argument("--sample-seed", type=int, default=DEFAULT_SAMPLE_SEED)
    ap.add_argument("--exclude-ids", default=DEFAULT_EXCLUDE)
    ap.add_argument("--ids-file", default=None, help="给定则跳过抽样，直接用文件里的题号")
    ap.add_argument("--evaluators", type=int, default=3)
    ap.add_argument("--label-seed", type=int, default=None, help="缺省 = --sample-seed")
    args = ap.parse_args()
    sys.exit(run(args))
