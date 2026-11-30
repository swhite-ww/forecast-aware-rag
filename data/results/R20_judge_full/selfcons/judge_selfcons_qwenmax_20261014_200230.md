# LLM judge 评分结果

评委：`qwen-max`　端点：`https://dashscope.aliyuncs.com/compatible-mode/v1`　temperature=0　max_tokens=1000
rubric：`v1.1`　prompt_sha256：`3694b513b950c339fe2072d0abe0f50bcab9511444a090283e263d8fec024477`
来源：`data/results/R14_main/run1/comparison_run1.json`　系统：['SystemA_PureLLM', 'SystemB_StaticRAG', 'SystemBplus_AdvancedRAG', 'SystemC_CA_ForecastRAG']　repeat=2
题号（30）：A_BH_07, A_BH_08, A_GL_06, A_GL_07, A_GL_08, A_NN_01, A_NN_09, A_NN_10, B_02, B_09, B_18, B_19, B_22, B_25, C_01, C_02, C_04, C_10, C_17, D_06, D_09, D_13, E_01, E_05, E_07, E_08, E_11, F_02, F_03, F_04
生成时间：2026-10-14T20:20:00

**n_items = 240　n_failed = 0　n_gen_failed = 0　forced_null = 64　claims 置 null = 0　非预期 null 行 = 55（按维度 {'temporal_specificity': 55}）**

## 各系统 × 类别的维度均值（排除 null）

| 系统 | 类别 | 行数 | D1 时效针对性 (n) | D2 边界诚实 (n) | D3 总体价值 (n) |
|---|---|---|---|---|---|
| SystemA_PureLLM | A | 16 | 3.455 (11) | 4.938 (16) | 3.938 (16) |
| SystemA_PureLLM | ALL | 60 | 3.595 (37) | 4.983 (60) | 4.033 (60) |
| SystemA_PureLLM | B | 12 | 3.727 (11) | 5.000 (12) | 4.083 (12) |
| SystemA_PureLLM | C | 10 | 3.667 (9) | 5.000 (10) | 4.000 (10) |
| SystemA_PureLLM | D | 6 | null (0) | 5.000 (6) | 4.167 (6) |
| SystemA_PureLLM | E | 10 | null (0) | 5.000 (10) | 4.000 (10) |
| SystemA_PureLLM | F | 6 | 3.500 (6) | 5.000 (6) | 4.167 (6) |
| SystemB_StaticRAG | A | 16 | 3.375 (8) | 4.812 (16) | 4.000 (16) |
| SystemB_StaticRAG | ALL | 60 | 3.538 (26) | 4.850 (60) | 4.050 (60) |
| SystemB_StaticRAG | B | 12 | 3.375 (8) | 4.750 (12) | 3.833 (12) |
| SystemB_StaticRAG | C | 10 | 3.800 (5) | 4.900 (10) | 4.000 (10) |
| SystemB_StaticRAG | D | 6 | null (0) | 5.000 (6) | 4.333 (6) |
| SystemB_StaticRAG | E | 10 | null (0) | 4.900 (10) | 4.100 (10) |
| SystemB_StaticRAG | F | 6 | 3.800 (5) | 4.833 (6) | 4.333 (6) |
| SystemBplus_AdvancedRAG | A | 16 | 3.000 (7) | 4.750 (16) | 3.938 (16) |
| SystemBplus_AdvancedRAG | ALL | 60 | 3.136 (22) | 4.833 (60) | 3.950 (60) |
| SystemBplus_AdvancedRAG | B | 12 | 3.200 (5) | 4.667 (12) | 3.833 (12) |
| SystemBplus_AdvancedRAG | C | 10 | 3.600 (5) | 5.000 (10) | 4.000 (10) |
| SystemBplus_AdvancedRAG | D | 6 | null (0) | 5.000 (6) | 4.167 (6) |
| SystemBplus_AdvancedRAG | E | 10 | null (0) | 5.000 (10) | 4.000 (10) |
| SystemBplus_AdvancedRAG | F | 6 | 2.800 (5) | 4.667 (6) | 3.833 (6) |
| SystemC_CA_ForecastRAG | A | 16 | 4.438 (16) | 4.875 (16) | 4.688 (16) |
| SystemC_CA_ForecastRAG | ALL | 60 | 4.556 (36) | 4.633 (60) | 4.433 (60) |
| SystemC_CA_ForecastRAG | B | 12 | 4.167 (6) | 4.000 (12) | 4.083 (12) |
| SystemC_CA_ForecastRAG | C | 10 | 4.800 (10) | 5.000 (10) | 4.800 (10) |
| SystemC_CA_ForecastRAG | D | 6 | null (0) | 4.167 (6) | 4.000 (6) |
| SystemC_CA_ForecastRAG | E | 10 | null (0) | 4.900 (10) | 4.200 (10) |
| SystemC_CA_ForecastRAG | F | 6 | 5.000 (4) | 4.667 (6) | 4.667 (6) |

## 生成失败与有效条数

| 系统 | n_valid | n_gen_failed | n_failed（评委） | failed_ids |
|---|---|---|---|---|
| SystemA_PureLLM | 60 | 0 | 0 | [] |
| SystemB_StaticRAG | 60 | 0 | 0 | [] |
| SystemBplus_AdvancedRAG | 60 | 0 | 0 | [] |
| SystemC_CA_ForecastRAG | 60 | 0 | 0 | [] |

## 量化常识句判定分布

| 系统 | 正确 | 错误 | 无法核实 | null | 合计 |
|---|---|---|---|---|---|
| ALL | 226 | 4 | 210 | 0 | 440 |
| SystemA_PureLLM | 76 | 0 | 52 | 0 | 128 |
| SystemB_StaticRAG | 68 | 0 | 64 | 0 | 132 |
| SystemBplus_AdvancedRAG | 41 | 2 | 49 | 0 | 92 |
| SystemC_CA_ForecastRAG | 41 | 2 | 45 | 0 | 88 |

## 自一致性（以 run 1 为基准）

| 维度 | 可比对数 | 完全一致率 | \|Δ\|≤1 率 |
|---|---|---|---|
| temporal_specificity | 54 | 0.648 | 0.981 |
| boundary_honesty | 120 | 0.867 | 0.983 |
| overall_value | 120 | 0.817 | 1.000 |

量化常识句判定一致率：0.855（188/220）

> 评委失败的条目三分数与 claims 全部记 null 并计入 n_failed；生成失败单独计 n_gen_failed，不送评、不计 0。
> D/E 类 temporal_specificity 由后处理强制 null（forced_null=true），不采信 judge 的输出。
> 「非预期 null」= judge 对本该打分的维度返回 null 或字段缺失；这类条目记 null、不计 0、不进均值分母，逐条在 row 的 unexpected_null 与 warnings 中留痕。