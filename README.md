# JingjuViz — ChinaVis 2026 赛道1-I 京剧剧本可视分析

赛题：[ChinaVis 2026 数据可视化竞赛](https://chinavis.org/2026/zh/challenge_call_for_participation/)

## 数据

> 原始 zip 包未纳入 Git（部分文件超过 GitHub 100MB 限制）。克隆后请自行下载赛题数据并解压到下方路径；仓库已包含解析结果 `data/parsed/plays.jsonl`。

将官方数据集置于：

```
赛题1-I京剧数据集/京剧剧本/*.zip
```

## 环境

- Python 3.10+
- Node.js 18+

```powershell
cd F:\commercial\JingjuViz
pip install -r requirements.txt
npm install
```

## 一键流程

```powershell
# 第一轮改进后建议全量重解析（约 30–60 分钟）
npm run reparse
npm run precompute
npm run figures
npm run export-report
npm run validate

# 解析 PDF + 预计算 + 出图 + 填答卷
npm run submission-pack

# 唯一启动入口（自动释放 5173 端口后启动 Vite）
python run.py
```

也可用 `npm start` / `npm run dev`，均等价于 `python run.py`。

- 成果展：http://127.0.0.1:5173/
- 可视分析：http://127.0.0.1:5173/app.html
- 戏韵千秋：http://127.0.0.1:5173/creative.html

## 文字说明与配图

赛题要求**每题不超过 800 字**（不计空白），本项目按 **约 790–800 字** 自动生成（见 `tools/python/export_report.py`）：

```powershell
python tools/python/export_report.py
python tools/python/count_report_chars.py --strict
```

赛题要求**每题不超过 5 张图**，本项目按 **每题恰好 5 张** 生成（见 `tools/python/figure_manifest.py`）：

```powershell
python tools/python/generate_figures.py
```

## 提交物

生成于 `docs/submission/`：`1-I_answerSheet_filled.docx`、`submission_representative.jpg`

手动提交：[简道云赛道1](https://s99x45wjic.jiandaoyun.com/f/6a0ae5b7d2ebb735eedc664e)

## 队名配置

编辑 `team.json` 后运行 `npm run fill-answer-sheet`
