"""
01_build_forecasts.py
=====================
用现有年度数据 + 旅游业季节性先验, 生成 3 市 × 12 个月 = 36 条模拟月度预测

这不是论文里的真实预测, 只是用来验证 RAG 注入 pipeline。
接口设计为: forecasts.json 的结构即将来的真实输出格式,
后面真实 GM/Informer 跑出来的预测可以直接无缝替换。

输出:
  data/forecasts.json  - 结构化预测数据

【R9 敏感性实验】噪声注入 (--noise-level / --noise-seed)
  噪声模型与 16_decision_truth.py 的 inject(w=0) 逐式一致:
      e_cm ~ U(-k, k)  iid, 形状 (3 城, 12 月)
      coef'_cm = coef_cm * (1 + e_cm) * 12 / sum_m[coef_cm * (1 + e_cm)]   # 年总量守恒
      value'_cm = monthly_avg_c * coef'_cm
      season_label' = 同一套阈值(1.25 / 1.00 / 0.85) 作用于 coef'
      yoy' = value' 相对 clean 的 2024 同月基线 (历史不受污染)
      events 保持 clean (MEMO_R9 决定)
  输出: data/noise/forecasts_noise_k{XX}_seed{N}.json (k=0.30 → k30)
        记录额外带 clean_* 字段与 noise_e, 供 17 号抽取脚本算真值与翻转
  用法:
      python 01_build_forecasts.py                                  # clean, 行为不变
      python 01_build_forecasts.py --noise-level 0.3 --noise-seed 1
      # 之后用环境变量把 02 / 04 指到污染数据与独立向量库:
      RAG_FORECAST_PATH=data/noise/forecasts_noise_k30_seed1.json \
      RAG_DOCS_PATH=data/noise/forecast_docs_k30_seed1.json \
      RAG_CHROMA_DIR=data/noise/chroma_k30_seed1 python 02_build_vectordb.py
"""
import argparse
import importlib.util
import json
import os
from datetime import datetime
from pathlib import Path
from config import TARGET_CITIES, FORECAST_PATH, DATA_DIR, ASSUMED_CURRENT_DATE

NOISE_DIR = f"{DATA_DIR}/noise"

os.makedirs(DATA_DIR, exist_ok=True)

# ============== 基础数据 (来自你现有的年度数据) ==============
# 2024年三市国内游客量 (万人次), 来自 Guangxi_Tourism_Flat_Analysis_2010_2024.xlsx
BASELINE_2024 = {
    "桂林市": 15986,
    "北海市": 6578,
    "南宁市": 17727,
}

# 假设2026年增长率(相对2024), 用中等乐观估计
GROWTH_RATE_TO_2026 = {
    "桂林市": 1.18,   # 世界级旅游城市政策带动
    "北海市": 1.22,   # 滨海旅游恢复强劲
    "南宁市": 1.15,
}

# ============== 月度季节性系数 (旅游业先验) ==============
# 1-12月相对于全年平均的倍数, 反映淡旺季
# 桂林: 4-5月阳朔油菜花、10月国庆是峰值
# 北海: 暑假(7-8月)和春节是峰值, 海滨避寒
# 南宁: 3月三月三、11月园博会旺季
SEASONAL_PATTERN = {
    "桂林市":  [0.65, 0.75, 0.95, 1.35, 1.40, 1.05, 1.25, 1.20, 0.95, 1.50, 0.95, 0.80],
    "北海市":  [0.70, 0.85, 0.80, 0.95, 1.10, 1.15, 1.55, 1.55, 1.05, 1.20, 0.80, 0.70],
    "南宁市":  [0.75, 0.80, 1.20, 1.05, 0.95, 0.90, 1.10, 1.15, 0.95, 1.15, 1.35, 1.00],
}
# 归一化: 确保每市系数加和 = 12 (年总量守恒)
for city in SEASONAL_PATTERN:
    s = sum(SEASONAL_PATTERN[city])
    SEASONAL_PATTERN[city] = [round(x * 12 / s, 4) for x in SEASONAL_PATTERN[city]]
    assert abs(sum(SEASONAL_PATTERN[city]) - 12) < 0.01

# ============== 节假日/事件标记 ==============
# 每月主要旅游事件, 帮助 LLM 做更有上下文的推荐
MONTHLY_EVENTS = {
    1: "春节假期(部分)、避寒游",
    2: "春节假期、情人节",
    3: "三月三民族节、赏花游、广西文旅旺季",
    4: "清明假期、阳朔油菜花季、踏青游",
    5: "五一假期、研学游高峰",
    6: "端午假期、毕业游起步",
    7: "暑假亲子游、滨海避暑",
    8: "暑假亲子游、滨海避暑高峰",
    9: "开学淡季、中秋",
    10: "国庆黄金周、秋游高峰",
    11: "错峰出游、康养游",
    12: "元旦、圣诞、年终出游",
}

# ============== 置信度等级 (为真实预测保留的字段) ==============
# 模拟阶段都标 medium, 未来真实模型可以基于预测区间自动计算
CONFIDENCE = "medium"

# 季节标签阈值: 与 16_decision_truth.py 的 SEASON_THRESHOLDS 完全一致, 改这里必须同步改 16
SEASON_THRESHOLDS = [(1.25, "高峰期"), (1.00, "次高峰"), (0.85, "平季")]
SEASON_FLOOR = "淡季"


def season_label(coef):
    for thr, name in SEASON_THRESHOLDS:
        if coef >= thr:
            return name
    return SEASON_FLOOR


def generate_forecasts():
    """生成 3市×12月 模拟预测"""
    forecasts = []
    year = 2026

    for city in TARGET_CITIES:
        annual_2026 = BASELINE_2024[city] * GROWTH_RATE_TO_2026[city]
        monthly_avg = annual_2026 / 12

        for month in range(1, 13):
            seasonal_coef = SEASONAL_PATTERN[city][month - 1]
            predicted_tourists = round(monthly_avg * seasonal_coef, 1)

            # 判定旺季/淡季 (相对于月均)
            label = season_label(seasonal_coef)

            # 同比变化(相对 2024 年同月的粗估)
            baseline_same_month_2024 = BASELINE_2024[city] / 12 * seasonal_coef
            yoy_pct = round(
                (predicted_tourists - baseline_same_month_2024) /
                baseline_same_month_2024 * 100, 1
            )

            forecasts.append({
                "city": city,
                "year": year,
                "month": month,
                "predicted_tourists_10k": predicted_tourists,  # 万人次
                "season_label": label,
                "seasonal_coef": seasonal_coef,
                "yoy_growth_pct": yoy_pct,
                "confidence": CONFIDENCE,
                "events": MONTHLY_EVENTS[month],
            })

    return forecasts


# ============== 【R9】噪声注入 ==============
def _assert_threshold_parity_with_16():
    """16 号是噪声模型的定稿实现, 阈值不一致则直接 raise, 不静默继续。"""
    p = Path(__file__).parent / "16_decision_truth.py"
    if not p.exists():
        print("[WARN] 未找到 16_decision_truth.py, 跳过阈值一致性校验")
        return
    spec = importlib.util.spec_from_file_location("dt16", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if list(mod.SEASON_THRESHOLDS) != SEASON_THRESHOLDS or mod.SEASON_FLOOR != SEASON_FLOOR:
        raise RuntimeError("01 与 16 的季节阈值不一致, 停下同步后再跑")


def inject_noise(forecasts, level, seed):
    """
    对 clean 记录施加 w=0 纯形状乘性噪声 (与 16.inject(w=0) 逐式一致)。
    返回 (污染后记录列表, 翻转清单)。记录里保留 clean_* 字段与 noise_e。
    """
    import numpy as np
    if not (0.0 < level < 1.0):
        raise ValueError(f"--noise-level 须在 (0,1) 内, 收到 {level}")
    if seed is None:
        raise ValueError("--noise-level > 0 时必须给 --noise-seed, 否则不可复现")
    _assert_threshold_parity_with_16()

    rng = np.random.default_rng(seed)
    e = rng.uniform(-level, level, size=(len(TARGET_CITIES), 12))

    by_city = {c: sorted([r for r in forecasts if r["city"] == c], key=lambda r: r["month"])
               for c in TARGET_CITIES}
    out, flips = [], []
    for ci, city in enumerate(TARGET_CITIES):
        recs = by_city[city]
        assert len(recs) == 12 and [r["month"] for r in recs] == list(range(1, 13))
        coef = np.array([r["seasonal_coef"] for r in recs], dtype=float)
        raw = coef * (1.0 + e[ci])
        coef_n = raw * 12.0 / raw.sum()
        assert abs(coef_n.sum() - 12.0) < 1e-9, "年总量守恒失败"
        monthly_avg = BASELINE_2024[city] * GROWTH_RATE_TO_2026[city] / 12

        for m, r in enumerate(recs):
            c_new = round(float(coef_n[m]), 4)
            v_new = round(monthly_avg * c_new, 1)
            lab_new = season_label(c_new)
            base_2024 = BASELINE_2024[city] / 12 * r["seasonal_coef"]     # 历史基线用 clean coef
            yoy_new = round((v_new - base_2024) / base_2024 * 100, 1)
            nr = dict(r)
            nr.update({
                "predicted_tourists_10k": v_new,
                "season_label": lab_new,
                "seasonal_coef": c_new,
                "yoy_growth_pct": yoy_new,
                "clean_predicted_tourists_10k": r["predicted_tourists_10k"],
                "clean_season_label": r["season_label"],
                "clean_seasonal_coef": r["seasonal_coef"],
                "noise_e": round(float(e[ci, m]), 6),
            })
            out.append(nr)
            if lab_new != r["season_label"]:
                flips.append({"city": city, "month": r["month"],
                              "clean": r["season_label"], "noisy": lab_new,
                              "coef_clean": r["seasonal_coef"], "coef_noisy": c_new})
    return out, flips


def noise_out_path(level, seed):
    return f"{NOISE_DIR}/forecasts_noise_k{int(round(level * 100)):02d}_seed{seed}.json"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--noise-level", type=float, default=0.0,
                    help="噪声档位 k (0 = clean, 行为与旧版完全一致); 定稿档 0.1 / 0.3 / 0.7")
    ap.add_argument("--noise-seed", type=int, default=None, help="噪声随机种子, k>0 时必填")
    ap.add_argument("--out", type=str, default=None, help="覆盖输出路径")
    args = ap.parse_args()

    forecasts = generate_forecasts()
    payload = {
        "generated_at": datetime.now().isoformat(),
        "assumed_current_date": ASSUMED_CURRENT_DATE,
        "note": "模拟预测数据, 用于原型验证. 未来将替换为 GM/Informer 真实输出.",
    }
    out_path = args.out or FORECAST_PATH

    if args.noise_level > 0:
        forecasts, flips = inject_noise(forecasts, args.noise_level, args.noise_seed)
        payload["note"] += f" 【已注入噪声 k={args.noise_level} seed={args.noise_seed}】"
        payload["noise"] = {
            "level": args.noise_level, "seed": args.noise_seed, "w": 0.0,
            "model": "iid multiplicative uniform on seasonal shape, renormalized to sum 12; "
                     "parity with 16_decision_truth.inject(w=0); events kept clean; "
                     "yoy vs clean 2024 baseline",
            "n_label_flips": len(flips), "label_flips": flips,
        }
        out_path = args.out or noise_out_path(args.noise_level, args.noise_seed)
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
    payload["records"] = forecasts

    # 保存
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    print(f"已生成 {len(forecasts)} 条月度预测 -> {out_path}")
    if args.noise_level > 0:
        print(f"噪声 k={args.noise_level} seed={args.noise_seed}: 标签翻转 {len(flips)}/36")
        for fl in flips:
            print(f"  {fl['city']} {fl['month']:2d}月 {fl['clean']}→{fl['noisy']} "
                  f"(coef {fl['coef_clean']:.4f}→{fl['coef_noisy']:.4f})")
    print()
    print("样例 (桂林市前 3 个月):")
    for r in forecasts[:3]:
        print(f"  {r['city']} {r['year']}-{r['month']:02d}: "
              f"{r['predicted_tourists_10k']:.1f}万人次 | "
              f"{r['season_label']} | 同比{r['yoy_growth_pct']:+.1f}% | {r['events']}")
