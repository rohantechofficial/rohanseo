import { useEffect, useState } from 'react'; import { get } from '../api.js';
export default function Settings(){ const [me,setMe]=useState(null); const [err,setErr]=useState('');
 useEffect(()=>{ get('/api/auth/me').then(setMe).catch(e=>setErr(e.message)); },[]);
 return (<div><h1 className="text-2xl font-bold">Account Settings</h1>{err&&<p className="text-red-600">{err}</p>}{me&&<div className="bg-white p-4 rounded shadow mt-4 text-sm space-y-1"><p>Name: <b>{me.name}</b></p><p>Email: {me.email}</p><p>Role: {me.role} · Plan: {me.plan} · Daily limit: {me.daily_limit} analyses/day</p><p className="text-slate-500">Password reset: use the forgot-password API (POST /api/auth/forgot-password) — see API.md.</p></div>}</div>); }
