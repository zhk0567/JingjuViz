import { useEffect, useState } from 'react';
import { MarkdownReport } from './components/MarkdownReport';
import { CREATIVE_SECTION, FIGURES_PER_TASK, TASK_SECTIONS } from './showcaseConfig';
import { useDashboard } from './useDashboard';

function FigureGrid({ files }: { files: string[] }) {
  return (
    <div className="figure-grid">
      {files.map((name) => (
        <FigureImg key={name} name={name} />
      ))}
    </div>
  );
}

function FigureImg({ name }: { name: string }) {
  const [ok, setOk] = useState(true);
  if (!ok) return null;
  return (
    <figure className="figure-card">
      <img src={`/figures/${name}`} alt={name} onError={() => setOk(false)} loading="lazy" />
      <figcaption>{name.replace(/_/g, ' ').replace(/\.png$/, '')}</figcaption>
    </figure>
  );
}

function useReports() {
  const [reports, setReports] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      const entries = await Promise.all(
        TASK_SECTIONS.map(async (s) => {
          const res = await fetch(`/report/${s.reportFile}`);
          const text = res.ok ? await res.text() : '';
          return [s.reportFile, text] as const;
        }),
      );
      if (!cancelled) {
        setReports(Object.fromEntries(entries));
        setLoading(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  return { reports, loading };
}

export default function IndexPage() {
  const { data, error } = useDashboard();
  const { reports, loading: reportsLoading } = useReports();
  const [activeId, setActiveId] = useState('overview');
  const playCount = data?.summary.play_count;
  const genreCount = data ? Object.keys(data.summary.genres).length : null;

  useEffect(() => {
    const ids = ['overview', ...TASK_SECTIONS.map((s) => s.id), CREATIVE_SECTION.id];
    const obs = new IntersectionObserver(
      (entries) => {
        const vis = entries.filter((e) => e.isIntersecting).sort((a, b) => b.intersectionRatio - a.intersectionRatio);
        if (vis[0]?.target?.id) setActiveId(vis[0].target.id);
      },
      { rootMargin: '-20% 0px -55% 0px', threshold: [0.1, 0.3] },
    );
    ids.forEach((id) => {
      const el = document.getElementById(id);
      if (el) obs.observe(el);
    });
    return () => obs.disconnect();
  }, []);

  return (
    <div className="showcase">
      <nav className="showcase-nav" aria-label="成果导航">
        <h2>JingjuViz</h2>
        <a href="#overview" className={activeId === 'overview' ? 'active' : ''}>概览</a>
        {TASK_SECTIONS.map((s) => (
          <a key={s.id} href={`#${s.id}`} className={activeId === s.id ? 'active' : ''}>
            {s.nav}
          </a>
        ))}
        <a href={`#${CREATIVE_SECTION.id}`} className={activeId === CREATIVE_SECTION.id ? 'active' : ''}>
          {CREATIVE_SECTION.nav}
        </a>
      </nav>

      <main className="showcase-main">
        <header id="overview" className="showcase-hero showcase-section">
          <h1>ChinaVis 2026 · 赛道 1-I 京剧剧本可视分析</h1>
          <p className="tagline">JingjuViz — 戏韵万象（任务一至五）· 戏韵千秋（创意延展）</p>
          {error && <p style={{ color: 'var(--red)' }}>{error}</p>}
          <div className="showcase-stats">
            <div className="showcase-stat">
              <strong>{playCount ?? '—'}</strong>
              <span>部剧本已解析</span>
            </div>
            <div className="showcase-stat">
              <strong>{data?.summary.total_characters?.toLocaleString() ?? '—'}</strong>
              <span>角色提及统计</span>
            </div>
            <div className="showcase-stat">
              <strong>{genreCount ?? '—'}</strong>
              <span>剧目类型维度</span>
            </div>
            <div className="showcase-stat">
              <strong>38</strong>
              <span>文献 ZIP 单元</span>
            </div>
          </div>
          <p style={{ marginTop: 20, lineHeight: 1.7, color: 'var(--muted)' }}>
            本页集中呈现赛题全部作答：每题含分析说明（≤800 字）与{' '}
            <strong>{FIGURES_PER_TASK}</strong> 张配图；任务五嵌入完整交互系统；文末为任务二「戏韵千秋」创意叙事。
          </p>
        </header>

        {TASK_SECTIONS.map((section) => (
          <section key={section.id} id={section.id} className="showcase-section">
            {reportsLoading ? (
              <p style={{ color: 'var(--muted)' }}>加载报告…</p>
            ) : reports[section.reportFile] ? (
              <MarkdownReport text={reports[section.reportFile]} />
            ) : (
              <h3>{section.nav}</h3>
            )}

            <p className="figure-count">配图 {section.figures.length} 张（赛题上限 5 张）</p>
            <FigureGrid files={section.figures} />

            {section.id === 'task-5' && (
              <div className="showcase-iframe-wrap">
                <p className="figure-count" style={{ marginTop: 0 }}>
                  操作：① 选类型/时代 ② 搜索并选剧目 ③ 查看中央子图 ④ 点击节点看行当 ⑤ 右侧主题共现与叙事曲线
                </p>
                <header>
                  <span>交互可视分析系统（内嵌预览）</span>
                  <a href="/app.html" target="_blank" rel="noopener noreferrer">
                    新窗口打开 →
                  </a>
                </header>
                <iframe
                  className="showcase-iframe"
                  src="/app.html"
                  title="JingjuViz 交互系统"
                  loading="lazy"
                />
              </div>
            )}
          </section>
        ))}

        <section id={CREATIVE_SECTION.id} className="showcase-section">
          <h2 style={{ marginTop: 0 }}>任务二 · 戏韵千秋（创意叙事）</h2>
          <p style={{ color: 'var(--muted)', marginBottom: 20 }}>
            基于同一套 1473 部剧本数据，从数字化、智能表达与传承可见三个层面展开文化叙事（详见{' '}
            <a href="/creative.html">完整滚动页</a>）。
          </p>
          <div className="creative-inline">
            <article className="creative-card">
              <p className="creative-stat-lg">{playCount ?? '—'}</p>
              <h3>从纸到数</h3>
              <p>
                赛题数据集涵盖戏考、汇编、名家剧本选等 38 个文献单元、千余部 PDF 剧本。我们以 PyMuPDF
                批量数字化，构建角色—行当—主题—叙事四层结构，让沉睡的文本成为可检索、可对比、可讲述的数据遗产。
              </p>
            </article>
            <article className="creative-card">
              <h3>智能表达</h3>
              <p>
                规则与统计模型推断未标注行当，力导向图呈现人物关系，主题共现揭示忠义、冤屈、伦理等母题组合。上方任务一至五的分析与本页嵌入的
                JingjuViz 系统支持时代、类型、剧目联动探索。
              </p>
            </article>
            <article className="creative-card">
              <h3>传承可见</h3>
              <p>数智林城 · 绿韵可视 — 传统戏曲在数字时代的第二次登场，服务非遗保护与戏曲教育传播。</p>
            </article>
          </div>
        </section>

        <footer style={{ color: 'var(--muted)', fontSize: '0.85rem' }}>
          JingjuViz · 数据管线 tools/python · 交互 /app.html · 创意 /creative.html
        </footer>
      </main>
    </div>
  );
}
