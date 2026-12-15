import { useEffect, useState } from 'react'; import { get } from '../api.js';
import StatCard from '../components/StatCard.jsx'; import ChartCard from '../components/ChartCard.jsx'; import EmptyState from '../components/EmptyState.jsx';
import { Line, Doughnut } from 'react-chartjs-2'; import { Chart as C, CategoryScale, LinearScale, PointElement, LineElement, ArcElement, Tooltip, Legend } from 'chart.js';
C.register(CategoryScale, LinearScale, PointElement, LineElement, ArcElement, Tooltip, Legend);
export default function Dashboard(){
  const [d,setD]=useState(null); const [err,setErr]=useState(''); const [loading,setLoading]=useState(true);
  useEffect(()=>{ get('/api/dashboard/summary').then(setD).catch(e=>setErr(e.message)).finally(()=>setLoading(false)); },[]);
  if(loading) return <p>Loading dashboard…</p>;
  if(err) return <EmptyState title="Could not load dashboard" hint={err}/>;
  if(!d) return <EmptyState title="No data yet" hint="Run your first analysis from Backlink Checker."/>;
  return (<div><h1 className="text-2xl font-bold">Dashboard</h1><p className="text-slate-500">Overview of your SEO performance and analysis</p>
  <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-4">
    <StatCard label="Total Backlinks" value={d.total_backlinks}/><StatCard label="Referring Domains" value={d.referring_domains}/>
    <StatCard label="Dofollow Links" value={d.dofollow}/><StatCard label="Nofollow Links" value={d.nofollow}/>
    <StatCard label="New Backlinks" value={d.new_backlinks}/><StatCard label="Lost Backlinks" value={d.lost_backlinks}/>
    <StatCard label="Broken Links" value={d.broken_links}/><StatCard label="Analyzed Websites" value={d.analyzed_websites}/>
  </div>
  <div className="grid md:grid-cols-2 gap-4 mt-4">
    <ChartCard title="Backlink Growth">{d.growth?.length?<Line data={{labels:d.growth.map(g=>g.date.slice(0,10)), datasets:[{label:'Total backlinks', data:d.growth.map(g=>g.total), borderColor:'#7c3aed', fill:true}]}}/>:<p className="text-slate-500">No history yet — run an analysis to start tracking growth.</p>}</ChartCard>
    <ChartCard title="Link Attributes"><Doughnut data={{labels:['Dofollow','Nofollow','Sponsored','UGC'], datasets:[{data:[d.link_attributes?.dofollow||0,d.link_attributes?.nofollow||0,d.link_attributes?.sponsored||0,d.link_attributes?.ugc||0], backgroundColor:['#7c3aed','#3b82f6','#f59e0b','#10b981']}]}}/></ChartCard>
  </div>
  <div className="bg-white rounded-xl shadow p-4 mt-4"><h3 className="font-semibold">Recent backlink activity</h3>{d.recent?.length?d.recent.map((r,i)=>(<div key={i} className="text-sm py-2 border-b break-all">{r.source_url} — {r.anchor_text} ({r.link_type}, {r.source})</div>)):<p className="text-slate-500 text-sm mt-2">No backlinks collected yet. {d.note}</p>}</div>
  </div>);
}
