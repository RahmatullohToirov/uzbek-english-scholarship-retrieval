"""Generate offline, label-hidden review packets and audit two returned files."""

import argparse
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

from .data import load
from .orthography import CYRILLIC, script_data


def pairs(data):
    """Opaque IDs let a coordinator join shuffled reviews without disclosing answer IDs."""
    return {
        hashlib.sha256(f"{data.digest}/{qid}/{did}".encode()).hexdigest()[:24]: (
            qid,
            did,
        )
        for qid in data.queries
        for did in data.docs
    }


def packet(data, ids, seed):
    selected = set(ids or data.queries)
    if not selected <= data.queries.keys() or (ids and len(ids) != len(selected)):
        raise ValueError("Select unique, known question IDs")
    rng = random.Random(seed)
    groups = {}
    for token, (qid, did) in pairs(data).items():
        if qid not in selected:
            continue
        q, d = data.queries[qid], data.docs[did]
        groups.setdefault(qid, []).append(
            {
                "key": token,
                "question": [q["en"], q["uz"], q[CYRILLIC]],
                "document": [d["en"], d["uz"]],
            }
        )
    blocks = list(groups.values())
    rng.shuffle(blocks)
    for block in blocks:
        rng.shuffle(block)
    return [row for block in blocks for row in block]


def make(data, ids, seed, destination):
    rows = packet(data, ids, seed)
    payload = json.dumps(rows, ensure_ascii=False).replace("<", "\\u003c")
    template = Path(__file__).with_name("review.html").read_text(encoding="utf-8")
    destination.parent.mkdir(exist_ok=True, parents=True)
    with destination.open("x", encoding="utf-8") as out:
        out.write(template.replace("/*PACKET*/", payload))


def read_review(path, mapping):
    rows = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a nonempty list of judgments")
    labels = {}
    for row in rows:
        if not isinstance(row, list) or len(row) != 2:
            raise ValueError("Malformed judgment")
        key, value = row
        if not isinstance(key, str) or key not in mapping or mapping[key] in labels:
            raise ValueError("Unknown, stale or duplicate review item")
        if value not in ("0", "1", "?"):
            raise ValueError("Complete every item with 0, 1 or ?")
        labels[mapping[key]] = value
    return labels


def compare(data, first, second):
    if first.samefile(second):
        raise ValueError("Two separate review files are required")
    mapping = pairs(data)
    a, b = read_review(first, mapping), read_review(second, mapping)
    if a.keys() != b.keys():
        raise ValueError("Reviews must cover the same items")
    if len(a) != len({qid for qid, _ in a}) * len(data.docs):
        raise ValueError(
            "A review must cover the full corpus for every included question"
        )
    counts = Counter()
    audit = []
    for qid, did in sorted(a):
        left, right = a[qid, did], b[qid, did]
        pilot = str(int(did in data.relevant[qid]))
        if "?" not in (left, right):
            counts[left + right] += 1
        if left != right or left != pilot:
            audit.append(
                {"intent": qid, "program": did, "a": left, "b": right, "pilot": pilot}
            )
    n = sum(counts.values())
    agree = counts["11"] + counts["00"]
    left_yes = counts["11"] + counts["10"]
    right_yes = counts["11"] + counts["01"]
    # Scale observed and chance agreement by n² to handle constant marginals exactly.
    expected = left_yes * right_yes + (n - left_yes) * (n - right_yes)
    denominator = n * n - expected
    return {
        "dataset": data.digest,
        "pairs": len(a),
        "both_decisive": n,
        "uncertain": len(a) - n,
        "counts": {key: counts[key] for key in ("00", "01", "10", "11")},
        "agreement": agree / n if n else None,
        "cohen_kappa": (agree * n - expected) / denominator if denominator else None,
        "adjudication_queue": audit,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("make", help="Create a self-contained HTML packet")
    create.add_argument("path", type=Path)
    create.add_argument("--ids", nargs="+", help="Default is all questions")
    create.add_argument("--seed", type=int, required=True, help="Shuffle seed")
    audit = commands.add_parser("compare", help="Print agreement and cases for review")
    audit.add_argument("first", type=Path)
    audit.add_argument("second", type=Path)
    args = parser.parse_args()
    data = script_data(load())
    try:
        if args.command == "make":
            make(data, args.ids, args.seed, args.path)
        else:
            print(json.dumps(compare(data, args.first, args.second), indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
