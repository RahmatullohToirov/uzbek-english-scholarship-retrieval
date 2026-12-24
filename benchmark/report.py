"""Deterministic tables, paired comparisons and a dependency-free SVG chart."""

import csv
import random
from statistics import fmean

from .data import DIRECTIONS
from .experiment import DENSE
from .metrics import METRICS

COLORS = {"Word BM25": "#45637f", "Trigram BM25": "#087f73", DENSE: "#ba4a1c"}
METRIC = "nDCG@10"


def paired_interval(deltas, draws=5000):
    """Resample paired intent differences with replacement, holding documents fixed."""
    rng = random.Random(42)
    samples = sorted(fmean(rng.choices(deltas, k=len(deltas))) for _ in range(draws))
    return samples[int(0.025 * draws)], samples[int(0.975 * draws)]


def table(summary, details):
    lines = [
        "# Retrieval results",
        "",
        "Each row averages over the same paired intents. Arrows run from query to corpus.",
        "",
        "| Direction | Retriever | " + " | ".join(METRICS) + " |",
        "|---|---|" + "---:|" * len(METRICS),
    ]
    for (q, d, name), values in summary.items():
        scores = " | ".join(f"{values[key]:.3f}" for key in METRICS)
        lines.append(f"| {q} → {d} | {name} | {scores} |")
    if any(key[2] == DENSE for key in summary):
        lines.extend(
            [
                "",
                "## Paired differences in nDCG@10",
                "",
                "E5 minus trigram BM25, with a 95% percentile interval from 5,000 paired",
                "bootstrap samples of intents (seed 42). The corpus stays fixed. These",
                "intervals describe sensitivity to the pilot question mix only.",
                "",
                "| Direction | Mean difference | Lower | Upper |",
                "|---|---:|---:|---:|",
            ]
        )
        for q, d in DIRECTIONS:
            values = {
                (r["id"], r["system"]): r[METRIC]
                for r in details
                if (r["query_lang"], r["doc_lang"]) == (q, d)
            }
            delta = [
                value - values[idx, "Trigram BM25"]
                for (idx, name), value in values.items()
                if name == DENSE
            ]
            low, high = paired_interval(delta)
            lines.append(
                f"| {q} → {d} | {fmean(delta):+.3f} | {low:+.3f} | {high:+.3f} |"
            )
    return "\n".join(lines) + "\n"


def chart(summary):
    names = list(dict.fromkeys(key[2] for key in summary))
    band = len(names) * 28 + 38
    height = 136 + band * len(DIRECTIONS)
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {height}" role="img">',
        "<title>Mean nDCG at 10 by query language and document language</title>",
        '<rect width="100%" height="100%" fill="#f8fafc" rx="14"/>',
        '<g font-family="system-ui, sans-serif" fill="#142b44">',
        '<text x="26" y="40" font-size="23" font-weight="700">Retrieval quality · nDCG@10</text>',
        '<text x="26" y="67" font-size="15">Query language → document language</text>',
    ]
    for i, name in enumerate(names):
        x = 395 + 164 * i
        svg.append(
            f'<rect x="{x}" y="32" width="13" height="13" rx="2" fill="{COLORS[name]}"/>'
        )
        svg.append(f'<text x="{x + 19}" y="44" font-size="15">{name}</text>')
    for i in range(5):
        x = 210 + 150 * i
        svg.append(f'<path d="M{x} 112 V{height - 25}" stroke="#d6dfe7"/>')
        svg.append(
            f'<text x="{x}" y="101" font-size="14" text-anchor="middle">{i / 4:g}</text>'
        )
    labels = {"uz": "Uzbek", "en": "English"}
    for i, (q, d) in enumerate(DIRECTIONS):
        y = 127 + i * band
        label = f"{labels[q]} → {labels[d]}"
        svg.append(
            f'<text x="26" y="{y + 14 * len(names)}" font-size="17" '
            f'font-weight="600">{label}</text>'
        )
        for name in names:
            value = summary[q, d, name][METRIC]
            width = 600 * value
            svg.append(
                f'<rect x="210" y="{y}" width="{width:.2f}" height="19" rx="3" '
                f'fill="{COLORS[name]}"><title>{label}, {name}, {value:.3f}</title></rect>'
            )
            svg.append(
                f'<text x="{220 + width:.2f}" y="{y + 15}" font-size="15">{value:.3f}</text>'
            )
            y += 28
    return "\n".join([*svg, "</g></svg>"]) + "\n"


def write_report(folder, summary, details):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "summary.md").write_text(table(summary, details), encoding="utf-8")
    (folder / "ndcg.svg").write_text(chart(summary), encoding="utf-8")
    write_details(folder, details)


def write_details(folder, details):
    with (folder / "per-query.tsv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=list(details[0]), delimiter="\t", lineterminator="\n"
        )
        writer.writeheader()
        for row in details:
            writer.writerow({**row, **{key: f"{row[key]:.8f}" for key in METRICS}})
