"""Fetch only the tokenizer and quantized ONNX weights. No remote Python code."""

import hashlib
import shutil
import tempfile
import urllib.request
from pathlib import Path

REVISION = "761b726dd34fb83930e26aab4e9ac3899aa1fa78"
BASE = f"https://huggingface.co/Xenova/multilingual-e5-small/resolve/{REVISION}"
CACHE = Path(__file__).resolve().parents[1] / ".models" / REVISION
FILES = {
    "tokenizer.json": "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39",
    "onnx/model_quantized.onnx": "f80102d3f2a1229f387d3c81909990d8945513e347b0eab049f7de3c6f98c193",
}


def valid(path, expected):
    if not path.is_file():
        return False
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest() == expected


def model_files(download=False):
    paths = []
    for name, checksum in FILES.items():
        target = CACHE / name
        paths.append(target)
        if valid(target, checksum):
            continue
        if not download:
            raise SystemExit(
                "Missing or invalid model files. Run python -m benchmark.model_files"
            )
        target.parent.mkdir(parents=True, exist_ok=True)
        print(f"Downloading {name}", flush=True)
        with tempfile.TemporaryDirectory(dir=target.parent) as folder:
            temp = Path(folder) / "download"
            with (
                urllib.request.urlopen(f"{BASE}/{name}", timeout=120) as src,
                temp.open("wb") as dst,
            ):
                shutil.copyfileobj(src, dst)
            if not valid(temp, checksum):
                raise ValueError(f"Checksum mismatch for {name}")
            temp.replace(target)
    return paths


if __name__ == "__main__":
    model_files(download=True)
    print("Model files verified.")
