# Experiments

## Pilot 2 · 72 programs

- [Base retrieval results](../results/summary.md) cover the four English and Uzbek directions.
- [Script study](orthography.md) compares Latin, Cyrillic and automatic conversion.
- [Corpus growth](growth.md) separates the larger candidate pool from the new question mix.

## Pilot 1 · 24 programs

The following results and Ubuntu files belong to the [original release](https://github.com/RahmatullohToirov/uzbek-english-scholarship-retrieval/tree/v0.1.0-pilot.1). Use that revision to reproduce the historical comparison. The expanded corpus has different inputs and digests.

Two runs of the quantized model agreed on the first result for **123 of 128** query and language combinations. Both used the same data, model files, Python 3.11 and pinned inference dependencies at [34f5def](https://github.com/RahmatullohToirov/uzbek-english-scholarship-retrieval/commit/34f5def99c3f0ee8dd8847c42d6932c4c3b4715f). The first ran locally on macOS with Apple silicon. The second used the [GitHub-hosted Ubuntu runner](https://github.com/RahmatullohToirov/uzbek-english-scholarship-retrieval/actions/runs/51587986472/job/159446038828).

| Query → document | Mac nDCG@10 | Ubuntu nDCG@10 | First result changed |
|---|---:|---:|---:|
| English → English | 0.942 | 0.941 | 0/32 |
| Uzbek → Uzbek | 0.860 | 0.859 | 1/32 |
| English → Uzbek | 0.836 | 0.863 | 4/32 |
| Uzbek → English | 0.809 | 0.809 | 0/32 |

The largest difference appeared for English questions over Uzbek summaries. On q18 the NL Scholarship led Erasmus Mundus by 0.00316 on the Mac. On Ubuntu, Erasmus Mundus led by 0.00186. This reversal moved the relevant program to the top.

| Direction | [Intent](../data/intents.tsv) | Mac first | Ubuntu first | Effect on Hit@1 |
|---|---|---|---|---|
| uz → uz | q32 | mext | pearson | Both relevant |
| en → uz | q18 | nl | erasmus | 0 → 1 |
| en → uz | q27 | nl | rackham | Neither relevant |
| en → uz | q28 | nl | erasmus | 0 → 1 |
| en → uz | q31 | australia | boutmy | Neither relevant |

The lexical metrics matched at report precision. E5 remained the strongest cross-language retriever. Two observations cannot isolate the cause of the numerical differences or estimate how often they occur in other environments.

## Verify the comparison

From a checkout of `v0.1.0-pilot.1`, replay the [Mac](https://github.com/RahmatullohToirov/uzbek-english-scholarship-retrieval/blob/v0.1.0-pilot.1/results/e5.tsv) and [Ubuntu](e5-ubuntu.tsv) score matrices. No model download is needed.

```bash
python3 -m benchmark evaluate --replay results/e5.tsv
python3 -m benchmark evaluate --replay experiments/e5-ubuntu.tsv
```

Print the IDs where the first result changed.

```python
from pathlib import Path
from benchmark.data import load
from benchmark.experiment import load_e5
from benchmark.metrics import score_groups

data = load()
mac = load_e5(Path("results/e5.tsv"), data)
ubuntu = load_e5(Path("experiments/e5-ubuntu.tsv"), data)
for key in mac:
    first = score_groups(mac[key])[0]
    second = score_groups(ubuntu[key])[0]
    if first != second:
        print(*key, first, second)
```

These files belong to this pilot revision. If the corpus or judgments change, use the original data revision for replays or rerun inference in both environments.
