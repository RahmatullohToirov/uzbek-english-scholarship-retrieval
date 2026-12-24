# Can a retriever follow a changed requirement?

[Inspect pairs below the script comparison](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/#study/q02/uz/uz/0) · [All results](contrasts/summary.md) · [Expanded bilingual questions](contrasts/questions.tsv)

A student asks about an Oxford grant with automatic consideration for part-time study. Another asks about a master's followed by an MBA. The questions share a frame and differ in one requirement. The intended answers are [Clarendon](https://www.ox.ac.uk/admissions/graduate/fees-and-funding/funding/clarendon/applicants) and [Oxford–Pershing Square](https://www.sbs.ox.ac.uk/oxford-experience/scholarships-and-funding/oxford-pershing-square-graduate-scholarships).

## Design

The [20 frames](../data/contrasts.tsv) use 40 distinct program summaries from the frozen [72-program collection](../data/corpus.tsv). Each frame has two substitutions in each language, generating 40 intents and 80 strings. The target for the first substitution becomes the alternative for the second. The [source catalog](../data/sources.tsv) identifies the publisher and original check date. Questions refer to details stated in the stored summaries. Program eligibility can change.

Every query scores all 72 summaries in each language. Only the question and summary bodies enter the retriever. The test uses the pilot's two BM25 baselines and pinned E5 encoder. The [decision table](contrasts/rankings.tsv) records the signed difference between target and alternative scores, the direction before rounding and all tied top documents. Compare margins within a retriever only.

- **Both beat alternative** requires a strictly positive margin for each of the two questions. A system that always prefers the same candidate fails.
- **Both first overall** requires both targets to rank first in the entire collection, with no ties. Other programs may also match part of a question. This measures recovery of a designated target rather than exhaustive relevance.
- **Pairs with ties** counts any pair where at least one target ties its specified alternative. This separates missing lexical evidence from an incorrect strict preference.

## Example of a missed result

For Uzbek queries over English summaries, E5 reversed the two candidates correctly in 17 pairs and put both first overall in 14. For `c03b`, Cambridge Trust beat Gates Cambridge, but the Abay scholarship scored higher than either. Trigram BM25 passed four pair comparisons and no full-directory pairs. Word BM25 tied the two candidates on at least one question in 18 pairs.

This is an exploratory, AI-assisted stress test. The authors selected contrasts with access to the summaries. Shared words, translations and near-paraphrases can make same-language matching easier. The 20 pairs share one directory. They do not represent a random sample of student searches. Independent bilingual review remains outstanding. Keep results separate from the 96 pilot intents and their tie-aware retrieval metrics.

## Reproduce

```bash
python3 -m benchmark.contrasts
diff -ru --exclude=e5.tsv experiments/contrasts reproduced/contrasts
cmp docs/contrasts.js reproduced/contrasts/contrasts.js
```

To recompute all 11,520 cosine scores, follow the [E5 installation instructions](../README.md) and run `python3 -m benchmark.contrasts --e5 --output fresh/contrasts` in a new directory. Small platform differences can matter for close scores. The [saved matrix](contrasts/e5.tsv) carries a digest of the corpus and frames and the encoder revision.
