import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../auth.jsx';
const NAV=[['/dashboard','Dashboard'],['/backlinks','Backlink Checker'],['/referring','Referring Domains'],['/competitors','Competitor Analysis'],['/broken','Broken Link Checker'],['/authority','Authority Checker'],['/seo','Website SEO Analyzer'],['/bulk','Bulk URL Checker'],['/keywords','Keyword Rank Tracker'],['/internal','Internal Link Checker'],['/reports','Reports'],['/settings','Account Settings']];
export default function Layout({children}) {
  const {user, logout} = useAuth(); const loc=useLocation(); const nav=useNavigate();
  return (<div className="flex min-h-screen">
    <aside className="w-64 bg-slate-900 text-white p-4 hidden md:block">
      <Link to="/" className="font-bold text-lg">R <span className="text-violet-400">RohanSEO</span><div className="text-xs font-normal text-slate-400">SEO Tools</div></Link>
      <nav className="mt-6 space-y-1">{NAV.map(([to,label])=>(<Link key={to} to={to} className={`block px-3 py-2 rounded ${loc.pathname===to?'bg-violet-600':'hover:bg-slate-800'}`}>{label}</Link>))}{user?.role==='admin'&&<Link to="/admin" className="block px-3 py-2 rounded hover:bg-slate-800">Admin Panel</Link>}</nav>
    </aside>
    <div className="flex-1"><header className="bg-white shadow p-4 flex justify-between items-center"><span className="font-semibold">{user?.name||'Guest'}</span><div className="space-x-2"><button onClick={()=>document.documentElement.classList.toggle('dark')} className="px-3 py-1 border rounded">Dark/Light</button>{user?<button onClick={()=>{logout();nav('/login');}} className="px-3 py-1 bg-violet-600 text-white rounded">Logout</button>:<Link to="/login" className="px-3 py-1 bg-violet-600 text-white rounded">Login</Link>}</div></header><main className="p-6">{children}</main></div>
  </div>);
}
