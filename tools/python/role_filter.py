"""Character name validation and blacklist."""
from __future__ import annotations

import re

HANGDANG_MAIN = ("生", "旦", "净", "丑")
HANGDANG_ALL = (
    "老生", "小生", "武生", "红生", "青衣", "花旦", "刀马旦", "老旦", "彩旦",
    "大花脸", "二花脸", "武净", "文丑", "武丑", "生", "旦", "净", "丑",
)

RE_BAD_NAME = re.compile(
    r"http|www\.|启禀|启奏|启爷|启大王|细听|一名|唱\)|念\)|"
    r"同白|^\（|^\(|^\[|^\【|丞相$|万岁$",
    re.I,
)

STAGE_ONLY = frozenset({
    "同白", "白", "唱", "念", "做", "打", "板", "龙套", "上场", "下场",
    "角色", "人物", "行当", "剧本", "场次", "舞台",
})

# 板式词不应作为角色名
BANSHE_WORDS = frozenset({
    "西皮", "二黄", "摇板", "流水", "散板", "原板", "慢板", "快板",
})


def is_valid_character_name(name: str) -> bool:
    name = name.strip()
    if not name or len(name) < 2 or len(name) > 6:
        return False
    if name in STAGE_ONLY or name in BANSHE_WORDS:
        return False
    if name in HANGDANG_MAIN or name in HANGDANG_ALL:
        return False
    if RE_BAD_NAME.search(name):
        return False
    if re.search(r"\d{2,}", name):
        return False
    if re.fullmatch(r"[A-Za-z]{2,}", name):
        return False
    # 纯标点/括号碎片
    if re.fullmatch(r"[\(（\[【\]\）\)、，。！？\s]+", name):
        return False
    return True


def normalize_hangdang_tag(tag: str) -> str | None:
    tag = tag.strip()
    if tag in ("白", "同白"):
        return None
    for hd in sorted(HANGDANG_ALL, key=len, reverse=True):
        if hd == tag or hd in tag or tag in hd:
            return hd
    if tag in HANGDANG_MAIN:
        return tag
    return None
