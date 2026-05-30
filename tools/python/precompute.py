"""Aggregate plays.jsonl -> public/data/dashboard.json for frontend."""
from __future__ import annotations

import json
import math
from collections import Counter, defaultdict
from pathlib import Path

from paths import DASHBOARD_JSON, MANIFEST_JSON, PLAYS_JSONL, PUBLIC_DATA
from opera_parser import HANGDANG_MAIN, HANGDANG_SUB
from role_filter import is_valid_character_name

HANGDANG_LABELS = list(HANGDANG_SUB) + list(HANGDANG_MAIN)


def load_plays() -> list[dict]:
    plays = []
    if not PLAYS_JSONL.is_file():
        return plays
    with PLAYS_JSONL.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                plays.append(json.loads(line))
    return plays


def infer_hangdang(char: dict) -> str:
    hd = char.get("hangdang")
    conf = char.get("confidence", 0)
    if hd and conf >= 0.7:
        for label in sorted(HANGDANG_LABELS, key=len, reverse=True):
            if label in hd or hd in label:
                return label
        if hd in HANGDANG_MAIN:
            return hd
    if hd:
        for label in sorted(HANGDANG_LABELS, key=len, reverse=True):
            if label in hd or hd in label:
                return label
    return "未标注"


def play_character_names(play: dict, max_n: int = 25) -> list[str]:
    scored: list[tuple[str, float]] = []
    for c in play.get("characters", []):
        name = c.get("name", "")
        if not is_valid_character_name(name):
            continue
        w = c.get("mentions", 1) * (1.2 if c.get("confidence", 0) >= 0.8 else 1.0)
        scored.append((name, w))
    scored.sort(key=lambda x: -x[1])
    return [n for n, _ in scored[:max_n]]


def build_play_edges(play: dict) -> list[tuple[str, str]]:
    """同剧角色按出场顺序滑动窗口共现（窗口 4）。"""
    names = play_character_names(play, 20)
    if len(names) < 2:
        return []
    edges: list[tuple[str, str]] = []
    window = 4
    for i, a in enumerate(names):
        for b in names[i + 1 : i + 1 + window]:
            if a != b:
                edges.append(tuple(sorted((a, b))))
    return edges


def build_global_network(plays: list[dict], min_weight: int = 2) -> tuple[list[dict], list[dict]]:
    edge_w: Counter[tuple[str, str]] = Counter()
    for p in plays:
        for e in build_play_edges(p):
            edge_w[e] += 1
    links = [
        {"source": a, "target": b, "weight": w}
        for (a, b), w in edge_w.most_common(800)
        if w >= min_weight and is_valid_character_name(a) and is_valid_character_name(b)
    ]
    top_nodes = Counter()
    for e in links:
        top_nodes[e["source"]] += e["weight"]
        top_nodes[e["target"]] += e["weight"]
    focus = {n for n, _ in top_nodes.most_common(80)}
    nodes = [{"id": n, "weight": top_nodes[n]} for n in focus]
    clip_links = [
        e for e in links if e["source"] in focus and e["target"] in focus
    ][:400]
    return nodes, clip_links


def build_ego(play: dict) -> dict:
    names = set(play_character_names(play, 18))
    if not names:
        return {"nodes": [], "links": []}
    edge_c: Counter[tuple[str, str]] = Counter()
    for a, b in build_play_edges(play):
        if a in names and b in names:
            edge_c[tuple(sorted((a, b)))] += 1
    links = [
        {"source": a, "target": b, "weight": w}
        for (a, b), w in edge_c.items()
    ]
    nodes = [
        {"id": n, "weight": sum(e["weight"] for e in links if n in (e["source"], e["target"]))}
        for n in names
    ]
    nodes.sort(key=lambda x: -x["weight"])
    return {"nodes": nodes[:24], "links": links[:40]}


def segment_series(play: dict, bins: int = 24) -> list[float]:
    segs = play.get("performance_segments", [])
    if not segs:
        return []
    counts = [0] * bins
    for s in segs:
        idx = min(bins - 1, int(s.get("position", 0) * bins))
        counts[idx] += 1 + len(s.get("markers", []))
    mx = max(counts) or 1
    return [round(c / mx, 3) for c in counts]


def global_themes_tfidf(plays: list[dict], top_n: int = 30) -> list[tuple[str, float]]:
    df: Counter[str] = Counter()
    tf_per_play: list[Counter[str]] = []
    for p in plays:
        c = Counter(p.get("theme_keywords", []))
        tf_per_play.append(c)
        for w in c:
            df[w] += 1
    n = len(plays) or 1
    scores: Counter[str] = Counter()
    for c in tf_per_play:
        for w, cnt in c.items():
            idf = math.log((n + 1) / (df[w] + 1)) + 1
            scores[w] += cnt * idf
    return [(w, round(s, 2)) for w, s in scores.most_common(top_n)]


def theme_pairs_pmi(plays: list[dict], top_k: int = 25, min_count: int = 8) -> list[dict]:
    pair_c: Counter[tuple[str, str]] = Counter()
    word_c: Counter[str] = Counter()
    for p in plays:
        themes = list(dict.fromkeys(p.get("theme_keywords", [])))[:8]
        for t in themes:
            word_c[t] += 1
        for i, a in enumerate(themes):
            for b in themes[i + 1 :]:
                pair_c[tuple(sorted((a, b)))] += 1
    n = len(plays) or 1
    scored: list[tuple[str, str, float]] = []
    for (a, b), c in pair_c.items():
        if c < min_count:
            continue
        pa, pb = word_c[a] / n, word_c[b] / n
        pab = c / n
        if pa > 0 and pb > 0 and pab > 0:
            pmi = math.log2(pab / (pa * pb))
            if pmi > 0:
                scored.append((a, b, pmi * c))
    scored.sort(key=lambda x: -x[2])
    return [{"a": a, "b": b, "count": int(pair_c[(a, b)])} for a, b, _ in scored[:top_k]]


def main() -> int:
    plays = load_plays()
    PUBLIC_DATA.mkdir(parents=True, exist_ok=True)

    if not plays:
        print("No plays.jsonl — run parse_pdfs.py first")
        dash = {"plays": [], "summary": {"play_count": 0}}
        DASHBOARD_JSON.write_text(json.dumps(dash, ensure_ascii=False, indent=2), encoding="utf-8")
        return 1

    play_summaries = []
    hangdang_by_era: dict[str, Counter] = defaultdict(Counter)
    genre_counts: Counter = Counter()
    narrative_by_genre: dict[str, list[float]] = defaultdict(list)
    labeled_total = 0
    mention_total = 0

    for p in plays:
        genre_counts[p.get("genre", "其他")] += 1
        era = p.get("era", "未知")
        chars_light = []
        for c in p.get("characters", []):
            if not is_valid_character_name(c.get("name", "")):
                continue
            hd = infer_hangdang(c)
            w = c.get("mentions", 1)
            hangdang_by_era[era][hd] += w
            mention_total += w
            if hd != "未标注":
                labeled_total += w
            chars_light.append({
                "name": c.get("name"),
                "hangdang": hd,
                "mentions": w,
            })
        segs = p.get("performance_segments", [])
        if segs:
            narrative_by_genre[p.get("genre", "其他")].append(
                len(segs) / max(p.get("char_count", 1), 1) * 1000
            )
        play_summaries.append({
            "play_id": p["play_id"],
            "title": p["title"],
            "genre": p.get("genre"),
            "era": era,
            "collection_id": p.get("collection_id"),
            "char_count": p.get("char_count", 0),
            "character_count": len(chars_light),
            "segment_count": p.get("segment_count", 0),
            "characters": chars_light[:40],
            "theme_keywords": p.get("theme_keywords", [])[:8],
            "segment_series": segment_series(p),
            "ego_network": build_ego(p),
        })

    nodes, links = build_global_network(plays)
    top_themes = global_themes_tfidf(plays)

    dash = {
        "summary": {
            "play_count": len(plays),
            "total_characters": sum(p["character_count"] for p in play_summaries),
            "genres": dict(genre_counts),
            "top_themes": top_themes,
            "hangdang_labeled_ratio": round(labeled_total / mention_total, 3) if mention_total else 0,
        },
        "hangdang_by_era": {k: dict(v) for k, v in hangdang_by_era.items()},
        "narrative_density_by_genre": {
            k: sum(v) / len(v) if v else 0 for k, v in narrative_by_genre.items()
        },
        "plays": play_summaries,
        "network": {"nodes": nodes, "links": links},
        "theme_pairs": theme_pairs_pmi(plays),
    }

    DASHBOARD_JSON.write_text(
        json.dumps(dash, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    MANIFEST_JSON.write_text(
        json.dumps({
            "version": 2,
            "play_count": len(plays),
            "dashboard": "data/dashboard.json",
        }, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(
        f"Dashboard: {len(plays)} plays, {len(links)} edges, "
        f"labeled {dash['summary']['hangdang_labeled_ratio']:.1%} -> {DASHBOARD_JSON}",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
