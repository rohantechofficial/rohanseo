export default function ChartCard({title, children}) {
  return <div className="bg-white dark:bg-slate-800 rounded-xl shadow p-4"><h3 className="font-semibold mb-3">{title}</h3>{children}</div>;
}
