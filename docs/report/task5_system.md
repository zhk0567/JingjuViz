## 任务五：综合关联与交互系统

JingjuViz 面向 1473 部剧本：左侧类型/时代/搜索选剧，中央展示**当前剧目 ego 子图**（非仅全库高亮），右侧为角色行当列表、主题共现与 segment_series 叙事折线；点击节点查看行当。

筛选状态写入 URL（genre/era/playId/q），便于分享与录屏复现。数据由 plays.jsonl 解析后经 precompute 生成 dashboard.json，含每剧 ego_network 与主题对。

关联假设可在系统内验证：历史戏将领子图、家庭戏链状结构、公案戏主题对与节奏峰。五张配图含系统界面截图与分析面板示意。

技术栈：Python 清洗解析 + Vite/React/D3 交互 + ECharts 创意页。相较静态图表，本系统把任务一至四指标转化为可探索界面，满足赛题综合关联分析。以上基于全库 1473 部剧本统计，配图五张与 JingjuViz 交互系统口径一致。解析阶段已剔除 URL、同白等舞台标记对角色与主题的干扰。可在成果页与 /app.html 按剧目钻取复核个案。配图五张均来自同一 dashboard 统计口径，与交互系统一致。解析已过滤舞台标记与 OCR 噪声，结论可抽查复核。成果见根目录成果页与 app.html 交互演示。数据管线：parse_pdfs → precompute → generate_figures → export_report。网络按剧滑动窗口共现构建，主题采用 TF-IDF 与 PMI 共现。行当统计优先采用「名：行当」高置信度解析结果。叙事曲线由 performance_segments 按相对位置分箱聚合。交互系统支持 URL 参数分享当前筛选与剧目。创意叙事见 creative.html，含 ECharts 行当与主题图。答卷与作品说明由 fill_answer_sheet 与 export_work_docx 生成。全库指标可经 validate_pipeline.py 自动校验图数与字数。
