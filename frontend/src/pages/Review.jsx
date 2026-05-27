import { useCallback, useEffect, useState } from "react";

import { approveRecord, flagRecord, getRecords } from "../api.js";
import EmptyState from "../components/EmptyState.jsx";
import RecordTable from "../components/RecordTable.jsx";

const initialFilters = {
  status: "",
  source: "",
  scope: "",
};

export default function Review() {
  const [filters, setFilters] = useState(initialFilters);
  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadRecords = useCallback(() => {
    setLoading(true);
    setError("");
    getRecords(Object.fromEntries(Object.entries(filters).filter(([, value]) => value)))
      .then((response) => setRecords(response.data))
      .catch(() => setError("Unable to load records."))
      .finally(() => setLoading(false));
  }, [filters]);

  useEffect(() => {
    loadRecords();
  }, [loadRecords]);

  const handleApprove = async (record) => {
    await approveRecord(record.id);
    loadRecords();
  };

  const handleFlag = async (record) => {
    const reason = window.prompt("Flag reason", record.flag_reason || "");
    if (!reason) return;
    await flagRecord(record.id, reason);
    loadRecords();
  };

  const updateFilter = (key, value) => {
    setFilters((current) => ({ ...current, [key]: value }));
  };

  return (
    <div className="space-y-5">
      <div>
        <h2 className="text-lg font-semibold text-ink">Review Records</h2>
        <p className="text-sm text-slate-500">Approve clean rows or flag records that need analyst follow-up.</p>
      </div>

      <section className="grid gap-3 rounded-md border border-slate-200 bg-white p-4 md:grid-cols-4">
        <label className="text-sm font-medium text-slate-700">
          Status
          <select
            className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            value={filters.status}
            onChange={(event) => updateFilter("status", event.target.value)}
          >
            <option value="">All</option>
            <option value="PENDING">Pending</option>
            <option value="APPROVED">Approved</option>
            <option value="FLAGGED">Flagged</option>
            <option value="FAILED">Failed</option>
          </select>
        </label>
        <label className="text-sm font-medium text-slate-700">
          Source
          <select
            className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            value={filters.source}
            onChange={(event) => updateFilter("source", event.target.value)}
          >
            <option value="">All</option>
            <option value="SAP">SAP</option>
            <option value="UTILITY">Utility</option>
            <option value="TRAVEL">Travel</option>
          </select>
        </label>
        <label className="text-sm font-medium text-slate-700">
          Scope
          <select
            className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            value={filters.scope}
            onChange={(event) => updateFilter("scope", event.target.value)}
          >
            <option value="">All</option>
            <option value="1">Scope 1</option>
            <option value="2">Scope 2</option>
            <option value="3">Scope 3</option>
          </select>
        </label>
        <div className="flex items-end">
          <button
            className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"
            onClick={() => setFilters(initialFilters)}
          >
            Clear Filters
          </button>
        </div>
      </section>

      {error && <div className="rounded-md bg-red-50 px-4 py-3 text-sm text-red-700">{error}</div>}
      {loading ? (
        <div className="rounded-md border border-slate-200 bg-white px-4 py-10 text-center text-sm text-slate-500">
          Loading records...
        </div>
      ) : records.length === 0 ? (
        <EmptyState title="No records found" detail="Adjust filters or upload data to populate the review queue." />
      ) : (
        <RecordTable records={records} onApprove={handleApprove} onFlag={handleFlag} />
      )}
    </div>
  );
}
