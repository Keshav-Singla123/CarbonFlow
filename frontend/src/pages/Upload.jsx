import { useState } from "react";

import { uploadFile } from "../api.js";
import EmptyState from "../components/EmptyState.jsx";
import RecordTable from "../components/RecordTable.jsx";
import StatusBadge from "../components/StatusBadge.jsx";

const sources = [
  { key: "sap", title: "SAP Export", hint: "German flat file: fuel and procurement activity" },
  { key: "utility", title: "Utility Green Button", hint: "Electricity consumption and billing periods" },
  { key: "travel", title: "Corporate Travel", hint: "Flights, hotel nights, and ground travel" },
];

export default function Upload() {
  const [files, setFiles] = useState({});
  const [results, setResults] = useState({});
  const [loading, setLoading] = useState({});

  const handleUpload = async (source) => {
    if (!files[source]) return;
    setLoading((current) => ({ ...current, [source]: true }));
    setResults((current) => ({ ...current, [source]: null }));

    try {
      const response = await uploadFile(source, files[source]);
      setResults((current) => ({
        ...current,
        [source]: { ok: true, data: response.data },
      }));
    } catch (error) {
      setResults((current) => ({
        ...current,
        [source]: {
          ok: false,
          message: error.response?.data?.detail || "Upload failed.",
        },
      }));
    } finally {
      setLoading((current) => ({ ...current, [source]: false }));
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-lg font-semibold text-ink">Upload Data</h2>
        <p className="text-sm text-slate-500">Use the CSV samples in `backend/sample_data` to test parsing and review.</p>
      </div>

      <div className="grid gap-4 lg:grid-cols-3">
        {sources.map((source) => (
          <section key={source.key} className="rounded-md border border-slate-200 bg-white p-5">
            <div className="mb-4">
              <h3 className="font-semibold text-ink">{source.title}</h3>
              <p className="mt-1 text-sm text-slate-500">{source.hint}</p>
            </div>
            <input
              className="block w-full rounded-md border border-slate-300 bg-white text-sm file:mr-3 file:border-0 file:bg-slate-100 file:px-3 file:py-2 file:text-sm file:font-medium file:text-ink"
              type="file"
              accept=".csv"
              onChange={(event) =>
                setFiles((current) => ({ ...current, [source.key]: event.target.files?.[0] }))
              }
            />
            <button
              className="mt-4 w-full rounded-md bg-forest px-4 py-2 text-sm font-semibold text-white hover:bg-emerald-800"
              disabled={!files[source.key] || loading[source.key]}
              onClick={() => handleUpload(source.key)}
            >
              {loading[source.key] ? "Uploading..." : "Upload & Ingest"}
            </button>

            {results[source.key]?.ok && (
              <div className="mt-4 rounded-md bg-emerald-50 p-3 text-sm text-emerald-800">
                Batch #{results[source.key].data.batch.id} ingested with{" "}
                {results[source.key].data.batch.row_count} rows and{" "}
                {results[source.key].data.batch.error_count} flagged/failed rows.
              </div>
            )}
            {results[source.key] && !results[source.key].ok && (
              <div className="mt-4 rounded-md bg-red-50 p-3 text-sm text-red-700">
                {results[source.key].message}
              </div>
            )}
          </section>
        ))}
      </div>

      <section className="space-y-4">
        <h2 className="text-lg font-semibold text-ink">Parsed Row Preview</h2>
        {Object.entries(results).filter(([, result]) => result?.ok).length === 0 && (
          <EmptyState title="No parsed preview yet" detail="Upload a CSV to see the first parsed records." />
        )}
        {Object.entries(results).map(([source, result]) => {
          if (!result?.ok) return null;
          return (
            <div key={source} className="space-y-3">
              <div className="flex items-center gap-3">
                <h3 className="font-semibold uppercase text-slate-700">{source}</h3>
                <StatusBadge status={result.data.batch.status} />
              </div>
              <RecordTable records={result.data.records} compact />
            </div>
          );
        })}
      </section>
    </div>
  );
}
