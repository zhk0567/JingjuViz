"""Matplotlib style — Peking opera palette."""
from __future__ import annotations

import matplotlib as mpl
import matplotlib.pyplot as plt

PALETTE = {
    "bg": "#1a1410",
    "panel": "#2a2018",
    "gold": "#c9a227",
    "red": "#b83232",
    "cream": "#f5e6c8",
    "teal": "#3d6b6b",
    "purple": "#6b4c7a",
}
GENRE_COLORS = {
    "历史戏": "#b83232",
    "公案戏": "#3d6b6b",
    "家庭戏": "#c9a227",
    "神话戏": "#6b4c7a",
    "其他": "#8a7a6a",
}
HANGDANG_COLORS = {
    "生": "#4a7ab8", "旦": "#d45a7a", "净": "#2d8a5c", "丑": "#c9a227",
    "老生": "#3a6a98", "小生": "#6a9ad8", "青衣": "#e87a9a", "花旦": "#f0a0b8",
    "未标注": "#666666",
}


def apply_style() -> None:
    mpl.rcParams.update({
        "figure.facecolor": PALETTE["bg"],
        "axes.facecolor": PALETTE["panel"],
        "axes.edgecolor": PALETTE["gold"],
        "axes.labelcolor": PALETTE["cream"],
        "text.color": PALETTE["cream"],
        "xtick.color": PALETTE["cream"],
        "ytick.color": PALETTE["cream"],
        "grid.color": "#443830",
        "font.sans-serif": ["Microsoft YaHei", "SimHei", "DejaVu Sans"],
        "axes.unicode_minus": False,
    })


def save_fig(path, dpi: int = 150) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(path, dpi=dpi, bbox_inches="tight", facecolor=PALETTE["bg"])
    plt.close()
