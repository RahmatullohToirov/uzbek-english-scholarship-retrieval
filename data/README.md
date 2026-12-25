# Dataset card · Pilot 2

**Task** — Rank scholarship summaries for an English or Uzbek question. A positive label means that the supplied summary supports the key conditions in the question. The benchmark does not determine whether a student qualifies for funding.

[Browse all sources](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/#sources) · [First pilot](https://github.com/RahmatullohToirov/uzbek-english-scholarship-retrieval/releases/tag/v0.1.0-pilot.1) · [Compare editions](../experiments/growth.md)

| UTF-8 TSV | Records | Contents |
|---|---:|---|
| [corpus.tsv](corpus.tsv) | 72 | Program ID, display name, parallel English and Uzbek summaries, official source URL |
| [sources.tsv](sources.tsv) | 72 | Same program ID, study destination, source publisher, date checked and first edition containing that record |
| [intents.tsv](intents.tsv) | 96 | Intent ID, English and Uzbek questions, all positive IDs and the label rationale |
| [uz-cyrl.tsv](uz-cyrl.tsv) | 96 | Same intent ID and paired Uzbek Cyrillic question |

Only the selected question and summary bodies enter the retrieval systems. Metadata, display names, URLs, rationales, other-language versions and answers are excluded. A university may still appear by name in the text. Destination is a browsing aid. Regional and multi-country programs have broader destination labels.

## Selection and source use

The pilot uses public government, funding agency and university pages consulted on 24 December 2026. Each record links to the provider or a participating institution. The date indicates when the source was consulted. It does not indicate that applications are open. Funding terms, award amounts and deadlines can change. Consult the linked provider for any application decision.

Pilot 2 adds 48 programs to the original 24. Selection prioritized Central Asian study routes, AI and engineering, geographic variety, and alternatives with similar wording but different conditions. This is a convenience sample. It includes graduate awards, a few foundation and undergraduate routes, short exchanges, scholarships for specific subject areas and broader funding schemes. A specific course and its wider funding family can both appear if the summaries answer different questions.

Examples include the [WIUT foundation award](https://www.wiut.uz/scholarship), [OSCE Academy in Bishkek](https://osce-academy.net/admission-2/apply-to-ma-in-economic-governance-and-development/), [MBZUAI graduate funding](https://mbzuai.ac.ae/admissions/fees-funding-and-scholarships) and [AIMS AI for Science](https://ai.aims.ac.za/faq). The [EMAI record](https://www.upf.edu/web/emai/scholarships-fees/) specifies the 2027–29 cohort because its tuition waiver differs from the regular scholarship.

The dataset pairs short bilingual summaries with synthetic questions, Uzbek Cyrillic variants and provisional relevance judgments. It contains no student search logs or private applications. Independent bilingual review is pending. The [review toolkit](../CONTRIBUTING.md#independent-bilingual-review) hides model rankings and suggested answers from reviewers.

## Judgment rules

There are **126 positive pairs** among 6,912 possible intent–program pairs. Each language direction and script variant shares the same labels. An unlisted program receives zero gain. Missing evidence in a short summary does not rule out support in the real program.

- **q01–q24 and q33–q80** each target one program. Every program has a targeted query.
- **q25–q32 and q81–q96** are broader questions. Nineteen have two positives, four have three, and one has four.
- All 32 original questions and all 24 original document bodies are preserved. Two relevance sets expanded. **q25** now includes Pershing Square and Weidenfeld-Hoffmann alongside Clarendon and Rhodes for Oxford graduate fees. The undergraduate Reach award remains excluded. **q28** adds KAUST because the fellowship explicitly mentions visa costs.

Each of the 96 search intents has three versions, one in English, one in Uzbek Latin and one in Uzbek Cyrillic, for a total of 288 queries. The [script experiment](../experiments/orthography.md) also creates a deterministic Latin conversion of each Cyrillic query. These are repeated measurements of the same needs. The benchmark has no separate training or hidden test set.

## Corrections

For a factual correction, cite the program page and update both summaries. For a label correction, identify supporting text and review similar candidates across the corpus. Keep existing IDs stable. Recompute all reports when inputs change. Score files check digests of the retrieval inputs. Catalog metadata is validated separately.

Original project files use the [MIT license](../LICENSE). Provider websites, program names and third-party model files retain their respective terms.

## Requirement pairs

[contrasts.tsv](contrasts.tsv) contains 20 separate bilingual frames. Each has two replacement phrases and the corresponding program IDs. Replace `{}` in each language's frame with its first or second phrase. The [expanded questions](../experiments/contrasts/questions.tsv) use suffixes `a` and `b`. The two questions, both translations and all rankings for a frame belong together. These 40 new intents reuse the 72 summaries and are separate from pilot relevance judgments. Their targets identify textual evidence. They do not establish an applicant’s eligibility. See the [protocol and limitations](../experiments/contrasts.md).
