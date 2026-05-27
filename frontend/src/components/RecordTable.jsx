import StatusBadge from "./StatusBadge.jsx";

const rowStyles = {
  FLAGGED: "bg-amberSoft",
  FAILED: "bg-redSoft",
  APPROVED: "bg-slate-50 text-slate-500",
};

export default function RecordTable({ records, onApprove, onFlag, compact = false }) {
  return (
    <div className="overflow-hidden rounded-md border border-slate-200 bg-white">
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-slate-200 text-sm">
          <thead className="bg-slate-50 text-left text-xs uppercase text-slate-500">
            <tr>
              <th className="px-3 py-3">Date</th>
              <th className="px-3 py-3">Source</th>
              <th className="px-3 py-3">Scope</th>
              <th className="px-3 py-3">Category</th>
              <th className="px-3 py-3">Quantity</th>
              <th className="px-3 py-3">Unit</th>
              <th className="px-3 py-3">Status</th>
              <th className="px-3 py-3">Flag Reason</th>
              {!compact && <th className="px-3 py-3">Actions</th>}
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {records.map((record) => (
              <tr key={record.id} className={rowStyles[record.status] || "bg-white"}>
                <td className="whitespace-nowrap px-3 py-3">{record.activity_date || "-"}</td>
                <td className="whitespace-nowrap px-3 py-3">{record.source_type}</td>
                <td className="whitespace-nowrap px-3 py-3">Scope {record.scope}</td>
                <td className="whitespace-nowrap px-3 py-3">{record.category || "-"}</td>
                <td className="whitespace-nowrap px-3 py-3">{record.quantity ?? "-"}</td>
                <td className="whitespace-nowrap px-3 py-3">{record.unit || "-"}</td>
                <td className="whitespace-nowrap px-3 py-3">
                  <div className="flex items-center gap-2">
                    {record.status === "APPROVED" && <span aria-hidden="true">✓</span>}
                    <StatusBadge status={record.status} />
                  </div>
                </td>
                <td className="min-w-56 px-3 py-3 text-slate-600">{record.flag_reason || "-"}</td>
                {!compact && (
                  <td className="whitespace-nowrap px-3 py-3">
                    <div className="flex gap-2">
                      <button
                        className="rounded-md bg-emerald-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-emerald-700"
                        disabled={record.status === "APPROVED"}
                        onClick={() => onApprove(record)}
                      >
                        Approve
                      </button>
                      <button
                        className="rounded-md bg-yellow-500 px-3 py-1.5 text-xs font-semibold text-ink hover:bg-yellow-600"
                        onClick={() => onFlag(record)}
                      >
                        Flag
                      </button>
                    </div>
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
