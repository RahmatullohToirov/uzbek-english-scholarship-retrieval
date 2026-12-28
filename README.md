# Uzbek–English Scholarship Retrieval Benchmark

[![Benchmark](https://github.com/RahmatullohToirov/uzbek-english-scholarship-retrieval/actions/workflows/benchmark.yml/badge.svg)](https://github.com/RahmatullohToirov/uzbek-english-scholarship-retrieval/actions/workflows/benchmark.yml)
[**Search the scholarships**](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/#search) · [Explore rankings](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/) · [Browse sources](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/#sources) · [Oʻzbekcha](README.uz.md) · [Downloads](https://github.com/RahmatullohToirov/uzbek-english-scholarship-retrieval/releases/latest) · [Dataset card](data/README.md) · [Full results](results/summary.md) · [Per-query scores](results/per-query.tsv)

**Can a student ask in Uzbek and find the right scholarship in English?** Across 96 search intents and 72 programs, the best method depended on the language of the documents. For Uzbek questions over English summaries, multilingual E5 scored **0.763** against **0.357** for character trigram BM25 on nDCG@10. When the summaries were also in Uzbek, trigram BM25 put a relevant program first more often. [Compare the four language directions](#results).

A search for part-time graduate funding at Oxford illustrates the problem. In the Uzbek → English run, E5 ranked Oxford–Pershing Square first and the relevant Clarendon award third. Only the latter summary explicitly supports part-time entry without extra paperwork. [Inspect the ranking](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/#explore/q02/uz/en/0) or [compare the same question in Cyrillic](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/#explore/q02/uz-Cyrl/en/0).

[![The Oxford example with the relevant Clarendon award in third place. The English translation appears below the Uzbek question.](docs/preview.png)](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/#explore/q02/uz/en/0)

[**Try your own question**](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/#search) in English, Uzbek Latin or Uzbek Cyrillic. The browser searches the [bilingual corpus](data/corpus.tsv) locally using BM25. For an example, try *Оксфордда қисман бандлик асосида магистратура* and switch off Cyrillic conversion to see why matching fails.

**Pilot scope.** The questions, summaries and relevance labels still need independent bilingual review. Use the [official sources](data/corpus.tsv) for application decisions.

[Search in three writing forms with Scholarship Atlas](https://huggingface.co/spaces/RahmatullohToirov/scholarship-atlas) or [load the evaluation data](https://huggingface.co/datasets/RahmatullohToirov/uzbek-english-scholarship-retrieval). The [Uzbek Apostrophe Restorer](https://huggingface.co/RahmatullohToirov/uzbek-apostrophe-restorer) extends the spelling experiment to missing marks. Its separate Belebele study uses a different set of questions and passages.

## Can a search follow one changed requirement?

[Compare 20 bilingual pairs](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/#study/q02/uz/uz/0) below the script chart. In each pair, the wording stays fixed except for one requirement, such as part-time study versus a second degree. Each question should favor a different scholarship.

With Uzbek questions and English summaries, E5 ranked both intended programs above their paired alternatives in **17 of 20 pairs**. Only **14 pairs** also placed both programs first across all 72 summaries. Trigram BM25 scored 4 and 0 respectively. The [40 new bilingual questions](experiments/contrasts/questions.tsv) form a separate diagnostic set. [See the scoring rules](experiments/contrasts.md) and [all 12 comparisons](experiments/contrasts/summary.md).

## Results

![Grouped bar chart showing mean nDCG at 10 for three systems in four language directions](results/ndcg.svg)

The chart compares word BM25, character trigram BM25 and multilingual E5. **nDCG@10** gives more credit when relevant programs appear near the top of the first ten results. A score of 1 means those results are in an ideal order under the pilot judgments.

For a student who reads only the first result, the top rank matters most. With Uzbek questions and Uzbek summaries, trigram BM25 ranked a relevant program first for **89 of 96** questions. E5 did so for **71 of 96**.

**How much harder did search get?** On 30 original questions with unchanged labels, growing the candidate pool from 24 to 72 reduced Uzbek → English E5 nDCG@10 from **0.824 to 0.718**. The [matched comparison](experiments/growth.md) isolates the larger pool from the new question mix.

**Can document IDs change the score?** For Uzbek questions over English summaries, word BM25 scored **0.109** nDCG@10 with ascending IDs and **0.135** with descending IDs as the tiebreaker. Averaging across all tie orders gives **0.126**. [See the tie analysis](experiments/ties.md) and [compare two TorchMetrics revisions](experiments/torchmetrics.md).

## What if the directory has both translations?

For the [online study question](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/#explore/q06/uz/en+uz/0), E5 ranks ETH Zurich first when each program's English summary comes first. Reverse the same two texts and Edinburgh takes the lead. Its scholarship explicitly supports a laptop and internet access.

![Change in the first E5 result after reversing the two languages in every passage](experiments/bilingual/order.svg)

For **16 of 96 Uzbek Latin questions**, reversing the summaries changed E5’s first result. Six of those changes affected whether the first program was relevant. [A second CPU run](experiments/stability.md) reproduced 15 of the 16 reversals and found another five. Averaging the scores from both orders gave **0.865 nDCG@10**, compared with **0.826** using only Uzbek summaries. These methods use different amounts of document text. [Compare the methods](experiments/bilingual.md) or [inspect every result](experiments/bilingual/summary.md).

## What if the student types in Cyrillic?

[Explore the script comparison](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/#study/q02/uz/uz/0) across 96 matched questions with fixed documents and labels. The last column applies simple conversion rules to the Cyrillic string, without access to the original Latin question.

| E5 small int8 · nDCG@10 | Latin | Cyrillic | Converted to Latin |
|---|---:|---:|---:|
| Uzbek documents | 0.826 | 0.583 | 0.825 |
| English documents | 0.763 | 0.646 | 0.764 |

For Uzbek documents, conversion increased mean nDCG@10 by **0.241** (95% paired bootstrap interval 0.187 to 0.299). For English documents, the increase was **0.118** (0.053 to 0.183). [Read the experiment](experiments/orthography.md) or inspect the [paired results](experiments/scripts/summary.md).

## Use the benchmark

- **Explore the errors** in the [interactive demo](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/). Switch retrievers, inspect tied ranks and open either language version of a source summary. The explorer uses saved rankings for these 96 intents. The separate search tab computes BM25 on demand. Both run offline from `docs/index.html`.
- **Evaluate your model** using [BEIR-format export and the score importer](CONTRIBUTING.md#evaluate-your-own-retriever). The same tie-aware metrics apply to every run.
- **Review the labels** with [offline bilingual review packets](CONTRIBUTING.md#independent-bilingual-review) that hide existing judgments and compare two reviewers’ decisions.

The [latest downloads](https://github.com/RahmatullohToirov/uzbek-english-scholarship-retrieval/releases/latest) include an offline explorer, a CSV catalog with official sources and BEIR files. To build them from a clean Git checkout, run `python3 -m benchmark.package reproduced/bundle` with a new output directory. Open `index.html` after extracting the offline explorer.

## Reproduce the comparison

The lexical experiments and E5 score replay require only the Python standard library. Run these commands from the repository root with Python 3.11 or later.

```bash
git clone https://github.com/RahmatullohToirov/uzbek-english-scholarship-retrieval.git
cd uzbek-english-scholarship-retrieval
python3 -m benchmark evaluate --replay results/e5.tsv --output reproduced
python3 -m benchmark.scripts --replay experiments/scripts/e5.tsv --output reproduced/scripts
python3 -m benchmark.bilingual --replay experiments/bilingual/e5.tsv --output reproduced/bilingual
python3 -m benchmark.stability
python3 -m benchmark.ties
python3 -m benchmark.contrasts
python3 -m benchmark.growth
python3 -m unittest discover -s tests -v
```

Replay computes both BM25 variants from scratch and evaluates the saved E5 cosine scores. It checks the dataset digest, model revision, score ranges and query coverage. Omit `--replay results/e5.tsv` to run just the two lexical systems.

Search one or both summaries with the local trigram index. For any retriever, `--corpus` accepts a single language, either joined order (`en+uz`, `uz+en`), rank fusion (`rrf`) or the average score across joined orders (`mean`).

```bash
python3 -m benchmark search --corpus uz "Shvetsiyada magistratura kontraktini qaysi grant qoplaydi?"
python3 -m benchmark search --corpus en+uz --latinize "Оксфордда магистратурага алоҳида аризасиз стипендия олиш мумкинми?"
```

## Run the neural model

Use Python 3.11 for the pinned inference environment. The download command verifies the SHA-256 checksums of the tokenizer and quantized ONNX model (about 135 MB total). All inference runs locally on CPU.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --only-binary=:all: -r requirements-e5.txt
python -m benchmark.model_files
python -m benchmark evaluate --e5 --output fresh
python -m benchmark.scripts --e5 --output fresh/scripts
python -m benchmark.bilingual --e5 --output fresh/bilingual
python -m benchmark search --system e5 --corpus en "Yaponiyada tadqiqot uchun elchixona meni tavsiya qilishi mumkinmi?"
```

The reference scores were computed with Python 3.11 on Apple silicon. The [original 24-program pilot](https://github.com/RahmatullohToirov/uzbek-english-scholarship-retrieval/releases/tag/v0.1.0-pilot.1) is preserved separately. In the [expanded cross-platform check](experiments/README.md), the two runs agreed on the first result for 366 of 384 base searches. Keep fresh outputs separate when comparing environments. To update the reference snapshots together, use the same commands with `--output results`, `--output experiments/scripts` and `--output experiments/bilingual`, then run `python -m benchmark.growth > experiments/growth.md` and `python -m benchmark.demo` to rebuild the explorer data.

## Experimental design

```mermaid
flowchart LR
    Q[96 paired questions] --> L[Select query and corpus languages]
    D[72 paired summaries] --> L
    L --> W[Word BM25]
    L --> C[Trigram BM25]
    L --> E[Multilingual E5]
    W --> R[Rank all 72 programs]
    C --> R
    E --> R
    R --> S[Score per intent]
    J[Binary relevance judgments] --> S
    S --> A[Macro averages and paired intervals]
```

Each single-language document condition has 96 rankings per system. The [bilingual study](experiments/bilingual.md) also tests joining the texts, rank fusion and averaging scores across orders. Every system sees just the selected question and document bodies. 72 questions have one relevant program and 24 have two to four. No model was fine-tuned on these questions.

- **BM25** uses *k₁* = 1.2 and *b* = 0.75, unique query terms, and positive smoothed inverse document frequencies. Text is NFC-normalized and case-folded. Uzbek apostrophe variants are mapped to a common character. The trigram variant pads each word with boundary markers before splitting it into three-character windows.
- **E5** follows the [multilingual E5 small model card](https://huggingface.co/intfloat/multilingual-e5-small) with `query: ` and `passage: ` prefixes, mean pooling and unit-length normalization. It scores by cosine similarity using a [fixed ONNX conversion](https://huggingface.co/Xenova/multilingual-e5-small/tree/761b726dd34fb83930e26aab4e9ac3899aa1fa78). Each sequence runs without padding, with a 512-token limit.
- **Metrics** measure first-result accuracy (Hit@1), reciprocal rank of the first relevant result through rank 10 (MRR@10), fraction of relevant documents in the first five (Recall@5), and discounted binary gain through rank 10 normalized by the ideal ranking (nDCG@10).
- **Ties** receive the expected score over all orders of the tied items. This matters when a cross-language query shares no tokens with the corpus. With one relevant document and a 72-way tie, expected Hit@1 is 1/72 regardless of row order.
- **Uncertainty** is summarized with 5,000 paired bootstrap samples of the 96 intents for each direction. [Full results](results/summary.md) include the E5 minus trigram BM25 differences and intervals.

[GitHub Actions](.github/workflows/benchmark.yml) runs the tests, regenerates the reports and checks them against the committed files. A manual workflow run also downloads the model, performs fresh CPU inference and saves the reports as artifacts.

## Limitations and next experiments

Short, parallel summaries and questions written from the same sources may inflate lexical overlap. The open pilot has no hidden evaluation set. A useful next experiment would collect questions independently from Uzbek speakers, have two bilingual reviewers judge each candidate, and test the script findings on unseen programs. See the [annotation notes](data/README.md) for correction guidelines.

## License and citation

The [MIT license](LICENSE) covers the original project files. Model weights and provider websites have their own terms. Cite the software using [CITATION.cff](CITATION.cff) and record the Git revision used for evaluation.
