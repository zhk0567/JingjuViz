import { useEffect, useState } from 'react';
import type { DashboardData } from './types';

export function useDashboard() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch('/data/dashboard.json')
      .then((r) => {
        if (!r.ok) throw new Error('缺少 dashboard.json，请运行 npm run precompute');
        return r.json();
      })
      .then(setData)
      .catch((e) => setError(e.message));
  }, []);

  return { data, error };
}
