"""Measure script sensitivity on exactly matched Uzbek intent IDs."""

import argparse
from pathlib import Path
from statistics import fmean

from .data import load
from .experiment import DENSE, LEXICAL, experiment, load_e5, run_e5, save_e5
from .orthography import CONDITIONS, CYRILLIC, RESTORED, script_data
from .report import METRIC, paired_interval, write_details


def script_report(data, details):
    values = {
        (row["system"], row["doc_lang"], row["query_lang"], row["id"]): row[METRIC]
        for row in details
    }
    lines = [
        "# Uzbek query script experiment",
        "",
        f"Each condition uses the same {len(data.queries)} intents, document bodies and binary labels.",
        "The document language stays fixed within a row. Scores are mean nDCG@10.",
        "",
        "| Documents | Retriever | Original Latin | Cyrillic | Converted to Latin |",
        "|---|---|---:|---:|---:|",
    ]
    contrasts = []
    for doc_lang in ("uz", "en"):
        for system in (*LEXICAL, DENSE):
            scores = {
                q: [values[system, doc_lang, q, idx] for idx in data.queries]
                for q in CONDITIONS
            }
            start = f"| {doc_lang} | {system} |"
            lines.append(
                start + "".join(f" {fmean(row):.3f} |" for row in scores.values())
            )
            changes = []
            for new, old in [(CYRILLIC, "uz"), (RESTORED, CYRILLIC)]:
                diffs = [a - b for a, b in zip(scores[new], scores[old])]
                lo, hi = paired_interval(diffs)
                changes.append(f"{fmean(diffs):+.3f} [{lo:+.3f}, {hi:+.3f}]")
            contrasts.append(start + " " + " | ".join(changes) + " |")

    mismatches = [
        idx for idx, row in data.queries.items() if row[RESTORED] != row["uz"]
    ]
    lines.extend(
        [
            "",
            "## Paired changes",
            "",
            "Each cell reports the mean per-intent difference and a 95% bootstrap interval",
            "(5,000 paired draws, seed 42). These intervals only vary the pilot question mix.",
            "",
            "| Documents | Retriever | Cyrillic minus original | Converted minus Cyrillic |",
            "|---|---|---:|---:|",
            *contrasts,
            "",
            f"The converter reproduces {len(data.queries) - len(mismatches)} of {len(data.queries)} "
            "original Latin strings exactly.",
            "Different strings occur for "
            + (", ".join(mismatches) or "no intents")
            + ".",
            "",
            "[Per-question metrics](per-query.tsv) · [E5 scores](e5.tsv)",
        ]
    )
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--e5", action="store_true", help="Run all six conditions on this CPU"
    )
    group.add_argument(
        "--replay", type=Path, help="Replay the script experiment score matrix"
    )
    parser.add_argument(
        "--output", type=Path, help="Save report and per-intent results"
    )
    args = parser.parse_args()
    data = script_data(load())
    neural = run_e5(data) if args.e5 else load_e5(args.replay, data)
    _, details = experiment(data, neural)
    report = script_report(data, details)
    if args.output:
        args.output.mkdir(parents=True, exist_ok=True)
        (args.output / "summary.md").write_text(report, encoding="utf-8")
        write_details(args.output, details)
        save_e5(args.output / "e5.tsv", data, neural)
    print(report, end="")


if __name__ == "__main__":
    main()
