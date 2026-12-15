export default function StatCard({label, value, delta}) {
  return <div className="bg-white dark:bg-slate-800 rounded-xl shadow p-4"><div className="text-sm text-slate-500">{label}</div><div className="text-2xl font-bold">{value ?? 0}</div>{delta&&<div className="text-xs text-slate-400">{delta}</div>}</div>;
}
