# More candidates or different questions?

## Same 30 questions, more candidates

The original 32 questions have unchanged wording. We exclude q25 and q28
because their sets of relevant programs grew. Each remaining question has
the same positives in both pools. BM25 is reindexed separately. For E5 we
restrict the same pairwise scores to the programs in each pool.

Scores are mean nDCG@10. Changes use unrounded per-question differences.

| Direction | System | 24 programs | 72 programs | Change [95% interval] |
|---|---|---:|---:|---:|
| en → en | Word BM25 | 0.816 | 0.719 | -0.097 [-0.154, -0.047] |
| en → en | Trigram BM25 | 0.866 | 0.810 | -0.056 [-0.101, -0.018] |
| en → en | E5 small int8 | 0.942 | 0.917 | -0.025 [-0.056, -0.003] |
| uz → uz | Word BM25 | 0.860 | 0.761 | -0.099 [-0.158, -0.046] |
| uz → uz | Trigram BM25 | 0.982 | 0.952 | -0.030 [-0.060, -0.007] |
| uz → uz | E5 small int8 | 0.876 | 0.760 | -0.116 [-0.191, -0.053] |
| en → uz | Word BM25 | 0.224 | 0.095 | -0.129 [-0.137, -0.117] |
| en → uz | Trigram BM25 | 0.475 | 0.285 | -0.190 [-0.254, -0.130] |
| en → uz | E5 small int8 | 0.837 | 0.665 | -0.172 [-0.243, -0.106] |
| uz → en | Word BM25 | 0.269 | 0.143 | -0.127 [-0.149, -0.108] |
| uz → en | Trigram BM25 | 0.481 | 0.273 | -0.208 [-0.279, -0.142] |
| uz → en | E5 small int8 | 0.824 | 0.718 | -0.106 [-0.161, -0.056] |

## Same expanded pool, different questions

Each group compares original Latin and raw Cyrillic versions of its own
Uzbek questions using E5. All programs and the current labels stay fixed.

| Documents | Questions | Latin | Cyrillic | Cyrillic minus Latin [95% interval] |
|---|---|---:|---:|---:|
| uz | q01–q32 | 0.749 | 0.581 | -0.168 [-0.258, -0.090] |
| uz | q33–q96 | 0.864 | 0.585 | -0.280 [-0.350, -0.212] |
| en | q01–q32 | 0.714 | 0.706 | -0.008 [-0.113, +0.104] |
| en | q33–q96 | 0.788 | 0.617 | -0.171 [-0.253, -0.094] |

Both analyses use 5,000 paired bootstrap samples of intent IDs (seed 42).
These intervals only vary the question mix within each group. The cohorts
differ in topics and wording. Differences across groups are descriptive.

Reproduce from the repository root with `python3 -m benchmark.growth`.
