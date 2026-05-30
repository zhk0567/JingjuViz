"""Build task2 creative interpretation PDF (<10MB)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from paths import DASHBOARD_JSON, FIGURES, SUBMISSION
import json


def main() -> int:
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
    except ImportError:
        print("pip install reportlab for PDF export")
        return 1

    n = 0
    if DASHBOARD_JSON.is_file():
        n = json.loads(DASHBOARD_JSON.read_text(encoding="utf-8")).get("summary", {}).get("play_count", 0)

    SUBMISSION.mkdir(parents=True, exist_ok=True)
    out = SUBMISSION / "task2_creative.pdf"
    c = canvas.Canvas(str(out), pagesize=A4)
    w, h = A4

    font = "Helvetica"
    for fp in [
        Path(r"C:\Windows\Fonts\msyh.ttc"),
        Path(r"C:\Windows\Fonts\simhei.ttf"),
    ]:
        if fp.is_file():
            try:
                pdfmetrics.registerFont(TTFont("CN", str(fp)))
                font = "CN"
                break
            except Exception:
                pass

    y = h - 50
    lines = [
        "戏韵千秋 — 京剧文化的数字传承与智能表达",
        "",
        f"基于 ChinaVis 2026 赛道1-I 数据集，已数字化 {n} 部京剧剧本 PDF，",
        "完成角色清洗、行当推断、关系网络、主题 PMI 与叙事结构分析。",
        "",
        "数字传承：文献单元入库 · 结构化 plays.jsonl · 全库 dashboard.json",
        "智能表达：JingjuViz 交互系统（/app.html）· 创意叙事（/creative.html）",
        "",
        "下图：主题词与行当分布示意（详见 Web 作品）。",
    ]
    c.setFont(font, 13)
    for line in lines:
        c.drawString(48, y, line)
        y -= 24
    imgs = [
        FIGURES / "task3_themes.png",
        FIGURES / "task1_hangdang_pie.png",
        FIGURES / "task2_network.png",
    ]
    y_img = 100
    for i, img in enumerate(imgs):
        if img.is_file():
            c.drawImage(str(img), 48 + (i % 2) * 260, y_img - (i // 2) * 200, width=240, height=150, preserveAspectRatio=True)
    c.save()
    print(f"Task2 PDF: {out} ({out.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
