"""Optional CPU cross-check against a local TorchMetrics installation."""

import argparse
import math

from .data import DATA, load
from .experiment import load_e5, rankings
from .metrics import METRICS, evaluate

TOLERANCE = 1e-6


def positive_ranks(scores):
    """Preserve order and exact ties without float32 rounding or zero masking."""
    levels = {v: i for i, v in enumerate(sorted(set(scores.values())), 1)}
    return {doc: levels[score] for doc, score in scores.items()}


def torch_scores(order, levels, relevant):
    import torch
    from torchmetrics.functional.retrieval import (
        retrieval_hit_rate,
        retrieval_normalized_dcg,
        retrieval_recall,
        retrieval_reciprocal_rank,
    )

    preds = torch.tensor([levels[k] for k in order], dtype=torch.float32)
    target = torch.tensor([k in relevant for k in order], dtype=torch.long)
    return {
        "Hit@1": retrieval_hit_rate(preds, target, top_k=1).item(),
        "MRR@10": retrieval_reciprocal_rank(preds, target, top_k=10).item(),
        "Recall@5": retrieval_recall(preds, target, top_k=5).item(),
        "nDCG@10": retrieval_normalized_dcg(preds, target, top_k=10).item(),
    }


def compare(data, neural, score=torch_scores):
    mismatches = dict.fromkeys(METRICS, 0)
    changes = dict.fromkeys(METRICS, 0)
    errors = dict.fromkeys(METRICS, 0.0)
    total = 0
    for q, d, name, qid, scores in rankings(data, neural):
        relevant = data.relevant[qid]
        expected = evaluate(scores, relevant)
        levels = positive_ranks(scores)
        ids = sorted(levels)
        forward = score(ids, levels, relevant)
        reverse = score(ids[::-1], levels, relevant)
        for m in METRICS:
            a, b = forward[m], reverse[m]
            if not (math.isfinite(a) and math.isfinite(b)):
                raise ValueError(f"Nonfinite {m} for {q}/{d}/{name}/{qid}")
            error = max(abs(a - expected[m]), abs(b - expected[m]))
            errors[m] = max(errors[m], error)
            mismatches[m] += error > TOLERANCE
            changes[m] += abs(a - b) > TOLERANCE
        total += 1
    return total, mismatches, changes, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--require-match",
        action="store_true",
        help="Exit with an error on a discrepancy in either order or between orders.",
    )
    args = parser.parse_args()
    import torch
    import torchmetrics

    torch.set_num_threads(1)
    print(f"PyTorch {torch.__version__}, TorchMetrics at {torchmetrics.__file__}")
    data = load()
    results = load_e5(DATA.parent / "results/e5.tsv", data)
    total, mismatches, changes, errors = compare(data, results)
    print(f"{total} rankings, two ID orders, absolute tolerance {TOLERANCE:g}")
    print("Metric       Mismatches  Order changes  Max abs error")
    for m in METRICS:
        print(f"{m:<12} {mismatches[m]:>10} {changes[m]:>14} {errors[m]:>14.3g}")
    if args.require_match and (any(mismatches.values()) or any(changes.values())):
        raise SystemExit("At least one discrepancy exceeded tolerance.")


if __name__ == "__main__":
    main()
