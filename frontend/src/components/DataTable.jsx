export default function DataTable({columns, rows}) {
  if (!rows?.length) return <p className="text-slate-500 py-4">No data yet.</p>;
  return <div className="overflow-x-auto"><table className="min-w-full text-sm"><thead><tr>{columns.map(c=><th key={c} className="text-left p-2 border-b">{c}</th>)}</tr></thead><tbody>{rows.map((r,i)=><tr key={i} className="border-b">{columns.map(c=><td key={c} className="p-2 break-all">{String(r[c] ?? '')}</td>)}</tr>)}</tbody></table></div>;
}
