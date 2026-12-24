# Does Uzbek query script change the ranking?

A student might type **Оксфордда** while a scholarship summary contains **Oksfordda** or **Oxford**. If the documents and intent stay fixed, how much of the retrieval result depends on script?

## Protocol

1. Start with the 32 original Uzbek questions. Use one [Cyrillic rendering](../data/uz-cyrl.tsv) per intent. These are AI-authored paired variants, awaiting independent review.
2. Convert each Cyrillic string to Latin with a [small deterministic converter](../benchmark/orthography.py). The converter receives only the input string. It has no access to the original wording, candidate documents or labels.
3. Rank the same 24 summaries for each of the three inputs. Repeat with English summaries and Latin-script Uzbek summaries. The same E5 model, lexical indexes, retrieval settings and relevance IDs apply within each comparison.
4. Measure nDCG@10 per question. Resample paired differences over the original 32 intent IDs with replacement, holding the corpus fixed. Report the mean and a 95% percentile bootstrap interval using 5,000 draws and seed 42.

There are 576 rankings (32 intents × 3 query forms × 2 document languages × 3 retrievers). Only 32 distinct information needs contribute evidence.

## What changed?

| E5 comparison | Uzbek documents | English documents |
|---|---:|---:|
| Cyrillic minus original Latin | −0.182 [−0.259, −0.109] | +0.015 [−0.072, +0.104] |
| Converted minus Cyrillic | +0.178 [+0.107, +0.254] | −0.007 [−0.099, +0.078] |

For Uzbek documents, E5 lost ranking quality on Cyrillic input and regained most of it after conversion. For English documents, both intervals include zero. These data cannot distinguish a small script advantage in that direction. Deltas use unrounded per-intent scores.

The lexical baselines had no matching features for any raw Cyrillic query. Their shared score of 0.200 is the average expected nDCG@10 under a uniform random ordering of all 24 programs. The same rule for [ties](../benchmark/metrics.py) applies in every condition.

**A failure worth checking.** In q02, E5 selected the relevant Clarendon award for Latin Uzbek over Uzbek summaries. Switching only the script moved the undergraduate Reach Oxford award ahead of it. Compare the degree and study-mode constraints in the [question](../data/intents.tsv) with the [two documents](../data/corpus.tsv).

## Second environment

A [separate Ubuntu run](https://github.com/RahmatullohToirov/uzbek-english-scholarship-retrieval/actions/runs/51589865526) used the same questions and model. Against Uzbek documents, E5 scored 0.859 for original Latin, 0.649 for Cyrillic and 0.855 for converted input. The gain from conversion was +0.206 [0.135, 0.281]. Against English documents the paired interval again included zero. This run checks sensitivity to the execution environment. It adds no new questions.

Replay the [Ubuntu scores](scripts-ubuntu.tsv) from the repository root with `python3 -m benchmark.scripts --replay experiments/scripts-ubuntu.tsv`.

## Limits of the intervention

This conversion baseline maps Cyrillic letters and a few context-sensitive patterns, including word-initial е. It maps ц to s, so Швеция becomes Shvesiya while the paired Latin string uses Shvetsiya. The converted wording matches the original exactly in 25 of 32 cases. Recovery on those 25 is expected with a deterministic scorer. The experiment measures sensitivity to these spellings. It cannot establish how a production transliterator will perform on independently collected requests.

The comparison is exploratory. The intervals do not adjust for multiple comparisons. Queries were created from the same sources as the corpus, and the sample excludes mixed-script input, informal spelling and Cyrillic documents. A follow-up should collect naturally written questions in both scripts and evaluate on unseen programs.

For background on Uzbek transliteration as a separate prediction task, see [Uzbek Cyrillic-Latin-Cyrillic Machine Transliteration](https://arxiv.org/abs/2101.05162). This experiment uses a rule baseline and measures downstream retrieval.

## Reproduce

```bash
python3 -m benchmark.scripts --replay experiments/scripts/e5.tsv --output reproduced/scripts
diff -ru experiments/scripts reproduced/scripts
```

After [setting up E5](../README.md#run-the-neural-model), recompute all three conditions in one environment.

```bash
python -m benchmark.scripts --e5 --output fresh/scripts
```

[Full results](scripts/summary.md) · [Per-intent results](scripts/per-query.tsv) · [Neural scores](scripts/e5.tsv)
