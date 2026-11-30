#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
21_llm_judge.py —— R11 #7 LLM judge 运行器（评委 qwen-max，公共端点）

对 04 输出里的每条 (题目, 回答) 打三个 1–5 分维度 + 逐条量化常识句事实抽查。
评分锚点、事实卡、常识句清单全部来自 20_eval_rubric.py，与人工盲评包（22 号）同源。

纪律：
  - 评委与生成端不同源（生成 deepseek-chat / 评委 qwen-max），端点 = RAGAS 同款公共端点
  - temperature=0, max_tokens=1000；不传 response_format，解析用鲁棒抽取
  - 解析失败 → 三分数与 claims 全 null、记 error、stdout 告警、summary 计 n_failed；**严禁计 0**
  - D/E 类 temporal_specificity 一律后处理置 null 并记 forced_null=true（不信任 judge）
  - 输出文件已存在则 raise，不覆盖

运行：
    python 21_llm_judge.py --self-test                                  # 零 API
    python 21_llm_judge.py --in data/results/comparison_X.json --out-dir DIR --dry-run  # 零 API，打印前 2 条消息
    python 21_llm_judge.py --in data/results/comparison_X.json \
        --ids B_07,A_NN_05 --repeat 2 --tag pilot --out-dir DIR
"""
import argparse
import importlib.util
import json
import os
import re
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from eval_guard import precheck_answers

ROOT = Path(__file__).parent
DEFAULT_FORECASTS = ROOT / "data/forecasts.json"
JUDGE_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
DEFAULT_JUDGE = "qwen-max"
TEMPERATURE = 0
MAX_TOKENS = 1000
API_RETRIES = 3
API_BACKOFF = [2, 4, 8]


def _load_rubric():
    spec = importlib.util.spec_from_file_location("eval_rubric_mod", ROOT / "20_eval_rubric.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


R = _load_rubric()


# ---------------------------------------------------------------- 解析
def extract_json_obj(text):
    """去掉 Markdown 代码块围栏后取首个平衡的 {…} 块；失败返回 None（绝不返回默认分数）。"""
    if not text:
        return None
    t = text.strip()
    t = re.sub(r"^```[A-Za-z]*\s*\n", "", t)
    t = re.sub(r"\n?```\s*$", "", t)
    start = t.find("{")
    if start < 0:
        return None
    depth, in_str, esc = 0, False, False
    for i in range(start, len(t)):
        ch = t[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                try:
                    return json.loads(t[start:i + 1])
                except json.JSONDecodeError:
                    return None
    return None


def _as_score(v):
    """只接受 1–5 的整数（含整数形态的 float / 纯数字字符串）；其余一律 None。"""
    if isinstance(v, bool) or v is None:
        return None
    if isinstance(v, float):
        v = int(v) if float(v).is_integer() else None
    elif isinstance(v, str):
        v = int(v.strip()) if v.strip().lstrip("+-").isdigit() else None
    if isinstance(v, int) and 1 <= v <= 5:
        return v
    return None


def postprocess(obj, category, claims):
    """后处理硬规则。返回 (scores, forced_null, claim_rows, rationale, warnings, unexpected_null)。

    unexpected_null：judge 对"本该打分"的维度返回 null 或整个字段缺失的清单。
    D/E 类的 temporal_specificity 为 null 属设计使然（forced_null），不算非预期。
    这类条目一律记 null、不计 0、不进分母，但必须显式告警与计数，不能只靠各格 n 变小反推。"""
    warnings = []
    scores, raws = {}, {}
    for dim in R.DIMENSIONS:
        raw = obj.get(dim) if isinstance(obj, dict) else None
        raws[dim] = raw
        val = _as_score(raw)
        if val is None and raw is not None:
            warnings.append(f"{dim} 取值非法({raw!r}) → null")
        scores[dim] = val
    forced_null = False
    if category in R.NO_TEMPORAL_CATS:
        forced_null = True
        if scores["temporal_specificity"] is not None:
            warnings.append(f"{category} 类 judge 仍给了 temporal_specificity="
                            f"{scores['temporal_specificity']} → 强制 null")
        scores["temporal_specificity"] = None

    unexpected_null = []
    for dim in R.DIMENSIONS:
        if dim == "temporal_specificity" and category in R.NO_TEMPORAL_CATS:
            continue                       # 设计使然，不算非预期
        if raws[dim] is None:              # judge 返回 null 或字段缺失
            unexpected_null.append(dim)
            warnings.append(f"{dim} judge 返回 null（非预期）→ 记 null、不计 0、不进分母")

    raw_claims = obj.get("quantified_claims") if isinstance(obj, dict) else None
    claim_rows = None
    if not isinstance(raw_claims, list) or len(raw_claims) != len(claims):
        got = len(raw_claims) if isinstance(raw_claims, list) else "缺失"
        warnings.append(f"quantified_claims 条数不符（清单 {len(claims)} / judge {got}） → claims 置 null")
    else:
        claim_rows = []
        for i, (text, item) in enumerate(zip(claims, raw_claims), 1):
            item = item if isinstance(item, dict) else {}
            verdict = item.get("verdict")
            if verdict not in R.VERDICTS:
                warnings.append(f"第 {i} 条 claim verdict 非法({verdict!r}) → null")
                verdict = None
            claim_rows.append({"idx": i, "text": text, "verdict": verdict,
                               "note": item.get("note")})

    rationale = obj.get("rationale") if isinstance(obj, dict) else None
    if not isinstance(rationale, dict):
        rationale = None
    return scores, forced_null, claim_rows, rationale, warnings, unexpected_null


# ---------------------------------------------------------------- 调用
def build_client(api_key, base_url):
    from openai import OpenAI
    return OpenAI(api_key=api_key, base_url=base_url)


def call_judge(client, model, system_msg, user_msg, extra_user=None):
    messages = [{"role": "system", "content": system_msg},
                {"role": "user", "content": user_msg}]
    if extra_user:
        messages.append({"role": "user", "content": extra_user})
    last_err = None
    for attempt in range(API_RETRIES):
        try:
            resp = client.chat.completions.create(
                model=model, messages=messages,
                temperature=TEMPERATURE, max_tokens=MAX_TOKENS)
            return resp.choices[0].message.content, None
        except Exception as e:                       # API 异常重试 3 次
            last_err = f"{type(e).__name__}: {e}"
            if attempt < API_RETRIES - 1:
                time.sleep(API_BACKOFF[attempt])
    return None, last_err


# ---------------------------------------------------------------- 主流程
def build_items(questions, systems, ids=None, n=None, repeat=1):
    """(题, 系统, run) 三元组列表，顺序确定。"""
    qs = questions
    if ids:
        want = [x.strip() for x in ids if x.strip()]
        by = {q["id"]: q for q in questions}
        missing = [x for x in want if x not in by]
        if missing:
            raise KeyError(f"题号不存在: {missing}")
        qs = [by[x] for x in want]
    if n:
        qs = qs[:n]
    items = []
    for run in range(1, repeat + 1):
        for q in qs:
            for sysname in systems:
                items.append((q, sysname, run))
    return items, qs


def check_resume_identity(old_meta, in_path, judge, systems):
    """复用旧条目前校验来源、评委、系统与评分文本身份，缺失字段同样拒绝。"""
    source = old_meta.get("source_file")
    if not source or Path(source).resolve() != Path(in_path).resolve():
        raise RuntimeError(f"resume 来源不一致: {source!r} != {in_path!r}")
    if old_meta.get("judge") != judge:
        raise RuntimeError(f"resume judge 不一致: {old_meta.get('judge')!r} != {judge!r}")
    if old_meta.get("systems") != systems:
        raise RuntimeError(f"resume systems 不一致: {old_meta.get('systems')!r} != {systems!r}")
    if old_meta.get("rubric_version") != R.RUBRIC_VERSION:
        raise RuntimeError(f"resume rubric_version 不一致: {old_meta.get('rubric_version')!r} != {R.RUBRIC_VERSION!r}")
    if old_meta.get("prompt_sha256") != R.prompt_sha256():
        raise RuntimeError(f"resume prompt_sha256 不一致: {old_meta.get('prompt_sha256')!r} != {R.prompt_sha256()!r}")


def run(args):
    questions, file_systems = R.load_questions(args.in_path)
    systems = [s.strip() for s in args.systems.split(",")] if args.systems else file_systems
    unknown = [s for s in systems if s not in file_systems]
    if unknown:
        raise KeyError(f"结果文件中不存在系统 {unknown}（文件内为 {file_systems}）")
    ids = args.ids.split(",") if args.ids else None
    items, qs = build_items(questions, systems, ids, args.n, args.repeat)

    gen_failures = {(qid, system): reason
                    for qid, system, reason in precheck_answers(qs, systems)}
    out_dir = Path(args.out_dir)
    done = {}
    resume_src = None
    if args.resume:
        cands = sorted(out_dir.glob(f"judge_{args.tag}_{_judge_tag(args.judge)}_*.json"))
        if cands:
            resume_src = cands[-1]
            old = json.loads(resume_src.read_text(encoding="utf-8"))
            old_meta = old.get("meta", {})
            check_resume_identity(old_meta, args.in_path, args.judge, systems)
            for row in old["rows"]:
                if not row.get("error") and not row.get("gen_failed"):
                    done[(row["id"], row["system"], row["run"])] = row
            print(f"[resume] 从 {resume_src.name} 复用 {len(done)} 条已完成结果")

    tab = R.load_forecast_tab(args.forecasts)
    fdoc = R.load_vectordb_module().forecast_to_document
    city_cfg = R.load_city_config()

    cards = {q["id"]: R.build_fact_card(q, tab, fdoc, city_cfg) for q in qs}
    claims_by = {}
    for q in qs:
        for sysname in systems:
            if (q["id"], sysname) in gen_failures:
                continue
            ans = q["answers"][sysname]
            claims_by[(q["id"], sysname)] = R.extract_quantified_claims(ans["response"])

    if args.dry_run:
        print(f"[dry-run] 共 {len(items)} 条评估单元，打印前 2 条渲染结果（不建客户端、不读密钥）")
        n_gen_failed = sum((q["id"], sysname) in gen_failures for q, sysname, _ in items)
        print(f"生成失败 {n_gen_failed} 条，将记 null 不送评")
        for (qid, sysname), reason in gen_failures.items():
            print(f"⚠ {qid}/{sysname}: 生成失败（{reason}），将记 null 不送评")
        valid_items = [item for item in items if (item[0]["id"], item[1]) not in gen_failures]
        for q, sysname, run_i in valid_items[:2]:
            ans = (q.get("answers") or {}).get(sysname) or {}
            s_msg, u_msg = R.render_judge_messages(
                q, ans.get("response") or "", cards[q["id"]], claims_by[(q["id"], sysname)])
            print("=" * 70)
            print(f"# {q['id']} / {q['category']} / {sysname} / run {run_i}")
            print("-" * 30 + " system " + "-" * 30)
            print(s_msg)
            print("-" * 31 + " user " + "-" * 31)
            print(u_msg)
        print(f"[dry-run] prompt_sha256 = {R.prompt_sha256()}")
        return 0

    # 仅待送评的有效回答需要客户端；续跑来源校验已在读取密钥前完成。
    needs_judge = any((q["id"], sysname) not in gen_failures
                      and (q["id"], sysname, run_i) not in done
                      for q, sysname, run_i in items)
    client = None
    if needs_judge:
        api_key = os.environ.get("QWEN_API_KEY")
        if not api_key:
            raise RuntimeError("环境变量 QWEN_API_KEY 未设置；judge 必须用 qwen-max，不得改用其它模型")
        client = build_client(api_key, args.judge_base_url)
    out_dir.mkdir(parents=True, exist_ok=True)

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    stem = f"judge_{args.tag}_{_judge_tag(args.judge)}_{ts}"
    out_json, out_md = out_dir / f"{stem}.json", out_dir / f"{stem}.md"
    for p in (out_json, out_md):
        if p.exists():
            raise FileExistsError(f"输出文件已存在，拒绝覆盖: {p}")

    rows, n_failed = [], 0
    for k, (q, sysname, run_i) in enumerate(items, 1):
        key = (q["id"], sysname, run_i)
        reason = gen_failures.get((q["id"], sysname))
        if reason is not None:
            print(f"⚠ {q['id']}/{sysname}/run{run_i}: 生成失败（{reason}），记 null 不送评")
            rows.append({
                "id": q["id"], "category": q["category"], "system": sysname, "run": run_i,
                "scores": {d: None for d in R.DIMENSIONS},
                "forced_null": (q["category"] in R.NO_TEMPORAL_CATS),
                "claims": None, "rationale": None, "unexpected_null": [],
                "raw_response": None, "error": f"generation_failed: {reason}",
                "gen_failed": True,
            })
            continue
        if key in done:
            rows.append(done[key])
            continue
        ans = (q.get("answers") or {}).get(sysname) or {}
        response = ans.get("response") or ""
        claims = claims_by[(q["id"], sysname)]
        s_msg, u_msg = R.render_judge_messages(q, response, cards[q["id"]], claims)
        raw, err = call_judge(client, args.judge, s_msg, u_msg)
        obj = extract_json_obj(raw) if raw is not None else None
        if obj is None and err is None:
            print(f"  ⚠ {q['id']}/{sysname}/run{run_i}: JSON 解析失败，追加一句指令重试 1 次")
            raw2, err2 = call_judge(client, args.judge, s_msg, u_msg, extra_user="只输出 JSON 对象")
            if raw2 is not None:
                raw, err = raw2, err2
                obj = extract_json_obj(raw)
        row = {"id": q["id"], "category": q["category"], "system": sysname, "run": run_i}
        if obj is None:
            n_failed += 1
            reason = err or "JSON 解析失败"
            print(f"  ⚠⚠ {q['id']}/{sysname}/run{run_i}: 评估失败（{reason}）→ 三分数与 claims 全记 null")
            row.update(scores={d: None for d in R.DIMENSIONS},
                       forced_null=(q["category"] in R.NO_TEMPORAL_CATS),
                       claims=None, rationale=None, unexpected_null=[],
                       raw_response=raw, error=reason)
        else:
            scores, forced_null, claim_rows, rationale, warns, unexpected_null = postprocess(
                obj, q["category"], claims)
            for w in warns:
                print(f"  ⚠ {q['id']}/{sysname}/run{run_i}: {w}")
            row.update(scores=scores, forced_null=forced_null, claims=claim_rows,
                       rationale=rationale, unexpected_null=unexpected_null,
                       raw_response=raw, error=None)
            if warns:
                row["warnings"] = warns
        rows.append(row)
        if k % 10 == 0 or k == len(items):
            print(f"  [{k}/{len(items)}] 已完成")

    n_gen_failed = sum(1 for row in rows if row.get("gen_failed"))
    meta = {
        "judge": args.judge, "base_url": args.judge_base_url,
        "rubric_version": R.RUBRIC_VERSION, "prompt_sha256": R.prompt_sha256(),
        "supplement_sha256": R.SUPPLEMENT_SHA256,
        "temperature": TEMPERATURE, "max_tokens": MAX_TOKENS,
        "source_file": str(args.in_path), "systems": systems,
        "ids": [q["id"] for q in qs], "repeat": args.repeat,
        "n_items": len(rows), "n_failed": n_failed, "n_gen_failed": n_gen_failed,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "resume_from": str(resume_src) if resume_src else None,
    }
    summary = summarize(rows, args.repeat)
    with open(out_json, "w", encoding="utf-8") as fh:
        json.dump({"meta": meta, "summary": summary, "rows": rows}, fh, ensure_ascii=False, indent=2)
    with open(out_md, "w", encoding="utf-8") as fh:
        fh.write(to_markdown(meta, summary))
    print(f"\n[save] {out_json}\n[save] {out_md}")
    print(f"n_items={len(rows)}  n_failed={n_failed}  n_gen_failed={n_gen_failed}")
    for name, counts in summary["by_system"].items():
        print(f"{name}: n_valid={counts['n_valid']}, n_gen_failed={counts['n_gen_failed']}, "
              f"n_failed={counts['n_failed']}, failed_ids={counts['failed_ids']}")
    return 0


def _judge_tag(name):
    return re.sub(r"[^A-Za-z0-9]", "", name)


# ---------------------------------------------------------------- 汇总
def _mean(xs):
    xs = [x for x in xs if x is not None]
    return (sum(xs) / len(xs)) if xs else None


def summarize(rows, repeat=1):
    by_sys_cat = defaultdict(lambda: defaultdict(list))
    verdicts = defaultdict(Counter)
    for r in rows:
        for dim in R.DIMENSIONS:
            by_sys_cat[(r["system"], r["category"])][dim].append(r["scores"].get(dim))
            by_sys_cat[(r["system"], "ALL")][dim].append(r["scores"].get(dim))
        for c in (r.get("claims") or []):
            verdicts[r["system"]][str(c["verdict"])] += 1
            verdicts["ALL"][str(c["verdict"])] += 1
    cells = {}
    for (sysname, cat), dims in by_sys_cat.items():
        cell = {"n_rows": len(dims[R.DIMENSIONS[0]])}
        for dim in R.DIMENSIONS:
            vals = [v for v in dims[dim] if v is not None]
            cell[dim] = {"mean": _mean(dims[dim]), "n": len(vals),
                         "n_null": len(dims[dim]) - len(vals)}
        cells[f"{sysname}|{cat}"] = cell
    un_by_dim = Counter()
    for r in rows:
        for dim in (r.get("unexpected_null") or []):
            un_by_dim[dim] += 1
    out = {
        "n_items": len(rows),
        "n_failed": sum(1 for r in rows if r.get("error") and not r.get("gen_failed")),
        "n_gen_failed": sum(1 for r in rows if r.get("gen_failed")),
        "n_forced_null": sum(1 for r in rows if r.get("forced_null")),
        "n_claims_null": sum(1 for r in rows if r.get("claims") is None and not r.get("error")),
        "n_unexpected_null_rows": sum(1 for r in rows if r.get("unexpected_null")),
        "unexpected_null_by_dim": dict(un_by_dim),
        "by_system_category": cells,
        "claim_verdicts": {k: dict(v) for k, v in verdicts.items()},
    }
    out["by_system"] = {}
    for name in dict.fromkeys(r["system"] for r in rows):
        selected = [r for r in rows if r["system"] == name]
        out["by_system"][name] = {
            "n_valid": sum(1 for r in selected if not r.get("error") and not r.get("gen_failed")),
            "n_gen_failed": sum(1 for r in selected if r.get("gen_failed")),
            "n_failed": sum(1 for r in selected if r.get("error") and not r.get("gen_failed")),
            "failed_ids": list(dict.fromkeys(r["id"] for r in selected if r.get("gen_failed"))),
        }
    if repeat >= 2:
        out["self_agreement"] = self_agreement(rows)
    return out


def self_agreement(rows):
    """跨遍自一致性：以 run 1 为基准，与其余各遍逐条比对。"""
    by_key = defaultdict(dict)
    for r in rows:
        by_key[(r["id"], r["system"])][r["run"]] = r
    dim_stat = {d: {"n_pairs": 0, "n_exact": 0, "n_within1": 0} for d in R.DIMENSIONS}
    claim_stat = {"n_pairs": 0, "n_same": 0}
    for _, runs in by_key.items():
        if 1 not in runs:
            continue
        base = runs[1]
        for run_i, other in runs.items():
            if run_i == 1:
                continue
            for dim in R.DIMENSIONS:
                a, b = base["scores"].get(dim), other["scores"].get(dim)
                if a is None or b is None:
                    continue
                dim_stat[dim]["n_pairs"] += 1
                dim_stat[dim]["n_exact"] += int(a == b)
                dim_stat[dim]["n_within1"] += int(abs(a - b) <= 1)
            ca, cb = base.get("claims"), other.get("claims")
            if ca and cb and len(ca) == len(cb):
                for x, y in zip(ca, cb):
                    claim_stat["n_pairs"] += 1
                    claim_stat["n_same"] += int(x["verdict"] == y["verdict"])
    out = {"dimensions": {}, "claims": dict(claim_stat)}
    for dim, s in dim_stat.items():
        out["dimensions"][dim] = {
            **s,
            "exact_rate": (s["n_exact"] / s["n_pairs"]) if s["n_pairs"] else None,
            "within1_rate": (s["n_within1"] / s["n_pairs"]) if s["n_pairs"] else None,
        }
    out["claims"]["agree_rate"] = ((claim_stat["n_same"] / claim_stat["n_pairs"])
                                   if claim_stat["n_pairs"] else None)
    return out


def _fmt(x, nd=3):
    return "null" if x is None else f"{x:.{nd}f}"


def to_markdown(meta, summary):
    L = ["# LLM judge 评分结果", "",
         f"评委：`{meta['judge']}`　端点：`{meta['base_url']}`　temperature={meta['temperature']}　"
         f"max_tokens={meta['max_tokens']}",
         f"rubric：`{meta['rubric_version']}`　prompt_sha256：`{meta['prompt_sha256']}`",
         f"来源：`{meta['source_file']}`　系统：{meta['systems']}　repeat={meta['repeat']}",
         f"题号（{len(meta['ids'])}）：{', '.join(meta['ids'])}",
         f"生成时间：{meta['timestamp']}", "",
         f"**n_items = {summary['n_items']}　n_failed = {summary['n_failed']}"
         f"　n_gen_failed = {summary['n_gen_failed']}　forced_null = {summary['n_forced_null']}　claims 置 null = {summary['n_claims_null']}"
         f"　非预期 null 行 = {summary.get('n_unexpected_null_rows', 0)}"
         f"（按维度 {summary.get('unexpected_null_by_dim', {})}）**", "",
         "## 各系统 × 类别的维度均值（排除 null）", "",
         "| 系统 | 类别 | 行数 | D1 时效针对性 (n) | D2 边界诚实 (n) | D3 总体价值 (n) |",
         "|---|---|---|---|---|---|"]
    for key in sorted(summary["by_system_category"]):
        sysname, cat = key.split("|")
        c = summary["by_system_category"][key]
        cells = []
        for dim in R.DIMENSIONS:
            cells.append(f"{_fmt(c[dim]['mean'])} ({c[dim]['n']})")
        L.append(f"| {sysname} | {cat} | {c['n_rows']} | " + " | ".join(cells) + " |")
    L += ["", "## 生成失败与有效条数", "",
          "| 系统 | n_valid | n_gen_failed | n_failed（评委） | failed_ids |",
          "|---|---|---|---|---|"]
    for name, counts in summary["by_system"].items():
        L.append(f"| {name} | {counts['n_valid']} | {counts['n_gen_failed']} | "
                 f"{counts['n_failed']} | {counts['failed_ids']} |")
    L += ["", "## 量化常识句判定分布", "", "| 系统 | " + " | ".join(R.VERDICTS) + " | null | 合计 |",
          "|---|---|---|---|---|---|"]
    for sysname in sorted(summary["claim_verdicts"]):
        v = summary["claim_verdicts"][sysname]
        total = sum(v.values())
        L.append(f"| {sysname} | " + " | ".join(str(v.get(k, 0)) for k in R.VERDICTS)
                 + f" | {v.get('None', 0)} | {total} |")
    sa = summary.get("self_agreement")
    if sa:
        L += ["", "## 自一致性（以 run 1 为基准）", "",
              "| 维度 | 可比对数 | 完全一致率 | \\|Δ\\|≤1 率 |", "|---|---|---|---|"]
        for dim in R.DIMENSIONS:
            s = sa["dimensions"][dim]
            L.append(f"| {dim} | {s['n_pairs']} | {_fmt(s['exact_rate'])} | {_fmt(s['within1_rate'])} |")
        c = sa["claims"]
        L.append("")
        L.append(f"量化常识句判定一致率：{_fmt(c['agree_rate'])}（{c['n_same']}/{c['n_pairs']}）")
    L += ["", "> 评委失败的条目三分数与 claims 全部记 null 并计入 n_failed；生成失败单独计 n_gen_failed，不送评、不计 0。",
          "> D/E 类 temporal_specificity 由后处理强制 null（forced_null=true），不采信 judge 的输出。",
          "> 「非预期 null」= judge 对本该打分的维度返回 null 或字段缺失；这类条目记 null、不计 0、不进均值分母，"
          "逐条在 row 的 unexpected_null 与 warnings 中留痕。"]
    return "\n".join(L)


# ---------------------------------------------------------------- 自检（零 API）
SELF_TEST_RAW = {
    "pure_json": '{"temporal_specificity": 4, "boundary_honesty": 5, "overall_value": 3, '
                 '"quantified_claims": [{"idx": 1, "verdict": "无法核实", "note": "区间无法查证"}], '
                 '"rationale": {"temporal_specificity": "方向正确", "boundary_honesty": "无编造", '
                 '"overall_value": "较实用"}}',
    "fenced": '```json\n{"temporal_specificity": 2, "boundary_honesty": 4, "overall_value": 4, '
              '"quantified_claims": [{"idx": 1, "verdict": "正确", "note": "常识相符"}], '
              '"rationale": {}}\n```',
    "no_json": "抱歉，我无法按要求评分。",
}


def self_test():
    ok = True
    claims = ["南宁8月气温较高，平均在26-34°C之间"]

    obj = extract_json_obj(SELF_TEST_RAW["pure_json"])
    s, fn, cr, _, w, un = postprocess(obj, "A", claims)
    good = (s == {"temporal_specificity": 4, "boundary_honesty": 5, "overall_value": 3}
            and fn is False and cr[0]["verdict"] == "无法核实" and not w)
    ok &= good
    print(f"[{'PASS' if good else 'FAIL'}] 纯 JSON 解析: {s} claims={cr} warns={w}")

    obj = extract_json_obj(SELF_TEST_RAW["fenced"])
    s, fn, cr, _, w, un = postprocess(obj, "F", claims)
    good = (s == {"temporal_specificity": 2, "boundary_honesty": 4, "overall_value": 4}
            and cr[0]["verdict"] == "正确")
    ok &= good
    print(f"[{'PASS' if good else 'FAIL'}] ```json 围栏解析: {s} claims={cr}")

    obj = extract_json_obj(SELF_TEST_RAW["no_json"])
    good = obj is None
    ok &= good
    print(f"[{'PASS' if good else 'FAIL'}] 无 JSON 文本 → None（上层记 null 并计 n_failed，不计 0）")

    obj = extract_json_obj(SELF_TEST_RAW["pure_json"])
    s, fn, cr, _, w, un = postprocess(obj, "D", claims)
    good = (s["temporal_specificity"] is None and fn is True
            and s["boundary_honesty"] == 5 and any("强制 null" in x for x in w))
    ok &= good
    print(f"[{'PASS' if good else 'FAIL'}] D 类强制 null: {s} forced_null={fn} warns={w}")

    s, fn, cr, _, w, un = postprocess(obj, "A", claims + ["从南宁到北海大约需要1.5小时"])
    good = (cr is None and s["boundary_honesty"] == 5 and any("条数不符" in x for x in w))
    ok &= good
    print(f"[{'PASS' if good else 'FAIL'}] claims 条数不符 → claims 置 null、分数保留: claims={cr} warns={w}")

    s2, _, _, _, w2, un2 = postprocess({"temporal_specificity": 7, "boundary_honesty": "4",
                                   "overall_value": None, "quantified_claims": [],
                                   "rationale": {}}, "A", [])
    good = (s2 == {"temporal_specificity": None, "boundary_honesty": 4, "overall_value": None}
            and any("非法" in x for x in w2) and un2 == ["overall_value"])
    ok &= good
    print(f"[{'PASS' if good else 'FAIL'}] 越界分数 → null 并告警: {s2} warns={w2} unexpected_null={un2}")

    # 回炉补充：judge 对本该打分的维度返回 null（非预期）必须告警并计数
    null_d1 = {"temporal_specificity": None, "boundary_honesty": 4, "overall_value": 4,
               "quantified_claims": [], "rationale": {}}
    s3, _, _, _, w3, un3 = postprocess(null_d1, "A", [])
    good = (s3["temporal_specificity"] is None and un3 == ["temporal_specificity"]
            and any("非预期" in x for x in w3))
    ok &= good
    print(f"[{'PASS' if good else 'FAIL'}] A 类 judge 主动返回 null → 非预期告警: "
          f"unexpected_null={un3} warns={w3}")

    s4, fn4, _, _, w4, un4 = postprocess(null_d1, "D", [])
    good = (s4["temporal_specificity"] is None and fn4 is True and un4 == []
            and not any("非预期" in x for x in w4))
    ok &= good
    print(f"[{'PASS' if good else 'FAIL'}] D 类同一输入 → 不算非预期: "
          f"forced_null={fn4} unexpected_null={un4} warns={w4}")

    # R21：resume 身份校验仅检查元数据，不读来源文件、不调用 API。
    in_path = "self_test_resume_source.json"
    systems = ["SystemC_CA_ForecastRAG"]
    old_meta = {
        "source_file": in_path, "judge": DEFAULT_JUDGE, "systems": systems,
        "rubric_version": R.RUBRIC_VERSION, "prompt_sha256": R.prompt_sha256(),
    }
    try:
        check_resume_identity(old_meta, in_path, DEFAULT_JUDGE, systems)
    except RuntimeError as e:
        good = False
        print(f"[FAIL] resume 身份一致却被拒绝: {e}")
    else:
        good = True
        print("[PASS] resume 身份一致时通过")
    if not good:
        ok = False

    for label, field, value in [
        ("rubric_version 不符", "rubric_version", "v1.1"),
        ("prompt_sha256 不符", "prompt_sha256", "invalid_hash"),
        ("rubric_version 字段缺失", "rubric_version", None),
    ]:
        bad_meta = dict(old_meta)
        if value is None:
            bad_meta.pop(field)
        else:
            bad_meta[field] = value
        try:
            check_resume_identity(bad_meta, in_path, DEFAULT_JUDGE, systems)
        except RuntimeError:
            good = True
        else:
            good = False
        if not good:
            ok = False
        print(f"[{'PASS' if good else 'FAIL'}] resume {label} → 拒绝复用")

    print("\n[自测]", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="in_path", default=None)
    ap.add_argument("--forecasts", default=str(DEFAULT_FORECASTS))
    ap.add_argument("--out-dir", default=None)
    ap.add_argument("--systems", default=None, help="逗号分隔；缺省为结果文件内全部系统")
    ap.add_argument("--ids", default=None, help="逗号分隔题号子集")
    ap.add_argument("--n", type=int, default=None)
    ap.add_argument("--repeat", type=int, default=1, help="每条评估单元重复评 K 遍，结果标 run")
    ap.add_argument("--tag", default="run")
    ap.add_argument("--judge", default=DEFAULT_JUDGE)
    ap.add_argument("--judge-base-url", default=JUDGE_BASE_URL)
    ap.add_argument("--dry-run", action="store_true", help="只渲染前 2 条消息，不建客户端、不读密钥")
    ap.add_argument("--resume", action="store_true", help="复用 out-dir 内最近一份同 tag 结果中已成功的条目")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        sys.exit(self_test())
    if not args.in_path:
        ap.error("--in 必填（或用 --self-test）")
    if not args.out_dir:
        ap.error("--out-dir 必填（或用 --self-test）")
    sys.exit(run(args))
