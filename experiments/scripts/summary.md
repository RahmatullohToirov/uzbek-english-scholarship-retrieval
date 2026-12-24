# Uzbek query script experiment

Each condition uses the same 96 intents, document bodies and binary labels.
The document language stays fixed within a row. Scores are mean nDCG@10.

| Documents | Retriever | Original Latin | Cyrillic | Converted to Latin |
|---|---|---:|---:|---:|
| uz | Word BM25 | 0.819 | 0.067 | 0.810 |
| uz | Trigram BM25 | 0.957 | 0.067 | 0.953 |
| uz | E5 small int8 | 0.826 | 0.583 | 0.825 |
| en | Word BM25 | 0.126 | 0.067 | 0.126 |
| en | Trigram BM25 | 0.357 | 0.067 | 0.357 |
| en | E5 small int8 | 0.763 | 0.646 | 0.764 |

## Paired changes

Each cell reports the mean per-intent difference and a 95% bootstrap interval
(5,000 paired draws, seed 42). These intervals only vary the pilot question mix.

| Documents | Retriever | Cyrillic minus original | Converted minus Cyrillic |
|---|---|---:|---:|
| uz | Word BM25 | -0.751 [-0.806, -0.690] | +0.743 [+0.680, +0.800] |
| uz | Trigram BM25 | -0.890 [-0.913, -0.862] | +0.886 [+0.856, +0.911] |
| uz | E5 small int8 | -0.243 [-0.300, -0.188] | +0.241 [+0.187, +0.299] |
| en | Word BM25 | -0.059 [-0.110, -0.015] | +0.059 [+0.015, +0.110] |
| en | Trigram BM25 | -0.290 [-0.367, -0.213] | +0.290 [+0.214, +0.367] |
| en | E5 small int8 | -0.117 [-0.182, -0.051] | +0.118 [+0.053, +0.183] |

The converter reproduces 87 of 96 original Latin strings exactly.
Different strings occur for q05, q12, q13, q16, q17, q26, q30, q51, q78.

[Per-question metrics](per-query.tsv) · [E5 scores](e5.tsv)
