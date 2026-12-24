# Uzbek query script experiment

Each condition uses the same 32 intents, document bodies and binary labels.
The document language stays fixed within a row. Scores are mean nDCG@10.

| Documents | Retriever | Original Latin | Cyrillic | Converted to Latin |
|---|---|---:|---:|---:|
| uz | Word BM25 | 0.844 | 0.200 | 0.819 |
| uz | Trigram BM25 | 0.972 | 0.200 | 0.949 |
| uz | E5 small int8 | 0.860 | 0.678 | 0.856 |
| en | Word BM25 | 0.267 | 0.200 | 0.267 |
| en | Trigram BM25 | 0.476 | 0.200 | 0.474 |
| en | E5 small int8 | 0.809 | 0.825 | 0.817 |

## Paired changes

Each cell reports the mean per-intent difference and a 95% bootstrap interval
(5,000 paired draws, seed 42). These intervals only vary the pilot question mix.

| Documents | Retriever | Cyrillic minus original | Converted minus Cyrillic |
|---|---|---:|---:|
| uz | Word BM25 | -0.644 [-0.726, -0.556] | +0.619 [+0.521, +0.710] |
| uz | Trigram BM25 | -0.772 [-0.799, -0.738] | +0.749 [+0.700, +0.788] |
| uz | E5 small int8 | -0.182 [-0.259, -0.109] | +0.178 [+0.107, +0.254] |
| en | Word BM25 | -0.067 [-0.150, +0.009] | +0.067 [-0.007, +0.152] |
| en | Trigram BM25 | -0.276 [-0.393, -0.160] | +0.274 [+0.158, +0.392] |
| en | E5 small int8 | +0.015 [-0.072, +0.104] | -0.007 [-0.099, +0.078] |

The converter reproduces 25 of 32 original Latin strings exactly.
Different strings occur for q05, q12, q13, q16, q17, q26, q30.

[Per-question metrics](per-query.tsv) · [E5 scores](e5.tsv)
