# Would a different tie order change the result?

In **175 of 1,152 rankings**, at least two ways of ordering equally scored documents give different nDCG@10 values. Reversing the document ID rule exposes **52** of those cases. A check with only two orders can miss a tie that matters.

Each row averages 96 questions. Ascending and descending use document IDs to break ties. **Expected** is the published score, averaged over all permutations within each exact tie.

| Query → index | Retriever | Sensitive | Lower | ID ↑ | Expected | ID ↓ | Upper |
|---|---|---:|---:|---:|---:|---:|---:|
| en → en | Word BM25 | 0 | 0.8207 | 0.8207 | 0.8207 | 0.8207 | 0.8207 |
| en → en | Trigram BM25 | 0 | 0.8918 | 0.8918 | 0.8918 | 0.8918 | 0.8918 |
| en → en | E5 small int8 | 0 | 0.9311 | 0.9311 | 0.9311 | 0.9311 | 0.9311 |
| uz → uz | Word BM25 | 1 | 0.8186 | 0.8187 | 0.8187 | 0.8186 | 0.8187 |
| uz → uz | Trigram BM25 | 0 | 0.9574 | 0.9574 | 0.9574 | 0.9574 | 0.9574 |
| uz → uz | E5 small int8 | 0 | 0.8260 | 0.8260 | 0.8260 | 0.8260 | 0.8260 |
| en → uz | Word BM25 | 85 | 0.0482 | 0.0976 | 0.1081 | 0.1107 | 0.9337 |
| en → uz | Trigram BM25 | 0 | 0.3590 | 0.3590 | 0.3590 | 0.3590 | 0.3590 |
| en → uz | E5 small int8 | 0 | 0.7438 | 0.7438 | 0.7438 | 0.7438 | 0.7438 |
| uz → en | Word BM25 | 89 | 0.0691 | 0.1089 | 0.1263 | 0.1351 | 0.8835 |
| uz → en | Trigram BM25 | 0 | 0.3575 | 0.3575 | 0.3575 | 0.3575 | 0.3575 |
| uz → en | E5 small int8 | 0 | 0.7632 | 0.7632 | 0.7632 | 0.7632 | 0.7632 |

Lower puts every relevant document last within its score group. Upper puts them first. Moving a relevant result forward past an irrelevant one can only improve or preserve all four metrics. These extremes use the answers for each query, so they bound the effect of tie order. They are neither confidence intervals nor estimates of deployable performance.

## Which metrics can change?

Counts pool the four language directions. Each question appears in multiple rankings. All-zero BM25 rows have no matching terms. Other rankings can still have a zero-score group at a cutoff.

| Retriever | Scores | Rankings | Hit@1 | MRR@10 | Recall@5 | nDCG@10 |
|---|---|---:|---:|---:|---:|---:|
| E5 small int8 | Some nonzero | 384 | 0 | 0 | 0 | 0 |
| Trigram BM25 | Some nonzero | 384 | 0 | 0 | 0 | 0 |
| Word BM25 | Some nonzero | 229 | 0 | 20 | 19 | 20 |
| Word BM25 | All zero | 155 | 155 | 155 | 155 | 155 |

A metric is sensitive if its upper and lower values for a ranking differ by more than 1e-12. Scores, questions and relevance labels stay fixed. Near ties are left alone.

Run `python3 -m benchmark.ties` from the repository root. The [TorchMetrics comparison](torchmetrics.md) tests whether a second implementation reproduces the expected values.
