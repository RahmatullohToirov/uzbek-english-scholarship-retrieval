# Contributing a retriever or a bilingual review

The pilot has two open questions. Does retrieval quality hold up for questions written independently of the summaries? Do bilingual readers agree that each summary answers the same question in both languages? Contributions that help answer either are especially useful.

## Evaluate your own retriever

Export one condition at a time. Use a new output folder for each run.

```bash
python3 -m benchmark.exchange export reproduced/uz-en --query uz --corpus en
```

The [BEIR file layout](https://github.com/beir-cellar/beir/wiki/Load-your-custom-dataset) is used for `corpus.jsonl`, `queries.jsonl` and `qrels/test.tsv`. The split name follows the file convention. All judgments remain public. The manifest `condition.json` records the input variant, corpus language and dataset digest. The title field is deliberately empty.

| Argument | Choices |
|---|---|
| `--query` | `en`, `uz` (original Latin), `uz-Cyrl`, `uz-converted` |
| `--corpus` | `en`, `uz` (Latin), `en+uz` or `uz+en` (joined with one newline) |

The [bilingual experiment](experiments/bilingual.md) uses the same query and program IDs in both orders. To evaluate score averaging or rank fusion, combine the two complete score mappings before passing them to the scorer. Document the two conditions and method alongside the result.

Supply a JSON dictionary mapping each question ID to a mapping of document IDs to scores. Higher scores rank first. Here is a complete runnable example using word set overlap. Replace the scoring expression with your model.

```python
import json
from pathlib import Path
from benchmark.retrieval import words

root = Path("reproduced/uz-en")

def read(name):
    rows = (root / name).read_text(encoding="utf-8").splitlines()
    return {r["_id"]: set(words(r["text"])) for r in map(json.loads, rows)}

queries, docs = read("queries.jsonl"), read("corpus.jsonl")
scores = {
    qid: {did: len(query & doc) for did, doc in docs.items()}
    for qid, query in queries.items()
}
(root / "scores.json").write_text(json.dumps(scores), encoding="utf-8")
```

```bash
python3 -m benchmark.exchange score reproduced/uz-en reproduced/uz-en/scores.json
```

The scorer requires all 96 × 72 finite scores, including zeros. It rejects missing, duplicate or extra keys. This preserves ties and avoids treating omitted candidates as calibrated negatives. The scorer checks the condition manifest against the local dataset. It cannot verify which inputs a third-party model actually used.

For a comparison, report the exact revision, inference settings, query and corpus languages, preprocessing, any training or tuning exposure, and at least one failure case. Use only the selected query text and passage fields as model inputs. For a translation-based system, document the translation model and use only the selected query as its input.

## Independent bilingual review

**Status** — No independent review results are included. The following procedure generates empty forms. Test fixtures are synthetic and excluded from research results.

A coordinator can prepare two shuffled packets for the same small batch. The example contains four questions and 72 candidates each. For a shorter session, start with one question. Omit `--ids` to include all 6,912 question–program pairs.

```bash
python3 -m benchmark.review make .reviews/pilot2-a.html --ids q25 q33 q39 q81 --seed 17
python3 -m benchmark.review make .reviews/pilot2-b.html --ids q25 q33 q39 q81 --seed 53
```

1. Give one file to each independent reader fluent in English and both Uzbek scripts. The HTML opens offline. It contains paired text and opaque row IDs. It omits the program display names, source links, pilot labels, rationales and retrieval rankings. Some program details remain identifiable in the summaries.
2. Each reader judges the packet independently before consulting the explorer or labels. Use **Yes** for explicit support of all key conditions, **No** for a missing or contradicted condition and **Unsure** for ambiguity or disagreement between translations. The task concerns the supplied evidence, regardless of facts outside the summaries.
3. Download the answers before closing. Partial files can be loaded back into the same packet. Keep completed files local. Rename them to `a.json` and `b.json` in the ignored `.reviews/` folder.
4. Compare the files. The two readers must cover the same questions, including every candidate. The software cannot establish that two files came from independent people.

```bash
python3 -m benchmark.review compare .reviews/a.json .reviews/b.json
```

The report separates unsure items, shows the four binary counts, and computes exact agreement and [Cohen’s κ](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.cohen_kappa_score.html) on pairs where both readers chose Yes or No. Undefined values appear as `null`. Most candidates are negatives, so inspect the positive counts and disagreements alongside agreement rates.

The adjudication queue includes disagreements, uncertain pairs and joint decisions that differ from the pilot. Revisit those cases with a third reader and document the textual evidence before changing any labels. Keep the original revision and report the number reviewed, uncertainty exclusions and changes. The tool never overwrites the dataset.

## Corrections and checks

For a translation or factual correction, provide the affected IDs, both language versions and the evidence supporting the change. Preserve the baseline revision for historical replays. Regenerate all three reference score matrices together when source text or labels change. See the [reproduction instructions](README.md#run-the-neural-model).

```bash
python3 -m unittest discover -s tests -v
mkdir -p reproduced
python3 -m benchmark.demo --output reproduced/demo-data.js
cmp docs/demo-data.js reproduced/demo-data.js
```

For optional UI checks, install the test dependencies in a virtual environment.

```bash
python -m pip install -r requirements-dev.txt
python -m playwright install chromium --only-shell
python tests/browser_demo.py
ruff check benchmark tests
ruff format --check benchmark tests
```
