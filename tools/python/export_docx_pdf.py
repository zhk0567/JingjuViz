"""Try export PDF via Word COM on Windows."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from paths import SUBMISSION


def main() -> int:
    docx = SUBMISSION / "JingjuViz_作品说明.docx"
    pdf = SUBMISSION / "JingjuViz_作品说明.pdf"
    if not docx.is_file():
        print("Run export_work_docx.py first")
        return 1
    try:
        import win32com.client

        word = win32com.client.Dispatch("Word.Application")
        word.Visible = False
        doc = word.Documents.Open(str(docx.resolve()))
        doc.SaveAs(str(pdf.resolve()), FileFormat=17)
        doc.Close()
        word.Quit()
        print(f"PDF: {pdf}")
        return 0
    except Exception as e:
        print(f"PDF export skipped: {e}")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
