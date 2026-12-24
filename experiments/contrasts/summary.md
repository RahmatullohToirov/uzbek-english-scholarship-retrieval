# Can one changed requirement reverse the ranking?

[Protocol](../contrasts.md) · [40 bilingual questions](questions.tsv) · [Every ranking decision](rankings.tsv) · [E5 scores](e5.tsv)

Each count is out of 20 pairs. Both questions must rank the intended program above the alternative. A tie on either comparison prevents a win. The last column also requires both targets to rank first without a tie across all 72 documents.

| Query → document | System | Both beat alternative | Pairs with ties | Both first overall |
|---|---|---:|---:|---:|
| en → en | Word BM25 | 19 | 0 | 19 |
| en → en | Trigram BM25 | 20 | 0 | 20 |
| en → en | E5 small int8 | 18 | 0 | 18 |
| uz → uz | Word BM25 | 19 | 0 | 13 |
| uz → uz | Trigram BM25 | 20 | 0 | 19 |
| uz → uz | E5 small int8 | 17 | 0 | 13 |
| en → uz | Word BM25 | 0 | 20 | 0 |
| en → uz | Trigram BM25 | 6 | 0 | 1 |
| en → uz | E5 small int8 | 16 | 0 | 11 |
| uz → en | Word BM25 | 0 | 18 | 0 |
| uz → en | Trigram BM25 | 4 | 0 | 0 |
| uz → en | E5 small int8 | 17 | 0 | 14 |
