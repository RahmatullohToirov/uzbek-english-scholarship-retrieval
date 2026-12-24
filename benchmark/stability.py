"""Compare which E5 order effects recur across two bilingual score matrices."""

import argparse
from pathlib import Path
from statistics import fmean

from .bilingual import JOINED, MEAN, QUERIES, REVERSE, bilingual_data, combine
from .data import DATA
from .experiment import load_e5
from .metrics import evaluate, score_groups
from .report import METRIC

ROOT = DATA.parent / "experiments"


def audit(data, matrix, q):
    changes, first, deltas = set(), {}, []
    single = "en" if q == "en" else "uz"
    for key, labels in data.relevant.items():

        def scores(view):
            return matrix[q, view, key]

        if score_groups(scores(JOINED))[0] != score_groups(scores(REVERSE))[0]:
            changes.add(key)
        averaged = combine(MEAN, scores)
        first[key] = score_groups(averaged)[0]
        deltas.append(
            evaluate(averaged, labels)[METRIC]
            - evaluate(scores(single), labels)[METRIC]
        )
    return changes, first, fmean(deltas)


def compare(data, reference, other):
    lines = [
        "# Do the same E5 results change across runs?",
        "",
        "For each question we reverse the order of the two summaries within every",
        "passage. A change means a different first-place set. The intersection counts",
        "intents affected in both runs, regardless of the identity of the first result.",
        "",
        "| Query | Changes in A | Changes in B | In both | In either |",
        "|---|---:|---:|---:|---:|",
    ]
    agreement, exceptions = [], []
    for q in QUERIES:
        a, top_a, delta_a = audit(data, reference, q)
        b, top_b, delta_b = audit(data, other, q)
        lines.append(f"| {q} | {len(a)} | {len(b)} | {len(a & b)} | {len(a | b)} |")
        same = sum(top_a[key] == top_b[key] for key in top_a)
        agreement.append(
            f"| {q} | {same} / {len(top_a)} | {delta_a:+.3f} | {delta_b:+.3f} |"
        )
        exceptions.append(
            f"| {q} | {', '.join(sorted(a - b)) or '—'} | {', '.join(sorted(b - a)) or '—'} |"
        )
    lines.extend(
        [
            "",
            "| Query | Order changed first place only in A | Only in B |",
            "|---|---|---|",
            *exceptions,
            "",
            "## Averaging scores from both orders",
            "",
            "Agreement counts identical first-place sets across runs after averaging.",
            "The last two columns show mean nDCG@10 differences against single-language",
            "summaries in the query language on the same machine. All three Uzbek forms",
            "use Latin-script Uzbek summaries as their control.",
            "",
            "| Query | First results in agreement | Change in A | Change in B |",
            "|---|---:|---:|---:|",
            *agreement,
            "",
            "The published comparison uses the [Apple silicon reference](bilingual/e5.tsv)",
            "as A and the [Ubuntu replay](bilingual-ubuntu.tsv) as B. The four rows",
            "represent repeated measures on the same intents. Two machines cannot",
            "isolate the cause of floating-point or ranking differences.",
            "",
            "[Protocol, examples and run provenance](bilingual.md)",
            "",
        ]
    )
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, default=ROOT / "bilingual/e5.tsv")
    parser.add_argument("--other", type=Path, default=ROOT / "bilingual-ubuntu.tsv")
    args = parser.parse_args()
    data = bilingual_data()
    print(
        compare(data, load_e5(args.reference, data), load_e5(args.other, data)), end=""
    )


if __name__ == "__main__":
    main()
