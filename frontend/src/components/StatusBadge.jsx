const styles = {
  PENDING: "bg-blue-50 text-blue-700 ring-blue-200",
  APPROVED: "bg-slate-100 text-slate-700 ring-slate-200",
  FLAGGED: "bg-yellow-100 text-yellow-800 ring-yellow-300",
  FAILED: "bg-red-100 text-red-800 ring-red-300",
  DONE: "bg-emerald-50 text-emerald-700 ring-emerald-200",
  PROCESSING: "bg-blue-50 text-blue-700 ring-blue-200",
};

export default function StatusBadge({ status }) {
  return (
    <span className={`inline-flex rounded-full px-2 py-1 text-xs font-semibold ring-1 ${styles[status] || styles.PENDING}`}>
      {status}
    </span>
  );
}
