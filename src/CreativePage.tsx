import { useEffect, useRef } from 'react';
import * as echarts from 'echarts';
import { useDashboard } from './useDashboard';

export default function CreativePage() {
  const { data, error } = useDashboard();
  const hangRef = useRef<HTMLDivElement>(null);
  const themeRef = useRef<HTMLDivElement>(null);
  const n = data?.summary.play_count ?? '—';

  useEffect(() => {
    if (!data || !hangRef.current || !themeRef.current) return;

    const era = Object.keys(data.hangdang_by_era)[0] ?? '综合';
    const hd = data.hangdang_by_era[era] ?? {};
    const pie = echarts.init(hangRef.current);
    pie.setOption({
      backgroundColor: 'transparent',
      textStyle: { color: '#f5e6c8' },
      title: { text: '行当分布（示例时代）', left: 'center', textStyle: { color: '#c9a227', fontSize: 14 } },
      series: [{
        type: 'pie',
        radius: ['35%', '65%'],
        data: Object.entries(hd).slice(0, 8).map(([name, value]) => ({ name, value })),
        label: { color: '#f5e6c8' },
      }],
    });

    const themes = data.summary.top_themes.slice(0, 10);
    const bar = echarts.init(themeRef.current);
    bar.setOption({
      backgroundColor: 'transparent',
      textStyle: { color: '#f5e6c8' },
      title: { text: '叙事主题词（TF-IDF）', left: 'center', textStyle: { color: '#c9a227', fontSize: 14 } },
      grid: { left: 80, right: 20, top: 40, bottom: 30 },
      xAxis: { type: 'value', axisLabel: { color: '#9a8a7a' } },
      yAxis: {
        type: 'category',
        data: themes.map((t) => t[0]).reverse(),
        axisLabel: { color: '#f5e6c8' },
      },
      series: [{
        type: 'bar',
        data: themes.map((t) => t[1]).reverse(),
        itemStyle: { color: '#b83232' },
      }],
    });

    const onResize = () => {
      pie.resize();
      bar.resize();
    };
    window.addEventListener('resize', onResize);
    return () => {
      window.removeEventListener('resize', onResize);
      pie.dispose();
      bar.dispose();
    };
  }, [data]);

  return (
    <div className="creative-scroll">
      <section className="creative-section" style={{ background: 'linear-gradient(180deg,#1a1410,#2a1018)' }}>
        <p className="creative-stat">{n}</p>
        <h1>戏韵千秋</h1>
        <p>京剧文化的数字传承与智能表达 — ChinaVis 2026 赛道1-I 任务二</p>
      </section>
      <section className="creative-section">
        <h1>从纸到数</h1>
        <p>
          赛题数据集涵盖戏考、汇编、名家剧本选等文献单元。我们以 PyMuPDF 批量数字化，经角色清洗与板式词剥离后，
          构建角色—行当—主题—叙事四层结构，让文本成为可检索、可对比、可讲述的数据遗产。
        </p>
        <div ref={hangRef} style={{ width: '100%', height: 320, marginTop: 16 }} />
      </section>
      <section className="creative-section">
        <h1>智能表达</h1>
        <p>
          力导向图呈现人物共现，主题 PMI 共现揭示母题组合；交互系统支持时代、类型、剧目联动，URL 可分享筛选状态。
        </p>
        <div ref={themeRef} style={{ width: '100%', height: 320, marginTop: 16 }} />
        <p style={{ marginTop: 24 }}>
          <a href="/app.html">体验可视分析系统 →</a>
        </p>
      </section>
      <section className="creative-section" style={{ background: '#1a1410' }}>
        <h1>传承可见</h1>
        <p>数智林城 · 绿韵可视 — 传统戏曲在数字时代的第二次登场。</p>
        <p>
          <a href="/">返回完整成果展</a>
        </p>
      </section>
    </div>
  );
}
