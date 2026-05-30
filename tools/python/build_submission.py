"""Full submission pipeline."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PY = ROOT / "tools" / "python"


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd))
    subprocess.run(cmd, cwd=ROOT, check=True, shell=sys.platform == "win32")


def main() -> int:
    steps = [
        [sys.executable, str(PY / "build_catalog.py")],
        [sys.executable, str(PY / "parse_pdfs.py"), "--resume"],
        [sys.executable, str(PY / "precompute.py")],
        [sys.executable, str(PY / "generate_figures.py")],
        [sys.executable, str(PY / "export_report.py")],
        [sys.executable, str(PY / "fill_answer_sheet.py")],
        [sys.executable, str(PY / "build_task2_pdf.py")],
        [sys.executable, str(PY / "export_work_docx.py")],
    ]
    for cmd in steps:
        try:
            run(cmd)
        except subprocess.CalledProcessError as e:
            print(f"Step failed: {e}")
            return 1
    r = subprocess.run(
        [sys.executable, str(PY / "validate_pipeline.py")],
        cwd=ROOT,
        shell=sys.platform == "win32",
    )
    if r.returncode != 0:
        return r.returncode
    print("\nSubmission assets under docs/submission/ and docs/figures/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
