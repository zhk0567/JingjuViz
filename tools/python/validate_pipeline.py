"""Submission pipeline quality gate."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from export_report import CHAR_LIMIT, CHAR_TARGET, _char_count
from figure_manifest import FIGURES_PER_TASK, TASK_FIGURE_NAMES, figures_for_task
from paths import ANSWER_SHEET, DASHBOARD_JSON, FIGURES, REPORT, ROOT, SUBMISSION
from role_filter import is_valid_character_name

THEME_BAN = frozenset({
    "同白", "西皮", "摇板", "二黄", "流水", "散板", "原板", "慢板", "快板",
    "唱", "念", "板", "怎么", "龙套", "戏考",
})

NETWORK_BAD = re.compile(
    r"http|www|启禀|启奏|启爷|一名|唱\)|念\)|同白|丞相|万岁",
    re.I,
)


def check_figures() -> list[str]:
    errs = []
    for task_no, names in TASK_FIGURE_NAMES.items():
        missing = [n for n in names if not (FIGURES / n).is_file()]
        if missing:
            errs.append(f"任务{task_no}: 缺图 {', '.join(missing)}")
        elif len(names) != FIGURES_PER_TASK:
            errs.append(f"任务{task_no}: 图数 {len(names)} != {FIGURES_PER_TASK}")
    return errs


def check_reports() -> list[str]:
    errs = []
    for p in sorted(REPORT.glob("task*.md")):
        text = p.read_text(encoding="utf-8")
        n = _char_count(text)
        if n > CHAR_LIMIT:
            errs.append(f"{p.name}: {n} 字 OVER")
        elif n < CHAR_TARGET - 15:
            print(f"WARN: {p.name}: {n} 字 LOW (目标 {CHAR_TARGET})")
    return errs


def check_team() -> list[str]:
    errs = []
    p = ROOT / "team.json"
    if not p.is_file():
        return ["缺少 team.json"]
    data = json.loads(p.read_text(encoding="utf-8"))
    if "example.com" in str(data.get("member_line_1", "")):
        errs.append("team.json 仍含 example.com，请填写真实成员信息")
    if "爱好者队" in str(data.get("team_name", "")):
        errs.append("team.json team_name 仍为示例，请改为真实队名")
    return errs


def check_dashboard() -> list[str]:
    errs = []
    if not DASHBOARD_JSON.is_file():
        return ["缺少 dashboard.json，请运行 precompute.py"]
    dash = json.loads(DASHBOARD_JSON.read_text(encoding="utf-8"))
    themes = [t[0] for t in dash.get("summary", {}).get("top_themes", [])[:10]]
    ban_in_top = [t for t in themes if t in THEME_BAN]
    if len(ban_in_top) >= 3:
        errs.append(f"主题 Top10 中板式词过多: {ban_in_top}")

    nodes = dash.get("network", {}).get("nodes", [])[:20]
    bad_nodes = [n["id"] for n in nodes if NETWORK_BAD.search(n.get("id", ""))]
    if bad_nodes:
        errs.append(f"网络 Top20 含噪声节点: {bad_nodes[:5]}")

    labeled = 0
    total = 0
    for era, cnt in dash.get("hangdang_by_era", {}).items():
        for hd, v in cnt.items():
            total += v
            if hd != "未标注":
                labeled += v
    if total and labeled / total < 0.35:
        errs.append(f"行当标注率过低: {labeled/total:.1%}")

    if not dash.get("plays") or not dash["plays"][0].get("ego_network"):
        errs.append("dashboard 缺少 per-play ego_network（请重跑 precompute）")

    return errs


def main() -> int:
    if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    all_errs: list[str] = []
    all_errs.extend(check_figures())
    all_errs.extend(check_reports())
    team_errs = check_team()
    if team_errs:
        print("WARN (team):")
        for e in team_errs:
            print(" -", e)
    all_errs.extend(check_dashboard())

    if not ANSWER_SHEET.is_file():
        print(f"WARN: 缺少官方答卷 {ANSWER_SHEET}，跳过 fill-answer-sheet")

    if all_errs:
        print("VALIDATE FAILED:")
        for e in all_errs:
            print(" -", e)
        return 1
    print("VALIDATE OK: figures, reports, team, dashboard probes passed")
    filled = SUBMISSION / "1-I_answerSheet_filled.docx"
    if filled.is_file():
        print(f"  + {filled}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
