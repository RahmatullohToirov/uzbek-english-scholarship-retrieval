# Do two retrieval evaluators agree on tied scores?

[Question q05](https://rahmatullohtoirov.github.io/uzbek-english-scholarship-retrieval/#explore/q05/uz/en/2)
asks in Uzbek about a health surcharge for doctoral study in Cambridge.
Word BM25 finds no matching tokens in the English index. All 72 programs
score zero. The single relevant result, Gates Cambridge, is 24th by ascending
ID and 49th by descending ID. Both orders give zero credit at rank ten.
Under random tie breaking, it has a 10/72 chance of appearing in the first
ten and an expected nDCG@10 of 0.0631.

This is one of [175 rankings where tie order matters](ties.md). A useful
test of an evaluator is whether it returns the expected value even when
two arbitrary orders happen to agree.

## Results

I compared [TorchMetrics at the base commit](https://github.com/Lightning-AI/torchmetrics/commit/1802f1d2798181cb3deca1fb9c406e0c1dcd4b52)
with [osamaPY’s proposed change in PR #3808](https://github.com/Lightning-AI/torchmetrics/pull/3808)
at [4ceac84](https://github.com/Lightning-AI/torchmetrics/commit/4ceac84edd3cdcea7bcd28011807b45607c2f042).
Both runs used all 96 questions, four language directions and three retrievers.
Each metric saw the same 1,152 rankings twice, once in ascending document
ID order and once in descending order.

| Metric | Base mismatches | Base order changes | PR mismatches | PR order changes | PR max absolute error |
|---|---:|---:|---:|---:|---:|
| Hit@1 | 155 | 6 | 0 | 0 | 1.24e-9 |
| MRR@10 | 175 | 54 | 0 | 0 | 9.93e-9 |
| Recall@5 | 174 | 28 | 0 | 0 | 1.99e-8 |
| nDCG@10 | 0 | 0 | 0 | 0 | 1.93e-7 |

A **mismatch** counts a ranking once when either order differs from the
[benchmark expectation](../benchmark/metrics.py) by more than 1e-6.
An **order change** counts a ranking when the two TorchMetrics outputs
differ by more than 1e-6. Maximum error covers both orders before applying
the tolerance. MRR uses the per-query reciprocal rank before averaging.

The base revision already handled nDCG ties in these examples. The proposed
revision agreed with the reference on all four metrics. This check covers
binary relevance, the cutoffs above and these two CPU revisions only.
The exact counts for arbitrary tie breaking can vary with the sorting
implementation.

## How the inputs are aligned

The benchmark ranks every program. TorchMetrics filters nonpositive
scores in [reciprocal rank](https://github.com/Lightning-AI/torchmetrics/blob/4ceac84edd3cdcea7bcd28011807b45607c2f042/src/torchmetrics/functional/retrieval/reciprocal_rank.py)
and [recall](https://github.com/Lightning-AI/torchmetrics/blob/4ceac84edd3cdcea7bcd28011807b45607c2f042/src/torchmetrics/functional/retrieval/recall.py).
To isolate tie handling, the [comparison script](../benchmark/torchmetrics_check.py)
maps each distinct score to a positive integer in ascending order before
creating float32 tensors. For example, `[0, 0, 0.8, 0.5]` becomes
`[1, 1, 3, 2]`. All integers here fit exactly in float32. The reference
uses the original scores. The comparison therefore leaves raw zero-score
filtering and the effect of rounding near-equal floats untested.

## Reproduce on CPU

The [main tie audit](ties.md) uses only the Python standard library. This
optional comparison needs PyTorch. I ran it with Python 3.11 on macOS arm64,
using one PyTorch thread. From the benchmark root in a POSIX shell, run

```bash
work=$(mktemp -d)
python3.11 -m venv "$work/venv"
py="$work/venv/bin/python"
"$py" -m pip install torch==2.8.0 numpy==2.3.5 lightning-utilities==0.15.3 packaging==26.4
git clone --no-checkout --depth 1 https://github.com/Lightning-AI/torchmetrics.git "$work/tm"
base=1802f1d2798181cb3deca1fb9c406e0c1dcd4b52
proposal=4ceac84edd3cdcea7bcd28011807b45607c2f042
git -C "$work/tm" fetch --depth 1 origin "$base" "$proposal"
git -C "$work/tm" checkout --detach "$base"
PYTHONPATH="$work/tm/src" "$py" -m benchmark.torchmetrics_check
git -C "$work/tm" checkout --detach "$proposal"
PYTHONPATH="$work/tm/src" "$py" -m benchmark.torchmetrics_check --require-match
```

The script prints the imported library path. The last command exits with
an error if either comparison exceeds tolerance. No model download is needed.
