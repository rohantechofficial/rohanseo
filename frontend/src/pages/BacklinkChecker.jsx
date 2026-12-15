import { useEffect, useState } from 'react'; import { get, post, downloadCsv } from '../api.js'; import DataTable from '../components/DataTable.jsx'; import EmptyState from '../components/EmptyState.jsx';
export default function BacklinkChecker(){
  const [domain,setDomain]=useState(''); const [res,setRes]=useState(null); const [err,setErr]=useState(''); const [loading,setLoading]=useState(false); const [page,setPage]=useState(1);
  useEffect(()=>{ const p=sessionStorage.getItem('prefill_domain'); if(p){ setDomain(p); sessionStorage.removeItem('prefill_domain'); } },[]);
  const run=async()=>{ setErr(''); setLoading(true); try{ const r=await post('/api/backlinks/analyze',{domain}); setRes(r); }catch(e){ setErr(e.message);} finally{ setLoading(false);} };
  return (<div><h1 className="text-2xl font-bold">Backlink Checker</h1><p className="text-slate-500">Analyse the backlink profile of any website</p>
  <div className="flex gap-2 mt-4"><input className="flex-1 border p-2 rounded" placeholder="example.com" value={domain} onChange={e=>setDomain(e.target.value)}/><button onClick={run} disabled={loading} className="bg-violet-600 text-white px-4 rounded">{loading?'Analyzing…':'Analyze'}</button>{res&&<button onClick={()=>downloadCsv(`/api/backlinks/${domain}/export.csv`,`backlinks-${domain}.csv`)} className="border px-4 rounded">Export CSV</button>}</div>
  {err&&<p className="text-red-600 mt-3">{err}</p>}
  {res&&(<div className="mt-4"><div className="grid grid-cols-2 md:grid-cols-4 gap-3"><div className="bg-white p-4 rounded shadow">Total discovered<br/><b>{res.total_discovered}</b></div><div className="bg-white p-4 rounded shadow">Target exists<br/><b>{String(res.target_exists)}</b></div><div className="bg-white p-4 rounded shadow">Source<br/><b>{res.discovered_source}</b></div><div className="bg-white p-4 rounded shadow">Provider<br/><b>{res.provider?.configured?'Configured':'Not configured'}</b></div></div>
  <p className="text-sm text-slate-500 mt-3">{res.explanation}</p>{res.provider?.message&&<p className="text-sm text-amber-700 bg-amber-50 p-3 rounded mt-2">{res.provider.message}</p>}
  {res.backlinks?.length?<DataTable columns={['source_url','destination_url','anchor_text','link_type','status_code','source']} rows={res.backlinks}/>:<EmptyState title="No backlinks discovered" hint="The crawler found no links to this domain on the pages it checked. Connect a backlink provider for a full index."/>}</div>)}
  </div>);
}
