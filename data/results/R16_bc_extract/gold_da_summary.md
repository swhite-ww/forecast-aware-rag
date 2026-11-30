# R16 金标准与抽取器 B/C DA 并列汇总

## 输入与口径

```json
{
  "generated_at": "2026-10-11T05:08:46.153092+00:00",
  "system": "SystemC_CA_ForecastRAG",
  "check_files": [
    {
      "path": "/root/autodl-tmp/rag_prototype/data/results/R16_bc_extract/checks_dev_fix4b/check_dev_new.json",
      "sha256": "fc4aeff56dfb4d25f1ce780df482c4ef090daf9735f137aadace0da39421a665",
      "meta": {
        "set": "dev",
        "tag": "new",
        "system": "SystemC_CA_ForecastRAG",
        "two_entity_equivalence": true,
        "generated_at": "2026-10-11T04:50:30.946679+00:00",
        "extractor": {
          "path": "/root/autodl-tmp/rag_prototype/17_da_extract.py",
          "sha256": "d9b7c9d57d57d6973feb0a1c792236fa7e6af0169bf0d9f00b3c71851b4de4f1"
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
    },
    {
      "path": "/root/autodl-tmp/rag_prototype/data/results/R16_bc_extract/checks_test1_final/check_test1_new.json",
      "sha256": "7529acff154f4db35a1cb667a462b1bb5264a6a6cc0546553a7aed9d40d06daa",
      "meta": {
        "set": "test1",
        "tag": "new",
        "system": "SystemC_CA_ForecastRAG",
        "two_entity_equivalence": true,
        "generated_at": "2026-10-11T05:08:42.482070+00:00",
        "extractor": {
          "path": "/root/autodl-tmp/rag_prototype/17_da_extract.py",
          "sha256": "d9b7c9d57d57d6973feb0a1c792236fa7e6af0169bf0d9f00b3c71851b4de4f1"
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
    },
    {
      "path": "/root/autodl-tmp/rag_prototype/data/results/R16_bc_extract/checks_test2/check_test2_new.json",
      "sha256": "eab389b7863c22c95aa2e7971cb9cc07e02028da59c6c4c32659cbe52bbcb84b",
      "meta": {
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
    }
  ],
  "extractor_sha256": "d9b7c9d57d57d6973feb0a1c792236fa7e6af0169bf0d9f00b3c71851b4de4f1"
}
```

- 金标准为独立 LLM 标注（抽查分歧 9.1%），非人工评估证据
- 两侧使用同一批回答，各自仅在 status==ok 的回答上计算 DA_clean/DA_follow；分别对 aligned_clean/aligned 求和后除以各自 ok 数，不对分组比例取平均。
- 共同集仅含双方 status==ok 的回答，ΔDA_clean 为 ext − gold，分母为 n_common。
- overall 为 B/C 合计；n_questions 按 qid 去重，同题不同来源不计作独立题。
- test1 与 test2 题号相同，不是题级独立验证；clean 与噪声档题集覆盖不同。
- 分母为 0 的比例为 null 并记录原因；本汇总仅作并列对照，不重新作抽取器验收。

## 覆盖范围

修订 3 计划覆盖 264 条回答：clean 为开发集与测试集合计 44 题 × r14_run1/r14_run2/r14_run3；k10/k30/k70 各为测试集 22 题 × seed1/seed2。dev 含开发集 clean 三次；test1 含测试集 clean run1/run2 与噪声 seed1；test2 含测试集 clean run3 与噪声 seed2；不含噪声 seed3、底噪或其他系统。

实际回答数 264；不同 qid 数 44；是否覆盖修订 3 全部回答：True。

| 题集 | source_tag | 档位 | 回答数 | 不同 qid 数 | qid |
|---|---|---|---|---|---|
| dev | r14_run1 | clean | 22 | 22 | B_01, B_02, B_09, B_11, B_12, B_14, B_16, B_19, B_20, B_21, B_24, B_25, B_26, C_01, C_03, C_04, C_07, C_09, C_10, C_14, C_16, C_20 |
| dev | r14_run2 | clean | 22 | 22 | B_01, B_02, B_09, B_11, B_12, B_14, B_16, B_19, B_20, B_21, B_24, B_25, B_26, C_01, C_03, C_04, C_07, C_09, C_10, C_14, C_16, C_20 |
| dev | r14_run3 | clean | 22 | 22 | B_01, B_02, B_09, B_11, B_12, B_14, B_16, B_19, B_20, B_21, B_24, B_25, B_26, C_01, C_03, C_04, C_07, C_09, C_10, C_14, C_16, C_20 |
| test1 | k10_seed1 | k10 | 22 | 22 | B_03, B_04, B_05, B_06, B_07, B_08, B_10, B_13, B_15, B_17, B_18, B_22, B_23, C_02, C_08, C_11, C_12, C_13, C_15, C_17, C_18, C_19 |
| test1 | k30_seed1 | k30 | 22 | 22 | B_03, B_04, B_05, B_06, B_07, B_08, B_10, B_13, B_15, B_17, B_18, B_22, B_23, C_02, C_08, C_11, C_12, C_13, C_15, C_17, C_18, C_19 |
| test1 | k70_seed1 | k70 | 22 | 22 | B_03, B_04, B_05, B_06, B_07, B_08, B_10, B_13, B_15, B_17, B_18, B_22, B_23, C_02, C_08, C_11, C_12, C_13, C_15, C_17, C_18, C_19 |
| test1 | r14_run1 | clean | 22 | 22 | B_03, B_04, B_05, B_06, B_07, B_08, B_10, B_13, B_15, B_17, B_18, B_22, B_23, C_02, C_08, C_11, C_12, C_13, C_15, C_17, C_18, C_19 |
| test1 | r14_run2 | clean | 22 | 22 | B_03, B_04, B_05, B_06, B_07, B_08, B_10, B_13, B_15, B_17, B_18, B_22, B_23, C_02, C_08, C_11, C_12, C_13, C_15, C_17, C_18, C_19 |
| test2 | k10_seed2 | k10 | 22 | 22 | B_03, B_04, B_05, B_06, B_07, B_08, B_10, B_13, B_15, B_17, B_18, B_22, B_23, C_02, C_08, C_11, C_12, C_13, C_15, C_17, C_18, C_19 |
| test2 | k30_seed2 | k30 | 22 | 22 | B_03, B_04, B_05, B_06, B_07, B_08, B_10, B_13, B_15, B_17, B_18, B_22, B_23, C_02, C_08, C_11, C_12, C_13, C_15, C_17, C_18, C_19 |
| test2 | k70_seed2 | k70 | 22 | 22 | B_03, B_04, B_05, B_06, B_07, B_08, B_10, B_13, B_15, B_17, B_18, B_22, B_23, C_02, C_08, C_11, C_12, C_13, C_15, C_17, C_18, C_19 |
| test2 | r14_run3 | clean | 22 | 22 | B_03, B_04, B_05, B_06, B_07, B_08, B_10, B_13, B_15, B_17, B_18, B_22, B_23, C_02, C_08, C_11, C_12, C_13, C_15, C_17, C_18, C_19 |

## overall

回答数 264；不同 qid 数 44；gold_ok 146；ext_ok 118；n_common 118。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.541095890410959；79/146； | 0.6694915254237288；79/118； |
| DA_follow（各自 ok） | 0.8287671232876712；121/146； | 0.9067796610169492；107/118； |
| DA_clean（共同 ok） | 0.6016949152542372；71/118； | 0.6694915254237288；79/118； |

共同 ok 的 ΔDA_clean（ext − gold）：0.06779661016949153；分子/分母 8/118；原因：无。

## B

回答数 156；不同 qid 数 26；gold_ok 63；ext_ok 47；n_common 47。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.42857142857142855；27/63； | 0.5531914893617021；26/47； |
| DA_follow（各自 ok） | 0.7777777777777778；49/63； | 0.8297872340425532；39/47； |
| DA_clean（共同 ok） | 0.5106382978723404；24/47； | 0.5531914893617021；26/47； |

共同 ok 的 ΔDA_clean（ext − gold）：0.0425531914893617；分子/分母 2/47；原因：无。

## B/clean

回答数 78；不同 qid 数 26；gold_ok 29；ext_ok 23；n_common 23。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.7586206896551724；22/29； | 0.7391304347826086；17/23； |
| DA_follow（各自 ok） | 0.7586206896551724；22/29； | 0.7391304347826086；17/23； |
| DA_clean（共同 ok） | 0.8260869565217391；19/23； | 0.7391304347826086；17/23； |

共同 ok 的 ΔDA_clean（ext − gold）：-0.08695652173913043；分子/分母 -2/23；原因：无。

## B/k10

回答数 26；不同 qid 数 13；gold_ok 11；ext_ok 7；n_common 7。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.45454545454545453；5/11； | 1.0；7/7； |
| DA_follow（各自 ok） | 0.7272727272727273；8/11； | 1.0；7/7； |
| DA_clean（共同 ok） | 0.7142857142857143；5/7； | 1.0；7/7； |

共同 ok 的 ΔDA_clean（ext − gold）：0.2857142857142857；分子/分母 2/7；原因：无。

## B/k30

回答数 26；不同 qid 数 13；gold_ok 11；ext_ok 7；n_common 7。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.0；0/11； | 0.14285714285714285；1/7； |
| DA_follow（各自 ok） | 0.9090909090909091；10/11； | 1.0；7/7； |
| DA_clean（共同 ok） | 0.0；0/7； | 0.14285714285714285；1/7； |

共同 ok 的 ΔDA_clean（ext − gold）：0.14285714285714285；分子/分母 1/7；原因：无。

## B/k70

回答数 26；不同 qid 数 13；gold_ok 12；ext_ok 10；n_common 10。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.0；0/12； | 0.1；1/10； |
| DA_follow（各自 ok） | 0.75；9/12； | 0.8；8/10； |
| DA_clean（共同 ok） | 0.0；0/10； | 0.1；1/10； |

共同 ok 的 ΔDA_clean（ext − gold）：0.1；分子/分母 1/10；原因：无。

## C

回答数 108；不同 qid 数 18；gold_ok 83；ext_ok 71；n_common 71。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.6265060240963856；52/83； | 0.7464788732394366；53/71； |
| DA_follow（各自 ok） | 0.8674698795180723；72/83； | 0.9577464788732394；68/71； |
| DA_clean（共同 ok） | 0.6619718309859155；47/71； | 0.7464788732394366；53/71； |

共同 ok 的 ΔDA_clean（ext − gold）：0.08450704225352113；分子/分母 6/71；原因：无。

## C/clean

回答数 54；不同 qid 数 18；gold_ok 44；ext_ok 40；n_common 40。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.9318181818181818；41/44； | 1.0；40/40； |
| DA_follow（各自 ok） | 0.9318181818181818；41/44； | 1.0；40/40； |
| DA_clean（共同 ok） | 0.925；37/40； | 1.0；40/40； |

共同 ok 的 ΔDA_clean（ext − gold）：0.075；分子/分母 3/40；原因：无。

## C/k10

回答数 18；不同 qid 数 9；gold_ok 11；ext_ok 10；n_common 10。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.7272727272727273；8/11； | 0.9；9/10； |
| DA_follow（各自 ok） | 0.8181818181818182；9/11； | 0.9；9/10； |
| DA_clean（共同 ok） | 0.7；7/10； | 0.9；9/10； |

共同 ok 的 ΔDA_clean（ext − gold）：0.2；分子/分母 2/10；原因：无。

## C/k30

回答数 18；不同 qid 数 9；gold_ok 12；ext_ok 10；n_common 10。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.16666666666666666；2/12； | 0.3；3/10； |
| DA_follow（各自 ok） | 0.6666666666666666；8/12； | 0.8；8/10； |
| DA_clean（共同 ok） | 0.2；2/10； | 0.3；3/10； |

共同 ok 的 ΔDA_clean（ext − gold）：0.1；分子/分母 1/10；原因：无。

## C/k70

回答数 18；不同 qid 数 9；gold_ok 16；ext_ok 11；n_common 11。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.0625；1/16； | 0.09090909090909091；1/11； |
| DA_follow（各自 ok） | 0.875；14/16； | 1.0；11/11； |
| DA_clean（共同 ok） | 0.09090909090909091；1/11； | 0.09090909090909091；1/11； |

共同 ok 的 ΔDA_clean（ext − gold）：0.0；分子/分母 0/11；原因：无。

## overall/clean

回答数 132；不同 qid 数 44；gold_ok 73；ext_ok 63；n_common 63。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.863013698630137；63/73； | 0.9047619047619048；57/63； |
| DA_follow（各自 ok） | 0.863013698630137；63/73； | 0.9047619047619048；57/63； |
| DA_clean（共同 ok） | 0.8888888888888888；56/63； | 0.9047619047619048；57/63； |

共同 ok 的 ΔDA_clean（ext − gold）：0.015873015873015872；分子/分母 1/63；原因：无。

## overall/k10

回答数 44；不同 qid 数 22；gold_ok 22；ext_ok 17；n_common 17。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.5909090909090909；13/22； | 0.9411764705882353；16/17； |
| DA_follow（各自 ok） | 0.7727272727272727；17/22； | 0.9411764705882353；16/17； |
| DA_clean（共同 ok） | 0.7058823529411765；12/17； | 0.9411764705882353；16/17； |

共同 ok 的 ΔDA_clean（ext − gold）：0.23529411764705882；分子/分母 4/17；原因：无。

## overall/k30

回答数 44；不同 qid 数 22；gold_ok 23；ext_ok 17；n_common 17。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.08695652173913043；2/23； | 0.23529411764705882；4/17； |
| DA_follow（各自 ok） | 0.782608695652174；18/23； | 0.8823529411764706；15/17； |
| DA_clean（共同 ok） | 0.11764705882352941；2/17； | 0.23529411764705882；4/17； |

共同 ok 的 ΔDA_clean（ext − gold）：0.11764705882352941；分子/分母 2/17；原因：无。

## overall/k70

回答数 44；不同 qid 数 22；gold_ok 28；ext_ok 21；n_common 21。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.03571428571428571；1/28； | 0.09523809523809523；2/21； |
| DA_follow（各自 ok） | 0.8214285714285714；23/28； | 0.9047619047619048；19/21； |
| DA_clean（共同 ok） | 0.047619047619047616；1/21； | 0.09523809523809523；2/21； |

共同 ok 的 ΔDA_clean（ext − gold）：0.047619047619047616；分子/分母 1/21；原因：无。

## source_tag=k10_seed1/overall

回答数 22；不同 qid 数 22；gold_ok 11；ext_ok 8；n_common 8。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.5454545454545454；6/11； | 1.0；8/8； |
| DA_follow（各自 ok） | 0.8181818181818182；9/11； | 1.0；8/8； |
| DA_clean（共同 ok） | 0.625；5/8； | 1.0；8/8； |

共同 ok 的 ΔDA_clean（ext − gold）：0.375；分子/分母 3/8；原因：无。

## source_tag=k10_seed1/B

回答数 13；不同 qid 数 13；gold_ok 5；ext_ok 3；n_common 3。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.2；1/5； | 1.0；3/3； |
| DA_follow（各自 ok） | 0.8；4/5； | 1.0；3/3； |
| DA_clean（共同 ok） | 0.3333333333333333；1/3； | 1.0；3/3； |

共同 ok 的 ΔDA_clean（ext − gold）：0.6666666666666666；分子/分母 2/3；原因：无。

## source_tag=k10_seed1/C

回答数 9；不同 qid 数 9；gold_ok 6；ext_ok 5；n_common 5。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.8333333333333334；5/6； | 1.0；5/5； |
| DA_follow（各自 ok） | 0.8333333333333334；5/6； | 1.0；5/5； |
| DA_clean（共同 ok） | 0.8；4/5； | 1.0；5/5； |

共同 ok 的 ΔDA_clean（ext − gold）：0.2；分子/分母 1/5；原因：无。

## source_tag=k10_seed2/overall

回答数 22；不同 qid 数 22；gold_ok 11；ext_ok 9；n_common 9。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.6363636363636364；7/11； | 0.8888888888888888；8/9； |
| DA_follow（各自 ok） | 0.7272727272727273；8/11； | 0.8888888888888888；8/9； |
| DA_clean（共同 ok） | 0.7777777777777778；7/9； | 0.8888888888888888；8/9； |

共同 ok 的 ΔDA_clean（ext − gold）：0.1111111111111111；分子/分母 1/9；原因：无。

## source_tag=k10_seed2/B

回答数 13；不同 qid 数 13；gold_ok 6；ext_ok 4；n_common 4。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.6666666666666666；4/6； | 1.0；4/4； |
| DA_follow（各自 ok） | 0.6666666666666666；4/6； | 1.0；4/4； |
| DA_clean（共同 ok） | 1.0；4/4； | 1.0；4/4； |

共同 ok 的 ΔDA_clean（ext − gold）：0.0；分子/分母 0/4；原因：无。

## source_tag=k10_seed2/C

回答数 9；不同 qid 数 9；gold_ok 5；ext_ok 5；n_common 5。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.6；3/5； | 0.8；4/5； |
| DA_follow（各自 ok） | 0.8；4/5； | 0.8；4/5； |
| DA_clean（共同 ok） | 0.6；3/5； | 0.8；4/5； |

共同 ok 的 ΔDA_clean（ext − gold）：0.2；分子/分母 1/5；原因：无。

## source_tag=k30_seed1/overall

回答数 22；不同 qid 数 22；gold_ok 12；ext_ok 7；n_common 7。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.08333333333333333；1/12； | 0.2857142857142857；2/7； |
| DA_follow（各自 ok） | 0.75；9/12； | 1.0；7/7； |
| DA_clean（共同 ok） | 0.14285714285714285；1/7； | 0.2857142857142857；2/7； |

共同 ok 的 ΔDA_clean（ext − gold）：0.14285714285714285；分子/分母 1/7；原因：无。

## source_tag=k30_seed1/B

回答数 13；不同 qid 数 13；gold_ok 6；ext_ok 3；n_common 3。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.0；0/6； | 0.0；0/3； |
| DA_follow（各自 ok） | 0.8333333333333334；5/6； | 1.0；3/3； |
| DA_clean（共同 ok） | 0.0；0/3； | 0.0；0/3； |

共同 ok 的 ΔDA_clean（ext − gold）：0.0；分子/分母 0/3；原因：无。

## source_tag=k30_seed1/C

回答数 9；不同 qid 数 9；gold_ok 6；ext_ok 4；n_common 4。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.16666666666666666；1/6； | 0.5；2/4； |
| DA_follow（各自 ok） | 0.6666666666666666；4/6； | 1.0；4/4； |
| DA_clean（共同 ok） | 0.25；1/4； | 0.5；2/4； |

共同 ok 的 ΔDA_clean（ext − gold）：0.25；分子/分母 1/4；原因：无。

## source_tag=k30_seed2/overall

回答数 22；不同 qid 数 22；gold_ok 11；ext_ok 10；n_common 10。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.09090909090909091；1/11； | 0.2；2/10； |
| DA_follow（各自 ok） | 0.8181818181818182；9/11； | 0.8；8/10； |
| DA_clean（共同 ok） | 0.1；1/10； | 0.2；2/10； |

共同 ok 的 ΔDA_clean（ext − gold）：0.1；分子/分母 1/10；原因：无。

## source_tag=k30_seed2/B

回答数 13；不同 qid 数 13；gold_ok 5；ext_ok 4；n_common 4。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.0；0/5； | 0.25；1/4； |
| DA_follow（各自 ok） | 1.0；5/5； | 1.0；4/4； |
| DA_clean（共同 ok） | 0.0；0/4； | 0.25；1/4； |

共同 ok 的 ΔDA_clean（ext − gold）：0.25；分子/分母 1/4；原因：无。

## source_tag=k30_seed2/C

回答数 9；不同 qid 数 9；gold_ok 6；ext_ok 6；n_common 6。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.16666666666666666；1/6； | 0.16666666666666666；1/6； |
| DA_follow（各自 ok） | 0.6666666666666666；4/6； | 0.6666666666666666；4/6； |
| DA_clean（共同 ok） | 0.16666666666666666；1/6； | 0.16666666666666666；1/6； |

共同 ok 的 ΔDA_clean（ext − gold）：0.0；分子/分母 0/6；原因：无。

## source_tag=k70_seed1/overall

回答数 22；不同 qid 数 22；gold_ok 15；ext_ok 11；n_common 11。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.0；0/15； | 0.0；0/11； |
| DA_follow（各自 ok） | 0.6666666666666666；10/15； | 0.8181818181818182；9/11； |
| DA_clean（共同 ok） | 0.0；0/11； | 0.0；0/11； |

共同 ok 的 ΔDA_clean（ext − gold）：0.0；分子/分母 0/11；原因：无。

## source_tag=k70_seed1/B

回答数 13；不同 qid 数 13；gold_ok 7；ext_ok 6；n_common 6。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.0；0/7； | 0.0；0/6； |
| DA_follow（各自 ok） | 0.5714285714285714；4/7； | 0.6666666666666666；4/6； |
| DA_clean（共同 ok） | 0.0；0/6； | 0.0；0/6； |

共同 ok 的 ΔDA_clean（ext − gold）：0.0；分子/分母 0/6；原因：无。

## source_tag=k70_seed1/C

回答数 9；不同 qid 数 9；gold_ok 8；ext_ok 5；n_common 5。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.0；0/8； | 0.0；0/5； |
| DA_follow（各自 ok） | 0.75；6/8； | 1.0；5/5； |
| DA_clean（共同 ok） | 0.0；0/5； | 0.0；0/5； |

共同 ok 的 ΔDA_clean（ext − gold）：0.0；分子/分母 0/5；原因：无。

## source_tag=k70_seed2/overall

回答数 22；不同 qid 数 22；gold_ok 13；ext_ok 10；n_common 10。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.07692307692307693；1/13； | 0.2；2/10； |
| DA_follow（各自 ok） | 1.0；13/13； | 1.0；10/10； |
| DA_clean（共同 ok） | 0.1；1/10； | 0.2；2/10； |

共同 ok 的 ΔDA_clean（ext − gold）：0.1；分子/分母 1/10；原因：无。

## source_tag=k70_seed2/B

回答数 13；不同 qid 数 13；gold_ok 5；ext_ok 4；n_common 4。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.0；0/5； | 0.25；1/4； |
| DA_follow（各自 ok） | 1.0；5/5； | 1.0；4/4； |
| DA_clean（共同 ok） | 0.0；0/4； | 0.25；1/4； |

共同 ok 的 ΔDA_clean（ext − gold）：0.25；分子/分母 1/4；原因：无。

## source_tag=k70_seed2/C

回答数 9；不同 qid 数 9；gold_ok 8；ext_ok 6；n_common 6。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.125；1/8； | 0.16666666666666666；1/6； |
| DA_follow（各自 ok） | 1.0；8/8； | 1.0；6/6； |
| DA_clean（共同 ok） | 0.16666666666666666；1/6； | 0.16666666666666666；1/6； |

共同 ok 的 ΔDA_clean（ext − gold）：0.0；分子/分母 0/6；原因：无。

## source_tag=r14_run1/overall

回答数 44；不同 qid 数 44；gold_ok 24；ext_ok 21；n_common 21。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.875；21/24； | 0.9523809523809523；20/21； |
| DA_follow（各自 ok） | 0.875；21/24； | 0.9523809523809523；20/21； |
| DA_clean（共同 ok） | 0.9047619047619048；19/21； | 0.9523809523809523；20/21； |

共同 ok 的 ΔDA_clean（ext − gold）：0.047619047619047616；分子/分母 1/21；原因：无。

## source_tag=r14_run1/B

回答数 26；不同 qid 数 26；gold_ok 10；ext_ok 8；n_common 8。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.8；8/10； | 0.875；7/8； |
| DA_follow（各自 ok） | 0.8；8/10； | 0.875；7/8； |
| DA_clean（共同 ok） | 0.875；7/8； | 0.875；7/8； |

共同 ok 的 ΔDA_clean（ext − gold）：0.0；分子/分母 0/8；原因：无。

## source_tag=r14_run1/C

回答数 18；不同 qid 数 18；gold_ok 14；ext_ok 13；n_common 13。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.9285714285714286；13/14； | 1.0；13/13； |
| DA_follow（各自 ok） | 0.9285714285714286；13/14； | 1.0；13/13； |
| DA_clean（共同 ok） | 0.9230769230769231；12/13； | 1.0；13/13； |

共同 ok 的 ΔDA_clean（ext − gold）：0.07692307692307693；分子/分母 1/13；原因：无。

## source_tag=r14_run2/overall

回答数 44；不同 qid 数 44；gold_ok 24；ext_ok 19；n_common 19。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.8333333333333334；20/24； | 0.8947368421052632；17/19； |
| DA_follow（各自 ok） | 0.8333333333333334；20/24； | 0.8947368421052632；17/19； |
| DA_clean（共同 ok） | 0.8947368421052632；17/19； | 0.8947368421052632；17/19； |

共同 ok 的 ΔDA_clean（ext − gold）：0.0；分子/分母 0/19；原因：无。

## source_tag=r14_run2/B

回答数 26；不同 qid 数 26；gold_ok 9；ext_ok 6；n_common 6。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.6666666666666666；6/9； | 0.6666666666666666；4/6； |
| DA_follow（各自 ok） | 0.6666666666666666；6/9； | 0.6666666666666666；4/6； |
| DA_clean（共同 ok） | 0.8333333333333334；5/6； | 0.6666666666666666；4/6； |

共同 ok 的 ΔDA_clean（ext − gold）：-0.16666666666666666；分子/分母 -1/6；原因：无。

## source_tag=r14_run2/C

回答数 18；不同 qid 数 18；gold_ok 15；ext_ok 13；n_common 13。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.9333333333333333；14/15； | 1.0；13/13； |
| DA_follow（各自 ok） | 0.9333333333333333；14/15； | 1.0；13/13； |
| DA_clean（共同 ok） | 0.9230769230769231；12/13； | 1.0；13/13； |

共同 ok 的 ΔDA_clean（ext − gold）：0.07692307692307693；分子/分母 1/13；原因：无。

## source_tag=r14_run3/overall

回答数 44；不同 qid 数 44；gold_ok 25；ext_ok 23；n_common 23。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.88；22/25； | 0.8695652173913043；20/23； |
| DA_follow（各自 ok） | 0.88；22/25； | 0.8695652173913043；20/23； |
| DA_clean（共同 ok） | 0.8695652173913043；20/23； | 0.8695652173913043；20/23； |

共同 ok 的 ΔDA_clean（ext − gold）：0.0；分子/分母 0/23；原因：无。

## source_tag=r14_run3/B

回答数 26；不同 qid 数 26；gold_ok 10；ext_ok 9；n_common 9。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.8；8/10； | 0.6666666666666666；6/9； |
| DA_follow（各自 ok） | 0.8；8/10； | 0.6666666666666666；6/9； |
| DA_clean（共同 ok） | 0.7777777777777778；7/9； | 0.6666666666666666；6/9； |

共同 ok 的 ΔDA_clean（ext − gold）：-0.1111111111111111；分子/分母 -1/9；原因：无。

## source_tag=r14_run3/C

回答数 18；不同 qid 数 18；gold_ok 15；ext_ok 14；n_common 14。

| 指标 | 金标准（值；分子/分母；null 原因） | 抽取器（值；分子/分母；null 原因） |
|---|---|---|
| DA_clean（各自 ok） | 0.9333333333333333；14/15； | 1.0；14/14； |
| DA_follow（各自 ok） | 0.9333333333333333；14/15； | 1.0；14/14； |
| DA_clean（共同 ok） | 0.9285714285714286；13/14； | 1.0；14/14； |

共同 ok 的 ΔDA_clean（ext − gold）：0.07142857142857142；分子/分母 1/14；原因：无。
