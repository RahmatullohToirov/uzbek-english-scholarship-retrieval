# Retrieval results

Each row averages over the same paired intents. Arrows run from query to corpus.

| Direction | Retriever | Hit@1 | MRR@10 | Recall@5 | nDCG@10 |
|---|---|---:|---:|---:|---:|
| en → en | Word BM25 | 0.719 | 0.806 | 0.854 | 0.821 |
| en → en | Trigram BM25 | 0.844 | 0.887 | 0.906 | 0.892 |
| en → en | E5 small int8 | 0.906 | 0.940 | 0.946 | 0.931 |
| uz → uz | Word BM25 | 0.740 | 0.815 | 0.871 | 0.819 |
| uz → uz | Trigram BM25 | 0.927 | 0.958 | 0.978 | 0.957 |
| uz → uz | E5 small int8 | 0.740 | 0.808 | 0.883 | 0.826 |
| en → uz | Word BM25 | 0.058 | 0.094 | 0.114 | 0.108 |
| en → uz | Trigram BM25 | 0.177 | 0.304 | 0.428 | 0.359 |
| en → uz | E5 small int8 | 0.573 | 0.702 | 0.854 | 0.744 |
| uz → en | Word BM25 | 0.077 | 0.112 | 0.129 | 0.126 |
| uz → en | Trigram BM25 | 0.198 | 0.306 | 0.411 | 0.357 |
| uz → en | E5 small int8 | 0.656 | 0.746 | 0.820 | 0.763 |

## Paired differences in nDCG@10

E5 minus trigram BM25, with a 95% percentile interval from 5,000 paired
bootstrap samples of intents (seed 42). The corpus stays fixed. These
intervals describe sensitivity to the pilot question mix only.

| Direction | Mean difference | Lower | Upper |
|---|---:|---:|---:|
| en → en | +0.039 | -0.010 | +0.090 |
| uz → uz | -0.131 | -0.186 | -0.078 |
| en → uz | +0.385 | +0.306 | +0.469 |
| uz → en | +0.406 | +0.329 | +0.486 |
