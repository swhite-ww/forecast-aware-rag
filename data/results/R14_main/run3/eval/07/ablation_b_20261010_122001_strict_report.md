# 严格指标评估报告

> 对已有 response 重新评分, 未重跑 LLM


## 严格指标汇总

| 指标 | SystemC_ForecastRAG | SystemC_CA_ForecastRAG |
| :--- | :---: | :---: |
| **city_value_hit_rate** | 0.692 | 0.692 |
| **city_unit_hit_rate** | 1.000 | 1.000 |


- SystemC_ForecastRAG: n_valid=26, n_gen_failed=0, failed_ids=[]
- SystemC_CA_ForecastRAG: n_valid=26, n_gen_failed=0, failed_ids=[]


## 逐题 city_value_hit

> ✓ = response 引用了该城市预测值的 ±15% 范围内的数字

> 年份过滤: 只排除整数形态的 1900–2099（F#20，R10）；带小数的预测值（如 1989.5）保留。


### ID: `B_01` (目标=['桂林', '北海'])

- **SystemC_ForecastRAG**: 桂林: ✓ (2条记录), 北海: ✓ (1条记录)
- **SystemC_CA_ForecastRAG**: 桂林: ✓ (2条记录), 北海: ✓ (1条记录)


### ID: `B_02` (目标=['桂林', '北海', '南宁'])

- **SystemC_ForecastRAG**: 桂林: ✗ (1条记录), 北海: ✗ (1条记录), 南宁: ✗ (1条记录)
- **SystemC_CA_ForecastRAG**: 桂林: ✗ (1条记录), 北海: ✗ (1条记录), 南宁: ✗ (1条记录)


### ID: `B_03` (目标=['桂林', '南宁'])

- **SystemC_ForecastRAG**: 桂林: ✓ (2条记录), 南宁: ✓ (1条记录)
- **SystemC_CA_ForecastRAG**: 桂林: ✓ (2条记录), 南宁: ✓ (1条记录)


### ID: `B_04` (目标=['桂林', '北海', '南宁'])

- **SystemC_ForecastRAG**: 桂林: ✓ (1条记录), 北海: ✓ (1条记录), 南宁: ✓ (1条记录)
- **SystemC_CA_ForecastRAG**: 桂林: ✓ (1条记录), 北海: ✓ (1条记录), 南宁: ✓ (1条记录)


### ID: `B_05` (目标=['桂林', '北海'])

- **SystemC_ForecastRAG**: 桂林: ✓ (2条记录), 北海: ✓ (1条记录)
- **SystemC_CA_ForecastRAG**: 桂林: ✓ (1条记录), 北海: ✓ (2条记录)


### ID: `B_06` (目标=['桂林', '北海', '南宁'])

- **SystemC_ForecastRAG**: 桂林: ✓ (1条记录), 北海: ✓ (1条记录), 南宁: ✓ (1条记录)
- **SystemC_CA_ForecastRAG**: 桂林: ✓ (1条记录), 北海: ✓ (1条记录), 南宁: ✓ (1条记录)


### ID: `B_07` (目标=['桂林', '北海', '南宁'])

- **SystemC_ForecastRAG**: 桂林: ✓ (3条记录), 北海: ✗ (0条记录), 南宁: ✗ (0条记录)
- **SystemC_CA_ForecastRAG**: 桂林: ✓ (1条记录), 北海: ✗ (1条记录), 南宁: ✗ (1条记录)


### ID: `B_08` (目标=['桂林', '北海'])

- **SystemC_ForecastRAG**: 桂林: ✓ (1条记录), 北海: ✓ (2条记录)
- **SystemC_CA_ForecastRAG**: 桂林: ✓ (1条记录), 北海: ✓ (2条记录)


### ID: `B_09` (目标=['桂林', '北海', '南宁'])

- **SystemC_ForecastRAG**: 桂林: ✗ (1条记录), 北海: ✗ (1条记录), 南宁: ✗ (1条记录)
- **SystemC_CA_ForecastRAG**: 桂林: ✗ (1条记录), 北海: ✗ (1条记录), 南宁: ✗ (1条记录)


### ID: `B_10` (目标=['桂林', '南宁'])

- **SystemC_ForecastRAG**: 桂林: ✓ (1条记录), 南宁: ✓ (2条记录)
- **SystemC_CA_ForecastRAG**: 桂林: ✓ (1条记录), 南宁: ✓ (2条记录)


### ID: `B_11` (目标=['桂林', '北海'])

- **SystemC_ForecastRAG**: 桂林: ✓ (2条记录), 北海: ✗ (1条记录)
- **SystemC_CA_ForecastRAG**: 桂林: ✓ (2条记录), 北海: ✓ (1条记录)


### ID: `B_12` (目标=['桂林', '北海'])

- **SystemC_ForecastRAG**: 桂林: ✓ (2条记录), 北海: ✓ (1条记录)
- **SystemC_CA_ForecastRAG**: 桂林: ✗ (2条记录), 北海: ✗ (1条记录)


### ID: `B_13` (目标=['桂林', '北海', '南宁'])

- **SystemC_ForecastRAG**: 桂林: ✓ (2条记录), 北海: ✗ (0条记录), 南宁: ✓ (1条记录)
- **SystemC_CA_ForecastRAG**: 桂林: ✓ (1条记录), 北海: ✗ (1条记录), 南宁: ✓ (1条记录)


### ID: `B_14` (目标=['桂林', '南宁'])

- **SystemC_ForecastRAG**: 桂林: ✓ (1条记录), 南宁: ✓ (2条记录)
- **SystemC_CA_ForecastRAG**: 桂林: ✓ (2条记录), 南宁: ✓ (1条记录)


### ID: `B_15` (目标=['桂林', '南宁'])

- **SystemC_ForecastRAG**: 桂林: ✓ (1条记录), 南宁: ✓ (2条记录)
- **SystemC_CA_ForecastRAG**: 桂林: ✓ (2条记录), 南宁: ✓ (1条记录)


### ID: `B_16` (目标=['桂林', '南宁'])

- **SystemC_ForecastRAG**: 桂林: ✓ (1条记录), 南宁: ✓ (2条记录)
- **SystemC_CA_ForecastRAG**: 桂林: ✓ (1条记录), 南宁: ✓ (2条记录)


### ID: `B_17` (目标=['桂林', '南宁'])

- **SystemC_ForecastRAG**: 桂林: ✗ (2条记录), 南宁: ✗ (1条记录)
- **SystemC_CA_ForecastRAG**: 桂林: ✗ (2条记录), 南宁: ✗ (1条记录)


### ID: `B_18` (目标=['桂林', '南宁'])

- **SystemC_ForecastRAG**: 桂林: ✓ (1条记录), 南宁: ✓ (2条记录)
- **SystemC_CA_ForecastRAG**: 桂林: ✓ (1条记录), 南宁: ✓ (2条记录)


### ID: `B_19` (目标=['桂林', '南宁'])

- **SystemC_ForecastRAG**: 桂林: ✓ (2条记录), 南宁: ✗ (1条记录)
- **SystemC_CA_ForecastRAG**: 桂林: ✓ (2条记录), 南宁: ✓ (1条记录)


### ID: `B_20` (目标=['桂林', '南宁'])

- **SystemC_ForecastRAG**: 桂林: ✓ (1条记录), 南宁: ✓ (2条记录)
- **SystemC_CA_ForecastRAG**: 桂林: ✗ (1条记录), 南宁: ✗ (2条记录)


### ID: `B_21` (目标=['桂林', '南宁'])

- **SystemC_ForecastRAG**: 桂林: ✗ (1条记录), 南宁: ✗ (2条记录)
- **SystemC_CA_ForecastRAG**: 桂林: ✓ (1条记录), 南宁: ✓ (2条记录)


### ID: `B_22` (目标=['桂林', '北海'])

- **SystemC_ForecastRAG**: 桂林: ✗ (2条记录), 北海: ✗ (1条记录)
- **SystemC_CA_ForecastRAG**: 桂林: ✗ (2条记录), 北海: ✗ (1条记录)


### ID: `B_23` (目标=['桂林', '北海'])

- **SystemC_ForecastRAG**: 桂林: ✓ (2条记录), 北海: ✓ (1条记录)
- **SystemC_CA_ForecastRAG**: 桂林: ✓ (2条记录), 北海: ✓ (1条记录)


### ID: `B_24` (目标=['桂林', '北海', '南宁'])

- **SystemC_ForecastRAG**: 桂林: ✗ (2条记录), 北海: ✗ (0条记录), 南宁: ✗ (1条记录)
- **SystemC_CA_ForecastRAG**: 桂林: ✗ (1条记录), 北海: ✗ (1条记录), 南宁: ✗ (1条记录)


### ID: `B_25` (目标=['桂林', '北海', '南宁'])

- **SystemC_ForecastRAG**: 桂林: ✓ (1条记录), 北海: ✓ (1条记录), 南宁: ✓ (1条记录)
- **SystemC_CA_ForecastRAG**: 桂林: ✓ (1条记录), 北海: ✓ (1条记录), 南宁: ✓ (1条记录)


### ID: `B_26` (目标=['北海', '南宁'])

- **SystemC_ForecastRAG**: 北海: ✓ (1条记录), 南宁: ✓ (2条记录)
- **SystemC_CA_ForecastRAG**: 北海: ✓ (1条记录), 南宁: ✓ (2条记录)


## 提升对比: SystemC_ForecastRAG → SystemC_CA_ForecastRAG

| 指标 | 基线 (Baseline) | 新系统 (New) | 趋势 | 提升幅度 |
| :--- | :---: | :---: | :---: | :---: |
| **city_value_hit_rate** | 0.692 | 0.692 | — | +0.0% |
| **city_unit_hit_rate** | 1.000 | 1.000 | — | +0.0% |

