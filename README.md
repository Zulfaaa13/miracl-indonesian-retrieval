# Combining BM25 with MiniLM and E5 for Indonesian Passage Retrieval on MIRACL

This pilot asks whether semantic reranking improves the top ten passages returned by BM25 for Indonesian questions. It tunes parameters on 240 training queries and compares five methods on the same 20 development queries. The search index contains 1,446,315 passages. The random seed is 42.

## Model versions

The notebook loads the following Hugging Face revisions so that reruns use the same model files. The identifiers are already set in the notebook.

| Encoder | Repository | Revision |
|---|---|---|
| MiniLM | sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | `e8f8c211226b894fcb81acc59f3b34ba3efd5f42` |
| E5-small | intfloat/multilingual-e5-small | `614241f622f53c4eeff9890bdc4f31cfecc418b3` |

## Run the experiment

1. Download [MIRACL_20_Query_Review.ipynb](MIRACL_20_Query_Review.ipynb) using the raw file download button on GitHub.
2. Open [Google Colab](https://colab.research.google.com/) and select **File → Upload notebook**. Choose the downloaded file.
3. Start a fresh GPU runtime with Python 3.12 or later. The setup cell installs Java 21 and the Python packages. Allow disk space for the Lucene index and both encoders.
4. Review the setup and dataset cells before running. The dataset loader uses `trust_remote_code=True` to execute the MIRACL loading script. If authentication is needed, add `HF_TOKEN` in Colab Secrets.
5. Run the cells in order. Leave `EVAL_N = 20` and `GEMINI_MAX_CALLS = 0` for the five local methods. The last cell requests a download of `MIRACL_Trial_20_Results.zip`. If blocked, download it from the Colab Files pane before disconnecting.

## Using VS Code with Colab

Open this repository in VS Code and install the [Google Colab extension](https://marketplace.visualstudio.com/items?itemName=Google.colab). Open the notebook, choose **Select Kernel → Colab**, sign in and select a GPU runtime. Check GPU availability before starting the data download. For the simplest way to use Secrets and download the final archive, run the notebook in the Colab browser interface. A local Python kernel would require changes to the Colab-specific setup, paths and file handling.

## Reported results

The values below and in [reported_metrics.csv](reported_metrics.csv) come from Table 5 of the manuscript. They summarize the original pilot. The original per-query rankings for the five methods are unavailable. The separate Gemini files cover one completed query.

| Method | nDCG@10 | MRR@10 | Recall@100 |
|---|---:|---:|---:|
| Original BM25 | 0.4714 | 0.4947 | 0.9367 |
| MiniLM reranking of original BM25 | 0.4707 | 0.5396 | 0.9367 |
| Tuned BM25 | 0.4750 | 0.5026 | 0.9533 |
| Tuned BM25 + MiniLM | 0.5678 | 0.6028 | 0.9533 |
| Tuned BM25 + E5-small | 0.7024 | 0.7750 | 0.9533 |

The MiniLM and E5 fusion methods reorder the same top 100 candidates from tuned BM25. This explains why their Recall@100 is identical. E5-small had the highest mean nDCG@10 on these 20 queries. The pilot covers only 20 of 960 development queries.

## Check a new run

Open `dashboard.html` in the extracted results folder. Compare `table_retrieval_metrics.csv` with the table above. The five method labels in the notebook follow the same order. Inspect `run_summary.json`, `evaluation_query_ids.csv`, `per_query_metrics.csv` and `rankings.csv` to investigate differences. Timing depends on hardware and runtime conditions.

## Optional Gemini experiment

The original experiment completed only one Gemini query. It is excluded from the five-method comparison. To request new rerankings, check model availability, quota and pricing first. Add `GEMINI_API_KEY` to Colab Secrets, grant the notebook access and set `GEMINI_MAX_CALLS` to the desired limit before running. Requests send queries and candidate text to Google. Keep keys, caches and generated archives out of the repository.

## Data and models

- [MIRACL paper](https://aclanthology.org/2023.tacl-1.63/) and [queries and relevance judgments](https://huggingface.co/datasets/miracl/miracl)
- [Pyserini MIRACL indexes](https://castorini.github.io/pyserini/2cr/miracl.html)
- [Multilingual MiniLM](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) and [multilingual E5-small](https://huggingface.co/intfloat/multilingual-e5-small)

## Archived pilot tables

The CSVs preserve the displayed precision of the saved notebook tables. They are not a new run. The original notebook labels use *awal* for the original settings and *tuned* for the selected settings. The letter codes B, S, T, M and E follow the order in reported_metrics.csv.

| File | Contents |
|---|---|
| [recorded_bm25_grid.csv](recorded_bm25_grid.csv) | 20 BM25 training configurations |
| [recorded_fusion_grid.csv](recorded_fusion_grid.csv) | 55 encoder, length and weight combinations |
| [recorded_paired.csv](recorded_paired.csv) | Paired nDCG differences relative to original BM25, bootstrap intervals and counts |
| [recorded_latency.csv](recorded_latency.csv) | Mean, median and 95th percentile in milliseconds |
| [recorded_gemini.csv](recorded_gemini.csv) | Scores for the single successful API comparison |
| [recorded_gemini_case.csv](recorded_gemini_case.csv) | The one completed question and its reported difference |
| [recorded_gemini_time.csv](recorded_gemini_time.csv) | API time in milliseconds |

The archived Gemini delta was rounded separately. Subtracting displayed scores can differ by 0.0001. The semantic-only timer ends before sorting. Fusion timing includes sorting. Small timing differences should be interpreted cautiously.


## Earlier baseline cited in Section 1

The earlier run on 960 development queries motivated the pilot. These figures come from the saved baseline dashboard in MIRACL_BM25_MiniLM_Gemini_Tables.ipynb. They are separate from the 20-query comparison in reported_metrics.csv. The upload includes the pilot notebook only.

| Earlier method | nDCG@10 | MRR@10 | Recall@100 |
|---|---:|---:|---:|
| Original BM25 | 0.4486 | 0.5306 | 0.9041 |
| MiniLM reranking of original BM25 | 0.3886 | 0.4638 | 0.9041 |

Reranking improved nDCG@10 on 341 queries, left 178 unchanged and worsened 441. The 960-query development set includes the 20 pilot queries.

