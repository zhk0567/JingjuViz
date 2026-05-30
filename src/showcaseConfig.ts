/** 赛题要求：每题恰好 5 张配图（与 tools/python/figure_manifest.py 一致） */
export type ShowcaseSection = {
  id: string;
  nav: string;
  reportFile: string;
  figures: string[];
};

export const FIGURES_PER_TASK = 5;

export const TASK_SECTIONS: ShowcaseSection[] = [
  {
    id: 'task-1',
    nav: '任务一',
    reportFile: 'task1_hangdang.md',
    figures: [
      'task1_hangdang_heatmap.png',
      'task1_hangdang_bar.png',
      'task1_hangdang_pie.png',
      'task1_era_stacked.png',
      'task1_labeled_ratio.png',
    ],
  },
  {
    id: 'task-2',
    nav: '任务二',
    reportFile: 'task2_network.md',
    figures: [
      'task2_network.png',
      'task2_genre_counts.png',
      'task2_degree_hist.png',
      'task2_top_nodes.png',
      'task2_link_weights.png',
    ],
  },
  {
    id: 'task-3',
    nav: '任务三',
    reportFile: 'task3_themes.md',
    figures: [
      'task3_themes.png',
      'task3_theme_pairs.png',
      'task3_theme_pie.png',
      'task3_theme_by_genre.png',
      'task3_pair_bars.png',
    ],
  },
  {
    id: 'task-4',
    nav: '任务四',
    reportFile: 'task4_narrative.md',
    figures: [
      'task4_narrative_density.png',
      'task4_segment_hist.png',
      'task4_char_count_hist.png',
      'task4_narrative_box.png',
      'task4_segments_vs_chars.png',
    ],
  },
  {
    id: 'task-5',
    nav: '任务五',
    reportFile: 'task5_system.md',
    figures: [
      'task5_system_screenshot.png',
      'task5_panel_overview.png',
      'task5_panel_network.png',
      'task5_panel_themes.png',
      'task5_panel_narrative.png',
    ],
  },
];

export const CREATIVE_SECTION = {
  id: 'task2-creative',
  nav: '戏韵千秋',
} as const;
