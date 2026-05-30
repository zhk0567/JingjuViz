"""Export combined 作品说明 Word document."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from docx import Document
from docx.shared import Inches
from figure_manifest import TASK_FIGURE_NAMES, figures_for_task
from paths import REPORT, SUBMISSION

TASK_MD = {
    "task1_hangdang.md": 1,
    "task2_network.md": 2,
    "task3_themes.md": 3,
    "task4_narrative.md": 4,
    "task5_system.md": 5,
}


def main() -> int:
    doc = Document()
    doc.add_heading("JingjuViz 京剧剧本可视分析作品说明", 0)
    doc.add_paragraph(
        "ChinaVis 2026 赛道1-I：任务一「戏韵万象」五题分析 + 任务二「戏韵千秋」创意延展。"
    )
    for md in sorted(REPORT.glob("task*.md")):
        task_no = TASK_MD.get(md.name)
        doc.add_heading(md.stem, level=1)
        doc.add_paragraph(md.read_text(encoding="utf-8").replace("## ", ""))
        if task_no:
            for fig in figures_for_task(task_no):
                if fig.is_file():
                    doc.add_picture(str(fig), width=Inches(5.2))
    SUBMISSION.mkdir(parents=True, exist_ok=True)
    out = SUBMISSION / "JingjuViz_作品说明.docx"
    doc.save(out)
    print(f"Saved {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
