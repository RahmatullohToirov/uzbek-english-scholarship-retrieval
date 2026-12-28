# Experiments · Pilot 2

- [Retrieval results](../results/summary.md) compare word BM25, trigram BM25 and E5 on 96 intent IDs.
- [Score ties](ties.md) measures how document order affects the metrics and [compares TorchMetrics revisions](torchmetrics.md) against all 1,152 rankings.
- [Bilingual indexing](bilingual.md) compares joined summaries, first-result changes, rank fusion and score averaging.
- [Order sensitivity across machines](stability.md) identifies which E5 reversals recur on both CPUs.
- [Script study](orthography.md) compares Latin, Cyrillic and automatic conversion.
- [Corpus growth](growth.md) measures the impact of adding programs while holding the questions fixed.
- [Pilot 1 archive](https://github.com/RahmatullohToirov/uzbek-english-scholarship-retrieval/tree/v0.1.0-pilot.1/experiments) preserves the 24-program results and their original scores.

## E5 across two environments

The reference run used an Apple silicon Mac. The [second run](https://github.com/RahmatullohToirov/uzbek-english-scholarship-retrieval/actions/runs/51595007224/job/159469463722) used a GitHub-hosted Ubuntu runner. Both evaluated [the same revision](https://github.com/RahmatullohToirov/uzbek-english-scholarship-retrieval/commit/54cf677c001b23d9506a0a12d900590863a91dab) with the same pinned E5 model, CPU execution provider, Python 3.11 and inference dependencies.

The two runs returned the same first result for **366 of 384** searches across the four base directions. The table shows mean nDCG@10 and the number of different top results among 96 intents per direction.

| Query → document | Mac | Ubuntu | Different first results |
|---|---:|---:|---:|
| English → English | 0.931 | 0.930 | 1 |
| Uzbek Latin → Uzbek Latin | 0.826 | 0.823 | 5 |
| English → Uzbek Latin | 0.744 | 0.754 | 9 |
| Uzbek Latin → English | 0.763 | 0.757 | 3 |
| Uzbek Cyrillic → Uzbek Latin | 0.583 | 0.564 | 19 |
| Converted → Uzbek Latin | 0.825 | 0.822 | 6 |
| Uzbek Cyrillic → English | 0.646 | 0.649 | 6 |
| Converted → English | 0.764 | 0.758 | 3 |

The additional four directions use the same 96 questions with different representations. The largest disagreement occurred for raw Cyrillic over Latin-script Uzbek summaries. Neither environment changes the conclusion that conversion helped on this dataset. Two runs cannot isolate the cause of numerical differences.

## Replay

Run the following from the repository root. Both platforms' scores are included, so replay needs no downloads.

```bash
python3 -m benchmark evaluate --replay results/e5.tsv
python3 -m benchmark evaluate --replay experiments/e5-ubuntu.tsv
python3 -m benchmark.scripts --replay experiments/scripts/e5.tsv
python3 -m benchmark.scripts --replay experiments/scripts-ubuntu.tsv
```

To inspect different top results for the four base directions, run this in Python. For script variants use `script_data(load())` from `benchmark.orthography` and the corresponding two script files.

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

All snapshots carry dataset and model identifiers. When the inputs change, regenerate on both platforms before comparing them.
