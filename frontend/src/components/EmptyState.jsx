export default function EmptyState({ title, detail }) {
  return (
    <div className="rounded-md border border-dashed border-slate-300 bg-white px-4 py-10 text-center">
      <h3 className="text-sm font-semibold text-ink">{title}</h3>
      {detail && <p className="mt-1 text-sm text-slate-500">{detail}</p>}
    </div>
  );
}
