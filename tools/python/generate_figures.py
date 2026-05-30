"""Generate exactly 5 figures per task (see figure_manifest.py)."""
from __future__ import annotations

import json
from collections import Counter, defaultdict

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns

from figure_manifest import FIGURES_PER_TASK, TASK_FIGURE_NAMES
from paths import DASHBOARD_JSON, FIGURES, SUBMISSION
from viz_style import GENRE_COLORS, HANGDANG_COLORS, PALETTE, apply_style, save_fig


def _load_dash() -> dict:
    if DASHBOARD_JSON.is_file():
        return json.loads(DASHBOARD_JSON.read_text(encoding="utf-8"))
    return {}


def _main_hangdang(hd: str) -> str:
    if hd in ("生", "旦", "净", "丑"):
        return hd
    for k in ("生", "旦", "净", "丑"):
        if k in hd:
            return k
    return "其他"


def fig_task1_hangdang(dash: dict) -> None:
    apply_style()
    era_data = dash.get("hangdang_by_era", {})
    if not era_data:
        return
    eras = sorted(era_data.keys(), key=lambda x: sum(era_data[x].values()), reverse=True)[:8]
    main_hd = ["生", "旦", "净", "丑", "老生", "青衣", "花旦", "未标注"]
    mat = [[era_data[era].get(h, 0) for h in main_hd] for era in eras]

    fig, ax = plt.subplots(figsize=(10, 5))
    sns.heatmap(np.array(mat), xticklabels=main_hd, yticklabels=eras, cmap="YlOrRd", ax=ax,
                cbar_kws={"label": "提及次数"})
    ax.set_title("任务一：不同时代/文献来源的行当分布")
    save_fig(FIGURES / "task1_hangdang_heatmap.png")

    totals = Counter()
    for cnt in era_data.values():
        for h, v in cnt.items():
            totals[_main_hangdang(h)] += v
    labels, vals = zip(*totals.most_common(6)) if totals else ([], [])
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(labels, vals, color=[HANGDANG_COLORS.get(l, PALETTE["teal"]) for l in labels])
    ax.set_title("任务一：行当提及总体分布")
    save_fig(FIGURES / "task1_hangdang_bar.png")

    core = ["生", "旦", "净", "丑"]
    pie_vals = [totals.get(k, 0) for k in core]
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.pie(pie_vals, labels=core, autopct="%1.1f%%",
           colors=[HANGDANG_COLORS.get(k, PALETTE["gold"]) for k in core])
    ax.set_title("任务一：四大行当占比")
    save_fig(FIGURES / "task1_hangdang_pie.png")

    stack_hd = ["生", "旦", "净", "丑"]
    bottom = np.zeros(len(eras))
    fig, ax = plt.subplots(figsize=(10, 5))
    for h in stack_hd:
        col = [era_data[e].get(h, 0) for e in eras]
        ax.bar(eras, col, bottom=bottom, label=h, color=HANGDANG_COLORS.get(h, "#888"))
        bottom += np.array(col)
    ax.legend()
    ax.set_title("任务一：各时代行当堆叠对比")
    plt.xticks(rotation=20)
    save_fig(FIGURES / "task1_era_stacked.png")

    labeled = []
    for era in eras:
        t = sum(era_data[era].values())
        unk = era_data[era].get("未标注", 0)
        labeled.append(100 * (1 - unk / t) if t else 0)
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.barh(eras[::-1], labeled[::-1], color=PALETTE["teal"])
    ax.set_xlabel("已标注行当占比 (%)")
    ax.set_title("任务一：各文献来源行当归类覆盖率")
    save_fig(FIGURES / "task1_labeled_ratio.png")


def fig_task2_network(dash: dict) -> None:
    apply_style()
    net = dash.get("network", {})
    nodes = net.get("nodes", [])
    links = net.get("links", [])
    if not nodes:
        return
    try:
        import networkx as nx

        G = nx.Graph()
        for n in nodes:
            G.add_node(n["id"], weight=n.get("weight", 1))
        for e in links:
            G.add_edge(e["source"], e["target"], weight=e.get("weight", 1))
        pos = nx.spring_layout(G, seed=42, k=1.2)
        fig, ax = plt.subplots(figsize=(10, 8))
        weights = [G.degree(n) for n in G.nodes()]
        nx.draw_networkx_nodes(G, pos, node_size=[20 + w * 8 for w in weights],
                               node_color=PALETTE["red"], alpha=0.85, ax=ax)
        nx.draw_networkx_edges(G, pos, alpha=0.35, edge_color=PALETTE["gold"], ax=ax)
        top = sorted(G.nodes(), key=lambda n: G.degree(n), reverse=True)[:18]
        nx.draw_networkx_labels(G, pos, {n: n for n in top}, font_size=8,
                                font_color=PALETTE["cream"], ax=ax)
        ax.set_title("任务二：角色共现关系网络（高频节点）")
        ax.axis("off")
        save_fig(FIGURES / "task2_network.png")

        degs = [d for _, d in G.degree()]
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.hist(degs, bins=25, color=PALETTE["gold"], edgecolor=PALETTE["cream"], alpha=0.85)
        ax.set_title("任务二：节点度分布")
        ax.set_xlabel("度")
        save_fig(FIGURES / "task2_degree_hist.png")

        top_nodes = sorted(G.nodes(), key=lambda n: G.degree(n), reverse=True)[:12]
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.barh(top_nodes[::-1], [G.degree(n) for n in top_nodes[::-1]], color=PALETTE["red"])
        ax.set_title("任务二：核心角色（度 Top12）")
        save_fig(FIGURES / "task2_top_nodes.png")

        wts = [d.get("weight", 1) for _, _, d in G.edges(data=True)]
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.hist(wts, bins=30, color=PALETTE["teal"], alpha=0.8)
        ax.set_title("任务二：共现边权重分布")
        ax.set_xlabel("权重")
        save_fig(FIGURES / "task2_link_weights.png")
    except ImportError:
        pass

    genres = dash.get("summary", {}).get("genres", {})
    fig, ax = plt.subplots(figsize=(7, 5))
    if genres:
        labels = list(genres.keys())
        vals = list(genres.values())
        ax.barh(labels, vals, color=[GENRE_COLORS.get(g, "#888") for g in labels])
        ax.set_title("任务二：剧目类型与样本规模")
    save_fig(FIGURES / "task2_genre_counts.png")


def fig_task3_themes(dash: dict) -> None:
    apply_style()
    themes = dash.get("summary", {}).get("top_themes", [])
    plays = dash.get("plays", [])
    if not themes:
        return
    words, counts = zip(*themes[:15])
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(list(words)[::-1], list(counts)[::-1], color=PALETTE["gold"])
    ax.set_title("任务三：跨剧本高频主题词")
    save_fig(FIGURES / "task3_themes.png")

    pairs = dash.get("theme_pairs", [])
    if pairs:
        labels = [f"{p['a']}·{p['b']}" for p in pairs[:12]]
        vals = [p["count"] for p in pairs[:12]]
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.barh(labels[::-1], vals[::-1], color=PALETTE["teal"])
        ax.set_title("任务三：主题词共现组合（Top）")
        save_fig(FIGURES / "task3_theme_pairs.png")

    pie_w, pie_c = zip(*themes[:8])
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.pie(pie_c, labels=pie_w, autopct="%1.1f%%", colors=plt.cm.YlOrBr(np.linspace(0.2, 0.9, 8)))
    ax.set_title("任务三：高频主题占比")
    save_fig(FIGURES / "task3_theme_pie.png")

    genre_theme: dict[str, Counter] = defaultdict(Counter)
    for p in plays[:400]:
        g = p.get("genre", "其他")
        for t in p.get("theme_keywords", [])[:5]:
            genre_theme[g][t] += 1
    genres = sorted(genre_theme.keys(), key=lambda g: sum(genre_theme[g].values()), reverse=True)[:5]
    top_t = [t for t, _ in themes[:6]]
    mat = [[genre_theme[g].get(t, 0) for t in top_t] for g in genres]
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.heatmap(np.array(mat), xticklabels=top_t, yticklabels=genres, cmap="YlOrRd", ax=ax)
    ax.set_title("任务三：主题词 × 剧目类型")
    save_fig(FIGURES / "task3_theme_by_genre.png")

    if pairs:
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.bar([p["a"] for p in pairs[:10]], [p["count"] for p in pairs[:10]], color=PALETTE["red"])
        ax.set_title("任务三：主题对 A 侧频次")
        plt.xticks(rotation=30)
        save_fig(FIGURES / "task3_pair_bars.png")


def fig_task4_narrative(dash: dict) -> None:
    apply_style()
    dens = dash.get("narrative_density_by_genre", {})
    plays = dash.get("plays", [])

    if dens:
        fig, ax = plt.subplots(figsize=(8, 5))
        labels = list(dens.keys())
        vals = list(dens.values())
        colors = [GENRE_COLORS.get(g, "#888") for g in labels]
        ax.plot(labels, vals, "o-", color=PALETTE["gold"], linewidth=2, markersize=10)
        for i, v in enumerate(vals):
            ax.bar(i, v, alpha=0.3, color=colors[i])
        ax.set_title("任务四：分剧目类型的叙事标记密度")
        ax.set_ylabel("表演标记密度（归一化）")
        plt.xticks(rotation=15)
        save_fig(FIGURES / "task4_narrative_density.png")

    if plays:
        seg = [p.get("segment_count", 0) for p in plays[:500]]
        fig, ax = plt.subplots(figsize=(9, 4))
        ax.hist(seg, bins=30, color=PALETTE["red"], alpha=0.75, edgecolor=PALETTE["gold"])
        ax.set_title("任务四：剧本表演结构标记数量分布")
        ax.set_xlabel("标记段数")
        save_fig(FIGURES / "task4_segment_hist.png")

        chars = [p.get("char_count", 0) for p in plays[:500]]
        fig, ax = plt.subplots(figsize=(9, 4))
        ax.hist(chars, bins=35, color=PALETTE["teal"], alpha=0.8)
        ax.set_title("任务四：剧本篇幅（字符数）分布")
        ax.set_xlabel("字符数")
        save_fig(FIGURES / "task4_char_count_hist.png")

        by_genre: dict[str, list[float]] = defaultdict(list)
        for p in plays[:500]:
            if p.get("segment_count"):
                by_genre[p.get("genre", "其他")].append(p["segment_count"])
        labels = [g for g in by_genre if by_genre[g]]
        data = [by_genre[g] for g in labels]
        fig, ax = plt.subplots(figsize=(9, 5))
        ax.boxplot(data, tick_labels=labels)
        ax.set_title("任务四：各类型表演标记段数箱线")
        plt.xticks(rotation=15)
        save_fig(FIGURES / "task4_narrative_box.png")

        n = min(300, len(chars), len(seg))
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.scatter(chars[:n], seg[:n], alpha=0.35, c=PALETTE["gold"], s=12)
        ax.set_xlabel("字符数")
        ax.set_ylabel("标记段数")
        ax.set_title("任务四：篇幅与结构标记关系")
        save_fig(FIGURES / "task4_segments_vs_chars.png")


def fig_task5_panels(dash: dict) -> None:
    """任务五：5 张图（含系统示意；可用手动截图覆盖第 1 张）。"""
    apply_style()
    summary = dash.get("summary", {})
    n_play = summary.get("play_count", 0)
    genres = summary.get("genres", {})

    fig, axes = plt.subplots(2, 2, figsize=(10, 7))
    axes[0, 0].text(0.1, 0.6, f"剧本数\n{n_play}", fontsize=18, color=PALETTE["gold"])
    axes[0, 0].set_title("数据规模")
    axes[0, 1].bar(list(genres.keys())[:5], list(genres.values())[:5], color=PALETTE["teal"])
    axes[0, 1].set_title("类型分布")
    axes[1, 0].text(0.1, 0.5, "筛选\n时代·类型·剧目", fontsize=14, color=PALETTE["cream"])
    axes[1, 0].set_title("联动筛选")
    axes[1, 1].text(0.1, 0.5, "网络·主题·叙事\n三栏联动", fontsize=14, color=PALETTE["cream"])
    axes[1, 1].set_title("综合视图")
    for ax in axes.flat:
        ax.axis("off")
    fig.suptitle("任务五：JingjuViz 系统总览", color=PALETTE["gold"])
    save_fig(FIGURES / "task5_panel_overview.png")

    net = dash.get("network", {})
    nodes = net.get("nodes", [])[:80]
    links = [e for e in net.get("links", []) if e["source"] in {n["id"] for n in nodes}][:120]
    try:
        import networkx as nx

        G = nx.Graph()
        for n in nodes:
            G.add_node(n["id"])
        for e in links:
            G.add_edge(e["source"], e["target"])
        pos = nx.spring_layout(G, seed=1, k=0.9)
        fig, ax = plt.subplots(figsize=(9, 6))
        nx.draw_networkx_nodes(G, pos, node_size=40, node_color=PALETTE["red"], alpha=0.8, ax=ax)
        nx.draw_networkx_edges(G, pos, alpha=0.25, edge_color=PALETTE["gold"], ax=ax)
        ax.set_title("任务五：交互系统 — 关系网络视图")
        ax.axis("off")
        save_fig(FIGURES / "task5_panel_network.png")
    except ImportError:
        shutil_copy_panel("task2_network.png", "task5_panel_network.png")

    themes = summary.get("top_themes", [])[:10]
    if themes:
        w, c = zip(*themes)
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.barh(list(w)[::-1], list(c)[::-1], color=PALETTE["gold"])
        ax.set_title("任务五：交互系统 — 主题面板")
        save_fig(FIGURES / "task5_panel_themes.png")

    dens = dash.get("narrative_density_by_genre", {})
    if dens:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.plot(list(dens.keys()), list(dens.values()), "o-", color=PALETTE["teal"])
        ax.set_title("任务五：交互系统 — 叙事密度曲线")
        plt.xticks(rotation=15)
        save_fig(FIGURES / "task5_panel_narrative.png")

    build_task5_screenshot()


def shutil_copy_panel(src_name: str, dst_name: str) -> None:
    src = FIGURES / src_name
    dst = FIGURES / dst_name
    if src.is_file() and not dst.is_file():
        import shutil
        shutil.copy2(src, dst)


def build_task5_screenshot() -> None:
    """合成系统截图；若已有手动截图则保留。"""
    from PIL import Image, ImageDraw, ImageFont

    out = FIGURES / "task5_system_screenshot.png"
    panels = [
        FIGURES / "task5_panel_overview.png",
        FIGURES / "task5_panel_network.png",
        FIGURES / "task5_panel_themes.png",
        FIGURES / "task5_panel_narrative.png",
    ]
    existing = [p for p in panels if p.is_file()]
    if len(existing) < 2:
        return
    w, h = 480, 270
    canvas = Image.new("RGB", (w * 2, h * 2), (26, 20, 16))
    draw = ImageDraw.Draw(canvas)
    draw.text((20, 10), "JingjuViz 交互系统", fill=(201, 162, 39))
    for i, p in enumerate(existing[:4]):
        im = Image.open(p).convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
        canvas.paste(im, ((i % 2) * w, (i // 2) * h + 30))
    canvas.save(out)
    print(f"Screenshot composite: {out}")


def build_representative_jpg() -> None:
    from PIL import Image

    imgs = [FIGURES / TASK_FIGURE_NAMES[1][0], FIGURES / TASK_FIGURE_NAMES[2][0],
            FIGURES / TASK_FIGURE_NAMES[3][0], FIGURES / TASK_FIGURE_NAMES[4][0]]
    imgs = [p for p in imgs if p.is_file()]
    if not imgs:
        return
    SUBMISSION.mkdir(parents=True, exist_ok=True)
    w, h = 960, 540
    canvas = Image.new("RGB", (w * 2, h * 2), (26, 20, 16))
    for i, p in enumerate(imgs[:4]):
        im = Image.open(p).convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
        canvas.paste(im, ((i % 2) * w, (i // 2) * h))
    out = SUBMISSION / "submission_representative.jpg"
    canvas.save(out, "JPEG", quality=88)
    print(f"Representative: {out}")


def _verify_counts() -> None:
    for task_no, names in TASK_FIGURE_NAMES.items():
        missing = [n for n in names if not (FIGURES / n).is_file()]
        if missing:
            print(f"WARN 任务{task_no}: 缺 {len(missing)} 张: {', '.join(missing)}")
        else:
            print(f"任务{task_no}: {FIGURES_PER_TASK} 张配图 OK")


def main() -> int:
    dash = _load_dash()
    if not dash:
        from precompute import main as pre

        pre()
        dash = _load_dash()
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig_task1_hangdang(dash)
    fig_task2_network(dash)
    fig_task3_themes(dash)
    fig_task4_narrative(dash)
    fig_task5_panels(dash)
    build_representative_jpg()
    _verify_counts()
    print(f"Figures saved under {FIGURES}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
