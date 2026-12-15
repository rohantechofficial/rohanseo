import { Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/Layout.jsx';
import Landing from './pages/Landing.jsx'; import Login from './pages/Login.jsx'; import Register from './pages/Register.jsx';
import Dashboard from './pages/Dashboard.jsx'; import BacklinkChecker from './pages/BacklinkChecker.jsx';
import ReferringDomains from './pages/ReferringDomains.jsx'; import Competitor from './pages/Competitor.jsx';
import BrokenLinks from './pages/BrokenLinks.jsx'; import Authority from './pages/Authority.jsx';
import SeoAnalyzer from './pages/SeoAnalyzer.jsx'; import BulkChecker from './pages/BulkChecker.jsx';
import KeywordTracker from './pages/KeywordTracker.jsx'; import InternalLinks from './pages/InternalLinks.jsx';
import Reports from './pages/Reports.jsx'; import Settings from './pages/Settings.jsx'; import Admin from './pages/Admin.jsx';
import { useAuth } from './auth.jsx';
function Guard({children}) { const {user}=useAuth(); return user?children:<Navigate to="/login"/>; }
function Page({children}) { return <Layout>{children}</Layout>; }
export default function App(){ return (<Routes>
<Route path="/" element={<Landing/>}/><Route path="/login" element={<Login/>}/><Route path="/register" element={<Register/>}/>
<Route path="/dashboard" element={<Guard><Page><Dashboard/></Page></Guard>}/>
<Route path="/backlinks" element={<Guard><Page><BacklinkChecker/></Page></Guard>}/>
<Route path="/referring" element={<Guard><Page><ReferringDomains/></Page></Guard>}/>
<Route path="/competitors" element={<Guard><Page><Competitor/></Page></Guard>}/>
<Route path="/broken" element={<Guard><Page><BrokenLinks/></Page></Guard>}/>
<Route path="/authority" element={<Guard><Page><Authority/></Page></Guard>}/>
<Route path="/seo" element={<Guard><Page><SeoAnalyzer/></Page></Guard>}/>
<Route path="/bulk" element={<Guard><Page><BulkChecker/></Page></Guard>}/>
<Route path="/keywords" element={<Guard><Page><KeywordTracker/></Page></Guard>}/>
<Route path="/internal" element={<Guard><Page><InternalLinks/></Page></Guard>}/>
<Route path="/reports" element={<Guard><Page><Reports/></Page></Guard>}/>
<Route path="/settings" element={<Guard><Page><Settings/></Page></Guard>}/>
<Route path="/admin" element={<Guard><Page><Admin/></Page></Guard>}/>
<Route path="*" element={<Navigate to="/"/>}/>
</Routes>); }
