export interface PlayCharacter {
  name: string;
  hangdang: string;
  mentions: number;
}

export interface PlaySummary {
  play_id: string;
  title: string;
  genre: string;
  era: string;
  collection_id: string;
  char_count: number;
  character_count: number;
  segment_count: number;
  characters: PlayCharacter[];
  theme_keywords: string[];
  segment_series?: number[];
  ego_network?: {
    nodes: { id: string; weight: number }[];
    links: { source: string; target: string; weight: number }[];
  };
}

export interface DashboardData {
  summary: {
    play_count: number;
    total_characters: number;
    genres: Record<string, number>;
    top_themes: [string, number][];
    hangdang_labeled_ratio?: number;
  };
  hangdang_by_era: Record<string, Record<string, number>>;
  narrative_density_by_genre: Record<string, number>;
  plays: PlaySummary[];
  network: {
    nodes: { id: string; weight: number }[];
    links: { source: string; target: string; weight: number }[];
  };
  theme_pairs: { a: string; b: string; count: number }[];
}
