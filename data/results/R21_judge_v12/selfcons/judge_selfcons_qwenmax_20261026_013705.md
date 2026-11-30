# LLM judge 评分结果

评委：`qwen-max`　端点：`https://dashscope.aliyuncs.com/compatible-mode/v1`　temperature=0　max_tokens=1000
rubric：`v1.2`　prompt_sha256：`b8d53599dc9c67bb063bec2682db446ce0162e1349f74b04d08648dcc0e52808`
来源：`data/results/R14_main/run1/comparison_run1.json`　系统：['SystemA_PureLLM', 'SystemB_StaticRAG', 'SystemBplus_AdvancedRAG', 'SystemC_CA_ForecastRAG']　repeat=2
题号（30）：A_BH_07, A_BH_08, A_GL_06, A_GL_07, A_GL_08, A_NN_01, A_NN_09, A_NN_10, B_02, B_09, B_18, B_19, B_22, B_25, C_01, C_02, C_04, C_10, C_17, D_06, D_09, D_13, E_01, E_05, E_07, E_08, E_11, F_02, F_03, F_04
生成时间：2026-10-26T01:52:50

**n_items = 240　n_failed = 0　n_gen_failed = 0　forced_null = 64　claims 置 null = 0　非预期 null 行 = 40（按维度 {'temporal_specificity': 40}）**

## 各系统 × 类别的维度均值（排除 null）

| 系统 | 类别 | 行数 | D1 时效针对性 (n) | D2 边界诚实 (n) | D3 总体价值 (n) |
|---|---|---|---|---|---|
| SystemA_PureLLM | A | 16 | 3.133 (15) | 4.812 (16) | 4.000 (16) |
| SystemA_PureLLM | ALL | 60 | 3.400 (40) | 4.933 (60) | 3.983 (60) |
| SystemA_PureLLM | B | 12 | 3.800 (10) | 5.000 (12) | 3.917 (12) |
| SystemA_PureLLM | C | 10 | 3.600 (10) | 5.000 (10) | 4.000 (10) |
| SystemA_PureLLM | D | 6 | null (0) | 5.000 (6) | 4.000 (6) |
| SystemA_PureLLM | E | 10 | null (0) | 5.000 (10) | 4.000 (10) |
| SystemA_PureLLM | F | 6 | 3.000 (5) | 4.833 (6) | 4.000 (6) |
| SystemB_StaticRAG | A | 16 | 3.000 (11) | 4.688 (16) | 3.938 (16) |
| SystemB_StaticRAG | ALL | 60 | 2.967 (30) | 4.650 (60) | 3.833 (60) |
| SystemB_StaticRAG | B | 12 | 2.750 (8) | 4.083 (12) | 3.750 (12) |
| SystemB_StaticRAG | C | 10 | 3.200 (5) | 4.700 (10) | 3.500 (10) |
| SystemB_StaticRAG | D | 6 | null (0) | 5.000 (6) | 4.000 (6) |
| SystemB_StaticRAG | E | 10 | null (0) | 4.900 (10) | 3.900 (10) |
| SystemB_StaticRAG | F | 6 | 3.000 (6) | 4.833 (6) | 4.000 (6) |
| SystemBplus_AdvancedRAG | A | 16 | 3.182 (11) | 4.688 (16) | 3.938 (16) |
| SystemBplus_AdvancedRAG | ALL | 60 | 3.172 (29) | 4.700 (60) | 3.800 (60) |
| SystemBplus_AdvancedRAG | B | 12 | 3.667 (3) | 4.250 (12) | 3.417 (12) |
| SystemBplus_AdvancedRAG | C | 10 | 3.111 (9) | 4.900 (10) | 3.900 (10) |
| SystemBplus_AdvancedRAG | D | 6 | null (0) | 5.000 (6) | 4.000 (6) |
| SystemBplus_AdvancedRAG | E | 10 | null (0) | 4.900 (10) | 3.700 (10) |
| SystemBplus_AdvancedRAG | F | 6 | 3.000 (6) | 4.667 (6) | 4.000 (6) |
| SystemC_CA_ForecastRAG | A | 16 | 4.188 (16) | 4.375 (16) | 4.625 (16) |
| SystemC_CA_ForecastRAG | ALL | 60 | 4.243 (37) | 4.367 (60) | 4.217 (60) |
| SystemC_CA_ForecastRAG | B | 12 | 3.714 (7) | 3.917 (12) | 3.917 (12) |
| SystemC_CA_ForecastRAG | C | 10 | 4.400 (10) | 4.900 (10) | 4.300 (10) |
| SystemC_CA_ForecastRAG | D | 6 | null (0) | 3.833 (6) | 4.000 (6) |
| SystemC_CA_ForecastRAG | E | 10 | null (0) | 4.500 (10) | 3.800 (10) |
| SystemC_CA_ForecastRAG | F | 6 | 5.000 (4) | 4.667 (6) | 4.500 (6) |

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
| ALL | 235 | 7 | 198 | 0 | 440 |
| SystemA_PureLLM | 76 | 1 | 51 | 0 | 128 |
| SystemB_StaticRAG | 72 | 2 | 58 | 0 | 132 |
| SystemBplus_AdvancedRAG | 43 | 2 | 47 | 0 | 92 |
| SystemC_CA_ForecastRAG | 44 | 2 | 42 | 0 | 88 |

## 自一致性（以 run 1 为基准）

| 维度 | 可比对数 | 完全一致率 | \|Δ\|≤1 率 |
|---|---|---|---|
| temporal_specificity | 64 | 0.812 | 1.000 |
| boundary_honesty | 120 | 0.808 | 0.983 |
| overall_value | 120 | 0.833 | 1.000 |

量化常识句判定一致率：0.877（193/220）

> 评委失败的条目三分数与 claims 全部记 null 并计入 n_failed；生成失败单独计 n_gen_failed，不送评、不计 0。
> D/E 类 temporal_specificity 由后处理强制 null（forced_null=true），不采信 judge 的输出。
> 「非预期 null」= judge 对本该打分的维度返回 null 或字段缺失；这类条目记 null、不计 0、不进均值分母，逐条在 row 的 unexpected_null 与 warnings 中留痕。