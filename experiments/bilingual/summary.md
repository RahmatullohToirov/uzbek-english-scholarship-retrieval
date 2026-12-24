# Searching both summaries of each scholarship

Mean nDCG@10 over 96 paired intents and 72 programs.
The first two columns of scores use one language. The next two join the summaries
in the indicated order. RRF combines the two single-language rankings.
Mean averages each program’s scores from the two joined orders before ranking.

| Query | Retriever | EN | UZ | EN + UZ | UZ + EN | RRF | Mean |
|---|---|---:|---:|---:|---:|---:|---:|
| en | Word BM25 | 0.821 | 0.108 | 0.818 | 0.818 | 0.792 | 0.818 |
| en | Trigram BM25 | 0.892 | 0.359 | 0.896 | 0.896 | 0.666 | 0.896 |
| en | E5 small int8 | 0.931 | 0.744 | 0.953 | 0.936 | 0.891 | 0.946 |
| uz | Word BM25 | 0.126 | 0.819 | 0.821 | 0.821 | 0.751 | 0.821 |
| uz | Trigram BM25 | 0.357 | 0.957 | 0.963 | 0.963 | 0.683 | 0.963 |
| uz | E5 small int8 | 0.763 | 0.826 | 0.856 | 0.871 | 0.846 | 0.865 |
| uz-Cyrl | Word BM25 | 0.067 | 0.067 | 0.067 | 0.067 | 0.067 | 0.067 |
| uz-Cyrl | Trigram BM25 | 0.067 | 0.067 | 0.067 | 0.067 | 0.067 | 0.067 |
| uz-Cyrl | E5 small int8 | 0.646 | 0.583 | 0.698 | 0.724 | 0.687 | 0.707 |
| uz-converted | Word BM25 | 0.126 | 0.810 | 0.813 | 0.813 | 0.743 | 0.813 |
| uz-converted | Trigram BM25 | 0.357 | 0.953 | 0.960 | 0.960 | 0.680 | 0.960 |
| uz-converted | E5 small int8 | 0.764 | 0.825 | 0.852 | 0.869 | 0.845 | 0.866 |

## Do two summaries help when the query language is known?

The comparator matches the query language, using Latin-script Uzbek documents
for all three Uzbek inputs. Differences are bilingual minus single-language nDCG@10.
The counts refer to per-intent gains, unchanged scores and losses.

| Query | Retriever | View | Against | Change [95% interval] | Better / same / worse |
|---|---|---|---|---:|---:|
| en | Word BM25 | en+uz | en | -0.002 [-0.013, +0.009] | 2 / 89 / 5 |
| en | Word BM25 | rrf | en | -0.029 [-0.057, -0.007] | 0 / 90 / 6 |
| en | Word BM25 | mean | en | -0.002 [-0.013, +0.009] | 2 / 89 / 5 |
| en | Trigram BM25 | en+uz | en | +0.004 [-0.010, +0.020] | 6 / 83 / 7 |
| en | Trigram BM25 | rrf | en | -0.226 [-0.293, -0.160] | 6 / 45 / 45 |
| en | Trigram BM25 | mean | en | +0.004 [-0.010, +0.020] | 6 / 83 / 7 |
| en | E5 small int8 | en+uz | en | +0.022 [+0.003, +0.044] | 9 / 83 / 4 |
| en | E5 small int8 | rrf | en | -0.040 [-0.077, -0.003] | 8 / 68 / 20 |
| en | E5 small int8 | mean | en | +0.015 [-0.004, +0.037] | 8 / 82 / 6 |
| uz | Word BM25 | en+uz | uz | +0.002 [-0.004, +0.012] | 3 / 88 / 5 |
| uz | Word BM25 | rrf | uz | -0.067 [-0.102, -0.035] | 1 / 76 / 19 |
| uz | Word BM25 | mean | uz | +0.002 [-0.004, +0.012] | 3 / 88 / 5 |
| uz | Trigram BM25 | en+uz | uz | +0.006 [-0.004, +0.017] | 8 / 86 / 2 |
| uz | Trigram BM25 | rrf | uz | -0.275 [-0.344, -0.209] | 4 / 42 / 50 |
| uz | Trigram BM25 | mean | uz | +0.006 [-0.004, +0.017] | 8 / 86 / 2 |
| uz | E5 small int8 | en+uz | uz | +0.030 [-0.006, +0.067] | 20 / 64 / 12 |
| uz | E5 small int8 | rrf | uz | +0.020 [-0.012, +0.051] | 19 / 65 / 12 |
| uz | E5 small int8 | mean | uz | +0.039 [+0.006, +0.074] | 20 / 66 / 10 |
| uz-Cyrl | Word BM25 | en+uz | uz | +0.000 [+0.000, +0.000] | 0 / 96 / 0 |
| uz-Cyrl | Word BM25 | rrf | uz | +0.000 [+0.000, +0.000] | 0 / 96 / 0 |
| uz-Cyrl | Word BM25 | mean | uz | +0.000 [+0.000, +0.000] | 0 / 96 / 0 |
| uz-Cyrl | Trigram BM25 | en+uz | uz | +0.000 [+0.000, +0.000] | 0 / 96 / 0 |
| uz-Cyrl | Trigram BM25 | rrf | uz | +0.000 [+0.000, +0.000] | 0 / 96 / 0 |
| uz-Cyrl | Trigram BM25 | mean | uz | +0.000 [+0.000, +0.000] | 0 / 96 / 0 |
| uz-Cyrl | E5 small int8 | en+uz | uz | +0.115 [+0.072, +0.159] | 43 / 43 / 10 |
| uz-Cyrl | E5 small int8 | rrf | uz | +0.103 [+0.061, +0.146] | 43 / 47 / 6 |
| uz-Cyrl | E5 small int8 | mean | uz | +0.124 [+0.082, +0.167] | 45 / 42 / 9 |
| uz-converted | Word BM25 | en+uz | uz | +0.003 [-0.004, +0.012] | 3 / 89 / 4 |
| uz-converted | Word BM25 | rrf | uz | -0.067 [-0.102, -0.035] | 1 / 76 / 19 |
| uz-converted | Word BM25 | mean | uz | +0.003 [-0.004, +0.012] | 3 / 89 / 4 |
| uz-converted | Trigram BM25 | en+uz | uz | +0.007 [-0.004, +0.017] | 10 / 84 / 2 |
| uz-converted | Trigram BM25 | rrf | uz | -0.273 [-0.341, -0.208] | 5 / 42 / 49 |
| uz-converted | Trigram BM25 | mean | uz | +0.007 [-0.004, +0.017] | 10 / 84 / 2 |
| uz-converted | E5 small int8 | en+uz | uz | +0.028 [-0.008, +0.065] | 20 / 64 / 12 |
| uz-converted | E5 small int8 | rrf | uz | +0.020 [-0.011, +0.052] | 19 / 65 / 12 |
| uz-converted | E5 small int8 | mean | uz | +0.042 [+0.010, +0.076] | 20 / 66 / 10 |

## Does passage order matter?

We reverse the two summaries within every joined passage. A change at rank one
means the set of programs sharing first place changed, regardless of relevance.

| Query | Retriever | Changed first result | UZ first minus EN first [95% interval] |
|---|---|---:|---:|
| en | Word BM25 | 0 | +0.000 [+0.000, +0.000] |
| en | Trigram BM25 | 0 | +0.000 [+0.000, +0.000] |
| en | E5 small int8 | 8 | -0.017 [-0.032, -0.005] |
| uz | Word BM25 | 0 | +0.000 [+0.000, +0.000] |
| uz | Trigram BM25 | 0 | +0.000 [+0.000, +0.000] |
| uz | E5 small int8 | 16 | +0.015 [-0.005, +0.037] |
| uz-Cyrl | Word BM25 | 0 | +0.000 [+0.000, +0.000] |
| uz-Cyrl | Trigram BM25 | 0 | +0.000 [+0.000, +0.000] |
| uz-Cyrl | E5 small int8 | 30 | +0.026 [-0.005, +0.059] |
| uz-converted | Word BM25 | 0 | +0.000 [+0.000, +0.000] |
| uz-converted | Trigram BM25 | 0 | +0.000 [+0.000, +0.000] |
| uz-converted | E5 small int8 | 16 | +0.016 [-0.004, +0.037] |

![How each E5 first result changes when the summaries are reversed](order.svg)

E5 changes at rank one, moving from English first to Uzbek first. A different
first result can still have identical Hit@1 when both answers have the same label.

| Query | Higher Hit@1 | Lower Hit@1 | Changed with equal Hit@1 |
|---|---:|---:|---:|
| en | 0 | 4 | 4 |
| uz | 5 | 1 | 10 |
| uz-Cyrl | 5 | 2 | 23 |
| uz-converted | 5 | 1 | 10 |

Intervals use 5,000 paired bootstrap resamples of intents with seed 42 and a fixed corpus.
These are descriptive comparisons on overlapping questions with provisional labels.
The four query forms are repeated measures of the same intents.

[Protocol and interpretation](../bilingual.md) · [Per-intent metrics](per-query.tsv) · [E5 scores](e5.tsv)
