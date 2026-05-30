"""Heuristic parsers for Peking opera script PDF text."""
from __future__ import annotations

import re
from collections import Counter
from typing import Any

from role_filter import is_valid_character_name, normalize_hangdang_tag
from text_clean import clean_pdf_text

HANGDANG_MAIN = ("生", "旦", "净", "丑")
HANGDANG_SUB = (
    "老生", "小生", "武生", "红生",
    "青衣", "花旦", "刀马旦", "老旦", "彩旦",
    "大花脸", "二花脸", "武净",
    "文丑", "武丑",
)
HANGDANG_ALL = HANGDANG_SUB + HANGDANG_MAIN

PERFORMANCE_MARKERS = (
    "唱", "念", "做", "打", "板", "腔", "曲", "歌", "舞",
    "【唱】", "【念】", "【做】", "【打】",
    "二黄", "西皮", "流水", "散板", "原板", "慢板", "快板", "摇板",
)

GENRE_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("历史戏", ("历史", "三国", "唐宋", "明", "清", "帝王", "将军", "战")),
    ("公案戏", ("公案", "判案", "审", "告状", "衙", "包公", "青天")),
    ("家庭戏", ("家庭", "婆媳", "夫妻", "儿女", "伦理", "家事")),
    ("神话戏", ("神仙", "天宫", "妖魔", "西游记", "封神", "鬼")),
]

COLLECTION_ERA: dict[str, str] = {
    "1000000": "清末戏考",
    "2000000": "民国国剧",
    "3000000": "汇编本",
    "4000000": "丛刊",
    "5000000": "传统剧目",
    "7000000": "戏曲选集",
    "8000000": "集成",
    "9000000": "流派荟萃",
    "10000000": "戏考大全",
    "11000000": "剧目资料",
    "13000000": "剧学月刊",
    "14000000": "戏典",
    "15000000": "大众戏曲",
}

RE_HANGDANG_BRACKET = re.compile(
    r"[【\[（(]([生旦净丑老武花青刀彩文武二大]+)[】\]）)]",
)
RE_ROLE_LINE = re.compile(
    r"(?:角色|人物|行当|饰)[:：\s]*([^\n，,；;]{1,12})",
)
RE_NAME_HANG = re.compile(
    r"([^\s，,；;：:]{2,6})\s*[（(]([生旦净丑老武花青刀彩文武二大]+)[）)]",
)
RE_NAME_COLON_HD = re.compile(
    r"^([^\s：:，,；;]{2,6})[：:]\s*("
    + "|".join(re.escape(h) for h in HANGDANG_ALL)
    + r")\s*$",
    re.M,
)
RE_SCENE = re.compile(r"第[一二三四五六七八九十百0-9]+[场折幕]|[【\[].*?[】\]]")

THEME_STOP = frozenset({
    "一个", "我们", "他们", "这个", "那个", "可以", "不是", "什么", "自己",
    "没有", "就是", "已经", "如果", "因为", "所以", "但是", "而且", "然后",
    "上场", "下场", "舞台", "剧本", "角色", "唱词", "道白", "怎么",
    "同白", "西皮", "二黄", "摇板", "流水", "散板", "原板", "慢板", "快板",
    "唱", "念", "做", "打", "板", "龙套", "戏考", "中国京剧",
})


def clean_text(text: str) -> str:
    return clean_pdf_text(text)


def infer_collection_id(zip_stem: str) -> str:
    return zip_stem[:8] if zip_stem else "unknown"


def _norm_cid(collection_id: str) -> str:
    return collection_id.strip().lstrip("0") or collection_id.strip()


def infer_era(collection_id: str) -> str:
    norm = _norm_cid(collection_id)
    for prefix in sorted(COLLECTION_ERA.keys(), key=len, reverse=True):
        pnorm = prefix.lstrip("0") or prefix
        if norm.startswith(pnorm) or norm == pnorm:
            return COLLECTION_ERA[prefix]
    if norm.startswith("7"):
        return "名家剧本选"
    return "综合文献"


def infer_genre(text: str, title: str) -> str:
    blob = title + text[:2000]
    scores: Counter[str] = Counter()
    for genre, kws in GENRE_RULES:
        for kw in kws:
            if kw in blob:
                scores[genre] += 1
    if not scores:
        return "其他"
    return scores.most_common(1)[0][0]


def extract_hangdang_mentions(text: str) -> list[str]:
    found: list[str] = []
    for m in RE_HANGDANG_BRACKET.finditer(text):
        tag = normalize_hangdang_tag(m.group(1))
        if tag:
            found.append(tag)
    for hd in HANGDANG_ALL:
        if f"【{hd}】" in text or f"[{hd}]" in text:
            found.append(hd)
    return found


def extract_characters(text: str) -> list[dict[str, Any]]:
    chars: dict[str, dict[str, Any]] = {}

    def add(
        name: str,
        hangdang: str | None = None,
        source: str = "pattern",
        confidence: float = 0.5,
    ) -> None:
        name = name.strip()
        if not is_valid_character_name(name):
            return
        rec = chars.setdefault(
            name,
            {"name": name, "hangdang": None, "mentions": 0, "confidence": 0.0, "source": source},
        )
        rec["mentions"] += 1
        if hangdang:
            rec["hangdang"] = hangdang
            rec["confidence"] = max(rec["confidence"], confidence)
        rec["source"] = source

    for m in RE_NAME_HANG.finditer(text[:12000]):
        hd = normalize_hangdang_tag(m.group(2))
        if hd:
            add(m.group(1), hd, "paren", 0.9)

    for m in RE_NAME_COLON_HD.finditer(text[:15000]):
        add(m.group(1), m.group(2), "colon_hd", 0.95)

    for m in RE_ROLE_LINE.finditer(text[:8000]):
        add(m.group(1), None, "role_line", 0.4)

    for m in re.finditer(r"^([^\s\n]{2,4})[：:]\s*[^\n]{6,}", text[:15000], re.M):
        add(m.group(1), None, "dialogue", 0.55)

    return list(chars.values())


def extract_performance_segments(text: str) -> list[dict[str, Any]]:
    segments: list[dict[str, Any]] = []
    lines = text.split("\n")
    pos = 0
    for i, line in enumerate(lines):
        markers = [mk for mk in PERFORMANCE_MARKERS if mk in line]
        if markers or RE_SCENE.match(line.strip()):
            segments.append({
                "line_index": i,
                "position": pos / max(len(text), 1),
                "markers": markers[:5],
                "is_scene": bool(RE_SCENE.match(line.strip())),
                "snippet": line.strip()[:80],
            })
        pos += len(line) + 1
    return segments[:500]


def extract_themes(text: str, top_n: int = 12) -> list[str]:
    try:
        import jieba

        words = [
            w for w in jieba.lcut(text[:15000])
            if len(w) >= 2 and w not in THEME_STOP and not re.search(r"http|www", w, re.I)
        ]
        return [w for w, _ in Counter(words).most_common(top_n)]
    except Exception:
        return []


def parse_play_record(
    play_id: str,
    title: str,
    zip_name: str,
    collection_id: str,
    text: str,
) -> dict[str, Any]:
    text = clean_text(text)
    genre = infer_genre(text, title)
    era = infer_era(collection_id)
    characters = extract_characters(text)
    segments = extract_performance_segments(text)
    themes = extract_themes(text)
    hangdang_mentions = extract_hangdang_mentions(text)

    return {
        "play_id": play_id,
        "title": title,
        "zip_name": zip_name,
        "collection_id": collection_id,
        "era": era,
        "genre": genre,
        "char_count": len(text),
        "line_count": text.count("\n") + 1,
        "characters": characters,
        "character_count": len(characters),
        "performance_segments": segments,
        "segment_count": len(segments),
        "theme_keywords": themes,
        "hangdang_mentions": hangdang_mentions,
        "text_preview": text[:500],
    }
