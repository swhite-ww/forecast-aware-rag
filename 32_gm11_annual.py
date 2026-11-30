"""
32_gm11_annual.py
=================
【R24】GM(1,1) 年度外推误差复算：用《广西统计年鉴》三市国内游客数，
2010-2019 训练、2020-2024 测试，输出训练期与测试期 MAPE。

背景: PROJECT_STATE 第二节记录的 GM(1,1) 误差（训练 MAPE 南宁 0.76% / 北海 6.62% /
桂林 14.41%，测试 76%-169%）早于本仓库、无脚本与结果文件可追溯，研究者 11/18 同意复算。
复算值算出多少写多少，不为接近旧值调整任何设定。

设定（写死，不调）:
  - 训练 2010-2019（10 点），测试 2020-2024（5 点，预测步长 1-5）
  - 标准 GM(1,1): 一次累加 x1；背景值 z(k)=0.5*(x1(k)+x1(k-1))；
    最小二乘估计 (a, b)；时间响应 x1_hat(k+1)=(x0(1)-b/a)e^{-ak}+b/a；累减还原
  - 训练 MAPE 取 k=2..10（第 1 点按定义与原值相同，不计入）
零依赖（纯 Python），零 API。

用法:
    python 32_gm11_annual.py
输出:
    data/results/R24_gm11_annual/gm11_<ts>.json
"""
import csv
import hashlib
import json
import math
import os
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent
DATA_PATH = ROOT / "data" / "annual" / "guangxi_domestic_visitors_2010_2024.csv"
OUT_DIR = ROOT / "data" / "results" / "R24_gm11_annual"

CITIES = {"nanning": "南宁市", "guilin": "桂林市", "beihai": "北海市"}
TRAIN_YEARS = list(range(2010, 2020))
TEST_YEARS = list(range(2020, 2025))


def load_series(path):
    with open(path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    years = [int(r["year"]) for r in rows]
    if years != list(range(2010, 2025)):
        raise ValueError(f"年份须为 2010-2024 连续 15 年, 实为 {years}")
    return {c: {int(r["year"]): float(r[c]) for r in rows} for c in CITIES}


def fit_gm11(x0):
    """返回 (a, b)。x0 为训练序列 (长度 n>=4)。"""
    n = len(x0)
    x1 = [sum(x0[:i + 1]) for i in range(n)]
    z = [0.5 * (x1[k] + x1[k - 1]) for k in range(1, n)]
    y = x0[1:]
    # 正规方程: B = [[-z_k, 1]], 解 (B^T B) [a, b]^T = B^T y
    s_zz = sum(v * v for v in z)
    s_z = sum(z)
    m = len(z)
    s_zy = sum(zk * yk for zk, yk in zip(z, y))
    s_y = sum(y)
    det = s_zz * m - s_z * s_z
    if abs(det) < 1e-12:
        raise ValueError("GM(1,1) 正规方程奇异")
    a = (-s_zy * m + s_z * s_y) / det
    b = (s_zz * s_y - s_z * s_zy) / det
    if abs(a) < 1e-12:
        raise ValueError("发展系数 a≈0, GM(1,1) 时间响应式不可用")
    return a, b


def predict_gm11(x0_first, a, b, n_total):
    """返回长度 n_total 的 x0_hat（第 1 点 = x0(1)）。"""
    c = b / a
    x1_hat = [(x0_first - c) * math.exp(-a * k) + c for k in range(n_total)]
    return [x0_first] + [x1_hat[k] - x1_hat[k - 1] for k in range(1, n_total)]


def mape(actual, pred):
    if any(v == 0 for v in actual):
        raise ValueError("实际值含 0, MAPE 无定义")
    return 100.0 * sum(abs(p - t) / abs(t) for t, p in zip(actual, pred)) / len(actual)


def self_test():
    """严格指数序列上 GM(1,1) 应近乎精确还原（相对误差 < 1%）。"""
    x0 = [100 * 1.2 ** k for k in range(10)]
    a, b = fit_gm11(x0)
    pred = predict_gm11(x0[0], a, b, 15)
    truth = [100 * 1.2 ** k for k in range(15)]
    err = max(abs(p - t) / t for p, t in zip(pred[1:], truth[1:]))
    if err > 0.01:
        raise AssertionError(f"自检失败: 指数序列最大相对误差 {err:.4f}")
    return err


def main():
    st_err = self_test()
    raw = DATA_PATH.read_bytes()
    series = load_series(DATA_PATH)
    results = {}
    for key, name in CITIES.items():
        s = series[key]
        train = [s[y] for y in TRAIN_YEARS]
        test = [s[y] for y in TEST_YEARS]
        a, b = fit_gm11(train)
        pred = predict_gm11(train[0], a, b, len(TRAIN_YEARS) + len(TEST_YEARS))
        pred_train, pred_test = pred[:len(TRAIN_YEARS)], pred[len(TRAIN_YEARS):]
        results[name] = {
            "a": a, "b": b,
            "implied_growth_rate": math.exp(-a) - 1,
            "train_mape_pct": mape(train[1:], pred_train[1:]),
            "test_mape_pct": mape(test, pred_test),
            "test_ape_pct_by_year": {
                str(y): 100.0 * abs(p - t) / t for y, t, p in zip(TEST_YEARS, test, pred_test)
            },
            "pred_test": {str(y): p for y, p in zip(TEST_YEARS, pred_test)},
            "actual_test": {str(y): t for y, t in zip(TEST_YEARS, test)},
        }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = OUT_DIR / f"gm11_{ts}.json"
    payload = {
        "meta": {
            "script": "32_gm11_annual.py",
            "data": str(DATA_PATH.relative_to(ROOT)),
            "data_sha256": hashlib.sha256(raw).hexdigest(),
            "train_years": [TRAIN_YEARS[0], TRAIN_YEARS[-1]],
            "test_years": [TEST_YEARS[0], TEST_YEARS[-1]],
            "train_mape_excludes_first_point": True,
            "self_test_max_rel_err": st_err,
            "generated_at": datetime.now().isoformat(),
        },
        "results": results,
    }
    with open(out, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    print(f"自检通过 (指数序列最大相对误差 {st_err:.2e})")
    print(f"{'城市':<6} {'训练MAPE%':>10} {'测试MAPE%':>10} {'隐含年增长':>10}")
    for name, r in results.items():
        print(f"{name:<6} {r['train_mape_pct']:>10.2f} {r['test_mape_pct']:>10.2f} "
              f"{r['implied_growth_rate'] * 100:>9.1f}%")
    print(f"-> {out}")


if __name__ == "__main__":
    main()
