import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { getBatches, getStats } from "../api.js";
import EmptyState from "../components/EmptyState.jsx";
import StatusBadge from "../components/StatusBadge.jsx";

const statLabels = [
  ["total", "Total Records"],
  ["pending", "Pending Review"],
  ["approved", "Approved"],
  ["flagged", "Flagged"],
];

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [batches, setBatches] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([getStats(), getBatches()])
      .then(([statsResponse, batchesResponse]) => {
        setStats(statsResponse.data);
        setBatches(batchesResponse.data.slice(0, 8));
      })
      .catch(() => setError("Unable to load dashboard data."));
  }, []);

  return (
    <div className="space-y-6">
      {error && <div className="rounded-md bg-red-50 px-4 py-3 text-sm text-red-700">{error}</div>}

      <section className="grid gap-4 md:grid-cols-4">
        {statLabels.map(([key, label]) => (
          <div key={key} className="rounded-md border border-slate-200 bg-white p-5">
            <p className="text-sm text-slate-500">{label}</p>
            <p className="mt-2 text-3xl font-semibold text-ink">{stats?.[key] ?? 0}</p>
          </div>
        ))}
      </section>

      <section>
        <div className="mb-3 flex items-center justify-between">
          <h2 className="text-lg font-semibold text-ink">Recent Batches</h2>
          <Link className="text-sm font-medium text-forest hover:underline" to="/upload">
            Upload data
          </Link>
        </div>

        {batches.length === 0 ? (
          <EmptyState title="No batches yet" detail="Upload one of the sample CSV files to start reviewing records." />
        ) : (
          <div className="overflow-hidden rounded-md border border-slate-200 bg-white">
            <table className="min-w-full divide-y divide-slate-200 text-sm">
              <thead className="bg-slate-50 text-left text-xs uppercase text-slate-500">
                <tr>
                  <th className="px-4 py-3">File Name</th>
                  <th className="px-4 py-3">Source</th>
                  <th className="px-4 py-3">Uploaded</th>
                  <th className="px-4 py-3">Rows</th>
                  <th className="px-4 py-3">Errors</th>
                  <th className="px-4 py-3">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {batches.map((batch) => (
                  <tr key={batch.id} className="hover:bg-slate-50">
                    <td className="px-4 py-3">
                      <Link className="font-medium text-forest hover:underline" to={`/batches/${batch.id}`}>
                        {batch.file_name}
                      </Link>
                    </td>
                    <td className="px-4 py-3">{batch.source_type}</td>
                    <td className="px-4 py-3">{new Date(batch.uploaded_at).toLocaleString()}</td>
                    <td className="px-4 py-3">{batch.row_count}</td>
                    <td className="px-4 py-3">{batch.error_count}</td>
                    <td className="px-4 py-3"><StatusBadge status={batch.status} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
