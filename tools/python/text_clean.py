"""PDF text normalization before parsing."""
from __future__ import annotations

import re

RE_URL = re.compile(r"https?://\S+|www\.\S+", re.I)
RE_PAGE = re.compile(r"^\s*[-–—]?\s*\d+\s*[-–—]?\s*$", re.M)
RE_MULTI_SPACE = re.compile(r"[ \t]+")


def normalize_stage_white(text: str) -> str:
    """（同白）/(白) 等保留为舞台标记，不当作角色名。"""
    text = re.sub(r"[（(]\s*同\s*白\s*[）)]", "（同白）", text)
    text = re.sub(r"[（(]\s*白\s*[）)]", "（白）", text)
    return text


def clean_pdf_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = RE_URL.sub("", text)
    text = normalize_stage_white(text)
    lines = []
    for line in text.split("\n"):
        if RE_PAGE.match(line.strip()):
            continue
        if len(line.strip()) < 2 and not line.strip():
            lines.append("")
            continue
        lines.append(RE_MULTI_SPACE.sub(" ", line).strip())
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()
