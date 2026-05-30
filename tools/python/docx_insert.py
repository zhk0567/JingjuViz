"""Insert paragraphs and images into docx answer areas."""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.shared import Cm, Pt
from docx.text.paragraph import Paragraph


@dataclass
class ParagraphBlock:
    text: str


@dataclass
class Figure:
    path: Path
    width_in: float = 5.0
    caption: str = ""


def count_text_chars(text: str) -> int:
    text = re.sub(r"\s", "", text)
    return len(text)


def insert_paragraph_after(paragraph: Paragraph) -> Paragraph:
    new_p = OxmlElement("w:p")
    paragraph._element.addnext(new_p)
    return Paragraph(new_p, paragraph._parent)


def render_blocks(anchor: Paragraph, doc, blocks: list) -> tuple[Paragraph, int]:
    chars = 0
    for block in blocks:
        if isinstance(block, ParagraphBlock):
            for para_text in block.text.split("\n"):
                para_text = para_text.strip()
                if not para_text:
                    continue
                anchor = insert_paragraph_after(anchor)
                run = anchor.add_run(para_text)
                run.font.name = "宋体"
                run.font.size = Pt(10.5)
                chars += count_text_chars(para_text)
        elif isinstance(block, Figure):
            if not block.path.is_file():
                continue
            if block.caption:
                anchor = insert_paragraph_after(anchor)
                anchor.alignment = WD_ALIGN_PARAGRAPH.CENTER
                r = anchor.add_run(block.caption)
                r.font.size = Pt(10.5)
            pic_p = insert_paragraph_after(anchor)
            pic_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pic_p.add_run().add_picture(str(block.path), width=Cm(block.width_in * 2.54))
            anchor = pic_p
    return anchor, chars
