"""Export one condition in BEIR format and evaluate a complete score mapping."""

import argparse
import json
import math
from pathlib import Path

from .bilingual import PASSAGES, bilingual_data
from .data import LANGUAGES, load
from .experiment import inputs
from .metrics import average, evaluate
from .orthography import CYRILLIC, RESTORED, script_data

QUERY_LANGS = (*LANGUAGES, CYRILLIC, RESTORED)


def write_lines(path, records):
    with path.open("w", encoding="utf-8") as out:
        for record in records:
            out.write(json.dumps(record, ensure_ascii=False) + "\n")


def inputs_for(corpus):
    # Preserve the digest of the original single-language exports.
    return script_data(load()) if corpus in LANGUAGES else bilingual_data()


def export(folder, query, corpus):
    if query not in QUERY_LANGS or corpus not in PASSAGES:
        raise ValueError("Unknown query or passage view")
    data = inputs_for(corpus)
    questions, passages = inputs(data, query, corpus)
    folder.mkdir(parents=True, exist_ok=False)
    write_lines(
        folder / "queries.jsonl",
        ({"_id": key, "text": text} for key, text in questions.items()),
    )
    # Titles are intentionally empty. Display names are outside the retrieval task.
    write_lines(
        folder / "corpus.jsonl",
        ({"_id": key, "title": "", "text": text} for key, text in passages.items()),
    )
    (folder / "qrels").mkdir()
    with (folder / "qrels/test.tsv").open("w", encoding="utf-8") as out:
        out.write("query-id\tcorpus-id\tscore\n")
        for key in questions:
            for did in sorted(data.relevant[key]):
                out.write(f"{key}\t{did}\t1\n")
    manifest = {"dataset": data.digest, "query": query, "corpus": corpus}
    (folder / "condition.json").write_text(
        json.dumps(manifest) + "\n", encoding="utf-8"
    )


def unique(pairs):
    mapping = dict(pairs)
    if len(mapping) != len(pairs):
        raise ValueError("Duplicate JSON key in score file")
    return mapping


def score(folder, path):
    condition = json.loads(
        (folder / "condition.json").read_text(encoding="utf-8"),
        object_pairs_hook=unique,
    )
    if (
        not isinstance(condition, dict)
        or condition.get("query") not in QUERY_LANGS
        or condition.get("corpus") not in PASSAGES
    ):
        raise ValueError("Invalid or stale condition manifest")
    data = inputs_for(condition["corpus"])
    if condition.get("dataset") != data.digest:
        raise ValueError("Invalid or stale condition manifest")
    scores = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    if not isinstance(scores, dict) or scores.keys() != data.queries.keys():
        raise ValueError("Provide all and only the exported query IDs")
    per_query = {}
    for qid in data.queries:
        row = scores[qid]
        if not isinstance(row, dict) or row.keys() != data.docs.keys():
            raise ValueError(
                f"{qid}: provide one score per document, including zero scores"
            )
        if any(
            type(s) not in (int, float) or not math.isfinite(s) for s in row.values()
        ):
            raise ValueError(f"{qid}: expected finite numeric scores")
        per_query[qid] = evaluate(row, data.relevant[qid])
    return {
        "condition": condition,
        "mean": average(per_query.values()),
        "per_query": per_query,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("export", help="Create a new BEIR-format folder")
    create.add_argument("folder", type=Path)
    create.add_argument("--query", choices=QUERY_LANGS, required=True)
    create.add_argument("--corpus", choices=PASSAGES, required=True)
    evaluate_run = commands.add_parser("score", help="Score a BEIR results dictionary")
    evaluate_run.add_argument(
        "folder", type=Path, help="Exported folder with condition.json"
    )
    evaluate_run.add_argument("scores", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "export":
            export(args.folder, args.query, args.corpus)
        else:
            print(json.dumps(score(args.folder, args.scores), indent=2))
    except (OSError, ValueError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
