"""Separate changes in candidate count from changes in the question mix."""

from dataclasses import replace
from statistics import fmean

from .data import DATA, load, source_catalog
from .experiment import DENSE, experiment, load_e5
from .orthography import CYRILLIC, script_data
from .report import METRIC, paired_interval


def matched_sets(data, catalog):
    original_docs = {
        k: doc for k, doc in data.docs.items() if catalog[k]["edition"] == "1"
    }
    original_ids = [f"q{i:02d}" for i in range(1, 33)]
    matched = [
        idx for idx in original_ids if data.relevant[idx] <= original_docs.keys()
    ]
    large = replace(
        data,
        queries={i: data.queries[i] for i in matched},
        relevant={i: data.relevant[i] for i in matched},
    )
    return replace(large, docs=original_docs), large


def measures(dataset, scores):
    subset = {
        key: {doc: row[doc] for doc in dataset.docs} for key, row in scores.items()
    }
    _, details = experiment(dataset, subset)
    by_system = {}
    for row in details:
        key = (row["query_lang"], row["doc_lang"], row["system"])
        by_system.setdefault(key, {})[row["id"]] = row[METRIC]
    return by_system


def report():
    data = load()
    scores = load_e5(DATA.parent / "results/e5.tsv", data)
    small, large = matched_sets(data, source_catalog(data))
    baseline = measures(small, scores)
    extended = measures(large, scores)
    lines = [
        "# More candidates or different questions?",
        "",
        f"## Same {len(small.queries)} questions, more candidates",
        "",
        "The original 32 questions have unchanged wording. We exclude q25 and q28",
        "because their sets of relevant programs grew. Each remaining question has",
        "the same positives in both pools. BM25 is reindexed separately. For E5 we",
        "restrict the same pairwise scores to the programs in each pool.",
        "",
        "Scores are mean nDCG@10. Changes use unrounded per-question differences.",
        "",
        f"| Direction | System | {len(small.docs)} programs | {len(large.docs)} programs | Change [95% interval] |",
        "|---|---|---:|---:|---:|",
    ]
    for (q, d, system), old in baseline.items():
        new = extended[q, d, system]
        delta = [new[idx] - old[idx] for idx in old]
        lo, hi = paired_interval(delta)
        lines.append(
            f"| {q} → {d} | {system} | {fmean(old.values()):.3f} | {fmean(new.values()):.3f} "
            f"| {fmean(delta):+.3f} [{lo:+.3f}, {hi:+.3f}] |"
        )
    script = script_data(data)
    runs = measures(script, load_e5(DATA.parent / "experiments/scripts/e5.tsv", script))
    lines.extend(
        [
            "",
            "## Same expanded pool, different questions",
            "",
            "Each group compares original Latin and raw Cyrillic versions of its own",
            "Uzbek questions using E5. All programs and the current labels stay fixed.",
            "",
            "| Documents | Questions | Latin | Cyrillic | Cyrillic minus Latin [95% interval] |",
            "|---|---|---:|---:|---:|",
        ]
    )
    for d in ("uz", "en"):
        for start, end in ((1, 32), (33, len(script.queries))):
            ids = [f"q{i:02d}" for i in range(start, end + 1)]
            latin, cyrl = [
                [runs[q, d, DENSE][i] for i in ids] for q in ("uz", CYRILLIC)
            ]
            delta = [raw - original for raw, original in zip(cyrl, latin)]
            lo, hi = paired_interval(delta)
            lines.append(
                f"| {d} | {ids[0]}–{ids[-1]} | {fmean(latin):.3f} | {fmean(cyrl):.3f} "
                f"| {fmean(delta):+.3f} [{lo:+.3f}, {hi:+.3f}] |"
            )
    lines.extend(
        [
            "",
            "Both analyses use 5,000 paired bootstrap samples of intent IDs (seed 42).",
            "These intervals only vary the question mix within each group. The cohorts",
            "differ in topics and wording. Differences across groups are descriptive.",
            "",
            "Reproduce from the repository root with `python3 -m benchmark.growth`.",
        ]
    )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    print(report(), end="")
