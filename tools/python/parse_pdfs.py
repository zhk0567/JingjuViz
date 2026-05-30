"""Extract PDF text and write plays.jsonl."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import argparse
import csv
import json
import zipfile

from tqdm import tqdm

from opera_parser import parse_play_record
from paths import CATALOG_CSV, DATA_PARSED, PLAYS_JSONL, ZIP_DIR


def extract_pdf_bytes(zpath: Path, inner_path: str) -> bytes:
    with zipfile.ZipFile(zpath) as zf:
        return zf.read(inner_path)


def pdf_to_text(data: bytes) -> str:
    import fitz

    doc = fitz.open(stream=data, filetype="pdf")
    parts = [page.get_text() for page in doc]
    doc.close()
    return "\n".join(parts)


def load_catalog() -> list[dict[str, str]]:
    if not CATALOG_CSV.is_file():
        from build_catalog import main as build_main

        build_main()
    with CATALOG_CSV.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=0, help="0 = all")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--force", action="store_true", help="re-parse all (ignore resume)")
    args = parser.parse_args()

    rows = load_catalog()
    if args.limit > 0:
        rows = rows[: args.limit]

    DATA_PARSED.mkdir(parents=True, exist_ok=True)
    done: set[str] = set()
    if args.force and PLAYS_JSONL.is_file():
        backup = PLAYS_JSONL.with_suffix(".jsonl.bak")
        PLAYS_JSONL.replace(backup)
        print(f"Backed up -> {backup}")
    if args.resume and not args.force and PLAYS_JSONL.is_file():
        with PLAYS_JSONL.open(encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    done.add(json.loads(line)["play_id"])

    mode = "a" if args.resume and not args.force and PLAYS_JSONL.is_file() else "w"
    n_ok = 0
    with PLAYS_JSONL.open(mode, encoding="utf-8") as out:
        for row in tqdm(rows, desc="parse"):
            pid = row["play_id"]
            if pid in done:
                continue
            zpath = ZIP_DIR / row["zip_name"]
            try:
                raw = extract_pdf_bytes(zpath, row["pdf_path_in_zip"])
                text = pdf_to_text(raw)
                rec = parse_play_record(
                    pid,
                    row["title"],
                    row["zip_name"],
                    row["collection_id"],
                    text,
                )
                rec["text"] = text[:80000]
                out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                n_ok += 1
            except Exception as e:
                tqdm.write(f"skip {pid}: {e}")

    print(f"Parsed {n_ok} plays -> {PLAYS_JSONL}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
