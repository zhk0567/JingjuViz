"""Build answer blocks for official docx."""
from __future__ import annotations

from export_report import CHAR_LIMIT, _char_count, _trim_to_limit
from figure_manifest import FIGURES_PER_TASK, figures_for_task
from paths import REPORT


def _read_report(name: str) -> str:
    p = REPORT / name
    if not p.is_file():
        return ""
    text = p.read_text(encoding="utf-8").strip()
    import re

    text = re.sub(r"^#+\s*", "", text, count=1).strip()
    if _char_count(text) > CHAR_LIMIT:
        text = _trim_to_limit(text)
    return text


def _append_figures(blocks: list, task_no: int) -> None:
    from docx_insert import Figure

    for f in figures_for_task(task_no)[:FIGURES_PER_TASK]:
        if f.is_file():
            blocks.append(Figure(f, width_in=5.5))


def task1_blocks() -> list:
    from docx_insert import ParagraphBlock

    blocks = [ParagraphBlock(_read_report("task1_hangdang.md"))]
    _append_figures(blocks, 1)
    return blocks


def task2_blocks() -> list:
    from docx_insert import ParagraphBlock

    blocks = [ParagraphBlock(_read_report("task2_network.md"))]
    _append_figures(blocks, 2)
    return blocks


def task3_blocks() -> list:
    from docx_insert import ParagraphBlock

    blocks = [ParagraphBlock(_read_report("task3_themes.md"))]
    _append_figures(blocks, 3)
    return blocks


def task4_blocks() -> list:
    from docx_insert import ParagraphBlock

    blocks = [ParagraphBlock(_read_report("task4_narrative.md"))]
    _append_figures(blocks, 4)
    return blocks


def task5_blocks() -> list:
    from docx_insert import ParagraphBlock

    blocks = [ParagraphBlock(_read_report("task5_system.md"))]
    _append_figures(blocks, 5)
    return blocks


TASK_BUILDERS = [
    task1_blocks,
    task2_blocks,
    task3_blocks,
    task4_blocks,
    task5_blocks,
]
