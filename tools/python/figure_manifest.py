"""赛题要求：每题配图恰好 5 张（固定文件名与顺序）。"""
from __future__ import annotations

from pathlib import Path

from paths import FIGURES

FIGURES_PER_TASK = 5

TASK_FIGURE_NAMES: dict[int, list[str]] = {
    1: [
        "task1_hangdang_heatmap.png",
        "task1_hangdang_bar.png",
        "task1_hangdang_pie.png",
        "task1_era_stacked.png",
        "task1_labeled_ratio.png",
    ],
    2: [
        "task2_network.png",
        "task2_genre_counts.png",
        "task2_degree_hist.png",
        "task2_top_nodes.png",
        "task2_link_weights.png",
    ],
    3: [
        "task3_themes.png",
        "task3_theme_pairs.png",
        "task3_theme_pie.png",
        "task3_theme_by_genre.png",
        "task3_pair_bars.png",
    ],
    4: [
        "task4_narrative_density.png",
        "task4_segment_hist.png",
        "task4_char_count_hist.png",
        "task4_narrative_box.png",
        "task4_segments_vs_chars.png",
    ],
    5: [
        "task5_system_screenshot.png",
        "task5_panel_overview.png",
        "task5_panel_network.png",
        "task5_panel_themes.png",
        "task5_panel_narrative.png",
    ],
}


def figures_for_task(task_no: int) -> list[Path]:
    names = TASK_FIGURE_NAMES.get(task_no, [])
    return [FIGURES / n for n in names[:FIGURES_PER_TASK]]


def existing_figures_for_task(task_no: int) -> list[Path]:
    return [p for p in figures_for_task(task_no) if p.is_file()]
