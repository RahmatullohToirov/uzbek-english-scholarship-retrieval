"""Paired Uzbek query variants. Documents and judgments are never transliterated."""

import hashlib
import json
import re
import unicodedata
from dataclasses import replace

from .data import DATA, _read

CYRILLIC = "uz-Cyrl"
RESTORED = "uz-converted"
CONDITIONS = ("uz", CYRILLIC, RESTORED)
SCRIPT_DIRECTIONS = tuple((q, d) for d in ("uz", "en") for q in CONDITIONS)

# A deliberately small, one-way rule baseline. No lexicon, parallel text or labels.
LETTERS = dict(zip("абвгдежзийклмнопрстуфхцъэқҳ", "abvgdejziyklmnoprstufxsʼeqh"))
LETTERS.update(
    {
        "ч": "ch",
        "ш": "sh",
        "ь": "",
        "ю": "yu",
        "я": "ya",
        "ё": "yo",
        "ғ": "gʻ",
        "ў": "oʻ",
    }
)


def latinize(text):
    """Convert common Uzbek Cyrillic letters. Borrowed names can be ambiguous."""
    text = unicodedata.normalize("NFC", text)
    output = []
    for pos, ch in enumerate(text):
        lower = ch.lower()
        if lower not in LETTERS:
            output.append(ch)
            continue
        before = text[pos - 1] if pos else ""
        after = text[pos + 1 : pos + 2]
        mapped = LETTERS[lower]
        if lower == "е" and (not before.isalpha() or before.lower() in "аеёиоуўэюяъь"):
            mapped = "ye"
        if ch.isupper():
            mapped = (
                mapped.upper()
                if before.isupper() or after.isupper()
                else mapped.capitalize()
            )
        output.append(mapped)
    return "".join(output)


def script_data(data, path=DATA / "uz-cyrl.tsv"):
    variants = _read(path, "id uz-Cyrl")
    if variants.keys() != data.queries.keys():
        raise ValueError("Cyrillic variants must match every pilot intent exactly once")
    questions = {}
    for key, query in data.queries.items():
        cyrl = variants[key][CYRILLIC]
        if not re.search("[А-Яа-яЎўҚқҒғҲҳ]", cyrl) or re.search("[a-zA-Z]", cyrl):
            raise ValueError(f"{key}: expected a Cyrillic-only question")
        questions[key] = {**query, CYRILLIC: cyrl, RESTORED: latinize(cyrl)}
    # Bind replays to the base data and the actual converted strings, including rule changes.
    payload = json.dumps([data.digest, questions], sort_keys=True, ensure_ascii=False)
    return replace(
        data,
        queries=questions,
        directions=SCRIPT_DIRECTIONS,
        digest=hashlib.sha256(payload.encode()).hexdigest(),
    )
