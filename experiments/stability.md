# Do the same E5 results change across runs?

For each question we reverse the order of the two summaries within every
passage. A change means a different first-place set. The intersection counts
intents affected in both runs, regardless of the identity of the first result.

| Query | Changes in A | Changes in B | In both | In either |
|---|---:|---:|---:|---:|
| en | 8 | 9 | 6 | 11 |
| uz | 16 | 20 | 15 | 21 |
| uz-Cyrl | 30 | 33 | 27 | 36 |
| uz-converted | 16 | 20 | 15 | 21 |

| Query | Order changed first place only in A | Only in B |
|---|---|---|
| en | q28, q89 | q18, q83, q90 |
| uz | q71 | q15, q18, q19, q42, q68 |
| uz-Cyrl | q02, q24, q70 | q33, q36, q62, q63, q75, q91 |
| uz-converted | q71 | q15, q18, q19, q42, q68 |

## Averaging scores from both orders

Agreement counts identical first-place sets across runs after averaging.
The last two columns show mean nDCG@10 differences against single-language
summaries in the query language on the same machine. All three Uzbek forms
use Latin-script Uzbek summaries as their control.

| Query | First results in agreement | Change in A | Change in B |
|---|---:|---:|---:|
| en | 95 / 96 | +0.015 | +0.015 |
| uz | 94 / 96 | +0.039 | +0.033 |
| uz-Cyrl | 90 / 96 | +0.124 | +0.156 |
| uz-converted | 92 / 96 | +0.042 | +0.034 |

The published comparison uses the [Apple silicon reference](bilingual/e5.tsv)
as A and the [Ubuntu replay](bilingual-ubuntu.tsv) as B. The four rows
represent repeated measures on the same intents. Two machines cannot
isolate the cause of floating-point or ranking differences.

[Protocol, examples and run provenance](bilingual.md)
