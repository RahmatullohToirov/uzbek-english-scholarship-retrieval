"""Command line entry point for experiments and interactive lookups."""

import argparse
from pathlib import Path

from .data import LANGUAGES, load
from .experiment import experiment, load_e5, run_e5, save_e5
from .metrics import score_groups
from .orthography import latinize
from .report import table, write_report
from .retrieval import BM25, E5, trigrams, words


def search(data, args):
    docs = {key: row[args.corpus] for key, row in data.docs.items()}
    if args.system == "e5":
        model = E5()
        scores = model.score(args.text, model.index(docs))
    else:
        tokenize = words if args.system == "word" else trigrams
        scores = BM25(docs, tokenize).score(args.text)
        if not any(scores.values()):
            print("No lexical matches. Try a different query or use --system e5.")
            return
    rank = 1
    for group in score_groups(scores):
        if rank > args.limit or (args.system != "e5" and scores[group[0]] == 0):
            break
        for key in group:
            row = data.docs[key]
            print(f"{rank}. {row['name']} ({scores[key]:.4f})")
            print(f"   {docs[key]}\n   {row['source']}\n")
        rank += len(group)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser(
        "evaluate", help="Run lexical baselines and optionally E5"
    )
    choice = run.add_mutually_exclusive_group()
    choice.add_argument(
        "--e5", action="store_true", help="Run fresh E5 inference on CPU"
    )
    choice.add_argument("--replay", type=Path, help="Load a saved E5 score matrix")
    run.add_argument("--output", type=Path, help="Write reports to a directory")
    lookup = commands.add_parser("search", help="Search the pilot corpus")
    lookup.add_argument("text", help="A question in Uzbek or English")
    lookup.add_argument("--corpus", choices=LANGUAGES, default="en")
    lookup.add_argument(
        "--system", choices=("word", "trigram", "e5"), default="trigram"
    )
    lookup.add_argument(
        "--latinize",
        action="store_true",
        help="Convert Uzbek Cyrillic input to Latin before search",
    )
    lookup.add_argument(
        "--limit", type=int, default=3, help="Last rank to show, including ties"
    )
    args = parser.parse_args()
    data = load()
    if args.command == "search":
        if args.limit < 1 or not args.text.strip():
            parser.error("Provide a nonempty query and a positive limit")
        if args.latinize:
            args.text = latinize(args.text)
        search(data, args)
        return

    neural = None
    if args.e5:
        neural = run_e5(data)
    elif args.replay:
        neural = load_e5(args.replay, data)
    summary, details = experiment(data, neural)
    if args.output:
        write_report(args.output, summary, details)
        if args.e5:
            save_e5(args.output / "e5.tsv", data, neural)
    print(table(summary, details), end="")


if __name__ == "__main__":
    main()
