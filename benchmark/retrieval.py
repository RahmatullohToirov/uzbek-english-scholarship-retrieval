"""Zero-training retrievers. Scores are keyed by document id."""

import math
import re
import unicodedata
from collections import Counter
from functools import lru_cache

# Uzbek Latin uses both modifier letters (Oʻ, Gʻ, maʼno) and typographic variants.
APOSTROPHES = str.maketrans({char: "'" for char in "‘’ʻʼ`´＇"})


def words(text):
    normalized = unicodedata.normalize("NFC", text).casefold().translate(APOSTROPHES)
    return re.findall(r"[^\W_]+(?:'[^\W_]+)*", normalized)


def trigrams(text):
    for word in words(text):
        padded = f"^{word}$"
        for start in range(len(padded) - 2):
            yield padded[start : start + 3]


class BM25:
    def __init__(self, passages, tokenize=words, k1=1.2, b=0.75):
        self.tokenize = tokenize
        self.k1 = k1
        self.b = b
        self.counts = {key: Counter(tokenize(text)) for key, text in passages.items()}
        self.length = {key: sum(counts.values()) for key, counts in self.counts.items()}
        self.avg = sum(self.length.values()) / len(passages) or 1
        df = Counter(term for counts in self.counts.values() for term in counts)
        self.idf = {
            t: math.log1p((len(passages) - f + 0.5) / (f + 0.5)) for t, f in df.items()
        }

    def score(self, text):
        terms = sorted(set(self.tokenize(text)) & self.idf.keys())
        scores = {}
        for key, counts in self.counts.items():
            norm = self.k1 * (1 - self.b + self.b * self.length[key] / self.avg)
            scores[key] = sum(
                self.idf[t] * counts[t] * (self.k1 + 1) / (counts[t] + norm)
                for t in terms
            )
        return scores


class E5:
    """Quantized multilingual E5. Process one sequence at a time to avoid padding."""

    def __init__(self):
        try:
            import numpy as np
            import onnxruntime as ort
            from tokenizers import Tokenizer
        except ImportError as error:
            raise SystemExit(
                "Install dependencies from requirements-e5.txt first."
            ) from error

        from .model_files import model_files

        tokenizer, weights = model_files()
        # Reuse the same question vector across passage views within one run.
        self.query_vector = lru_cache(maxsize=512)(
            lambda text: self.encode("query: " + text)
        )
        self.np = np
        self.tokenizer = Tokenizer.from_file(str(tokenizer))
        self.tokenizer.no_padding()
        self.tokenizer.enable_truncation(max_length=512)
        options = ort.SessionOptions()
        options.intra_op_num_threads = 1
        self.session = ort.InferenceSession(
            str(weights), sess_options=options, providers=["CPUExecutionProvider"]
        )

    def encode(self, text):
        np = self.np
        encoded = self.tokenizer.encode(text)
        inputs = {
            "input_ids": np.array([encoded.ids], dtype=np.int64),
            "attention_mask": np.array([encoded.attention_mask], dtype=np.int64),
            "token_type_ids": np.array([encoded.type_ids], dtype=np.int64),
        }
        hidden = self.session.run(["last_hidden_state"], inputs)[0][0]
        pooled = hidden.mean(axis=0)
        return pooled / np.linalg.norm(pooled)

    def index(self, passages):
        return {key: self.encode("passage: " + text) for key, text in passages.items()}

    def score(self, text, index):
        query = self.query_vector(text)
        return {key: float(vector @ query) for key, vector in index.items()}
