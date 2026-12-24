"""Do rankings switch when a single requirement in a question changes?"""

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

from .data import DATA, Dataset, _read, load
from .experiment import load_e5, rankings, run_e5, save_e5
from .metrics import score_groups

SOURCE = DATA / "contrasts.tsv"
ROOT = DATA.parent
RESULTS = ROOT / "experiments/contrasts"


def expand(path=SOURCE):
    corpus = load()
    pairs = _read(
        path, "id first second frame_en first_en second_en frame_uz first_uz second_uz"
    )
    queries, targets = {}, {}
    seen = set()
    for i, (key, row) in enumerate(pairs.items(), 1):
        names = {row["first"], row["second"]}
        if (
            key != f"c{i:02}"
            or len(names) != 2
            or names & seen
            or not names <= corpus.docs.keys()
        ):
            raise ValueError("Invalid or reused contrast candidates")
        seen.update(names)
        for lang in ("en", "uz"):
            if (
                row["frame_" + lang].count("{}") != 1
                or row["first_" + lang] == row["second_" + lang]
            ):
                raise ValueError(
                    "A frame must contain one contrast slot and two distinct needs"
                )
        for suffix, side in zip("ab", ("first", "second"), strict=True):
            qid = key + suffix
            queries[qid] = {
                lang: row["frame_" + lang].replace("{}", row[side + "_" + lang])
                for lang in ("en", "uz")
            }
            targets[qid] = {row[side]}
    digest = hashlib.sha256(
        (DATA / "corpus.tsv").read_bytes() + b"\0" + path.read_bytes()
    ).hexdigest()
    return Dataset(corpus.docs, queries, targets, digest)


def compare(scores, target, other):
    groups = score_groups(scores)
    best = groups[0]
    return dict(
        margin=round(scores[target] - scores[other], 10),
        outcome="tie"
        if scores[target] == scores[other]
        else "win"
        if scores[target] > scores[other]
        else "loss",
        first=best == (target,),
        top=",".join(sorted(best)),
    )


def analyze(data, neural):
    details = []
    grouped = defaultdict(lambda: defaultdict(list))
    for qlang, dlang, system, qid, scores in rankings(data, neural):
        pair = qid[:-1]
        alternate = pair + ("b" if qid.endswith("a") else "a")
        (target,) = data.relevant[qid]
        (other,) = data.relevant[alternate]
        result = compare(scores, target, other)
        grouped[qlang, dlang, system][pair].append(result)
        details.append(
            dict(
                query_lang=qlang,
                doc_lang=dlang,
                system=system,
                id=qid,
                target=target,
                foil=other,
                **result,
            )
        )
    stats = []
    for (q, d, system), pairs in grouped.items():
        if any(len(v) != 2 for v in pairs.values()) or len(pairs) * 2 != len(
            data.queries
        ):
            raise ValueError("Missing half of a pair")
        stats.append(
            dict(
                query=q,
                document=d,
                system=system,
                pairs=len(pairs),
                wins=sum(all(r["outcome"] == "win" for r in v) for v in pairs.values()),
                ties=sum(any(r["outcome"] == "tie" for r in v) for v in pairs.values()),
                first=sum(all(r["first"] for r in v) for v in pairs.values()),
            )
        )
    return stats, details


def write_table(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=rows[0].keys(), delimiter="\t", lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(rows)


def build(folder, fresh=False):
    data = expand()
    folder.mkdir(parents=True, exist_ok=True)
    path = RESULTS / "e5.tsv"
    if fresh:
        path = folder / "e5.tsv"
        if path.exists():
            raise ValueError("Choose a fresh output directory for new measurements")
        save_e5(path, data, run_e5(data))
    stats, rows = analyze(data, load_e5(path, data))
    write_table(folder / "rankings.tsv", rows)
    questions = [
        dict(id=k, **v, target=next(iter(data.relevant[k])))
        for k, v in data.queries.items()
    ]
    write_table(folder / "questions.tsv", questions)
    output = [
        "# Can one changed requirement reverse the ranking?",
        "",
        "[Protocol](../contrasts.md) · [40 bilingual questions](questions.tsv) · [Every ranking decision](rankings.tsv) · [E5 scores](e5.tsv)",
        "",
        "Each count is out of 20 pairs. Both questions must rank the intended program above the alternative. A tie on either comparison prevents a win. The last column also requires both targets to rank first without a tie across all 72 documents.",
        "",
        "| Query → document | System | Both beat alternative | Pairs with ties | Both first overall |",
        "|---|---|---:|---:|---:|",
    ]
    for r in stats:
        output.append(
            f"| {r['query']} → {r['document']} | {r['system']} | {r['wins']} | {r['ties']} | {r['first']} |"
        )
    (folder / "summary.md").write_text("\n".join(output) + "\n", encoding="utf-8")
    payload = dict(
        questions=questions,
        rows=rows,
        names={k: v["name"] for k, v in data.docs.items()},
    )
    (folder / "contrasts.js").write_text(
        "const contrasts = "
        + json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        + ";\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--e5", action="store_true", help="Recompute E5 on the local CPU"
    )
    parser.add_argument("--output", type=Path, default=ROOT / "reproduced/contrasts")
    args = parser.parse_args()
    build(args.output, args.e5)
