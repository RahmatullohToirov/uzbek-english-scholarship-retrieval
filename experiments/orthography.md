# Does Uzbek query script change the ranking?

A student might type **Оксфордда** while a scholarship summary contains **Oksfordda** or **Oxford**. The study holds the documents and search intent fixed while varying query script.

[Interactive comparison](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/#study/q02/uz/uz/0) · [All results](scripts/summary.md) · [Per-intent scores](scripts/per-query.tsv)

## Protocol

1. Pair the 96 original Uzbek questions with [Cyrillic renderings](../data/uz-cyrl.tsv). These AI-authored variants await independent review.
2. Convert each Cyrillic string to Latin with a [deterministic converter](../benchmark/orthography.py). The converter receives only that string. It cannot inspect the original wording, candidate documents or labels.
3. Rank the same 72 programs for each input over English and Latin-script Uzbek summaries. All conditions share judgment IDs, retrieval settings and models.
4. Compare nDCG@10 within each intent. Report mean differences using unrounded scores with 95% percentile bootstrap intervals over intent IDs (5,000 draws with replacement, seed 42).

There are 1,728 rankings in the script study (96 intents × 3 forms × 2 document languages × 3 retrievers). Only 96 distinct information needs contribute evidence.

## E5 results on the reference Mac

| Comparison | Uzbek documents | English documents |
|---|---:|---:|
| Cyrillic minus original Latin | −0.243 [−0.300, −0.188] | −0.117 [−0.182, −0.051] |
| Converted minus Cyrillic | +0.241 [+0.187, +0.299] | +0.118 [+0.053, +0.183] |

For each document language, E5 scored lower with raw Cyrillic than with original Latin. The converter recovered most of the loss. Both lexical systems tied all 72 programs for every raw Cyrillic question. The score of 0.067 is the expected nDCG@10 over all tie orderings.

**Why the earlier result changed.** The [first pilot](https://github.com/RahmatullohToirov/uzbek-english-scholarship-retrieval/blob/v0.1.0-pilot.1/experiments/orthography.md) could not distinguish a script advantage over English documents. In the expanded pool, the original 32 questions still show little difference (−0.008). The new 64 show a larger decrease (−0.171). The [matched analysis](growth.md) separates these cohorts. Their wording and subject matter differ, so the contrast alone cannot identify a cause.

## Second environment

With the same data on [Ubuntu](https://github.com/RahmatullohToirov/uzbek-english-scholarship-retrieval/actions/runs/51595007224), E5 gained +0.257 [0.203, 0.312] over Uzbek summaries and +0.109 [0.048, 0.174] over English summaries after conversion. Both gains had the same sign as the Mac run. The [platform comparison](README.md) uses the same questions and adds no new independent observations.

## Limitations

The converter reproduces 87 of the 96 Latin questions exactly. In those cases deterministic score recovery follows directly from identical input. It maps ц to s, so Швеция becomes Shvesiya while the pilot uses Shvetsiya. The experiment measures sensitivity to controlled spellings. It cannot establish how well this converter would work on independently collected student requests.

The intervals are exploratory and unadjusted for multiple comparisons. The sample excludes mixed-script questions, informal spelling and Cyrillic documents. A follow-up should collect natural questions and evaluate unseen programs.

For background on Uzbek transliteration as a separate prediction task, see [Uzbek Cyrillic-Latin-Cyrillic Machine Transliteration](https://arxiv.org/abs/2101.05162).

## Reproduce

```bash
python3 -m benchmark.scripts --replay experiments/scripts/e5.tsv --output reproduced/scripts
diff -ru experiments/scripts reproduced/scripts
python3 -m benchmark.growth
```

After [setting up E5](../README.md#run-the-neural-model), recompute all conditions in one environment with `python -m benchmark.scripts --e5 --output fresh/scripts`.
