"""Read paired documents and questions. Only body text goes to retrievers."""

import csv
import hashlib
from dataclasses import dataclass
from datetime import date
from urllib.parse import urlsplit
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
LANGUAGES = ("en", "uz")
DIRECTIONS = (("en", "en"), ("uz", "uz"), ("en", "uz"), ("uz", "en"))


@dataclass(frozen=True)
class Dataset:
    docs: dict
    queries: dict
    relevant: dict
    digest: str
    directions: tuple = DIRECTIONS


def _read(path, fields):
    rows = {}
    with path.open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source, delimiter="\t")
        if reader.fieldnames != fields.split():
            raise ValueError(f"{path}: invalid header")
        for item in reader:
            if None in item or not all(
                value and value.strip() for value in item.values()
            ):
                raise ValueError(f"{path}:{reader.line_num}: missing or extra field")
            key = item.pop("id")
            if key in rows:
                raise ValueError(f"{path}: duplicate id {key}")
            rows[key] = item
    if not rows:
        raise ValueError(f"{path}: empty dataset")
    return rows


def load(folder=DATA):
    corpus = folder / "corpus.tsv"
    intents = folder / "intents.tsv"
    docs = _read(corpus, "id name en uz source")
    queries = _read(intents, "id en uz relevant rationale")
    for key, row in docs.items():
        if not row["source"].startswith("https://"):
            raise ValueError(f"{key}: missing HTTPS source")
    relevant = {}
    for key, query in queries.items():
        labels = query.pop("relevant").split(",")
        if len(labels) != len(set(labels)) or not set(labels) <= docs.keys():
            raise ValueError(f"{key}: duplicate or unknown document id")
        relevant[key] = set(labels)
    digest = hashlib.sha256(
        corpus.read_bytes() + b"\0" + intents.read_bytes()
    ).hexdigest()
    return Dataset(docs, queries, relevant, digest)


def source_catalog(data, path=DATA / "sources.tsv"):
    """Display-only metadata. Source names and dates never enter the retrievers."""
    catalog = _read(path, "id destination publisher checked edition")
    if catalog.keys() != data.docs.keys():
        raise ValueError("Source catalog and document IDs must match")
    seen = set()
    for key, meta in catalog.items():
        if meta["edition"] not in {"1", "2"}:
            raise ValueError(f"{key}: invalid edition")
        date.fromisoformat(meta["checked"])
        url = urlsplit(data.docs[key]["source"])
        if url.scheme != "https" or not url.hostname or url.username or url.password:
            raise ValueError(f"{key}: invalid source URL")
        canonical = url._replace(fragment="").geturl().rstrip("/")
        if canonical in seen:
            raise ValueError(f"{key}: duplicate program source")
        seen.add(canonical)
    return catalog
