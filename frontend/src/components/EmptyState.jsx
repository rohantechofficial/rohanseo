export default function EmptyState({title, hint}) {
  return <div className="bg-white dark:bg-slate-800 rounded-xl shadow p-8 text-center"><h3 className="font-semibold text-lg">{title}</h3><p className="text-slate-500 mt-2">{hint}</p></div>;
}
