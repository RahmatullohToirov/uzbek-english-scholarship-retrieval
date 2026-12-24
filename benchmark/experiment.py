"""Run all four directions and preserve the full neural score matrix for replay."""

import csv
import math

from .data import DIRECTIONS
from .metrics import average, evaluate, score_groups
from .model_files import REVISION
from .retrieval import BM25, E5, trigrams, words

LEXICAL = {"Word BM25": words, "Trigram BM25": trigrams}
DENSE = "E5 small int8"


def inputs(data, qlang, dlang):
    queries = {qid: q[qlang] for qid, q in data.queries.items()}
    docs = {did: d[dlang] for did, d in data.docs.items()}
    return queries, docs


def run_e5(data):
    model = E5()
    scores = {}
    indexes = {}
    for qlang, dlang in DIRECTIONS:
        queries, docs = inputs(data, qlang, dlang)
        if dlang not in indexes:
            indexes[dlang] = model.index(docs)
        for qid, text in queries.items():
            scores[qlang, dlang, qid] = model.score(text, indexes[dlang])
    return scores


def save_e5(path, data, scores):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["dataset_sha256", "model_revision", "query_lang", "doc_lang", "id", *data.docs])
        for key, row in scores.items():
            writer.writerow([data.digest, REVISION, *key, *(row[doc] for doc in data.docs)])


def load_e5(path, data):
    scores = {}
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle, delimiter="\t")
        header = ["dataset_sha256", "model_revision", "query_lang", "doc_lang", "id", *data.docs]
        if next(reader, None) != header:
            raise ValueError("Incompatible E5 score header")
        for row in reader:
            if len(row) != len(header) or row[:2] != [data.digest, REVISION]:
                raise ValueError("Mismatched dataset, model revision or score count")
            key = tuple(row[2:5])
            values = list(map(float, row[5:]))
            if key in scores or not all(math.isfinite(v) and abs(v) <= 1.00001 for v in values):
                raise ValueError(f"Duplicate or invalid scores for {key}")
            scores[key] = dict(zip(data.docs, values))
    expected = {(q, d, key) for q, d in DIRECTIONS for key in data.queries}
    if set(scores) != expected:
        raise ValueError("Incomplete or unexpected E5 query keys")
    return scores


def experiment(data, neural=None):
    summary, details = {}, []
    for qlang, dlang in DIRECTIONS:
        queries, docs = inputs(data, qlang, dlang)
        systems = {name: BM25(docs, tokenize) for name, tokenize in LEXICAL.items()}
        if neural is not None:
            systems[DENSE] = None
        for name, system in systems.items():
            rows = []
            for qid, text in queries.items():
                scores = (system.score(text) if system is not None
                          else neural[qlang, dlang, qid])
                metrics = evaluate(scores, data.relevant[qid])
                rows.append(metrics)
                details.append({
                    "query_lang": qlang, "doc_lang": dlang, "system": name, "id": qid,
                    "top_tie_group": ",".join(score_groups(scores)[0]),
                    **metrics,
                })
            summary[qlang, dlang, name] = average(rows)
    return summary, details
