"""Measure the effect of breaking exact ties in the single-language indexes."""

from collections import defaultdict
from statistics import fmean

from .data import DATA, load
from .experiment import load_e5, rankings
from .metrics import METRICS, discount, evaluate, score_groups

NDCG = "nDCG@10"


def strict_metrics(order, relevant):
    """Score a particular permutation directly from its positive ranks."""
    ranks = [i for i, doc in enumerate(order, 1) if doc in relevant]
    ideal = sum(discount(i) for i in range(1, min(len(relevant), 10) + 1))
    return {
        "Hit@1": float(ranks[0] == 1),
        "MRR@10": 1 / ranks[0] if ranks[0] <= 10 else 0.0,
        "Recall@5": sum(i <= 5 for i in ranks) / len(relevant),
        NDCG: sum(discount(i) for i in ranks if i <= 10) / ideal,
    }


def audit(scores, relevant):
    """Only permute within groups. The two bounds use labels for diagnosis."""
    expected = evaluate(scores, relevant)
    groups = score_groups(scores)

    def ordered(**kwargs):
        order = (doc for group in groups for doc in sorted(group, **kwargs))
        return strict_metrics(order, relevant)

    return {
        "lower": ordered(key=relevant.__contains__),
        "ascending": ordered(),
        "expected": expected,
        "descending": ordered(reverse=True),
        "upper": ordered(key=relevant.__contains__, reverse=True),
    }


def changed(rows, metric, first="lower", second="upper"):
    return sum(abs(row[first][metric] - row[second][metric]) > 1e-12 for row in rows)


def report(data, neural):
    by_run = defaultdict(list)
    by_score = defaultdict(list)
    for q, d, system, qid, scores in rankings(data, neural):
        row = audit(scores, data.relevant[qid])
        by_run[q, d, system].append(row)
        by_score[system, all(s == 0 for s in scores.values())].append(row)
    rows = [row for run in by_run.values() for row in run]
    sensitive = changed(rows, NDCG)
    reversed_ids = changed(rows, NDCG, "ascending", "descending")
    lines = [
        "# Would a different tie order change the result?",
        "",
        f"In **{sensitive} of {len(rows):,} rankings**, at least two ways of ordering "
        "equally scored documents give different nDCG@10 values. "
        f"Reversing the document ID rule exposes **{reversed_ids}** of those cases. "
        "A check with only two orders can miss a tie that matters.",
        "",
        f"Each row averages {len(data.queries)} questions. Ascending and descending "
        "use document IDs to break ties. **Expected** is the published score, "
        "averaged over all permutations within each exact tie.",
        "",
        "| Query → index | Retriever | Sensitive | Lower | ID ↑ | Expected | ID ↓ | Upper |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for (q, d, system), run in by_run.items():
        means = [f"{fmean(r[rule][NDCG] for r in run):.4f}" for rule in run[0]]
        lines.append(
            f"| {q} → {d} | {system} | {changed(run, NDCG)} | "
            + " | ".join(means)
            + " |"
        )
    lines += [
        "",
        "Lower puts every relevant document last within its score group. Upper "
        "puts them first. Moving a relevant result forward past an irrelevant one "
        "can only improve or preserve all four metrics. These extremes use the "
        "answers for each query, so they bound the effect of tie order. They "
        "are neither confidence intervals nor estimates of deployable performance.",
        "",
        "## Which metrics can change?",
        "",
        "Counts pool the four language directions. Each question appears in "
        "multiple rankings. All-zero BM25 rows have no matching terms. "
        "Other rankings can still have a zero-score group at a cutoff.",
        "",
        "| Retriever | Scores | Rankings | Hit@1 | MRR@10 | Recall@5 | nDCG@10 |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for (system, zero), subset in sorted(by_score.items()):
        label = "All zero" if zero else "Some nonzero"
        counts = " | ".join(str(changed(subset, m)) for m in METRICS)
        lines.append(f"| {system} | {label} | {len(subset)} | {counts} |")
    lines += [
        "",
        "A metric is sensitive if its upper and lower values for a ranking "
        "differ by more than 1e-12. Scores, questions and relevance labels "
        "stay fixed. Near ties are left alone.",
        "",
        "Run `python3 -m benchmark.ties` from the repository root. "
        "The [TorchMetrics comparison](torchmetrics.md) tests whether a second "
        "implementation reproduces the expected values.",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    data = load()
    print(report(data, load_e5(DATA.parent / "results/e5.tsv", data)))
