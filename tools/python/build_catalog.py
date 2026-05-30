"""Build plays_catalog.csv from zip archives."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import csv
import zipfile
from pathlib import Path

from paths import CATALOG_CSV, DATA, ZIP_DIR
from opera_parser import infer_collection_id


def main() -> int:
    if not ZIP_DIR.is_dir():
        print(f"Missing dataset: {ZIP_DIR}")
        return 1

    DATA.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, str]] = []

    for zpath in sorted(ZIP_DIR.glob("*.zip")):
        coll = infer_collection_id(zpath.stem)
        with zipfile.ZipFile(zpath) as zf:
            for info in zf.infolist():
                if not info.filename.lower().endswith(".pdf"):
                    continue
                pdf_name = Path(info.filename).name
                stem = Path(pdf_name).stem
                play_id = f"{zpath.stem}_{stem}"
                rows.append({
                    "play_id": play_id,
                    "title": stem.split("_", 1)[-1] if "_" in stem else stem,
                    "zip_name": zpath.name,
                    "zip_stem": zpath.stem,
                    "collection_id": coll,
                    "pdf_path_in_zip": info.filename,
                    "pdf_name": pdf_name,
                })

    CATALOG_CSV.parent.mkdir(parents=True, exist_ok=True)
    with CATALOG_CSV.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else [])
        w.writeheader()
        w.writerows(rows)

    print(f"Catalog: {len(rows)} plays -> {CATALOG_CSV}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
