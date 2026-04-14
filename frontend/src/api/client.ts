const API_BASE = '/api/v1';

async function fetchJSON(url: string) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`API error: ${res.status}`);
  return res.json();
}

export const api = {
  entities: {
    list: (params?: Record<string, string>) =>
      fetchJSON(`${API_BASE}/entities${params ? '?' + new URLSearchParams(params) : ''}`),
    get: (id: string) => fetchJSON(`${API_BASE}/entities/${id}`),
    hierarchy: (id: string) => fetchJSON(`${API_BASE}/entities/${id}/hierarchy`),
  },
  portfolio: {
    summary: (entityId: string, asOfDate?: string) =>
      fetchJSON(`${API_BASE}/portfolio/summary/${entityId}${asOfDate ? '?as_of_date=' + asOfDate : ''}`),
  },
  holdings: {
    list: (params?: Record<string, string>) =>
      fetchJSON(`${API_BASE}/holdings${params ? '?' + new URLSearchParams(params) : ''}`),
    byEntity: (entityId: string, asOfDate?: string) =>
      fetchJSON(`${API_BASE}/holdings/by-entity/${entityId}${asOfDate ? '?as_of_date=' + asOfDate : ''}`),
  },
  transactions: {
    list: (params?: Record<string, string>) =>
      fetchJSON(`${API_BASE}/transactions${params ? '?' + new URLSearchParams(params) : ''}`),
    byEntity: (entityId: string) =>
      fetchJSON(`${API_BASE}/transactions/by-entity/${entityId}`),
  },
  imports: {
    upload: async (file: File, importType: string, isDryRun: boolean) => {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('import_type', importType);
      formData.append('is_dry_run', String(isDryRun));
      const res = await fetch(`${API_BASE}/imports`, { method: 'POST', body: formData });
      if (!res.ok) throw new Error(`Import error: ${res.status}`);
      return res.json();
    },
    list: () => fetchJSON(`${API_BASE}/imports`),
    get: (id: string) => fetchJSON(`${API_BASE}/imports/${id}`),
    results: (id: string) => fetchJSON(`${API_BASE}/imports/${id}/results`),
  },
  audit: {
    list: (params?: Record<string, string>) =>
      fetchJSON(`${API_BASE}/audit-trail${params ? '?' + new URLSearchParams(params) : ''}`),
  },
};
