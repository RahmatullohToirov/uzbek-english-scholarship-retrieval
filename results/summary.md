# Retrieval results

Each row averages over the same paired intents. Arrows run from query to corpus.

| Direction | Retriever | Hit@1 | MRR@10 | Recall@5 | nDCG@10 |
|---|---|---:|---:|---:|---:|
| en → en | Word BM25 | 0.719 | 0.792 | 0.859 | 0.823 |
| en → en | Trigram BM25 | 0.781 | 0.841 | 0.844 | 0.862 |
| en → en | E5 small int8 | 0.875 | 0.938 | 0.984 | 0.942 |
| uz → uz | Word BM25 | 0.719 | 0.831 | 0.891 | 0.844 |
| uz → uz | Trigram BM25 | 0.969 | 0.984 | 0.969 | 0.972 |
| uz → uz | E5 small int8 | 0.750 | 0.848 | 0.922 | 0.860 |
| en → uz | Word BM25 | 0.081 | 0.172 | 0.232 | 0.224 |
| en → uz | Trigram BM25 | 0.219 | 0.376 | 0.531 | 0.469 |
| en → uz | E5 small int8 | 0.625 | 0.780 | 0.938 | 0.836 |
| uz → en | Word BM25 | 0.135 | 0.220 | 0.271 | 0.267 |
| uz → en | Trigram BM25 | 0.250 | 0.402 | 0.500 | 0.476 |
| uz → en | E5 small int8 | 0.688 | 0.794 | 0.906 | 0.809 |

## Paired differences in nDCG@10

E5 minus trigram BM25, with a 95% percentile interval from 5,000 paired
bootstrap samples of intents (seed 42). The corpus stays fixed. These
intervals describe sensitivity to the pilot question mix only.

| Direction | Mean difference | Lower | Upper |
|---|---:|---:|---:|
| en → en | +0.080 | +0.008 | +0.168 |
| uz → uz | -0.111 | -0.189 | -0.043 |
| en → uz | +0.368 | +0.255 | +0.479 |
| uz → en | +0.334 | +0.234 | +0.429 |
