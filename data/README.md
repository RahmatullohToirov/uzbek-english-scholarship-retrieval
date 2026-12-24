# Dataset card · pilot

**Task** — Given a scholarship question, rank a fixed collection of program summaries in the requested language. Relevance means the summary contains evidence for the question. Eligibility, award amounts and application deadlines are outside this task.

| File | Unit | Fields |
|---|---|---|
| [corpus.tsv](corpus.tsv) | 24 programs | Stable `id`, display `name`, parallel `en` and `uz` bodies, official `source` URL |
| [intents.tsv](intents.tsv) | 32 information needs | Stable `id`, paired `en` and `uz` questions, comma-separated `relevant` IDs and a short English `rationale` |
| [uz-cyrl.tsv](uz-cyrl.tsv) | 32 controlled variants | Matching intent `id` and Uzbek Cyrillic `uz-Cyrl` question |

All three files are UTF-8 TSV with a header. Search only the body in the chosen language. Names, URLs, IDs, rationales, other-language text and labels are withheld from scoring. Public metadata may be used for display. All four directions use the same program IDs and relevance sets.

## How the pilot was built

The pilot uses public scholarship descriptions consulted on 24 December 2026. Each record links to its own source. The two summaries are original short paraphrases of selected details. They omit many requirements, and providers may revise their pages. Check the linked provider before acting on any funding information.

An AI assistant drafted the summaries, paired queries, labels and rationales from those sources. The questions are synthetic. No student logs, applications or private records were used. There has been no independent bilingual review. The programs are a convenience sample, weighted toward international graduate study. A few undergraduate awards serve as plausible distractors.

- **q01–q24** each ask about a combination of features associated with a single record. Every document has a targeted question.
- **q25–q32** each have two intended matches. Both are relevant. Returning either one first earns a Hit@1, while retrieving only one in the first five earns 0.5 Recall@5.
- An unlisted document gets zero gain. That is a closed-corpus labeling decision. A provider could satisfy the request in the real world even if the summary omits the supporting evidence.

For example, q25 asks for Oxford postgraduate fee support. [Clarendon](https://www.ox.ac.uk/admissions/graduate/fees-and-funding/funding/clarendon/applicants) and [Rhodes](https://www.rhodeshouse.ox.ac.uk/scholarships/the-rhodes-scholarship/) are labeled relevant. [Reach Oxford](https://www.ox.ac.uk/admissions/undergraduate/fees-and-funding/oxford-bursaries-and-scholarships/reach-oxford) shares the location and funding language but targets undergraduate study.

## Interpreting the scores

This is a single open evaluation set. The 64 base strings and 32 Cyrillic variants express 32 paired intents. There is no training split or hidden test set. Avoid tuning on these judgments and reporting the result as independent evaluation. The close relationship between questions and summaries may favor surface matches. Uzbek documents use Latin script. The [script study](../experiments/orthography.md) varies query script only. Shared institution names, transliterations and differences in morphology can affect comparisons.

The per-intent bootstrap conditions on this particular corpus. It cannot address source selection, translation bias or annotation uncertainty.

## Corrections and extensions

For a factual correction, cite the official program page and update both language fields. For a label correction, explain which phrase in the summary supports the change. Keep existing IDs stable. When data changes, regenerate all reports with fresh inference. The score file includes a digest of both TSV inputs to prevent accidental comparison with outdated labels.

Original project files are distributed under the [MIT license](../LICENSE). Provider pages, program names and third-party model files retain their respective terms.
