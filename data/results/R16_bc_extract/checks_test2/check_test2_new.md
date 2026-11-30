# R16 B/C 抽取校验：test2 / new

总通过：False

## 输入与口径

```json
{
  "set": "test2",
  "tag": "new",
  "system": "SystemC_CA_ForecastRAG",
  "two_entity_equivalence": true,
  "generated_at": "2026-10-11T04:52:08.886361+00:00",
  "extractor": {
    "path": "/root/autodl-tmp/rag_prototype/17_da_extract.py",
    "sha256": "d9b7c9d57d57d6973feb0a1c792236fa7e6af0169bf0d9f00b3c71851b4de4f1"
  },
  "gold": {
    "path": "/root/autodl-tmp/rag_prototype/data/results/R16_bc_extract/gold_v2/test2.jsonl",
    "sha256": "5d67525b51596809656024d32d489b7bf696a5beb1ad33bdd747e28fcd8eca0c"
  },
  "packets": {
    "path": "/root/autodl-tmp/rag_prototype/data/results/R16_bc_extract/packets/test2.jsonl",
    "sha256": "91eebbe3d6f33206938aba41207a8ddba0e9b83008880dec177bd5a35b7af732"
  },
  "packets_md": {
    "path": "/root/autodl-tmp/rag_prototype/data/results/R16_bc_extract/packets/test2.md",
    "sha256": "b2bcf38889265165d5009c851c65d60f197dcb485e22160b4e1dd155b9d73be3"
  },
  "inputs": {
    "path": "/root/autodl-tmp/rag_prototype/data/results/R16_bc_extract/packets/test2_inputs.json",
    "sha256": "be2a1bfe23ac85b0418505fbd914cb6404a69f5dd823556350003208b93cfa5f"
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
| P | 0.9882352941176471 | 168/170 | 20 | 0.0058823529411764705 | >= 0.9 | True |  |
| agreement_aligned_clean | 0.875 | 35/40 | 14 | 0.025 | >= 0.9 | False |  |
| B_paired_delta_DA_clean | 0.058823529411764705 | 1/17 | 6 | 0.058823529411764705 | abs<= 0.05 | False |  |
| B_ok_retention | 0.7727272727272727 | 17/22 | 6 | 0.045454545454545456 | >= 0.7 | True |  |
| C_paired_delta_DA_clean | 0.08695652173913043 | 2/23 | 8 | 0.043478260869565216 | abs<= 0.05 | False |  |
| C_ok_retention | 0.8846153846153846 | 23/26 | 8 | 0.038461538461538464 | >= 0.7 | True |  |

## overall

回答数 88；独立题数 22；ambiguous 条数 79。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 0.9882352941176471 | 168 | 170 | 20 | 0.0058823529411764705 |  |
| R | 0.65625 | 168 | 256 | 21 | 0.00390625 |  |
| relaxed_P | 0.9882352941176471 | 168 | 170 | 20 | 0.0058823529411764705 |  |
| semantic_P | 0.9714285714285714 | 170 | 175 | 20 | 0.005714285714285714 |  |
| semantic_R | 0.6137184115523465 | 170 | 277 | 21 | 0.0036101083032490976 |  |
| semantic_by_type/T1/P | 1.0 | 108 | 108 | 20 | 0.009259259259259259 |  |
| semantic_by_type/T1/R | 0.7152317880794702 | 108 | 151 | 21 | 0.006622516556291391 |  |
| semantic_by_type/T2/P | 0.9090909090909091 | 40 | 44 | 13 | 0.022727272727272728 |  |
| semantic_by_type/T2/R | 0.449438202247191 | 40 | 89 | 19 | 0.011235955056179775 |  |
| semantic_by_type/T3/P | 1.0 | 1 | 1 | 1 | 1.0 |  |
| semantic_by_type/T3/R | 0.5 | 1 | 2 | 2 | 0.5 |  |
| semantic_by_type/T4/P | 0.9545454545454546 | 21 | 22 | 4 | 0.045454545454545456 |  |
| semantic_by_type/T4/R | 0.6 | 21 | 35 | 4 | 0.02857142857142857 |  |
| ok_retention | 0.8333333333333334 | 40 | 48 | 14 | 0.020833333333333332 |  |
| dropped_gold_DA_clean | 0.25 | 2 | 8 | 6 | 0.125 |  |
| coverage/gold | 0.5454545454545454 | 48 | 88 | 22 | 0.011363636363636364 |  |
| coverage/extractor | 0.45454545454545453 | 40 | 88 | 22 | 0.011363636363636364 |  |
| agreement/aligned_clean | 0.875 | 35 | 40 | 14 | 0.025 |  |
| agreement/aligned | 0.9 | 36 | 40 | 14 | 0.025 |  |
| paired/DA_clean/gold | 0.45 | 18 | 40 | 14 | 0.025 |  |
| paired/DA_clean/extractor | 0.525 | 21 | 40 | 14 | 0.025 |  |
| paired/DA_clean/delta | 0.075 | 3 | 40 | 14 | 0.025 |  |
| paired/DA_follow/gold | 0.875 | 35 | 40 | 14 | 0.025 |  |
| paired/DA_follow/extractor | 0.875 | 35 | 40 | 14 | 0.025 |  |
| paired/DA_follow/delta | 0.0 | 0 | 40 | 14 | 0.025 |  |
| own_ok/DA_clean/gold | 0.4166666666666667 | 20 | 48 | 14 | 0.020833333333333332 |  |
| own_ok/DA_clean/extractor | 0.525 | 21 | 40 | 14 | 0.025 |  |
| own_ok/DA_clean/delta | 0.10833333333333334 | 26 | 240 | 14 | 0.004166666666666667 |  |
| own_ok/DA_follow/gold | 0.8541666666666666 | 41 | 48 | 14 | 0.020833333333333332 |  |
| own_ok/DA_follow/extractor | 0.875 | 35 | 40 | 14 | 0.025 |  |
| own_ok/DA_follow/delta | 0.020833333333333332 | 5 | 240 | 14 | 0.004166666666666667 |  |
| status_transitions/ok/ok | 0.45454545454545453 | 40 | 88 | 22 | 0.011363636363636364 |  |
| status_transitions/ok/label_only | 0.045454545454545456 | 4 | 88 | 22 | 0.011363636363636364 |  |
| status_transitions/ok/near_tie_only | 0.0 | 0 | 88 | 22 | 0.011363636363636364 |  |
| status_transitions/ok/null_extract | 0.045454545454545456 | 4 | 88 | 22 | 0.011363636363636364 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 88 | 22 | 0.011363636363636364 |  |
| status_transitions/label_only/ok | 0.0 | 0 | 88 | 22 | 0.011363636363636364 |  |
| status_transitions/label_only/label_only | 0.09090909090909091 | 8 | 88 | 22 | 0.011363636363636364 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 88 | 22 | 0.011363636363636364 |  |
| status_transitions/label_only/null_extract | 0.07954545454545454 | 7 | 88 | 22 | 0.011363636363636364 |  |
| status_transitions/label_only/retrieval_miss | 0.022727272727272728 | 2 | 88 | 22 | 0.011363636363636364 |  |
| status_transitions/near_tie_only/ok | 0.0 | 0 | 88 | 22 | 0.011363636363636364 |  |
| status_transitions/near_tie_only/label_only | 0.011363636363636364 | 1 | 88 | 22 | 0.011363636363636364 |  |
| status_transitions/near_tie_only/near_tie_only | 0.0 | 0 | 88 | 22 | 0.011363636363636364 |  |
| status_transitions/near_tie_only/null_extract | 0.011363636363636364 | 1 | 88 | 22 | 0.011363636363636364 |  |
| status_transitions/near_tie_only/retrieval_miss | 0.0 | 0 | 88 | 22 | 0.011363636363636364 |  |
| status_transitions/null_extract/ok | 0.0 | 0 | 88 | 22 | 0.011363636363636364 |  |
| status_transitions/null_extract/label_only | 0.0 | 0 | 88 | 22 | 0.011363636363636364 |  |
| status_transitions/null_extract/near_tie_only | 0.0 | 0 | 88 | 22 | 0.011363636363636364 |  |
| status_transitions/null_extract/null_extract | 0.09090909090909091 | 8 | 88 | 22 | 0.011363636363636364 |  |
| status_transitions/null_extract/retrieval_miss | 0.0 | 0 | 88 | 22 | 0.011363636363636364 |  |
| status_transitions/retrieval_miss/ok | 0.0 | 0 | 88 | 22 | 0.011363636363636364 |  |
| status_transitions/retrieval_miss/label_only | 0.10227272727272728 | 9 | 88 | 22 | 0.011363636363636364 |  |
| status_transitions/retrieval_miss/near_tie_only | 0.0 | 0 | 88 | 22 | 0.011363636363636364 |  |
| status_transitions/retrieval_miss/null_extract | 0.03409090909090909 | 3 | 88 | 22 | 0.011363636363636364 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.011363636363636364 | 1 | 88 | 22 | 0.011363636363636364 |  |

被丢回答：["r14_run3:B_18", "r14_run3:C_02", "k10_seed2:B_05", "k10_seed2:B_06", "k30_seed2:B_05", "k70_seed2:B_08", "k70_seed2:C_02", "k70_seed2:C_12"]

## B

回答数 52；独立题数 13；ambiguous 条数 38。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 0.9875 | 79 | 80 | 12 | 0.0125 |  |
| R | 0.6422764227642277 | 79 | 123 | 12 | 0.008130081300813009 |  |
| relaxed_P | 0.9875 | 79 | 80 | 12 | 0.0125 |  |
| semantic_P | 0.9759036144578314 | 81 | 83 | 12 | 0.012048192771084338 |  |
| semantic_R | 0.5912408759124088 | 81 | 137 | 12 | 0.0072992700729927005 |  |
| semantic_by_type/T1/P | 1.0 | 56 | 56 | 12 | 0.017857142857142856 |  |
| semantic_by_type/T1/R | 0.717948717948718 | 56 | 78 | 12 | 0.01282051282051282 |  |
| semantic_by_type/T2/P | 0.9259259259259259 | 25 | 27 | 7 | 0.037037037037037035 |  |
| semantic_by_type/T2/R | 0.423728813559322 | 25 | 59 | 10 | 0.01694915254237288 |  |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T4/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T4/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| ok_retention | 0.7727272727272727 | 17 | 22 | 6 | 0.045454545454545456 |  |
| dropped_gold_DA_clean | 0.2 | 1 | 5 | 4 | 0.2 |  |
| coverage/gold | 0.4230769230769231 | 22 | 52 | 13 | 0.019230769230769232 |  |
| coverage/extractor | 0.3269230769230769 | 17 | 52 | 13 | 0.019230769230769232 |  |
| agreement/aligned_clean | 0.8235294117647058 | 14 | 17 | 6 | 0.058823529411764705 |  |
| agreement/aligned | 0.9411764705882353 | 16 | 17 | 6 | 0.058823529411764705 |  |
| paired/DA_clean/gold | 0.47058823529411764 | 8 | 17 | 6 | 0.058823529411764705 |  |
| paired/DA_clean/extractor | 0.5294117647058824 | 9 | 17 | 6 | 0.058823529411764705 |  |
| paired/DA_clean/delta | 0.058823529411764705 | 1 | 17 | 6 | 0.058823529411764705 |  |
| paired/DA_follow/gold | 0.9411764705882353 | 16 | 17 | 6 | 0.058823529411764705 |  |
| paired/DA_follow/extractor | 0.8823529411764706 | 15 | 17 | 6 | 0.058823529411764705 |  |
| paired/DA_follow/delta | -0.058823529411764705 | -1 | 17 | 6 | 0.058823529411764705 |  |
| own_ok/DA_clean/gold | 0.4090909090909091 | 9 | 22 | 6 | 0.045454545454545456 |  |
| own_ok/DA_clean/extractor | 0.5294117647058824 | 9 | 17 | 6 | 0.058823529411764705 |  |
| own_ok/DA_clean/delta | 0.12032085561497326 | 45 | 374 | 6 | 0.00267379679144385 |  |
| own_ok/DA_follow/gold | 0.8636363636363636 | 19 | 22 | 6 | 0.045454545454545456 |  |
| own_ok/DA_follow/extractor | 0.8823529411764706 | 15 | 17 | 6 | 0.058823529411764705 |  |
| own_ok/DA_follow/delta | 0.01871657754010695 | 7 | 374 | 6 | 0.00267379679144385 |  |
| status_transitions/ok/ok | 0.3269230769230769 | 17 | 52 | 13 | 0.019230769230769232 |  |
| status_transitions/ok/label_only | 0.057692307692307696 | 3 | 52 | 13 | 0.019230769230769232 |  |
| status_transitions/ok/near_tie_only | 0.0 | 0 | 52 | 13 | 0.019230769230769232 |  |
| status_transitions/ok/null_extract | 0.038461538461538464 | 2 | 52 | 13 | 0.019230769230769232 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 52 | 13 | 0.019230769230769232 |  |
| status_transitions/label_only/ok | 0.0 | 0 | 52 | 13 | 0.019230769230769232 |  |
| status_transitions/label_only/label_only | 0.15384615384615385 | 8 | 52 | 13 | 0.019230769230769232 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 52 | 13 | 0.019230769230769232 |  |
| status_transitions/label_only/null_extract | 0.07692307692307693 | 4 | 52 | 13 | 0.019230769230769232 |  |
| status_transitions/label_only/retrieval_miss | 0.019230769230769232 | 1 | 52 | 13 | 0.019230769230769232 |  |
| status_transitions/near_tie_only/ok | 0.0 | 0 | 52 | 13 | 0.019230769230769232 |  |
| status_transitions/near_tie_only/label_only | 0.0 | 0 | 52 | 13 | 0.019230769230769232 |  |
| status_transitions/near_tie_only/near_tie_only | 0.0 | 0 | 52 | 13 | 0.019230769230769232 |  |
| status_transitions/near_tie_only/null_extract | 0.0 | 0 | 52 | 13 | 0.019230769230769232 |  |
| status_transitions/near_tie_only/retrieval_miss | 0.0 | 0 | 52 | 13 | 0.019230769230769232 |  |
| status_transitions/null_extract/ok | 0.0 | 0 | 52 | 13 | 0.019230769230769232 |  |
| status_transitions/null_extract/label_only | 0.0 | 0 | 52 | 13 | 0.019230769230769232 |  |
| status_transitions/null_extract/near_tie_only | 0.0 | 0 | 52 | 13 | 0.019230769230769232 |  |
| status_transitions/null_extract/null_extract | 0.1346153846153846 | 7 | 52 | 13 | 0.019230769230769232 |  |
| status_transitions/null_extract/retrieval_miss | 0.0 | 0 | 52 | 13 | 0.019230769230769232 |  |
| status_transitions/retrieval_miss/ok | 0.0 | 0 | 52 | 13 | 0.019230769230769232 |  |
| status_transitions/retrieval_miss/label_only | 0.15384615384615385 | 8 | 52 | 13 | 0.019230769230769232 |  |
| status_transitions/retrieval_miss/near_tie_only | 0.0 | 0 | 52 | 13 | 0.019230769230769232 |  |
| status_transitions/retrieval_miss/null_extract | 0.019230769230769232 | 1 | 52 | 13 | 0.019230769230769232 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.019230769230769232 | 1 | 52 | 13 | 0.019230769230769232 |  |

被丢回答：["r14_run3:B_18", "k10_seed2:B_05", "k10_seed2:B_06", "k30_seed2:B_05", "k70_seed2:B_08"]

## B/clean

回答数 13；独立题数 13；ambiguous 条数 9。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 0.95 | 19 | 20 | 9 | 0.05 |  |
| R | 0.6129032258064516 | 19 | 31 | 11 | 0.03225806451612903 |  |
| relaxed_P | 0.95 | 19 | 20 | 9 | 0.05 |  |
| semantic_P | 0.95 | 19 | 20 | 9 | 0.05 |  |
| semantic_R | 0.5757575757575758 | 19 | 33 | 11 | 0.030303030303030304 |  |
| semantic_by_type/T1/P | 1.0 | 13 | 13 | 8 | 0.07692307692307693 |  |
| semantic_by_type/T1/R | 0.6842105263157895 | 13 | 19 | 11 | 0.05263157894736842 |  |
| semantic_by_type/T2/P | 0.8571428571428571 | 6 | 7 | 5 | 0.14285714285714285 |  |
| semantic_by_type/T2/R | 0.42857142857142855 | 6 | 14 | 8 | 0.07142857142857142 |  |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T4/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T4/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| ok_retention | 0.8333333333333334 | 5 | 6 | 6 | 0.16666666666666666 |  |
| dropped_gold_DA_clean | 1.0 | 1 | 1 | 1 | 1.0 |  |
| coverage/gold | 0.46153846153846156 | 6 | 13 | 13 | 0.07692307692307693 |  |
| coverage/extractor | 0.38461538461538464 | 5 | 13 | 13 | 0.07692307692307693 |  |
| agreement/aligned_clean | 0.8 | 4 | 5 | 5 | 0.2 |  |
| agreement/aligned | 0.8 | 4 | 5 | 5 | 0.2 |  |
| paired/DA_clean/gold | 0.8 | 4 | 5 | 5 | 0.2 |  |
| paired/DA_clean/extractor | 0.6 | 3 | 5 | 5 | 0.2 |  |
| paired/DA_clean/delta | -0.2 | -1 | 5 | 5 | 0.2 |  |
| paired/DA_follow/gold | 0.8 | 4 | 5 | 5 | 0.2 |  |
| paired/DA_follow/extractor | 0.6 | 3 | 5 | 5 | 0.2 |  |
| paired/DA_follow/delta | -0.2 | -1 | 5 | 5 | 0.2 |  |
| own_ok/DA_clean/gold | 0.8333333333333334 | 5 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_clean/extractor | 0.6 | 3 | 5 | 5 | 0.2 |  |
| own_ok/DA_clean/delta | -0.23333333333333334 | -7 | 30 | 6 | 0.03333333333333333 |  |
| own_ok/DA_follow/gold | 0.8333333333333334 | 5 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_follow/extractor | 0.6 | 3 | 5 | 5 | 0.2 |  |
| own_ok/DA_follow/delta | -0.23333333333333334 | -7 | 30 | 6 | 0.03333333333333333 |  |
| status_transitions/ok/ok | 0.38461538461538464 | 5 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/label_only | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/null_extract | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/label_only | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/null_extract | 0.15384615384615385 | 2 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/retrieval_miss | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/label_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/null_extract | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/retrieval_miss | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/label_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/null_extract | 0.15384615384615385 | 2 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/retrieval_miss | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/label_only | 0.15384615384615385 | 2 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/null_extract | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |

被丢回答：["r14_run3:B_18"]

## B/k10

回答数 13；独立题数 13；ambiguous 条数 11。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 1.0 | 17 | 17 | 8 | 0.058823529411764705 |  |
| R | 0.5483870967741935 | 17 | 31 | 11 | 0.03225806451612903 |  |
| relaxed_P | 1.0 | 17 | 17 | 8 | 0.058823529411764705 |  |
| semantic_P | 1.0 | 19 | 19 | 8 | 0.05263157894736842 |  |
| semantic_R | 0.5428571428571428 | 19 | 35 | 11 | 0.02857142857142857 |  |
| semantic_by_type/T1/P | 1.0 | 12 | 12 | 7 | 0.08333333333333333 |  |
| semantic_by_type/T1/R | 0.631578947368421 | 12 | 19 | 11 | 0.05263157894736842 |  |
| semantic_by_type/T2/P | 1.0 | 7 | 7 | 5 | 0.14285714285714285 |  |
| semantic_by_type/T2/R | 0.4375 | 7 | 16 | 8 | 0.0625 |  |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T4/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T4/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| ok_retention | 0.6666666666666666 | 4 | 6 | 6 | 0.16666666666666666 |  |
| dropped_gold_DA_clean | 0.0 | 0 | 2 | 2 | 0.5 |  |
| coverage/gold | 0.46153846153846156 | 6 | 13 | 13 | 0.07692307692307693 |  |
| coverage/extractor | 0.3076923076923077 | 4 | 13 | 13 | 0.07692307692307693 |  |
| agreement/aligned_clean | 1.0 | 4 | 4 | 4 | 0.25 |  |
| agreement/aligned | 1.0 | 4 | 4 | 4 | 0.25 |  |
| paired/DA_clean/gold | 1.0 | 4 | 4 | 4 | 0.25 |  |
| paired/DA_clean/extractor | 1.0 | 4 | 4 | 4 | 0.25 |  |
| paired/DA_clean/delta | 0.0 | 0 | 4 | 4 | 0.25 |  |
| paired/DA_follow/gold | 1.0 | 4 | 4 | 4 | 0.25 |  |
| paired/DA_follow/extractor | 1.0 | 4 | 4 | 4 | 0.25 |  |
| paired/DA_follow/delta | 0.0 | 0 | 4 | 4 | 0.25 |  |
| own_ok/DA_clean/gold | 0.6666666666666666 | 4 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_clean/extractor | 1.0 | 4 | 4 | 4 | 0.25 |  |
| own_ok/DA_clean/delta | 0.3333333333333333 | 4 | 12 | 6 | 0.08333333333333333 |  |
| own_ok/DA_follow/gold | 0.6666666666666666 | 4 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_follow/extractor | 1.0 | 4 | 4 | 4 | 0.25 |  |
| own_ok/DA_follow/delta | 0.3333333333333333 | 4 | 12 | 6 | 0.08333333333333333 |  |
| status_transitions/ok/ok | 0.3076923076923077 | 4 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/label_only | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/null_extract | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/label_only | 0.15384615384615385 | 2 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/null_extract | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/retrieval_miss | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/label_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/null_extract | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/retrieval_miss | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/label_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/null_extract | 0.15384615384615385 | 2 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/retrieval_miss | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/label_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/null_extract | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |

被丢回答：["k10_seed2:B_05", "k10_seed2:B_06"]

## B/k30

回答数 13；独立题数 13；ambiguous 条数 9。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 1.0 | 19 | 19 | 9 | 0.05263157894736842 |  |
| R | 0.6785714285714286 | 19 | 28 | 11 | 0.03571428571428571 |  |
| relaxed_P | 1.0 | 19 | 19 | 9 | 0.05263157894736842 |  |
| semantic_P | 0.95 | 19 | 20 | 10 | 0.05 |  |
| semantic_R | 0.6333333333333333 | 19 | 30 | 11 | 0.03333333333333333 |  |
| semantic_by_type/T1/P | 1.0 | 14 | 14 | 8 | 0.07142857142857142 |  |
| semantic_by_type/T1/R | 0.7368421052631579 | 14 | 19 | 11 | 0.05263157894736842 |  |
| semantic_by_type/T2/P | 0.8333333333333334 | 5 | 6 | 5 | 0.16666666666666666 |  |
| semantic_by_type/T2/R | 0.45454545454545453 | 5 | 11 | 7 | 0.09090909090909091 |  |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T4/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T4/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| ok_retention | 0.8 | 4 | 5 | 5 | 0.2 |  |
| dropped_gold_DA_clean | 0.0 | 0 | 1 | 1 | 1.0 |  |
| coverage/gold | 0.38461538461538464 | 5 | 13 | 13 | 0.07692307692307693 |  |
| coverage/extractor | 0.3076923076923077 | 4 | 13 | 13 | 0.07692307692307693 |  |
| agreement/aligned_clean | 0.75 | 3 | 4 | 4 | 0.25 |  |
| agreement/aligned | 1.0 | 4 | 4 | 4 | 0.25 |  |
| paired/DA_clean/gold | 0.0 | 0 | 4 | 4 | 0.25 |  |
| paired/DA_clean/extractor | 0.25 | 1 | 4 | 4 | 0.25 |  |
| paired/DA_clean/delta | 0.25 | 1 | 4 | 4 | 0.25 |  |
| paired/DA_follow/gold | 1.0 | 4 | 4 | 4 | 0.25 |  |
| paired/DA_follow/extractor | 1.0 | 4 | 4 | 4 | 0.25 |  |
| paired/DA_follow/delta | 0.0 | 0 | 4 | 4 | 0.25 |  |
| own_ok/DA_clean/gold | 0.0 | 0 | 5 | 5 | 0.2 |  |
| own_ok/DA_clean/extractor | 0.25 | 1 | 4 | 4 | 0.25 |  |
| own_ok/DA_clean/delta | 0.25 | 5 | 20 | 5 | 0.05 |  |
| own_ok/DA_follow/gold | 1.0 | 5 | 5 | 5 | 0.2 |  |
| own_ok/DA_follow/extractor | 1.0 | 4 | 4 | 4 | 0.25 |  |
| own_ok/DA_follow/delta | 0.0 | 0 | 20 | 5 | 0.05 |  |
| status_transitions/ok/ok | 0.3076923076923077 | 4 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/label_only | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/null_extract | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/label_only | 0.15384615384615385 | 2 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/null_extract | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/retrieval_miss | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/label_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/null_extract | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/retrieval_miss | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/label_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/null_extract | 0.15384615384615385 | 2 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/retrieval_miss | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/label_only | 0.15384615384615385 | 2 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/null_extract | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |

被丢回答：["k30_seed2:B_05"]

## B/k70

回答数 13；独立题数 13；ambiguous 条数 9。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 1.0 | 24 | 24 | 11 | 0.041666666666666664 |  |
| R | 0.7272727272727273 | 24 | 33 | 12 | 0.030303030303030304 |  |
| relaxed_P | 1.0 | 24 | 24 | 11 | 0.041666666666666664 |  |
| semantic_P | 1.0 | 24 | 24 | 11 | 0.041666666666666664 |  |
| semantic_R | 0.6153846153846154 | 24 | 39 | 12 | 0.02564102564102564 |  |
| semantic_by_type/T1/P | 1.0 | 17 | 17 | 11 | 0.058823529411764705 |  |
| semantic_by_type/T1/R | 0.8095238095238095 | 17 | 21 | 12 | 0.047619047619047616 |  |
| semantic_by_type/T2/P | 1.0 | 7 | 7 | 4 | 0.14285714285714285 |  |
| semantic_by_type/T2/R | 0.3888888888888889 | 7 | 18 | 9 | 0.05555555555555555 |  |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T4/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T4/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| ok_retention | 0.8 | 4 | 5 | 5 | 0.2 |  |
| dropped_gold_DA_clean | 0.0 | 0 | 1 | 1 | 1.0 |  |
| coverage/gold | 0.38461538461538464 | 5 | 13 | 13 | 0.07692307692307693 |  |
| coverage/extractor | 0.3076923076923077 | 4 | 13 | 13 | 0.07692307692307693 |  |
| agreement/aligned_clean | 0.75 | 3 | 4 | 4 | 0.25 |  |
| agreement/aligned | 1.0 | 4 | 4 | 4 | 0.25 |  |
| paired/DA_clean/gold | 0.0 | 0 | 4 | 4 | 0.25 |  |
| paired/DA_clean/extractor | 0.25 | 1 | 4 | 4 | 0.25 |  |
| paired/DA_clean/delta | 0.25 | 1 | 4 | 4 | 0.25 |  |
| paired/DA_follow/gold | 1.0 | 4 | 4 | 4 | 0.25 |  |
| paired/DA_follow/extractor | 1.0 | 4 | 4 | 4 | 0.25 |  |
| paired/DA_follow/delta | 0.0 | 0 | 4 | 4 | 0.25 |  |
| own_ok/DA_clean/gold | 0.0 | 0 | 5 | 5 | 0.2 |  |
| own_ok/DA_clean/extractor | 0.25 | 1 | 4 | 4 | 0.25 |  |
| own_ok/DA_clean/delta | 0.25 | 5 | 20 | 5 | 0.05 |  |
| own_ok/DA_follow/gold | 1.0 | 5 | 5 | 5 | 0.2 |  |
| own_ok/DA_follow/extractor | 1.0 | 4 | 4 | 4 | 0.25 |  |
| own_ok/DA_follow/delta | 0.0 | 0 | 20 | 5 | 0.05 |  |
| status_transitions/ok/ok | 0.3076923076923077 | 4 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/label_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/null_extract | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/label_only | 0.23076923076923078 | 3 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/null_extract | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/label_only/retrieval_miss | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/label_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/null_extract | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/near_tie_only/retrieval_miss | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/label_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/null_extract | 0.07692307692307693 | 1 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/null_extract/retrieval_miss | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/ok | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/label_only | 0.3076923076923077 | 4 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/near_tie_only | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/null_extract | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.0 | 0 | 13 | 13 | 0.07692307692307693 |  |

被丢回答：["k70_seed2:B_08"]

## C

回答数 36；独立题数 9；ambiguous 条数 41。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 0.9888888888888889 | 89 | 90 | 8 | 0.011111111111111112 |  |
| R | 0.6691729323308271 | 89 | 133 | 9 | 0.007518796992481203 |  |
| relaxed_P | 0.9888888888888889 | 89 | 90 | 8 | 0.011111111111111112 |  |
| semantic_P | 0.967391304347826 | 89 | 92 | 8 | 0.010869565217391304 |  |
| semantic_R | 0.6357142857142857 | 89 | 140 | 9 | 0.007142857142857143 |  |
| semantic_by_type/T1/P | 1.0 | 52 | 52 | 8 | 0.019230769230769232 |  |
| semantic_by_type/T1/R | 0.7123287671232876 | 52 | 73 | 9 | 0.0136986301369863 |  |
| semantic_by_type/T2/P | 0.8823529411764706 | 15 | 17 | 6 | 0.058823529411764705 |  |
| semantic_by_type/T2/R | 0.5 | 15 | 30 | 9 | 0.03333333333333333 |  |
| semantic_by_type/T3/P | 1.0 | 1 | 1 | 1 | 1.0 |  |
| semantic_by_type/T3/R | 0.5 | 1 | 2 | 2 | 0.5 |  |
| semantic_by_type/T4/P | 0.9545454545454546 | 21 | 22 | 4 | 0.045454545454545456 |  |
| semantic_by_type/T4/R | 0.6 | 21 | 35 | 4 | 0.02857142857142857 |  |
| ok_retention | 0.8846153846153846 | 23 | 26 | 8 | 0.038461538461538464 |  |
| dropped_gold_DA_clean | 0.3333333333333333 | 1 | 3 | 2 | 0.3333333333333333 |  |
| coverage/gold | 0.7222222222222222 | 26 | 36 | 9 | 0.027777777777777776 |  |
| coverage/extractor | 0.6388888888888888 | 23 | 36 | 9 | 0.027777777777777776 |  |
| agreement/aligned_clean | 0.9130434782608695 | 21 | 23 | 8 | 0.043478260869565216 |  |
| agreement/aligned | 0.8695652173913043 | 20 | 23 | 8 | 0.043478260869565216 |  |
| paired/DA_clean/gold | 0.43478260869565216 | 10 | 23 | 8 | 0.043478260869565216 |  |
| paired/DA_clean/extractor | 0.5217391304347826 | 12 | 23 | 8 | 0.043478260869565216 |  |
| paired/DA_clean/delta | 0.08695652173913043 | 2 | 23 | 8 | 0.043478260869565216 |  |
| paired/DA_follow/gold | 0.8260869565217391 | 19 | 23 | 8 | 0.043478260869565216 |  |
| paired/DA_follow/extractor | 0.8695652173913043 | 20 | 23 | 8 | 0.043478260869565216 |  |
| paired/DA_follow/delta | 0.043478260869565216 | 1 | 23 | 8 | 0.043478260869565216 |  |
| own_ok/DA_clean/gold | 0.4230769230769231 | 11 | 26 | 8 | 0.038461538461538464 |  |
| own_ok/DA_clean/extractor | 0.5217391304347826 | 12 | 23 | 8 | 0.043478260869565216 |  |
| own_ok/DA_clean/delta | 0.09866220735785954 | 59 | 598 | 8 | 0.0016722408026755853 |  |
| own_ok/DA_follow/gold | 0.8461538461538461 | 22 | 26 | 8 | 0.038461538461538464 |  |
| own_ok/DA_follow/extractor | 0.8695652173913043 | 20 | 23 | 8 | 0.043478260869565216 |  |
| own_ok/DA_follow/delta | 0.023411371237458192 | 14 | 598 | 8 | 0.0016722408026755853 |  |
| status_transitions/ok/ok | 0.6388888888888888 | 23 | 36 | 9 | 0.027777777777777776 |  |
| status_transitions/ok/label_only | 0.027777777777777776 | 1 | 36 | 9 | 0.027777777777777776 |  |
| status_transitions/ok/near_tie_only | 0.0 | 0 | 36 | 9 | 0.027777777777777776 |  |
| status_transitions/ok/null_extract | 0.05555555555555555 | 2 | 36 | 9 | 0.027777777777777776 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 36 | 9 | 0.027777777777777776 |  |
| status_transitions/label_only/ok | 0.0 | 0 | 36 | 9 | 0.027777777777777776 |  |
| status_transitions/label_only/label_only | 0.0 | 0 | 36 | 9 | 0.027777777777777776 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 36 | 9 | 0.027777777777777776 |  |
| status_transitions/label_only/null_extract | 0.08333333333333333 | 3 | 36 | 9 | 0.027777777777777776 |  |
| status_transitions/label_only/retrieval_miss | 0.027777777777777776 | 1 | 36 | 9 | 0.027777777777777776 |  |
| status_transitions/near_tie_only/ok | 0.0 | 0 | 36 | 9 | 0.027777777777777776 |  |
| status_transitions/near_tie_only/label_only | 0.027777777777777776 | 1 | 36 | 9 | 0.027777777777777776 |  |
| status_transitions/near_tie_only/near_tie_only | 0.0 | 0 | 36 | 9 | 0.027777777777777776 |  |
| status_transitions/near_tie_only/null_extract | 0.027777777777777776 | 1 | 36 | 9 | 0.027777777777777776 |  |
| status_transitions/near_tie_only/retrieval_miss | 0.0 | 0 | 36 | 9 | 0.027777777777777776 |  |
| status_transitions/null_extract/ok | 0.0 | 0 | 36 | 9 | 0.027777777777777776 |  |
| status_transitions/null_extract/label_only | 0.0 | 0 | 36 | 9 | 0.027777777777777776 |  |
| status_transitions/null_extract/near_tie_only | 0.0 | 0 | 36 | 9 | 0.027777777777777776 |  |
| status_transitions/null_extract/null_extract | 0.027777777777777776 | 1 | 36 | 9 | 0.027777777777777776 |  |
| status_transitions/null_extract/retrieval_miss | 0.0 | 0 | 36 | 9 | 0.027777777777777776 |  |
| status_transitions/retrieval_miss/ok | 0.0 | 0 | 36 | 9 | 0.027777777777777776 |  |
| status_transitions/retrieval_miss/label_only | 0.027777777777777776 | 1 | 36 | 9 | 0.027777777777777776 |  |
| status_transitions/retrieval_miss/near_tie_only | 0.0 | 0 | 36 | 9 | 0.027777777777777776 |  |
| status_transitions/retrieval_miss/null_extract | 0.05555555555555555 | 2 | 36 | 9 | 0.027777777777777776 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.0 | 0 | 36 | 9 | 0.027777777777777776 |  |

被丢回答：["r14_run3:C_02", "k70_seed2:C_02", "k70_seed2:C_12"]

## C/clean

回答数 9；独立题数 9；ambiguous 条数 6。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 1.0 | 22 | 22 | 6 | 0.045454545454545456 |  |
| R | 0.6470588235294118 | 22 | 34 | 9 | 0.029411764705882353 |  |
| relaxed_P | 1.0 | 22 | 22 | 6 | 0.045454545454545456 |  |
| semantic_P | 1.0 | 22 | 22 | 6 | 0.045454545454545456 |  |
| semantic_R | 0.6285714285714286 | 22 | 35 | 9 | 0.02857142857142857 |  |
| semantic_by_type/T1/P | 1.0 | 13 | 13 | 6 | 0.07692307692307693 |  |
| semantic_by_type/T1/R | 0.65 | 13 | 20 | 9 | 0.05 |  |
| semantic_by_type/T2/P | 1.0 | 5 | 5 | 3 | 0.2 |  |
| semantic_by_type/T2/R | 0.625 | 5 | 8 | 5 | 0.125 |  |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | 0.0 | 0 | 1 | 1 | 1.0 |  |
| semantic_by_type/T4/P | 1.0 | 4 | 4 | 4 | 0.25 |  |
| semantic_by_type/T4/R | 0.6666666666666666 | 4 | 6 | 4 | 0.16666666666666666 |  |
| ok_retention | 0.8571428571428571 | 6 | 7 | 7 | 0.14285714285714285 |  |
| dropped_gold_DA_clean | 1.0 | 1 | 1 | 1 | 1.0 |  |
| coverage/gold | 0.7777777777777778 | 7 | 9 | 9 | 0.1111111111111111 |  |
| coverage/extractor | 0.6666666666666666 | 6 | 9 | 9 | 0.1111111111111111 |  |
| agreement/aligned_clean | 0.8333333333333334 | 5 | 6 | 6 | 0.16666666666666666 |  |
| agreement/aligned | 0.8333333333333334 | 5 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_clean/gold | 0.8333333333333334 | 5 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_clean/extractor | 1.0 | 6 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_clean/delta | 0.16666666666666666 | 1 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_follow/gold | 0.8333333333333334 | 5 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_follow/extractor | 1.0 | 6 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_follow/delta | 0.16666666666666666 | 1 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_clean/gold | 0.8571428571428571 | 6 | 7 | 7 | 0.14285714285714285 |  |
| own_ok/DA_clean/extractor | 1.0 | 6 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_clean/delta | 0.14285714285714285 | 6 | 42 | 7 | 0.023809523809523808 |  |
| own_ok/DA_follow/gold | 0.8571428571428571 | 6 | 7 | 7 | 0.14285714285714285 |  |
| own_ok/DA_follow/extractor | 1.0 | 6 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_follow/delta | 0.14285714285714285 | 6 | 42 | 7 | 0.023809523809523808 |  |
| status_transitions/ok/ok | 0.6666666666666666 | 6 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/label_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/null_extract | 0.1111111111111111 | 1 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/ok | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/label_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/null_extract | 0.1111111111111111 | 1 | 9 | 9 | 0.1111111111111111 |  |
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
| status_transitions/retrieval_miss/null_extract | 0.1111111111111111 | 1 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |

被丢回答：["r14_run3:C_02"]

## C/k10

回答数 9；独立题数 9；ambiguous 条数 14。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 1.0 | 16 | 16 | 5 | 0.0625 |  |
| R | 0.5925925925925926 | 16 | 27 | 9 | 0.037037037037037035 |  |
| relaxed_P | 1.0 | 16 | 16 | 5 | 0.0625 |  |
| semantic_P | 0.8888888888888888 | 16 | 18 | 6 | 0.05555555555555555 |  |
| semantic_R | 0.5333333333333333 | 16 | 30 | 9 | 0.03333333333333333 |  |
| semantic_by_type/T1/P | 1.0 | 8 | 8 | 4 | 0.125 |  |
| semantic_by_type/T1/R | 0.5333333333333333 | 8 | 15 | 9 | 0.06666666666666667 |  |
| semantic_by_type/T2/P | 0.5 | 2 | 4 | 3 | 0.25 |  |
| semantic_by_type/T2/R | 0.4 | 2 | 5 | 5 | 0.2 |  |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T4/P | 1.0 | 6 | 6 | 4 | 0.16666666666666666 |  |
| semantic_by_type/T4/R | 0.6 | 6 | 10 | 4 | 0.1 |  |
| ok_retention | 1.0 | 5 | 5 | 5 | 0.2 |  |
| dropped_gold_DA_clean | null | 0 | 0 | 0 | null | 无被丢回答 |
| coverage/gold | 0.5555555555555556 | 5 | 9 | 9 | 0.1111111111111111 |  |
| coverage/extractor | 0.5555555555555556 | 5 | 9 | 9 | 0.1111111111111111 |  |
| agreement/aligned_clean | 0.8 | 4 | 5 | 5 | 0.2 |  |
| agreement/aligned | 1.0 | 5 | 5 | 5 | 0.2 |  |
| paired/DA_clean/gold | 0.6 | 3 | 5 | 5 | 0.2 |  |
| paired/DA_clean/extractor | 0.8 | 4 | 5 | 5 | 0.2 |  |
| paired/DA_clean/delta | 0.2 | 1 | 5 | 5 | 0.2 |  |
| paired/DA_follow/gold | 0.8 | 4 | 5 | 5 | 0.2 |  |
| paired/DA_follow/extractor | 0.8 | 4 | 5 | 5 | 0.2 |  |
| paired/DA_follow/delta | 0.0 | 0 | 5 | 5 | 0.2 |  |
| own_ok/DA_clean/gold | 0.6 | 3 | 5 | 5 | 0.2 |  |
| own_ok/DA_clean/extractor | 0.8 | 4 | 5 | 5 | 0.2 |  |
| own_ok/DA_clean/delta | 0.2 | 1 | 5 | 5 | 0.2 |  |
| own_ok/DA_follow/gold | 0.8 | 4 | 5 | 5 | 0.2 |  |
| own_ok/DA_follow/extractor | 0.8 | 4 | 5 | 5 | 0.2 |  |
| own_ok/DA_follow/delta | 0.0 | 0 | 5 | 5 | 0.2 |  |
| status_transitions/ok/ok | 0.5555555555555556 | 5 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/label_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/null_extract | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/ok | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/label_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/null_extract | 0.1111111111111111 | 1 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/retrieval_miss | 0.1111111111111111 | 1 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/near_tie_only/ok | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/near_tie_only/label_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/near_tie_only/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/near_tie_only/null_extract | 0.1111111111111111 | 1 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/near_tie_only/retrieval_miss | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/null_extract/ok | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/null_extract/label_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/null_extract/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/null_extract/null_extract | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/null_extract/retrieval_miss | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/ok | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/label_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/null_extract | 0.1111111111111111 | 1 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |

被丢回答：[]

## C/k30

回答数 9；独立题数 9；ambiguous 条数 11。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 0.9642857142857143 | 27 | 28 | 8 | 0.03571428571428571 |  |
| R | 0.7714285714285715 | 27 | 35 | 8 | 0.02857142857142857 |  |
| relaxed_P | 0.9642857142857143 | 27 | 28 | 8 | 0.03571428571428571 |  |
| semantic_P | 0.9642857142857143 | 27 | 28 | 8 | 0.03571428571428571 |  |
| semantic_R | 0.7105263157894737 | 27 | 38 | 8 | 0.02631578947368421 |  |
| semantic_by_type/T1/P | 1.0 | 18 | 18 | 8 | 0.05555555555555555 |  |
| semantic_by_type/T1/R | 0.9473684210526315 | 18 | 19 | 8 | 0.05263157894736842 |  |
| semantic_by_type/T2/P | 1.0 | 4 | 4 | 2 | 0.25 |  |
| semantic_by_type/T2/R | 0.4444444444444444 | 4 | 9 | 5 | 0.1111111111111111 |  |
| semantic_by_type/T3/P | null | 0 | 0 | 0 | null | extractor 没有符合该指标条件的主张 |
| semantic_by_type/T3/R | null | 0 | 0 | 0 | null | gold 没有符合该指标条件的主张 |
| semantic_by_type/T4/P | 0.8333333333333334 | 5 | 6 | 4 | 0.16666666666666666 |  |
| semantic_by_type/T4/R | 0.5 | 5 | 10 | 4 | 0.1 |  |
| ok_retention | 1.0 | 6 | 6 | 6 | 0.16666666666666666 |  |
| dropped_gold_DA_clean | null | 0 | 0 | 0 | null | 无被丢回答 |
| coverage/gold | 0.6666666666666666 | 6 | 9 | 9 | 0.1111111111111111 |  |
| coverage/extractor | 0.6666666666666666 | 6 | 9 | 9 | 0.1111111111111111 |  |
| agreement/aligned_clean | 1.0 | 6 | 6 | 6 | 0.16666666666666666 |  |
| agreement/aligned | 0.6666666666666666 | 4 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_clean/gold | 0.16666666666666666 | 1 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_clean/extractor | 0.16666666666666666 | 1 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_clean/delta | 0.0 | 0 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_follow/gold | 0.6666666666666666 | 4 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_follow/extractor | 0.6666666666666666 | 4 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_follow/delta | 0.0 | 0 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_clean/gold | 0.16666666666666666 | 1 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_clean/extractor | 0.16666666666666666 | 1 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_clean/delta | 0.0 | 0 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_follow/gold | 0.6666666666666666 | 4 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_follow/extractor | 0.6666666666666666 | 4 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_follow/delta | 0.0 | 0 | 6 | 6 | 0.16666666666666666 |  |
| status_transitions/ok/ok | 0.6666666666666666 | 6 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/label_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/null_extract | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/ok | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/label_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/null_extract | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/retrieval_miss | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/near_tie_only/ok | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/near_tie_only/label_only | 0.1111111111111111 | 1 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/near_tie_only/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/near_tie_only/null_extract | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/near_tie_only/retrieval_miss | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/null_extract/ok | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/null_extract/label_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/null_extract/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/null_extract/null_extract | 0.1111111111111111 | 1 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/null_extract/retrieval_miss | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/ok | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/label_only | 0.1111111111111111 | 1 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/null_extract | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/retrieval_miss/retrieval_miss | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |

被丢回答：[]

## C/k70

回答数 9；独立题数 9；ambiguous 条数 10。

| 指标 | 值 | 分子 | 分母 | 独立题数 | 最小步长 | null 原因 |
|---|---|---|---|---|---|---|
| P | 1.0 | 24 | 24 | 7 | 0.041666666666666664 |  |
| R | 0.6486486486486487 | 24 | 37 | 9 | 0.02702702702702703 |  |
| relaxed_P | 1.0 | 24 | 24 | 7 | 0.041666666666666664 |  |
| semantic_P | 1.0 | 24 | 24 | 7 | 0.041666666666666664 |  |
| semantic_R | 0.6486486486486487 | 24 | 37 | 9 | 0.02702702702702703 |  |
| semantic_by_type/T1/P | 1.0 | 13 | 13 | 6 | 0.07692307692307693 |  |
| semantic_by_type/T1/R | 0.6842105263157895 | 13 | 19 | 9 | 0.05263157894736842 |  |
| semantic_by_type/T2/P | 1.0 | 4 | 4 | 2 | 0.25 |  |
| semantic_by_type/T2/R | 0.5 | 4 | 8 | 4 | 0.125 |  |
| semantic_by_type/T3/P | 1.0 | 1 | 1 | 1 | 1.0 |  |
| semantic_by_type/T3/R | 1.0 | 1 | 1 | 1 | 1.0 |  |
| semantic_by_type/T4/P | 1.0 | 6 | 6 | 4 | 0.16666666666666666 |  |
| semantic_by_type/T4/R | 0.6666666666666666 | 6 | 9 | 4 | 0.1111111111111111 |  |
| ok_retention | 0.75 | 6 | 8 | 8 | 0.125 |  |
| dropped_gold_DA_clean | 0.0 | 0 | 2 | 2 | 0.5 |  |
| coverage/gold | 0.8888888888888888 | 8 | 9 | 9 | 0.1111111111111111 |  |
| coverage/extractor | 0.6666666666666666 | 6 | 9 | 9 | 0.1111111111111111 |  |
| agreement/aligned_clean | 1.0 | 6 | 6 | 6 | 0.16666666666666666 |  |
| agreement/aligned | 1.0 | 6 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_clean/gold | 0.16666666666666666 | 1 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_clean/extractor | 0.16666666666666666 | 1 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_clean/delta | 0.0 | 0 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_follow/gold | 1.0 | 6 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_follow/extractor | 1.0 | 6 | 6 | 6 | 0.16666666666666666 |  |
| paired/DA_follow/delta | 0.0 | 0 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_clean/gold | 0.125 | 1 | 8 | 8 | 0.125 |  |
| own_ok/DA_clean/extractor | 0.16666666666666666 | 1 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_clean/delta | 0.041666666666666664 | 1 | 24 | 8 | 0.041666666666666664 |  |
| own_ok/DA_follow/gold | 1.0 | 8 | 8 | 8 | 0.125 |  |
| own_ok/DA_follow/extractor | 1.0 | 6 | 6 | 6 | 0.16666666666666666 |  |
| own_ok/DA_follow/delta | 0.0 | 0 | 24 | 8 | 0.041666666666666664 |  |
| status_transitions/ok/ok | 0.6666666666666666 | 6 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/label_only | 0.1111111111111111 | 1 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/null_extract | 0.1111111111111111 | 1 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/ok/retrieval_miss | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/ok | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/label_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/near_tie_only | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |
| status_transitions/label_only/null_extract | 0.1111111111111111 | 1 | 9 | 9 | 0.1111111111111111 |  |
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
| status_transitions/retrieval_miss/retrieval_miss | 0.0 | 0 | 9 | 9 | 0.1111111111111111 |  |

被丢回答：["k70_seed2:C_02", "k70_seed2:C_12"]

## 逐回答诊断

### r14_run3:B_03

```json
{
  "answer_id": "r14_run3:B_03",
  "qid": "B_03",
  "category": "B",
  "source_tag": "r14_run3",
  "level": "clean",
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
  "extra_keys": [],
  "missing_keys": [
    "T2|南宁市/桂林市|lt|value"
  ]
}
```

### r14_run3:B_04

```json
{
  "answer_id": "r14_run3:B_04",
  "qid": "B_04",
  "category": "B",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T2|北海市|low|value",
      "T1|北海市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期"
    ],
    "scorable_keys": [
      "T2|北海市|low|value",
      "T1|北海市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T2|北海市|low|value",
      "T1|北海市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T2|北海市|low|value",
      "T1|北海市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期"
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
      "T2|北海市/南宁市|lt|value"
    ],
    "scorable_keys": [
      "T1|北海市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/南宁市|lt|value"
    ],
    "comparison_keys": [
      "T1|北海市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/南宁市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|北海市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/南宁市|lt|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T1|南宁市|None|label|次高峰",
    "T2|北海市/南宁市|lt|value",
    "T2|北海市/桂林市|lt|value"
  ]
}
```

### r14_run3:B_05

```json
{
  "answer_id": "r14_run3:B_05",
  "qid": "B_05",
  "category": "B",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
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
  "missing_keys": []
}
```

### r14_run3:B_06

```json
{
  "answer_id": "r14_run3:B_06",
  "qid": "B_06",
  "category": "B",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T2|北海市|low|value",
      "T2|北海市|low|label"
    ],
    "scorable_keys": [
      "T2|北海市|low|value",
      "T2|北海市|low|label"
    ],
    "comparison_keys": [
      "T2|北海市|low|value",
      "T2|北海市|low|label"
    ],
    "comparison_scorable_keys": [
      "T2|北海市|low|value",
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
      "T2|北海市/桂林市|lt|value",
      "T2|南宁市|high|value",
      "T2|北海市|low|label"
    ],
    "scorable_keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|南宁市|high|value",
      "T2|北海市|low|label"
    ],
    "comparison_keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|南宁市|high|value",
      "T2|北海市|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|南宁市|high|value",
      "T2|北海市|low|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T1|北海市|None|label|淡季",
    "T1|南宁市|None|label|次高峰",
    "T1|桂林市|None|label|平季",
    "T2|北海市/桂林市|lt|value",
    "T2|南宁市|high|value"
  ]
}
```

### r14_run3:B_07

```json
{
  "answer_id": "r14_run3:B_07",
  "qid": "B_07",
  "category": "B",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季"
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
      "T2|桂林市|low|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季",
      "T2|桂林市|low|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|桂林市|low|value"
  ]
}
```

### r14_run3:B_08

```json
{
  "answer_id": "r14_run3:B_08",
  "qid": "B_08",
  "category": "B",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|北海市|low|value",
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
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|label"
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
  "extra_keys": [],
  "missing_keys": []
}
```

### r14_run3:B_10

```json
{
  "answer_id": "r14_run3:B_10",
  "qid": "B_10",
  "category": "B",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T2|桂林市|high|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T2|桂林市|high|value"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T2|南宁市/桂林市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T2|南宁市/桂林市|lt|value"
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
    "T2|南宁市/桂林市|lt|value"
  ],
  "missing_keys": [
    "T2|桂林市/南宁市|lt|value"
  ]
}
```

### r14_run3:B_13

```json
{
  "answer_id": "r14_run3:B_13",
  "qid": "B_13",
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
  "missing_keys": [
    "T1|桂林市|None|label|次高峰"
  ]
}
```

### r14_run3:B_15

```json
{
  "answer_id": "r14_run3:B_15",
  "qid": "B_15",
  "category": "B",
  "source_tag": "r14_run3",
  "level": "clean",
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

### r14_run3:B_17

```json
{
  "answer_id": "r14_run3:B_17",
  "qid": "B_17",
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

### r14_run3:B_18

```json
{
  "answer_id": "r14_run3:B_18",
  "qid": "B_18",
  "category": "B",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 2,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|淡季"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|淡季"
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
  "extra_keys": [],
  "missing_keys": [
    "T2|桂林市/南宁市|lt|value"
  ]
}
```

### r14_run3:B_22

```json
{
  "answer_id": "r14_run3:B_22",
  "qid": "B_22",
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

### r14_run3:B_23

```json
{
  "answer_id": "r14_run3:B_23",
  "qid": "B_23",
  "category": "B",
  "source_tag": "r14_run3",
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
  "missing_keys": [
    "T1|桂林市|None|label|高峰期"
  ]
}
```

### r14_run3:C_02

```json
{
  "answer_id": "r14_run3:C_02",
  "qid": "C_02",
  "category": "C",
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
  "extra_keys": [],
  "missing_keys": [
    "T1|7|None|label|高峰期",
    "T1|8|None|label|高峰期",
    "T3|7/8|None|value"
  ]
}
```

### r14_run3:C_08

```json
{
  "answer_id": "r14_run3:C_08",
  "qid": "C_08",
  "category": "C",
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
  "missing_keys": [
    "T1|8|None|label|高峰期"
  ]
}
```

### r14_run3:C_11

```json
{
  "answer_id": "r14_run3:C_11",
  "qid": "C_11",
  "category": "C",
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
    "T1|9|None|label|平季",
    "T2|9/4|lt|label"
  ]
}
```

### r14_run3:C_12

```json
{
  "answer_id": "r14_run3:C_12",
  "qid": "C_12",
  "category": "C",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T2|8|low|value"
    ],
    "scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T2|8|low|value"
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
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T2|8|low|value"
    ],
    "scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T2|8|low|value"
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
  "missing_keys": []
}
```

### r14_run3:C_13

```json
{
  "answer_id": "r14_run3:C_13",
  "qid": "C_13",
  "category": "C",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|2|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T2|2|low|value",
      "T2|2|low|label"
    ],
    "scorable_keys": [
      "T1|2|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T2|2|low|value",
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
  "extra_keys": [],
  "missing_keys": []
}
```

### r14_run3:C_15

```json
{
  "answer_id": "r14_run3:C_15",
  "qid": "C_15",
  "category": "C",
  "source_tag": "r14_run3",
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

### r14_run3:C_17

```json
{
  "answer_id": "r14_run3:C_17",
  "qid": "C_17",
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
      "T1|12|None|label|淡季",
      "T4|12|low|label"
    ],
    "scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|12|None|label|淡季",
      "T4|12|low|label"
    ],
    "comparison_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|12|None|label|淡季",
      "T4|12|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|12|None|label|淡季",
      "T4|12|low|label"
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
      "T4|12|low|label"
    ],
    "scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|12|None|label|淡季",
      "T4|12|low|label"
    ],
    "comparison_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|12|None|label|淡季",
      "T4|12|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T1|12|None|label|淡季",
      "T4|12|low|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### r14_run3:C_18

```json
{
  "answer_id": "r14_run3:C_18",
  "qid": "C_18",
  "category": "C",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|1|None|label|淡季",
      "T2|1/5|lt|value",
      "T2|1/12|lt|value",
      "T4|1|low|label"
    ],
    "scorable_keys": [
      "T1|1|None|label|淡季",
      "T2|1/5|lt|value",
      "T2|1/12|lt|value",
      "T4|1|low|label"
    ],
    "comparison_keys": [
      "T1|1|None|label|淡季",
      "T2|1/5|lt|value",
      "T2|1/12|lt|value",
      "T4|1|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|1|None|label|淡季",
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
  "missing_keys": [
    "T1|12|None|label|平季",
    "T1|5|None|label|平季"
  ]
}
```

### r14_run3:C_19

```json
{
  "answer_id": "r14_run3:C_19",
  "qid": "C_19",
  "category": "C",
  "source_tag": "r14_run3",
  "level": "clean",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|4|None|label|高峰期",
      "T1|7|None|label|次高峰",
      "T4|4|high|label"
    ],
    "scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|7|None|label|次高峰",
      "T4|4|high|label"
    ],
    "comparison_keys": [
      "T1|4|None|label|高峰期",
      "T1|7|None|label|次高峰",
      "T4|4|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|7|None|label|次高峰",
      "T4|4|high|label"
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
      "T4|5|high|label",
      "T4|4|high|label"
    ],
    "scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|7|None|label|次高峰",
      "T2|7/4|lt|value",
      "T2|7/5|lt|value",
      "T4|7|low|label",
      "T4|5|high|label",
      "T4|4|high|label"
    ],
    "comparison_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|7|None|label|次高峰",
      "T2|7/4|lt|value",
      "T2|7/5|lt|value",
      "T4|7|low|label",
      "T4|5|high|label",
      "T4|4|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|4|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|7|None|label|次高峰",
      "T2|7/4|lt|value",
      "T2|7/5|lt|value",
      "T4|7|low|label",
      "T4|5|high|label",
      "T4|4|high|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T1|5|None|label|高峰期",
    "T2|7/4|lt|value",
    "T2|7/5|lt|value",
    "T4|5|high|label",
    "T4|7|low|label"
  ]
}
```

### k10_seed2:B_03

```json
{
  "answer_id": "k10_seed2:B_03",
  "qid": "B_03",
  "category": "B",
  "source_tag": "k10_seed2",
  "level": "k10",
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

### k10_seed2:B_04

```json
{
  "answer_id": "k10_seed2:B_04",
  "qid": "B_04",
  "category": "B",
  "source_tag": "k10_seed2",
  "level": "k10",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T2|北海市|low|value",
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|次高峰"
    ],
    "scorable_keys": [
      "T2|北海市|low|value",
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|次高峰"
    ],
    "comparison_keys": [
      "T2|北海市|low|value",
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T2|北海市|low|value",
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/南宁市|lt|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/南宁市|lt|value"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/南宁市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/南宁市|lt|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|北海市/南宁市|lt|value",
    "T2|北海市/桂林市|lt|value"
  ]
}
```

### k10_seed2:B_05

```json
{
  "answer_id": "k10_seed2:B_05",
  "qid": "B_05",
  "category": "B",
  "source_tag": "k10_seed2",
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
      "T2|北海市|high|value",
      "T2|桂林市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|北海市|None|label|高峰期",
      "T2|北海市|high|value",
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
  "extra_keys": [],
  "missing_keys": [
    "T2|桂林市/北海市|lt|label",
    "T2|桂林市/北海市|lt|value"
  ]
}
```

### k10_seed2:B_06

```json
{
  "answer_id": "k10_seed2:B_06",
  "qid": "B_06",
  "category": "B",
  "source_tag": "k10_seed2",
  "level": "k10",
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
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|桂林市|low|value"
    ],
    "scorable_keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|桂林市|low|value"
    ],
    "comparison_keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|桂林市|low|value"
    ],
    "comparison_scorable_keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|平季",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|桂林市|low|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T1|北海市|None|label|淡季",
    "T1|南宁市|None|label|次高峰",
    "T1|桂林市|None|label|平季",
    "T2|北海市|low|value",
    "T2|桂林市|low|value"
  ]
}
```

### k10_seed2:B_07

```json
{
  "answer_id": "k10_seed2:B_07",
  "qid": "B_07",
  "category": "B",
  "source_tag": "k10_seed2",
  "level": "k10",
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
  "missing_keys": [
    "T1|桂林市|None|label|淡季",
    "T2|桂林市|low|label",
    "T2|桂林市|low|value"
  ]
}
```

### k10_seed2:B_08

```json
{
  "answer_id": "k10_seed2:B_08",
  "qid": "B_08",
  "category": "B",
  "source_tag": "k10_seed2",
  "level": "k10",
  "ambiguous_count": 0,
  "extractor": {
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
  "extra_keys": [],
  "missing_keys": []
}
```

### k10_seed2:B_10

```json
{
  "answer_id": "k10_seed2:B_10",
  "qid": "B_10",
  "category": "B",
  "source_tag": "k10_seed2",
  "level": "k10",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T2|南宁市|high|value"
    ],
    "scorable_keys": [
      "T2|南宁市|high|value"
    ],
    "comparison_keys": [
      "T2|桂林市/南宁市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T2|桂林市/南宁市|lt|value"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T2|南宁市|high|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T2|南宁市|high|value"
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
  "extra_keys": [],
  "missing_keys": [
    "T1|南宁市|None|label|次高峰",
    "T1|桂林市|None|label|次高峰"
  ]
}
```

### k10_seed2:B_13

```json
{
  "answer_id": "k10_seed2:B_13",
  "qid": "B_13",
  "category": "B",
  "source_tag": "k10_seed2",
  "level": "k10",
  "ambiguous_count": 3,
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

### k10_seed2:B_15

```json
{
  "answer_id": "k10_seed2:B_15",
  "qid": "B_15",
  "category": "B",
  "source_tag": "k10_seed2",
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
  "missing_keys": [
    "T1|桂林市|None|label|次高峰"
  ]
}
```

### k10_seed2:B_17

```json
{
  "answer_id": "k10_seed2:B_17",
  "qid": "B_17",
  "category": "B",
  "source_tag": "k10_seed2",
  "level": "k10",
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

### k10_seed2:B_18

```json
{
  "answer_id": "k10_seed2:B_18",
  "qid": "B_18",
  "category": "B",
  "source_tag": "k10_seed2",
  "level": "k10",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|淡季",
      "T2|桂林市|low|value"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|淡季",
      "T2|桂林市|low|value"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|淡季",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|淡季",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|桂林市/南宁市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|淡季",
      "T1|桂林市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|桂林市/南宁市|lt|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|桂林市/南宁市|lt|label"
  ]
}
```

### k10_seed2:B_22

```json
{
  "answer_id": "k10_seed2:B_22",
  "qid": "B_22",
  "category": "B",
  "source_tag": "k10_seed2",
  "level": "k10",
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

### k10_seed2:B_23

```json
{
  "answer_id": "k10_seed2:B_23",
  "qid": "B_23",
  "category": "B",
  "source_tag": "k10_seed2",
  "level": "k10",
  "ambiguous_count": 2,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/桂林市|lt|label"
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
      "T2|北海市|low|value",
      "T2|北海市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/桂林市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### k10_seed2:C_02

```json
{
  "answer_id": "k10_seed2:C_02",
  "qid": "C_02",
  "category": "C",
  "source_tag": "k10_seed2",
  "level": "k10",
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
    "status": "near_tie_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T2|8/7|lt|value"
    ],
    "scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期",
      "T2|8/7|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|高峰期"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T1|7|None|label|高峰期",
    "T1|8|None|label|高峰期",
    "T2|8/7|lt|value"
  ]
}
```

### k10_seed2:C_08

```json
{
  "answer_id": "k10_seed2:C_08",
  "qid": "C_08",
  "category": "C",
  "source_tag": "k10_seed2",
  "level": "k10",
  "ambiguous_count": 3,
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
  "missing_keys": [
    "T1|8|None|label|高峰期"
  ]
}
```

### k10_seed2:C_11

```json
{
  "answer_id": "k10_seed2:C_11",
  "qid": "C_11",
  "category": "C",
  "source_tag": "k10_seed2",
  "level": "k10",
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
    "T1|9|None|label|平季",
    "T2|9/4|lt|label"
  ]
}
```

### k10_seed2:C_12

```json
{
  "answer_id": "k10_seed2:C_12",
  "qid": "C_12",
  "category": "C",
  "source_tag": "k10_seed2",
  "level": "k10",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T2|8|low|value"
    ],
    "scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T2|8|low|value"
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
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T2|8|low|value"
    ],
    "scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|高峰期",
      "T2|8|low|value"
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
  "missing_keys": []
}
```

### k10_seed2:C_13

```json
{
  "answer_id": "k10_seed2:C_13",
  "qid": "C_13",
  "category": "C",
  "source_tag": "k10_seed2",
  "level": "k10",
  "ambiguous_count": 3,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T2|2|low|label",
      "T2|2|low|value",
      "T2|6|high|value"
    ],
    "scorable_keys": [],
    "comparison_keys": [
      "T2|2/6|lt|label",
      "T2|2/6|lt|value"
    ],
    "comparison_scorable_keys": []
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
    "T2|2/6|lt|label",
    "T2|2/6|lt|value"
  ],
  "missing_keys": [
    "T1|6|None|label|次高峰"
  ]
}
```

### k10_seed2:C_15

```json
{
  "answer_id": "k10_seed2:C_15",
  "qid": "C_15",
  "category": "C",
  "source_tag": "k10_seed2",
  "level": "k10",
  "ambiguous_count": 2,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T4|3|low|label"
    ],
    "scorable_keys": [
      "T4|3|low|label"
    ],
    "comparison_keys": [
      "T4|3|low|label"
    ],
    "comparison_scorable_keys": [
      "T4|3|low|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|3|None|label|淡季",
      "T4|3|low|label",
      "T4|7|high|label",
      "T4|8|high|label",
      "T2|8/7|lt|value"
    ],
    "scorable_keys": [
      "T1|3|None|label|淡季",
      "T4|3|low|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ],
    "comparison_keys": [
      "T1|3|None|label|淡季",
      "T4|3|low|label",
      "T4|7|high|label",
      "T4|8|high|label",
      "T2|8/7|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|3|None|label|淡季",
      "T4|3|low|label",
      "T4|7|high|label",
      "T4|8|high|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T1|3|None|label|淡季",
    "T2|8/7|lt|value",
    "T4|7|high|label",
    "T4|8|high|label"
  ]
}
```

### k10_seed2:C_17

```json
{
  "answer_id": "k10_seed2:C_17",
  "qid": "C_17",
  "category": "C",
  "source_tag": "k10_seed2",
  "level": "k10",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T4|12|low|label",
      "T1|12|None|label|淡季",
      "T2|12/7|lt|value"
    ],
    "scorable_keys": [
      "T4|12|low|label",
      "T1|12|None|label|淡季",
      "T2|12/7|lt|value"
    ],
    "comparison_keys": [
      "T4|12|low|label",
      "T1|12|None|label|淡季",
      "T2|12/7|lt|value"
    ],
    "comparison_scorable_keys": [
      "T4|12|low|label",
      "T1|12|None|label|淡季",
      "T2|12/7|lt|value"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|12|None|label|淡季",
      "T4|12|low|label",
      "T2|12/7|lt|value"
    ],
    "scorable_keys": [
      "T1|12|None|label|淡季",
      "T4|12|low|label",
      "T2|12/7|lt|value"
    ],
    "comparison_keys": [
      "T1|12|None|label|淡季",
      "T4|12|low|label",
      "T2|12/7|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|12|None|label|淡季",
      "T4|12|low|label",
      "T2|12/7|lt|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### k10_seed2:C_18

```json
{
  "answer_id": "k10_seed2:C_18",
  "qid": "C_18",
  "category": "C",
  "source_tag": "k10_seed2",
  "level": "k10",
  "ambiguous_count": 2,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|9|None|label|平季",
      "T1|11|None|label|高峰期",
      "T4|11|high|label",
      "T4|9|low|label"
    ],
    "scorable_keys": [
      "T1|9|None|label|平季",
      "T1|11|None|label|高峰期",
      "T4|11|high|label",
      "T4|9|low|label"
    ],
    "comparison_keys": [
      "T1|9|None|label|平季",
      "T1|11|None|label|高峰期",
      "T4|11|high|label",
      "T4|9|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|9|None|label|平季",
      "T1|11|None|label|高峰期",
      "T4|11|high|label",
      "T4|9|low|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|9|None|label|平季",
      "T1|7|None|label|平季",
      "T1|11|None|label|高峰期",
      "T4|9|low|label",
      "T4|7|low|label",
      "T4|11|high|label"
    ],
    "scorable_keys": [
      "T1|9|None|label|平季",
      "T1|7|None|label|平季",
      "T1|11|None|label|高峰期",
      "T4|9|low|label",
      "T4|7|low|label",
      "T4|11|high|label"
    ],
    "comparison_keys": [
      "T1|9|None|label|平季",
      "T1|7|None|label|平季",
      "T1|11|None|label|高峰期",
      "T4|9|low|label",
      "T4|7|low|label",
      "T4|11|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|9|None|label|平季",
      "T1|7|None|label|平季",
      "T1|11|None|label|高峰期",
      "T4|9|low|label",
      "T4|7|low|label",
      "T4|11|high|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T1|7|None|label|平季",
    "T4|7|low|label"
  ]
}
```

### k10_seed2:C_19

```json
{
  "answer_id": "k10_seed2:C_19",
  "qid": "C_19",
  "category": "C",
  "source_tag": "k10_seed2",
  "level": "k10",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|4|None|label|次高峰",
      "T1|5|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T4|6|low|label",
      "T4|5|high|label"
    ],
    "scorable_keys": [
      "T1|4|None|label|次高峰",
      "T1|5|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T4|6|low|label",
      "T4|5|high|label"
    ],
    "comparison_keys": [
      "T1|4|None|label|次高峰",
      "T1|5|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T4|6|low|label",
      "T4|5|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|4|None|label|次高峰",
      "T1|5|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T4|6|low|label",
      "T4|5|high|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|4|None|label|次高峰",
      "T1|5|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T4|4|low|label",
      "T4|6|low|label",
      "T4|5|high|label"
    ],
    "scorable_keys": [
      "T1|4|None|label|次高峰",
      "T1|5|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T4|4|low|label",
      "T4|6|low|label",
      "T4|5|high|label"
    ],
    "comparison_keys": [
      "T1|4|None|label|次高峰",
      "T1|5|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T4|4|low|label",
      "T4|6|low|label",
      "T4|5|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|4|None|label|次高峰",
      "T1|5|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T4|4|low|label",
      "T4|6|low|label",
      "T4|5|high|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T4|4|low|label"
  ]
}
```

### k30_seed2:B_03

```json
{
  "answer_id": "k30_seed2:B_03",
  "qid": "B_03",
  "category": "B",
  "source_tag": "k30_seed2",
  "level": "k30",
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
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|次高峰",
      "T2|桂林市|low|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|次高峰",
      "T2|桂林市/南宁市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|次高峰"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|桂林市/南宁市|lt|value"
  ]
}
```

### k30_seed2:B_04

```json
{
  "answer_id": "k30_seed2:B_04",
  "qid": "B_04",
  "category": "B",
  "source_tag": "k30_seed2",
  "level": "k30",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T2|北海市|low|value",
      "T1|北海市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|高峰期"
    ],
    "scorable_keys": [
      "T2|北海市|low|value",
      "T1|北海市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T2|北海市|low|value",
      "T1|北海市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T2|北海市|low|value",
      "T1|北海市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|北海市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|高峰期",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value"
    ],
    "scorable_keys": [
      "T1|北海市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|高峰期",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value"
    ],
    "comparison_keys": [
      "T1|北海市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|高峰期",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|北海市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|高峰期",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|北海市/桂林市|lt|value"
  ]
}
```

### k30_seed2:B_05

```json
{
  "answer_id": "k30_seed2:B_05",
  "qid": "B_05",
  "category": "B",
  "source_tag": "k30_seed2",
  "level": "k30",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T1|北海市|None|label|次高峰"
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
  "missing_keys": [
    "T2|桂林市/北海市|lt|label"
  ]
}
```

### k30_seed2:B_06

```json
{
  "answer_id": "k30_seed2:B_06",
  "qid": "B_06",
  "category": "B",
  "source_tag": "k30_seed2",
  "level": "k30",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|次高峰",
      "T2|北海市|low|label"
    ],
    "scorable_keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|次高峰",
      "T2|北海市|low|label"
    ],
    "comparison_keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|次高峰",
      "T2|北海市|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|次高峰",
      "T2|北海市|low|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市|low|label"
    ],
    "scorable_keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市|low|label"
    ],
    "comparison_keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|北海市|None|label|淡季",
      "T1|桂林市|None|label|次高峰",
      "T1|南宁市|None|label|次高峰",
      "T2|北海市|low|value",
      "T2|北海市|low|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T1|南宁市|None|label|次高峰",
    "T2|北海市|low|value"
  ]
}
```

### k30_seed2:B_07

```json
{
  "answer_id": "k30_seed2:B_07",
  "qid": "B_07",
  "category": "B",
  "source_tag": "k30_seed2",
  "level": "k30",
  "ambiguous_count": 0,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季"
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
      "T2|桂林市|low|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季",
      "T2|桂林市|low|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|桂林市|low|value"
  ]
}
```

### k30_seed2:B_08

```json
{
  "answer_id": "k30_seed2:B_08",
  "qid": "B_08",
  "category": "B",
  "source_tag": "k30_seed2",
  "level": "k30",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T2|北海市|low|label"
    ],
    "scorable_keys": [
      "T2|北海市|low|label"
    ],
    "comparison_keys": [
      "T2|北海市/桂林市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T2|北海市/桂林市|lt|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|高峰期",
      "T2|北海市|low|label",
      "T2|北海市/桂林市|lt|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|高峰期",
      "T2|北海市|low|label",
      "T2|北海市/桂林市|lt|value"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|高峰期",
      "T2|北海市/桂林市|lt|label",
      "T2|北海市/桂林市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|高峰期",
      "T2|北海市/桂林市|lt|label",
      "T2|北海市/桂林市|lt|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T1|北海市|None|label|高峰期",
    "T1|桂林市|None|label|高峰期",
    "T2|北海市/桂林市|lt|value"
  ]
}
```

### k30_seed2:B_10

```json
{
  "answer_id": "k30_seed2:B_10",
  "qid": "B_10",
  "category": "B",
  "source_tag": "k30_seed2",
  "level": "k30",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|平季",
      "T2|桂林市|low|value",
      "T1|南宁市|None|label|高峰期",
      "T2|南宁市|high|value",
      "T2|桂林市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T2|桂林市|low|value",
      "T1|南宁市|None|label|高峰期",
      "T2|南宁市|high|value",
      "T2|桂林市|low|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|平季",
      "T2|桂林市/南宁市|lt|value",
      "T1|南宁市|None|label|高峰期",
      "T2|桂林市/南宁市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|平季",
      "T2|桂林市/南宁市|lt|value",
      "T1|南宁市|None|label|高峰期",
      "T2|桂林市/南宁市|lt|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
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
  "extra_keys": [],
  "missing_keys": []
}
```

### k30_seed2:B_13

```json
{
  "answer_id": "k30_seed2:B_13",
  "qid": "B_13",
  "category": "B",
  "source_tag": "k30_seed2",
  "level": "k30",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|南宁市|None|label|高峰期",
      "T1|桂林市|None|label|平季"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|高峰期",
      "T1|桂林市|None|label|平季"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|高峰期",
      "T1|桂林市|None|label|平季"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|高峰期",
      "T1|桂林市|None|label|平季"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|南宁市|None|label|高峰期",
      "T1|桂林市|None|label|平季"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|高峰期",
      "T1|桂林市|None|label|平季"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|高峰期",
      "T1|桂林市|None|label|平季"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|高峰期",
      "T1|桂林市|None|label|平季"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### k30_seed2:B_15

```json
{
  "answer_id": "k30_seed2:B_15",
  "qid": "B_15",
  "category": "B",
  "source_tag": "k30_seed2",
  "level": "k30",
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
  "missing_keys": [
    "T1|桂林市|None|label|次高峰"
  ]
}
```

### k30_seed2:B_17

```json
{
  "answer_id": "k30_seed2:B_17",
  "qid": "B_17",
  "category": "B",
  "source_tag": "k30_seed2",
  "level": "k30",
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

### k30_seed2:B_18

```json
{
  "answer_id": "k30_seed2:B_18",
  "qid": "B_18",
  "category": "B",
  "source_tag": "k30_seed2",
  "level": "k30",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|南宁市|None|label|平季"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|平季"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|平季"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|平季"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|南宁市|None|label|平季"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|平季"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|平季"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|平季"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### k30_seed2:B_22

```json
{
  "answer_id": "k30_seed2:B_22",
  "qid": "B_22",
  "category": "B",
  "source_tag": "k30_seed2",
  "level": "k30",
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

### k30_seed2:B_23

```json
{
  "answer_id": "k30_seed2:B_23",
  "qid": "B_23",
  "category": "B",
  "source_tag": "k30_seed2",
  "level": "k30",
  "ambiguous_count": 2,
  "extractor": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T2|北海市|low|value"
    ],
    "scorable_keys": [],
    "comparison_keys": [
      "T2|北海市/桂林市|lt|value"
    ],
    "comparison_scorable_keys": []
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
    "T2|北海市/桂林市|lt|value"
  ],
  "missing_keys": [
    "T1|桂林市|None|label|次高峰"
  ]
}
```

### k30_seed2:C_02

```json
{
  "answer_id": "k30_seed2:C_02",
  "qid": "C_02",
  "category": "C",
  "source_tag": "k30_seed2",
  "level": "k30",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|7|None|label|高峰期",
      "T2|7|high|value",
      "T1|8|None|label|次高峰",
      "T2|8|low|label"
    ],
    "scorable_keys": [
      "T1|7|None|label|高峰期",
      "T2|7|high|value",
      "T1|8|None|label|次高峰",
      "T2|8|low|label"
    ],
    "comparison_keys": [
      "T1|7|None|label|高峰期",
      "T2|8/7|lt|value",
      "T1|8|None|label|次高峰",
      "T2|8/7|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|高峰期",
      "T2|8/7|lt|value",
      "T1|8|None|label|次高峰",
      "T2|8/7|lt|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|次高峰",
      "T2|8/7|lt|value",
      "T2|8|low|label"
    ],
    "scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|次高峰",
      "T2|8/7|lt|value",
      "T2|8|low|label"
    ],
    "comparison_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|次高峰",
      "T2|8/7|lt|value",
      "T2|8/7|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|高峰期",
      "T1|8|None|label|次高峰",
      "T2|8/7|lt|value",
      "T2|8/7|lt|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### k30_seed2:C_08

```json
{
  "answer_id": "k30_seed2:C_08",
  "qid": "C_08",
  "category": "C",
  "source_tag": "k30_seed2",
  "level": "k30",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "near_tie_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|次高峰",
      "T2|10/8|lt|value",
      "T2|8|low|value"
    ],
    "scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|次高峰",
      "T2|10/8|lt|value",
      "T2|8/10|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|次高峰",
      "T1|10|None|label|次高峰"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|10/8|lt|value",
    "T2|8/10|lt|value"
  ]
}
```

### k30_seed2:C_11

```json
{
  "answer_id": "k30_seed2:C_11",
  "qid": "C_11",
  "category": "C",
  "source_tag": "k30_seed2",
  "level": "k30",
  "ambiguous_count": 5,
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

### k30_seed2:C_12

```json
{
  "answer_id": "k30_seed2:C_12",
  "qid": "C_12",
  "category": "C",
  "source_tag": "k30_seed2",
  "level": "k30",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|8|None|label|平季",
      "T1|10|None|label|高峰期",
      "T2|8|low|value",
      "T2|8|low|label"
    ],
    "scorable_keys": [
      "T1|8|None|label|平季",
      "T1|10|None|label|高峰期",
      "T2|8|low|value",
      "T2|8|low|label"
    ],
    "comparison_keys": [
      "T1|8|None|label|平季",
      "T1|10|None|label|高峰期",
      "T2|8/10|lt|value",
      "T2|8/10|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|平季",
      "T1|10|None|label|高峰期",
      "T2|8/10|lt|value",
      "T2|8/10|lt|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|8|None|label|平季",
      "T1|10|None|label|高峰期",
      "T2|8|low|value",
      "T2|8|low|label"
    ],
    "scorable_keys": [
      "T1|8|None|label|平季",
      "T1|10|None|label|高峰期",
      "T2|8|low|value",
      "T2|8|low|label"
    ],
    "comparison_keys": [
      "T1|8|None|label|平季",
      "T1|10|None|label|高峰期",
      "T2|8/10|lt|value",
      "T2|8/10|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|平季",
      "T1|10|None|label|高峰期",
      "T2|8/10|lt|value",
      "T2|8/10|lt|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### k30_seed2:C_13

```json
{
  "answer_id": "k30_seed2:C_13",
  "qid": "C_13",
  "category": "C",
  "source_tag": "k30_seed2",
  "level": "k30",
  "ambiguous_count": 1,
  "extractor": {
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
  "gold": {
    "status": "retrieval_miss",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|6|None|label|次高峰",
      "T2|6|low|label"
    ],
    "scorable_keys": [
      "T1|6|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|6|None|label|次高峰",
      "T2|6/2|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|6|None|label|次高峰"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|6/2|lt|label"
  ]
}
```

### k30_seed2:C_15

```json
{
  "answer_id": "k30_seed2:C_15",
  "qid": "C_15",
  "category": "C",
  "source_tag": "k30_seed2",
  "level": "k30",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T4|3|low|label",
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|6|high|label"
    ],
    "scorable_keys": [
      "T4|3|low|label",
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|6|high|label"
    ],
    "comparison_keys": [
      "T4|3|low|label",
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|6|high|label"
    ],
    "comparison_scorable_keys": [
      "T4|3|low|label",
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|6|high|label"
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
      "T4|3|low|label",
      "T4|7|high|label",
      "T4|6|high|label"
    ],
    "scorable_keys": [
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|3|low|label",
      "T4|7|high|label",
      "T4|6|high|label"
    ],
    "comparison_keys": [
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|3|low|label",
      "T4|7|high|label",
      "T4|6|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|3|None|label|淡季",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|3|low|label",
      "T4|7|high|label",
      "T4|6|high|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T4|7|high|label"
  ]
}
```

### k30_seed2:C_17

```json
{
  "answer_id": "k30_seed2:C_17",
  "qid": "C_17",
  "category": "C",
  "source_tag": "k30_seed2",
  "level": "k30",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|5|None|label|高峰期",
      "T1|7|None|label|高峰期",
      "T4|7|high|label"
    ],
    "scorable_keys": [
      "T1|5|None|label|高峰期",
      "T1|7|None|label|高峰期",
      "T4|7|high|label"
    ],
    "comparison_keys": [
      "T1|5|None|label|高峰期",
      "T1|7|None|label|高峰期",
      "T4|7|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|5|None|label|高峰期",
      "T1|7|None|label|高峰期",
      "T4|7|high|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|5|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|6|low|label",
      "T4|7|high|label"
    ],
    "scorable_keys": [
      "T1|5|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|6|low|label",
      "T4|7|high|label"
    ],
    "comparison_keys": [
      "T1|5|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|6|low|label",
      "T4|7|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|5|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T1|7|None|label|高峰期",
      "T4|6|low|label",
      "T4|7|high|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T1|6|None|label|次高峰",
    "T4|6|low|label"
  ]
}
```

### k30_seed2:C_18

```json
{
  "answer_id": "k30_seed2:C_18",
  "qid": "C_18",
  "category": "C",
  "source_tag": "k30_seed2",
  "level": "k30",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|淡季",
      "T1|12|None|label|平季",
      "T4|12|high|label",
      "T4|5|low|label"
    ],
    "scorable_keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|淡季",
      "T1|12|None|label|平季",
      "T4|12|high|label",
      "T4|5|low|label"
    ],
    "comparison_keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|淡季",
      "T1|12|None|label|平季",
      "T4|12|high|label",
      "T4|5|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|淡季",
      "T1|12|None|label|平季",
      "T4|12|high|label",
      "T4|5|low|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|淡季",
      "T1|12|None|label|平季",
      "T2|1/12|lt|value",
      "T2|5/12|lt|value",
      "T4|1|low|label",
      "T4|5|low|label"
    ],
    "scorable_keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|淡季",
      "T1|12|None|label|平季",
      "T2|1/12|lt|value",
      "T2|5/12|lt|value",
      "T4|1|low|label",
      "T4|5|low|label"
    ],
    "comparison_keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|淡季",
      "T1|12|None|label|平季",
      "T2|1/12|lt|value",
      "T2|5/12|lt|value",
      "T4|1|low|label",
      "T4|5|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|淡季",
      "T1|12|None|label|平季",
      "T2|1/12|lt|value",
      "T2|5/12|lt|value",
      "T4|1|low|label",
      "T4|5|low|label"
    ]
  },
  "extra_keys": [
    "T4|12|high|label"
  ],
  "missing_keys": [
    "T2|1/12|lt|value",
    "T2|5/12|lt|value",
    "T4|1|low|label"
  ]
}
```

### k30_seed2:C_19

```json
{
  "answer_id": "k30_seed2:C_19",
  "qid": "C_19",
  "category": "C",
  "source_tag": "k30_seed2",
  "level": "k30",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|4|None|label|次高峰",
      "T1|5|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T4|4|low|label"
    ],
    "scorable_keys": [
      "T1|4|None|label|次高峰",
      "T1|5|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T4|4|low|label"
    ],
    "comparison_keys": [
      "T1|4|None|label|次高峰",
      "T1|5|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T4|4|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|4|None|label|次高峰",
      "T1|5|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T4|4|low|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": false,
    "aligned_clean": false,
    "keys": [
      "T1|4|None|label|次高峰",
      "T1|5|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T4|4|low|label",
      "T4|6|low|label",
      "T4|5|high|label"
    ],
    "scorable_keys": [
      "T1|4|None|label|次高峰",
      "T1|5|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T4|4|low|label",
      "T4|6|low|label",
      "T4|5|high|label"
    ],
    "comparison_keys": [
      "T1|4|None|label|次高峰",
      "T1|5|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T4|4|low|label",
      "T4|6|low|label",
      "T4|5|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|4|None|label|次高峰",
      "T1|5|None|label|高峰期",
      "T1|6|None|label|次高峰",
      "T4|4|low|label",
      "T4|6|low|label",
      "T4|5|high|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T4|5|high|label",
    "T4|6|low|label"
  ]
}
```

### k70_seed2:B_03

```json
{
  "answer_id": "k70_seed2:B_03",
  "qid": "B_03",
  "category": "B",
  "source_tag": "k70_seed2",
  "level": "k70",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季"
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
      "T2|桂林市|low|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|桂林市/南宁市|lt|value"
  ]
}
```

### k70_seed2:B_04

```json
{
  "answer_id": "k70_seed2:B_04",
  "qid": "B_04",
  "category": "B",
  "source_tag": "k70_seed2",
  "level": "k70",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T2|北海市|low|value",
      "T1|北海市|None|label|次高峰"
    ],
    "scorable_keys": [
      "T2|北海市|low|value",
      "T1|北海市|None|label|次高峰"
    ],
    "comparison_keys": [
      "T2|北海市|low|value",
      "T1|北海市|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T2|北海市|low|value",
      "T1|北海市|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|北海市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|高峰期",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/南宁市|lt|value"
    ],
    "scorable_keys": [
      "T1|北海市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|高峰期",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/南宁市|lt|value"
    ],
    "comparison_keys": [
      "T1|北海市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|高峰期",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/南宁市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|北海市|None|label|次高峰",
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|高峰期",
      "T2|北海市|low|value",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/南宁市|lt|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T1|南宁市|None|label|高峰期",
    "T1|桂林市|None|label|高峰期",
    "T2|北海市/南宁市|lt|value",
    "T2|北海市/桂林市|lt|value"
  ]
}
```

### k70_seed2:B_05

```json
{
  "answer_id": "k70_seed2:B_05",
  "qid": "B_05",
  "category": "B",
  "source_tag": "k70_seed2",
  "level": "k70",
  "ambiguous_count": 0,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|淡季"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|淡季"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|淡季"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|淡季",
      "T1|北海市|None|label|淡季"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### k70_seed2:B_06

```json
{
  "answer_id": "k70_seed2:B_06",
  "qid": "B_06",
  "category": "B",
  "source_tag": "k70_seed2",
  "level": "k70",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|淡季",
      "T2|北海市|low|value",
      "T2|北海市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|淡季",
      "T2|北海市|low|value",
      "T2|北海市|low|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|淡季",
      "T2|北海市|low|value",
      "T2|北海市|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|淡季",
      "T2|北海市|low|value",
      "T2|北海市|low|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|淡季",
      "T2|北海市|low|value",
      "T2|北海市|low|label",
      "T2|桂林市|high|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|淡季",
      "T2|北海市|low|value",
      "T2|北海市|low|label",
      "T2|桂林市|high|value"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|淡季",
      "T2|北海市|low|value",
      "T2|北海市|low|label",
      "T2|桂林市|high|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|南宁市|None|label|次高峰",
      "T1|北海市|None|label|淡季",
      "T2|北海市|low|value",
      "T2|北海市|low|label",
      "T2|桂林市|high|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|桂林市|high|value"
  ]
}
```

### k70_seed2:B_07

```json
{
  "answer_id": "k70_seed2:B_07",
  "qid": "B_07",
  "category": "B",
  "source_tag": "k70_seed2",
  "level": "k70",
  "ambiguous_count": 0,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季"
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
  "missing_keys": [
    "T2|桂林市|low|label",
    "T2|桂林市|low|value"
  ]
}
```

### k70_seed2:B_08

```json
{
  "answer_id": "k70_seed2:B_08",
  "qid": "B_08",
  "category": "B",
  "source_tag": "k70_seed2",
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
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|高峰期",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|高峰期",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市|low|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|高峰期",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/桂林市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|高峰期",
      "T1|北海市|None|label|高峰期",
      "T2|北海市/桂林市|lt|value",
      "T2|北海市/桂林市|lt|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T1|北海市|None|label|高峰期",
    "T1|桂林市|None|label|高峰期",
    "T2|北海市/桂林市|lt|label",
    "T2|北海市/桂林市|lt|value"
  ]
}
```

### k70_seed2:B_10

```json
{
  "answer_id": "k70_seed2:B_10",
  "qid": "B_10",
  "category": "B",
  "source_tag": "k70_seed2",
  "level": "k70",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|淡季",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label",
      "T1|南宁市|None|label|高峰期"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|淡季",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label",
      "T1|南宁市|None|label|高峰期"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|桂林市/南宁市|lt|label",
      "T1|南宁市|None|label|高峰期"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|桂林市/南宁市|lt|label",
      "T1|南宁市|None|label|高峰期"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|桂林市|None|label|淡季",
      "T1|南宁市|None|label|高峰期",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|淡季",
      "T1|南宁市|None|label|高峰期",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季",
      "T1|南宁市|None|label|高峰期",
      "T2|桂林市/南宁市|lt|value",
      "T2|桂林市/南宁市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|淡季",
      "T1|南宁市|None|label|高峰期",
      "T2|桂林市/南宁市|lt|value",
      "T2|桂林市/南宁市|lt|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### k70_seed2:B_13

```json
{
  "answer_id": "k70_seed2:B_13",
  "qid": "B_13",
  "category": "B",
  "source_tag": "k70_seed2",
  "level": "k70",
  "ambiguous_count": 2,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|南宁市|None|label|高峰期",
      "T1|桂林市|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|高峰期",
      "T1|桂林市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|高峰期",
      "T1|桂林市|None|label|淡季"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|高峰期",
      "T1|桂林市|None|label|淡季"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|南宁市|None|label|高峰期",
      "T1|桂林市|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|高峰期",
      "T1|桂林市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|高峰期",
      "T1|桂林市|None|label|淡季"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|高峰期",
      "T1|桂林市|None|label|淡季"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### k70_seed2:B_15

```json
{
  "answer_id": "k70_seed2:B_15",
  "qid": "B_15",
  "category": "B",
  "source_tag": "k70_seed2",
  "level": "k70",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|南宁市|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|次高峰"
    ]
  },
  "gold": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|南宁市|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|次高峰"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### k70_seed2:B_17

```json
{
  "answer_id": "k70_seed2:B_17",
  "qid": "B_17",
  "category": "B",
  "source_tag": "k70_seed2",
  "level": "k70",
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

### k70_seed2:B_18

```json
{
  "answer_id": "k70_seed2:B_18",
  "qid": "B_18",
  "category": "B",
  "source_tag": "k70_seed2",
  "level": "k70",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|淡季",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|淡季",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|桂林市/南宁市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|桂林市/南宁市|lt|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|淡季",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label"
    ],
    "scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|淡季",
      "T2|桂林市|low|value",
      "T2|桂林市|low|label"
    ],
    "comparison_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|桂林市/南宁市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|南宁市|None|label|次高峰",
      "T1|桂林市|None|label|淡季",
      "T2|桂林市/南宁市|lt|value",
      "T2|桂林市/南宁市|lt|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### k70_seed2:B_22

```json
{
  "answer_id": "k70_seed2:B_22",
  "qid": "B_22",
  "category": "B",
  "source_tag": "k70_seed2",
  "level": "k70",
  "ambiguous_count": 0,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季"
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
      "T2|桂林市/北海市|lt|value",
      "T2|桂林市/北海市|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|桂林市/北海市|lt|label",
    "T2|桂林市/北海市|lt|value"
  ]
}
```

### k70_seed2:B_23

```json
{
  "answer_id": "k70_seed2:B_23",
  "qid": "B_23",
  "category": "B",
  "source_tag": "k70_seed2",
  "level": "k70",
  "ambiguous_count": 1,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|桂林市|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季"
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
      "T2|桂林市|low|value"
    ],
    "scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|桂林市|None|label|淡季",
      "T2|桂林市/北海市|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|桂林市|None|label|淡季"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|桂林市/北海市|lt|value"
  ]
}
```

### k70_seed2:C_02

```json
{
  "answer_id": "k70_seed2:C_02",
  "qid": "C_02",
  "category": "C",
  "source_tag": "k70_seed2",
  "level": "k70",
  "ambiguous_count": 0,
  "extractor": {
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|7|None|label|次高峰",
      "T1|8|None|label|淡季"
    ],
    "scorable_keys": [
      "T1|7|None|label|次高峰",
      "T1|8|None|label|淡季"
    ],
    "comparison_keys": [
      "T1|7|None|label|次高峰",
      "T1|8|None|label|淡季"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|次高峰",
      "T1|8|None|label|淡季"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|7|None|label|次高峰",
      "T1|8|None|label|淡季",
      "T2|8|low|value",
      "T2|8|low|label"
    ],
    "scorable_keys": [
      "T1|7|None|label|次高峰",
      "T1|8|None|label|淡季",
      "T2|8|low|value",
      "T2|8|low|label"
    ],
    "comparison_keys": [
      "T1|7|None|label|次高峰",
      "T1|8|None|label|淡季",
      "T2|8/7|lt|value",
      "T2|8/7|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|7|None|label|次高峰",
      "T1|8|None|label|淡季",
      "T2|8/7|lt|value",
      "T2|8/7|lt|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T2|8/7|lt|label",
    "T2|8/7|lt|value"
  ]
}
```

### k70_seed2:C_08

```json
{
  "answer_id": "k70_seed2:C_08",
  "qid": "C_08",
  "category": "C",
  "source_tag": "k70_seed2",
  "level": "k70",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|8|None|label|淡季",
      "T1|10|None|label|次高峰",
      "T2|8|low|value",
      "T2|8|low|label"
    ],
    "scorable_keys": [
      "T1|8|None|label|淡季",
      "T1|10|None|label|次高峰",
      "T2|8|low|value",
      "T2|8|low|label"
    ],
    "comparison_keys": [
      "T1|8|None|label|淡季",
      "T1|10|None|label|次高峰",
      "T2|8/10|lt|value",
      "T2|8/10|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|淡季",
      "T1|10|None|label|次高峰",
      "T2|8/10|lt|value",
      "T2|8/10|lt|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|8|None|label|淡季",
      "T1|10|None|label|次高峰",
      "T2|8|low|value",
      "T2|8|low|label"
    ],
    "scorable_keys": [
      "T1|8|None|label|淡季",
      "T1|10|None|label|次高峰",
      "T2|8|low|value",
      "T2|8|low|label"
    ],
    "comparison_keys": [
      "T1|8|None|label|淡季",
      "T1|10|None|label|次高峰",
      "T2|8/10|lt|value",
      "T2|8/10|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|淡季",
      "T1|10|None|label|次高峰",
      "T2|8/10|lt|value",
      "T2|8/10|lt|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### k70_seed2:C_11

```json
{
  "answer_id": "k70_seed2:C_11",
  "qid": "C_11",
  "category": "C",
  "source_tag": "k70_seed2",
  "level": "k70",
  "ambiguous_count": 3,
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
    "status": "label_only",
    "aligned": null,
    "aligned_clean": null,
    "keys": [
      "T1|4|None|label|次高峰"
    ],
    "scorable_keys": [
      "T1|4|None|label|次高峰"
    ],
    "comparison_keys": [
      "T1|4|None|label|次高峰"
    ],
    "comparison_scorable_keys": [
      "T1|4|None|label|次高峰"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T1|4|None|label|次高峰"
  ]
}
```

### k70_seed2:C_12

```json
{
  "answer_id": "k70_seed2:C_12",
  "qid": "C_12",
  "category": "C",
  "source_tag": "k70_seed2",
  "level": "k70",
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
    "aligned_clean": false,
    "keys": [
      "T1|8|None|label|淡季",
      "T1|10|None|label|高峰期",
      "T2|8|low|value",
      "T2|8|low|label"
    ],
    "scorable_keys": [
      "T1|8|None|label|淡季",
      "T1|10|None|label|高峰期",
      "T2|8|low|value",
      "T2|8|low|label"
    ],
    "comparison_keys": [
      "T1|8|None|label|淡季",
      "T1|10|None|label|高峰期",
      "T2|8/10|lt|value",
      "T2|8/10|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|8|None|label|淡季",
      "T1|10|None|label|高峰期",
      "T2|8/10|lt|value",
      "T2|8/10|lt|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T1|10|None|label|高峰期",
    "T1|8|None|label|淡季",
    "T2|8/10|lt|label",
    "T2|8/10|lt|value"
  ]
}
```

### k70_seed2:C_13

```json
{
  "answer_id": "k70_seed2:C_13",
  "qid": "C_13",
  "category": "C",
  "source_tag": "k70_seed2",
  "level": "k70",
  "ambiguous_count": 0,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|2|None|label|平季",
      "T1|6|None|label|高峰期",
      "T2|2|low|label",
      "T2|2|low|value"
    ],
    "scorable_keys": [
      "T1|2|None|label|平季",
      "T1|6|None|label|高峰期",
      "T2|2|low|label",
      "T2|2|low|value"
    ],
    "comparison_keys": [
      "T1|2|None|label|平季",
      "T1|6|None|label|高峰期",
      "T2|2/6|lt|label",
      "T2|2/6|lt|value"
    ],
    "comparison_scorable_keys": [
      "T1|2|None|label|平季",
      "T1|6|None|label|高峰期",
      "T2|2/6|lt|label",
      "T2|2/6|lt|value"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|2|None|label|平季",
      "T1|6|None|label|高峰期",
      "T2|2|low|value",
      "T2|2|low|label"
    ],
    "scorable_keys": [
      "T1|2|None|label|平季",
      "T1|6|None|label|高峰期",
      "T2|2|low|value",
      "T2|2|low|label"
    ],
    "comparison_keys": [
      "T1|2|None|label|平季",
      "T1|6|None|label|高峰期",
      "T2|2/6|lt|value",
      "T2|2/6|lt|label"
    ],
    "comparison_scorable_keys": [
      "T1|2|None|label|平季",
      "T1|6|None|label|高峰期",
      "T2|2/6|lt|value",
      "T2|2/6|lt|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

### k70_seed2:C_15

```json
{
  "answer_id": "k70_seed2:C_15",
  "qid": "C_15",
  "category": "C",
  "source_tag": "k70_seed2",
  "level": "k70",
  "ambiguous_count": 4,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T4|3|low|label"
    ],
    "scorable_keys": [
      "T4|3|low|label"
    ],
    "comparison_keys": [
      "T4|3|low|label"
    ],
    "comparison_scorable_keys": [
      "T4|3|low|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": true,
    "keys": [
      "T1|3|None|label|淡季",
      "T4|3|low|label",
      "T4|5|high|label",
      "T4|6|high|label"
    ],
    "scorable_keys": [
      "T1|3|None|label|淡季",
      "T4|3|low|label",
      "T4|5|high|label",
      "T4|6|high|label"
    ],
    "comparison_keys": [
      "T1|3|None|label|淡季",
      "T4|3|low|label",
      "T4|5|high|label",
      "T4|6|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|3|None|label|淡季",
      "T4|3|low|label",
      "T4|5|high|label",
      "T4|6|high|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T1|3|None|label|淡季",
    "T4|5|high|label",
    "T4|6|high|label"
  ]
}
```

### k70_seed2:C_17

```json
{
  "answer_id": "k70_seed2:C_17",
  "qid": "C_17",
  "category": "C",
  "source_tag": "k70_seed2",
  "level": "k70",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T4|5|high|label",
      "T1|5|None|label|高峰期",
      "T1|1|None|label|淡季",
      "T4|1|low|label"
    ],
    "scorable_keys": [
      "T4|5|high|label",
      "T1|5|None|label|高峰期",
      "T1|1|None|label|淡季",
      "T4|1|low|label"
    ],
    "comparison_keys": [
      "T4|5|high|label",
      "T1|5|None|label|高峰期",
      "T1|1|None|label|淡季",
      "T4|1|low|label"
    ],
    "comparison_scorable_keys": [
      "T4|5|high|label",
      "T1|5|None|label|高峰期",
      "T1|1|None|label|淡季",
      "T4|1|low|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|5|None|label|高峰期",
      "T1|6|None|label|高峰期",
      "T1|1|None|label|淡季",
      "T4|5|high|label",
      "T4|1|low|label"
    ],
    "scorable_keys": [
      "T1|5|None|label|高峰期",
      "T1|6|None|label|高峰期",
      "T1|1|None|label|淡季",
      "T4|5|high|label",
      "T4|1|low|label"
    ],
    "comparison_keys": [
      "T1|5|None|label|高峰期",
      "T1|6|None|label|高峰期",
      "T1|1|None|label|淡季",
      "T4|5|high|label",
      "T4|1|low|label"
    ],
    "comparison_scorable_keys": [
      "T1|5|None|label|高峰期",
      "T1|6|None|label|高峰期",
      "T1|1|None|label|淡季",
      "T4|5|high|label",
      "T4|1|low|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T1|6|None|label|高峰期"
  ]
}
```

### k70_seed2:C_18

```json
{
  "answer_id": "k70_seed2:C_18",
  "qid": "C_18",
  "category": "C",
  "source_tag": "k70_seed2",
  "level": "k70",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|淡季",
      "T4|5|low|label",
      "T4|10|high|label"
    ],
    "scorable_keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|淡季",
      "T4|5|low|label",
      "T4|10|high|label"
    ],
    "comparison_keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|淡季",
      "T4|5|low|label",
      "T4|10|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|淡季",
      "T4|5|low|label",
      "T4|10|high|label"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|淡季",
      "T1|10|None|label|高峰期",
      "T4|5|low|label",
      "T4|1|low|label",
      "T4|10|high|label"
    ],
    "scorable_keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|淡季",
      "T1|10|None|label|高峰期",
      "T4|5|low|label",
      "T4|1|low|label",
      "T4|10|high|label"
    ],
    "comparison_keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|淡季",
      "T1|10|None|label|高峰期",
      "T4|5|low|label",
      "T4|1|low|label",
      "T4|10|high|label"
    ],
    "comparison_scorable_keys": [
      "T1|1|None|label|淡季",
      "T1|5|None|label|淡季",
      "T1|10|None|label|高峰期",
      "T4|5|low|label",
      "T4|1|low|label",
      "T4|10|high|label"
    ]
  },
  "extra_keys": [],
  "missing_keys": [
    "T1|10|None|label|高峰期",
    "T4|1|low|label"
  ]
}
```

### k70_seed2:C_19

```json
{
  "answer_id": "k70_seed2:C_19",
  "qid": "C_19",
  "category": "C",
  "source_tag": "k70_seed2",
  "level": "k70",
  "ambiguous_count": 1,
  "extractor": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|3|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|6|None|label|高峰期",
      "T4|5|high|label",
      "T3|3/6|None|value"
    ],
    "scorable_keys": [
      "T1|3|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|6|None|label|高峰期",
      "T4|5|high|label",
      "T3|3/6|None|value"
    ],
    "comparison_keys": [
      "T1|3|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|6|None|label|高峰期",
      "T4|5|high|label",
      "T3|3/6|None|value"
    ],
    "comparison_scorable_keys": [
      "T1|3|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|6|None|label|高峰期",
      "T4|5|high|label",
      "T3|3/6|None|value"
    ]
  },
  "gold": {
    "status": "ok",
    "aligned": true,
    "aligned_clean": false,
    "keys": [
      "T1|3|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|6|None|label|高峰期",
      "T4|5|high|label",
      "T3|3/6|None|value"
    ],
    "scorable_keys": [
      "T1|3|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|6|None|label|高峰期",
      "T4|5|high|label",
      "T3|3/6|None|value"
    ],
    "comparison_keys": [
      "T1|3|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|6|None|label|高峰期",
      "T4|5|high|label",
      "T3|3/6|None|value"
    ],
    "comparison_scorable_keys": [
      "T1|3|None|label|高峰期",
      "T1|5|None|label|高峰期",
      "T1|6|None|label|高峰期",
      "T4|5|high|label",
      "T3|3/6|None|value"
    ]
  },
  "extra_keys": [],
  "missing_keys": []
}
```

