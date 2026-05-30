import { useCallback, useEffect, useMemo, useState } from 'react';
import { useDashboard } from './useDashboard';
import { NetworkGraph } from './NetworkGraph';
import type { PlaySummary } from './types';

function readQuery(): { genre: string; era: string; playId: string; q: string } {
  const p = new URLSearchParams(window.location.search);
  return {
    genre: p.get('genre') ?? '',
    era: p.get('era') ?? '',
    playId: p.get('playId') ?? '',
    q: p.get('q') ?? '',
  };
}

function SegmentChart({ series }: { series: number[] }) {
  if (!series.length) return <p style={{ color: 'var(--muted)', fontSize: 12 }}>暂无叙事曲线</p>;
  const w = 260;
  const h = 80;
  const pts = series.map((v, i) => {
    const x = (i / Math.max(series.length - 1, 1)) * w;
    const y = h - v * (h - 8) - 4;
    return `${x},${y}`;
  });
  return (
    <svg width="100%" viewBox={`0 0 ${w} ${h}`} style={{ background: '#120e0c', borderRadius: 6 }}>
      <polyline fill="none" stroke="#c9a227" strokeWidth="2" points={pts.join(' ')} />
    </svg>
  );
}

export default function App() {
  const { data, error } = useDashboard();
  const init = readQuery();
  const [genre, setGenre] = useState(init.genre);
  const [era, setEra] = useState(init.era);
  const [playId, setPlayId] = useState(init.playId);
  const [search, setSearch] = useState(init.q);
  const [nodeId, setNodeId] = useState<string | null>(null);

  useEffect(() => {
    const params = new URLSearchParams();
    if (genre) params.set('genre', genre);
    if (era) params.set('era', era);
    if (playId) params.set('playId', playId);
    if (search) params.set('q', search);
    const qs = params.toString();
    const url = `${window.location.pathname}${qs ? `?${qs}` : ''}`;
    window.history.replaceState(null, '', url);
  }, [genre, era, playId, search]);

  const filtered = useMemo(() => {
    if (!data) return [];
    const q = search.trim().toLowerCase();
    return data.plays.filter((p) => {
      if (genre && p.genre !== genre) return false;
      if (era && p.era !== era) return false;
      if (q && !p.title.toLowerCase().includes(q) && !p.play_id.toLowerCase().includes(q)) return false;
      return true;
    });
  }, [data, genre, era, search]);

  useEffect(() => {
    if (!filtered.length) {
      setPlayId('');
      return;
    }
    if (!playId || !filtered.some((p) => p.play_id === playId)) {
      setPlayId(filtered[0].play_id);
    }
  }, [filtered, genre, era, search]);

  const selected: PlaySummary | undefined = filtered.find((p) => p.play_id === playId) ?? filtered[0];

  const graph = useMemo(() => {
    if (selected?.ego_network?.nodes?.length) {
      return selected.ego_network;
    }
    return data?.network ?? { nodes: [], links: [] };
  }, [selected, data]);

  const highlight = useMemo(() => {
    if (!selected) return new Set<string>();
    return new Set(selected.characters.map((c) => c.name));
  }, [selected]);

  const themePairs = useMemo(() => {
    if (!data || !selected) return [];
    const keys = new Set(selected.theme_keywords);
    return data.theme_pairs.filter((p) => keys.has(p.a) || keys.has(p.b)).slice(0, 8);
  }, [data, selected]);

  const pickedChar = selected?.characters.find((c) => c.name === nodeId);

  const resetFilters = useCallback(() => {
    setGenre('');
    setEra('');
    setSearch('');
    setPlayId('');
    setNodeId(null);
  }, []);

  if (error) {
    return (
      <div style={{ padding: 24 }}>
        <h1>JingjuViz</h1>
        <p style={{ color: '#b83232' }}>{error}</p>
        <p>请运行：<code>python run.py</code> 或 <code>npm run precompute</code></p>
      </div>
    );
  }

  if (!data) return <div style={{ padding: 24 }}>加载数据…</div>;

  const genres = Object.keys(data.summary.genres);
  const eras = Object.keys(data.hangdang_by_era);

  return (
    <div className="app-layout">
      <aside className="panel app-side">
        <h2>筛选</h2>
        <label>剧目类型</label>
        <select
          value={genre}
          onChange={(e) => {
            setGenre(e.target.value);
            setPlayId('');
          }}
          className="app-input"
        >
          <option value="">全部</option>
          {genres.map((g) => (
            <option key={g} value={g}>{g}</option>
          ))}
        </select>
        <label>文献时代</label>
        <select
          value={era}
          onChange={(e) => {
            setEra(e.target.value);
            setPlayId('');
          }}
          className="app-input"
        >
          <option value="">全部</option>
          {eras.map((e) => (
            <option key={e} value={e}>{e}</option>
          ))}
        </select>
        <label>搜索剧本</label>
        <input
          className="app-input"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="剧名关键词"
        />
        <label>剧本列表 ({filtered.length})</label>
        <select
          value={playId || selected?.play_id || ''}
          onChange={(e) => {
            setPlayId(e.target.value);
            setNodeId(null);
          }}
          className="app-input"
          size={8}
        >
          {filtered.map((p) => (
            <option key={p.play_id} value={p.play_id}>{p.title}</option>
          ))}
        </select>
        <button type="button" onClick={resetFilters} style={{ marginTop: 8, width: '100%' }}>
          重置筛选
        </button>
        <p style={{ fontSize: 12, color: 'var(--muted)' }}>
          全库 {data.summary.play_count} 部 · 行当标注率{' '}
          {((data.summary.hangdang_labeled_ratio ?? 0) * 100).toFixed(0)}%
        </p>
        <h3>主题词</h3>
        <div className="tag-row">
          {(selected?.theme_keywords ?? []).map((t) => (
            <span key={t} className="tag">{t}</span>
          ))}
        </div>
      </aside>

      <main className="panel app-main">
        <h1 style={{ marginTop: 0 }}>戏韵万象 · 角色关系（当前剧目子图）</h1>
        {!filtered.length ? (
          <p style={{ color: 'var(--muted)' }}>无匹配剧本，请调整筛选条件。</p>
        ) : (
          <>
            <NetworkGraph
              nodes={graph.nodes}
              links={graph.links}
              highlight={highlight}
              selectedId={nodeId}
              onSelectNode={setNodeId}
              width={680}
              height={460}
            />
            {selected && (
              <p style={{ marginTop: 8 }}>
                <strong>{selected.title}</strong>（{selected.genre} / {selected.era}）— 角色{' '}
                {selected.character_count}，结构标记 {selected.segment_count}
                {pickedChar && (
                  <>
                    {' '}
                    · 选中 <strong>{pickedChar.name}</strong>（{pickedChar.hangdang}，提及{' '}
                    {pickedChar.mentions}）
                  </>
                )}
              </p>
            )}
          </>
        )}
      </main>

      <aside className="panel app-side">
        <h2>联动面板</h2>
        <h3>角色行当</h3>
        {selected ? (
          <ul className="char-list">
            {selected.characters.slice(0, 14).map((c) => (
              <li key={c.name}>
                <button
                  type="button"
                  className="link-btn"
                  onClick={() => setNodeId(c.name)}
                >
                  {c.name}
                </button>
                <span className="hd">{c.hangdang}</span>
              </li>
            ))}
          </ul>
        ) : (
          <p style={{ color: 'var(--muted)', fontSize: 12 }}>—</p>
        )}
        <h3>主题共现</h3>
        <ul className="char-list">
          {themePairs.map((p) => (
            <li key={`${p.a}-${p.b}`}>
              {p.a} + {p.b} <span className="hd">({p.count})</span>
            </li>
          ))}
        </ul>
        <h3>叙事节奏曲线</h3>
        <SegmentChart series={selected?.segment_series ?? []} />
        <p style={{ fontSize: 11, color: 'var(--muted)', marginTop: 12 }}>
          <a href="/">成果展</a> · <a href="/creative.html">戏韵千秋</a>
        </p>
      </aside>
    </div>
  );
}
