"""
19_vh_threshold_robustness.py — value_hit 阈值 robustness 扫描（#7b ③，零 API）
====================================================================================
定位：对已有 response 文件复算 value_hit_rate，扫 tolerance × window × year_filter 网格，
      回答"±15% / ±80 字符这两个阈值换成邻近取值，结论会不会变"。不调 LLM、不新增实验；
      07/08 缺省已于 R10 F#20 改为 int_only，本脚本所有调用显式传参，不依赖缺省。

网格（缺省）：
  tolerance ∈ {0.10, 0.15, 0.20} × window ∈ {60, 80, 100} × year_filter ∈ {all, int_only}
  - year_filter=all      F#20 前的原型期口径（归档 v3_strict 的锚点口径）：1900<=v<=2099 一律排除（含小数，如 1989.5）
  - year_filter=int_only 现行定义（R10 F#20 起为 07/08 缺省）：只排除整数形态的 1900-2099（年份不会带小数）
  锚点 = (0.15, 80, all)，即归档 v3_strict_* 的口径。

输入（缺省四份原型期文件，任一传空字符串则跳过）：
  --main      04 schema：data/results/comparison_20260429_000030.json           （08 号评分）
  --medium    04 schema：data/results/prompt_ablation_medium_20260429_161158.json（08 号评分）
  --loose     04 schema：data/results/prompt_ablation_loose_20260429_161158.json （08 号评分）
  --ablation  06 schema：data/results/ablation_b_20260429_001610.json            （07 号评分）

硬断言（任一失败即 raise，不出表）：
  1. chroma 里 type=forecast 的 metadata 条数 > 0
  2. 锚点复现：与归档 v3_strict / ablation_*_strict.json 逐数一致（允差 1e-9）；--no-anchor-check 可跳过
     （论文期对新数据跑时没有归档参照，必须显式跳过）
  3. 单调性：固定 year_filter，value_hit_rate 对 tolerance、对 window 各自非降（集合放大的构造性质）

输出：<out-dir>/vh_robustness_<ts>.json / .md（时间戳命名，已存在则 raise，不覆盖）
  - 每文件 × 每系统 × 每 cell 的 overall / by_category value_hit_rate 与命中城市计数
  - prompt 三变体同 cell 对照、路由消融 C vs C_CA 同 cell 对照
  - 相对锚点的城市级翻转清单（题 id、城市、方向、命中数字、对应预测值、相对误差、±8 字上下文）

运行（AutoDL，零 API，只读 chroma）：
    HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /root/miniconda3/bin/python 19_vh_threshold_robustness.py
"""
import argparse
import importlib.util
import json
import re
from collections import OrderedDict, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent

ANCHOR = (0.15, 80, "all")
DEFAULT_FILES = OrderedDict([
    ("main", "data/results/comparison_20260429_000030.json"),
    ("medium", "data/results/prompt_ablation_medium_20260429_161158.json"),
    ("loose", "data/results/prompt_ablation_loose_20260429_161158.json"),
    ("ablation", "data/results/ablation_b_20260429_001610.json"),
])
# 锚点参照：08 号 / 07 号在 2026-04-29 的归档输出
DEFAULT_ANCHOR_REFS = {
    "main": "data/results/v3_strict_20260429_164656.json",
    "medium": "data/results/v3_strict_20260429_164254.json",
    "loose": "data/results/v3_strict_20260429_164310.json",
    "ablation": "data/results/ablation_b_20260429_001610_strict.json",
}
CATS = ["A", "B", "C", "D", "E", "F"]
EPS = 1e-9


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def parse_grid(tols, wins):
    tols = [float(x) for x in tols.split(",") if x.strip()]
    wins = [int(x) for x in wins.split(",") if x.strip()]
    if sorted(tols) != tols or sorted(wins) != wins:
        raise ValueError("--tolerances / --windows 须升序")
    return tols, wins


def cell_key(tol, win, yf):
    # 不用 '|' 作分隔, 否则写进 markdown 表格会撑破列
    return f"tol={tol:.2f},win={win},yf={yf}"


# ============== 04 schema（08 号评分） ==============
def score_04(data, id_to_meta, m08, tol, win, yf):
    """返回 (agg, hits) ; hits[(qid, sys, city)] = bool"""
    results = data["results"]
    sys_names = list(results[0]["answers"].keys())
    strict = [m08.score_one_query(q, id_to_meta, tolerance=tol, window=win, year_filter=yf)
              for q in results]
    agg = m08.aggregate(strict, sys_names)
    hits = {}
    for s in strict:
        for sn, sv in s["systems"].items():
            for c, pc in sv["per_city"].items():
                hits[(s["id"], sn, c)] = bool(pc["value_hit"])
    return sys_names, agg, hits


def city_values_04(ans, id_to_meta):
    out = defaultdict(list)
    for rid in ans.get("retrieved_doc_ids", []) or []:
        meta = id_to_meta.get(rid, {})
        if meta.get("type") == "forecast" and meta.get("predicted_tourists_10k") is not None:
            out[meta["city"]].append(meta["predicted_tourists_10k"])
    return out


# ============== 06 schema（07 号评分） ==============
def score_06(data, id_to_meta, m07, tol, win, yf):
    results = data["results"]
    sys_names = list(results[0]["systems"].keys())
    strict = [m07.compute_strict(r, id_to_meta, tolerance=tol, window=win, year_filter=yf)
              for r in results]
    agg = {"overall": {}, "by_category": {"B": {}}, "n_overall": len(strict),
           "n_by_category": {"B": len(strict)}}
    for sn in sys_names:
        rate = sum(s["systems"][sn]["city_value_hit_rate"] for s in strict) / len(strict)
        agg["overall"][sn] = {"value_hit_rate": rate}
        agg["by_category"]["B"][sn] = {"value_hit_rate": rate}
    hits = {}
    for s in strict:
        for sn, sv in s["systems"].items():
            for c, h in sv["city_value_hits"].items():
                hits[(s["id"], sn, c)] = bool(h)
    return sys_names, agg, hits


def city_values_06(sys_res, id_to_meta):
    out = defaultdict(list)
    for item in sys_res.get("retrieved_summary", []) or []:
        if item.get("type") != "forecast":
            continue
        meta = id_to_meta.get(item.get("id"), {})
        if meta.get("predicted_tourists_10k") is not None and meta.get("city"):
            out[meta["city"]].append(meta["predicted_tourists_10k"])
    return out


# ============== 命中数字的上下文（翻转清单用） ==============
def matched_numbers(response, c_short, vals, tol, win, yf, num_pattern):
    """与 find_numbers_near + value_match 同一过滤逻辑，额外返回位置上下文"""
    seen = set()
    out = []
    for m in re.finditer(re.escape(c_short), response):
        s = max(0, m.start() - win)
        e = m.end() + win
        chunk = response[s:e]
        for nm in num_pattern.finditer(chunk):
            tok = nm.group()
            v = float(tok)
            if 1900 <= v <= 2099 and (yf == "all" or "." not in tok):
                continue
            for pv in vals:
                if pv != 0 and abs(v - pv) / abs(pv) <= tol and (v, pv) not in seen:
                    seen.add((v, pv))
                    pos = s + nm.start()
                    ctx = response[max(0, pos - 8): pos + len(tok) + 8].replace("\n", " ")
                    out.append({"num": v, "pred": pv,
                                "rel_err": round(abs(v - pv) / abs(pv), 4), "ctx": ctx})
    return out


# ============== 锚点复现校验 ==============
def check_anchor_04(agg, sys_names, ref_path):
    with open(ref_path, encoding="utf-8") as f:
        ref = json.load(f)["summary"]
    diffs = []
    for sn in sys_names:
        a = agg["overall"][sn]["value_hit_rate"]
        b = ref["overall"][sn]["value_hit_rate"]
        if abs(a - b) > EPS:
            diffs.append(f"{sn} overall {a:.6f} vs 归档 {b:.6f}")
        for cat, m in ref["by_category"].items():
            a = agg["by_category"][cat][sn]["value_hit_rate"]
            b = m[sn]["value_hit_rate"]
            if abs(a - b) > EPS:
                diffs.append(f"{sn} {cat} {a:.6f} vs 归档 {b:.6f}")
    return diffs


def check_anchor_06(agg, sys_names, ref_path):
    with open(ref_path, encoding="utf-8") as f:
        ref = json.load(f)["strict_results"]
    diffs = []
    for sn in sys_names:
        b = sum(r["systems"][sn]["city_value_hit_rate"] for r in ref) / len(ref)
        a = agg["overall"][sn]["value_hit_rate"]
        if abs(a - b) > EPS:
            diffs.append(f"{sn} overall {a:.6f} vs 归档 {b:.6f}")
    return diffs


# ============== 主流程 ==============
def run(files, chroma_dir, out_dir, tols, wins, anchor_check, anchor_refs):
    m08 = _load("strict_v3_mod", "08_strict_eval_v3.py")
    m07 = _load("strict_b_mod", "07_strict_eval_b.py")

    if ANCHOR[0] not in tols or ANCHOR[1] not in wins:
        raise ValueError(f"网格必须包含锚点 tol={ANCHOR[0]} win={ANCHOR[1]}")
    yfs = ["all", "int_only"]

    print(f"[INFO] 加载 chroma metadata: {chroma_dir}")
    id_to_meta = m08.build_id_to_metadata(chroma_dir)
    fc = {k: v for k, v in id_to_meta.items() if v.get("type") == "forecast"}
    if not fc:
        raise RuntimeError("chroma 中没有 type=forecast 的文档, 无法反查预测值")
    print(f"[INFO] forecast metadata {len(fc)} 条 / 全部 {len(id_to_meta)} 条")
    build_meta = None
    bm = Path(chroma_dir) / "build_meta.json"
    if bm.exists():
        with open(bm, encoding="utf-8") as f:
            build_meta = json.load(f)

    report = {"files": {}, "grid": {"tolerances": tols, "windows": wins, "year_filters": yfs},
              "anchor": cell_key(*ANCHOR), "chroma_dir": chroma_dir,
              "chroma_build_meta": build_meta, "n_forecast_meta": len(fc)}
    anchor_log = []

    for key, path in files.items():
        if not path:
            continue
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        is_06 = key == "ablation"
        print(f"[INFO] {key}: {path}  schema={'06' if is_06 else '04'}  n={len(data['results'])}")

        cells = OrderedDict()
        hits_by_cell = {}
        sys_names = None
        for yf in yfs:
            for tol in tols:
                for win in wins:
                    if is_06:
                        sys_names, agg, hits = score_06(data, id_to_meta, m07, tol, win, yf)
                    else:
                        sys_names, agg, hits = score_04(data, id_to_meta, m08, tol, win, yf)
                    ck = cell_key(tol, win, yf)
                    cells[ck] = {"tolerance": tol, "window": win, "year_filter": yf,
                                 "overall": {sn: agg["overall"][sn]["value_hit_rate"] for sn in sys_names},
                                 "by_category": {cat: {sn: agg["by_category"][cat][sn]["value_hit_rate"]
                                                       for sn in sys_names}
                                                 for cat in agg["by_category"]},
                                 "n_hit_cities": {sn: sum(1 for (q, s, c), h in hits.items()
                                                          if s == sn and h) for sn in sys_names},
                                 "n_cities": {sn: sum(1 for (q, s, c) in hits if s == sn)
                                              for sn in sys_names}}
                    hits_by_cell[ck] = hits

        # --- 锚点复现 ---
        ak = cell_key(*ANCHOR)
        if anchor_check:
            ref = anchor_refs.get(key)
            if not ref or not Path(ref).exists():
                raise FileNotFoundError(f"{key}: 锚点参照文件缺失 {ref}（论文期请用 --no-anchor-check）")
            # 重新算一次锚点 agg 用于比对（cells 只存了 rate，够用）
            fake_agg = {"overall": {sn: {"value_hit_rate": cells[ak]["overall"][sn]} for sn in sys_names},
                        "by_category": {cat: {sn: {"value_hit_rate": v[sn]} for sn in sys_names}
                                        for cat, v in cells[ak]["by_category"].items()}}
            diffs = (check_anchor_06 if is_06 else check_anchor_04)(fake_agg, sys_names, ref)
            if diffs:
                raise AssertionError(f"{key}: 锚点复现失败\n  " + "\n  ".join(diffs))
            anchor_log.append(f"{key}: 锚点 {ak} 与 {ref} 逐数一致 [PASS]")
            print(f"[PASS] {anchor_log[-1]}")

        # --- 单调性 ---
        viol = []
        for sn in sys_names:
            for yf in yfs:
                for cat in ["overall"] + list(cells[ak]["by_category"].keys()):
                    def val(t, w):
                        c = cells[cell_key(t, w, yf)]
                        return c["overall"][sn] if cat == "overall" else c["by_category"][cat][sn]
                    for w in wins:
                        for t1, t2 in zip(tols, tols[1:]):
                            if val(t2, w) < val(t1, w) - EPS:
                                viol.append(f"{sn} {yf} {cat} win={w}: tol {t1}->{t2} 下降")
                    for t in tols:
                        for w1, w2 in zip(wins, wins[1:]):
                            if val(t, w2) < val(t, w1) - EPS:
                                viol.append(f"{sn} {yf} {cat} tol={t}: win {w1}->{w2} 下降")
            # year_filter: int_only ⊇ all
            for tol in tols:
                for win in wins:
                    a = cells[cell_key(tol, win, "all")]["overall"][sn]
                    b = cells[cell_key(tol, win, "int_only")]["overall"][sn]
                    if b < a - EPS:
                        viol.append(f"{sn} tol={tol} win={win}: int_only < all")
        if viol:
            raise AssertionError(f"{key}: 单调性违反\n  " + "\n  ".join(viol))
        print(f"[PASS] {key}: 单调性 {len(cells)} cell 全部成立")

        # --- 翻转清单（相对锚点，只列有预测可命中的系统） ---
        flips = []
        by_id = {r["id"]: r for r in data["results"]}
        for ck, hits in hits_by_cell.items():
            if ck == ak:
                continue
            c = cells[ck]
            for (qid, sn, city), h in hits.items():
                h0 = hits_by_cell[ak][(qid, sn, city)]
                if h == h0:
                    continue
                r = by_id[qid]
                if is_06:
                    sys_res = r["systems"][sn]
                    response = sys_res.get("response", "") or ""
                    vals = city_values_06(sys_res, id_to_meta).get(city, [])
                else:
                    ans = r["answers"][sn]
                    response = ans.get("response", "") or ""
                    vals = city_values_04(ans, id_to_meta).get(city, [])
                c_short = city.replace("市", "")
                # 方向 +：新 cell 命中而锚点没中 → 列新 cell 的命中数字；方向 −：反之列锚点的
                if h:
                    nums = matched_numbers(response, c_short, vals, c["tolerance"], c["window"],
                                           c["year_filter"], m08.NUM_PATTERN)
                else:
                    nums = matched_numbers(response, c_short, vals, ANCHOR[0], ANCHOR[1],
                                           ANCHOR[2], m08.NUM_PATTERN)
                flips.append({"cell": ck, "id": qid, "system": sn, "city": city,
                              "direction": "+" if h else "-",
                              "retrieved_values": vals, "matched": nums})
        print(f"[INFO] {key}: 相对锚点的城市级翻转 {len(flips)} 条")

        report["files"][key] = {"path": path, "schema": "06" if is_06 else "04",
                                "n_queries": len(data["results"]), "systems": sys_names,
                                "cells": cells, "flips": flips}

    report["anchor_check"] = anchor_log if anchor_check else "skipped (--no-anchor-check)"

    # --- 落盘 ---
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    jp = out_dir / f"vh_robustness_{ts}.json"
    mp = out_dir / f"vh_robustness_{ts}.md"
    if jp.exists() or mp.exists():
        raise FileExistsError(f"输出已存在, 不覆盖: {jp}")
    with open(jp, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    with open(mp, "w", encoding="utf-8") as f:
        f.write(to_markdown(report))
    print(f"[OK] JSON: {jp}")
    print(f"[OK] MD:   {mp}")
    return report


# ============== Markdown ==============
def _f(x):
    return f"{x:.3f}"


def to_markdown(rep):
    L = []
    L.append("# value_hit 阈值 robustness 扫描（#7b ③，零 API）\n")
    L.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ")
    L.append(f"锚点: `{rep['anchor']}`（原型期归档口径，F#20 前；回归用）  ")
    g = rep["grid"]
    L.append(f"网格: tolerance {g['tolerances']} × window {g['windows']} × year_filter {g['year_filters']}  ")
    L.append(f"chroma: `{rep['chroma_dir']}` forecast metadata {rep['n_forecast_meta']} 条; build_meta: `{json.dumps(rep['chroma_build_meta'], ensure_ascii=False)}`\n")
    L.append("## 0. 锚点复现\n")
    if isinstance(rep["anchor_check"], list):
        for s in rep["anchor_check"]:
            L.append(f"- {s}")
    else:
        L.append(f"- {rep['anchor_check']}")
    L.append("")

    files = rep["files"]
    tols, wins, yfs = g["tolerances"], g["windows"], g["year_filters"]

    def rows(cells_iter):
        return [(t, w, yf) for yf in yfs for t in tols for w in wins]

    # 1. 每文件 × 系统 网格
    L.append("## 1. 逐文件网格（value_hit_rate；括号内 = 命中城市数/目标城市总数）\n")
    for key, fr in files.items():
        cells = fr["cells"]
        cats = list(next(iter(cells.values()))["by_category"].keys())
        for sn in fr["systems"]:
            L.append(f"### {key} · {sn}（n={fr['n_queries']}）\n")
            L.append("| year_filter | tol | win | overall | " + " | ".join(cats) + " | 命中城市 |")
            L.append("|---|---|---|---|" + "---|" * len(cats) + "---|")
            for (t, w, yf) in rows(cells):
                c = cells[cell_key(t, w, yf)]
                mark = " ★" if (t, w, yf) == ANCHOR else ""
                L.append(f"| {yf} | {t:.2f} | {w} | **{_f(c['overall'][sn])}**{mark} | "
                         + " | ".join(_f(c["by_category"][cat][sn]) for cat in cats)
                         + f" | {c['n_hit_cities'][sn]}/{c['n_cities'][sn]} |")
            L.append("")

    # 2. prompt 三变体对照
    trio = [k for k in ("main", "medium", "loose") if k in files]
    if len(trio) >= 2:
        L.append("## 2. prompt 变体同 cell 对照（SystemC_CA_ForecastRAG overall）\n")
        sn = "SystemC_CA_ForecastRAG"
        L.append("| year_filter | tol | win | " + " | ".join(trio) + " | spread | 最低 |")
        L.append("|---|---|---|" + "---|" * len(trio) + "---|---|")
        for (t, w, yf) in rows(None):
            ck = cell_key(t, w, yf)
            vals = [files[k]["cells"][ck]["overall"][sn] for k in trio]
            lo = trio[vals.index(min(vals))]
            L.append(f"| {yf} | {t:.2f} | {w} | " + " | ".join(_f(v) for v in vals)
                     + f" | {_f(max(vals) - min(vals))} | {lo} |")
        L.append("")

    # 3. 路由消融
    if "ablation" in files:
        fr = files["ablation"]
        a, b = fr["systems"][0], fr["systems"][1]
        L.append(f"## 3. 路由消融同 cell 对照（{a} → {b}，n={fr['n_queries']}）\n")
        L.append(f"| year_filter | tol | win | {a} | {b} | 差值 | 方向 |")
        L.append("|---|---|---|---|---|---|---|")
        for (t, w, yf) in rows(None):
            c = fr["cells"][cell_key(t, w, yf)]
            va, vb = c["overall"][a], c["overall"][b]
            d = vb - va
            L.append(f"| {yf} | {t:.2f} | {w} | {_f(va)} | {_f(vb)} | {d:+.3f} | "
                     f"{'C_CA ≥ C' if d >= -EPS else '⚠️ 反转'} |")
        L.append("")

    # 4. 翻转清单（按 (题, 系统, 城市, 方向) 去重, 列出发生翻转的 cell 集合; 逐 cell 明细在 json）
    L.append("## 4. 相对锚点的城市级翻转清单（去重；供人工逐条审：命中数字是否为客流数）\n")
    for key, fr in files.items():
        uniq = OrderedDict()
        for fl in fr["flips"]:
            k = (fl["id"], fl["system"], fl["city"], fl["direction"])
            if k not in uniq:
                uniq[k] = {"cells": [], "matched": fl["matched"], "retrieved_values": fl["retrieved_values"]}
            uniq[k]["cells"].append(fl["cell"])
        L.append(f"### {key}（去重 {len(uniq)} 条 / 逐 cell {len(fr['flips'])} 条）\n")
        if not uniq:
            L.append("无\n")
            continue
        L.append("| 题 | 系统 | 城市 | 方向 | 翻转 cell 数 | 翻转 cell（缩写 t/w/yf） | 命中数字 → 预测值（相对误差） | 上下文 | 检索到的预测值 |")
        L.append("|---|---|---|---|---|---|---|---|---|")
        for (qid, sn, city, d), u in uniq.items():
            ms = "; ".join(f"{m['num']} → {m['pred']} ({m['rel_err']:.3f})" for m in u["matched"]) or "—"
            ctx = " ‖ ".join(m["ctx"] for m in u["matched"]) or "—"
            cells_short = ", ".join(c.replace("tol=", "").replace(",win=", "/").replace(",yf=", "/")
                                    for c in u["cells"])
            L.append(f"| {qid} | {sn.replace('_ForecastRAG', '')} | {city} | {d} | {len(u['cells'])} | "
                     f"{cells_short} | {ms} | {ctx.replace('|', '/')} | {u['retrieved_values']} |")
        L.append("")
    L.append("> 方向 + = 该 cell 命中而锚点未命中（列该 cell 命中的数字）；− = 锚点命中而该 cell 未命中（列锚点命中的数字）。"
             "cell 缩写 0.10/60/all = tolerance 0.10, window 60, year_filter all。")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k, v in DEFAULT_FILES.items():
        ap.add_argument(f"--{k}", default=v, help=f"{k} 文件路径, 传空字符串跳过")
    ap.add_argument("--chroma-dir", default="data/chroma_db")
    ap.add_argument("--out-dir", default="data/results/R10_kb150/vh_robustness")
    ap.add_argument("--tolerances", default="0.10,0.15,0.20")
    ap.add_argument("--windows", default="60,80,100")
    ap.add_argument("--no-anchor-check", action="store_true",
                    help="跳过与归档 v3_strict 的锚点复现比对（论文期新数据用）")
    args = ap.parse_args()

    files = OrderedDict((k, getattr(args, k)) for k in DEFAULT_FILES)
    tols, wins = parse_grid(args.tolerances, args.windows)
    run(files, args.chroma_dir, args.out_dir, tols, wins,
        anchor_check=not args.no_anchor_check, anchor_refs=DEFAULT_ANCHOR_REFS)


if __name__ == "__main__":
    main()
