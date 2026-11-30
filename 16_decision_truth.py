#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
16_decision_truth.py  —— R9 敏感性退化指标 · 第一步：噪声可翻转性模拟（零 API，纯 numpy）

目的
----
在写任何 LLM 抽取代码之前，确认注入噪声**能否改变数据层的决策真值**。
若某类决策在 ±70% 档下翻转率仍接近 0，则该档对该类无区分度，DA 曲线会平坦 ——
那是噪声模型设计失败，不是系统鲁棒。

噪声模型：按 01_build_forecasts.py 的生成结构（年度水平 × 季节形状）分解注入
------------------------------------------------------------------------
    level'(c)   = monthly_avg(c) * (1 + w * b_c)                b ~ U(-k,k)   水平误差
    coef_raw    = coef(c,m) * (1 + (1-w) * e_cm)                e ~ U(-k,k)   形状误差
    coef'(c,m)  = coef_raw * 12 / sum(coef_raw)                 沿用 01 的年总量守恒不变量
    value'(c,m) = level'(c) * coef'(c,m)
    season_label' = SEASON_THRESHOLDS(coef')                    复用 01 的阈值，不另定义

归一化保证 level 与 shape 严格正交。由此：
    A 类（season_label）  : coef' 与 b 无关 → 有效噪声 (1-w)k，对水平误差结构性免疫
    C 类（城内 top-1 月） : level' 是正标量，城内序不变 → 同上
    B 类（跨城 top-1）    : 两分量均生效 → 有效噪声 ≈ k

用法
----
    python 16_decision_truth.py                  # 全量扫参
    python 16_decision_truth.py --n-draws 5000
"""

import argparse
import json
import os
import sys
from datetime import datetime
from itertools import combinations

import numpy as np

# ---------------------------------------------------------------- 配置
FORECAST_PATH = "data/forecasts.json"
OUT_DIR = "data/results"
CITIES = ["桂林市", "北海市", "南宁市"]

# 与 01_build_forecasts.py 完全一致，改这里必须同步改 01
SEASON_THRESHOLDS = [(1.25, "高峰期"), (1.00, "次高峰"), (0.85, "平季")]
SEASON_FLOOR = "淡季"

W_GRID = [0.0, 0.3, 0.4, 0.7, 1.0]   # 水平误差占比
K_GRID = [0.10, 0.30, 0.70]          # 噪声档位
TIE_GAP = 0.05                       # B/C：相对差距 < 5% 视为近似平局
LABEL_MARGIN = 0.05                  # A：coef 距最近门槛 < 5% 视为近门槛

def season_label(coef):
    for thr, name in SEASON_THRESHOLDS:
        if coef >= thr:
            return name
    return SEASON_FLOOR


VEC_LABEL = np.vectorize(season_label)


# ---------------------------------------------------------------- 加载与还原
def load_matrix(path):
    if not os.path.exists(path):
        sys.exit(f"[FATAL] 未找到 {path}（请在 rag_prototype/ 下运行）")
    with open(path, encoding="utf-8") as fh:
        recs = json.load(fh)["records"]

    value = np.full((3, 12), np.nan)
    coef_field = np.full((3, 12), np.nan)
    for r in recs:
        c, m = r["city"], int(r["month"])
        if c not in CITIES or not (1 <= m <= 12):
            continue
        value[CITIES.index(c), m - 1] = float(r["predicted_tourists_10k"])
        coef_field[CITIES.index(c), m - 1] = float(r["seasonal_coef"])

    if np.isnan(value).any():
        sys.exit("[FATAL] 3x12 矩阵有缺口，检查 forecasts.json")

    # coef 还原：因 sum(coef)=12，故 mean(value)=monthly_avg
    monthly_avg = value.mean(axis=1, keepdims=True)
    coef = value / monthly_avg

    dev = float(np.max(np.abs(coef - coef_field)))
    print(f"[自检1] coef 还原 vs seasonal_coef 字段，最大偏差 {dev:.2e} → "
          f"{'PASS' if dev < 5e-3 else 'FAIL 年总量不守恒，停下排查'}")
    if dev >= 5e-3:
        sys.exit(1)

    return value, monthly_avg, coef


# ---------------------------------------------------------------- 决策真值
CITY_PAIRS = list(combinations(range(3), 2))
MONTH_PAIRS = list(combinations(range(12), 2))


def decisions(value, coef):
    """A: 四档标签(3,12) | B: 跨城对更优者(12,3) | C: 城内月对更优者(3,66)
       B/C 语义统一为『客流更低者胜』（人少/划算型 query）。"""
    a = VEC_LABEL(coef)
    b = np.array([[int(value[i, m] > value[j, m]) for (i, j) in CITY_PAIRS]
                  for m in range(12)])
    c = np.array([[int(value[i, p] > value[i, q]) for (p, q) in MONTH_PAIRS]
                  for i in range(3)])
    return a, b, c


def margins(value, coef):
    b_gap = np.array([[abs(value[i, m] - value[j, m]) / max(value[i, m], value[j, m])
                       for (i, j) in CITY_PAIRS] for m in range(12)])
    c_gap = np.array([[abs(value[i, p] - value[i, q]) / max(value[i, p], value[i, q])
                       for (p, q) in MONTH_PAIRS] for i in range(3)])
    thrs = np.array([t for t, _ in SEASON_THRESHOLDS])
    a_gap = np.min(np.abs(coef[..., None] - thrs) / thrs, axis=-1)
    return a_gap, b_gap, c_gap


# ---------------------------------------------------------------- 模拟
def inject(monthly_avg, coef, w, k, rng):
    b = rng.uniform(-k, k, size=(3, 1))
    e = rng.uniform(-k, k, size=(3, 12))
    lvl = monthly_avg * (1.0 + w * b)
    raw = coef * (1.0 + (1.0 - w) * e)
    coef_n = raw * 12.0 / raw.sum(axis=1, keepdims=True)
    return lvl * coef_n, coef_n


def simulate(value, monthly_avg, coef, w, k, n_draws, rng, keep):
    a0, b0, c0 = decisions(value, coef)
    ka, kb, kc = keep
    acc = dict.fromkeys(["A", "B", "C", "A_clr", "B_clr", "C_clr"], 0.0)
    for _ in range(n_draws):
        v1, cf1 = inject(monthly_avg, coef, w, k, rng)
        a1, b1, c1 = decisions(v1, cf1)
        da, db, dc = (a1 != a0), (b1 != b0), (c1 != c0)
        acc["A"] += da.mean()
        acc["B"] += db.mean()
        acc["C"] += dc.mean()
        acc["A_clr"] += da[ka].mean() if ka.any() else 0.0
        acc["B_clr"] += db[kb].mean() if kb.any() else 0.0
        acc["C_clr"] += dc[kc].mean() if kc.any() else 0.0
    return {x: v / n_draws for x, v in acc.items()}


# ---------------------------------------------------------------- 主流程
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--forecasts", default=FORECAST_PATH)
    ap.add_argument("--n-draws", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=20260724)
    args = ap.parse_args()

    value, monthly_avg, coef = load_matrix(args.forecasts)
    a_gap, b_gap, c_gap = margins(value, coef)
    keep = (a_gap >= LABEL_MARGIN, b_gap >= TIE_GAP, c_gap >= TIE_GAP)

    a0, _, _ = decisions(value, coef)
    print("\n[clean] 各城 season_label：")
    for i, c in enumerate(CITIES):
        print(f"  {c}: " + " ".join(f"{m+1}月{a0[i, m]}" for m in range(12)))
    print(f"[clean] 近门槛月 {int((~keep[0]).sum())}/36（coef 距门槛 <{LABEL_MARGIN:.0%}）"
          f" | 跨城近平局对 {int((~keep[1]).sum())}/36"
          f" | 城内近平局对 {int((~keep[2]).sum())}/198")

    rng = np.random.default_rng(args.seed)
    results, rows = {}, []
    for w in W_GRID:
        for k in K_GRID:
            r = simulate(value, monthly_avg, coef, w, k, args.n_draws, rng, keep)
            results[f"w{w}_k{k}"] = r
            rows.append((w, k, r))

    print(f"\n=== 数据层决策翻转率（n_draws={args.n_draws}）===")
    print(f"{'w':>4} {'k':>5} {'A/C有效':>8} | {'A标签':>7} {'B跨城':>7} {'C跨月':>7} |"
          f" {'A非近门槛':>10} {'B非平局':>9} {'C非平局':>9}")
    print("-" * 82)
    for w, k, r in rows:
        print(f"{w:>4.1f} {k:>5.2f} {(1 - w) * k:>8.2f} |"
              f" {r['A']:>7.3f} {r['B']:>7.3f} {r['C']:>7.3f} |"
              f" {r['A_clr']:>10.3f} {r['B_clr']:>9.3f} {r['C_clr']:>9.3f}")

    chk = results["w1.0_k0.7"]
    ok = chk["A"] < 1e-9 and chk["C"] < 1e-9
    print(f"\n[自检2] w=1.0（纯水平误差）下 A/C 应恒为 0：A={chk['A']:.6f} "
          f"C={chk['C']:.6f} → {'PASS' if ok else 'FAIL 停下排查'}")

    cand = [w for w in W_GRID
            if min(results[f"w{w}_k0.7"][t] for t in ("A_clr", "B_clr", "C_clr")) >= 0.15]
    print(f"[选参] ±70% 档下三类『排除近平局后』翻转率均 >=0.15 的 w：{cand or '无'}")
    if cand:
        print(f"       推荐 w = {max(cand)}（满足动态范围前提下保留最多水平误差成分）")
    else:
        print("       -> 需下调 w 或重议档位，先别往下写抽取脚本")

    # ---- B 类逐对拆解（w=0 定稿档）----
    pair_names = [f"{CITIES[i][:2]}-{CITIES[j][:2]}" for (i, j) in CITY_PAIRS]
    print("\n=== B 类逐城市对翻转率（w=0.0）===")
    print(f"{'k':>5} | " + " ".join(f"{p:>9}" for p in pair_names))
    rng2 = np.random.default_rng(args.seed + 1)
    pair_flips = {}
    for k in K_GRID:
        _, b0, _ = decisions(value, coef)
        cnt = np.zeros(len(CITY_PAIRS))
        for _ in range(args.n_draws):
            v1, cf1 = inject(monthly_avg, coef, 0.0, k, rng2)
            _, b1, _ = decisions(v1, cf1)
            cnt += (b1 != b0).mean(axis=0)          # 按对聚合、跨 12 月平均
        pair_flips[k] = dict(zip(pair_names, (cnt / args.n_draws).tolist()))
        print(f"{k:>5.2f} | " + " ".join(f"{x:>9.3f}" for x in pair_flips[k].values()))

    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, f"noise_flip_sim_{datetime.now():%Y%m%d_%H%M%S}.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump({"meta": {"n_draws": args.n_draws, "seed": args.seed,
                            "w_grid": W_GRID, "k_grid": K_GRID,
                            "tie_gap": TIE_GAP, "label_margin": LABEL_MARGIN,
                            "cities": CITIES, "value": value.tolist(),
                            "coef": coef.tolist()},
                   "clean_labels": a0.tolist(), "results": results, "pair_flips_w0": pair_flips},
                  fh, ensure_ascii=False, indent=2)
    print(f"[save] {out}")


if __name__ == "__main__":
    main()