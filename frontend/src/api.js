const API = import.meta.env.VITE_API_URL || '';
export const token = () => localStorage.getItem('token');
export async function api(path, opts={}) {
  const res = await fetch(API + path, { ...opts, headers: { 'Content-Type':'application/json', ...(token()?{Authorization:`Bearer ${token()}`}:{}), ...(opts.headers||{}) } });
  const text = await res.text();
  let data; try { data = JSON.parse(text); } catch { data = { detail: text }; }
  if (!res.ok) throw new Error(data.detail || data.message || `Request failed (${res.status})`);
  return data;
}
export const get = (p) => api(p);
export const post = (p, body) => api(p, { method:'POST', body: JSON.stringify(body) });
export function downloadCsv(path, filename) {
  return fetch(API + path, { headers: { Authorization:`Bearer ${token()}` } }).then(async r => {
    if (!r.ok) throw new Error('Export failed');
    const blob = await r.blob(); const a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = filename; a.click(); URL.revokeObjectURL(a.href);
  });
}
