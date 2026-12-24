# Does the order of two languages change retrieval?

Imagine a scholarship directory that already has an English and an Uzbek description for every program. Can the index use both without translating the user's question or predicting which language to search?

[Explore a change in first place](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/#explore/q06/uz/en+uz/0) · [Results and intervals](bilingual/summary.md) · [Per-question metrics](bilingual/per-query.tsv)

![Changes in the first E5 result for each of the 96 intents in four query forms](bilingual/order.svg)

## Two questions with opposite outcomes

- **[Q06, online study](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/#explore/q06/uz/en+uz/0).** The student needs help buying a computer and getting online. With English first, E5 returned ETH Zurich, whose summary mentions expenses and mentoring. With Uzbek first, Edinburgh moved from second to first. Its summary explicitly mentions a laptop and internet access.
- **[Q71, funding at Cambridge](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/#explore/q71/uz/uz+en/0).** The student asks about research potential and a decision independent of financial need. With Uzbek first, E5 returned Gates Cambridge. With English first, the Cambridge Trust scholarship moved up from second. Its summary specifies both selection criteria.

The same query vector and the same two summary texts produced these reversals. Only the order inside each passage changed. The examples illustrate opposite outcomes selected after examining the results.

## Method

The four query forms share 96 intent IDs. Each run uses exactly one form. A program always occupies a single place among 72 candidates, even when both summaries are available. The bilingual conditions have access to more document text than the single-language controls. They answer a different question from [cross-language retrieval](../results/summary.md).

| View | Input per program | Combination |
|---|---|---|
| `en` or `uz` | One summary | Single-language control |
| `en+uz` or `uz+en` | Both summaries joined with one newline | One passage, one score |
| `rrf` | Two single-language passages | Sum of reciprocal rank votes |
| `mean` | Two joined passages, one in each order | Arithmetic mean of two scores before ranking |

**Joined passages.** BM25 counts words or boundary-padded character trigrams independently within words. The newline separates words. Reversing the summaries preserves term counts and lengths, giving an exact control for order effects. The E5 encoder processes the full joined passage with a single `passage: ` prefix. The longest joined input here has 122 tokens including special tokens, below the 512-token limit. The tokenizer did not truncate any joined passage.

**Rank fusion.** We use [reciprocal rank fusion (Cormack, Clarke and Buettcher, 2009)](https://cormack.uwaterloo.ca/cormack/cormacksigir09-rrf.pdf) with fixed constant 60 and both complete rankings. Each position *r* contributes 1 / (60 + *r*), starting at rank one. Our tie rule assigns each tied program the average vote across its possible positions. A completely tied list adds the same vote to every candidate. Differences in document ID order cannot decide a tie.

**Averaging both orders.** After observing that E5 was sensitive to order, we added this exploratory control. We average the two cosine scores for each program, then rank once. Swapping the two inputs leaves the result unchanged. This requires two passage representations per program. Both averaging and rank fusion reuse the question embedding.

## What changed?

- **First-place stability and relevance differ.** Moving Uzbek first changed the top E5 result for 30 of 96 raw Cyrillic queries. Only seven of those changes affected Hit@1. Five improved it and two reduced it. With Uzbek Latin, 16 changed and six affected Hit@1.
- **A second ranking can hurt.** For Uzbek Latin questions, trigram BM25 scored 0.957 nDCG@10 on Uzbek summaries and 0.357 on English summaries. Giving both rankings equal votes produced 0.683. Compared with Uzbek alone, 50 questions lost ground, 42 stayed level and four improved. Joining the texts instead gave 0.963.
- **The mean removes order dependence.** For Uzbek Latin, E5 averaged 0.865 nDCG@10 over the pilot when combining scores, compared with 0.826 for Uzbek alone. The mean paired difference was +0.039 with a 95% bootstrap interval of +0.006 to +0.074. Using Uzbek first alone scored 0.871. The averaged method makes no choice about which language comes first.

The full table includes unfavorable and ambiguous results. The comparisons share questions, have no multiplicity correction and use provisional labels. The intervals vary the question mix and hold the corpus fixed. They do not measure variation across providers, hardware or independent reviewers. Small changes in the [CPU environment](README.md) can also change rankings. The experiment describes this model and this pilot. It cannot identify a general language preference or separate the effects of model architecture and quantization.

## What replicated on Ubuntu?

The [Ubuntu inference job](https://github.com/RahmatullohToirov/uzbek-english-scholarship-retrieval/actions/runs/51598197266) ran the same [code and data](https://github.com/RahmatullohToirov/uzbek-english-scholarship-retrieval/commit/ac27583fb44525012b15716e4d5ac0c68e5bb0bd) as the Apple silicon reference. Each environment reproduced its earlier single-language scores. The [paired comparison](stability.md) lists the intent IDs for which the order effect appeared on only one machine.

With Uzbek Latin questions, **15 intents changed on both machines**. Q06 was one of them. Q71 changed on the Mac alone. On Ubuntu, Gates Cambridge ranked first in both orders. After averaging the two scores, the machines agreed on the first result for 94 of 96 questions. The difference from Uzbek alone was +0.039 on the Mac and +0.033 on Ubuntu.

## Reproduce or extend

The [saved E5 matrix](bilingual/e5.tsv) contains four passage views for every query form. Each row binds the model revision to a digest of the underlying pilot, script variants and actual indexed strings. The two combination methods are recomputed from these scores. The demo build checks every overlapping score against the earlier single-language runs.

```bash
python3 -m benchmark.bilingual --replay experiments/bilingual/e5.tsv --output reproduced/bilingual
diff -ru experiments/bilingual reproduced/bilingual
python3 -m benchmark.bilingual --replay experiments/bilingual-ubuntu.tsv --output reproduced/ubuntu
python3 -m benchmark.stability
python3 -m benchmark search --corpus en+uz --latinize "Оксфордда қисман бандлик асосида магистратура"
```

After [installing E5](../README.md#run-the-neural-model), run fresh inference and compare the two passages for the same question.

```bash
python -m benchmark.bilingual --e5 --output fresh/bilingual
python -m benchmark search --system e5 --corpus mean "Kembrijda moddiy ehtiyojga qaramasdan ilmiy salohiyatga qarab qaysi stipendiya beriladi?"
```

To test another encoder, [export](../CONTRIBUTING.md#evaluate-your-own-retriever) both `en+uz` and `uz+en` conditions. Retain every program and the original question IDs when comparing rankings.
