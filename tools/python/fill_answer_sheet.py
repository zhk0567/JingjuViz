"""Fill official 1-I_answerSheet.docx."""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt
from docx.text.paragraph import Paragraph

from answer_content import TASK_BUILDERS
from export_report import CHAR_LIMIT, CHAR_TARGET, _char_count
from figure_manifest import FIGURES_PER_TASK
from docx_insert import Figure, render_blocks
from paths import ANSWER_SHEET, ROOT, SUBMISSION

ANSWER_MARKER = "（下面是答题区域）"
QUESTION_START = re.compile(r"^\d、")
CHAR_LIMIT = 800
DEFAULT_OUT = SUBMISSION / "1-I_answerSheet_filled.docx"
TEAM_CONFIG = ROOT / "team.json"


def marker_indices(doc: Document) -> list[int]:
    return [i for i, p in enumerate(doc.paragraphs) if ANSWER_MARKER in p.text]


def next_question_index(doc: Document, after: int) -> int:
    for j in range(after + 1, len(doc.paragraphs)):
        if QUESTION_START.match(doc.paragraphs[j].text.strip()):
            return j
    return len(doc.paragraphs)


def remove_paragraphs_between(doc: Document, start_exclusive: int, end_exclusive: int) -> None:
    if end_exclusive <= start_exclusive + 1:
        return
    for j in range(end_exclusive - 1, start_exclusive, -1):
        el = doc.paragraphs[j]._element
        el.getparent().remove(el)


def apply_team_config(doc: Document, config: dict) -> None:
    mapping = {
        "参赛队名称：": "team_name",
        "团队成员：": "member_line_1",
        "使用的分析工具": "tools_used",
        "共计耗费时间": "person_days",
        "本次比赛结束后": "allow_publish",
    }
    for para in doc.paragraphs:
        t = para.text.strip()
        for prefix, key in mapping.items():
            if t.startswith(prefix) and config.get(key):
                if prefix == "本次比赛结束后":
                    para.text = f"本次比赛结束后，我们是否可以在网络上公布该答卷与视频（是或否）：{config['allow_publish']}"
                elif prefix == "共计耗费时间":
                    para.text = f"共计耗费时间（人天）： {config['person_days']}"
                elif prefix == "使用的分析工具":
                    para.text = (
                        "使用的分析工具或开发工具（如果使用了自己研发的软件或工具请具体说明）："
                        + config["tools_used"]
                    )
                else:
                    para.text = prefix + config[key]
        if t.startswith("团队成员是否与") and config.get("consistent_with_registration"):
            para.text = f"团队成员是否与报名表一致（是或否）：{config['consistent_with_registration']}"
        if t.startswith("是否学生队") and config.get("student_team"):
            para.text = f"是否学生队（是或否）：\t{config['student_team']}"


def fill_answer_region(doc: Document, task_index: int) -> tuple[int, int]:
    markers = marker_indices(doc)
    if task_index >= len(markers):
        raise IndexError(f"任务{task_index + 1}：未找到答题区域")
    marker_idx = markers[task_index]
    end_idx = next_question_index(doc, marker_idx)
    remove_paragraphs_between(doc, marker_idx, end_idx)
    marker_para = doc.paragraphs[marker_idx]
    blocks = TASK_BUILDERS[task_index]()
    _, chars = render_blocks(marker_para, doc, blocks)
    n_fig = sum(1 for b in blocks if isinstance(b, Figure))
    return chars, n_fig


def main() -> int:
    if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    if not ANSWER_SHEET.is_file():
        print(f"Missing {ANSWER_SHEET}")
        return 1

    SUBMISSION.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ANSWER_SHEET, DEFAULT_OUT)
    doc = Document(str(DEFAULT_OUT))

    if TEAM_CONFIG.is_file():
        apply_team_config(doc, json.loads(TEAM_CONFIG.read_text(encoding="utf-8")))

    for i in range(len(TASK_BUILDERS)):
        chars, n_img = fill_answer_region(doc, i)
        img_flag = "OK" if n_img == FIGURES_PER_TASK else f"图WARN(应为{FIGURES_PER_TASK})"
        txt_flag = "OK" if CHAR_TARGET - 15 <= chars <= CHAR_LIMIT else f"字WARN(目标{CHAR_TARGET})"
        print(f"任务{i+1}: {chars} 字 [{txt_flag}], {n_img} 图 [{img_flag}]")

    doc.save(DEFAULT_OUT)
    print(f"Saved {DEFAULT_OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
