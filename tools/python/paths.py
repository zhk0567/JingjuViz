"""Project paths — all under JingjuViz root."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
DATA_RAW = DATA / "raw"
DATA_PARSED = DATA / "parsed"
DATA_DERIVED = DATA / "derived"
PUBLIC = ROOT / "public"
PUBLIC_DATA = PUBLIC / "data"
DOCS = ROOT / "docs"
FIGURES = DOCS / "figures"
REPORT = DOCS / "report"
SUBMISSION = DOCS / "submission"
PY = ROOT / "tools" / "python"

# Dataset shipped with contest (Chinese folder name)
DATASET_ROOT = ROOT / "赛题1-I京剧数据集"
ZIP_DIR = DATASET_ROOT / "京剧剧本"
CATALOG_CSV = DATA / "plays_catalog.csv"
PLAYS_JSONL = DATA_PARSED / "plays.jsonl"
MANIFEST_JSON = PUBLIC_DATA / "manifest.json"
DASHBOARD_JSON = PUBLIC_DATA / "dashboard.json"

ANSWER_SHEET = ROOT / "1-I_answerSheet.docx"
