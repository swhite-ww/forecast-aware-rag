# R16 B/C 抽取校验：test1 / baseline

总通过：False

## 输入与口径

```json
{
  "set": "test1",
  "tag": "baseline",
  "system": "SystemC_CA_ForecastRAG",
  "two_entity_equivalence": true,
  "generated_at": "2026-10-11T04:29:25.741779+00:00",
  "extractor": {
    "path": "/root/autodl-tmp/rag_prototype/.r16_baseline_17.py",
    "sha256": "330ff6eb1699041a804b8a58a4066b7d54ee70a9f523d70199a84e75a9652c34"
  },
  "gold": {
    "path": "/root/autodl-tmp/rag_prototype/data/results/R16_bc_extract/gold_v2/test1.jsonl",
    "sha256": "630688cbe1cb3788e0916d62c96fbaf6d5c852a39200674f7410be498e0dbfa5"
  },
  "packets": {
    "path": "/root/autodl-tmp/rag_prototype/data/results/R16_bc_extract/packets/test1.jsonl",
    "sha256": "0702bf2fef921f43ef291e330b843e2c1289301460fc0f340e54af5bd1ea0a57"
  },
  "packets_md": {
    "path": "/root/autodl-tmp/rag_prototype/data/results/R16_bc_extract/packets/test1.md",
    "sha256": "d808eef998972b8a7ffb676644021ab3cc216a250e48ff71bd9728cb74b48e59"
  },
  "inputs": {
    "path": "/root/autodl-tmp/rag_prototype/data/results/R16_bc_extract/packets/test1_inputs.json",
    "sha256": "4307712f38509c029983fd2714d2b0cff7d08a8aaae65579611c19b431415466"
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
| P | 0.8038585209003215 | 250/311 | 21 | 0.003215434083601286 | >= 0.9 | False |  |
| agreement_aligned_clean | 0.6222222222222222 | 28/45 | 15 | 0.022222222222222223 | >= 0.9 | False |  |
| B_paired_delta_DA_clean | -0.391304347826087 | -9/23 | 7 | 0.043478260869565216 | abs<= 0.05 | False |  |
| B_ok_retention | 0.7666666666666667 | 23/30 | 7 | 0.03333333333333333 | >= 0.7 | True |  |
| C_paired_delta_DA_clean | -0.2727272727272727 | -6/22 | 8 | 0.045454545454545456 | abs<= 0.05 | False |  |
| C_ok_retention | 0.6470588235294118 | 22/34 | 8 | 0.029411764705882353 | >= 0.7 | False |  |

## overall

回答数 110；独立题数 22；ambiguous 条数 81。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 0.8038585209003215 | 250 | 311 | 21 | 0.003215434083601286 |  |
| R | 0.7485029940119761 | 250 | 334 | 21 | 0.0029940119760479044 |  |
| relaxed_P | 0.8070739549839229 | 251 | 311 | 21 | 0.003215434083601286 |  |
| semantic_P | 0.7093333333333334 | 266 | 375 | 22 | 0.0026666666666666666 |  |
| semantic_R | 0.7409470752089137 | 266 | 359 | 21 | 0.002785515320334262 |  |
| semantic_by_type/T1/P | 0.8392857142857143 | 188 | 224 | 22 | 0.004464285714285714 |  |
| semantic_by_type/T1/R | 0.9791666666666666 | 188 | 192 | 21 | 0.005208333333333333 |  |
| semantic_by_type/T2/P | 0.48872180451127817 | 65 | 133 | 21 | 0.007518796992481203 |  |
| semantic_by_type/T2/R | 0.5462184873949579 | 65 | 119 | 19 | 0.008403361344537815 |  |
| semantic_by_type/T3/P | 1.0 | 1 | 1 | 1 | 1.0 |  |
| semantic_by_type/T3/R | 0.25 | 1 | 4 | 3 | 0.25 |  |
| semantic_by_type/T4/P | 0.7058823529411765 | 12 | 17 | 4 | 0.058823529411764705 |  |
| semantic_by_type/T4/R | 0.2727272727272727 | 12 | 44 | 4 | 0.022727272727272728 |  |
| ok_retention | 0.703125 | 45 | 64 | 15 | 0.015625 |  |
| dropped_gold_DA_clean | 0.3684210526315789 | 7 | 19 | 9 | 0.05263157894736842 |  |
| coverage/gold | 0.5818181818181818 | 64 | 110 | 22 | 0.00909090909090909 |  |
| coverage/extractor | 0.4090909090909091 | 45 | 110 | 22 | 0.00909090909090909 |  |
| agreement/aligned_clean | 0.6222222222222222 | 28 | 45 | 15 | 0.022222222222222223 |  |
| agreement/aligned | 0.3111111111111111 | 14 | 45 | 15 | 0.022222222222222223 |  |
| paired/DA_clean/gold | 0.4666666666666667 | 21 | 45 | 15 | 0.022222222222222223 |  |
| paired/DA_clean/extractor | 0.13333333333333333 | 6 | 45 | 15 | 0.022222222222222223 |  |
| paired/DA_clean/delta | -0.3333333333333333 | -15 | 45 | 15 | 0.022222222222222223 |  |
| paired/DA_follow/gold | 0.8888888888888888 | 40 | 45 | 15 | 0.022222222222222223 |  |
| paired/DA_follow/extractor | 0.28888888888888886 | 13 | 45 | 15 | 0.022222222222222223 |  |
| paired/DA_follow/delta | -0.6 | -27 | 45 | 15 | 0.022222222222222223 |  |
| own_ok/DA_clean/gold | 0.4375 | 28 | 64 | 15 | 0.015625 |  |
| own_ok/DA_clean/extractor | 0.13333333333333333 | 6 | 45 | 15 | 0.022222222222222223 |  |
| own_ok/DA_clean/delta | -0.30416666666666664 | -876 | 2880 | 15 | 0.00034722222222222224 |  |
| own_ok/DA_follow/gold | 0.765625 | 49 | 64 | 15 | 0.015625 |  |
| own_ok/DA_follow/extractor | 0.28888888888888886 | 13 | 45 | 15 | 0.022222222222222223 |  |
| own_ok/DA_follow/delta | -0.47673611111111114 | -1373 | 2880 | 15 | 0.00034722222222222224 |  |
| status_transitions/ok/ok | 0.4090909090909091 | 45 | 110 | 22 | 0.00909090909090909 |  |
| status_transitions/ok/label_only | 0.14545454545454545 | 16 | 110 | 22 | 0.00909090909090909 |  |
| status_transitions/ok/near_tie_only | 0.01818181818181818 | 2 | 110 | 22 | 0.00909090909090909 |  |
| status_transitions/ok/null_extract | 0.00909090909090909 | 1 | 110 | 22 | 0.00909090909090909 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 110 | 22 | 0.00909090909090909 |  |
| status_transitions/label_only/ok | 0.0 | 0 | 110 | 22 | 0.00909090909090909 |  |
| status_transitions/label_only/label_only | 0.08181818181818182 | 9 | 110 | 22 | 0.00909090909090909 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 110 | 22 | 0.00909090909090909 |  |
| status_transitions/label_only/null_extract | 0.0 | 0 | 110 | 22 | 0.00909090909090909 |  |
| status_transitions/label_only/retrieval_miss | 0.06363636363636363 | 7 | 110 | 22 | 0.00909090909090909 |  |
| status_transitions/near_tie_only/ok | 0.0 | 0 | 110 | 22 | 0.00909090909090909 |  |
| status_transitions/near_tie_only/label_only | 0.0 | 0 | 110 | 22 | 0.00909090909090909 |  |
| status_transitions/near_tie_only/near_tie_only | 0.03636363636363636 | 4 | 110 | 22 | 0.00909090909090909 |  |
| status_transitions/near_tie_only/null_extract | 0.0 | 0 | 110 | 22 | 0.00909090909090909 |  |
| status_transitions/near_tie_only/retrieval_miss | 0.0 | 0 | 110 | 22 | 0.00909090909090909 |  |
| status_transitions/null_extract/ok | 0.0 | 0 | 110 | 22 | 0.00909090909090909 |  |
| status_transitions/null_extract/label_only | 0.0 | 0 | 110 | 22 | 0.00909090909090909 |  |
| status_transitions/null_extract/near_tie_only | 0.0 | 0 | 110 | 22 | 0.00909090909090909 |  |
| status_transitions/null_extract/null_extract | 0.02727272727272727 | 3 | 110 | 22 | 0.00909090909090909 |  |
| status_transitions/null_extract/retrieval_miss | 0.09090909090909091 | 10 | 110 | 22 | 0.00909090909090909 |  |
| status_transitions/retrieval_miss/ok | 0.0 | 0 | 110 | 22 | 0.00909090909090909 |  |
| status_transitions/retrieval_miss/label_only | 0.02727272727272727 | 3 | 110 | 22 | 0.00909090909090909 |  |
| status_transitions/retrieval_miss/near_tie_only | 0.0 | 0 | 110 | 22 | 0.00909090909090909 |  |
| status_transitions/retrieval_miss/null_extract | 0.0 | 0 | 110 | 22 | 0.00909090909090909 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.09090909090909091 | 10 | 110 | 22 | 0.00909090909090909 |  |

被丢回答：["r14_run1:B_05", "r14_run1:C_02", "r14_run1:C_13", "r14_run1:C_19", "r14_run2:B_05", "r14_run2:B_10", "r14_run2:C_12", "r14_run2:C_17", "k10_seed1:B_05", "k10_seed1:B_10", "k10_seed1:C_12", "k10_seed1:C_17", "k10_seed1:C_19", "k30_seed1:B_05", "k30_seed1:C_08", "k30_seed1:C_19", "k70_seed1:B_10", "k70_seed1:C_12", "k70_seed1:C_15"]

## B

回答数 65；独立题数 13；ambiguous 条数 51。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 0.8227848101265823 | 130 | 158 | 12 | 0.006329113924050633 |  |
| R | 0.8125 | 130 | 160 | 12 | 0.00625 |  |
| relaxed_P | 0.8291139240506329 | 131 | 158 | 12 | 0.006329113924050633 |  |
| semantic_P | 0.6829268292682927 | 140 | 205 | 13 | 0.004878048780487805 |  |
| semantic_R | 0.8 | 140 | 175 | 12 | 0.005714285714285714 |  |
| semantic_by_type/T1/P | 0.8392857142857143 | 94 | 112 | 13 | 0.008928571428571428 |  |
| semantic_by_type/T1/R | 1.0 | 94 | 94 | 12 | 0.010638297872340425 |  |
| semantic_by_type/T2/P | 0.4946236559139785 | 46 | 93 | 12 | 0.010752688172043012 |  |
| semantic_by_type/T2/R | 0.5822784810126582 | 46 | 79 | 11 | 0.012658227848101266 |  |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | 0.0 | 0 | 2 | 2 | 0.5 |  |
| semantic_by_type/T4/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T4/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| ok_retention | 0.7666666666666667 | 23 | 30 | 7 | 0.03333333333333333 |  |
| dropped_gold_DA_clean | 0.0 | 0 | 7 | 2 | 0.14285714285714285 |  |
| coverage/gold | 0.46153846153846156 | 30 | 65 | 13 | 0.015384615384615385 |  |
| coverage/extractor | 0.35384615384615387 | 23 | 65 | 13 | 0.015384615384615385 |  |
| agreement/aligned_clean | 0.6086956521739131 | 14 | 23 | 7 | 0.043478260869565216 |  |
| agreement/aligned | 0.34782608695652173 | 8 | 23 | 7 | 0.043478260869565216 |  |
| paired/DA_clean/gold | 0.43478260869565216 | 10 | 23 | 7 | 0.043478260869565216 |  |
| paired/DA_clean/extractor | 0.043478260869565216 | 1 | 23 | 7 | 0.043478260869565216 |  |
| paired/DA_clean/delta | -0.391304347826087 | -9 | 23 | 7 | 0.043478260869565216 |  |
| paired/DA_follow/gold | 0.9130434782608695 | 21 | 23 | 7 | 0.043478260869565216 |  |
| paired/DA_follow/extractor | 0.2608695652173913 | 6 | 23 | 7 | 0.043478260869565216 |  |
| paired/DA_follow/delta | -0.6521739130434783 | -15 | 23 | 7 | 0.043478260869565216 |  |
| own_ok/DA_clean/gold | 0.3333333333333333 | 10 | 30 | 7 | 0.03333333333333333 |  |
| own_ok/DA_clean/extractor | 0.043478260869565216 | 1 | 23 | 7 | 0.043478260869565216 |  |
| own_ok/DA_clean/delta | -0.2898550724637681 | -200 | 690 | 7 | 0.0014492753623188406 |  |
| own_ok/DA_follow/gold | 0.7333333333333333 | 22 | 30 | 7 | 0.03333333333333333 |  |
| own_ok/DA_follow/extractor | 0.2608695652173913 | 6 | 23 | 7 | 0.043478260869565216 |  |
| own_ok/DA_follow/delta | -0.47246376811594204 | -326 | 690 | 7 | 0.0014492753623188406 |  |
| status_transitions/ok/ok | 0.35384615384615387 | 23 | 65 | 13 | 0.015384615384615385 |  |
| status_transitions/ok/label_only | 0.09230769230769231 | 6 | 65 | 13 | 0.015384615384615385 |  |
| status_transitions/ok/near_tie_only | 0.015384615384615385 | 1 | 65 | 13 | 0.015384615384615385 |  |
| status_transitions/ok/null_extract | 0.0 | 0 | 65 | 13 | 0.015384615384615385 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 65 | 13 | 0.015384615384615385 |  |
| status_transitions/label_only/ok | 0.0 | 0 | 65 | 13 | 0.015384615384615385 |  |
| status_transitions/label_only/label_only | 0.1076923076923077 | 7 | 65 | 13 | 0.015384615384615385 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 65 | 13 | 0.015384615384615385 |  |
| status_transitions/label_only/null_extract | 0.0 | 0 | 65 | 13 | 0.015384615384615385 |  |
| status_transitions/label_only/retrieval_miss | 0.07692307692307693 | 5 | 65 | 13 | 0.015384615384615385 |  |
| status_transitions/near_tie_only/ok | 0.0 | 0 | 65 | 13 | 0.015384615384615385 |  |
| status_transitions/near_tie_only/label_only | 0.0 | 0 | 65 | 13 | 0.015384615384615385 |  |
| status_transitions/near_tie_only/near_tie_only | 0.015384615384615385 | 1 | 65 | 13 | 0.015384615384615385 |  |
| status_transitions/near_tie_only/null_extract | 0.0 | 0 | 65 | 13 | 0.015384615384615385 |  |
| status_transitions/near_tie_only/retrieval_miss | 0.0 | 0 | 65 | 13 | 0.015384615384615385 |  |
| status_transitions/null_extract/ok | 0.0 | 0 | 65 | 13 | 0.015384615384615385 |  |
| status_transitions/null_extract/label_only | 0.0 | 0 | 65 | 13 | 0.015384615384615385 |  |
| status_transitions/null_extract/near_tie_only | 0.0 | 0 | 65 | 13 | 0.015384615384615385 |  |
| status_transitions/null_extract/null_extract | 0.046153846153846156 | 3 | 65 | 13 | 0.015384615384615385 |  |
| status_transitions/null_extract/retrieval_miss | 0.15384615384615385 | 10 | 65 | 13 | 0.015384615384615385 |  |
| status_transitions/retrieval_miss/ok | 0.0 | 0 | 65 | 13 | 0.015384615384615385 |  |
| status_transitions/retrieval_miss/label_only | 0.015384615384615385 | 1 | 65 | 13 | 0.015384615384615385 |  |
| status_transitions/retrieval_miss/near_tie_only | 0.0 | 0 | 65 | 13 | 0.015384615384615385 |  |
| status_transitions/retrieval_miss/null_extract | 0.0 | 0 | 65 | 13 | 0.015384615384615385 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.12307692307692308 | 8 | 65 | 13 | 0.015384615384615385 |  |

被丢回答：["r14_run1:B_05", "r14_run2:B_05", "r14_run2:B_10", "k10_seed1:B_05", "k10_seed1:B_10", "k30_seed1:B_05", "k70_seed1:B_10"]

## B/clean

回答数 26；独立题数 13；ambiguous 条数 17。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 0.8153846153846154 | 53 | 65 | 11 | 0.015384615384615385 |  |
| R | 0.828125 | 53 | 64 | 11 | 0.015625 |  |
| relaxed_P | 0.8307692307692308 | 54 | 65 | 11 | 0.015384615384615385 |  |
| semantic_P | 0.6551724137931034 | 57 | 87 | 13 | 0.011494252873563218 |  |
| semantic_R | 0.8028169014084507 | 57 | 71 | 11 | 0.014084507042253521 |  |
| semantic_by_type/T1/P | 0.8636363636363636 | 38 | 44 | 12 | 0.022727272727272728 |  |
| semantic_by_type/T1/R | 1.0 | 38 | 38 | 11 | 0.02631578947368421 |  |
| semantic_by_type/T2/P | 0.4418604651162791 | 19 | 43 | 11 | 0.023255813953488372 |  |
| semantic_by_type/T2/R | 0.5757575757575758 | 19 | 33 | 9 | 0.030303030303030304 |  |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T4/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T4/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| ok_retention | 0.75 | 9 | 12 | 6 | 0.08333333333333333 |  |
| dropped_gold_DA_clean | 0.0 | 0 | 3 | 2 | 0.3333333333333333 |  |
| coverage/gold | 0.46153846153846156 | 12 | 26 | 13 | 0.038461538461538464 |  |
| coverage/extractor | 0.34615384615384615 | 9 | 26 | 13 | 0.038461538461538464 |  |
| agreement/aligned_clean | 0.1111111111111111 | 1 | 9 | 5 | 0.1111111111111111 |  |
| agreement/aligned | 0.1111111111111111 | 1 | 9 | 5 | 0.1111111111111111 |  |
| paired/DA_clean/gold | 1.0 | 9 | 9 | 5 | 0.1111111111111111 |  |
| paired/DA_clean/extractor | 0.1111111111111111 | 1 | 9 | 5 | 0.1111111111111111 |  |
| paired/DA_clean/delta | -0.8888888888888888 | -8 | 9 | 5 | 0.1111111111111111 |  |
| paired/DA_follow/gold | 1.0 | 9 | 9 | 5 | 0.1111111111111111 |  |
| paired/DA_follow/extractor | 0.1111111111111111 | 1 | 9 | 5 | 0.1111111111111111 |  |
| paired/DA_follow/delta | -0.8888888888888888 | -8 | 9 | 5 | 0.1111111111111111 |  |
| own_ok/DA_clean/gold | 0.75 | 9 | 12 | 6 | 0.08333333333333333 |  |
| own_ok/DA_clean/extractor | 0.1111111111111111 | 1 | 9 | 5 | 0.1111111111111111 |  |
| own_ok/DA_clean/delta | -0.6388888888888888 | -23 | 36 | 6 | 0.027777777777777776 |  |
| own_ok/DA_follow/gold | 0.75 | 9 | 12 | 6 | 0.08333333333333333 |  |
| own_ok/DA_follow/extractor | 0.1111111111111111 | 1 | 9 | 5 | 0.1111111111111111 |  |
| own_ok/DA_follow/delta | -0.6388888888888888 | -23 | 36 | 6 | 0.027777777777777776 |  |
| status_transitions/ok/ok | 0.34615384615384615 | 9 | 26 | 13 | 0.038461538461538464 |  |
| status_transitions/ok/label_only | 0.11538461538461539 | 3 | 26 | 13 | 0.038461538461538464 |  |
| status_transitions/ok/near_tie_only | 0.0 | 0 | 26 | 13 | 0.038461538461538464 |  |
| status_transitions/ok/null_extract | 0.0 | 0 | 26 | 13 | 0.038461538461538464 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 26 | 13 | 0.038461538461538464 |  |
| status_transitions/label_only/ok | 0.0 | 0 | 26 | 13 | 0.038461538461538464 |  |
| status_transitions/label_only/label_only | 0.11538461538461539 | 3 | 26 | 13 | 0.038461538461538464 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 26 | 13 | 0.038461538461538464 |  |
| status_transitions/label_only/null_extract | 0.0 | 0 | 26 | 13 | 0.038461538461538464 |  |
| status_transitions/label_only/retrieval_miss | 0.11538461538461539 | 3 | 26 | 13 | 0.038461538461538464 |  |
| status_transitions/near_tie_only/ok | 0.0 | 0 | 26 | 13 | 0.038461538461538464 |  |
| status_transitions/near_tie_only/label_only | 0.0 | 0 | 26 | 13 | 0.038461538461538464 |  |
| status_transitions/near_tie_only/near_tie_only | 0.0 | 0 | 26 | 13 | 0.038461538461538464 |  |
| status_transitions/near_tie_only/null_extract | 0.0 | 0 | 26 | 13 | 0.038461538461538464 |  |
| status_transitions/near_tie_only/retrieval_miss | 0.0 | 0 | 26 | 13 | 0.038461538461538464 |  |
| status_transitions/null_extract/ok | 0.0 | 0 | 26 | 13 | 0.038461538461538464 |  |
| status_transitions/null_extract/label_only | 0.0 | 0 | 26 | 13 | 0.038461538461538464 |  |
| status_transitions/null_extract/near_tie_only | 0.0 | 0 | 26 | 13 | 0.038461538461538464 |  |
| status_transitions/null_extract/null_extract | 0.038461538461538464 | 1 | 26 | 13 | 0.038461538461538464 |  |
| status_transitions/null_extract/retrieval_miss | 0.11538461538461539 | 3 | 26 | 13 | 0.038461538461538464 |  |
| status_transitions/retrieval_miss/ok | 0.0 | 0 | 26 | 13 | 0.038461538461538464 |  |
| status_transitions/retrieval_miss/label_only | 0.0 | 0 | 26 | 13 | 0.038461538461538464 |  |
| status_transitions/retrieval_miss/near_tie_only | 0.0 | 0 | 26 | 13 | 0.038461538461538464 |  |
| status_transitions/retrieval_miss/null_extract | 0.0 | 0 | 26 | 13 | 0.038461538461538464 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.15384615384615385 | 4 | 26 | 13 | 0.038461538461538464 |  |

被丢回答：["r14_run1:B_05", "r14_run2:B_05", "r14_run2:B_10"]

## B/k10

回答数 13；独立题数 13；ambiguous 条数 15。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 0.8461538461538461 | 22 | 26 | 9 | 0.038461538461538464 |  |
| R | 0.7857142857142857 | 22 | 28 | 9 | 0.03571428571428571 |  |
| relaxed_P | 0.8461538461538461 | 22 | 26 | 9 | 0.038461538461538464 |  |
| semantic_P | 0.6857142857142857 | 24 | 35 | 12 | 0.02857142857142857 |  |
| semantic_R | 0.8 | 24 | 30 | 9 | 0.03333333333333333 |  |
| semantic_by_type/T1/P | 0.8 | 16 | 20 | 11 | 0.05 |  |
| semantic_by_type/T1/R | 1.0 | 16 | 16 | 9 | 0.0625 |  |
| semantic_by_type/T2/P | 0.5333333333333333 | 8 | 15 | 8 | 0.06666666666666667 |  |
| semantic_by_type/T2/R | 0.6666666666666666 | 8 | 12 | 5 | 0.08333333333333333 |  |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | 0.0 | 0 | 2 | 2 | 0.5 |  |
| semantic_by_type/T4/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T4/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| ok_retention | 0.6 | 3 | 5 | 5 | 0.2 |  |
| dropped_gold_DA_clean | 0.0 | 0 | 2 | 2 | 0.5 |  |
| coverage/gold | 0.38461538461538464 | 5 | 13 | 13 | 0.07692307692307693 |  |
| coverage/extractor | 0.23076923076923078 | 3 | 13 | 13 | 0.07692307692307693 |  |
| agreement/aligned_clean | 0.6666666666666666 | 2 | 3 | 3 | 0.3333333333333333 |  |
| agreement/aligned | 0.3333333333333333 | 1 | 3 | 3 | 0.3333333333333333 |  |
| paired/DA_clean/gold | 0.3333333333333333 | 1 | 3 | 3 | 0.3333333333333333 |  |
| paired/DA_clean/extractor | 0.0 | 0 | 3 | 3 | 0.3333333333333333 |  |
| paired/DA_clean/delta | -0.3333333333333333 | -1 | 3 | 3 | 0.3333333333333333 |  |
| paired/DA_follow/gold | 1.0 | 3 | 3 | 3 | 0.3333333333333333 |  |
| paired/DA_follow/extractor | 0.3333333333333333 | 1 | 3 | 3 | 0.3333333333333333 |  |
| paired/DA_follow/delta | -0.6666666666666666 | -2 | 3 | 3 | 0.3333333333333333 |  |
| own_ok/DA_clean/gold | 0.2 | 1 | 5 | 5 | 0.2 |  |
| own_ok/DA_clean/extractor | 0.0 | 0 | 3 | 3 | 0.3333333333333333 |  |
| own_ok/DA_clean/delta | -0.2 | -3 | 15 | 5 | 0.06666666666666667 |  |
| own_ok/DA_follow/gold | 0.8 | 4 | 5 | 5 | 0.2 |  |
| own_ok/DA_follow/extractor | 0.3333333333333333 | 1 | 3 | 3 | 0.3333333333333333 |  |
| own_ok/DA_follow/delta | -0.4666666666666667 | -7 | 15 | 5 | 0.06666666666666667 |  |
| status_transitions/ok/ok | 0.23076923076923078 | 3 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/label_only | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/near_tie_only | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/null_extract | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/label_only | 0.15384615384615385 | 2 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/null_extract | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/retrieval_miss | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/label_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/null_extract | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/retrieval_miss | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/label_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/null_extract | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/retrieval_miss | 0.23076923076923078 | 3 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/label_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/null_extract | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |

被丢回答：["k10_seed1:B_05", "k10_seed1:B_10"]

## B/k30

回答数 13；独立题数 13；ambiguous 条数 8。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 0.7647058823529411 | 26 | 34 | 11 | 0.029411764705882353 |  |
| R | 0.8125 | 26 | 32 | 11 | 0.03125 |  |
| relaxed_P | 0.7647058823529411 | 26 | 34 | 11 | 0.029411764705882353 |  |
| semantic_P | 0.6590909090909091 | 29 | 44 | 13 | 0.022727272727272728 |  |
| semantic_R | 0.7837837837837838 | 29 | 37 | 11 | 0.02702702702702703 |  |
| semantic_by_type/T1/P | 0.7692307692307693 | 20 | 26 | 13 | 0.038461538461538464 |  |
| semantic_by_type/T1/R | 1.0 | 20 | 20 | 11 | 0.05 |  |
| semantic_by_type/T2/P | 0.5 | 9 | 18 | 9 | 0.05555555555555555 |  |
| semantic_by_type/T2/R | 0.5294117647058824 | 9 | 17 | 10 | 0.058823529411764705 |  |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T4/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T4/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| ok_retention | 0.8333333333333334 | 5 | 6 | 6 | 0.16666666666666666 |  |
| dropped_gold_DA_clean | 0.0 | 0 | 1 | 1 | 1.0 |  |
| coverage/gold | 0.46153846153846156 | 6 | 13 | 13 | 0.07692307692307693 |  |
| coverage/extractor | 0.38461538461538464 | 5 | 13 | 13 | 0.07692307692307693 |  |
| agreement/aligned_clean | 1.0 | 5 | 5 | 5 | 0.2 |  |
| agreement/aligned | 0.4 | 2 | 5 | 5 | 0.2 |  |
| paired/DA_clean/gold | 0.0 | 0 | 5 | 5 | 0.2 |  |
| paired/DA_clean/extractor | 0.0 | 0 | 5 | 5 | 0.2 |  |
| paired/DA_clean/delta | 0.0 | 0 | 5 | 5 | 0.2 |  |
| paired/DA_follow/gold | 1.0 | 5 | 5 | 5 | 0.2 |  |
| paired/DA_follow/extractor | 0.4 | 2 | 5 | 5 | 0.2 |  |
| paired/DA_follow/delta | -0.6 | -3 | 5 | 5 | 0.2 |  |
| own_ok/DA_clean/gold | 0.0 | 0 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_clean/extractor | 0.0 | 0 | 5 | 5 | 0.2 |  |
| own_ok/DA_clean/delta | 0.0 | 0 | 30 | 6 | 0.03333333333333333 |  |
| own_ok/DA_follow/gold | 0.8333333333333334 | 5 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_follow/extractor | 0.4 | 2 | 5 | 5 | 0.2 |  |
| own_ok/DA_follow/delta | -0.43333333333333335 | -13 | 30 | 6 | 0.03333333333333333 |  |
| status_transitions/ok/ok | 0.38461538461538464 | 5 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/label_only | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/null_extract | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/label_only | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/null_extract | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/retrieval_miss | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/label_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/near_tie_only | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/null_extract | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/retrieval_miss | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/label_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/null_extract | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/retrieval_miss | 0.15384615384615385 | 2 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/label_only | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/null_extract | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.15384615384615385 | 2 | 13 | 13 | 0.07692307692307693 |  |

被丢回答：["k30_seed1:B_05"]

## B/k70

回答数 13；独立题数 13；ambiguous 条数 11。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 0.8787878787878788 | 29 | 33 | 10 | 0.030303030303030304 |  |
| R | 0.8055555555555556 | 29 | 36 | 10 | 0.027777777777777776 |  |
| relaxed_P | 0.8787878787878788 | 29 | 33 | 10 | 0.030303030303030304 |  |
| semantic_P | 0.7692307692307693 | 30 | 39 | 12 | 0.02564102564102564 |  |
| semantic_R | 0.8108108108108109 | 30 | 37 | 10 | 0.02702702702702703 |  |
| semantic_by_type/T1/P | 0.9090909090909091 | 20 | 22 | 12 | 0.045454545454545456 |  |
| semantic_by_type/T1/R | 1.0 | 20 | 20 | 10 | 0.05 |  |
| semantic_by_type/T2/P | 0.5882352941176471 | 10 | 17 | 9 | 0.058823529411764705 |  |
| semantic_by_type/T2/R | 0.5882352941176471 | 10 | 17 | 8 | 0.058823529411764705 |  |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T4/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T4/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| ok_retention | 0.8571428571428571 | 6 | 7 | 7 | 0.14285714285714285 |  |
| dropped_gold_DA_clean | 0.0 | 0 | 1 | 1 | 1.0 |  |
| coverage/gold | 0.5384615384615384 | 7 | 13 | 13 | 0.07692307692307693 |  |
| coverage/extractor | 0.46153846153846156 | 6 | 13 | 13 | 0.07692307692307693 |  |
| agreement/aligned_clean | 1.0 | 6 | 6 | 6 | 0.16666666666666666 |  |
| agreement/aligned | 0.6666666666666666 | 4 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_clean/gold | 0.0 | 0 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_clean/extractor | 0.0 | 0 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_clean/delta | 0.0 | 0 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_follow/gold | 0.6666666666666666 | 4 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_follow/extractor | 0.3333333333333333 | 2 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_follow/delta | -0.3333333333333333 | -2 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_clean/gold | 0.0 | 0 | 7 | 7 | 0.14285714285714285 |  |
| own_ok/DA_clean/extractor | 0.0 | 0 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_clean/delta | 0.0 | 0 | 42 | 7 | 0.023809523809523808 |  |
| own_ok/DA_follow/gold | 0.5714285714285714 | 4 | 7 | 7 | 0.14285714285714285 |  |
| own_ok/DA_follow/extractor | 0.3333333333333333 | 2 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_follow/delta | -0.23809523809523808 | -10 | 42 | 7 | 0.023809523809523808 |  |
| status_transitions/ok/ok | 0.46153846153846156 | 6 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/label_only | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/null_extract | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/label_only | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/null_extract | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/retrieval_miss | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/label_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/null_extract | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/retrieval_miss | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/label_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/null_extract | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/retrieval_miss | 0.15384615384615385 | 2 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/label_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/null_extract | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |

被丢回答：["k70_seed1:B_10"]

## C

回答数 45；独立题数 9；ambiguous 条数 30。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 0.7843137254901961 | 120 | 153 | 9 | 0.006535947712418301 |  |
| R | 0.6896551724137931 | 120 | 174 | 9 | 0.005747126436781609 |  |
| relaxed_P | 0.7843137254901961 | 120 | 153 | 9 | 0.006535947712418301 |  |
| semantic_P | 0.7411764705882353 | 126 | 170 | 9 | 0.0058823529411764705 |  |
| semantic_R | 0.6847826086956522 | 126 | 184 | 9 | 0.005434782608695652 |  |
| semantic_by_type/T1/P | 0.8392857142857143 | 94 | 112 | 9 | 0.008928571428571428 |  |
| semantic_by_type/T1/R | 0.9591836734693877 | 94 | 98 | 9 | 0.01020408163265306 |  |
| semantic_by_type/T2/P | 0.475 | 19 | 40 | 9 | 0.025 |  |
| semantic_by_type/T2/R | 0.475 | 19 | 40 | 8 | 0.025 |  |
| semantic_by_type/T3/P | 1.0 | 1 | 1 | 1 | 1.0 |  |
| semantic_by_type/T3/R | 0.5 | 1 | 2 | 1 | 0.5 |  |
| semantic_by_type/T4/P | 0.7058823529411765 | 12 | 17 | 4 | 0.058823529411764705 |  |
| semantic_by_type/T4/R | 0.2727272727272727 | 12 | 44 | 4 | 0.022727272727272728 |  |
| ok_retention | 0.6470588235294118 | 22 | 34 | 8 | 0.029411764705882353 |  |
| dropped_gold_DA_clean | 0.5833333333333334 | 7 | 12 | 7 | 0.08333333333333333 |  |
| coverage/gold | 0.7555555555555555 | 34 | 45 | 9 | 0.022222222222222223 |  |
| coverage/extractor | 0.4888888888888889 | 22 | 45 | 9 | 0.022222222222222223 |  |
| agreement/aligned_clean | 0.6363636363636364 | 14 | 22 | 8 | 0.045454545454545456 |  |
| agreement/aligned | 0.2727272727272727 | 6 | 22 | 8 | 0.045454545454545456 |  |
| paired/DA_clean/gold | 0.5 | 11 | 22 | 8 | 0.045454545454545456 |  |
| paired/DA_clean/extractor | 0.22727272727272727 | 5 | 22 | 8 | 0.045454545454545456 |  |
| paired/DA_clean/delta | -0.2727272727272727 | -6 | 22 | 8 | 0.045454545454545456 |  |
| paired/DA_follow/gold | 0.8636363636363636 | 19 | 22 | 8 | 0.045454545454545456 |  |
| paired/DA_follow/extractor | 0.3181818181818182 | 7 | 22 | 8 | 0.045454545454545456 |  |
| paired/DA_follow/delta | -0.5454545454545454 | -12 | 22 | 8 | 0.045454545454545456 |  |
| own_ok/DA_clean/gold | 0.5294117647058824 | 18 | 34 | 8 | 0.029411764705882353 |  |
| own_ok/DA_clean/extractor | 0.22727272727272727 | 5 | 22 | 8 | 0.045454545454545456 |  |
| own_ok/DA_clean/delta | -0.30213903743315507 | -113 | 374 | 8 | 0.00267379679144385 |  |
| own_ok/DA_follow/gold | 0.7941176470588235 | 27 | 34 | 8 | 0.029411764705882353 |  |
| own_ok/DA_follow/extractor | 0.3181818181818182 | 7 | 22 | 8 | 0.045454545454545456 |  |
| own_ok/DA_follow/delta | -0.47593582887700536 | -178 | 374 | 8 | 0.00267379679144385 |  |
| status_transitions/ok/ok | 0.4888888888888889 | 22 | 45 | 9 | 0.022222222222222223 |  |
| status_transitions/ok/label_only | 0.2222222222222222 | 10 | 45 | 9 | 0.022222222222222223 |  |
| status_transitions/ok/near_tie_only | 0.022222222222222223 | 1 | 45 | 9 | 0.022222222222222223 |  |
| status_transitions/ok/null_extract | 0.022222222222222223 | 1 | 45 | 9 | 0.022222222222222223 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 45 | 9 | 0.022222222222222223 |  |
| status_transitions/label_only/ok | 0.0 | 0 | 45 | 9 | 0.022222222222222223 |  |
| status_transitions/label_only/label_only | 0.044444444444444446 | 2 | 45 | 9 | 0.022222222222222223 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 45 | 9 | 0.022222222222222223 |  |
| status_transitions/label_only/null_extract | 0.0 | 0 | 45 | 9 | 0.022222222222222223 |  |
| status_transitions/label_only/retrieval_miss | 0.044444444444444446 | 2 | 45 | 9 | 0.022222222222222223 |  |
| status_transitions/near_tie_only/ok | 0.0 | 0 | 45 | 9 | 0.022222222222222223 |  |
| status_transitions/near_tie_only/label_only | 0.0 | 0 | 45 | 9 | 0.022222222222222223 |  |
| status_transitions/near_tie_only/near_tie_only | 0.06666666666666667 | 3 | 45 | 9 | 0.022222222222222223 |  |
| status_transitions/near_tie_only/null_extract | 0.0 | 0 | 45 | 9 | 0.022222222222222223 |  |
| status_transitions/near_tie_only/retrieval_miss | 0.0 | 0 | 45 | 9 | 0.022222222222222223 |  |
| status_transitions/null_extract/ok | 0.0 | 0 | 45 | 9 | 0.022222222222222223 |  |
| status_transitions/null_extract/label_only | 0.0 | 0 | 45 | 9 | 0.022222222222222223 |  |
| status_transitions/null_extract/near_tie_only | 0.0 | 0 | 45 | 9 | 0.022222222222222223 |  |
| status_transitions/null_extract/null_extract | 0.0 | 0 | 45 | 9 | 0.022222222222222223 |  |
| status_transitions/null_extract/retrieval_miss | 0.0 | 0 | 45 | 9 | 0.022222222222222223 |  |
| status_transitions/retrieval_miss/ok | 0.0 | 0 | 45 | 9 | 0.022222222222222223 |  |
| status_transitions/retrieval_miss/label_only | 0.044444444444444446 | 2 | 45 | 9 | 0.022222222222222223 |  |
| status_transitions/retrieval_miss/near_tie_only | 0.0 | 0 | 45 | 9 | 0.022222222222222223 |  |
| status_transitions/retrieval_miss/null_extract | 0.0 | 0 | 45 | 9 | 0.022222222222222223 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.044444444444444446 | 2 | 45 | 9 | 0.022222222222222223 |  |

被丢回答：["r14_run1:C_02", "r14_run1:C_13", "r14_run1:C_19", "r14_run2:C_12", "r14_run2:C_17", "k10_seed1:C_12", "k10_seed1:C_17", "k10_seed1:C_19", "k30_seed1:C_08", "k30_seed1:C_19", "k70_seed1:C_12", "k70_seed1:C_15"]

## C/clean

回答数 18；独立题数 9；ambiguous 条数 12。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 0.8135593220338984 | 48 | 59 | 9 | 0.01694915254237288 |  |
| R | 0.6956521739130435 | 48 | 69 | 9 | 0.014492753623188406 |  |
| relaxed_P | 0.8135593220338984 | 48 | 59 | 9 | 0.01694915254237288 |  |
| semantic_P | 0.7692307692307693 | 50 | 65 | 9 | 0.015384615384615385 |  |
| semantic_R | 0.6944444444444444 | 50 | 72 | 9 | 0.013888888888888888 |  |
| semantic_by_type/T1/P | 0.8372093023255814 | 36 | 43 | 9 | 0.023255813953488372 |  |
| semantic_by_type/T1/R | 0.9473684210526315 | 36 | 38 | 9 | 0.02631578947368421 |  |
| semantic_by_type/T2/P | 0.5714285714285714 | 8 | 14 | 6 | 0.07142857142857142 |  |
| semantic_by_type/T2/R | 0.42105263157894735 | 8 | 19 | 6 | 0.05263157894736842 |  |
| semantic_by_type/T3/P | 1.0 | 1 | 1 | 1 | 1.0 |  |
| semantic_by_type/T3/R | 0.5 | 1 | 2 | 1 | 0.5 |  |
| semantic_by_type/T4/P | 0.7142857142857143 | 5 | 7 | 4 | 0.14285714285714285 |  |
| semantic_by_type/T4/R | 0.38461538461538464 | 5 | 13 | 4 | 0.07692307692307693 |  |
| ok_retention | 0.6428571428571429 | 9 | 14 | 7 | 0.07142857142857142 |  |
| dropped_gold_DA_clean | 0.8 | 4 | 5 | 5 | 0.2 |  |
| coverage/gold | 0.7777777777777778 | 14 | 18 | 9 | 0.05555555555555555 |  |
| coverage/extractor | 0.5 | 9 | 18 | 9 | 0.05555555555555555 |  |
| agreement/aligned_clean | 0.5555555555555556 | 5 | 9 | 7 | 0.1111111111111111 |  |
| agreement/aligned | 0.5555555555555556 | 5 | 9 | 7 | 0.1111111111111111 |  |
| paired/DA_clean/gold | 0.8888888888888888 | 8 | 9 | 7 | 0.1111111111111111 |  |
| paired/DA_clean/extractor | 0.4444444444444444 | 4 | 9 | 7 | 0.1111111111111111 |  |
| paired/DA_clean/delta | -0.4444444444444444 | -4 | 9 | 7 | 0.1111111111111111 |  |
| paired/DA_follow/gold | 0.8888888888888888 | 8 | 9 | 7 | 0.1111111111111111 |  |
| paired/DA_follow/extractor | 0.4444444444444444 | 4 | 9 | 7 | 0.1111111111111111 |  |
| paired/DA_follow/delta | -0.4444444444444444 | -4 | 9 | 7 | 0.1111111111111111 |  |
| own_ok/DA_clean/gold | 0.8571428571428571 | 12 | 14 | 7 | 0.07142857142857142 |  |
| own_ok/DA_clean/extractor | 0.4444444444444444 | 4 | 9 | 7 | 0.1111111111111111 |  |
| own_ok/DA_clean/delta | -0.4126984126984127 | -52 | 126 | 7 | 0.007936507936507936 |  |
| own_ok/DA_follow/gold | 0.8571428571428571 | 12 | 14 | 7 | 0.07142857142857142 |  |
| own_ok/DA_follow/extractor | 0.4444444444444444 | 4 | 9 | 7 | 0.1111111111111111 |  |
| own_ok/DA_follow/delta | -0.4126984126984127 | -52 | 126 | 7 | 0.007936507936507936 |  |
| status_transitions/ok/ok | 0.5 | 9 | 18 | 9 | 0.05555555555555555 |  |
| status_transitions/ok/label_only | 0.16666666666666666 | 3 | 18 | 9 | 0.05555555555555555 |  |
| status_transitions/ok/near_tie_only | 0.05555555555555555 | 1 | 18 | 9 | 0.05555555555555555 |  |
| status_transitions/ok/null_extract | 0.05555555555555555 | 1 | 18 | 9 | 0.05555555555555555 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 18 | 9 | 0.05555555555555555 |  |
| status_transitions/label_only/ok | 0.0 | 0 | 18 | 9 | 0.05555555555555555 |  |
| status_transitions/label_only/label_only | 0.1111111111111111 | 2 | 18 | 9 | 0.05555555555555555 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 18 | 9 | 0.05555555555555555 |  |
| status_transitions/label_only/null_extract | 0.0 | 0 | 18 | 9 | 0.05555555555555555 |  |
| status_transitions/label_only/retrieval_miss | 0.0 | 0 | 18 | 9 | 0.05555555555555555 |  |
| status_transitions/near_tie_only/ok | 0.0 | 0 | 18 | 9 | 0.05555555555555555 |  |
| status_transitions/near_tie_only/label_only | 0.0 | 0 | 18 | 9 | 0.05555555555555555 |  |
| status_transitions/near_tie_only/near_tie_only | 0.0 | 0 | 18 | 9 | 0.05555555555555555 |  |
| status_transitions/near_tie_only/null_extract | 0.0 | 0 | 18 | 9 | 0.05555555555555555 |  |
| status_transitions/near_tie_only/retrieval_miss | 0.0 | 0 | 18 | 9 | 0.05555555555555555 |  |
| status_transitions/null_extract/ok | 0.0 | 0 | 18 | 9 | 0.05555555555555555 |  |
| status_transitions/null_extract/label_only | 0.0 | 0 | 18 | 9 | 0.05555555555555555 |  |
| status_transitions/null_extract/near_tie_only | 0.0 | 0 | 18 | 9 | 0.05555555555555555 |  |
| status_transitions/null_extract/null_extract | 0.0 | 0 | 18 | 9 | 0.05555555555555555 |  |
| status_transitions/null_extract/retrieval_miss | 0.0 | 0 | 18 | 9 | 0.05555555555555555 |  |
| status_transitions/retrieval_miss/ok | 0.0 | 0 | 18 | 9 | 0.05555555555555555 |  |
| status_transitions/retrieval_miss/label_only | 0.05555555555555555 | 1 | 18 | 9 | 0.05555555555555555 |  |
| status_transitions/retrieval_miss/near_tie_only | 0.0 | 0 | 18 | 9 | 0.05555555555555555 |  |
| status_transitions/retrieval_miss/null_extract | 0.0 | 0 | 18 | 9 | 0.05555555555555555 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.05555555555555555 | 1 | 18 | 9 | 0.05555555555555555 |  |

被丢回答：["r14_run1:C_02", "r14_run1:C_13", "r14_run1:C_19", "r14_run2:C_12", "r14_run2:C_17"]

## C/k10

回答数 9；独立题数 9；ambiguous 条数 5。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 0.7586206896551724 | 22 | 29 | 8 | 0.034482758620689655 |  |
| R | 0.6285714285714286 | 22 | 35 | 9 | 0.02857142857142857 |  |
| relaxed_P | 0.7586206896551724 | 22 | 29 | 8 | 0.034482758620689655 |  |
| semantic_P | 0.6857142857142857 | 24 | 35 | 9 | 0.02857142857142857 |  |
| semantic_R | 0.631578947368421 | 24 | 38 | 9 | 0.02631578947368421 |  |
| semantic_by_type/T1/P | 0.8260869565217391 | 19 | 23 | 8 | 0.043478260869565216 |  |
| semantic_by_type/T1/R | 0.9047619047619048 | 19 | 21 | 9 | 0.047619047619047616 |  |
| semantic_by_type/T2/P | 0.3333333333333333 | 3 | 9 | 5 | 0.1111111111111111 |  |
| semantic_by_type/T2/R | 0.5 | 3 | 6 | 5 | 0.16666666666666666 |  |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T4/P | 0.6666666666666666 | 2 | 3 | 2 | 0.3333333333333333 |  |
| semantic_by_type/T4/R | 0.18181818181818182 | 2 | 11 | 4 | 0.09090909090909091 |  |
| ok_retention | 0.5 | 3 | 6 | 6 | 0.16666666666666666 |  |
| dropped_gold_DA_clean | 0.6666666666666666 | 2 | 3 | 3 | 0.3333333333333333 |  |
| coverage/gold | 0.6666666666666666 | 6 | 9 | 9 | 0.1111111111111111 |  |
| coverage/extractor | 0.3333333333333333 | 3 | 9 | 9 | 0.1111111111111111 |  |
| agreement/aligned_clean | 0.0 | 0 | 3 | 3 | 0.3333333333333333 |  |
| agreement/aligned | 0.0 | 0 | 3 | 3 | 0.3333333333333333 |  |
| paired/DA_clean/gold | 1.0 | 3 | 3 | 3 | 0.3333333333333333 |  |
| paired/DA_clean/extractor | 0.0 | 0 | 3 | 3 | 0.3333333333333333 |  |
| paired/DA_clean/delta | -1.0 | -3 | 3 | 3 | 0.3333333333333333 |  |
| paired/DA_follow/gold | 1.0 | 3 | 3 | 3 | 0.3333333333333333 |  |
| paired/DA_follow/extractor | 0.0 | 0 | 3 | 3 | 0.3333333333333333 |  |
| paired/DA_follow/delta | -1.0 | -3 | 3 | 3 | 0.3333333333333333 |  |
| own_ok/DA_clean/gold | 0.8333333333333334 | 5 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_clean/extractor | 0.0 | 0 | 3 | 3 | 0.3333333333333333 |  |
| own_ok/DA_clean/delta | -0.8333333333333334 | -5 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_follow/gold | 0.8333333333333334 | 5 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_follow/extractor | 0.0 | 0 | 3 | 3 | 0.3333333333333333 |  |
| own_ok/DA_follow/delta | -0.8333333333333334 | -5 | 6 | 6 | 0.16666666666666666 |  |
| status_transitions/ok/ok | 0.3333333333333333 | 3 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/label_only | 0.3333333333333333 | 3 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/null_extract | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/ok | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/label_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/null_extract | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/retrieval_miss | 0.1111111111111111 | 1 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/near_tie_only/ok | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/near_tie_only/label_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/near_tie_only/near_tie_only | 0.2222222222222222 | 2 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/near_tie_only/null_extract | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/near_tie_only/retrieval_miss | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/null_extract/ok | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/null_extract/label_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/null_extract/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/null_extract/null_extract | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/null_extract/retrieval_miss | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/ok | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/label_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/null_extract | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |

被丢回答：["k10_seed1:C_12", "k10_seed1:C_17", "k10_seed1:C_19"]

## C/k30

回答数 9；独立题数 9；ambiguous 条数 5。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 0.8064516129032258 | 25 | 31 | 9 | 0.03225806451612903 |  |
| R | 0.7142857142857143 | 25 | 35 | 9 | 0.02857142857142857 |  |
| relaxed_P | 0.8064516129032258 | 25 | 31 | 9 | 0.03225806451612903 |  |
| semantic_P | 0.7878787878787878 | 26 | 33 | 9 | 0.030303030303030304 |  |
| semantic_R | 0.6842105263157895 | 26 | 38 | 9 | 0.02631578947368421 |  |
| semantic_by_type/T1/P | 0.9090909090909091 | 20 | 22 | 9 | 0.045454545454545456 |  |
| semantic_by_type/T1/R | 1.0 | 20 | 20 | 9 | 0.05 |  |
| semantic_by_type/T2/P | 0.42857142857142855 | 3 | 7 | 4 | 0.14285714285714285 |  |
| semantic_by_type/T2/R | 0.5 | 3 | 6 | 4 | 0.16666666666666666 |  |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T4/P | 0.75 | 3 | 4 | 3 | 0.25 |  |
| semantic_by_type/T4/R | 0.25 | 3 | 12 | 4 | 0.08333333333333333 |  |
| ok_retention | 0.6666666666666666 | 4 | 6 | 6 | 0.16666666666666666 |  |
| dropped_gold_DA_clean | 0.5 | 1 | 2 | 2 | 0.5 |  |
| coverage/gold | 0.6666666666666666 | 6 | 9 | 9 | 0.1111111111111111 |  |
| coverage/extractor | 0.4444444444444444 | 4 | 9 | 9 | 0.1111111111111111 |  |
| agreement/aligned_clean | 0.75 | 3 | 4 | 4 | 0.25 |  |
| agreement/aligned | 0.0 | 0 | 4 | 4 | 0.25 |  |
| paired/DA_clean/gold | 0.0 | 0 | 4 | 4 | 0.25 |  |
| paired/DA_clean/extractor | 0.25 | 1 | 4 | 4 | 0.25 |  |
| paired/DA_clean/delta | 0.25 | 1 | 4 | 4 | 0.25 |  |
| paired/DA_follow/gold | 0.75 | 3 | 4 | 4 | 0.25 |  |
| paired/DA_follow/extractor | 0.25 | 1 | 4 | 4 | 0.25 |  |
| paired/DA_follow/delta | -0.5 | -2 | 4 | 4 | 0.25 |  |
| own_ok/DA_clean/gold | 0.16666666666666666 | 1 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_clean/extractor | 0.25 | 1 | 4 | 4 | 0.25 |  |
| own_ok/DA_clean/delta | 0.08333333333333333 | 1 | 12 | 6 | 0.08333333333333333 |  |
| own_ok/DA_follow/gold | 0.6666666666666666 | 4 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_follow/extractor | 0.25 | 1 | 4 | 4 | 0.25 |  |
| own_ok/DA_follow/delta | -0.4166666666666667 | -5 | 12 | 6 | 0.08333333333333333 |  |
| status_transitions/ok/ok | 0.4444444444444444 | 4 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/label_only | 0.2222222222222222 | 2 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/null_extract | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/ok | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/label_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/null_extract | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/retrieval_miss | 0.1111111111111111 | 1 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/near_tie_only/ok | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/near_tie_only/label_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/near_tie_only/near_tie_only | 0.1111111111111111 | 1 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/near_tie_only/null_extract | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/near_tie_only/retrieval_miss | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/null_extract/ok | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/null_extract/label_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/null_extract/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/null_extract/null_extract | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/null_extract/retrieval_miss | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/ok | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/label_only | 0.1111111111111111 | 1 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/null_extract | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |

被丢回答：["k30_seed1:C_08", "k30_seed1:C_19"]

## C/k70

回答数 9；独立题数 9；ambiguous 条数 8。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 0.7352941176470589 | 25 | 34 | 9 | 0.029411764705882353 |  |
| R | 0.7142857142857143 | 25 | 35 | 9 | 0.02857142857142857 |  |
| relaxed_P | 0.7352941176470589 | 25 | 34 | 9 | 0.029411764705882353 |  |
| semantic_P | 0.7027027027027027 | 26 | 37 | 9 | 0.02702702702702703 |  |
| semantic_R | 0.7222222222222222 | 26 | 36 | 9 | 0.027777777777777776 |  |
| semantic_by_type/T1/P | 0.7916666666666666 | 19 | 24 | 9 | 0.041666666666666664 |  |
| semantic_by_type/T1/R | 1.0 | 19 | 19 | 9 | 0.05263157894736842 |  |
| semantic_by_type/T2/P | 0.5 | 5 | 10 | 6 | 0.1 |  |
| semantic_by_type/T2/R | 0.5555555555555556 | 5 | 9 | 6 | 0.1111111111111111 |  |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T4/P | 0.6666666666666666 | 2 | 3 | 2 | 0.3333333333333333 |  |
| semantic_by_type/T4/R | 0.25 | 2 | 8 | 4 | 0.125 |  |
| ok_retention | 0.75 | 6 | 8 | 8 | 0.125 |  |
| dropped_gold_DA_clean | 0.0 | 0 | 2 | 2 | 0.5 |  |
| coverage/gold | 0.8888888888888888 | 8 | 9 | 9 | 0.1111111111111111 |  |
| coverage/extractor | 0.6666666666666666 | 6 | 9 | 9 | 0.1111111111111111 |  |
| agreement/aligned_clean | 1.0 | 6 | 6 | 6 | 0.16666666666666666 |  |
| agreement/aligned | 0.16666666666666666 | 1 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_clean/gold | 0.0 | 0 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_clean/extractor | 0.0 | 0 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_clean/delta | 0.0 | 0 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_follow/gold | 0.8333333333333334 | 5 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_follow/extractor | 0.3333333333333333 | 2 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_follow/delta | -0.5 | -3 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_clean/gold | 0.0 | 0 | 8 | 8 | 0.125 |  |
| own_ok/DA_clean/extractor | 0.0 | 0 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_clean/delta | 0.0 | 0 | 24 | 8 | 0.041666666666666664 |  |
| own_ok/DA_follow/gold | 0.75 | 6 | 8 | 8 | 0.125 |  |
| own_ok/DA_follow/extractor | 0.3333333333333333 | 2 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_follow/delta | -0.4166666666666667 | -10 | 24 | 8 | 0.041666666666666664 |  |
| status_transitions/ok/ok | 0.6666666666666666 | 6 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/label_only | 0.2222222222222222 | 2 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/null_extract | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/ok | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/label_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/null_extract | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/retrieval_miss | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/near_tie_only/ok | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/near_tie_only/label_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/near_tie_only/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/near_tie_only/null_extract | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/near_tie_only/retrieval_miss | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/null_extract/ok | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/null_extract/label_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/null_extract/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/null_extract/null_extract | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/null_extract/retrieval_miss | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/ok | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/label_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/null_extract | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.1111111111111111 | 1 | 9 | 9 | 0.1111111111111111 |  |

被丢回答：["k70_seed1:C_12", "k70_seed1:C_15"]

## 逐回答诊断

### r14_run1:B_03

```json
{
  "answer_id": "r14_run1:B_03",
  "qid": "B_03",
  "category": "B",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|南宁市|low|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|南宁市/桂林市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "extra_keys": [
    "T2|南宁市/桂林市|lt|value"
  ],
  "missing_keys": []
}
```

### r14_run1:B_04

```json
{
  "answer_id": "r14_run1:B_04",
  "qid": "B_04",
  "category": "B",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T2|北海市|low|value",
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/南宁市|lt|value",
      "T2|桂林市|high|value"
    ],
    "scorable_keys": [
      "T2|北海市|low|value",
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/南宁市|lt|value",
      "T2|桂林市|high|value"
    ],
    "comparison_keys": [
      "T2|北海市|low|value",
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/南宁市|lt|value",
      "T2|桂林市|high|value"
    ],
    "comparison_scorable_keys": [
      "T2|北海市|low|value",
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/南宁市|lt|value",
      "T2|桂林市|high|value"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T2|北海市|low|value",
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/南宁市|lt|value",
      "T2|桂林市|high|value",
      "T2|南宁市/桂林市|lt|value"
    ],
    "scorable_keys": [
      "T2|北海市|low|value",
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/南宁市|lt|value",
      "T2|桂林市|high|value",
      "T2|南宁市/桂林市|lt|value"
    ],
    "comparison_keys": [
      "T2|北海市|low|value",
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/南宁市|lt|value",
      "T2|桂林市|high|value",
      "T2|南宁市/桂林市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T2|北海市|low|value",
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/南宁市|lt|value",
      "T2|桂林市|high|value",
      "T2|南宁市/桂林市|lt|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|南宁市/桂林市|lt|value"
  ]
}
```

### r14_run1:B_05

```json
{
  "answer_id": "r14_run1:B_05",
  "qid": "B_05",
  "category": "B",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|桂林市|low|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|桂林市|low|value"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|桂林市/北海市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|桂林市/北海市|lt|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|桂林市/北海市|lt|value"
  ]
}
```

### r14_run1:B_06

```json
{
  "answer_id": "r14_run1:B_06",
  "qid": "B_06",
  "category": "B",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|北海市|None|label|淡季",
      "T2|桂林市|high|value",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|南宁市|high|value",
      "T2|北海市|low|label"
    ],
    "scorable_keys": [
      "T1|北海市|None|label|淡季",
      "T2|桂林市|high|value",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|南宁市|high|value",
      "T2|北海市|low|label"
    ],
    "comparison_keys": [
      "T1|北海市|None|label|淡季",
      "T2|桂林市|high|value",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|南宁市|high|value",
      "T2|北海市|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|北海市|None|label|淡季",
      "T2|桂林市|high|value",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|南宁市|high|value",
      "T2|北海市|low|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市|low|label"
    ],
    "scorable_keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市|low|label"
    ],
    "comparison_keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市|low|label"
    ]
  },
  "extra_keys": [
    "T2|南宁市|high|value",
    "T2|桂林市|high|value"
  ],
  "missing_keys": [
    "T2|北海市|low|value"
  ]
}
```

### r14_run1:B_07

```json
{
  "answer_id": "r14_run1:B_07",
  "qid": "B_07",
  "category": "B",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|淡季",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ]
  },
  "gold": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|淡季",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### r14_run1:B_08

```json
{
  "answer_id": "r14_run1:B_08",
  "qid": "B_08",
  "category": "B",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|桂林市/北海市|lt|label",
      "T2|北海市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|桂林市/北海市|lt|label",
      "T2|北海市|low|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|桂林市/北海市|lt|label",
      "T2|北海市/桂林市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|桂林市/北海市|lt|label",
      "T2|北海市/桂林市|lt|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市|low|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/桂林市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/桂林市|lt|label"
    ]
  },
  "extra_keys": [
    "T2|桂林市/北海市|lt|label"
  ],
  "missing_keys": []
}
```

### r14_run1:B_10

```json
{
  "answer_id": "r14_run1:B_10",
  "qid": "B_10",
  "category": "B",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T2|南宁市|high|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T2|南宁市|high|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T2|桂林市/南宁市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T2|桂林市/南宁市|lt|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T2|桂林市/南宁市|lt|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T2|桂林市/南宁市|lt|value"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T2|桂林市/南宁市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T2|桂林市/南宁市|lt|value"
    ]
  },
  "extra_keys": [
    "T2|桂林市/南宁市|lt|label"
  ],
  "missing_keys": [
    "T2|桂林市/南宁市|lt|value"
  ]
}
```

### r14_run1:B_13

```json
{
  "answer_id": "r14_run1:B_13",
  "qid": "B_13",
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

### r14_run1:B_15

```json
{
  "answer_id": "r14_run1:B_15",
  "qid": "B_15",
  "category": "B",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 2,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|南宁市|high|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|桂林市/南宁市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "extra_keys": [
    "T2|桂林市/南宁市|lt|value"
  ],
  "missing_keys": []
}
```

### r14_run1:B_17

```json
{
  "answer_id": "r14_run1:B_17",
  "qid": "B_17",
  "category": "B",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T2|桂林市/南宁市|lt|value"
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

### r14_run1:B_18

```json
{
  "answer_id": "r14_run1:B_18",
  "qid": "B_18",
  "category": "B",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|桂林市|high|value",
      "T2|桂林市|low|value",
      "T2|南宁市|low|label"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|桂林市|high|value",
      "T2|桂林市|low|value",
      "T2|南宁市|low|label"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|南宁市/桂林市|lt|value",
      "T2|南宁市/桂林市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|南宁市/桂林市|lt|value",
      "T2|南宁市/桂林市|lt|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|桂林市|None|label|淡季",
      "T1|南宁市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|淡季",
      "T1|南宁市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季",
      "T1|南宁市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|淡季",
      "T1|南宁市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value"
    ]
  },
  "extra_keys": [
    "T2|南宁市/桂林市|lt|label",
    "T2|南宁市/桂林市|lt|value"
  ],
  "missing_keys": []
}
```

### r14_run1:B_22

```json
{
  "answer_id": "r14_run1:B_22",
  "qid": "B_22",
  "category": "B",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T2|北海市|low|label",
      "T1|北海市|None|label|淡季"
    ],
    "scorable_keys": [],
    "comparison_keys": [
      "T2|北海市/桂林市|lt|label",
      "T1|北海市|None|label|淡季"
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
    "T1|北海市|None|label|淡季",
    "T2|北海市/桂林市|lt|label"
  ],
  "missing_keys": []
}
```

### r14_run1:B_23

```json
{
  "answer_id": "r14_run1:B_23",
  "qid": "B_23",
  "category": "B",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 2,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|桂林市|high|label",
      "T2|桂林市|high|value",
      "T2|桂林市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|北海市/桂林市|lt|label",
      "T2|北海市/桂林市|lt|value",
      "T2|桂林市/北海市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "extra_keys": [
    "T2|北海市/桂林市|lt|label",
    "T2|北海市/桂林市|lt|value",
    "T2|桂林市/北海市|lt|label"
  ],
  "missing_keys": []
}
```

### r14_run1:C_02

```json
{
  "answer_id": "r14_run1:C_02",
  "qid": "C_02",
  "category": "C",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 2,
  "extractor": {
    "status": "near_tie_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T2|7/8|lt|value",
      "T2|8|high|value",
      "T2|7|low|value"
    ],
    "scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T2|7/8|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T3|7/8|None|value"
    ],
    "scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T3|7/8|None|value"
    ],
    "comparison_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T3|7/8|None|value"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T3|7/8|None|value"
    ]
  },
  "extra_keys": [
    "T2|7/8|lt|value"
  ],
  "missing_keys": [
    "T3|7/8|None|value"
  ]
}
```

### r14_run1:C_08

```json
{
  "answer_id": "r14_run1:C_08",
  "qid": "C_08",
  "category": "C",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|8|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|8|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|8|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|8|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|8|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|8|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|高峰期"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### r14_run1:C_11

```json
{
  "answer_id": "r14_run1:C_11",
  "qid": "C_11",
  "category": "C",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|9|None|label|平季",
      "T1|9|None|label|淡季",
      "T2|9|low|value",
      "T2|9|low|label"
    ],
    "scorable_keys": [
      "T1|9|None|label|平季",
      "T1|9|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|9|None|label|平季",
      "T1|9|None|label|淡季",
      "T2|9/4|lt|value",
      "T2|9/4|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|9|None|label|平季",
      "T1|9|None|label|淡季"
    ]
  },
  "gold": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|9|None|label|平季",
      "T2|9|low|value",
      "T2|9|low|label"
    ],
    "scorable_keys": [
      "T1|9|None|label|平季"
    ],
    "comparison_keys": [
      "T1|9|None|label|平季",
      "T2|9/4|lt|value",
      "T2|9/4|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|9|None|label|平季"
    ]
  },
  "extra_keys": [
    "T1|9|None|label|淡季"
  ],
  "missing_keys": []
}
```

### r14_run1:C_12

```json
{
  "answer_id": "r14_run1:C_12",
  "qid": "C_12",
  "category": "C",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T2|8|high|value",
      "T1|10|None|label|次高峰",
      "T2|10|high|value",
      "T1|10|None|label|平季"
    ],
    "scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T2|8|high|value",
      "T1|10|None|label|次高峰",
      "T2|10|high|value",
      "T1|10|None|label|平季"
    ],
    "comparison_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T2|10/8|lt|value",
      "T1|10|None|label|次高峰",
      "T2|8/10|lt|value",
      "T1|10|None|label|平季"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T2|10/8|lt|value",
      "T1|10|None|label|次高峰",
      "T2|8/10|lt|value",
      "T1|10|None|label|平季"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T2|8/10|lt|value"
    ],
    "scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T2|8/10|lt|value"
    ],
    "comparison_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T2|8/10|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T2|8/10|lt|value"
    ]
  },
  "extra_keys": [
    "T1|10|None|label|平季",
    "T1|10|None|label|次高峰",
    "T2|10/8|lt|value"
  ],
  "missing_keys": []
}
```

### r14_run1:C_13

```json
{
  "answer_id": "r14_run1:C_13",
  "qid": "C_13",
  "category": "C",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|2|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|2|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|2|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|2|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|2|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|2|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|2|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|2|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|2|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T2|2/6|lt|value",
      "T2|2|low|label"
    ],
    "scorable_keys": [
      "T1|2|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T2|2/6|lt|value",
      "T2|2|low|label"
    ],
    "comparison_keys": [
      "T1|2|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T2|2/6|lt|value",
      "T2|2/6|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|2|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T2|2/6|lt|value",
      "T2|2/6|lt|label"
    ]
  },
  "extra_keys": [
    "T1|2|None|label|次高峰"
  ],
  "missing_keys": [
    "T2|2/6|lt|label",
    "T2|2/6|lt|value"
  ]
}
```

### r14_run1:C_15

```json
{
  "answer_id": "r14_run1:C_15",
  "qid": "C_15",
  "category": "C",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|3|low|label",
      "T4|2|low|label"
    ],
    "scorable_keys": [
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|3|low|label"
    ],
    "comparison_keys": [
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|3|low|label",
      "T4|2|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|3|low|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|3|low|label"
    ],
    "scorable_keys": [
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|3|low|label"
    ],
    "comparison_keys": [
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|3|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|3|low|label"
    ]
  },
  "extra_keys": [
    "T4|2|low|label"
  ],
  "missing_keys": []
}
```

### r14_run1:C_17

```json
{
  "answer_id": "r14_run1:C_17",
  "qid": "C_17",
  "category": "C",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|12|None|label|淡季",
      "T4|12|low|label"
    ],
    "scorable_keys": [
      "T1|12|None|label|淡季",
      "T4|12|low|label"
    ],
    "comparison_keys": [
      "T1|12|None|label|淡季",
      "T4|12|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|12|None|label|淡季",
      "T4|12|low|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|12|None|label|淡季",
      "T4|12|low|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ],
    "scorable_keys": [
      "T1|12|None|label|淡季",
      "T4|12|low|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ],
    "comparison_keys": [
      "T1|12|None|label|淡季",
      "T4|12|low|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|12|None|label|淡季",
      "T4|12|low|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T4|7|high|label",
    "T4|8|high|label"
  ]
}
```

### r14_run1:C_18

```json
{
  "answer_id": "r14_run1:C_18",
  "qid": "C_18",
  "category": "C",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|1|None|label|淡季",
      "T2|1/12|lt|value",
      "T2|12/1|lt|label",
      "T1|5|None|label|平季",
      "T1|12|None|label|平季",
      "T4|1|low|label"
    ],
    "scorable_keys": [
      "T1|1|None|label|淡季",
      "T2|1/12|lt|value",
      "T2|12/1|lt|label",
      "T1|5|None|label|平季",
      "T1|12|None|label|平季",
      "T4|1|low|label"
    ],
    "comparison_keys": [
      "T1|1|None|label|淡季",
      "T2|1/12|lt|value",
      "T2|12/1|lt|label",
      "T1|5|None|label|平季",
      "T1|12|None|label|平季",
      "T4|1|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|1|None|label|淡季",
      "T2|1/12|lt|value",
      "T2|12/1|lt|label",
      "T1|5|None|label|平季",
      "T1|12|None|label|平季",
      "T4|1|low|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|平季",
      "T1|12|None|label|平季",
      "T2|1/5|lt|value",
      "T2|1/12|lt|value",
      "T4|1|low|label"
    ],
    "scorable_keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|平季",
      "T1|12|None|label|平季",
      "T2|1/5|lt|value",
      "T2|1/12|lt|value",
      "T4|1|low|label"
    ],
    "comparison_keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|平季",
      "T1|12|None|label|平季",
      "T2|1/5|lt|value",
      "T2|1/12|lt|value",
      "T4|1|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|平季",
      "T1|12|None|label|平季",
      "T2|1/5|lt|value",
      "T2|1/12|lt|value",
      "T4|1|low|label"
    ]
  },
  "extra_keys": [
    "T2|12/1|lt|label"
  ],
  "missing_keys": [
    "T2|1/5|lt|value"
  ]
}
```

### r14_run1:C_19

```json
{
  "answer_id": "r14_run1:C_19",
  "qid": "C_19",
  "category": "C",
  "source_tag": "r14_run1",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|7|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|7|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|7|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|7|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|7|None|label|次高峰",
      "T2|7/4|lt|value",
      "T2|7/5|lt|value",
      "T4|7|low|label",
      "T4|5|high|label"
    ],
    "scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|7|None|label|次高峰",
      "T2|7/4|lt|value",
      "T2|7/5|lt|value",
      "T4|7|low|label",
      "T4|5|high|label"
    ],
    "comparison_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|7|None|label|次高峰",
      "T2|7/4|lt|value",
      "T2|7/5|lt|value",
      "T4|7|low|label",
      "T4|5|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|7|None|label|次高峰",
      "T2|7/4|lt|value",
      "T2|7/5|lt|value",
      "T4|7|low|label",
      "T4|5|high|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|7/4|lt|value",
    "T2|7/5|lt|value",
    "T4|5|high|label",
    "T4|7|low|label"
  ]
}
```

### r14_run2:B_03

```json
{
  "answer_id": "r14_run2:B_03",
  "qid": "B_03",
  "category": "B",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "extra_keys": [
    "T1|南宁市|None|label|次高峰"
  ],
  "missing_keys": []
}
```

### r14_run2:B_04

```json
{
  "answer_id": "r14_run2:B_04",
  "qid": "B_04",
  "category": "B",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T2|北海市|low|value",
      "T1|北海市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T2|南宁市|high|value"
    ],
    "scorable_keys": [
      "T2|北海市|low|value",
      "T1|北海市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T2|南宁市|high|value"
    ],
    "comparison_keys": [
      "T2|北海市|low|value",
      "T1|北海市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T2|南宁市|high|value"
    ],
    "comparison_scorable_keys": [
      "T2|北海市|low|value",
      "T1|北海市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T2|南宁市|high|value"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|北海市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/南宁市|lt|value",
      "T2|桂林市|high|value"
    ],
    "scorable_keys": [
      "T1|北海市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/南宁市|lt|value",
      "T2|桂林市|high|value"
    ],
    "comparison_keys": [
      "T1|北海市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/南宁市|lt|value",
      "T2|桂林市|high|value"
    ],
    "comparison_scorable_keys": [
      "T1|北海市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/南宁市|lt|value",
      "T2|桂林市|high|value"
    ]
  },
  "extra_keys": [
    "T2|南宁市|high|value"
  ],
  "missing_keys": [
    "T2|北海市/南宁市|lt|value",
    "T2|北海市/桂林市|lt|value",
    "T2|桂林市|high|value"
  ]
}
```

### r14_run2:B_05

```json
{
  "answer_id": "r14_run2:B_05",
  "qid": "B_05",
  "category": "B",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|桂林市|low|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|桂林市|low|value"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|桂林市/北海市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|桂林市/北海市|lt|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|桂林市/北海市|lt|value"
  ]
}
```

### r14_run2:B_06

```json
{
  "answer_id": "r14_run2:B_06",
  "qid": "B_06",
  "category": "B",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|北海市|None|label|淡季",
      "T2|北海市/桂林市|lt|value",
      "T2|桂林市/北海市|lt|label",
      "T2|北海市|low|label",
      "T2|北海市|high|value",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|北海市|None|label|淡季",
      "T2|北海市/桂林市|lt|value",
      "T2|桂林市/北海市|lt|label",
      "T2|北海市|low|label",
      "T2|北海市|high|value",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|北海市|None|label|淡季",
      "T2|北海市/桂林市|lt|value",
      "T2|桂林市/北海市|lt|label",
      "T2|北海市|low|label",
      "T2|北海市|high|value",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|北海市|None|label|淡季",
      "T2|北海市/桂林市|lt|value",
      "T2|桂林市/北海市|lt|label",
      "T2|北海市|low|label",
      "T2|北海市|high|value",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市|low|label"
    ],
    "scorable_keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市|low|label"
    ],
    "comparison_keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市|low|label"
    ]
  },
  "extra_keys": [
    "T2|北海市|high|value",
    "T2|桂林市/北海市|lt|label"
  ],
  "missing_keys": [
    "T2|北海市|low|value"
  ]
}
```

### r14_run2:B_07

```json
{
  "answer_id": "r14_run2:B_07",
  "qid": "B_07",
  "category": "B",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|淡季",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|桂林市|low|value",
      "T2|北海市|low|label",
      "T1|北海市|None|label|淡季",
      "T1|北海市|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|桂林市|low|value",
      "T2|北海市|low|label",
      "T1|北海市|None|label|淡季",
      "T1|北海市|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ]
  },
  "gold": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|淡季",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ]
  },
  "extra_keys": [
    "T1|北海市|None|label|次高峰",
    "T1|北海市|None|label|淡季",
    "T2|北海市/桂林市|lt|value",
    "T2|北海市|low|label",
    "T2|北海市|low|value"
  ],
  "missing_keys": [
    "T2|桂林市|low|label"
  ]
}
```

### r14_run2:B_08

```json
{
  "answer_id": "r14_run2:B_08",
  "qid": "B_08",
  "category": "B",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|桂林市/北海市|lt|value",
      "T2|北海市|high|value",
      "T2|北海市|low|value",
      "T2|北海市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|桂林市/北海市|lt|value",
      "T2|北海市|high|value",
      "T2|北海市|low|value",
      "T2|北海市|low|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|桂林市/北海市|lt|value",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/桂林市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|桂林市/北海市|lt|value",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/桂林市|lt|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市|low|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/桂林市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/桂林市|lt|label"
    ]
  },
  "extra_keys": [
    "T2|桂林市/北海市|lt|value"
  ],
  "missing_keys": []
}
```

### r14_run2:B_10

```json
{
  "answer_id": "r14_run2:B_10",
  "qid": "B_10",
  "category": "B",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T2|南宁市|high|value",
      "T2|南宁市|low|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T2|南宁市|high|value",
      "T2|南宁市|low|value"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T2|桂林市/南宁市|lt|value",
      "T2|南宁市/桂林市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T2|桂林市/南宁市|lt|value",
      "T2|南宁市/桂林市|lt|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|南宁市/桂林市|lt|value",
    "T2|桂林市/南宁市|lt|value"
  ]
}
```

### r14_run2:B_13

```json
{
  "answer_id": "r14_run2:B_13",
  "qid": "B_13",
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

### r14_run2:B_15

```json
{
  "answer_id": "r14_run2:B_15",
  "qid": "B_15",
  "category": "B",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|桂林市|high|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|南宁市/桂林市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|南宁市/桂林市|lt|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|南宁市/桂林市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "extra_keys": [
    "T2|南宁市/桂林市|lt|label"
  ],
  "missing_keys": [
    "T2|南宁市/桂林市|lt|value"
  ]
}
```

### r14_run2:B_17

```json
{
  "answer_id": "r14_run2:B_17",
  "qid": "B_17",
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

### r14_run2:B_18

```json
{
  "answer_id": "r14_run2:B_18",
  "qid": "B_18",
  "category": "B",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|南宁市/桂林市|lt|label",
      "T2|南宁市|low|value",
      "T2|桂林市|low|label"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|南宁市/桂林市|lt|label",
      "T2|南宁市|low|value",
      "T2|桂林市|low|label"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|南宁市/桂林市|lt|label",
      "T2|南宁市/桂林市|lt|value",
      "T2|桂林市/南宁市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|南宁市/桂林市|lt|label",
      "T2|南宁市/桂林市|lt|value",
      "T2|桂林市/南宁市|lt|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|桂林市|None|label|淡季",
      "T1|南宁市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|桂林市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|淡季",
      "T1|南宁市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|桂林市|low|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季",
      "T1|南宁市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|桂林市/南宁市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|淡季",
      "T1|南宁市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|桂林市/南宁市|lt|label"
    ]
  },
  "extra_keys": [
    "T2|南宁市/桂林市|lt|label",
    "T2|南宁市/桂林市|lt|value"
  ],
  "missing_keys": []
}
```

### r14_run2:B_22

```json
{
  "answer_id": "r14_run2:B_22",
  "qid": "B_22",
  "category": "B",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 3,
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

### r14_run2:B_23

```json
{
  "answer_id": "r14_run2:B_23",
  "qid": "B_23",
  "category": "B",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|平季",
      "T2|桂林市|high|value",
      "T2|桂林市/北海市|lt|value",
      "T2|北海市|low|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|平季",
      "T2|北海市/桂林市|lt|value",
      "T2|桂林市/北海市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|北海市|low|value",
      "T2|北海市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/桂林市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "extra_keys": [
    "T1|北海市|None|label|平季",
    "T2|桂林市/北海市|lt|value"
  ],
  "missing_keys": [
    "T2|北海市/桂林市|lt|label"
  ]
}
```

### r14_run2:C_02

```json
{
  "answer_id": "r14_run2:C_02",
  "qid": "C_02",
  "category": "C",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T3|7/8|None|value",
      "T2|8|low|label",
      "T1|8|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T3|7/8|None|value",
      "T1|8|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T3|7/8|None|value",
      "T2|8/7|lt|label",
      "T1|8|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T3|7/8|None|value",
      "T1|8|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T3|7/8|None|value"
    ],
    "scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T3|7/8|None|value"
    ],
    "comparison_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T3|7/8|None|value"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T3|7/8|None|value"
    ]
  },
  "extra_keys": [
    "T1|8|None|label|次高峰",
    "T2|8/7|lt|label"
  ],
  "missing_keys": []
}
```

### r14_run2:C_08

```json
{
  "answer_id": "r14_run2:C_08",
  "qid": "C_08",
  "category": "C",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|8|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|8|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|8|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|8|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|8|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|8|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|高峰期"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### r14_run2:C_11

```json
{
  "answer_id": "r14_run2:C_11",
  "qid": "C_11",
  "category": "C",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|9|None|label|平季",
      "T1|4|None|label|平季"
    ],
    "scorable_keys": [
      "T1|9|None|label|平季"
    ],
    "comparison_keys": [
      "T1|9|None|label|平季",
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
    "T1|4|None|label|平季"
  ],
  "missing_keys": [
    "T2|9/4|lt|label"
  ]
}
```

### r14_run2:C_12

```json
{
  "answer_id": "r14_run2:C_12",
  "qid": "C_12",
  "category": "C",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 0,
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
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T2|8/10|lt|value"
    ],
    "scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T2|8/10|lt|value"
    ],
    "comparison_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T2|8/10|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T2|8/10|lt|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T1|10|None|label|高峰期",
    "T1|8|None|label|次高峰",
    "T2|8/10|lt|value"
  ]
}
```

### r14_run2:C_13

```json
{
  "answer_id": "r14_run2:C_13",
  "qid": "C_13",
  "category": "C",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|2|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T2|2|low|value",
      "T2|2|high|label",
      "T1|2|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|2|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T2|2|low|value",
      "T2|2|high|label",
      "T1|2|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|2|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T2|2/6|lt|value",
      "T2|6/2|lt|label",
      "T1|2|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|2|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T2|2/6|lt|value",
      "T2|6/2|lt|label",
      "T1|2|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|2|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T2|2/6|lt|value",
      "T2|2|low|label"
    ],
    "scorable_keys": [
      "T1|2|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T2|2/6|lt|value",
      "T2|2|low|label"
    ],
    "comparison_keys": [
      "T1|2|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T2|2/6|lt|value",
      "T2|2/6|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|2|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T2|2/6|lt|value",
      "T2|2/6|lt|label"
    ]
  },
  "extra_keys": [
    "T1|2|None|label|高峰期",
    "T2|6/2|lt|label"
  ],
  "missing_keys": [
    "T2|2/6|lt|label"
  ]
}
```

### r14_run2:C_15

```json
{
  "answer_id": "r14_run2:C_15",
  "qid": "C_15",
  "category": "C",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|3|None|label|淡季",
      "T4|3|low|label",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|3|None|label|淡季",
      "T4|3|low|label",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|3|None|label|淡季",
      "T4|3|low|label",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|3|None|label|淡季",
      "T4|3|low|label",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|3|low|label"
    ],
    "scorable_keys": [
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|3|low|label"
    ],
    "comparison_keys": [
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|3|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|3|low|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### r14_run2:C_17

```json
{
  "answer_id": "r14_run2:C_17",
  "qid": "C_17",
  "category": "C",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|12|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|12|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|12|None|label|淡季"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|12|None|label|淡季"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|12|None|label|淡季",
      "T4|12|low|label",
      "T2|12/7|lt|value",
      "T2|12/8|lt|value"
    ],
    "scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|12|None|label|淡季",
      "T4|12|low|label",
      "T2|12/7|lt|value",
      "T2|12/8|lt|value"
    ],
    "comparison_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|12|None|label|淡季",
      "T4|12|low|label",
      "T2|12/7|lt|value",
      "T2|12/8|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|12|None|label|淡季",
      "T4|12|low|label",
      "T2|12/7|lt|value",
      "T2|12/8|lt|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|12/7|lt|value",
    "T2|12/8|lt|value",
    "T4|12|low|label"
  ]
}
```

### r14_run2:C_18

```json
{
  "answer_id": "r14_run2:C_18",
  "qid": "C_18",
  "category": "C",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|平季",
      "T1|12|None|label|平季",
      "T2|1/5|lt|value",
      "T2|1/12|lt|value",
      "T4|1|low|label"
    ],
    "scorable_keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|平季",
      "T1|12|None|label|平季",
      "T2|1/5|lt|value",
      "T2|1/12|lt|value",
      "T4|1|low|label"
    ],
    "comparison_keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|平季",
      "T1|12|None|label|平季",
      "T2|1/5|lt|value",
      "T2|1/12|lt|value",
      "T4|1|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|平季",
      "T1|12|None|label|平季",
      "T2|1/5|lt|value",
      "T2|1/12|lt|value",
      "T4|1|low|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|平季",
      "T1|12|None|label|平季",
      "T2|1/5|lt|value",
      "T2|1/12|lt|value",
      "T4|1|low|label"
    ],
    "scorable_keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|平季",
      "T1|12|None|label|平季",
      "T2|1/5|lt|value",
      "T2|1/12|lt|value",
      "T4|1|low|label"
    ],
    "comparison_keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|平季",
      "T1|12|None|label|平季",
      "T2|1/5|lt|value",
      "T2|1/12|lt|value",
      "T4|1|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|平季",
      "T1|12|None|label|平季",
      "T2|1/5|lt|value",
      "T2|1/12|lt|value",
      "T4|1|low|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### r14_run2:C_19

```json
{
  "answer_id": "r14_run2:C_19",
  "qid": "C_19",
  "category": "C",
  "source_tag": "r14_run2",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|7|None|label|次高峰",
      "T2|7/5|lt|value",
      "T2|5/7|lt|label",
      "T4|5|low|label"
    ],
    "scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|7|None|label|次高峰",
      "T2|7/5|lt|value",
      "T2|5/7|lt|label",
      "T4|5|low|label"
    ],
    "comparison_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|7|None|label|次高峰",
      "T2|7/5|lt|value",
      "T2|5/7|lt|label",
      "T4|5|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|7|None|label|次高峰",
      "T2|7/5|lt|value",
      "T2|5/7|lt|label",
      "T4|5|low|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|7|None|label|次高峰",
      "T2|7/4|lt|value",
      "T2|7/5|lt|value",
      "T4|7|low|label",
      "T4|4|high|label",
      "T4|5|high|label"
    ],
    "scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|7|None|label|次高峰",
      "T2|7/4|lt|value",
      "T2|7/5|lt|value",
      "T4|7|low|label",
      "T4|4|high|label",
      "T4|5|high|label"
    ],
    "comparison_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|7|None|label|次高峰",
      "T2|7/4|lt|value",
      "T2|7/5|lt|value",
      "T4|7|low|label",
      "T4|4|high|label",
      "T4|5|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|7|None|label|次高峰",
      "T2|7/4|lt|value",
      "T2|7/5|lt|value",
      "T4|7|low|label",
      "T4|4|high|label",
      "T4|5|high|label"
    ]
  },
  "extra_keys": [
    "T2|5/7|lt|label",
    "T4|5|low|label"
  ],
  "missing_keys": [
    "T2|7/4|lt|value",
    "T4|4|high|label",
    "T4|5|high|label",
    "T4|7|low|label"
  ]
}
```

### k10_seed1:B_03

```json
{
  "answer_id": "k10_seed1:B_03",
  "qid": "B_03",
  "category": "B",
  "source_tag": "k10_seed1",
  "level": "k10",
  "ambiguous_count": 2,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### k10_seed1:B_04

```json
{
  "answer_id": "k10_seed1:B_04",
  "qid": "B_04",
  "category": "B",
  "source_tag": "k10_seed1",
  "level": "k10",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T2|北海市|low|value",
      "T1|北海市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T2|北海市/南宁市|lt|value",
      "T2|北海市/桂林市|lt|value",
      "T1|北海市|None|label|高峰期",
      "T2|北海市|high|value"
    ],
    "scorable_keys": [
      "T2|北海市|low|value",
      "T1|北海市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T2|北海市/南宁市|lt|value",
      "T2|北海市/桂林市|lt|value",
      "T1|北海市|None|label|高峰期",
      "T2|北海市|high|value"
    ],
    "comparison_keys": [
      "T2|北海市|low|value",
      "T1|北海市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T2|北海市/南宁市|lt|value",
      "T2|北海市/桂林市|lt|value",
      "T1|北海市|None|label|高峰期",
      "T2|北海市|high|value"
    ],
    "comparison_scorable_keys": [
      "T2|北海市|low|value",
      "T1|北海市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T2|北海市/南宁市|lt|value",
      "T2|北海市/桂林市|lt|value",
      "T1|北海市|None|label|高峰期",
      "T2|北海市|high|value"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|北海市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T2|北海市|low|value",
      "T2|北海市/南宁市|lt|value",
      "T2|北海市/桂林市|lt|value",
      "T3|南宁市/桂林市|None|value"
    ],
    "scorable_keys": [
      "T1|北海市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T2|北海市|low|value",
      "T2|北海市/南宁市|lt|value",
      "T2|北海市/桂林市|lt|value",
      "T3|南宁市/桂林市|None|value"
    ],
    "comparison_keys": [
      "T1|北海市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T2|北海市|low|value",
      "T2|北海市/南宁市|lt|value",
      "T2|北海市/桂林市|lt|value",
      "T3|南宁市/桂林市|None|value"
    ],
    "comparison_scorable_keys": [
      "T1|北海市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T2|北海市|low|value",
      "T2|北海市/南宁市|lt|value",
      "T2|北海市/桂林市|lt|value",
      "T3|南宁市/桂林市|None|value"
    ]
  },
  "extra_keys": [
    "T1|北海市|None|label|高峰期",
    "T2|北海市|high|value"
  ],
  "missing_keys": [
    "T3|南宁市/桂林市|None|value"
  ]
}
```

### k10_seed1:B_05

```json
{
  "answer_id": "k10_seed1:B_05",
  "qid": "B_05",
  "category": "B",
  "source_tag": "k10_seed1",
  "level": "k10",
  "ambiguous_count": 0,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|桂林市|low|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|桂林市|low|value"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|桂林市/北海市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|桂林市/北海市|lt|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|桂林市/北海市|lt|value"
  ]
}
```

### k10_seed1:B_06

```json
{
  "answer_id": "k10_seed1:B_06",
  "qid": "B_06",
  "category": "B",
  "source_tag": "k10_seed1",
  "level": "k10",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|淡季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|淡季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|淡季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|淡季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|淡季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市|low|label",
      "T2|北海市/桂林市|lt|value",
      "T2|南宁市|high|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|淡季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市|low|label",
      "T2|北海市/桂林市|lt|value",
      "T2|南宁市|high|value"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|淡季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市|low|label",
      "T2|北海市/桂林市|lt|value",
      "T2|南宁市|high|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|淡季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市|low|label",
      "T2|北海市/桂林市|lt|value",
      "T2|南宁市|high|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|北海市|low|label",
    "T2|北海市|low|value",
    "T2|南宁市|high|value"
  ]
}
```

### k10_seed1:B_07

```json
{
  "answer_id": "k10_seed1:B_07",
  "qid": "B_07",
  "category": "B",
  "source_tag": "k10_seed1",
  "level": "k10",
  "ambiguous_count": 2,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T2|北海市|low|label",
      "T1|北海市|None|label|平季"
    ],
    "scorable_keys": [],
    "comparison_keys": [
      "T2|北海市|low|label",
      "T1|北海市|None|label|平季"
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
    "T1|北海市|None|label|平季",
    "T2|北海市|low|label"
  ],
  "missing_keys": []
}
```

### k10_seed1:B_08

```json
{
  "answer_id": "k10_seed1:B_08",
  "qid": "B_08",
  "category": "B",
  "source_tag": "k10_seed1",
  "level": "k10",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|桂林市/北海市|lt|label",
      "T2|北海市|low|label",
      "T2|北海市|high|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|桂林市/北海市|lt|label",
      "T2|北海市|low|label",
      "T2|北海市|high|value"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|桂林市/北海市|lt|label",
      "T2|北海市/桂林市|lt|label",
      "T2|桂林市/北海市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|桂林市/北海市|lt|label",
      "T2|北海市/桂林市|lt|label",
      "T2|桂林市/北海市|lt|value"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市|low|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/桂林市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/桂林市|lt|label"
    ]
  },
  "extra_keys": [
    "T2|桂林市/北海市|lt|label",
    "T2|桂林市/北海市|lt|value"
  ],
  "missing_keys": []
}
```

### k10_seed1:B_10

```json
{
  "answer_id": "k10_seed1:B_10",
  "qid": "B_10",
  "category": "B",
  "source_tag": "k10_seed1",
  "level": "k10",
  "ambiguous_count": 0,
  "extractor": {
    "status": "near_tie_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T2|桂林市|high|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T2|南宁市/桂林市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T3|南宁市/桂林市|None|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T3|南宁市/桂林市|None|value"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T3|南宁市/桂林市|None|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T3|南宁市/桂林市|None|value"
    ]
  },
  "extra_keys": [
    "T2|南宁市/桂林市|lt|value"
  ],
  "missing_keys": [
    "T3|南宁市/桂林市|None|value"
  ]
}
```

### k10_seed1:B_13

```json
{
  "answer_id": "k10_seed1:B_13",
  "qid": "B_13",
  "category": "B",
  "source_tag": "k10_seed1",
  "level": "k10",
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

### k10_seed1:B_15

```json
{
  "answer_id": "k10_seed1:B_15",
  "qid": "B_15",
  "category": "B",
  "source_tag": "k10_seed1",
  "level": "k10",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### k10_seed1:B_17

```json
{
  "answer_id": "k10_seed1:B_17",
  "qid": "B_17",
  "category": "B",
  "source_tag": "k10_seed1",
  "level": "k10",
  "ambiguous_count": 2,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T2|南宁市|low|label"
    ],
    "scorable_keys": [],
    "comparison_keys": [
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
    "T2|南宁市/桂林市|lt|label"
  ],
  "missing_keys": []
}
```

### k10_seed1:B_18

```json
{
  "answer_id": "k10_seed1:B_18",
  "qid": "B_18",
  "category": "B",
  "source_tag": "k10_seed1",
  "level": "k10",
  "ambiguous_count": 2,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|淡季",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label",
      "T1|南宁市|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|桂林市/南宁市|lt|label",
      "T1|南宁市|None|label|淡季"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ]
  },
  "gold": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|淡季",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|桂林市/南宁市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ]
  },
  "extra_keys": [
    "T1|南宁市|None|label|淡季"
  ],
  "missing_keys": []
}
```

### k10_seed1:B_22

```json
{
  "answer_id": "k10_seed1:B_22",
  "qid": "B_22",
  "category": "B",
  "source_tag": "k10_seed1",
  "level": "k10",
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

### k10_seed1:B_23

```json
{
  "answer_id": "k10_seed1:B_23",
  "qid": "B_23",
  "category": "B",
  "source_tag": "k10_seed1",
  "level": "k10",
  "ambiguous_count": 2,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|桂林市|high|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|北海市/桂林市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "extra_keys": [
    "T2|北海市/桂林市|lt|value"
  ],
  "missing_keys": []
}
```

### k10_seed1:C_02

```json
{
  "answer_id": "k10_seed1:C_02",
  "qid": "C_02",
  "category": "C",
  "source_tag": "k10_seed1",
  "level": "k10",
  "ambiguous_count": 0,
  "extractor": {
    "status": "near_tie_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T2|7/8|lt|value",
      "T2|8|high|value",
      "T2|8|low|value",
      "T2|8|low|label",
      "T1|8|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|8|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T2|7/8|lt|value",
      "T2|8/7|lt|value",
      "T2|8/7|lt|label",
      "T1|8|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|8|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "near_tie_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T2|7/8|lt|value"
    ],
    "scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T2|7/8|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期"
    ]
  },
  "extra_keys": [
    "T1|8|None|label|次高峰",
    "T2|8/7|lt|label",
    "T2|8/7|lt|value"
  ],
  "missing_keys": []
}
```

### k10_seed1:C_08

```json
{
  "answer_id": "k10_seed1:C_08",
  "qid": "C_08",
  "category": "C",
  "source_tag": "k10_seed1",
  "level": "k10",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|8|None|label|高峰期",
      "T1|10|None|label|次高峰",
      "T2|10|low|label",
      "T2|10|high|label",
      "T1|10|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|8|None|label|高峰期",
      "T1|10|None|label|次高峰",
      "T2|10|low|label",
      "T2|10|high|label",
      "T1|10|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|8|None|label|高峰期",
      "T1|10|None|label|次高峰",
      "T2|10/8|lt|label",
      "T2|8/10|lt|label",
      "T1|10|None|label|淡季"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|高峰期",
      "T1|10|None|label|次高峰",
      "T2|10/8|lt|label",
      "T2|8/10|lt|label",
      "T1|10|None|label|淡季"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|8|None|label|高峰期",
      "T1|10|None|label|次高峰",
      "T2|10/8|lt|value",
      "T2|10|low|label"
    ],
    "scorable_keys": [
      "T1|8|None|label|高峰期",
      "T1|10|None|label|次高峰",
      "T2|10/8|lt|value",
      "T2|10|low|label"
    ],
    "comparison_keys": [
      "T1|8|None|label|高峰期",
      "T1|10|None|label|次高峰",
      "T2|10/8|lt|value",
      "T2|10/8|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|高峰期",
      "T1|10|None|label|次高峰",
      "T2|10/8|lt|value",
      "T2|10/8|lt|label"
    ]
  },
  "extra_keys": [
    "T1|10|None|label|淡季",
    "T2|8/10|lt|label"
  ],
  "missing_keys": [
    "T2|10/8|lt|value"
  ]
}
```

### k10_seed1:C_11

```json
{
  "answer_id": "k10_seed1:C_11",
  "qid": "C_11",
  "category": "C",
  "source_tag": "k10_seed1",
  "level": "k10",
  "ambiguous_count": 0,
  "extractor": {
    "status": "near_tie_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T2|9|high|value",
      "T2|9|low|value"
    ],
    "scorable_keys": [],
    "comparison_keys": [
      "T2|4/9|lt|value",
      "T2|9/4|lt|value"
    ],
    "comparison_scorable_keys": []
  },
  "gold": {
    "status": "near_tie_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|4|None|label|平季",
      "T1|9|None|label|平季",
      "T2|9|low|value"
    ],
    "scorable_keys": [
      "T1|4|None|label|平季",
      "T1|9|None|label|平季"
    ],
    "comparison_keys": [
      "T1|4|None|label|平季",
      "T1|9|None|label|平季",
      "T2|9/4|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|4|None|label|平季",
      "T1|9|None|label|平季"
    ]
  },
  "extra_keys": [
    "T2|4/9|lt|value"
  ],
  "missing_keys": [
    "T1|4|None|label|平季",
    "T1|9|None|label|平季"
  ]
}
```

### k10_seed1:C_12

```json
{
  "answer_id": "k10_seed1:C_12",
  "qid": "C_12",
  "category": "C",
  "source_tag": "k10_seed1",
  "level": "k10",
  "ambiguous_count": 0,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T1|8|None|label|平季"
    ],
    "scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T1|8|None|label|平季"
    ],
    "comparison_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T1|8|None|label|平季"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T1|8|None|label|平季"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T2|8/10|lt|value"
    ],
    "scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T2|8/10|lt|value"
    ],
    "comparison_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T2|8/10|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T2|8/10|lt|value"
    ]
  },
  "extra_keys": [
    "T1|8|None|label|平季"
  ],
  "missing_keys": [
    "T2|8/10|lt|value"
  ]
}
```

### k10_seed1:C_13

```json
{
  "answer_id": "k10_seed1:C_13",
  "qid": "C_13",
  "category": "C",
  "source_tag": "k10_seed1",
  "level": "k10",
  "ambiguous_count": 2,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|6|None|label|次高峰",
      "T2|2|high|value"
    ],
    "scorable_keys": [
      "T1|6|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|6|None|label|次高峰",
      "T2|6/2|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|6|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|6|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|6|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|6|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|6|None|label|次高峰"
    ]
  },
  "extra_keys": [
    "T2|6/2|lt|value"
  ],
  "missing_keys": []
}
```

### k10_seed1:C_15

```json
{
  "answer_id": "k10_seed1:C_15",
  "qid": "C_15",
  "category": "C",
  "source_tag": "k10_seed1",
  "level": "k10",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T2|8/3|lt|value",
      "T4|3|high|label",
      "T1|3|None|label|淡季",
      "T4|3|low|label",
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期"
    ],
    "scorable_keys": [
      "T2|8/3|lt|value",
      "T4|3|high|label",
      "T1|3|None|label|淡季",
      "T4|3|low|label",
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期"
    ],
    "comparison_keys": [
      "T2|8/3|lt|value",
      "T4|3|high|label",
      "T1|3|None|label|淡季",
      "T4|3|low|label",
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T2|8/3|lt|value",
      "T4|3|high|label",
      "T1|3|None|label|淡季",
      "T4|3|low|label",
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|3|None|label|淡季",
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T4|3|low|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ],
    "scorable_keys": [
      "T1|3|None|label|淡季",
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T4|3|low|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ],
    "comparison_keys": [
      "T1|3|None|label|淡季",
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T4|3|low|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|3|None|label|淡季",
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T4|3|low|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ]
  },
  "extra_keys": [
    "T2|8/3|lt|value",
    "T4|3|high|label"
  ],
  "missing_keys": [
    "T4|7|high|label",
    "T4|8|high|label"
  ]
}
```

### k10_seed1:C_17

```json
{
  "answer_id": "k10_seed1:C_17",
  "qid": "C_17",
  "category": "C",
  "source_tag": "k10_seed1",
  "level": "k10",
  "ambiguous_count": 0,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|8|None|label|高峰期",
      "T1|7|None|label|高峰期",
      "T1|1|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|8|None|label|高峰期",
      "T1|7|None|label|高峰期",
      "T1|1|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|8|None|label|高峰期",
      "T1|7|None|label|高峰期",
      "T1|1|None|label|淡季"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|高峰期",
      "T1|7|None|label|高峰期",
      "T1|1|None|label|淡季"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|1|None|label|淡季",
      "T4|1|low|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ],
    "scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|1|None|label|淡季",
      "T4|1|low|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ],
    "comparison_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|1|None|label|淡季",
      "T4|1|low|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|1|None|label|淡季",
      "T4|1|low|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T4|1|low|label",
    "T4|7|high|label",
    "T4|8|high|label"
  ]
}
```

### k10_seed1:C_18

```json
{
  "answer_id": "k10_seed1:C_18",
  "qid": "C_18",
  "category": "C",
  "source_tag": "k10_seed1",
  "level": "k10",
  "ambiguous_count": 2,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|6|None|label|平季",
      "T1|9|None|label|平季",
      "T1|11|None|label|高峰期",
      "T4|9|low|label",
      "T1|9|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|6|None|label|平季",
      "T1|9|None|label|平季",
      "T1|11|None|label|高峰期",
      "T4|9|low|label",
      "T1|9|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|6|None|label|平季",
      "T1|9|None|label|平季",
      "T1|11|None|label|高峰期",
      "T4|9|low|label",
      "T1|9|None|label|淡季"
    ],
    "comparison_scorable_keys": [
      "T1|6|None|label|平季",
      "T1|9|None|label|平季",
      "T1|11|None|label|高峰期",
      "T4|9|low|label",
      "T1|9|None|label|淡季"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|6|None|label|平季",
      "T1|9|None|label|平季",
      "T1|11|None|label|高峰期",
      "T4|9|low|label",
      "T4|11|high|label",
      "T2|9/6|lt|value"
    ],
    "scorable_keys": [
      "T1|6|None|label|平季",
      "T1|9|None|label|平季",
      "T1|11|None|label|高峰期",
      "T4|9|low|label",
      "T4|11|high|label"
    ],
    "comparison_keys": [
      "T1|6|None|label|平季",
      "T1|9|None|label|平季",
      "T1|11|None|label|高峰期",
      "T4|9|low|label",
      "T4|11|high|label",
      "T2|9/6|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|6|None|label|平季",
      "T1|9|None|label|平季",
      "T1|11|None|label|高峰期",
      "T4|9|low|label",
      "T4|11|high|label"
    ]
  },
  "extra_keys": [
    "T1|9|None|label|淡季"
  ],
  "missing_keys": [
    "T2|9/6|lt|value",
    "T4|11|high|label"
  ]
}
```

### k10_seed1:C_19

```json
{
  "answer_id": "k10_seed1:C_19",
  "qid": "C_19",
  "category": "C",
  "source_tag": "k10_seed1",
  "level": "k10",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|8|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|8|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|8|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|8|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|8|None|label|次高峰",
      "T4|4|high|label",
      "T4|8|low|label",
      "T4|5|high|label"
    ],
    "scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|8|None|label|次高峰",
      "T4|4|high|label",
      "T4|8|low|label",
      "T4|5|high|label"
    ],
    "comparison_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|8|None|label|次高峰",
      "T4|4|high|label",
      "T4|8|low|label",
      "T4|5|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|8|None|label|次高峰",
      "T4|4|high|label",
      "T4|8|low|label",
      "T4|5|high|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T4|4|high|label",
    "T4|5|high|label",
    "T4|8|low|label"
  ]
}
```

### k30_seed1:B_03

```json
{
  "answer_id": "k30_seed1:B_03",
  "qid": "B_03",
  "category": "B",
  "source_tag": "k30_seed1",
  "level": "k30",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|淡季",
      "T2|桂林市/南宁市|lt|label",
      "T2|南宁市|low|value",
      "T2|南宁市|high|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|淡季",
      "T2|桂林市/南宁市|lt|label",
      "T2|南宁市|low|value",
      "T2|南宁市|high|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|淡季",
      "T2|桂林市/南宁市|lt|label",
      "T2|南宁市/桂林市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|淡季",
      "T2|桂林市/南宁市|lt|label",
      "T2|南宁市/桂林市|lt|value"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|淡季",
      "T2|南宁市/桂林市|lt|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|淡季",
      "T2|南宁市/桂林市|lt|value"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|淡季",
      "T2|南宁市/桂林市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|淡季",
      "T2|南宁市/桂林市|lt|value"
    ]
  },
  "extra_keys": [
    "T2|桂林市/南宁市|lt|label"
  ],
  "missing_keys": []
}
```

### k30_seed1:B_04

```json
{
  "answer_id": "k30_seed1:B_04",
  "qid": "B_04",
  "category": "B",
  "source_tag": "k30_seed1",
  "level": "k30",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T2|北海市|low|value",
      "T1|北海市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|南宁市|high|value"
    ],
    "scorable_keys": [
      "T2|北海市|low|value",
      "T1|北海市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|南宁市|high|value"
    ],
    "comparison_keys": [
      "T2|北海市|low|value",
      "T1|北海市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|南宁市|high|value"
    ],
    "comparison_scorable_keys": [
      "T2|北海市|low|value",
      "T1|北海市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|南宁市|high|value"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|北海市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|南宁市|high|value",
      "T2|桂林市|low|label"
    ],
    "scorable_keys": [
      "T1|北海市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|南宁市|high|value",
      "T2|桂林市|low|label"
    ],
    "comparison_keys": [
      "T1|北海市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|南宁市|high|value",
      "T2|桂林市|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|北海市|None|label|次高峰",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|南宁市|high|value",
      "T2|桂林市|low|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|北海市/桂林市|lt|value",
    "T2|桂林市|low|label"
  ]
}
```

### k30_seed1:B_05

```json
{
  "answer_id": "k30_seed1:B_05",
  "qid": "B_05",
  "category": "B",
  "source_tag": "k30_seed1",
  "level": "k30",
  "ambiguous_count": 0,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T1|北海市|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T1|北海市|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T1|北海市|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T1|北海市|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|桂林市/北海市|lt|value",
      "T2|桂林市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|桂林市/北海市|lt|value",
      "T2|桂林市|low|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|桂林市/北海市|lt|value",
      "T2|桂林市/北海市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|桂林市/北海市|lt|value",
      "T2|桂林市/北海市|lt|label"
    ]
  },
  "extra_keys": [
    "T1|北海市|None|label|次高峰"
  ],
  "missing_keys": [
    "T2|桂林市/北海市|lt|label",
    "T2|桂林市/北海市|lt|value"
  ]
}
```

### k30_seed1:B_06

```json
{
  "answer_id": "k30_seed1:B_06",
  "qid": "B_06",
  "category": "B",
  "source_tag": "k30_seed1",
  "level": "k30",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|淡季",
      "T1|南宁市|None|label|次高峰",
      "T2|南宁市/北海市|lt|label",
      "T2|南宁市/桂林市|lt|label",
      "T1|南宁市|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|淡季",
      "T1|南宁市|None|label|次高峰",
      "T2|南宁市/北海市|lt|label",
      "T2|南宁市/桂林市|lt|label",
      "T1|南宁市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|淡季",
      "T1|南宁市|None|label|次高峰",
      "T2|南宁市/北海市|lt|label",
      "T2|南宁市/桂林市|lt|label",
      "T1|南宁市|None|label|淡季"
    ],
    "comparison_scorable_keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|淡季",
      "T1|南宁市|None|label|次高峰",
      "T2|南宁市/北海市|lt|label",
      "T2|南宁市/桂林市|lt|label",
      "T1|南宁市|None|label|淡季"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|淡季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value"
    ],
    "scorable_keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|淡季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value"
    ],
    "comparison_keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|淡季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value"
    ],
    "comparison_scorable_keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|淡季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value"
    ]
  },
  "extra_keys": [
    "T1|南宁市|None|label|淡季",
    "T2|南宁市/北海市|lt|label",
    "T2|南宁市/桂林市|lt|label"
  ],
  "missing_keys": [
    "T2|北海市|low|value"
  ]
}
```

### k30_seed1:B_07

```json
{
  "answer_id": "k30_seed1:B_07",
  "qid": "B_07",
  "category": "B",
  "source_tag": "k30_seed1",
  "level": "k30",
  "ambiguous_count": 2,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T2|南宁市|low|value",
      "T1|桂林市|None|label|平季",
      "T2|桂林市|low|value"
    ],
    "scorable_keys": [],
    "comparison_keys": [
      "T2|南宁市|low|value",
      "T1|桂林市|None|label|平季",
      "T2|桂林市|low|value"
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
    "T2|南宁市|low|value",
    "T2|桂林市|low|value"
  ],
  "missing_keys": []
}
```

### k30_seed1:B_08

```json
{
  "answer_id": "k30_seed1:B_08",
  "qid": "B_08",
  "category": "B",
  "source_tag": "k30_seed1",
  "level": "k30",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|平季",
      "T2|北海市|high|value",
      "T2|北海市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|平季",
      "T2|北海市|high|value",
      "T2|北海市|low|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|平季",
      "T2|桂林市/北海市|lt|value",
      "T2|北海市/桂林市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|平季",
      "T2|桂林市/北海市|lt|value",
      "T2|北海市/桂林市|lt|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|平季",
      "T2|北海市|low|label",
      "T2|北海市/桂林市|lt|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|平季",
      "T2|北海市|low|label",
      "T2|北海市/桂林市|lt|value"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|平季",
      "T2|北海市/桂林市|lt|label",
      "T2|北海市/桂林市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|平季",
      "T2|北海市/桂林市|lt|label",
      "T2|北海市/桂林市|lt|value"
    ]
  },
  "extra_keys": [
    "T2|桂林市/北海市|lt|value"
  ],
  "missing_keys": [
    "T2|北海市/桂林市|lt|value"
  ]
}
```

### k30_seed1:B_10

```json
{
  "answer_id": "k30_seed1:B_10",
  "qid": "B_10",
  "category": "B",
  "source_tag": "k30_seed1",
  "level": "k30",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|淡季",
      "T2|桂林市|high|value",
      "T2|南宁市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|淡季",
      "T2|桂林市|high|value",
      "T2|南宁市|low|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|淡季",
      "T2|南宁市/桂林市|lt|value",
      "T2|南宁市/桂林市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|淡季",
      "T2|南宁市/桂林市|lt|value",
      "T2|南宁市/桂林市|lt|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|淡季",
      "T2|南宁市|low|value",
      "T2|南宁市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|淡季",
      "T2|南宁市|low|value",
      "T2|南宁市|low|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|淡季",
      "T2|南宁市/桂林市|lt|value",
      "T2|南宁市/桂林市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|淡季",
      "T2|南宁市/桂林市|lt|value",
      "T2|南宁市/桂林市|lt|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### k30_seed1:B_13

```json
{
  "answer_id": "k30_seed1:B_13",
  "qid": "B_13",
  "category": "B",
  "source_tag": "k30_seed1",
  "level": "k30",
  "ambiguous_count": 2,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|南宁市|None|label|淡季",
      "T1|南宁市|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|淡季",
      "T1|南宁市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|淡季",
      "T1|南宁市|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|淡季",
      "T1|南宁市|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|南宁市|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|淡季"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|淡季"
    ]
  },
  "extra_keys": [
    "T1|南宁市|None|label|高峰期"
  ],
  "missing_keys": []
}
```

### k30_seed1:B_15

```json
{
  "answer_id": "k30_seed1:B_15",
  "qid": "B_15",
  "category": "B",
  "source_tag": "k30_seed1",
  "level": "k30",
  "ambiguous_count": 1,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|桂林市|high|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|南宁市/桂林市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|南宁市|low|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|南宁市/桂林市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "extra_keys": [
    "T2|南宁市/桂林市|lt|label"
  ],
  "missing_keys": [
    "T2|南宁市/桂林市|lt|value"
  ]
}
```

### k30_seed1:B_17

```json
{
  "answer_id": "k30_seed1:B_17",
  "qid": "B_17",
  "category": "B",
  "source_tag": "k30_seed1",
  "level": "k30",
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
  "missing_keys": [
    "T2|桂林市/南宁市|lt|label"
  ]
}
```

### k30_seed1:B_18

```json
{
  "answer_id": "k30_seed1:B_18",
  "qid": "B_18",
  "category": "B",
  "source_tag": "k30_seed1",
  "level": "k30",
  "ambiguous_count": 0,
  "extractor": {
    "status": "near_tie_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|南宁市|low|value",
      "T1|桂林市|None|label|淡季",
      "T2|南宁市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|南宁市/桂林市|lt|value",
      "T1|桂林市|None|label|淡季",
      "T2|南宁市/桂林市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|淡季"
    ]
  },
  "gold": {
    "status": "near_tie_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|淡季",
      "T2|南宁市|low|value",
      "T2|南宁市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|淡季",
      "T2|南宁市/桂林市|lt|value",
      "T2|南宁市/桂林市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|淡季"
    ]
  },
  "extra_keys": [
    "T1|桂林市|None|label|淡季",
    "T2|桂林市/南宁市|lt|value"
  ],
  "missing_keys": []
}
```

### k30_seed1:B_22

```json
{
  "answer_id": "k30_seed1:B_22",
  "qid": "B_22",
  "category": "B",
  "source_tag": "k30_seed1",
  "level": "k30",
  "ambiguous_count": 1,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|北海市|None|label|淡季"
    ],
    "scorable_keys": [],
    "comparison_keys": [
      "T1|北海市|None|label|淡季"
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
    "T1|北海市|None|label|淡季"
  ],
  "missing_keys": []
}
```

### k30_seed1:B_23

```json
{
  "answer_id": "k30_seed1:B_23",
  "qid": "B_23",
  "category": "B",
  "source_tag": "k30_seed1",
  "level": "k30",
  "ambiguous_count": 0,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|桂林市|high|value",
      "T2|北海市|high|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|北海市/桂林市|lt|value",
      "T2|桂林市/北海市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|北海市|low|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|北海市/桂林市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "extra_keys": [
    "T2|桂林市/北海市|lt|label"
  ],
  "missing_keys": []
}
```

### k30_seed1:C_02

```json
{
  "answer_id": "k30_seed1:C_02",
  "qid": "C_02",
  "category": "C",
  "source_tag": "k30_seed1",
  "level": "k30",
  "ambiguous_count": 0,
  "extractor": {
    "status": "near_tie_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T2|7/8|lt|value",
      "T2|8|high|value"
    ],
    "scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T2|7/8|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "near_tie_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T2|7/8|lt|value",
      "T2|7|low|label"
    ],
    "scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T2|7/8|lt|value",
      "T2|7/8|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|7/8|lt|label"
  ]
}
```

### k30_seed1:C_08

```json
{
  "answer_id": "k30_seed1:C_08",
  "qid": "C_08",
  "category": "C",
  "source_tag": "k30_seed1",
  "level": "k30",
  "ambiguous_count": 0,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|8|None|label|高峰期",
      "T1|10|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|8|None|label|高峰期",
      "T1|10|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|8|None|label|高峰期",
      "T1|10|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|高峰期",
      "T1|10|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|8|None|label|高峰期",
      "T1|10|None|label|次高峰",
      "T2|10/8|lt|value"
    ],
    "scorable_keys": [
      "T1|8|None|label|高峰期",
      "T1|10|None|label|次高峰",
      "T2|10/8|lt|value"
    ],
    "comparison_keys": [
      "T1|8|None|label|高峰期",
      "T1|10|None|label|次高峰",
      "T2|10/8|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|高峰期",
      "T1|10|None|label|次高峰",
      "T2|10/8|lt|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|10/8|lt|value"
  ]
}
```

### k30_seed1:C_11

```json
{
  "answer_id": "k30_seed1:C_11",
  "qid": "C_11",
  "category": "C",
  "source_tag": "k30_seed1",
  "level": "k30",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|9|None|label|平季"
    ],
    "scorable_keys": [
      "T1|9|None|label|平季"
    ],
    "comparison_keys": [
      "T1|9|None|label|平季"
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
  "extra_keys": [],
  "missing_keys": [
    "T2|9/4|lt|label"
  ]
}
```

### k30_seed1:C_12

```json
{
  "answer_id": "k30_seed1:C_12",
  "qid": "C_12",
  "category": "C",
  "source_tag": "k30_seed1",
  "level": "k30",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|平季",
      "T2|10|high|value",
      "T2|10/8|lt|value",
      "T2|8/10|lt|label",
      "T2|8|low|value",
      "T2|10|low|label",
      "T2|8|high|value"
    ],
    "scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|平季",
      "T2|10|high|value",
      "T2|10/8|lt|value",
      "T2|8/10|lt|label",
      "T2|8|low|value",
      "T2|10|low|label",
      "T2|8|high|value"
    ],
    "comparison_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|平季",
      "T2|8/10|lt|value",
      "T2|10/8|lt|value",
      "T2|8/10|lt|label",
      "T2|10/8|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|平季",
      "T2|8/10|lt|value",
      "T2|10/8|lt|value",
      "T2|8/10|lt|label",
      "T2|10/8|lt|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|平季",
      "T2|10/8|lt|value",
      "T2|10|low|label"
    ],
    "scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|平季",
      "T2|10/8|lt|value",
      "T2|10|low|label"
    ],
    "comparison_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|平季",
      "T2|10/8|lt|value",
      "T2|10/8|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|平季",
      "T2|10/8|lt|value",
      "T2|10/8|lt|label"
    ]
  },
  "extra_keys": [
    "T2|8/10|lt|label",
    "T2|8/10|lt|value"
  ],
  "missing_keys": []
}
```

### k30_seed1:C_13

```json
{
  "answer_id": "k30_seed1:C_13",
  "qid": "C_13",
  "category": "C",
  "source_tag": "k30_seed1",
  "level": "k30",
  "ambiguous_count": 1,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|6|None|label|次高峰",
      "T2|2|low|value"
    ],
    "scorable_keys": [
      "T1|6|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|6|None|label|次高峰",
      "T2|2/6|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|6|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|6|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|6|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|6|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|6|None|label|次高峰"
    ]
  },
  "extra_keys": [
    "T2|2/6|lt|value"
  ],
  "missing_keys": []
}
```

### k30_seed1:C_15

```json
{
  "answer_id": "k30_seed1:C_15",
  "qid": "C_15",
  "category": "C",
  "source_tag": "k30_seed1",
  "level": "k30",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|3|None|label|淡季",
      "T4|3|low|label",
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|3|None|label|淡季",
      "T4|3|low|label",
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|3|None|label|淡季",
      "T4|3|low|label",
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|3|None|label|淡季",
      "T4|3|low|label",
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|3|None|label|淡季",
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T4|3|low|label",
      "T4|8|high|label",
      "T4|7|low|label"
    ],
    "scorable_keys": [
      "T1|3|None|label|淡季",
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T4|3|low|label",
      "T4|8|high|label",
      "T4|7|low|label"
    ],
    "comparison_keys": [
      "T1|3|None|label|淡季",
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T4|3|low|label",
      "T4|8|high|label",
      "T4|7|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|3|None|label|淡季",
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T4|3|low|label",
      "T4|8|high|label",
      "T4|7|low|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T4|7|low|label",
    "T4|8|high|label"
  ]
}
```

### k30_seed1:C_17

```json
{
  "answer_id": "k30_seed1:C_17",
  "qid": "C_17",
  "category": "C",
  "source_tag": "k30_seed1",
  "level": "k30",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T2|8/5|lt|value",
      "T4|5|high|label",
      "T1|5|None|label|平季",
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期"
    ],
    "scorable_keys": [
      "T2|8/5|lt|value",
      "T4|5|high|label",
      "T1|5|None|label|平季",
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期"
    ],
    "comparison_keys": [
      "T2|8/5|lt|value",
      "T4|5|high|label",
      "T1|5|None|label|平季",
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T2|8/5|lt|value",
      "T4|5|high|label",
      "T1|5|None|label|平季",
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|5|None|label|平季",
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T4|5|low|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ],
    "scorable_keys": [
      "T1|5|None|label|平季",
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T4|5|low|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ],
    "comparison_keys": [
      "T1|5|None|label|平季",
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T4|5|low|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|5|None|label|平季",
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T4|5|low|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ]
  },
  "extra_keys": [
    "T2|8/5|lt|value",
    "T4|5|high|label"
  ],
  "missing_keys": [
    "T4|5|low|label",
    "T4|7|high|label",
    "T4|8|high|label"
  ]
}
```

### k30_seed1:C_18

```json
{
  "answer_id": "k30_seed1:C_18",
  "qid": "C_18",
  "category": "C",
  "source_tag": "k30_seed1",
  "level": "k30",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|1|None|label|平季",
      "T1|9|None|label|平季",
      "T1|3|None|label|次高峰",
      "T4|1|low|label",
      "T4|9|low|label",
      "T1|9|None|label|淡季",
      "T1|3|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|1|None|label|平季",
      "T1|9|None|label|平季",
      "T1|3|None|label|次高峰",
      "T4|1|low|label",
      "T4|9|low|label",
      "T1|9|None|label|淡季",
      "T1|3|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|1|None|label|平季",
      "T1|9|None|label|平季",
      "T1|3|None|label|次高峰",
      "T4|1|low|label",
      "T4|9|low|label",
      "T1|9|None|label|淡季",
      "T1|3|None|label|淡季"
    ],
    "comparison_scorable_keys": [
      "T1|1|None|label|平季",
      "T1|9|None|label|平季",
      "T1|3|None|label|次高峰",
      "T4|1|low|label",
      "T4|9|low|label",
      "T1|9|None|label|淡季",
      "T1|3|None|label|淡季"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|1|None|label|平季",
      "T1|9|None|label|平季",
      "T1|3|None|label|次高峰",
      "T4|1|low|label",
      "T4|9|low|label",
      "T4|3|high|label"
    ],
    "scorable_keys": [
      "T1|1|None|label|平季",
      "T1|9|None|label|平季",
      "T1|3|None|label|次高峰",
      "T4|1|low|label",
      "T4|9|low|label",
      "T4|3|high|label"
    ],
    "comparison_keys": [
      "T1|1|None|label|平季",
      "T1|9|None|label|平季",
      "T1|3|None|label|次高峰",
      "T4|1|low|label",
      "T4|9|low|label",
      "T4|3|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|1|None|label|平季",
      "T1|9|None|label|平季",
      "T1|3|None|label|次高峰",
      "T4|1|low|label",
      "T4|9|low|label",
      "T4|3|high|label"
    ]
  },
  "extra_keys": [
    "T1|3|None|label|淡季",
    "T1|9|None|label|淡季"
  ],
  "missing_keys": [
    "T4|3|high|label"
  ]
}
```

### k30_seed1:C_19

```json
{
  "answer_id": "k30_seed1:C_19",
  "qid": "C_19",
  "category": "C",
  "source_tag": "k30_seed1",
  "level": "k30",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|次高峰",
      "T1|7|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|次高峰",
      "T1|7|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|次高峰",
      "T1|7|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|次高峰",
      "T1|7|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|4|high|label",
      "T4|5|low|label",
      "T4|7|high|label"
    ],
    "scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|4|high|label",
      "T4|5|low|label",
      "T4|7|high|label"
    ],
    "comparison_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|4|high|label",
      "T4|5|low|label",
      "T4|7|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|4|high|label",
      "T4|5|low|label",
      "T4|7|high|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T4|4|high|label",
    "T4|5|low|label",
    "T4|7|high|label"
  ]
}
```

### k70_seed1:B_03

```json
{
  "answer_id": "k70_seed1:B_03",
  "qid": "B_03",
  "category": "B",
  "source_tag": "k70_seed1",
  "level": "k70",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|淡季",
      "T2|南宁市|low|value",
      "T2|桂林市|low|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|淡季",
      "T2|南宁市|low|value",
      "T2|桂林市|low|value"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|淡季",
      "T2|南宁市/桂林市|lt|value",
      "T2|桂林市/南宁市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|淡季",
      "T2|南宁市/桂林市|lt|value",
      "T2|桂林市/南宁市|lt|value"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|淡季",
      "T2|南宁市/桂林市|lt|value",
      "T2|南宁市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|淡季",
      "T2|南宁市/桂林市|lt|value",
      "T2|南宁市|low|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|淡季",
      "T2|南宁市/桂林市|lt|value",
      "T2|南宁市/桂林市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|淡季",
      "T2|南宁市/桂林市|lt|value",
      "T2|南宁市/桂林市|lt|label"
    ]
  },
  "extra_keys": [
    "T2|桂林市/南宁市|lt|value"
  ],
  "missing_keys": [
    "T2|南宁市/桂林市|lt|label"
  ]
}
```

### k70_seed1:B_04

```json
{
  "answer_id": "k70_seed1:B_04",
  "qid": "B_04",
  "category": "B",
  "source_tag": "k70_seed1",
  "level": "k70",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T2|桂林市|low|value",
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|平季",
      "T1|南宁市|None|label|高峰期",
      "T2|桂林市|high|value"
    ],
    "scorable_keys": [
      "T2|桂林市|low|value",
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|平季",
      "T1|南宁市|None|label|高峰期",
      "T2|桂林市|high|value"
    ],
    "comparison_keys": [
      "T2|桂林市|low|value",
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|平季",
      "T1|南宁市|None|label|高峰期",
      "T2|桂林市|high|value"
    ],
    "comparison_scorable_keys": [
      "T2|桂林市|low|value",
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|平季",
      "T1|南宁市|None|label|高峰期",
      "T2|桂林市|high|value"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|平季",
      "T1|南宁市|None|label|高峰期",
      "T2|桂林市|low|value",
      "T2|北海市|low|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|平季",
      "T1|南宁市|None|label|高峰期",
      "T2|桂林市|low|value",
      "T2|北海市|low|value"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|平季",
      "T1|南宁市|None|label|高峰期",
      "T2|桂林市|low|value",
      "T2|北海市|low|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|平季",
      "T1|南宁市|None|label|高峰期",
      "T2|桂林市|low|value",
      "T2|北海市|low|value"
    ]
  },
  "extra_keys": [
    "T2|桂林市|high|value"
  ],
  "missing_keys": [
    "T2|北海市|low|value"
  ]
}
```

### k70_seed1:B_05

```json
{
  "answer_id": "k70_seed1:B_05",
  "qid": "B_05",
  "category": "B",
  "source_tag": "k70_seed1",
  "level": "k70",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|次高峰",
      "T2|桂林市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|次高峰",
      "T2|桂林市|low|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|次高峰",
      "T2|桂林市/北海市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|次高峰",
      "T2|桂林市/北海市|lt|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|次高峰",
      "T2|桂林市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|次高峰",
      "T2|桂林市|low|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|次高峰",
      "T2|桂林市/北海市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|次高峰",
      "T2|桂林市/北海市|lt|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### k70_seed1:B_06

```json
{
  "answer_id": "k70_seed1:B_06",
  "qid": "B_06",
  "category": "B",
  "source_tag": "k70_seed1",
  "level": "k70",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|淡季",
      "T2|北海市/桂林市|lt|label",
      "T2|桂林市|low|label",
      "T2|南宁市|high|value"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|淡季",
      "T2|北海市/桂林市|lt|label",
      "T2|桂林市|low|label",
      "T2|南宁市|high|value"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|淡季",
      "T2|北海市/桂林市|lt|label",
      "T2|桂林市|low|label",
      "T2|南宁市|high|value"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|淡季",
      "T2|北海市/桂林市|lt|label",
      "T2|桂林市|low|label",
      "T2|南宁市|high|value"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|淡季",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label",
      "T2|南宁市|high|value",
      "T2|北海市|low|value"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|淡季",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label",
      "T2|南宁市|high|value",
      "T2|北海市|low|value"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|淡季",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label",
      "T2|南宁市|high|value",
      "T2|北海市|low|value"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|淡季",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label",
      "T2|南宁市|high|value",
      "T2|北海市|low|value"
    ]
  },
  "extra_keys": [
    "T2|北海市/桂林市|lt|label"
  ],
  "missing_keys": [
    "T2|北海市|low|value",
    "T2|桂林市|low|value"
  ]
}
```

### k70_seed1:B_07

```json
{
  "answer_id": "k70_seed1:B_07",
  "qid": "B_07",
  "category": "B",
  "source_tag": "k70_seed1",
  "level": "k70",
  "ambiguous_count": 2,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|平季",
      "T2|北海市|low|value"
    ],
    "scorable_keys": [],
    "comparison_keys": [
      "T1|桂林市|None|label|平季",
      "T2|北海市|low|value"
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
    "T2|北海市|low|value"
  ],
  "missing_keys": []
}
```

### k70_seed1:B_08

```json
{
  "answer_id": "k70_seed1:B_08",
  "qid": "B_08",
  "category": "B",
  "source_tag": "k70_seed1",
  "level": "k70",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季",
      "T2|北海市|low|value",
      "T2|北海市|low|label",
      "T2|北海市|high|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季",
      "T2|北海市|low|value",
      "T2|北海市|low|label",
      "T2|北海市|high|value"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/桂林市|lt|label",
      "T2|桂林市/北海市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/桂林市|lt|label",
      "T2|桂林市/北海市|lt|value"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季",
      "T2|北海市|low|value",
      "T2|北海市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季",
      "T2|北海市|low|value",
      "T2|北海市|low|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/桂林市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|淡季",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/桂林市|lt|label"
    ]
  },
  "extra_keys": [
    "T2|桂林市/北海市|lt|value"
  ],
  "missing_keys": []
}
```

### k70_seed1:B_10

```json
{
  "answer_id": "k70_seed1:B_10",
  "qid": "B_10",
  "category": "B",
  "source_tag": "k70_seed1",
  "level": "k70",
  "ambiguous_count": 0,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|淡季"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|淡季"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|淡季",
      "T2|桂林市|low|value",
      "T2|南宁市|low|value",
      "T2|南宁市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|淡季",
      "T2|桂林市|low|value",
      "T2|南宁市|low|value",
      "T2|南宁市|low|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|南宁市/桂林市|lt|value",
      "T2|南宁市/桂林市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|南宁市/桂林市|lt|value",
      "T2|南宁市/桂林市|lt|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|南宁市/桂林市|lt|label",
    "T2|南宁市/桂林市|lt|value",
    "T2|桂林市/南宁市|lt|value"
  ]
}
```

### k70_seed1:B_13

```json
{
  "answer_id": "k70_seed1:B_13",
  "qid": "B_13",
  "category": "B",
  "source_tag": "k70_seed1",
  "level": "k70",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|淡季"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|淡季"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|平季"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|平季"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|平季"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|平季"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### k70_seed1:B_15

```json
{
  "answer_id": "k70_seed1:B_15",
  "qid": "B_15",
  "category": "B",
  "source_tag": "k70_seed1",
  "level": "k70",
  "ambiguous_count": 2,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|桂林市|high|label",
      "T2|南宁市|high|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|南宁市/桂林市|lt|label",
      "T2|桂林市/南宁市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "extra_keys": [
    "T2|南宁市/桂林市|lt|label",
    "T2|桂林市/南宁市|lt|label"
  ],
  "missing_keys": []
}
```

### k70_seed1:B_17

```json
{
  "answer_id": "k70_seed1:B_17",
  "qid": "B_17",
  "category": "B",
  "source_tag": "k70_seed1",
  "level": "k70",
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

### k70_seed1:B_18

```json
{
  "answer_id": "k70_seed1:B_18",
  "qid": "B_18",
  "category": "B",
  "source_tag": "k70_seed1",
  "level": "k70",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|平季",
      "T2|桂林市|high|value",
      "T2|南宁市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|平季",
      "T2|桂林市|high|value",
      "T2|南宁市|low|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|平季",
      "T2|南宁市/桂林市|lt|value",
      "T2|南宁市/桂林市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|平季",
      "T2|南宁市/桂林市|lt|value",
      "T2|南宁市/桂林市|lt|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|平季",
      "T2|南宁市|low|label",
      "T2|南宁市|low|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|平季",
      "T2|南宁市|low|label",
      "T2|南宁市|low|value"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|平季",
      "T2|南宁市/桂林市|lt|label",
      "T2|南宁市/桂林市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|平季",
      "T2|南宁市/桂林市|lt|label",
      "T2|南宁市/桂林市|lt|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### k70_seed1:B_22

```json
{
  "answer_id": "k70_seed1:B_22",
  "qid": "B_22",
  "category": "B",
  "source_tag": "k70_seed1",
  "level": "k70",
  "ambiguous_count": 3,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|北海市|None|label|平季"
    ],
    "scorable_keys": [],
    "comparison_keys": [
      "T1|北海市|None|label|平季"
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
    "T1|北海市|None|label|平季"
  ],
  "missing_keys": []
}
```

### k70_seed1:B_23

```json
{
  "answer_id": "k70_seed1:B_23",
  "qid": "B_23",
  "category": "B",
  "source_tag": "k70_seed1",
  "level": "k70",
  "ambiguous_count": 1,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|桂林市|high|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|北海市/桂林市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|北海市|low|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T2|北海市/桂林市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### k70_seed1:C_02

```json
{
  "answer_id": "k70_seed1:C_02",
  "qid": "C_02",
  "category": "C",
  "source_tag": "k70_seed1",
  "level": "k70",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|7|None|label|次高峰",
      "T1|8|None|label|次高峰",
      "T2|7/8|lt|value",
      "T2|8/7|lt|value",
      "T2|8|high|value",
      "T1|8|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|7|None|label|次高峰",
      "T1|8|None|label|次高峰",
      "T2|7/8|lt|value",
      "T2|8/7|lt|value",
      "T2|8|high|value",
      "T1|8|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|7|None|label|次高峰",
      "T1|8|None|label|次高峰",
      "T2|7/8|lt|value",
      "T2|8/7|lt|value",
      "T1|8|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|次高峰",
      "T1|8|None|label|次高峰",
      "T2|7/8|lt|value",
      "T2|8/7|lt|value",
      "T1|8|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|7|None|label|次高峰",
      "T1|8|None|label|次高峰",
      "T2|7/8|lt|value"
    ],
    "scorable_keys": [
      "T1|7|None|label|次高峰",
      "T1|8|None|label|次高峰",
      "T2|7/8|lt|value"
    ],
    "comparison_keys": [
      "T1|7|None|label|次高峰",
      "T1|8|None|label|次高峰",
      "T2|7/8|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|次高峰",
      "T1|8|None|label|次高峰",
      "T2|7/8|lt|value"
    ]
  },
  "extra_keys": [
    "T1|8|None|label|高峰期",
    "T2|8/7|lt|value"
  ],
  "missing_keys": []
}
```

### k70_seed1:C_08

```json
{
  "answer_id": "k70_seed1:C_08",
  "qid": "C_08",
  "category": "C",
  "source_tag": "k70_seed1",
  "level": "k70",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|平季",
      "T2|8/10|lt|label",
      "T2|8|low|label",
      "T1|8|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|平季",
      "T2|8/10|lt|label",
      "T2|8|low|label",
      "T1|8|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|平季",
      "T2|8/10|lt|label",
      "T1|8|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|平季",
      "T2|8/10|lt|label",
      "T1|8|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|平季",
      "T2|10|low|value",
      "T2|10|low|label"
    ],
    "scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|平季",
      "T2|10|low|value",
      "T2|10|low|label"
    ],
    "comparison_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|平季",
      "T2|10/8|lt|value",
      "T2|10/8|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|平季",
      "T2|10/8|lt|value",
      "T2|10/8|lt|label"
    ]
  },
  "extra_keys": [
    "T1|8|None|label|高峰期",
    "T2|8/10|lt|label"
  ],
  "missing_keys": [
    "T2|10/8|lt|label",
    "T2|10/8|lt|value"
  ]
}
```

### k70_seed1:C_11

```json
{
  "answer_id": "k70_seed1:C_11",
  "qid": "C_11",
  "category": "C",
  "source_tag": "k70_seed1",
  "level": "k70",
  "ambiguous_count": 2,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|9|None|label|平季",
      "T2|9|high|value",
      "T2|9|low|label",
      "T2|4|high|value"
    ],
    "scorable_keys": [
      "T1|9|None|label|平季"
    ],
    "comparison_keys": [
      "T1|9|None|label|平季",
      "T2|4/9|lt|value",
      "T2|9/4|lt|label",
      "T2|9/4|lt|value"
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
    "T2|4/9|lt|value",
    "T2|9/4|lt|value"
  ],
  "missing_keys": []
}
```

### k70_seed1:C_12

```json
{
  "answer_id": "k70_seed1:C_12",
  "qid": "C_12",
  "category": "C",
  "source_tag": "k70_seed1",
  "level": "k70",
  "ambiguous_count": 0,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|8|None|label|平季",
      "T1|10|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|8|None|label|平季",
      "T1|10|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|8|None|label|平季",
      "T1|10|None|label|淡季"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|平季",
      "T1|10|None|label|淡季"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|8|None|label|平季",
      "T1|10|None|label|淡季",
      "T2|10/8|lt|value",
      "T2|10|low|label"
    ],
    "scorable_keys": [
      "T1|8|None|label|平季",
      "T1|10|None|label|淡季",
      "T2|10/8|lt|value",
      "T2|10|low|label"
    ],
    "comparison_keys": [
      "T1|8|None|label|平季",
      "T1|10|None|label|淡季",
      "T2|10/8|lt|value",
      "T2|10/8|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|平季",
      "T1|10|None|label|淡季",
      "T2|10/8|lt|value",
      "T2|10/8|lt|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|10/8|lt|label",
    "T2|10/8|lt|value"
  ]
}
```

### k70_seed1:C_13

```json
{
  "answer_id": "k70_seed1:C_13",
  "qid": "C_13",
  "category": "C",
  "source_tag": "k70_seed1",
  "level": "k70",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|2|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T2|6|low|label",
      "T2|2|high|value"
    ],
    "scorable_keys": [
      "T1|2|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T2|6|low|label",
      "T2|2|high|value"
    ],
    "comparison_keys": [
      "T1|2|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T2|6/2|lt|label",
      "T2|6/2|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|2|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T2|6/2|lt|label",
      "T2|6/2|lt|value"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|2|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T2|6/2|lt|value",
      "T2|6|low|label"
    ],
    "scorable_keys": [
      "T1|2|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T2|6/2|lt|value",
      "T2|6|low|label"
    ],
    "comparison_keys": [
      "T1|2|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T2|6/2|lt|value",
      "T2|6/2|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|2|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T2|6/2|lt|value",
      "T2|6/2|lt|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### k70_seed1:C_15

```json
{
  "answer_id": "k70_seed1:C_15",
  "qid": "C_15",
  "category": "C",
  "source_tag": "k70_seed1",
  "level": "k70",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|12|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|12|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|12|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|12|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|12|None|label|高峰期",
      "T4|3|low|label",
      "T4|6|low|label"
    ],
    "scorable_keys": [
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|12|None|label|高峰期",
      "T4|3|low|label",
      "T4|6|low|label"
    ],
    "comparison_keys": [
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|12|None|label|高峰期",
      "T4|3|low|label",
      "T4|6|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|12|None|label|高峰期",
      "T4|3|low|label",
      "T4|6|low|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T4|3|low|label",
    "T4|6|low|label"
  ]
}
```

### k70_seed1:C_17

```json
{
  "answer_id": "k70_seed1:C_17",
  "qid": "C_17",
  "category": "C",
  "source_tag": "k70_seed1",
  "level": "k70",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|5|None|label|淡季",
      "T1|2|None|label|高峰期",
      "T1|12|None|label|高峰期",
      "T2|12/5|lt|value",
      "T4|12|low|label"
    ],
    "scorable_keys": [
      "T1|5|None|label|淡季",
      "T1|2|None|label|高峰期",
      "T1|12|None|label|高峰期",
      "T2|12/5|lt|value",
      "T4|12|low|label"
    ],
    "comparison_keys": [
      "T1|5|None|label|淡季",
      "T1|2|None|label|高峰期",
      "T1|12|None|label|高峰期",
      "T2|12/5|lt|value",
      "T4|12|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|5|None|label|淡季",
      "T1|2|None|label|高峰期",
      "T1|12|None|label|高峰期",
      "T2|12/5|lt|value",
      "T4|12|low|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|5|None|label|淡季",
      "T1|2|None|label|高峰期",
      "T1|12|None|label|高峰期",
      "T4|5|low|label"
    ],
    "scorable_keys": [
      "T1|5|None|label|淡季",
      "T1|2|None|label|高峰期",
      "T1|12|None|label|高峰期",
      "T4|5|low|label"
    ],
    "comparison_keys": [
      "T1|5|None|label|淡季",
      "T1|2|None|label|高峰期",
      "T1|12|None|label|高峰期",
      "T4|5|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|5|None|label|淡季",
      "T1|2|None|label|高峰期",
      "T1|12|None|label|高峰期",
      "T4|5|low|label"
    ]
  },
  "extra_keys": [
    "T2|12/5|lt|value",
    "T4|12|low|label"
  ],
  "missing_keys": [
    "T4|5|low|label"
  ]
}
```

### k70_seed1:C_18

```json
{
  "answer_id": "k70_seed1:C_18",
  "qid": "C_18",
  "category": "C",
  "source_tag": "k70_seed1",
  "level": "k70",
  "ambiguous_count": 3,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|2|None|label|平季",
      "T1|7|None|label|平季",
      "T1|9|None|label|淡季",
      "T1|9|None|label|平季",
      "T4|9|low|label",
      "T4|2|low|label"
    ],
    "scorable_keys": [
      "T1|2|None|label|平季",
      "T1|7|None|label|平季",
      "T1|9|None|label|淡季",
      "T1|9|None|label|平季",
      "T4|9|low|label",
      "T4|2|low|label"
    ],
    "comparison_keys": [
      "T1|2|None|label|平季",
      "T1|7|None|label|平季",
      "T1|9|None|label|淡季",
      "T1|9|None|label|平季",
      "T4|9|low|label",
      "T4|2|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|2|None|label|平季",
      "T1|7|None|label|平季",
      "T1|9|None|label|淡季",
      "T1|9|None|label|平季",
      "T4|9|low|label",
      "T4|2|low|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|2|None|label|平季",
      "T4|2|low|label",
      "T4|7|low|label",
      "T4|9|low|label"
    ],
    "scorable_keys": [
      "T1|2|None|label|平季",
      "T4|2|low|label",
      "T4|7|low|label",
      "T4|9|low|label"
    ],
    "comparison_keys": [
      "T1|2|None|label|平季",
      "T4|2|low|label",
      "T4|7|low|label",
      "T4|9|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|2|None|label|平季",
      "T4|2|low|label",
      "T4|7|low|label",
      "T4|9|low|label"
    ]
  },
  "extra_keys": [
    "T1|7|None|label|平季",
    "T1|9|None|label|平季",
    "T1|9|None|label|淡季"
  ],
  "missing_keys": [
    "T4|7|low|label"
  ]
}
```

### k70_seed1:C_19

```json
{
  "answer_id": "k70_seed1:C_19",
  "qid": "C_19",
  "category": "C",
  "source_tag": "k70_seed1",
  "level": "k70",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|4|None|label|高峰期",
      "T1|7|None|label|高峰期",
      "T1|11|None|label|次高峰",
      "T2|7/4|lt|value"
    ],
    "scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|7|None|label|高峰期",
      "T1|11|None|label|次高峰",
      "T2|7/4|lt|value"
    ],
    "comparison_keys": [
      "T1|4|None|label|高峰期",
      "T1|7|None|label|高峰期",
      "T1|11|None|label|次高峰",
      "T2|7/4|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|7|None|label|高峰期",
      "T1|11|None|label|次高峰",
      "T2|7/4|lt|value"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|4|None|label|高峰期",
      "T1|7|None|label|高峰期",
      "T1|11|None|label|次高峰",
      "T4|11|low|label",
      "T4|4|high|label",
      "T2|7/4|lt|value"
    ],
    "scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|7|None|label|高峰期",
      "T1|11|None|label|次高峰",
      "T4|11|low|label",
      "T4|4|high|label",
      "T2|7/4|lt|value"
    ],
    "comparison_keys": [
      "T1|4|None|label|高峰期",
      "T1|7|None|label|高峰期",
      "T1|11|None|label|次高峰",
      "T4|11|low|label",
      "T4|4|high|label",
      "T2|7/4|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|7|None|label|高峰期",
      "T1|11|None|label|次高峰",
      "T4|11|low|label",
      "T4|4|high|label",
      "T2|7/4|lt|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T4|11|low|label",
    "T4|4|high|label"
  ]
}
```

