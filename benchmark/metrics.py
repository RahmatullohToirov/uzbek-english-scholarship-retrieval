"""Expected retrieval metrics under uniform permutations of exactly tied scores."""

import math
from itertools import groupby
from statistics import fmean

METRICS = ("Hit@1", "MRR@10", "Recall@5", "nDCG@10")


def score_groups(scores):
    if not scores or not all(math.isfinite(value) for value in scores.values()):
        raise ValueError("Expected a nonempty set of finite scores")
    order = sorted(scores, key=lambda key: (-scores[key], key))
    return [tuple(ids) for _, ids in groupby(order, key=scores.get)]


def discount(rank):
    return 1 / math.log2(1 + rank)


def evaluate(scores, relevant):
    if not relevant or not relevant <= scores.keys():
        raise ValueError("Expected at least one positive and a complete ranking")
    groups = score_groups(scores)
    hit = len(relevant.intersection(groups[0])) / len(groups[0])
    dcg = found = rr = 0.0
    start = 1
    for group in groups:
        n = len(group)
        positives = len(relevant.intersection(group))
        # Each position in the tie has the same marginal probability of a hit.
        for rank in range(start, min(start + n, 11)):
            dcg += discount(rank) * positives / n
            if rank <= 5:
                found += positives / n
        if positives and rr == 0:
            # The first positive must be in this block. Sample without replacement.
            miss = 1.0
            for offset in range(min(n - positives + 1, 11 - start)):
                success = positives / (n - offset)
                rr += miss * success / (start + offset)
                miss *= 1 - success
        start += n
        if start > 10:
            break
    ideal = sum(discount(rank) for rank in range(1, min(len(relevant), 10) + 1))
    return dict(zip(METRICS, (hit, rr, found / len(relevant), dcg / ideal)))


def average(rows):
    return {key: fmean(row[key] for row in rows) for key in METRICS}
