"""Compare single-language retrieval with joined passages and rank fusion."""

import argparse
import hashlib
import json
from dataclasses import replace
from pathlib import Path
from statistics import fmean
from xml.sax.saxutils import escape

from .data import LANGUAGES, load
from .experiment import DENSE, LEXICAL, load_e5, run_e5, save_e5
from .metrics import evaluate, score_groups
from .orthography import CONDITIONS, script_data
from .report import METRIC, paired_interval, write_details
from .retrieval import BM25

QUERIES = ("en", *CONDITIONS)
JOINED, REVERSE, FUSED = "en+uz", "uz+en", "rrf"
PASSAGES = (*LANGUAGES, JOINED, REVERSE)
MEAN = "mean"
VIEWS = (*PASSAGES, FUSED, MEAN)
SYSTEMS = (*LEXICAL, DENSE)
RRF_K = 60


def passages(docs, view):
    """One candidate per program. Neither names nor metadata enter the index."""
    if view not in PASSAGES:
        raise ValueError(f"Unknown passage view {view}")
    langs = view.split("+")
    return {key: "\n".join(doc[lang] for lang in langs) for key, doc in docs.items()}


def bilingual_data():
    data = script_data(load())
    views = {view: passages(data.docs, view) for view in PASSAGES}
    docs = {key: {v: body[key] for v, body in views.items()} for key in data.docs}
    payload = json.dumps([data.digest, docs], sort_keys=True, ensure_ascii=False)
    return replace(
        data,
        docs=docs,
        digest=hashlib.sha256(payload.encode()).hexdigest(),
        directions=tuple((q, d) for q in QUERIES for d in PASSAGES),
    )


def rank_votes(scores):
    """Mean reciprocal shifted rank over all positions within each exact tie."""
    votes = {}
    start = 1
    for group in score_groups(scores):
        end = start + len(group)
        weight = fmean(1 / (RRF_K + position) for position in range(start, end))
        votes.update(dict.fromkeys(group, weight))
        start = end
    return votes


def fuse(en, uz):
    if en.keys() != uz.keys():
        raise ValueError("Expected the same programs in both rankings")
    a, b = rank_votes(en), rank_votes(uz)
    return {key: a[key] + b[key] for key in a}


def combine(view, score):
    """Build one ranking from a function returning the scores for a passage view."""
    if view == FUSED:
        return fuse(score("en"), score("uz"))
    if view == MEAN:
        a, b = score(JOINED), score(REVERSE)
        if a.keys() != b.keys():
            raise ValueError("Expected the same programs in both orders")
        return {key: (a[key] + b[key]) / 2 for key in a}
    if view not in PASSAGES:
        raise ValueError(f"Unknown view {view}")
    return score(view)


def rankings(data, neural):
    for model in SYSTEMS:
        indexes = {}
        if model in LEXICAL:
            indexes = {
                v: BM25({k: d[v] for k, d in data.docs.items()}, LEXICAL[model])
                for v in PASSAGES
            }
        for q in QUERIES:
            for key, item in data.queries.items():
                rows = {
                    v: indexes[v].score(item[q]) if indexes else neural[q, v, key]
                    for v in PASSAGES
                }
                for view in (FUSED, MEAN):
                    rows[view] = combine(view, rows.__getitem__)
                yield q, key, model, rows


def evaluate_views(data, neural):
    details = []
    for q, key, model, views in rankings(data, neural):
        for view, scores in views.items():
            details.append(
                {
                    "query_lang": q,
                    "system": model,
                    "view": view,
                    "id": key,
                    "top_tie_group": ",".join(score_groups(scores)[0]),
                    **evaluate(scores, data.relevant[key]),
                }
            )
    return details


def change(values, reference):
    deltas = [new - old for new, old in zip(values, reference, strict=True)]
    lo, hi = paired_interval(deltas)
    wins = sum(d > 0 for d in deltas)
    losses = sum(d < 0 for d in deltas)
    return (
        f"{fmean(deltas):+.3f} [{lo:+.3f}, {hi:+.3f}]",
        f"{wins} / {len(deltas) - wins - losses} / {losses}",
    )


def order_effects(details):
    """Compare E5's first-place sets in the two joined orders, paired by intent."""
    rows = {
        (row["query_lang"], row["view"], row["id"]): row
        for row in details
        if row["system"] == DENSE
    }
    results = {q: {} for q in QUERIES}
    for (q, view, key), first in rows.items():
        if view != JOINED:
            continue
        second = rows[q, REVERSE, key]
        if first["top_tie_group"] == second["top_tie_group"]:
            outcome = "same"
        elif first["Hit@1"] < second["Hit@1"]:
            outcome = "gain"
        elif first["Hit@1"] > second["Hit@1"]:
            outcome = "loss"
        else:
            outcome = "neutral"
        results[q][key] = outcome
    return results


def order_chart(details):
    outcomes = order_effects(details)
    colors = {
        "same": "#e4e9f2",
        "gain": "#08765e",
        "loss": "#bc431d",
        "neutral": "#4360ae",
    }
    labels = ("Same top program", "Higher Hit@1", "Lower Hit@1", "Changed, same Hit@1")
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1020 362" role="img">',
        "<title>Changes to the first E5 result after moving Uzbek before English</title>",
        "<desc>Each column is one intent. The counts at right include every change in the first-place set.</desc>",
        '<rect width="100%" height="100%" fill="#f8fafc" rx="14"/>',
        '<g font-family="system-ui, sans-serif" fill="#18233a">',
        '<text x="24" y="38" font-size="22" font-weight="700">Does reversing the summaries change the first result?</text>',
        '<text x="24" y="66" font-size="15">E5 small int8 · English first → Uzbek first · One column per question</text>',
    ]
    for i, (color, label) in enumerate(zip(colors.values(), labels, strict=True)):
        x = 26 + i * 231
        svg.append(
            f'<rect x="{x}" y="92" width="15" height="15" fill="{color}" rx="2"/>'
        )
        svg.append(f'<text x="{x + 22}" y="105" font-size="15">{label}</text>')
    keys = list(outcomes["en"])
    step = 748 / len(keys)
    for i, key in enumerate(keys):
        if i == 0 or (i + 1) % 12 == 0:
            svg.append(
                f'<text x="{156 + (i + 0.5) * step:.2f}" y="143" font-size="12" text-anchor="middle">{escape(key)}</text>'
            )
    for i, (q, label) in enumerate(
        zip(QUERIES, ("English", "Uzbek Latin", "Cyrillic", "Converted"), strict=True)
    ):
        y = 156 + i * 47
        svg.append(f'<text x="24" y="{y + 21}" font-size="16">{label}</text>')
        for j, key in enumerate(keys):
            outcome = outcomes[q][key]
            height = {"same": 10, "neutral": 12, "gain": 21, "loss": 21}[outcome]
            offset = {"same": 11, "neutral": 10, "gain": 0, "loss": 11}[outcome]
            svg.append(
                f'<rect x="{156 + step * j:.2f}" y="{y + offset}" width="{step * 0.82:.2f}" height="{height}" '
                f'fill="{colors[outcome]}" rx="1"><title>{escape(key)} · {outcome}</title></rect>'
            )
        total = sum(outcome != "same" for outcome in outcomes[q].values())
        svg.append(
            f'<text x="924" y="{y + 21}" font-weight="600" font-size="16">{total} / {len(keys)}</text>'
        )
    return "\n".join([*svg, "</g></svg>"]) + "\n"


def report(data, details):
    outcomes = order_effects(details)
    impact = []
    for q, items in outcomes.items():
        values = list(items.values())
        counts = [values.count(k) for k in ("gain", "loss", "neutral")]
        impact.append(f"| {q} | {counts[0]} | {counts[1]} | {counts[2]} |")
    rows = {
        (row["query_lang"], row["system"], row["view"], row["id"]): row
        for row in details
    }
    table, comparisons, orders = [], [], []
    for q in QUERIES:
        single = "en" if q == "en" else "uz"
        for system in SYSTEMS:
            start = f"| {q} | {system} |"
            scores = {
                view: [rows[q, system, view, key][METRIC] for key in data.queries]
                for view in VIEWS
            }
            table.append(start + "".join(f" {fmean(v):.3f} |" for v in scores.values()))
            for view in (JOINED, FUSED, MEAN):
                delta, counts = change(scores[view], scores[single])
                comparisons.append(start + f" {view} | {single} | {delta} | {counts} |")
            changed = sum(
                rows[q, system, JOINED, key]["top_tie_group"]
                != rows[q, system, REVERSE, key]["top_tie_group"]
                for key in data.queries
            )
            diff, _ = change(scores[REVERSE], scores[JOINED])
            orders.append(start + f" {changed} | {diff} |")

    return "\n".join(
        [
            "# Searching both summaries of each scholarship",
            "",
            f"Mean nDCG@10 over {len(data.queries)} paired intents and {len(data.docs)} programs.",
            "The first two columns of scores use one language. The next two join the summaries",
            "in the indicated order. RRF combines the two single-language rankings.",
            "Mean averages each program’s scores from the two joined orders before ranking.",
            "",
            "| Query | Retriever | EN | UZ | EN + UZ | UZ + EN | RRF | Mean |",
            "|---|---|---:|---:|---:|---:|---:|---:|",
            *table,
            "",
            "## Do two summaries help when the query language is known?",
            "",
            "The comparator matches the query language, using Latin-script Uzbek documents",
            "for all three Uzbek inputs. Differences are bilingual minus single-language nDCG@10.",
            "The counts refer to per-intent gains, unchanged scores and losses.",
            "",
            "| Query | Retriever | View | Against | Change [95% interval] | Better / same / worse |",
            "|---|---|---|---|---:|---:|",
            *comparisons,
            "",
            "## Does passage order matter?",
            "",
            "We reverse the two summaries within every joined passage. A change at rank one",
            "means the set of programs sharing first place changed, regardless of relevance.",
            "",
            "| Query | Retriever | Changed first result | UZ first minus EN first [95% interval] |",
            "|---|---|---:|---:|",
            *orders,
            "",
            "![How each E5 first result changes when the summaries are reversed](order.svg)",
            "",
            "E5 changes at rank one, moving from English first to Uzbek first. A different",
            "first result can still have identical Hit@1 when both answers have the same label.",
            "",
            "| Query | Higher Hit@1 | Lower Hit@1 | Changed with equal Hit@1 |",
            "|---|---:|---:|---:|",
            *impact,
            "",
            "Intervals use 5,000 paired bootstrap resamples of intents with seed 42 and a fixed corpus.",
            "These are descriptive comparisons on overlapping questions with provisional labels.",
            "The four query forms are repeated measures of the same intents.",
            "",
            "[Protocol and interpretation](../bilingual.md) · [Per-intent metrics](per-query.tsv) · [E5 scores](e5.tsv)",
            "",
        ]
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--e5", action="store_true", help="Encode all four passage views on this CPU"
    )
    mode.add_argument("--replay", type=Path, help="Replay saved scores for all views")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    data = bilingual_data()
    neural = run_e5(data) if args.e5 else load_e5(args.replay, data)
    details = evaluate_views(data, neural)
    summary = report(data, details)
    if args.output:
        args.output.mkdir(parents=True, exist_ok=True)
        (args.output / "summary.md").write_text(summary, encoding="utf-8")
        (args.output / "order.svg").write_text(order_chart(details), encoding="utf-8")
        write_details(args.output, details)
        save_e5(args.output / "e5.tsv", data, neural)
    print(summary, end="")


if __name__ == "__main__":
    main()
