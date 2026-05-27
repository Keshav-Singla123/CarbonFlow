import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { getBatch } from "../api.js";
import EmptyState from "../components/EmptyState.jsx";
import RecordTable from "../components/RecordTable.jsx";
import StatusBadge from "../components/StatusBadge.jsx";

export default function BatchDetail() {
  const { id } = useParams();
  const [batch, setBatch] = useState(null);
  const [summary, setSummary] = useState(null);
  const [records, setRecords] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    getBatch(id)
      .then((response) => {
        setBatch(response.data.batch);
        setSummary(response.data.summary);
        setRecords(response.data.records);
      })
      .catch(() => setError("Unable to load batch."));
  }, [id]);

  if (error) {
    return <div className="rounded-md bg-red-50 px-4 py-3 text-sm text-red-700">{error}</div>;
  }

  if (!batch) {
    return <div className="rounded-md border border-slate-200 bg-white px-4 py-10 text-center text-sm text-slate-500">Loading batch...</div>;
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <Link className="text-sm font-medium text-forest hover:underline" to="/">
            Back to dashboard
          </Link>
          <h2 className="mt-2 text-lg font-semibold text-ink">{batch.file_name}</h2>
          <p className="text-sm text-slate-500">
            {batch.source_type} uploaded {new Date(batch.uploaded_at).toLocaleString()}
          </p>
        </div>
        <StatusBadge status={batch.status} />
      </div>

      <section className="grid gap-4 md:grid-cols-4">
        <SummaryCard label="Parsed" value={summary?.parsed ?? 0} />
        <SummaryCard label="Flagged" value={summary?.flagged ?? 0} />
        <SummaryCard label="Failed" value={summary?.failed ?? 0} />
        <SummaryCard label="Approved" value={summary?.approved ?? 0} />
      </section>

      {records.length === 0 ? (
        <EmptyState title="No records for this batch" />
      ) : (
        <RecordTable records={records} compact />
      )}
    </div>
  );
}

function SummaryCard({ label, value }) {
  return (
    <div className="rounded-md border border-slate-200 bg-white p-4">
      <p className="text-sm text-slate-500">{label}</p>
      <p className="mt-1 text-2xl font-semibold text-ink">{value}</p>
    </div>
  );
}
