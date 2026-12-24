"""Package the offline demo, catalog and BEIR conditions from a clean revision."""

import argparse
import csv
import hashlib
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from .bilingual import PASSAGES
from .data import DATA, load, source_catalog
from .exchange import QUERY_LANGS, export

ROOT = DATA.parent
APP = ("index.html", "style.css", "app.js", "search.js", "demo-data.js", "contrasts.js")


def archive(path, revision, files):
    with ZipFile(path, "w") as bundle:
        for name, content in sorted(files.items()):
            # Fixed timestamps and file mode keep local metadata out of the release.
            item = ZipInfo(name)
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            bundle.writestr(item, content, compress_type=ZIP_DEFLATED)
        bundle.writestr(ZipInfo("REVISION.txt"), revision + "\n")
    with ZipFile(path) as bundle:
        if bundle.testzip() or any(
            bundle.read(name) != raw for name, raw in files.items()
        ):
            raise ValueError(f"Invalid archive {path}")


def package(output, revision):
    data = load()
    catalog = source_catalog(data)
    output.mkdir(parents=True, exist_ok=False)
    csv_file = output / "scholarships.csv"
    explorer = output / "explorer-offline.zip"
    beir = output / "beir-pilot.zip"
    with csv_file.open("w", encoding="utf-8-sig", newline="") as stream:
        fields = [
            "id",
            "name",
            "destination",
            "publisher",
            "en",
            "uz",
            "source",
            "checked",
            "edition",
        ]
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for key, row in data.docs.items():
            writer.writerow({"id": key, **row, **catalog[key]})

    shared = {name: (ROOT / name).read_bytes() for name in ("LICENSE", "CITATION.cff")}
    app = {name: (ROOT / "docs" / name).read_bytes() for name in APP}
    archive(explorer, revision, {**shared, **app})
    files = {**shared, "CONTRIBUTING.md": (ROOT / "CONTRIBUTING.md").read_bytes()}
    for name in (
        "README.md",
        "corpus.tsv",
        "sources.tsv",
        "intents.tsv",
        "uz-cyrl.tsv",
        "contrasts.tsv",
    ):
        files["data/" + name] = (DATA / name).read_bytes()
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for query in QUERY_LANGS:
            for view in PASSAGES:
                export(folder / f"{query}-to-{view}", query, view)
        for path in folder.rglob("*"):
            if path.is_file():
                files[path.relative_to(folder).as_posix()] = path.read_bytes()
    archive(beir, revision, files)
    sums = "".join(
        f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}\n"
        for f in (beir, explorer, csv_file)
    )
    (output / "SHA256SUMS.txt").write_text(sums, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="A new directory")
    args = parser.parse_args()
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT):
        parser.error("Package a clean checkout so its revision matches the files.")
    revision = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
    )
    package(args.output, revision.strip())


if __name__ == "__main__":
    main()
