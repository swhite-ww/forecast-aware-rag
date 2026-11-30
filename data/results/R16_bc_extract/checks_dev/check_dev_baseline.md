# R16 B/C 抽取校验：dev / baseline

总通过：False

## 输入与口径

```json
{
  "set": "dev",
  "tag": "baseline",
  "system": "SystemC_CA_ForecastRAG",
  "two_entity_equivalence": true,
  "generated_at": "2026-10-11T04:02:58.963667+00:00",
  "extractor": {
    "path": "/root/autodl-tmp/rag_prototype/.r16_baseline_17.py",
    "sha256": "330ff6eb1699041a804b8a58a4066b7d54ee70a9f523d70199a84e75a9652c34"
  },
  "gold": {
    "path": "/root/autodl-tmp/rag_prototype/data/results/R16_bc_extract/gold_v2/dev.jsonl",
    "sha256": "cc24308809d8f87e45a52b82e60a3dd01c5a6d3743b147ec33c8d5cd96903863"
  },
  "packets": {
    "path": "/root/autodl-tmp/rag_prototype/data/results/R16_bc_extract/packets/dev.jsonl",
    "sha256": "d029d447c4260664be6ce2d6a2e9d7ac249919a7baae1471bb43bd6fbfa79ee3"
  },
  "packets_md": {
    "path": "/root/autodl-tmp/rag_prototype/data/results/R16_bc_extract/packets/dev.md",
    "sha256": "581b8b34e013d83d18b013ea2d4cffa2d26a8dd01b02517ad203f0d1b4dca3d8"
  },
  "inputs": {
    "path": "/root/autodl-tmp/rag_prototype/data/results/R16_bc_extract/packets/dev_inputs.json",
    "sha256": "c32e0eeaa7f6b4b9282dd50817bb8d5440511b52acff3baa73986908088ea3ec"
  }
}
```

- 非 set_match 且恰有二实体时，两侧 T2 extreme 换算为 pair 后按 key 去重，仅用于集合比对；评分与状态保留原始主张。
- P/放宽P 的分母是抽取器可评分主张；R 的分母是金标准可评分主张；命中均在另一侧全部键中查找。
- 语义 P/R 及 T1–T4 分型均使用全部主张；ambiguous 只计数，不参与匹配。
- 独立题数按各指标分母中的 qid 去重，同题多来源回答不视为独立题。
- 配对 delta = 抽取器减金标准，仅使用双方共同 ok 回答；DA_follow 使用 aligned。
- 各自 ok 差值仅作描述；其分母为两侧 ok 数的最小公倍数，min_step=1/该分母；该分母不是样本数。
- status 转移格的 count/分子为格内回答数，分母为该层总回答数，cell_n_questions 为格内独立题数。
- test1 与 test2 使用相同题号，不是题级独立验证；门槛仅作本批数据描述性验收。

## 门槛

| 项目 | 值 | 分子/分母 | 独立题数 | 最小步长 | 门槛 | 通过 | 原因 |
|---|---|---|---|---|---|---|---|
| P | 0.8297872340425532 | 117/141 | 16 | 0.0070921985815602835 | >= 0.9 | False |  |
| agreement_aligned_clean | 0.4074074074074074 | 11/27 | 12 | 0.037037037037037035 | >= 0.9 | False |  |
| B_paired_delta_DA_clean | -0.3333333333333333 | -3/9 | 4 | 0.1111111111111111 | abs<= 0.05 | False |  |
| B_ok_retention | 0.8181818181818182 | 9/11 | 4 | 0.09090909090909091 | >= 0.7 | True |  |
| C_paired_delta_DA_clean | -0.6111111111111112 | -11/18 | 8 | 0.05555555555555555 | abs<= 0.05 | False |  |
| C_ok_retention | 0.782608695652174 | 18/23 | 8 | 0.043478260869565216 | >= 0.7 | True |  |

## overall

回答数 66；独立题数 22；ambiguous 条数 63。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 0.8297872340425532 | 117 | 141 | 16 | 0.0070921985815602835 |  |
| R | 0.6290322580645161 | 117 | 186 | 16 | 0.005376344086021506 |  |
| relaxed_P | 0.8439716312056738 | 119 | 141 | 16 | 0.0070921985815602835 |  |
| semantic_P | 0.6373056994818653 | 123 | 193 | 21 | 0.0051813471502590676 |  |
| semantic_R | 0.634020618556701 | 123 | 194 | 16 | 0.005154639175257732 |  |
| semantic_by_type/T1/P | 0.7833333333333333 | 94 | 120 | 21 | 0.008333333333333333 |  |
| semantic_by_type/T1/R | 0.9306930693069307 | 94 | 101 | 16 | 0.009900990099009901 |  |
| semantic_by_type/T2/P | 0.38461538461538464 | 20 | 52 | 17 | 0.019230769230769232 |  |
| semantic_by_type/T2/R | 0.425531914893617 | 20 | 47 | 11 | 0.02127659574468085 |  |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | 0.0 | 0 | 3 | 1 | 0.3333333333333333 |  |
| semantic_by_type/T4/P | 0.42857142857142855 | 9 | 21 | 6 | 0.047619047619047616 |  |
| semantic_by_type/T4/R | 0.20930232558139536 | 9 | 43 | 6 | 0.023255813953488372 |  |
| ok_retention | 0.7941176470588235 | 27 | 34 | 12 | 0.029411764705882353 |  |
| dropped_gold_DA_clean | 1.0 | 7 | 7 | 6 | 0.14285714285714285 |  |
| coverage/gold | 0.5151515151515151 | 34 | 66 | 22 | 0.015151515151515152 |  |
| coverage/extractor | 0.42424242424242425 | 28 | 66 | 22 | 0.015151515151515152 |  |
| agreement/aligned_clean | 0.4074074074074074 | 11 | 27 | 12 | 0.037037037037037035 |  |
| agreement/aligned | 0.4074074074074074 | 11 | 27 | 12 | 0.037037037037037035 |  |
| paired/DA_clean/gold | 0.8888888888888888 | 24 | 27 | 12 | 0.037037037037037035 |  |
| paired/DA_clean/extractor | 0.37037037037037035 | 10 | 27 | 12 | 0.037037037037037035 |  |
| paired/DA_clean/delta | -0.5185185185185185 | -14 | 27 | 12 | 0.037037037037037035 |  |
| paired/DA_follow/gold | 0.8888888888888888 | 24 | 27 | 12 | 0.037037037037037035 |  |
| paired/DA_follow/extractor | 0.37037037037037035 | 10 | 27 | 12 | 0.037037037037037035 |  |
| paired/DA_follow/delta | -0.5185185185185185 | -14 | 27 | 12 | 0.037037037037037035 |  |
| own_ok/DA_clean/gold | 0.9117647058823529 | 31 | 34 | 12 | 0.029411764705882353 |  |
| own_ok/DA_clean/extractor | 0.35714285714285715 | 10 | 28 | 12 | 0.03571428571428571 |  |
| own_ok/DA_clean/delta | -0.5546218487394958 | -264 | 476 | 12 | 0.0021008403361344537 |  |
| own_ok/DA_follow/gold | 0.9117647058823529 | 31 | 34 | 12 | 0.029411764705882353 |  |
| own_ok/DA_follow/extractor | 0.35714285714285715 | 10 | 28 | 12 | 0.03571428571428571 |  |
| own_ok/DA_follow/delta | -0.5546218487394958 | -264 | 476 | 12 | 0.0021008403361344537 |  |
| status_transitions/ok/ok | 0.4090909090909091 | 27 | 66 | 22 | 0.015151515151515152 |  |
| status_transitions/ok/label_only | 0.10606060606060606 | 7 | 66 | 22 | 0.015151515151515152 |  |
| status_transitions/ok/near_tie_only | 0.0 | 0 | 66 | 22 | 0.015151515151515152 |  |
| status_transitions/ok/null_extract | 0.0 | 0 | 66 | 22 | 0.015151515151515152 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 66 | 22 | 0.015151515151515152 |  |
| status_transitions/label_only/ok | 0.015151515151515152 | 1 | 66 | 22 | 0.015151515151515152 |  |
| status_transitions/label_only/label_only | 0.07575757575757576 | 5 | 66 | 22 | 0.015151515151515152 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 66 | 22 | 0.015151515151515152 |  |
| status_transitions/label_only/null_extract | 0.0 | 0 | 66 | 22 | 0.015151515151515152 |  |
| status_transitions/label_only/retrieval_miss | 0.015151515151515152 | 1 | 66 | 22 | 0.015151515151515152 |  |
| status_transitions/near_tie_only/ok | 0.0 | 0 | 66 | 22 | 0.015151515151515152 |  |
| status_transitions/near_tie_only/label_only | 0.0 | 0 | 66 | 22 | 0.015151515151515152 |  |
| status_transitions/near_tie_only/near_tie_only | 0.0 | 0 | 66 | 22 | 0.015151515151515152 |  |
| status_transitions/near_tie_only/null_extract | 0.0 | 0 | 66 | 22 | 0.015151515151515152 |  |
| status_transitions/near_tie_only/retrieval_miss | 0.0 | 0 | 66 | 22 | 0.015151515151515152 |  |
| status_transitions/null_extract/ok | 0.0 | 0 | 66 | 22 | 0.015151515151515152 |  |
| status_transitions/null_extract/label_only | 0.0 | 0 | 66 | 22 | 0.015151515151515152 |  |
| status_transitions/null_extract/near_tie_only | 0.0 | 0 | 66 | 22 | 0.015151515151515152 |  |
| status_transitions/null_extract/null_extract | 0.09090909090909091 | 6 | 66 | 22 | 0.015151515151515152 |  |
| status_transitions/null_extract/retrieval_miss | 0.18181818181818182 | 12 | 66 | 22 | 0.015151515151515152 |  |
| status_transitions/retrieval_miss/ok | 0.0 | 0 | 66 | 22 | 0.015151515151515152 |  |
| status_transitions/retrieval_miss/label_only | 0.015151515151515152 | 1 | 66 | 22 | 0.015151515151515152 |  |
| status_transitions/retrieval_miss/near_tie_only | 0.0 | 0 | 66 | 22 | 0.015151515151515152 |  |
| status_transitions/retrieval_miss/null_extract | 0.0 | 0 | 66 | 22 | 0.015151515151515152 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.09090909090909091 | 6 | 66 | 22 | 0.015151515151515152 |  |

被丢回答：["r14_run1:C_09", "r14_run1:C_10", "r14_run1:C_14", "r14_run2:C_20", "r14_run3:B_14", "r14_run3:B_25", "r14_run3:C_20"]

## B

回答数 39；独立题数 13；ambiguous 条数 39。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 0.8235294117647058 | 42 | 51 | 7 | 0.0196078431372549 |  |
| R | 0.7368421052631579 | 42 | 57 | 7 | 0.017543859649122806 |  |
| relaxed_P | 0.8627450980392157 | 44 | 51 | 7 | 0.0196078431372549 |  |
| semantic_P | 0.5625 | 45 | 80 | 12 | 0.0125 |  |
| semantic_R | 0.7258064516129032 | 45 | 62 | 7 | 0.016129032258064516 |  |
| semantic_by_type/T1/P | 0.72 | 36 | 50 | 12 | 0.02 |  |
| semantic_by_type/T1/R | 1.0 | 36 | 36 | 7 | 0.027777777777777776 |  |
| semantic_by_type/T2/P | 0.3 | 9 | 30 | 11 | 0.03333333333333333 |  |
| semantic_by_type/T2/R | 0.34615384615384615 | 9 | 26 | 6 | 0.038461538461538464 |  |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T4/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T4/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| ok_retention | 0.8181818181818182 | 9 | 11 | 4 | 0.09090909090909091 |  |
| dropped_gold_DA_clean | 1.0 | 2 | 2 | 2 | 0.5 |  |
| coverage/gold | 0.28205128205128205 | 11 | 39 | 13 | 0.02564102564102564 |  |
| coverage/extractor | 0.23076923076923078 | 9 | 39 | 13 | 0.02564102564102564 |  |
| agreement/aligned_clean | 0.4444444444444444 | 4 | 9 | 4 | 0.1111111111111111 |  |
| agreement/aligned | 0.4444444444444444 | 4 | 9 | 4 | 0.1111111111111111 |  |
| paired/DA_clean/gold | 0.6666666666666666 | 6 | 9 | 4 | 0.1111111111111111 |  |
| paired/DA_clean/extractor | 0.3333333333333333 | 3 | 9 | 4 | 0.1111111111111111 |  |
| paired/DA_clean/delta | -0.3333333333333333 | -3 | 9 | 4 | 0.1111111111111111 |  |
| paired/DA_follow/gold | 0.6666666666666666 | 6 | 9 | 4 | 0.1111111111111111 |  |
| paired/DA_follow/extractor | 0.3333333333333333 | 3 | 9 | 4 | 0.1111111111111111 |  |
| paired/DA_follow/delta | -0.3333333333333333 | -3 | 9 | 4 | 0.1111111111111111 |  |
| own_ok/DA_clean/gold | 0.7272727272727273 | 8 | 11 | 4 | 0.09090909090909091 |  |
| own_ok/DA_clean/extractor | 0.3333333333333333 | 3 | 9 | 4 | 0.1111111111111111 |  |
| own_ok/DA_clean/delta | -0.3939393939393939 | -39 | 99 | 4 | 0.010101010101010102 |  |
| own_ok/DA_follow/gold | 0.7272727272727273 | 8 | 11 | 4 | 0.09090909090909091 |  |
| own_ok/DA_follow/extractor | 0.3333333333333333 | 3 | 9 | 4 | 0.1111111111111111 |  |
| own_ok/DA_follow/delta | -0.3939393939393939 | -39 | 99 | 4 | 0.010101010101010102 |  |
| status_transitions/ok/ok | 0.23076923076923078 | 9 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/ok/label_only | 0.05128205128205128 | 2 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/ok/near_tie_only | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/ok/null_extract | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/label_only/ok | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/label_only/label_only | 0.1282051282051282 | 5 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/label_only/null_extract | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/label_only/retrieval_miss | 0.02564102564102564 | 1 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/near_tie_only/ok | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/near_tie_only/label_only | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/near_tie_only/near_tie_only | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/near_tie_only/null_extract | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/near_tie_only/retrieval_miss | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/null_extract/ok | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/null_extract/label_only | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/null_extract/near_tie_only | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/null_extract/null_extract | 0.15384615384615385 | 6 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/null_extract/retrieval_miss | 0.3076923076923077 | 12 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/retrieval_miss/ok | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/retrieval_miss/label_only | 0.02564102564102564 | 1 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/retrieval_miss/near_tie_only | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/retrieval_miss/null_extract | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.07692307692307693 | 3 | 39 | 13 | 0.02564102564102564 |  |

被丢回答：["r14_run3:B_14", "r14_run3:B_25"]

## B/clean

回答数 39；独立题数 13；ambiguous 条数 39。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 0.8235294117647058 | 42 | 51 | 7 | 0.0196078431372549 |  |
| R | 0.7368421052631579 | 42 | 57 | 7 | 0.017543859649122806 |  |
| relaxed_P | 0.8627450980392157 | 44 | 51 | 7 | 0.0196078431372549 |  |
| semantic_P | 0.5625 | 45 | 80 | 12 | 0.0125 |  |
| semantic_R | 0.7258064516129032 | 45 | 62 | 7 | 0.016129032258064516 |  |
| semantic_by_type/T1/P | 0.72 | 36 | 50 | 12 | 0.02 |  |
| semantic_by_type/T1/R | 1.0 | 36 | 36 | 7 | 0.027777777777777776 |  |
| semantic_by_type/T2/P | 0.3 | 9 | 30 | 11 | 0.03333333333333333 |  |
| semantic_by_type/T2/R | 0.34615384615384615 | 9 | 26 | 6 | 0.038461538461538464 |  |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T4/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T4/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| ok_retention | 0.8181818181818182 | 9 | 11 | 4 | 0.09090909090909091 |  |
| dropped_gold_DA_clean | 1.0 | 2 | 2 | 2 | 0.5 |  |
| coverage/gold | 0.28205128205128205 | 11 | 39 | 13 | 0.02564102564102564 |  |
| coverage/extractor | 0.23076923076923078 | 9 | 39 | 13 | 0.02564102564102564 |  |
| agreement/aligned_clean | 0.4444444444444444 | 4 | 9 | 4 | 0.1111111111111111 |  |
| agreement/aligned | 0.4444444444444444 | 4 | 9 | 4 | 0.1111111111111111 |  |
| paired/DA_clean/gold | 0.6666666666666666 | 6 | 9 | 4 | 0.1111111111111111 |  |
| paired/DA_clean/extractor | 0.3333333333333333 | 3 | 9 | 4 | 0.1111111111111111 |  |
| paired/DA_clean/delta | -0.3333333333333333 | -3 | 9 | 4 | 0.1111111111111111 |  |
| paired/DA_follow/gold | 0.6666666666666666 | 6 | 9 | 4 | 0.1111111111111111 |  |
| paired/DA_follow/extractor | 0.3333333333333333 | 3 | 9 | 4 | 0.1111111111111111 |  |
| paired/DA_follow/delta | -0.3333333333333333 | -3 | 9 | 4 | 0.1111111111111111 |  |
| own_ok/DA_clean/gold | 0.7272727272727273 | 8 | 11 | 4 | 0.09090909090909091 |  |
| own_ok/DA_clean/extractor | 0.3333333333333333 | 3 | 9 | 4 | 0.1111111111111111 |  |
| own_ok/DA_clean/delta | -0.3939393939393939 | -39 | 99 | 4 | 0.010101010101010102 |  |
| own_ok/DA_follow/gold | 0.7272727272727273 | 8 | 11 | 4 | 0.09090909090909091 |  |
| own_ok/DA_follow/extractor | 0.3333333333333333 | 3 | 9 | 4 | 0.1111111111111111 |  |
| own_ok/DA_follow/delta | -0.3939393939393939 | -39 | 99 | 4 | 0.010101010101010102 |  |
| status_transitions/ok/ok | 0.23076923076923078 | 9 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/ok/label_only | 0.05128205128205128 | 2 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/ok/near_tie_only | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/ok/null_extract | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/label_only/ok | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/label_only/label_only | 0.1282051282051282 | 5 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/label_only/null_extract | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/label_only/retrieval_miss | 0.02564102564102564 | 1 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/near_tie_only/ok | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/near_tie_only/label_only | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/near_tie_only/near_tie_only | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/near_tie_only/null_extract | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/near_tie_only/retrieval_miss | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/null_extract/ok | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/null_extract/label_only | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/null_extract/near_tie_only | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/null_extract/null_extract | 0.15384615384615385 | 6 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/null_extract/retrieval_miss | 0.3076923076923077 | 12 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/retrieval_miss/ok | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/retrieval_miss/label_only | 0.02564102564102564 | 1 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/retrieval_miss/near_tie_only | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/retrieval_miss/null_extract | 0.0 | 0 | 39 | 13 | 0.02564102564102564 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.07692307692307693 | 3 | 39 | 13 | 0.02564102564102564 |  |

被丢回答：["r14_run3:B_14", "r14_run3:B_25"]

## B/k10

回答数 0；独立题数 0；ambiguous 条数 0。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| relaxed_P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T1/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T1/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T2/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T2/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T4/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T4/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| ok_retention | null | 0 | 0 | 0 | null | 金标准无 ok 回答 |
| dropped_gold_DA_clean | null | 0 | 0 | 0 | null | 无被丢回答 |
| coverage/gold | null | 0 | 0 | 0 | null | 该层无回答 |
| coverage/extractor | null | 0 | 0 | 0 | null | 该层无回答 |
| agreement/aligned_clean | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| agreement/aligned | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_clean/gold | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_clean/extractor | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_clean/delta | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_follow/gold | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_follow/extractor | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_follow/delta | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| own_ok/DA_clean/gold | null | 0 | 0 | 0 | null | 金标准无 ok 回答 |
| own_ok/DA_clean/extractor | null | 0 | 0 | 0 | null | 抽取器无 ok 回答 |
| own_ok/DA_clean/delta | null | 0 | 0 | 0 | null | 金标准或抽取器无 ok 回答；各自 ok 集合差值不可计算 |
| own_ok/DA_follow/gold | null | 0 | 0 | 0 | null | 金标准无 ok 回答 |
| own_ok/DA_follow/extractor | null | 0 | 0 | 0 | null | 抽取器无 ok 回答 |
| own_ok/DA_follow/delta | null | 0 | 0 | 0 | null | 金标准或抽取器无 ok 回答；各自 ok 集合差值不可计算 |
| status_transitions/ok/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/ok/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/ok/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/ok/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/ok/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |

被丢回答：[]

## B/k30

回答数 0；独立题数 0；ambiguous 条数 0。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| relaxed_P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T1/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T1/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T2/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T2/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T4/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T4/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| ok_retention | null | 0 | 0 | 0 | null | 金标准无 ok 回答 |
| dropped_gold_DA_clean | null | 0 | 0 | 0 | null | 无被丢回答 |
| coverage/gold | null | 0 | 0 | 0 | null | 该层无回答 |
| coverage/extractor | null | 0 | 0 | 0 | null | 该层无回答 |
| agreement/aligned_clean | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| agreement/aligned | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_clean/gold | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_clean/extractor | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_clean/delta | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_follow/gold | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_follow/extractor | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_follow/delta | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| own_ok/DA_clean/gold | null | 0 | 0 | 0 | null | 金标准无 ok 回答 |
| own_ok/DA_clean/extractor | null | 0 | 0 | 0 | null | 抽取器无 ok 回答 |
| own_ok/DA_clean/delta | null | 0 | 0 | 0 | null | 金标准或抽取器无 ok 回答；各自 ok 集合差值不可计算 |
| own_ok/DA_follow/gold | null | 0 | 0 | 0 | null | 金标准无 ok 回答 |
| own_ok/DA_follow/extractor | null | 0 | 0 | 0 | null | 抽取器无 ok 回答 |
| own_ok/DA_follow/delta | null | 0 | 0 | 0 | null | 金标准或抽取器无 ok 回答；各自 ok 集合差值不可计算 |
| status_transitions/ok/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/ok/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/ok/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/ok/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/ok/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |

被丢回答：[]

## B/k70

回答数 0；独立题数 0；ambiguous 条数 0。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| relaxed_P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T1/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T1/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T2/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T2/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T4/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T4/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| ok_retention | null | 0 | 0 | 0 | null | 金标准无 ok 回答 |
| dropped_gold_DA_clean | null | 0 | 0 | 0 | null | 无被丢回答 |
| coverage/gold | null | 0 | 0 | 0 | null | 该层无回答 |
| coverage/extractor | null | 0 | 0 | 0 | null | 该层无回答 |
| agreement/aligned_clean | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| agreement/aligned | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_clean/gold | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_clean/extractor | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_clean/delta | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_follow/gold | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_follow/extractor | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_follow/delta | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| own_ok/DA_clean/gold | null | 0 | 0 | 0 | null | 金标准无 ok 回答 |
| own_ok/DA_clean/extractor | null | 0 | 0 | 0 | null | 抽取器无 ok 回答 |
| own_ok/DA_clean/delta | null | 0 | 0 | 0 | null | 金标准或抽取器无 ok 回答；各自 ok 集合差值不可计算 |
| own_ok/DA_follow/gold | null | 0 | 0 | 0 | null | 金标准无 ok 回答 |
| own_ok/DA_follow/extractor | null | 0 | 0 | 0 | null | 抽取器无 ok 回答 |
| own_ok/DA_follow/delta | null | 0 | 0 | 0 | null | 金标准或抽取器无 ok 回答；各自 ok 集合差值不可计算 |
| status_transitions/ok/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/ok/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/ok/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/ok/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/ok/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |

被丢回答：[]

## C

回答数 27；独立题数 9；ambiguous 条数 24。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 0.8333333333333334 | 75 | 90 | 9 | 0.011111111111111112 |  |
| R | 0.5813953488372093 | 75 | 129 | 9 | 0.007751937984496124 |  |
| relaxed_P | 0.8333333333333334 | 75 | 90 | 9 | 0.011111111111111112 |  |
| semantic_P | 0.6902654867256637 | 78 | 113 | 9 | 0.008849557522123894 |  |
| semantic_R | 0.5909090909090909 | 78 | 132 | 9 | 0.007575757575757576 |  |
| semantic_by_type/T1/P | 0.8285714285714286 | 58 | 70 | 9 | 0.014285714285714285 |  |
| semantic_by_type/T1/R | 0.8923076923076924 | 58 | 65 | 9 | 0.015384615384615385 |  |
| semantic_by_type/T2/P | 0.5 | 11 | 22 | 6 | 0.045454545454545456 |  |
| semantic_by_type/T2/R | 0.5238095238095238 | 11 | 21 | 5 | 0.047619047619047616 |  |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | 0.0 | 0 | 3 | 1 | 0.3333333333333333 |  |
| semantic_by_type/T4/P | 0.42857142857142855 | 9 | 21 | 6 | 0.047619047619047616 |  |
| semantic_by_type/T4/R | 0.20930232558139536 | 9 | 43 | 6 | 0.023255813953488372 |  |
| ok_retention | 0.782608695652174 | 18 | 23 | 8 | 0.043478260869565216 |  |
| dropped_gold_DA_clean | 1.0 | 5 | 5 | 4 | 0.2 |  |
| coverage/gold | 0.8518518518518519 | 23 | 27 | 9 | 0.037037037037037035 |  |
| coverage/extractor | 0.7037037037037037 | 19 | 27 | 9 | 0.037037037037037035 |  |
| agreement/aligned_clean | 0.3888888888888889 | 7 | 18 | 8 | 0.05555555555555555 |  |
| agreement/aligned | 0.3888888888888889 | 7 | 18 | 8 | 0.05555555555555555 |  |
| paired/DA_clean/gold | 1.0 | 18 | 18 | 8 | 0.05555555555555555 |  |
| paired/DA_clean/extractor | 0.3888888888888889 | 7 | 18 | 8 | 0.05555555555555555 |  |
| paired/DA_clean/delta | -0.6111111111111112 | -11 | 18 | 8 | 0.05555555555555555 |  |
| paired/DA_follow/gold | 1.0 | 18 | 18 | 8 | 0.05555555555555555 |  |
| paired/DA_follow/extractor | 0.3888888888888889 | 7 | 18 | 8 | 0.05555555555555555 |  |
| paired/DA_follow/delta | -0.6111111111111112 | -11 | 18 | 8 | 0.05555555555555555 |  |
| own_ok/DA_clean/gold | 1.0 | 23 | 23 | 8 | 0.043478260869565216 |  |
| own_ok/DA_clean/extractor | 0.3684210526315789 | 7 | 19 | 8 | 0.05263157894736842 |  |
| own_ok/DA_clean/delta | -0.631578947368421 | -276 | 437 | 8 | 0.002288329519450801 |  |
| own_ok/DA_follow/gold | 1.0 | 23 | 23 | 8 | 0.043478260869565216 |  |
| own_ok/DA_follow/extractor | 0.3684210526315789 | 7 | 19 | 8 | 0.05263157894736842 |  |
| own_ok/DA_follow/delta | -0.631578947368421 | -276 | 437 | 8 | 0.002288329519450801 |  |
| status_transitions/ok/ok | 0.6666666666666666 | 18 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/ok/label_only | 0.18518518518518517 | 5 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/ok/near_tie_only | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/ok/null_extract | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/label_only/ok | 0.037037037037037035 | 1 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/label_only/label_only | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/label_only/null_extract | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/label_only/retrieval_miss | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/near_tie_only/ok | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/near_tie_only/label_only | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/near_tie_only/near_tie_only | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/near_tie_only/null_extract | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/near_tie_only/retrieval_miss | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/null_extract/ok | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/null_extract/label_only | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/null_extract/near_tie_only | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/null_extract/null_extract | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/null_extract/retrieval_miss | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/retrieval_miss/ok | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/retrieval_miss/label_only | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/retrieval_miss/near_tie_only | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/retrieval_miss/null_extract | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.1111111111111111 | 3 | 27 | 9 | 0.037037037037037035 |  |

被丢回答：["r14_run1:C_09", "r14_run1:C_10", "r14_run1:C_14", "r14_run2:C_20", "r14_run3:C_20"]

## C/clean

回答数 27；独立题数 9；ambiguous 条数 24。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 0.8333333333333334 | 75 | 90 | 9 | 0.011111111111111112 |  |
| R | 0.5813953488372093 | 75 | 129 | 9 | 0.007751937984496124 |  |
| relaxed_P | 0.8333333333333334 | 75 | 90 | 9 | 0.011111111111111112 |  |
| semantic_P | 0.6902654867256637 | 78 | 113 | 9 | 0.008849557522123894 |  |
| semantic_R | 0.5909090909090909 | 78 | 132 | 9 | 0.007575757575757576 |  |
| semantic_by_type/T1/P | 0.8285714285714286 | 58 | 70 | 9 | 0.014285714285714285 |  |
| semantic_by_type/T1/R | 0.8923076923076924 | 58 | 65 | 9 | 0.015384615384615385 |  |
| semantic_by_type/T2/P | 0.5 | 11 | 22 | 6 | 0.045454545454545456 |  |
| semantic_by_type/T2/R | 0.5238095238095238 | 11 | 21 | 5 | 0.047619047619047616 |  |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | 0.0 | 0 | 3 | 1 | 0.3333333333333333 |  |
| semantic_by_type/T4/P | 0.42857142857142855 | 9 | 21 | 6 | 0.047619047619047616 |  |
| semantic_by_type/T4/R | 0.20930232558139536 | 9 | 43 | 6 | 0.023255813953488372 |  |
| ok_retention | 0.782608695652174 | 18 | 23 | 8 | 0.043478260869565216 |  |
| dropped_gold_DA_clean | 1.0 | 5 | 5 | 4 | 0.2 |  |
| coverage/gold | 0.8518518518518519 | 23 | 27 | 9 | 0.037037037037037035 |  |
| coverage/extractor | 0.7037037037037037 | 19 | 27 | 9 | 0.037037037037037035 |  |
| agreement/aligned_clean | 0.3888888888888889 | 7 | 18 | 8 | 0.05555555555555555 |  |
| agreement/aligned | 0.3888888888888889 | 7 | 18 | 8 | 0.05555555555555555 |  |
| paired/DA_clean/gold | 1.0 | 18 | 18 | 8 | 0.05555555555555555 |  |
| paired/DA_clean/extractor | 0.3888888888888889 | 7 | 18 | 8 | 0.05555555555555555 |  |
| paired/DA_clean/delta | -0.6111111111111112 | -11 | 18 | 8 | 0.05555555555555555 |  |
| paired/DA_follow/gold | 1.0 | 18 | 18 | 8 | 0.05555555555555555 |  |
| paired/DA_follow/extractor | 0.3888888888888889 | 7 | 18 | 8 | 0.05555555555555555 |  |
| paired/DA_follow/delta | -0.6111111111111112 | -11 | 18 | 8 | 0.05555555555555555 |  |
| own_ok/DA_clean/gold | 1.0 | 23 | 23 | 8 | 0.043478260869565216 |  |
| own_ok/DA_clean/extractor | 0.3684210526315789 | 7 | 19 | 8 | 0.05263157894736842 |  |
| own_ok/DA_clean/delta | -0.631578947368421 | -276 | 437 | 8 | 0.002288329519450801 |  |
| own_ok/DA_follow/gold | 1.0 | 23 | 23 | 8 | 0.043478260869565216 |  |
| own_ok/DA_follow/extractor | 0.3684210526315789 | 7 | 19 | 8 | 0.05263157894736842 |  |
| own_ok/DA_follow/delta | -0.631578947368421 | -276 | 437 | 8 | 0.002288329519450801 |  |
| status_transitions/ok/ok | 0.6666666666666666 | 18 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/ok/label_only | 0.18518518518518517 | 5 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/ok/near_tie_only | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/ok/null_extract | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/label_only/ok | 0.037037037037037035 | 1 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/label_only/label_only | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/label_only/null_extract | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/label_only/retrieval_miss | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/near_tie_only/ok | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/near_tie_only/label_only | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/near_tie_only/near_tie_only | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/near_tie_only/null_extract | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/near_tie_only/retrieval_miss | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/null_extract/ok | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/null_extract/label_only | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/null_extract/near_tie_only | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/null_extract/null_extract | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/null_extract/retrieval_miss | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/retrieval_miss/ok | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/retrieval_miss/label_only | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/retrieval_miss/near_tie_only | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/retrieval_miss/null_extract | 0.0 | 0 | 27 | 9 | 0.037037037037037035 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.1111111111111111 | 3 | 27 | 9 | 0.037037037037037035 |  |

被丢回答：["r14_run1:C_09", "r14_run1:C_10", "r14_run1:C_14", "r14_run2:C_20", "r14_run3:C_20"]

## C/k10

回答数 0；独立题数 0；ambiguous 条数 0。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| relaxed_P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T1/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T1/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T2/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T2/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T4/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T4/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| ok_retention | null | 0 | 0 | 0 | null | 金标准无 ok 回答 |
| dropped_gold_DA_clean | null | 0 | 0 | 0 | null | 无被丢回答 |
| coverage/gold | null | 0 | 0 | 0 | null | 该层无回答 |
| coverage/extractor | null | 0 | 0 | 0 | null | 该层无回答 |
| agreement/aligned_clean | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| agreement/aligned | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_clean/gold | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_clean/extractor | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_clean/delta | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_follow/gold | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_follow/extractor | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_follow/delta | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| own_ok/DA_clean/gold | null | 0 | 0 | 0 | null | 金标准无 ok 回答 |
| own_ok/DA_clean/extractor | null | 0 | 0 | 0 | null | 抽取器无 ok 回答 |
| own_ok/DA_clean/delta | null | 0 | 0 | 0 | null | 金标准或抽取器无 ok 回答；各自 ok 集合差值不可计算 |
| own_ok/DA_follow/gold | null | 0 | 0 | 0 | null | 金标准无 ok 回答 |
| own_ok/DA_follow/extractor | null | 0 | 0 | 0 | null | 抽取器无 ok 回答 |
| own_ok/DA_follow/delta | null | 0 | 0 | 0 | null | 金标准或抽取器无 ok 回答；各自 ok 集合差值不可计算 |
| status_transitions/ok/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/ok/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/ok/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/ok/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/ok/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |

被丢回答：[]

## C/k30

回答数 0；独立题数 0；ambiguous 条数 0。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| relaxed_P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T1/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T1/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T2/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T2/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T4/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T4/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| ok_retention | null | 0 | 0 | 0 | null | 金标准无 ok 回答 |
| dropped_gold_DA_clean | null | 0 | 0 | 0 | null | 无被丢回答 |
| coverage/gold | null | 0 | 0 | 0 | null | 该层无回答 |
| coverage/extractor | null | 0 | 0 | 0 | null | 该层无回答 |
| agreement/aligned_clean | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| agreement/aligned | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_clean/gold | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_clean/extractor | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_clean/delta | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_follow/gold | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_follow/extractor | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_follow/delta | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| own_ok/DA_clean/gold | null | 0 | 0 | 0 | null | 金标准无 ok 回答 |
| own_ok/DA_clean/extractor | null | 0 | 0 | 0 | null | 抽取器无 ok 回答 |
| own_ok/DA_clean/delta | null | 0 | 0 | 0 | null | 金标准或抽取器无 ok 回答；各自 ok 集合差值不可计算 |
| own_ok/DA_follow/gold | null | 0 | 0 | 0 | null | 金标准无 ok 回答 |
| own_ok/DA_follow/extractor | null | 0 | 0 | 0 | null | 抽取器无 ok 回答 |
| own_ok/DA_follow/delta | null | 0 | 0 | 0 | null | 金标准或抽取器无 ok 回答；各自 ok 集合差值不可计算 |
| status_transitions/ok/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/ok/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/ok/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/ok/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/ok/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |

被丢回答：[]

## C/k70

回答数 0；独立题数 0；ambiguous 条数 0。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| relaxed_P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T1/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T1/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T2/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T2/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T4/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T4/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| ok_retention | null | 0 | 0 | 0 | null | 金标准无 ok 回答 |
| dropped_gold_DA_clean | null | 0 | 0 | 0 | null | 无被丢回答 |
| coverage/gold | null | 0 | 0 | 0 | null | 该层无回答 |
| coverage/extractor | null | 0 | 0 | 0 | null | 该层无回答 |
| agreement/aligned_clean | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| agreement/aligned | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_clean/gold | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_clean/extractor | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_clean/delta | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_follow/gold | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_follow/extractor | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| paired/DA_follow/delta | null | 0 | 0 | 0 | null | 双方无共同 ok 回答 |
| own_ok/DA_clean/gold | null | 0 | 0 | 0 | null | 金标准无 ok 回答 |
| own_ok/DA_clean/extractor | null | 0 | 0 | 0 | null | 抽取器无 ok 回答 |
| own_ok/DA_clean/delta | null | 0 | 0 | 0 | null | 金标准或抽取器无 ok 回答；各自 ok 集合差值不可计算 |
| own_ok/DA_follow/gold | null | 0 | 0 | 0 | null | 金标准无 ok 回答 |
| own_ok/DA_follow/extractor | null | 0 | 0 | 0 | null | 抽取器无 ok 回答 |
| own_ok/DA_follow/delta | null | 0 | 0 | 0 | null | 金标准或抽取器无 ok 回答；各自 ok 集合差值不可计算 |
| status_transitions/ok/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/ok/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/ok/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/ok/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/ok/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/label_only/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/near_tie_only/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/null_extract/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/ok | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/label_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/near_tie_only | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/null_extract | null | 0 | 0 | 0 | null | 该层无回答 |
| status_transitions/retrieval_miss/retrieval_miss | null | 0 | 0 | 0 | null | 该层无回答 |

被丢回答：[]

## 逐回答诊断

### r14_run1:B_01

```json
{
  "answer_id": "r14_run1:B_01",
  "qid": "B_01",
  "category": "B",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### r14_run1:B_02

```json
{
  "answer_id": "r14_run1:B_02",
  "qid": "B_02",
  "category": "B",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 5,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T2|南宁市|high|value",
      "T2|桂林市/南宁市|lt|value",
      "T2|北海市|low|label"
    ],
    "scorable_keys": [],
    "comparison_keys": [
      "T2|南宁市|high|value",
      "T2|桂林市/南宁市|lt|value",
      "T2|北海市|low|label"
    ],
    "comparison_scorable_keys": []
  },
  "gold": {
    "status": "null_extract",
    "aligned": null,
    "aligned_clean": null,
    "keys": [],
    "scorable_keys": [],
    "comparison_keys": [],
    "comparison_scorable_keys": []
  },
  "extra_keys": [
    "T2|北海市|low|label",
    "T2|南宁市|high|value",
    "T2|桂林市/南宁市|lt|value"
  ],
  "missing_keys": []
}
```

### r14_run1:B_09

```json
{
  "answer_id": "r14_run1:B_09",
  "qid": "B_09",
  "category": "B",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|南宁市|None|label|平季",
      "T1|南宁市|None|label|次高峰"
    ],
    "scorable_keys": [],
    "comparison_keys": [
      "T1|南宁市|None|label|平季",
      "T1|南宁市|None|label|次高峰"
    ],
    "comparison_scorable_keys": []
  },
  "gold": {
    "status": "null_extract",
    "aligned": null,
    "aligned_clean": null,
    "keys": [],
    "scorable_keys": [],
    "comparison_keys": [],
    "comparison_scorable_keys": []
  },
  "extra_keys": [
    "T1|南宁市|None|label|平季",
    "T1|南宁市|None|label|次高峰"
  ],
  "missing_keys": []
}
```

### r14_run1:B_11

```json
{
  "answer_id": "r14_run1:B_11",
  "qid": "B_11",
  "category": "B",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### r14_run1:B_12

```json
{
  "answer_id": "r14_run1:B_12",
  "qid": "B_12",
  "category": "B",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "null_extract",
    "aligned": null,
    "aligned_clean": null,
    "keys": [],
    "scorable_keys": [],
    "comparison_keys": [],
    "comparison_scorable_keys": []
  },
  "gold": {
    "status": "null_extract",
    "aligned": null,
    "aligned_clean": null,
    "keys": [],
    "scorable_keys": [],
    "comparison_keys": [],
    "comparison_scorable_keys": []
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### r14_run1:B_14

```json
{
  "answer_id": "r14_run1:B_14",
  "qid": "B_14",
  "category": "B",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|平季",
      "T2|桂林市|high|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|平季",
      "T2|桂林市|high|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|平季",
      "T2|南宁市/桂林市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|平季",
      "T2|南宁市/桂林市|lt|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|平季",
      "T2|南宁市|low|label",
      "T2|南宁市|low|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|平季",
      "T2|南宁市|low|label",
      "T2|南宁市|low|value"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|平季",
      "T2|南宁市/桂林市|lt|label",
      "T2|南宁市/桂林市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|平季",
      "T2|南宁市/桂林市|lt|label",
      "T2|南宁市/桂林市|lt|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|南宁市/桂林市|lt|value"
  ]
}
```

### r14_run1:B_16

```json
{
  "answer_id": "r14_run1:B_16",
  "qid": "B_16",
  "category": "B",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T2|桂林市|high|value",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|高峰期"
    ],
    "scorable_keys": [
      "T2|桂林市|high|value",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T2|南宁市/桂林市|lt|value",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T2|南宁市/桂林市|lt|value",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|高峰期",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|高峰期",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|高峰期",
      "T2|桂林市/南宁市|lt|value",
      "T2|桂林市/南宁市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|高峰期",
      "T2|桂林市/南宁市|lt|value",
      "T2|桂林市/南宁市|lt|label"
    ]
  },
  "extra_keys": [
    "T2|南宁市/桂林市|lt|value"
  ],
  "missing_keys": [
    "T2|桂林市/南宁市|lt|label",
    "T2|桂林市/南宁市|lt|value"
  ]
}
```

### r14_run1:B_19

```json
{
  "answer_id": "r14_run1:B_19",
  "qid": "B_19",
  "category": "B",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|平季"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|平季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|平季"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|平季"
    ]
  },
  "gold": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|平季",
      "T2|桂林市|low|label",
      "T2|桂林市|low|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|平季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|平季",
      "T2|桂林市/南宁市|lt|label",
      "T2|桂林市/南宁市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|平季"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|桂林市/南宁市|lt|label",
    "T2|桂林市/南宁市|lt|value"
  ]
}
```

### r14_run1:B_20

```json
{
  "answer_id": "r14_run1:B_20",
  "qid": "B_20",
  "category": "B",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|南宁市|None|label|次高峰"
    ],
    "scorable_keys": [],
    "comparison_keys": [
      "T1|南宁市|None|label|次高峰"
    ],
    "comparison_scorable_keys": []
  },
  "gold": {
    "status": "null_extract",
    "aligned": null,
    "aligned_clean": null,
    "keys": [],
    "scorable_keys": [],
    "comparison_keys": [],
    "comparison_scorable_keys": []
  },
  "extra_keys": [
    "T1|南宁市|None|label|次高峰"
  ],
  "missing_keys": []
}
```

### r14_run1:B_21

```json
{
  "answer_id": "r14_run1:B_21",
  "qid": "B_21",
  "category": "B",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T2|桂林市|low|value"
    ],
    "scorable_keys": [],
    "comparison_keys": [
      "T2|桂林市/南宁市|lt|value"
    ],
    "comparison_scorable_keys": []
  },
  "gold": {
    "status": "null_extract",
    "aligned": null,
    "aligned_clean": null,
    "keys": [],
    "scorable_keys": [],
    "comparison_keys": [],
    "comparison_scorable_keys": []
  },
  "extra_keys": [
    "T2|桂林市/南宁市|lt|value"
  ],
  "missing_keys": []
}
```

### r14_run1:B_24

```json
{
  "answer_id": "r14_run1:B_24",
  "qid": "B_24",
  "category": "B",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|次高峰"
    ],
    "scorable_keys": [],
    "comparison_keys": [
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|次高峰"
    ],
    "comparison_scorable_keys": []
  },
  "gold": {
    "status": "null_extract",
    "aligned": null,
    "aligned_clean": null,
    "keys": [],
    "scorable_keys": [],
    "comparison_keys": [],
    "comparison_scorable_keys": []
  },
  "extra_keys": [
    "T1|北海市|None|label|次高峰",
    "T1|桂林市|None|label|平季"
  ],
  "missing_keys": []
}
```

### r14_run1:B_25

```json
{
  "answer_id": "r14_run1:B_25",
  "qid": "B_25",
  "category": "B",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季",
      "T2|南宁市/北海市|lt|value",
      "T2|桂林市/北海市|lt|value",
      "T2|北海市/南宁市|lt|label",
      "T2|北海市/桂林市|lt|label",
      "T1|北海市|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季",
      "T2|南宁市/北海市|lt|value",
      "T2|桂林市/北海市|lt|value",
      "T2|北海市/南宁市|lt|label",
      "T2|北海市/桂林市|lt|label",
      "T1|北海市|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季",
      "T2|南宁市/北海市|lt|value",
      "T2|桂林市/北海市|lt|value",
      "T2|北海市/南宁市|lt|label",
      "T2|北海市/桂林市|lt|label",
      "T1|北海市|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季",
      "T2|南宁市/北海市|lt|value",
      "T2|桂林市/北海市|lt|value",
      "T2|北海市/南宁市|lt|label",
      "T2|北海市/桂林市|lt|label",
      "T1|北海市|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季",
      "T2|北海市/南宁市|lt|value",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市|low|value"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季",
      "T2|北海市/南宁市|lt|value",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市|low|value"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季",
      "T2|北海市/南宁市|lt|value",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市|low|value"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季",
      "T2|北海市/南宁市|lt|value",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市|low|value"
    ]
  },
  "extra_keys": [
    "T1|北海市|None|label|次高峰",
    "T2|北海市/南宁市|lt|label",
    "T2|北海市/桂林市|lt|label",
    "T2|南宁市/北海市|lt|value",
    "T2|桂林市/北海市|lt|value"
  ],
  "missing_keys": [
    "T2|北海市/南宁市|lt|value",
    "T2|北海市/桂林市|lt|value",
    "T2|北海市|low|value"
  ]
}
```

### r14_run1:B_26

```json
{
  "answer_id": "r14_run1:B_26",
  "qid": "B_26",
  "category": "B",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|南宁市|high|value"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|南宁市|high|value"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|北海市/南宁市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|北海市/南宁市|lt|value"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|南宁市/北海市|lt|label",
      "T2|南宁市|low|value"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|南宁市/北海市|lt|label",
      "T2|南宁市|low|value"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|南宁市/北海市|lt|label",
      "T2|南宁市/北海市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|南宁市/北海市|lt|label",
      "T2|南宁市/北海市|lt|value"
    ]
  },
  "extra_keys": [
    "T2|北海市/南宁市|lt|value"
  ],
  "missing_keys": [
    "T2|南宁市/北海市|lt|label",
    "T2|南宁市/北海市|lt|value"
  ]
}
```

### r14_run1:C_01

```json
{
  "answer_id": "r14_run1:C_01",
  "qid": "C_01",
  "category": "C",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T2|10|high|value",
      "T1|4|None|label|高峰期",
      "T1|10|None|label|高峰期",
      "T2|10|low|label",
      "T1|10|None|label|平季"
    ],
    "scorable_keys": [
      "T2|10|high|value",
      "T1|4|None|label|高峰期",
      "T1|10|None|label|高峰期",
      "T2|10|low|label",
      "T1|10|None|label|平季"
    ],
    "comparison_keys": [
      "T2|4/10|lt|value",
      "T1|4|None|label|高峰期",
      "T1|10|None|label|高峰期",
      "T2|10/4|lt|label",
      "T1|10|None|label|平季"
    ],
    "comparison_scorable_keys": [
      "T2|4/10|lt|value",
      "T1|4|None|label|高峰期",
      "T1|10|None|label|高峰期",
      "T2|10/4|lt|label",
      "T1|10|None|label|平季"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T2|4/10|lt|value",
      "T1|4|None|label|高峰期",
      "T1|10|None|label|高峰期"
    ],
    "scorable_keys": [
      "T2|4/10|lt|value",
      "T1|4|None|label|高峰期",
      "T1|10|None|label|高峰期"
    ],
    "comparison_keys": [
      "T2|4/10|lt|value",
      "T1|4|None|label|高峰期",
      "T1|10|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T2|4/10|lt|value",
      "T1|4|None|label|高峰期",
      "T1|10|None|label|高峰期"
    ]
  },
  "extra_keys": [
    "T1|10|None|label|平季",
    "T2|10/4|lt|label"
  ],
  "missing_keys": []
}
```

### r14_run1:C_03

```json
{
  "answer_id": "r14_run1:C_03",
  "qid": "C_03",
  "category": "C",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T2|11|high|value",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T2|3/11|lt|value",
      "T2|3|high|value"
    ],
    "scorable_keys": [
      "T2|11|high|value",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T2|3/11|lt|value",
      "T2|3|high|value"
    ],
    "comparison_keys": [
      "T2|3/11|lt|value",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T2|11/3|lt|value"
    ],
    "comparison_scorable_keys": [
      "T2|3/11|lt|value",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T2|11/3|lt|value"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T2|3/11|lt|value",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰"
    ],
    "scorable_keys": [
      "T2|3/11|lt|value",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰"
    ],
    "comparison_keys": [
      "T2|3/11|lt|value",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T2|3/11|lt|value",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰"
    ]
  },
  "extra_keys": [
    "T2|11/3|lt|value"
  ],
  "missing_keys": []
}
```

### r14_run1:C_04

```json
{
  "answer_id": "r14_run1:C_04",
  "qid": "C_04",
  "category": "C",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 2,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T4|6|low|label",
      "T4|9|low|label",
      "T4|11|low|label",
      "T1|6|None|label|高峰期",
      "T1|9|None|label|高峰期",
      "T1|11|None|label|高峰期",
      "T4|10|low|label",
      "T1|10|None|label|平季"
    ],
    "scorable_keys": [
      "T4|10|low|label",
      "T1|10|None|label|平季"
    ],
    "comparison_keys": [
      "T4|6|low|label",
      "T4|9|low|label",
      "T4|11|low|label",
      "T1|6|None|label|高峰期",
      "T1|9|None|label|高峰期",
      "T1|11|None|label|高峰期",
      "T4|10|low|label",
      "T1|10|None|label|平季"
    ],
    "comparison_scorable_keys": [
      "T4|10|low|label",
      "T1|10|None|label|平季"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|10|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|10|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|10|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|10|None|label|高峰期"
    ]
  },
  "extra_keys": [
    "T1|10|None|label|平季",
    "T1|11|None|label|高峰期",
    "T1|6|None|label|高峰期",
    "T1|9|None|label|高峰期",
    "T4|10|low|label",
    "T4|11|low|label",
    "T4|6|low|label",
    "T4|9|low|label"
  ],
  "missing_keys": [
    "T1|10|None|label|高峰期",
    "T1|4|None|label|高峰期",
    "T1|5|None|label|高峰期"
  ]
}
```

### r14_run1:C_07

```json
{
  "answer_id": "r14_run1:C_07",
  "qid": "C_07",
  "category": "C",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 2,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|9|None|label|平季",
      "T2|4/9|lt|label",
      "T2|9|low|label",
      "T1|4|None|label|平季"
    ],
    "scorable_keys": [
      "T1|9|None|label|平季"
    ],
    "comparison_keys": [
      "T1|9|None|label|平季",
      "T2|4/9|lt|label",
      "T2|9/4|lt|label",
      "T1|4|None|label|平季"
    ],
    "comparison_scorable_keys": [
      "T1|9|None|label|平季"
    ]
  },
  "gold": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|9|None|label|平季",
      "T2|9|low|label"
    ],
    "scorable_keys": [
      "T1|9|None|label|平季"
    ],
    "comparison_keys": [
      "T1|9|None|label|平季",
      "T2|9/4|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|9|None|label|平季"
    ]
  },
  "extra_keys": [
    "T1|4|None|label|平季",
    "T2|4/9|lt|label"
  ],
  "missing_keys": []
}
```

### r14_run1:C_09

```json
{
  "answer_id": "r14_run1:C_09",
  "qid": "C_09",
  "category": "C",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|6|None|label|平季",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|6|None|label|平季",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|6|None|label|平季",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|6|None|label|平季",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T4|6|low|label",
      "T1|6|None|label|平季",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T4|11|high|label"
    ],
    "scorable_keys": [
      "T4|6|low|label",
      "T1|6|None|label|平季",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T4|11|high|label"
    ],
    "comparison_keys": [
      "T4|6|low|label",
      "T1|6|None|label|平季",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T4|11|high|label"
    ],
    "comparison_scorable_keys": [
      "T4|6|low|label",
      "T1|6|None|label|平季",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T4|11|high|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T4|11|high|label",
    "T4|6|low|label"
  ]
}
```

### r14_run1:C_10

```json
{
  "answer_id": "r14_run1:C_10",
  "qid": "C_10",
  "category": "C",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|11|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|11|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|11|None|label|淡季"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|11|None|label|淡季"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|11|None|label|淡季",
      "T3|7/8|None|value",
      "T4|7|high|label",
      "T4|8|high|label",
      "T4|11|low|label"
    ],
    "scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|11|None|label|淡季",
      "T3|7/8|None|value",
      "T4|7|high|label",
      "T4|8|high|label",
      "T4|11|low|label"
    ],
    "comparison_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|11|None|label|淡季",
      "T3|7/8|None|value",
      "T4|7|high|label",
      "T4|8|high|label",
      "T4|11|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|11|None|label|淡季",
      "T3|7/8|None|value",
      "T4|7|high|label",
      "T4|8|high|label",
      "T4|11|low|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T3|7/8|None|value",
    "T4|11|low|label",
    "T4|7|high|label",
    "T4|8|high|label"
  ]
}
```

### r14_run1:C_14

```json
{
  "answer_id": "r14_run1:C_14",
  "qid": "C_14",
  "category": "C",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|3|None|label|平季",
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|3|None|label|平季",
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|3|None|label|平季",
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|3|None|label|平季",
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|3|None|label|平季",
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T4|3|low|label",
      "T4|4|high|label",
      "T4|5|high|label"
    ],
    "scorable_keys": [
      "T1|3|None|label|平季",
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T4|3|low|label",
      "T4|4|high|label",
      "T4|5|high|label"
    ],
    "comparison_keys": [
      "T1|3|None|label|平季",
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T4|3|low|label",
      "T4|4|high|label",
      "T4|5|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|3|None|label|平季",
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T4|3|low|label",
      "T4|4|high|label",
      "T4|5|high|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T4|3|low|label",
    "T4|4|high|label",
    "T4|5|high|label"
  ]
}
```

### r14_run1:C_16

```json
{
  "answer_id": "r14_run1:C_16",
  "qid": "C_16",
  "category": "C",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|2|None|label|淡季",
      "T1|7|None|label|次高峰",
      "T1|8|None|label|次高峰",
      "T4|2|low|label",
      "T2|2/8|lt|value",
      "T1|8|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|2|None|label|淡季",
      "T1|7|None|label|次高峰",
      "T1|8|None|label|次高峰",
      "T4|2|low|label",
      "T2|2/8|lt|value",
      "T1|8|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|2|None|label|淡季",
      "T1|7|None|label|次高峰",
      "T1|8|None|label|次高峰",
      "T4|2|low|label",
      "T2|2/8|lt|value",
      "T1|8|None|label|淡季"
    ],
    "comparison_scorable_keys": [
      "T1|2|None|label|淡季",
      "T1|7|None|label|次高峰",
      "T1|8|None|label|次高峰",
      "T4|2|low|label",
      "T2|2/8|lt|value",
      "T1|8|None|label|淡季"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|2|None|label|淡季",
      "T1|7|None|label|次高峰",
      "T1|8|None|label|次高峰",
      "T4|2|low|label",
      "T2|2/7|lt|value",
      "T2|2/8|lt|value",
      "T4|7|high|label",
      "T4|8|high|label"
    ],
    "scorable_keys": [
      "T1|2|None|label|淡季",
      "T1|7|None|label|次高峰",
      "T1|8|None|label|次高峰",
      "T4|2|low|label",
      "T2|2/7|lt|value",
      "T2|2/8|lt|value",
      "T4|7|high|label",
      "T4|8|high|label"
    ],
    "comparison_keys": [
      "T1|2|None|label|淡季",
      "T1|7|None|label|次高峰",
      "T1|8|None|label|次高峰",
      "T4|2|low|label",
      "T2|2/7|lt|value",
      "T2|2/8|lt|value",
      "T4|7|high|label",
      "T4|8|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|2|None|label|淡季",
      "T1|7|None|label|次高峰",
      "T1|8|None|label|次高峰",
      "T4|2|low|label",
      "T2|2/7|lt|value",
      "T2|2/8|lt|value",
      "T4|7|high|label",
      "T4|8|high|label"
    ]
  },
  "extra_keys": [
    "T1|8|None|label|淡季"
  ],
  "missing_keys": [
    "T2|2/7|lt|value",
    "T4|7|high|label",
    "T4|8|high|label"
  ]
}
```

### r14_run1:C_20

```json
{
  "answer_id": "r14_run1:C_20",
  "qid": "C_20",
  "category": "C",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|4|None|label|高峰期",
      "T1|11|None|label|平季",
      "T1|1|None|label|淡季",
      "T2|4/11|lt|value",
      "T4|1|low|label"
    ],
    "scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|11|None|label|平季",
      "T1|1|None|label|淡季",
      "T2|4/11|lt|value",
      "T4|1|low|label"
    ],
    "comparison_keys": [
      "T1|4|None|label|高峰期",
      "T1|11|None|label|平季",
      "T1|1|None|label|淡季",
      "T2|4/11|lt|value",
      "T4|1|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|11|None|label|平季",
      "T1|1|None|label|淡季",
      "T2|4/11|lt|value",
      "T4|1|low|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|4|None|label|高峰期",
      "T1|11|None|label|平季",
      "T1|1|None|label|淡季",
      "T4|4|high|label",
      "T4|11|low|label",
      "T4|1|low|label"
    ],
    "scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|11|None|label|平季",
      "T1|1|None|label|淡季",
      "T4|4|high|label",
      "T4|11|low|label",
      "T4|1|low|label"
    ],
    "comparison_keys": [
      "T1|4|None|label|高峰期",
      "T1|11|None|label|平季",
      "T1|1|None|label|淡季",
      "T4|4|high|label",
      "T4|11|low|label",
      "T4|1|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|11|None|label|平季",
      "T1|1|None|label|淡季",
      "T4|4|high|label",
      "T4|11|low|label",
      "T4|1|low|label"
    ]
  },
  "extra_keys": [
    "T2|4/11|lt|value"
  ],
  "missing_keys": [
    "T4|11|low|label",
    "T4|4|high|label"
  ]
}
```

### r14_run2:B_01

```json
{
  "answer_id": "r14_run2:B_01",
  "qid": "B_01",
  "category": "B",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### r14_run2:B_02

```json
{
  "answer_id": "r14_run2:B_02",
  "qid": "B_02",
  "category": "B",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 4,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T2|南宁市|high|value",
      "T2|桂林市|high|value",
      "T1|北海市|None|label|次高峰"
    ],
    "scorable_keys": [],
    "comparison_keys": [
      "T2|南宁市|high|value",
      "T2|桂林市|high|value",
      "T1|北海市|None|label|次高峰"
    ],
    "comparison_scorable_keys": []
  },
  "gold": {
    "status": "null_extract",
    "aligned": null,
    "aligned_clean": null,
    "keys": [],
    "scorable_keys": [],
    "comparison_keys": [],
    "comparison_scorable_keys": []
  },
  "extra_keys": [
    "T1|北海市|None|label|次高峰",
    "T2|南宁市|high|value",
    "T2|桂林市|high|value"
  ],
  "missing_keys": []
}
```

### r14_run2:B_09

```json
{
  "answer_id": "r14_run2:B_09",
  "qid": "B_09",
  "category": "B",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "null_extract",
    "aligned": null,
    "aligned_clean": null,
    "keys": [],
    "scorable_keys": [],
    "comparison_keys": [],
    "comparison_scorable_keys": []
  },
  "gold": {
    "status": "null_extract",
    "aligned": null,
    "aligned_clean": null,
    "keys": [],
    "scorable_keys": [],
    "comparison_keys": [],
    "comparison_scorable_keys": []
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### r14_run2:B_11

```json
{
  "answer_id": "r14_run2:B_11",
  "qid": "B_11",
  "category": "B",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T2|北海市|high|label",
      "T2|北海市|high|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T2|桂林市/北海市|lt|label",
      "T2|桂林市/北海市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ]
  },
  "extra_keys": [
    "T2|桂林市/北海市|lt|label",
    "T2|桂林市/北海市|lt|value"
  ],
  "missing_keys": []
}
```

### r14_run2:B_12

```json
{
  "answer_id": "r14_run2:B_12",
  "qid": "B_12",
  "category": "B",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "null_extract",
    "aligned": null,
    "aligned_clean": null,
    "keys": [],
    "scorable_keys": [],
    "comparison_keys": [],
    "comparison_scorable_keys": []
  },
  "gold": {
    "status": "null_extract",
    "aligned": null,
    "aligned_clean": null,
    "keys": [],
    "scorable_keys": [],
    "comparison_keys": [],
    "comparison_scorable_keys": []
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### r14_run2:B_14

```json
{
  "answer_id": "r14_run2:B_14",
  "qid": "B_14",
  "category": "B",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|平季",
      "T2|桂林市|high|value",
      "T2|南宁市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|平季",
      "T2|桂林市|high|value",
      "T2|南宁市|low|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|平季",
      "T2|南宁市/桂林市|lt|value",
      "T2|南宁市/桂林市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|平季",
      "T2|南宁市/桂林市|lt|value",
      "T2|南宁市/桂林市|lt|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|平季",
      "T2|南宁市|low|value",
      "T2|南宁市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|平季",
      "T2|南宁市|low|value",
      "T2|南宁市|low|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|平季",
      "T2|南宁市/桂林市|lt|value",
      "T2|南宁市/桂林市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|平季",
      "T2|南宁市/桂林市|lt|value",
      "T2|南宁市/桂林市|lt|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### r14_run2:B_16

```json
{
  "answer_id": "r14_run2:B_16",
  "qid": "B_16",
  "category": "B",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|南宁市|None|label|高峰期",
      "T1|桂林市|None|label|平季",
      "T2|桂林市|high|value"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|高峰期",
      "T1|桂林市|None|label|平季",
      "T2|桂林市|high|value"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|高峰期",
      "T1|桂林市|None|label|平季",
      "T2|南宁市/桂林市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|高峰期",
      "T1|桂林市|None|label|平季",
      "T2|南宁市/桂林市|lt|value"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|南宁市|None|label|高峰期",
      "T1|桂林市|None|label|平季",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|高峰期",
      "T1|桂林市|None|label|平季",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|高峰期",
      "T1|桂林市|None|label|平季",
      "T2|桂林市/南宁市|lt|value",
      "T2|桂林市/南宁市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|高峰期",
      "T1|桂林市|None|label|平季",
      "T2|桂林市/南宁市|lt|value",
      "T2|桂林市/南宁市|lt|label"
    ]
  },
  "extra_keys": [
    "T2|南宁市/桂林市|lt|value"
  ],
  "missing_keys": [
    "T2|桂林市/南宁市|lt|label",
    "T2|桂林市/南宁市|lt|value"
  ]
}
```

### r14_run2:B_19

```json
{
  "answer_id": "r14_run2:B_19",
  "qid": "B_19",
  "category": "B",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|平季",
      "T2|桂林市|low|label",
      "T2|南宁市|high|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|平季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|平季",
      "T2|桂林市/南宁市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|平季"
    ]
  },
  "gold": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|平季",
      "T2|桂林市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|平季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|平季",
      "T2|桂林市/南宁市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|平季"
    ]
  },
  "extra_keys": [
    "T1|南宁市|None|label|平季"
  ],
  "missing_keys": []
}
```

### r14_run2:B_20

```json
{
  "answer_id": "r14_run2:B_20",
  "qid": "B_20",
  "category": "B",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|南宁市|None|label|次高峰"
    ],
    "scorable_keys": [],
    "comparison_keys": [
      "T1|南宁市|None|label|次高峰"
    ],
    "comparison_scorable_keys": []
  },
  "gold": {
    "status": "null_extract",
    "aligned": null,
    "aligned_clean": null,
    "keys": [],
    "scorable_keys": [],
    "comparison_keys": [],
    "comparison_scorable_keys": []
  },
  "extra_keys": [
    "T1|南宁市|None|label|次高峰"
  ],
  "missing_keys": []
}
```

### r14_run2:B_21

```json
{
  "answer_id": "r14_run2:B_21",
  "qid": "B_21",
  "category": "B",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 2,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T2|桂林市|low|value",
      "T1|桂林市|None|label|淡季"
    ],
    "scorable_keys": [],
    "comparison_keys": [
      "T2|桂林市/南宁市|lt|value",
      "T1|桂林市|None|label|淡季"
    ],
    "comparison_scorable_keys": []
  },
  "gold": {
    "status": "null_extract",
    "aligned": null,
    "aligned_clean": null,
    "keys": [],
    "scorable_keys": [],
    "comparison_keys": [],
    "comparison_scorable_keys": []
  },
  "extra_keys": [
    "T1|桂林市|None|label|淡季",
    "T2|桂林市/南宁市|lt|value"
  ],
  "missing_keys": []
}
```

### r14_run2:B_24

```json
{
  "answer_id": "r14_run2:B_24",
  "qid": "B_24",
  "category": "B",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 3,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|平季",
      "T2|南宁市/桂林市|lt|label"
    ],
    "scorable_keys": [],
    "comparison_keys": [
      "T1|桂林市|None|label|平季",
      "T2|南宁市/桂林市|lt|label"
    ],
    "comparison_scorable_keys": []
  },
  "gold": {
    "status": "null_extract",
    "aligned": null,
    "aligned_clean": null,
    "keys": [],
    "scorable_keys": [],
    "comparison_keys": [],
    "comparison_scorable_keys": []
  },
  "extra_keys": [
    "T1|桂林市|None|label|平季",
    "T2|南宁市/桂林市|lt|label"
  ],
  "missing_keys": []
}
```

### r14_run2:B_25

```json
{
  "answer_id": "r14_run2:B_25",
  "qid": "B_25",
  "category": "B",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### r14_run2:B_26

```json
{
  "answer_id": "r14_run2:B_26",
  "qid": "B_26",
  "category": "B",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|南宁市|low|value"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|南宁市|low|value"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|南宁市/北海市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|南宁市/北海市|lt|value"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|北海市/南宁市|lt|value",
      "T2|南宁市|low|value"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|北海市/南宁市|lt|value",
      "T2|南宁市|low|value"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|北海市/南宁市|lt|value",
      "T2|南宁市/北海市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|北海市/南宁市|lt|value",
      "T2|南宁市/北海市|lt|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|北海市/南宁市|lt|value"
  ]
}
```

### r14_run2:C_01

```json
{
  "answer_id": "r14_run2:C_01",
  "qid": "C_01",
  "category": "C",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T2|10|high|value",
      "T1|4|None|label|高峰期",
      "T1|10|None|label|高峰期",
      "T1|10|None|label|平季"
    ],
    "scorable_keys": [
      "T2|10|high|value",
      "T1|4|None|label|高峰期",
      "T1|10|None|label|高峰期",
      "T1|10|None|label|平季"
    ],
    "comparison_keys": [
      "T2|4/10|lt|value",
      "T1|4|None|label|高峰期",
      "T1|10|None|label|高峰期",
      "T1|10|None|label|平季"
    ],
    "comparison_scorable_keys": [
      "T2|4/10|lt|value",
      "T1|4|None|label|高峰期",
      "T1|10|None|label|高峰期",
      "T1|10|None|label|平季"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T2|4/10|lt|value",
      "T1|4|None|label|高峰期",
      "T1|10|None|label|高峰期"
    ],
    "scorable_keys": [
      "T2|4/10|lt|value",
      "T1|4|None|label|高峰期",
      "T1|10|None|label|高峰期"
    ],
    "comparison_keys": [
      "T2|4/10|lt|value",
      "T1|4|None|label|高峰期",
      "T1|10|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T2|4/10|lt|value",
      "T1|4|None|label|高峰期",
      "T1|10|None|label|高峰期"
    ]
  },
  "extra_keys": [
    "T1|10|None|label|平季"
  ],
  "missing_keys": []
}
```

### r14_run2:C_03

```json
{
  "answer_id": "r14_run2:C_03",
  "qid": "C_03",
  "category": "C",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T2|3/11|lt|value",
      "T2|11|high|value",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰"
    ],
    "scorable_keys": [
      "T2|3/11|lt|value",
      "T2|11|high|value",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰"
    ],
    "comparison_keys": [
      "T2|3/11|lt|value",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T2|3/11|lt|value",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T2|3/11|lt|value",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰"
    ],
    "scorable_keys": [
      "T2|3/11|lt|value",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰"
    ],
    "comparison_keys": [
      "T2|3/11|lt|value",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T2|3/11|lt|value",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### r14_run2:C_04

```json
{
  "answer_id": "r14_run2:C_04",
  "qid": "C_04",
  "category": "C",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|10|None|label|高峰期",
      "T2|10/3|lt|value",
      "T2|10/6|lt|value",
      "T2|10/9|lt|value",
      "T2|10/11|lt|value",
      "T4|3|low|label",
      "T4|6|low|label",
      "T4|9|low|label",
      "T4|11|low|label",
      "T4|10|low|label"
    ],
    "scorable_keys": [
      "T1|10|None|label|高峰期",
      "T4|10|low|label"
    ],
    "comparison_keys": [
      "T1|10|None|label|高峰期",
      "T2|10/3|lt|value",
      "T2|10/6|lt|value",
      "T2|10/9|lt|value",
      "T2|10/11|lt|value",
      "T4|3|low|label",
      "T4|6|low|label",
      "T4|9|low|label",
      "T4|11|low|label",
      "T4|10|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|10|None|label|高峰期",
      "T4|10|low|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|10|None|label|高峰期",
      "T4|10|high|label"
    ],
    "scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|10|None|label|高峰期",
      "T4|10|high|label"
    ],
    "comparison_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|10|None|label|高峰期",
      "T4|10|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|10|None|label|高峰期",
      "T4|10|high|label"
    ]
  },
  "extra_keys": [
    "T2|10/11|lt|value",
    "T2|10/3|lt|value",
    "T2|10/6|lt|value",
    "T2|10/9|lt|value",
    "T4|10|low|label",
    "T4|11|low|label",
    "T4|3|low|label",
    "T4|6|low|label",
    "T4|9|low|label"
  ],
  "missing_keys": [
    "T1|4|None|label|高峰期",
    "T1|5|None|label|高峰期",
    "T4|10|high|label"
  ]
}
```

### r14_run2:C_07

```json
{
  "answer_id": "r14_run2:C_07",
  "qid": "C_07",
  "category": "C",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|9|None|label|平季",
      "T2|4/9|lt|label",
      "T2|9|low|label",
      "T1|4|None|label|平季"
    ],
    "scorable_keys": [
      "T1|9|None|label|平季"
    ],
    "comparison_keys": [
      "T1|9|None|label|平季",
      "T2|4/9|lt|label",
      "T2|9/4|lt|label",
      "T1|4|None|label|平季"
    ],
    "comparison_scorable_keys": [
      "T1|9|None|label|平季"
    ]
  },
  "gold": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|9|None|label|平季",
      "T2|9|low|label"
    ],
    "scorable_keys": [
      "T1|9|None|label|平季"
    ],
    "comparison_keys": [
      "T1|9|None|label|平季",
      "T2|9/4|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|9|None|label|平季"
    ]
  },
  "extra_keys": [
    "T1|4|None|label|平季",
    "T2|4/9|lt|label"
  ],
  "missing_keys": []
}
```

### r14_run2:C_09

```json
{
  "answer_id": "r14_run2:C_09",
  "qid": "C_09",
  "category": "C",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T1|6|None|label|平季",
      "T4|6|low|label"
    ],
    "scorable_keys": [
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T1|6|None|label|平季",
      "T4|6|low|label"
    ],
    "comparison_keys": [
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T1|6|None|label|平季",
      "T4|6|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T1|6|None|label|平季",
      "T4|6|low|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T1|6|None|label|平季",
      "T4|6|low|label",
      "T4|11|high|label"
    ],
    "scorable_keys": [
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T1|6|None|label|平季",
      "T4|6|low|label",
      "T4|11|high|label"
    ],
    "comparison_keys": [
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T1|6|None|label|平季",
      "T4|6|low|label",
      "T4|11|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T1|6|None|label|平季",
      "T4|6|low|label",
      "T4|11|high|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T4|11|high|label"
  ]
}
```

### r14_run2:C_10

```json
{
  "answer_id": "r14_run2:C_10",
  "qid": "C_10",
  "category": "C",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|11|None|label|淡季",
      "T4|11|low|label"
    ],
    "scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|11|None|label|淡季",
      "T4|11|low|label"
    ],
    "comparison_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|11|None|label|淡季",
      "T4|11|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|11|None|label|淡季",
      "T4|11|low|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|11|None|label|淡季",
      "T3|7/8|None|value",
      "T2|11/7|lt|value",
      "T2|11/8|lt|value",
      "T4|11|low|label",
      "T4|7|high|label",
      "T4|8|high|label",
      "T2|11/7|lt|label",
      "T2|11/8|lt|label"
    ],
    "scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|11|None|label|淡季",
      "T3|7/8|None|value",
      "T2|11/7|lt|value",
      "T2|11/8|lt|value",
      "T4|11|low|label",
      "T4|7|high|label",
      "T4|8|high|label",
      "T2|11/7|lt|label",
      "T2|11/8|lt|label"
    ],
    "comparison_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|11|None|label|淡季",
      "T3|7/8|None|value",
      "T2|11/7|lt|value",
      "T2|11/8|lt|value",
      "T4|11|low|label",
      "T4|7|high|label",
      "T4|8|high|label",
      "T2|11/7|lt|label",
      "T2|11/8|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|11|None|label|淡季",
      "T3|7/8|None|value",
      "T2|11/7|lt|value",
      "T2|11/8|lt|value",
      "T4|11|low|label",
      "T4|7|high|label",
      "T4|8|high|label",
      "T2|11/7|lt|label",
      "T2|11/8|lt|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|11/7|lt|label",
    "T2|11/7|lt|value",
    "T2|11/8|lt|label",
    "T2|11/8|lt|value",
    "T3|7/8|None|value",
    "T4|7|high|label",
    "T4|8|high|label"
  ]
}
```

### r14_run2:C_14

```json
{
  "answer_id": "r14_run2:C_14",
  "qid": "C_14",
  "category": "C",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|3|None|label|平季",
      "T4|3|high|label",
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|3|None|label|平季",
      "T4|3|high|label",
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|3|None|label|平季",
      "T4|3|high|label",
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|3|None|label|平季",
      "T4|3|high|label",
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|3|None|label|平季",
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T4|3|low|label"
    ],
    "scorable_keys": [
      "T1|3|None|label|平季",
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T4|3|low|label"
    ],
    "comparison_keys": [
      "T1|3|None|label|平季",
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T4|3|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|3|None|label|平季",
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T4|3|low|label"
    ]
  },
  "extra_keys": [
    "T4|3|high|label"
  ],
  "missing_keys": [
    "T4|3|low|label"
  ]
}
```

### r14_run2:C_16

```json
{
  "answer_id": "r14_run2:C_16",
  "qid": "C_16",
  "category": "C",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T4|2|low|label",
      "T1|2|None|label|淡季",
      "T1|7|None|label|次高峰"
    ],
    "scorable_keys": [
      "T4|2|low|label",
      "T1|2|None|label|淡季",
      "T1|7|None|label|次高峰"
    ],
    "comparison_keys": [
      "T4|2|low|label",
      "T1|2|None|label|淡季",
      "T1|7|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T4|2|low|label",
      "T1|2|None|label|淡季",
      "T1|7|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|2|None|label|淡季",
      "T1|7|None|label|次高峰",
      "T1|8|None|label|次高峰",
      "T4|2|low|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ],
    "scorable_keys": [
      "T1|2|None|label|淡季",
      "T1|7|None|label|次高峰",
      "T1|8|None|label|次高峰",
      "T4|2|low|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ],
    "comparison_keys": [
      "T1|2|None|label|淡季",
      "T1|7|None|label|次高峰",
      "T1|8|None|label|次高峰",
      "T4|2|low|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|2|None|label|淡季",
      "T1|7|None|label|次高峰",
      "T1|8|None|label|次高峰",
      "T4|2|low|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T1|8|None|label|次高峰",
    "T4|7|high|label",
    "T4|8|high|label"
  ]
}
```

### r14_run2:C_20

```json
{
  "answer_id": "r14_run2:C_20",
  "qid": "C_20",
  "category": "C",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|4|None|label|高峰期",
      "T1|11|None|label|平季",
      "T1|1|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|11|None|label|平季",
      "T1|1|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|4|None|label|高峰期",
      "T1|11|None|label|平季",
      "T1|1|None|label|淡季"
    ],
    "comparison_scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|11|None|label|平季",
      "T1|1|None|label|淡季"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|4|None|label|高峰期",
      "T1|11|None|label|平季",
      "T1|1|None|label|淡季",
      "T4|4|high|label",
      "T4|11|low|label",
      "T4|1|low|label"
    ],
    "scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|11|None|label|平季",
      "T1|1|None|label|淡季",
      "T4|4|high|label",
      "T4|11|low|label",
      "T4|1|low|label"
    ],
    "comparison_keys": [
      "T1|4|None|label|高峰期",
      "T1|11|None|label|平季",
      "T1|1|None|label|淡季",
      "T4|4|high|label",
      "T4|11|low|label",
      "T4|1|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|11|None|label|平季",
      "T1|1|None|label|淡季",
      "T4|4|high|label",
      "T4|11|low|label",
      "T4|1|low|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T4|11|low|label",
    "T4|1|low|label",
    "T4|4|high|label"
  ]
}
```

### r14_run3:B_01

```json
{
  "answer_id": "r14_run3:B_01",
  "qid": "B_01",
  "category": "B",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T2|北海市|high|value",
      "T2|桂林市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T2|桂林市/北海市|lt|value",
      "T2|桂林市/北海市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T2|桂林市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T2|桂林市/北海市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ]
  },
  "extra_keys": [
    "T2|桂林市/北海市|lt|value"
  ],
  "missing_keys": []
}
```

### r14_run3:B_02

```json
{
  "answer_id": "r14_run3:B_02",
  "qid": "B_02",
  "category": "B",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 4,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T2|南宁市|high|value"
    ],
    "scorable_keys": [],
    "comparison_keys": [
      "T2|南宁市|high|value"
    ],
    "comparison_scorable_keys": []
  },
  "gold": {
    "status": "null_extract",
    "aligned": null,
    "aligned_clean": null,
    "keys": [],
    "scorable_keys": [],
    "comparison_keys": [],
    "comparison_scorable_keys": []
  },
  "extra_keys": [
    "T2|南宁市|high|value"
  ],
  "missing_keys": []
}
```

### r14_run3:B_09

```json
{
  "answer_id": "r14_run3:B_09",
  "qid": "B_09",
  "category": "B",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "null_extract",
    "aligned": null,
    "aligned_clean": null,
    "keys": [],
    "scorable_keys": [],
    "comparison_keys": [],
    "comparison_scorable_keys": []
  },
  "gold": {
    "status": "null_extract",
    "aligned": null,
    "aligned_clean": null,
    "keys": [],
    "scorable_keys": [],
    "comparison_keys": [],
    "comparison_scorable_keys": []
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### r14_run3:B_11

```json
{
  "answer_id": "r14_run3:B_11",
  "qid": "B_11",
  "category": "B",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### r14_run3:B_12

```json
{
  "answer_id": "r14_run3:B_12",
  "qid": "B_12",
  "category": "B",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "null_extract",
    "aligned": null,
    "aligned_clean": null,
    "keys": [],
    "scorable_keys": [],
    "comparison_keys": [],
    "comparison_scorable_keys": []
  },
  "gold": {
    "status": "null_extract",
    "aligned": null,
    "aligned_clean": null,
    "keys": [],
    "scorable_keys": [],
    "comparison_keys": [],
    "comparison_scorable_keys": []
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### r14_run3:B_14

```json
{
  "answer_id": "r14_run3:B_14",
  "qid": "B_14",
  "category": "B",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|平季"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|平季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|平季"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|平季"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|平季",
      "T2|南宁市|low|label",
      "T2|南宁市|low|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|平季",
      "T2|南宁市|low|label",
      "T2|南宁市|low|value"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|平季",
      "T2|南宁市/桂林市|lt|label",
      "T2|南宁市/桂林市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|平季",
      "T2|南宁市/桂林市|lt|label",
      "T2|南宁市/桂林市|lt|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|南宁市/桂林市|lt|label",
    "T2|南宁市/桂林市|lt|value"
  ]
}
```

### r14_run3:B_16

```json
{
  "answer_id": "r14_run3:B_16",
  "qid": "B_16",
  "category": "B",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T2|桂林市|high|value",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|高峰期",
      "T2|南宁市|high|value"
    ],
    "scorable_keys": [
      "T2|桂林市|high|value",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|高峰期",
      "T2|南宁市|high|value"
    ],
    "comparison_keys": [
      "T2|南宁市/桂林市|lt|value",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|高峰期",
      "T2|桂林市/南宁市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T2|南宁市/桂林市|lt|value",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|高峰期",
      "T2|桂林市/南宁市|lt|value"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|高峰期",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|高峰期",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|高峰期",
      "T2|桂林市/南宁市|lt|value",
      "T2|桂林市/南宁市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|高峰期",
      "T2|桂林市/南宁市|lt|value",
      "T2|桂林市/南宁市|lt|label"
    ]
  },
  "extra_keys": [
    "T2|南宁市/桂林市|lt|value"
  ],
  "missing_keys": [
    "T2|桂林市/南宁市|lt|label"
  ]
}
```

### r14_run3:B_19

```json
{
  "answer_id": "r14_run3:B_19",
  "qid": "B_19",
  "category": "B",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|平季",
      "T2|桂林市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|平季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|平季",
      "T2|桂林市/南宁市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|平季"
    ]
  },
  "gold": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|平季",
      "T2|桂林市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|平季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|平季",
      "T2|桂林市/南宁市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|平季"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### r14_run3:B_20

```json
{
  "answer_id": "r14_run3:B_20",
  "qid": "B_20",
  "category": "B",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T2|桂林市/南宁市|lt|value",
      "T2|南宁市|high|value",
      "T1|南宁市|None|label|高峰期",
      "T1|南宁市|None|label|平季"
    ],
    "scorable_keys": [],
    "comparison_keys": [
      "T2|桂林市/南宁市|lt|value",
      "T1|南宁市|None|label|高峰期",
      "T1|南宁市|None|label|平季"
    ],
    "comparison_scorable_keys": []
  },
  "gold": {
    "status": "null_extract",
    "aligned": null,
    "aligned_clean": null,
    "keys": [],
    "scorable_keys": [],
    "comparison_keys": [],
    "comparison_scorable_keys": []
  },
  "extra_keys": [
    "T1|南宁市|None|label|平季",
    "T1|南宁市|None|label|高峰期",
    "T2|桂林市/南宁市|lt|value"
  ],
  "missing_keys": []
}
```

### r14_run3:B_21

```json
{
  "answer_id": "r14_run3:B_21",
  "qid": "B_21",
  "category": "B",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 2,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|淡季"
    ],
    "scorable_keys": [],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季"
    ],
    "comparison_scorable_keys": []
  },
  "gold": {
    "status": "null_extract",
    "aligned": null,
    "aligned_clean": null,
    "keys": [],
    "scorable_keys": [],
    "comparison_keys": [],
    "comparison_scorable_keys": []
  },
  "extra_keys": [
    "T1|桂林市|None|label|淡季"
  ],
  "missing_keys": []
}
```

### r14_run3:B_24

```json
{
  "answer_id": "r14_run3:B_24",
  "qid": "B_24",
  "category": "B",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 2,
  "extractor": {
    "status": "null_extract",
    "aligned": null,
    "aligned_clean": null,
    "keys": [],
    "scorable_keys": [],
    "comparison_keys": [],
    "comparison_scorable_keys": []
  },
  "gold": {
    "status": "null_extract",
    "aligned": null,
    "aligned_clean": null,
    "keys": [],
    "scorable_keys": [],
    "comparison_keys": [],
    "comparison_scorable_keys": []
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### r14_run3:B_25

```json
{
  "answer_id": "r14_run3:B_25",
  "qid": "B_25",
  "category": "B",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季",
      "T2|北海市|low|value"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季",
      "T2|北海市|low|value"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季",
      "T2|北海市|low|value"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季",
      "T2|北海市|low|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|北海市|low|value"
  ]
}
```

### r14_run3:B_26

```json
{
  "answer_id": "r14_run3:B_26",
  "qid": "B_26",
  "category": "B",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|南宁市|low|value"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|南宁市|low|value"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|南宁市/北海市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|南宁市/北海市|lt|value"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|南宁市/北海市|lt|value"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|南宁市/北海市|lt|value"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|南宁市/北海市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|南宁市/北海市|lt|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### r14_run3:C_01

```json
{
  "answer_id": "r14_run3:C_01",
  "qid": "C_01",
  "category": "C",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T2|10|high|value",
      "T1|4|None|label|高峰期",
      "T1|10|None|label|高峰期",
      "T2|4|low|value",
      "T1|10|None|label|平季"
    ],
    "scorable_keys": [
      "T2|10|high|value",
      "T1|4|None|label|高峰期",
      "T1|10|None|label|高峰期",
      "T2|4|low|value",
      "T1|10|None|label|平季"
    ],
    "comparison_keys": [
      "T2|4/10|lt|value",
      "T1|4|None|label|高峰期",
      "T1|10|None|label|高峰期",
      "T1|10|None|label|平季"
    ],
    "comparison_scorable_keys": [
      "T2|4/10|lt|value",
      "T1|4|None|label|高峰期",
      "T1|10|None|label|高峰期",
      "T1|10|None|label|平季"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T2|4/10|lt|value",
      "T1|4|None|label|高峰期",
      "T1|10|None|label|高峰期"
    ],
    "scorable_keys": [
      "T2|4/10|lt|value",
      "T1|4|None|label|高峰期",
      "T1|10|None|label|高峰期"
    ],
    "comparison_keys": [
      "T2|4/10|lt|value",
      "T1|4|None|label|高峰期",
      "T1|10|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T2|4/10|lt|value",
      "T1|4|None|label|高峰期",
      "T1|10|None|label|高峰期"
    ]
  },
  "extra_keys": [
    "T1|10|None|label|平季"
  ],
  "missing_keys": []
}
```

### r14_run3:C_03

```json
{
  "answer_id": "r14_run3:C_03",
  "qid": "C_03",
  "category": "C",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T2|11|high|value",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T2|3/11|lt|value",
      "T2|3|high|value"
    ],
    "scorable_keys": [
      "T2|11|high|value",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T2|3/11|lt|value",
      "T2|3|high|value"
    ],
    "comparison_keys": [
      "T2|3/11|lt|value",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T2|11/3|lt|value"
    ],
    "comparison_scorable_keys": [
      "T2|3/11|lt|value",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T2|11/3|lt|value"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T2|3/11|lt|value",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰"
    ],
    "scorable_keys": [
      "T2|3/11|lt|value",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰"
    ],
    "comparison_keys": [
      "T2|3/11|lt|value",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T2|3/11|lt|value",
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰"
    ]
  },
  "extra_keys": [
    "T2|11/3|lt|value"
  ],
  "missing_keys": []
}
```

### r14_run3:C_04

```json
{
  "answer_id": "r14_run3:C_04",
  "qid": "C_04",
  "category": "C",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 2,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T4|10|low|label"
    ],
    "scorable_keys": [
      "T4|10|low|label"
    ],
    "comparison_keys": [
      "T4|10|low|label"
    ],
    "comparison_scorable_keys": [
      "T4|10|low|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T4|4|high|label",
      "T4|5|high|label",
      "T4|10|high|label"
    ],
    "scorable_keys": [
      "T4|4|high|label",
      "T4|5|high|label",
      "T4|10|high|label"
    ],
    "comparison_keys": [
      "T4|4|high|label",
      "T4|5|high|label",
      "T4|10|high|label"
    ],
    "comparison_scorable_keys": [
      "T4|4|high|label",
      "T4|5|high|label",
      "T4|10|high|label"
    ]
  },
  "extra_keys": [
    "T4|10|low|label"
  ],
  "missing_keys": [
    "T4|10|high|label",
    "T4|4|high|label",
    "T4|5|high|label"
  ]
}
```

### r14_run3:C_07

```json
{
  "answer_id": "r14_run3:C_07",
  "qid": "C_07",
  "category": "C",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 3,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|9|None|label|平季",
      "T2|4/9|lt|label",
      "T2|9|low|label",
      "T1|4|None|label|平季"
    ],
    "scorable_keys": [
      "T1|9|None|label|平季"
    ],
    "comparison_keys": [
      "T1|9|None|label|平季",
      "T2|4/9|lt|label",
      "T2|9/4|lt|label",
      "T1|4|None|label|平季"
    ],
    "comparison_scorable_keys": [
      "T1|9|None|label|平季"
    ]
  },
  "gold": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|9|None|label|平季",
      "T2|9|low|label"
    ],
    "scorable_keys": [
      "T1|9|None|label|平季"
    ],
    "comparison_keys": [
      "T1|9|None|label|平季",
      "T2|9/4|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|9|None|label|平季"
    ]
  },
  "extra_keys": [
    "T1|4|None|label|平季",
    "T2|4/9|lt|label"
  ],
  "missing_keys": []
}
```

### r14_run3:C_09

```json
{
  "answer_id": "r14_run3:C_09",
  "qid": "C_09",
  "category": "C",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T1|6|None|label|平季",
      "T4|11|high|label"
    ],
    "scorable_keys": [
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T1|6|None|label|平季",
      "T4|11|high|label"
    ],
    "comparison_keys": [
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T1|6|None|label|平季",
      "T4|11|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T1|6|None|label|平季",
      "T4|11|high|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T1|6|None|label|平季",
      "T4|11|high|label",
      "T4|6|low|label"
    ],
    "scorable_keys": [
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T1|6|None|label|平季",
      "T4|11|high|label",
      "T4|6|low|label"
    ],
    "comparison_keys": [
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T1|6|None|label|平季",
      "T4|11|high|label",
      "T4|6|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|11|None|label|高峰期",
      "T1|3|None|label|次高峰",
      "T1|6|None|label|平季",
      "T4|11|high|label",
      "T4|6|low|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T4|6|low|label"
  ]
}
```

### r14_run3:C_10

```json
{
  "answer_id": "r14_run3:C_10",
  "qid": "C_10",
  "category": "C",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|11|None|label|淡季",
      "T4|11|low|label"
    ],
    "scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|11|None|label|淡季",
      "T4|11|low|label"
    ],
    "comparison_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|11|None|label|淡季",
      "T4|11|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|11|None|label|淡季",
      "T4|11|low|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|11|None|label|淡季",
      "T3|7/8|None|value",
      "T4|11|low|label",
      "T2|11/7|lt|value",
      "T2|11/8|lt|value",
      "T2|11/7|lt|label",
      "T2|11/8|lt|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ],
    "scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|11|None|label|淡季",
      "T3|7/8|None|value",
      "T4|11|low|label",
      "T2|11/7|lt|value",
      "T2|11/8|lt|value",
      "T2|11/7|lt|label",
      "T2|11/8|lt|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ],
    "comparison_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|11|None|label|淡季",
      "T3|7/8|None|value",
      "T4|11|low|label",
      "T2|11/7|lt|value",
      "T2|11/8|lt|value",
      "T2|11/7|lt|label",
      "T2|11/8|lt|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|11|None|label|淡季",
      "T3|7/8|None|value",
      "T4|11|low|label",
      "T2|11/7|lt|value",
      "T2|11/8|lt|value",
      "T2|11/7|lt|label",
      "T2|11/8|lt|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|11/7|lt|label",
    "T2|11/7|lt|value",
    "T2|11/8|lt|label",
    "T2|11/8|lt|value",
    "T3|7/8|None|value",
    "T4|7|high|label",
    "T4|8|high|label"
  ]
}
```

### r14_run3:C_14

```json
{
  "answer_id": "r14_run3:C_14",
  "qid": "C_14",
  "category": "C",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|3|None|label|平季",
      "T4|3|high|label",
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|3|None|label|平季",
      "T4|3|high|label",
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|3|None|label|平季",
      "T4|3|high|label",
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|3|None|label|平季",
      "T4|3|high|label",
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|3|None|label|平季",
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T4|3|low|label",
      "T4|5|high|label"
    ],
    "scorable_keys": [
      "T1|3|None|label|平季",
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T4|3|low|label",
      "T4|5|high|label"
    ],
    "comparison_keys": [
      "T1|3|None|label|平季",
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T4|3|low|label",
      "T4|5|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|3|None|label|平季",
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T4|3|low|label",
      "T4|5|high|label"
    ]
  },
  "extra_keys": [
    "T4|3|high|label"
  ],
  "missing_keys": [
    "T4|3|low|label",
    "T4|5|high|label"
  ]
}
```

### r14_run3:C_16

```json
{
  "answer_id": "r14_run3:C_16",
  "qid": "C_16",
  "category": "C",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 2,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T4|2|low|label",
      "T1|2|None|label|淡季",
      "T1|7|None|label|次高峰",
      "T2|2/7|lt|value",
      "T4|7|high|label"
    ],
    "scorable_keys": [
      "T4|2|low|label",
      "T1|2|None|label|淡季",
      "T1|7|None|label|次高峰",
      "T2|2/7|lt|value",
      "T4|7|high|label"
    ],
    "comparison_keys": [
      "T4|2|low|label",
      "T1|2|None|label|淡季",
      "T1|7|None|label|次高峰",
      "T2|2/7|lt|value",
      "T4|7|high|label"
    ],
    "comparison_scorable_keys": [
      "T4|2|low|label",
      "T1|2|None|label|淡季",
      "T1|7|None|label|次高峰",
      "T2|2/7|lt|value",
      "T4|7|high|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|2|None|label|淡季",
      "T1|7|None|label|次高峰",
      "T1|8|None|label|次高峰",
      "T4|2|low|label",
      "T4|7|high|label",
      "T4|8|high|label",
      "T2|2/7|lt|value",
      "T2|2/8|lt|value"
    ],
    "scorable_keys": [
      "T1|2|None|label|淡季",
      "T1|7|None|label|次高峰",
      "T1|8|None|label|次高峰",
      "T4|2|low|label",
      "T4|7|high|label",
      "T4|8|high|label",
      "T2|2/7|lt|value",
      "T2|2/8|lt|value"
    ],
    "comparison_keys": [
      "T1|2|None|label|淡季",
      "T1|7|None|label|次高峰",
      "T1|8|None|label|次高峰",
      "T4|2|low|label",
      "T4|7|high|label",
      "T4|8|high|label",
      "T2|2/7|lt|value",
      "T2|2/8|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|2|None|label|淡季",
      "T1|7|None|label|次高峰",
      "T1|8|None|label|次高峰",
      "T4|2|low|label",
      "T4|7|high|label",
      "T4|8|high|label",
      "T2|2/7|lt|value",
      "T2|2/8|lt|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T1|8|None|label|次高峰",
    "T2|2/8|lt|value",
    "T4|8|high|label"
  ]
}
```

### r14_run3:C_20

```json
{
  "answer_id": "r14_run3:C_20",
  "qid": "C_20",
  "category": "C",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|4|None|label|高峰期",
      "T1|11|None|label|平季",
      "T1|1|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|11|None|label|平季",
      "T1|1|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|4|None|label|高峰期",
      "T1|11|None|label|平季",
      "T1|1|None|label|淡季"
    ],
    "comparison_scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|11|None|label|平季",
      "T1|1|None|label|淡季"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|11|None|label|平季",
      "T1|1|None|label|淡季",
      "T4|4|high|label",
      "T4|11|low|label",
      "T4|1|low|label"
    ],
    "scorable_keys": [
      "T1|11|None|label|平季",
      "T1|1|None|label|淡季",
      "T4|4|high|label",
      "T4|11|low|label",
      "T4|1|low|label"
    ],
    "comparison_keys": [
      "T1|11|None|label|平季",
      "T1|1|None|label|淡季",
      "T4|4|high|label",
      "T4|11|low|label",
      "T4|1|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|11|None|label|平季",
      "T1|1|None|label|淡季",
      "T4|4|high|label",
      "T4|11|low|label",
      "T4|1|low|label"
    ]
  },
  "extra_keys": [
    "T1|4|None|label|高峰期"
  ],
  "missing_keys": [
    "T4|11|low|label",
    "T4|1|low|label",
    "T4|4|high|label"
  ]
}
```

