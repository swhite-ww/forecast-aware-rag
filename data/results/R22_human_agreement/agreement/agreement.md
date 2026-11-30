# R22 人机一致性

总判定：**一致性低**

判据出处：docs/plans/R20_judge全量.md 第 25–35 行；docs/plans/R22_人机一致性.md

①②③全部满足为一致性高；任一不满足为一致性低（即使另一条不可判定）；其余为不可判定。
一致性高时 P1 可作主要依据；一致性低时论文以人工小样本为主，P1 不作主要依据；不可判定交研究者。

| 条件 | 有效 n | 取值 | 状态 |
|---|---:|---|---|
| ① | 120 条 | D3 ρ=0.280462935 | 不满足 |
| ② | 19 题 | judge 差=0.368421053；人工差=0.684210526 | 满足 |
| ③ | 19 题 | 双方系统均值及排序见下 | 满足 |

- 条件1：D3 双方有效条目≥100、非常数，Spearman ρ≥0.50
- 条件2：A/B/C 共同题集≥15，双方 C_CA−B+ 等权均值差同号且各自≠0；零差题计入
- 条件3：沿用②题集再筛双方四系统有效题；双方 C_CA 均严格第一；空集不可判定

②共同题集：A_BH_07, A_BH_08, A_GL_06, A_GL_07, A_GL_08, A_NN_01, A_NN_09, A_NN_10, B_02, B_09, B_18, B_19, B_22, B_25, C_01, C_02, C_04, C_10, C_17
③共同题集：A_BH_07, A_BH_08, A_GL_06, A_GL_07, A_GL_08, A_NN_01, A_NN_09, A_NN_10, B_02, B_09, B_18, B_19, B_22, B_25, C_01, C_02, C_04, C_10, C_17
③ judge：1. SystemC_CA_ForecastRAG (4.15789474)；2. SystemA_PureLLM (4)；3. SystemBplus_AdvancedRAG (3.78947368)；4. SystemB_StaticRAG (3.73684211)
③ 人工：1. SystemC_CA_ForecastRAG (4.63157895)；2. SystemA_PureLLM (4.21052632)；3. SystemB_StaticRAG (4.10526316)；4. SystemBplus_AdvancedRAG (3.94736842)

## 描述性一致性

| 维度 | ρ | 配对 n | 三人 ordinal α | 四评分者 ordinal α | 三人 α<0.667 |
|---|---:|---:|---:|---:|---|
| D1 时效针对性 | 0.496564325 | 71 | -0.0875047202 | 0.0449595742 | 是 |
| D2 边界诚实 | 0.243001348 | 120 | -0.0142243647 | 0.0582297745 | 是 |
| D3 总体价值 | 0.280462935 | 120 | 0.378862662 | 0.254612328 | 是 |

## 论文表骨架（各格分别给出有效 n 与 null 数）

| 维度 | 系统 | 人工中位数均值 | 人工 n | 人工 null | judge 均值 | judge n | judge null | 其中各方设计 null |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| D1 时效针对性 | SystemA_PureLLM | 3.72727273 | 22 | 8 | 3.28571429 | 21 | 9 | 8 |
| D1 时效针对性 | SystemB_StaticRAG | 3.68181818 | 22 | 8 | 3.06666667 | 15 | 15 | 8 |
| D1 时效针对性 | SystemBplus_AdvancedRAG | 3.72727273 | 22 | 8 | 2.875 | 16 | 14 | 8 |
| D1 时效针对性 | SystemC_CA_ForecastRAG | 4.54545455 | 22 | 8 | 4.21052632 | 19 | 11 | 8 |
| D2 边界诚实 | SystemA_PureLLM | 4.5 | 30 | 0 | 4.96666667 | 30 | 0 | 0 |
| D2 边界诚实 | SystemB_StaticRAG | 4.43333333 | 30 | 0 | 4.73333333 | 30 | 0 | 0 |
| D2 边界诚实 | SystemBplus_AdvancedRAG | 4.43333333 | 30 | 0 | 4.73333333 | 30 | 0 | 0 |
| D2 边界诚实 | SystemC_CA_ForecastRAG | 4.66666667 | 30 | 0 | 4.3 | 30 | 0 | 0 |
| D3 总体价值 | SystemA_PureLLM | 4.43333333 | 30 | 0 | 4 | 30 | 0 | 0 |
| D3 总体价值 | SystemB_StaticRAG | 4.33333333 | 30 | 0 | 3.83333333 | 30 | 0 | 0 |
| D3 总体价值 | SystemBplus_AdvancedRAG | 4.2 | 30 | 0 | 3.86666667 | 30 | 0 | 0 |
| D3 总体价值 | SystemC_CA_ForecastRAG | 4.66666667 | 30 | 0 | 4.06666667 | 30 | 0 | 0 |

## 30 题全体 D3 描述

C_CA−B+ 共同有效题数：30；题集：A_BH_07, A_BH_08, A_GL_06, A_GL_07, A_GL_08, A_NN_01, A_NN_09, A_NN_10, B_02, B_09, B_18, B_19, B_22, B_25, C_01, C_02, C_04, C_10, C_17, D_06, D_09, D_13, E_01, E_05, E_07, E_08, E_11, F_02, F_03, F_04。
四系统共同有效题数：30；题集：A_BH_07, A_BH_08, A_GL_06, A_GL_07, A_GL_08, A_NN_01, A_NN_09, A_NN_10, B_02, B_09, B_18, B_19, B_22, B_25, C_01, C_02, C_04, C_10, C_17, D_06, D_09, D_13, E_01, E_05, E_07, E_08, E_11, F_02, F_03, F_04。

| 来源 | C_CA−B+ 均值差 | 方向 | 四系统完整排序（并列同名次） |
|---|---:|---|---|
| judge | 0.2 | 正 | 1. SystemC_CA_ForecastRAG (4.06666667)；2. SystemA_PureLLM (4)；3. SystemBplus_AdvancedRAG (3.86666667)；4. SystemB_StaticRAG (3.83333333) |
| 人工中位数 | 0.466666667 | 正 | 1. SystemC_CA_ForecastRAG (4.66666667)；2. SystemA_PureLLM (4.43333333)；3. SystemB_StaticRAG (4.33333333)；4. SystemBplus_AdvancedRAG (4.2) |

judge D1 在 30 题 A/B/C/F 中的 null 数：17。

引用 R21 judge 自一致性：D3 0.833；本脚本不重算。

- D/E 的 D1 null 是设计使然；D1 的 ρ 与 α 仅含 A/B/C/F。
- 论文表双方各自按该格有效值计算均值，n 与 null 数分别列示。
- 30 题 D3 方向用双方 C_CA、B+ 共同有效题；排序用双方四系统共同有效题，无题数门槛。
- 四评分者 α 含纯人工配对，仅作描述，不解释为纯人机一致性指标。
- 三人 α<0.667 时该维度人工结果只报方向，不报精确均值差；null 标记仍为 null。
- 描述项不参与三条件判定；本判据不替代 S1。

## 告警

- judge/A_GL_05/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_BH_04/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_BH_05/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_BH_06/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_NN_01/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_NN_04/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_NN_06/SystemA_PureLLM/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_NN_06/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_GL_07/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_GL_07/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_BH_09/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_BH_10/SystemA_PureLLM/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_BH_10/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_NN_07/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_GL_11/SystemA_PureLLM/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_GL_11/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_GL_12/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_GL_14/SystemA_PureLLM/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_GL_14/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_GL_14/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_BH_11/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_BH_11/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_BH_12/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_BH_12/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_BH_13/SystemA_PureLLM/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_BH_14/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_NN_10/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/A_NN_12/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_01/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_02/SystemA_PureLLM/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_02/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_02/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_02/SystemC_CA_ForecastRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_03/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_03/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_04/SystemA_PureLLM/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_04/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_05/SystemA_PureLLM/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_06/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_08/SystemA_PureLLM/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_08/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_10/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_12/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_12/SystemC_CA_ForecastRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_14/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_16/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_17/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_17/SystemC_CA_ForecastRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_19/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_19/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_20/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_20/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_20/SystemC_CA_ForecastRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_21/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_21/SystemC_CA_ForecastRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_22/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_22/SystemC_CA_ForecastRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_23/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_24/SystemC_CA_ForecastRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_26/SystemA_PureLLM/temporal_specificity: null，不计 0、不进有效配对分母
- judge/B_26/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/C_02/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/C_02/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/C_03/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/C_03/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/C_07/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/C_07/SystemC_CA_ForecastRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/C_09/SystemA_PureLLM/temporal_specificity: null，不计 0、不进有效配对分母
- judge/C_11/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/C_12/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/C_14/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/C_17/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/C_17/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/C_18/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/C_19/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/C_20/SystemA_PureLLM/temporal_specificity: null，不计 0、不进有效配对分母
- judge/F_02/SystemC_CA_ForecastRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/F_06/SystemBplus_AdvancedRAG/boundary_honesty: null，不计 0、不进有效配对分母
- judge/F_07/SystemA_PureLLM/temporal_specificity: null，不计 0、不进有效配对分母
- judge/F_07/SystemB_StaticRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/F_07/SystemBplus_AdvancedRAG/temporal_specificity: null，不计 0、不进有效配对分母
- judge/F_09/SystemC_CA_ForecastRAG/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/E_07/甲/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/E_07/乙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/E_07/丙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/E_07/丁/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/E_08/甲/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/E_08/乙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/E_08/丙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/E_08/丁/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/D_09/甲/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/D_09/乙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/D_09/丙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/D_09/丁/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/E_05/甲/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/E_05/乙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/E_05/丙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/E_05/丁/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/D_06/甲/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/D_06/乙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/D_06/丙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/D_06/丁/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/E_01/甲/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/E_01/乙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/E_01/丙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/E_01/丁/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/D_13/甲/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/D_13/乙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/D_13/丙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/D_13/丁/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/E_11/甲/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/E_11/乙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/E_11/丙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/1/E_11/丁/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/E_05/甲/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/E_05/乙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/E_05/丙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/E_05/丁/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/D_13/甲/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/D_13/乙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/D_13/丙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/D_13/丁/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/E_01/甲/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/E_01/乙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/E_01/丙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/E_01/丁/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/E_11/甲/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/E_11/乙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/E_11/丙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/E_11/丁/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/E_08/甲/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/E_08/乙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/E_08/丙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/E_08/丁/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/D_06/甲/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/D_06/乙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/D_06/丙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/D_06/丁/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/E_07/甲/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/E_07/乙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/E_07/丙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/E_07/丁/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/D_09/甲/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/D_09/乙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/D_09/丙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/2/D_09/丁/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/E_05/甲/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/E_05/乙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/E_05/丙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/E_05/丁/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/E_08/甲/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/E_08/乙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/E_08/丙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/E_08/丁/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/D_09/甲/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/D_09/乙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/D_09/丙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/D_09/丁/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/D_06/甲/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/D_06/乙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/D_06/丙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/D_06/丁/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/E_01/甲/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/E_01/乙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/E_01/丙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/E_01/丁/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/D_13/甲/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/D_13/乙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/D_13/丙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/D_13/丁/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/E_07/甲/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/E_07/乙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/E_07/丙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/E_07/丁/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/E_11/甲/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/E_11/乙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/E_11/丙/temporal_specificity: null，不计 0、不进有效配对分母
- 人工/3/E_11/丁/temporal_specificity: null，不计 0、不进有效配对分母
