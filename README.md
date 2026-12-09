# Forecast-aware retrieval-augmented generation for time-sensitive travel recommendation

Code and data release accompanying the paper *"Forecast-aware retrieval-augmented generation for time-sensitive travel recommendation with large language models"*. The study area is Guilin, Beihai and Nanning (Guangxi, China). The paper compares four systems:

| Paper name | System identifier in the code and results |
|---|---|
| Pure-LLM | `SystemA_PureLLM` |
| Static-RAG | `SystemB_StaticRAG` |
| Advanced-RAG | `SystemBplus_AdvancedRAG` |
| Forecast-aware RAG (the proposed system) | `SystemC_CA_ForecastRAG` |
| Forecast-aware RAG without city-aware routing (routing ablation) | `SystemC_ForecastRAG` |

Generation used the DeepSeek API alias `deepseek-chat` on 2026-10-09 and 2026-10-10 (temperature 0.3, at most 800 output tokens, assumed current date fixed to 2026-04-24 by the system prompt). The provider re-pointed this alias on 2026-10-17 and the exact model version was not recorded, so a full re-run today will not reproduce the released answers exactly. The RAGAS evaluator and the LLM judge use `qwen-max` through the DashScope OpenAI-compatible endpoint (`https://dashscope.aliyuncs.com/compatible-mode/v1`, temperature 0). Local models: embedding `BAAI/bge-small-zh-v1.5`; reranker `BAAI/bge-reranker-v2-m3` (Advanced-RAG only). Retrieval runs against a Chroma vector store built by `02_build_vectordb.py`.

## Licences

- Source code: MIT License, see `LICENSE`. Data and result files: CC BY 4.0, see `LICENSE-DATA.md`, with the exceptions stated there and in `NOTICE` (DuReader-derived queries; `data/results/` contains outputs of third-party LLM services).
- A `SHA256SUMS` file lists the SHA-256 digest of every released file.

## Requirements

- **Reproduction levels 1-2 (frozen results, no API):** a fresh virtual environment with `pip install -r requirements-repro.txt` (numpy 1.26.4, matplotlib 3.9.0) is sufficient. The figures need one of the fonts Arial, Helvetica or Liberation Sans installed on the system (on Debian/Ubuntu, `fonts-liberation` or `ttf-mscorefonts-installer`); the script stops with an error if none is available.
- **Full pipeline (level 3):** `requirements.txt` lists the direct dependencies. `requirements.lock.txt` and `requirements_ragas.lock.txt` are `pip freeze` snapshots of the original environments, kept as a record of exact versions; they were taken inside a conda installation and contain local build references (`@ file:///...`), so they cannot be installed verbatim with `pip install -r`. Use them as a version reference (or drop the `@ file://` entries). `10_ragas_eval.py` needs a separate environment because of incompatible dependency pins.
- API keys are read only from environment variables: `DEEPSEEK_API_KEY` (generation and query rewriting) and `QWEN_API_KEY` (RAGAS evaluator and LLM judge). `10_ragas_eval.py` additionally accepts `EMB_BASE_URL` to override the embedding endpoint.
- Set `HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1` when the Hugging Face models are already cached. The Chroma vector store is not included; levels 1-2 do not need it.

**Verified (2026-11-30):** in a fresh venv on Python 3.12.3 (Linux x86_64) with only `requirements-repro.txt` installed, `31_paper_figures_tables.py` printed `EXPECTED_CHECK_OK n=158`; all nine generated LaTeX tables and all five figure previews (PNG) were byte-identical to those used in the manuscript, and the PDF figures differed only in their creation-date metadata. All `29_significance.py` and `23_human_judge_agreement.py` commands below reproduced the frozen `results`/`warnings` (respectively `criteria`/`descriptions`/`warnings`) fields exactly; only the `meta` blocks, which record paths and commit hashes, differ.

**Update (2026-12-09):** `31_paper_figures_tables.py` now labels the season legend of Fig. 2 "off-season" and "sub-peak" (previously "off-peak" and "shoulder-high"), matching the manuscript; data, tables and all other figures are unchanged. `33_online_resource.py` was extended with sections S7–S10 and English translations of the ablation prompts. A later update the same day changed only the presentation of generated tables and figures: Table 5 no longer shows a p value for the non-inferiority test N1 (judged by its CI lower bound), the group headings of Table 7 are left-aligned, the vertical axes of Fig. 2 leave headroom above the tallest bar, and the panel titles of Fig. C1 use plain wording; data and all numerical values are unchanged. The fresh-environment verification above was not repeated for this update.

## Reproducing the paper

Three levels of reproduction are supported. Levels 1 and 2 need no API access and run on CPU.

### 1. Tables and figures from the frozen results

Run inside a git checkout whose `HEAD` resolves (the script records `git rev-parse HEAD` in its metadata):

```
python 31_paper_figures_tables.py
```

This validates all frozen inputs against a built-in ledger (it must print `EXPECTED_CHECK_OK n=<count>`) and writes `paper/tables/*.tex`, `paper/figures/*.pdf`, PNG previews under `paper/figures/_preview/`, and `paper/figures_tables_meta.json`. `--only fig2,tab4` restricts the outputs but still runs the full self-check.

The generated file names do not match the paper's numbering. The mapping is:

| Paper item | Generated file | `--only` id |
|---|---|---|
| Table 2 (query-set composition) | `paper/tables/tab2_queryset.tex` | `tab2` |
| Table 4 (main comparison) | `paper/tables/tab4_main.tex` | `tab4` |
| Table 5 (paired significance tests) | `paper/tables/tab8_significance.tex` | `tab8` |
| Table 6 (human evaluation) | `paper/tables/tab7_human.tex` | `tab7` |
| Table 7 (ablations) | `paper/tables/tab5_ablation.tex` | `tab5` |
| Table 8 (forecast perturbation) | `paper/tables/tab6_sensitivity.tex` | `tab6` |
| Table D1 (exploratory test E3c) | `paper/tables/tabA1_e3c.tex` | `tabA1` |
| Online Resource 1, Table S1 (rubric v1.1 vs v1.2) | `paper/tables/tabA2_r20_r21.tex` | `tabA2` |
| Online Resource 1, Table S2 (extractor acceptance) | `paper/tables/tabA3_extractor.tex` | `tabA3` |
| Fig. 2 (the 36 forecasts) | `paper/figures/fig2_forecasts.pdf` | `fig2` |
| Fig. 3 (value_hit by category/run/prompt) | `paper/figures/fig3_valuehit_prompt.pdf` | `fig3` |
| Fig. 4 (judge score distributions) | `paper/figures/fig6_judge_dist.pdf` | `fig6` |
| Fig. 5 (decision agreement under perturbation) | `paper/figures/fig4_sensitivity.pdf` | `fig4` |
| Fig. C1 (value_hit robustness grid) | `paper/figures/figA1_vh_grid.pdf` | `figA1` |

Fig. 1 is a hand-drawn diagram; Tables 1 and 3 are written directly in the manuscript source. None of them is generated by this script.

### 2. Significance tests from the frozen per-question outputs

```
python 29_significance.py --sources ragas,ablation --out-dir <new dir>
```

reproduces `data/results/R19_significance/existing/significance.json`, and

```
python 29_significance.py --sources judge \
    --judge-files data/results/R21_judge_v12/run1/judge_run1_qwenmax_20261026_010334.json \
                  data/results/R21_judge_v12/run2/judge_run2_qwenmax_20261026_013705.json \
                  data/results/R21_judge_v12/run3/judge_run3_qwenmax_20261026_013706.json \
    --out-dir <new dir>
```

reproduces `data/results/R21_judge_v12/significance_judge/significance.json`. The output directory must not exist; the script refuses to overwrite. The human-evaluation results are reproduced with

```
python 29_significance.py --sources judge,human \
    --judge-files <the three R21 run files above> \
    --human-dir data/results/R22_human_agreement/human_csv/formal \
    --out-dir <new dir>
python 23_human_judge_agreement.py \
    --human-dir data/results/R22_human_agreement/human_csv/formal \
    --out-dir <new dir>
```

which reproduce `data/results/R22_human_agreement/significance_human/significance.json` and `data/results/R22_human_agreement/agreement/agreement.json` (Table 6).

### 3. Full pipeline re-run

Requires `DEEPSEEK_API_KEY`; the evaluation steps additionally require `QWEN_API_KEY`. A GPU is optional and only affects local model speed. Because the `deepseek-chat` alias now resolves to a different model version, a re-run produces fresh answers rather than the released ones.

1. `python 01_build_forecasts.py` — write `data/forecasts.json`. The released file contains simulated monthly forecasts standing in for a real forecasting module's output; `--noise-level`/`--noise-seed` produce the perturbed inputs used in the sensitivity experiment.
2. `python 02_build_vectordb.py` — render the forecasts as retrievable documents and build the Chroma store (forecast collection plus the static knowledge base, `--kb v2` by default). Perturbed inputs are routed through the `RAG_FORECAST_PATH`, `RAG_DOCS_PATH` and `RAG_CHROMA_DIR` environment overrides so the clean inputs and store are untouched.
3. `python 04_run_comparison.py --run-id N` — run the four systems over the 116 queries; the paper used three runs (N = 1, 2, 3).
4. `python 06_ablation_b_class.py --run-id N` — routing ablation on the category-B queries; `python 09_prompt_ablation.py --run-id N` — prompt-strength ablation.
5. Post-hoc metrics without further generation: `05`, `07`, `08`, `13`, `16`, `17`, `19`, `27` (see the layout below).
6. `python 10_ragas_eval.py` (separate environment) and `python 14_context_metrics.py` — third-party scoring of the stored answers.
7. `python 21_llm_judge.py` — LLM-judge scoring (rubric in `20_eval_rubric.py`); `22`, `30`, `23` build and analyse the human-evaluation materials.
8. `29_significance.py`, `31_paper_figures_tables.py`, `32_gm11_annual.py`, `33_online_resource.py` — statistical tests and all paper artefacts.

Scripts `24`, `25` and `26` are provenance-only: they document how the query set was built but need raw candidate pools that are not released.

## Repository layout

### Scripts

| File | Purpose |
|---|---|
| `01_build_forecasts.py` | Build the 3-city x 12-month simulated forecast file; optional noise injection. |
| `02_build_vectordb.py` | Render forecasts as retrievable documents and build the Chroma store (forecast and static-KB collections). |
| `03_systems.py` | Implementations of the four compared systems and the no-routing variant (imported by the runners). |
| `04_run_comparison.py` | Run the four-system comparison over the query set (category filter, subset size, resume). |
| `05_analyze_results.py` | Per-category analysis of a comparison run, including fabrication and non-degradation checks. |
| `06_ablation_b_class.py` | Routing ablation on category-B multi-city queries, with city-coverage metrics. |
| `07_strict_eval_b.py` | Strict re-evaluation of stored ablation answers without new LLM calls. |
| `08_strict_eval_v3.py` | Strict re-evaluation of stored main-comparison answers without new LLM calls. |
| `09_prompt_ablation.py` | Repeat the comparison under the medium and loose prompt variants. |
| `10_ragas_eval.py` | RAGAS scoring of stored answers with the qwen-max evaluator (separate environment). |
| `12_review_packet_from_traces.py` | Build a per-sentence review packet for low-scoring answers from RAGAS traces. |
| `13_build_reference_contexts.py` | Build the rule-based reference contexts used for context recall. |
| `14_context_metrics.py` | RAGAS context precision and context recall over stored answers. |
| `15_advanced_baseline_smoke.py` | Unit and smoke tests for the Advanced-RAG baseline. |
| `15b_bplus_scan50.py` | Full-query-set retrieval-layer acceptance scan for the Advanced-RAG baseline. |
| `16_decision_truth.py` | Data-layer simulation of whether injected noise can flip the decision truth (zero API). |
| `17_da_extract.py` | Extract decisions from stored answers and compute decision agreement with the supplied forecasts. |
| `18_data_claim_faith.py` | Post-process RAGAS faithfulness traces into a data-claim faithfulness metric. |
| `19_vh_threshold_robustness.py` | Recompute value_hit on a tolerance x window x year-filter grid. |
| `20_eval_rubric.py` | Shared rubric module (anchors, fact cards, judge prompts) for the human evaluation and the LLM judge. |
| `20b_bstar_recount.py` | Rebuild the quantified common-sense sentence candidates on the review-packet questions. |
| `21_llm_judge.py` | Run the qwen-max LLM judge over stored answers. |
| `22_human_eval_pack.py` | Build the blind human-evaluation packets, sampling manifest and answer keys. |
| `23_human_judge_agreement.py` | Compute human-judge agreement and inter-rater reliability (zero API). |
| `24_query_pool_from_dureader.py` | Filter the DuReader corpus for real travel questions about the three cities (provenance only). |
| `25_query_expand_controlled.py` | Deterministic month/city slot-replacement expansion of seed queries (provenance only). |
| `26_queryset_finalize_check.py` | Audit checks run when the 116-query set was finalised (provenance only). |
| `27_sensitivity_summary.py` | Aggregate the forecast-perturbation results across noise levels and seeds. |
| `28_bc_extract_gold.py` | Build B/C blind-annotation packets and evaluate the rule-based claim extractor against the gold annotation. |
| `29_significance.py` | Paired significance tests from frozen per-question outputs (see above). |
| `30_human_eval_web.py` | Convert the frozen blind packs into single-file web questionnaires and import returned scores. |
| `31_paper_figures_tables.py` | Regenerate all paper figures and LaTeX tables from the frozen results (see above). |
| `32_gm11_annual.py` | Recompute the GM(1,1) annual extrapolation error on the yearbook visitor series. |
| `33_online_resource.py` | Generate the Online Resource 1 LaTeX file: verbatim Chinese prompts with English translations of the ablation prompts, the judge prompt, example fact cards (S1–S6) and supplementary material (S7–S10: common-sense sentence extraction rule, offline rating pages, rubric v1.1/v1.2 comparison, rule-based claim extractor). Run `31_paper_figures_tables.py` first, because S9 and S10 read `paper/tables/tabA2_r20_r21.tex` and `tabA3_extractor.tex`. |

### Support modules

| File | Purpose |
|---|---|
| `config.py` | Endpoints, model names, data paths and retrieval budget. |
| `embedding_wrapper.py` | Embedding-model loader (`BAAI/bge-small-zh-v1.5`; hash-based fallback for offline pipeline tests only). |
| `eval_guard.py` | Shared check that marks a stored answer as a generation failure. |
| `query_metadata.py` | Carry query provenance metadata for result archiving; never passed to the systems or prompts. |
| `query_rewriter.py` | Multi-query rewriting for the Advanced-RAG baseline (temperature 0, cached). |
| `rerank_wrapper.py` | Candidate selectors for the Advanced-RAG baseline (cross-encoder; RRF for offline development only). |
| `run_meta.py` | Shared run-archiving helpers (git commit, fingerprints). |
| `test_queries.py` | The frozen 116-query evaluation set (the earlier 50-query V1 set is kept in the same file for reference). |

## Data

- `data/forecasts.json` — 36 simulated monthly demand forecasts (3 cities x 12 months of 2026): predicted visitor volume, year-on-year growth, season label, seasonal coefficient, events and a confidence tag.
- `data/forecast_docs.json` — the same 36 forecasts rendered as the Chinese text documents that are embedded for retrieval.
- `data/static_kb_v2.json` — curated static knowledge base: 150 attraction entries for the three cities (id, city, name, descriptive text, A-level grade, source list version, facet). Names and grades come from public lists of the Guangxi Department of Culture and Tourism; the descriptive texts were written for this project. `data/static_kb_v2_sources.md` documents the compilation, and `data/static_kb.json` is the snapshot that `02_build_vectordb.py` writes at build time; in this release it is identical to `static_kb_v2.json`.
- `data/annual/guangxi_domestic_visitors_2010_2024.csv` — annual domestic visitor counts for the three cities from the Guangxi Statistical Yearbook, used by `32_gm11_annual.py`.
- `data/noise/` — one released perturbed-input example (noise level k = 0.30, seed 1): the perturbed `forecasts.json` and its rendered documents.
- `data/query_pool/expansion_rules_v1.json` — deterministic slot-replacement rules used for the controlled expansion of seed queries.
- `data/query_pool/R13_finalize/change_manifest.json` — audit manifest recording how each candidate became a formal query (old/new values redacted).
- `data/references/reference_contexts.json` — earlier (R7) version of the context-recall reference contexts, kept for provenance; the 70-query version used by the evaluation is under `data/results/R13_queryset_finalize/`.
- `test_queries.py` — the frozen evaluation set: 116 Chinese queries in six categories (A: 36 single-city time-sensitive; B: 26 multi-city comparisons; C: 18 cross-period; D: 15 static; E: 12 adversarial outside forecast coverage; F: 9 persona-conditioned). By origin: 48 author-constructed, 31 real seeds collected from public travel platforms (de-identified and lightly reworded), 26 controlled expansions of the seeds, 11 derived from DuReader 2.0.

### Frozen results (`data/results/`)

Each directory contains the outputs of one work package, plus run metadata and logs.

- `R13_queryset_finalize/` — audit artefacts of the query-set finalisation, including the 70-query reference contexts.
- `R14_main/` — the main four-system comparison: three generation runs, the routing and prompt ablations, post-hoc evaluations and logs.
- `R15_sensitivity/` — forecast-perturbation runs (noise levels k = 0.1, 0.3, 0.7, three seeds each), decision-agreement outputs, perturbed input files and the summary behind Table 8 and Fig. 5.
- `R16_bc_extract/` — blind claim annotation for categories B and C (gold sets and annotation guideline) and the rule-based extractor's acceptance checks.
- `R17_human_eval_pack/formal_v2/` — sampling manifest and answer keys of the formal human-evaluation round.
- `R18_ragas_full/` — RAGAS scores and traces (main metrics, context metrics, the no-routing recall ablation, data-claim faithfulness).
- `R19_significance/existing/` — the pre-registered and exploratory paired significance tests (Table 5).
- `R20_judge_full/` — LLM-judge scores under rubric v1.1 (three runs, self-consistency checks, significance).
- `R21_judge_v12/` — LLM-judge scores under rubric v1.2, the version reported in the paper (three runs, self-consistency checks, significance).
- `R22_human_agreement/` — the three evaluators' scores (`human_csv/`, anonymised as evaluator 1-3; `calib/` is the calibration round, `formal/` the 120 scored answers per evaluator), human-judge agreement and the human-evaluation significance tests (Table 6). The evaluators consented to the release of their anonymised scores.
- `R24_gm11_annual/` — the GM(1,1) annual extrapolation recomputation.

Files under `data/results/` are AI-generated, unverified experimental artefacts; baseline answers may contain deliberate or known errors.

## Differences from the original working tree

Relative to the original working repository, this release differs as follows. All other files are byte-identical; see `SHA256SUMS`.

- `test_queries.py`: the fields `query_original` (original wording of the collected platform posts) and `notes` (annotation notes quoting post details) were removed; the `source` values of platform-derived queries were normalised to "小红书，已脱敏改写" (Xiaohongshu, de-identified rewrite), and post dates were removed; three adapted adversarial queries (E_10 to E_12) keep their original source wording, which gives only the collection month. The query texts used in the experiments (`query`) and all other fields are unchanged.
- `data/query_pool/R13_finalize/change_manifest.json`: the old/new values of `query_original`, `question`, `notes` and `source` were replaced by `[redacted]`; `queryset_sha256` was recomputed for the redacted query set (original value: `65fb468fd6327415e2002a002a81a5a3e438daa2d8ea834711f3eb22e2c3dbe9`).
- `10_ragas_eval.py`: the account-specific embedding endpoint was replaced by the public DashScope endpoint, overridable via `EMB_BASE_URL`.
- `33_online_resource.py`: the author line of the generated Online Resource 1 is left as a placeholder (`Authors: TODO`); the article's Online Resource 1 gives the author names.
- Not released: raw query collection records; `data/results/R13_queryset_finalize/*/t4_repro/`; prototype-stage results (R9-R12 and earlier); internal lab notes.

## Notes

- Meta blocks inside result files contain absolute paths of the original compute environment (`/root/autodl-tmp/rag_prototype/...`) and commit hashes of the private working repository; they are kept as provenance and do not refer to this release.
- Code comments are in Chinese and sometimes cite internal notes (`docs/...`, `MEMO_...`, `PROJECT_STATE`) that are not included in this release. The paper and its Online Resource 1 are the authoritative description of the methods and results.
