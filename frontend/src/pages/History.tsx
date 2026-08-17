import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Eye, ShieldAlert, ShieldCheck, Trash2 } from "lucide-react";
import LoadingState from "../components/LoadingState";
import ErrorState from "../components/ErrorState";
import { api, extractErrorMessage } from "../services/api";
import type { HistoryListItem } from "../types";

export default function History() {
  const [items, setItems] = useState<HistoryListItem[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [deletingId, setDeletingId] = useState<number | null>(null);

  const load = async () => {
    setError(null);
    try {
      const data = await api.getHistory(100);
      setItems(data);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleDelete = async (id: number) => {
    setDeletingId(id);
    try {
      await api.deleteHistoryItem(id);
      setItems((prev) => (prev ? prev.filter((item) => item.id !== id) : prev));
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setDeletingId(null);
    }
  };

  return (
    <div className="mx-auto max-w-4xl px-4 py-10 sm:px-6 sm:py-14">
      <h1 className="font-display text-3xl font-bold tracking-tight text-ink-900">Analysis history</h1>
      <p className="mt-2 font-body text-ink-500">
        Locally stored results from this app's SQLite database. Only a truncated preview of each
        email body is kept.
      </p>

      <div className="mt-8">
        {error && <ErrorState message={error} />}
        {!error && items === null && <LoadingState label="Loading history…" />}
        {!error && items !== null && items.length === 0 && (
          <div className="card p-10 text-center">
            <p className="font-display text-base font-semibold text-ink-900">No analyses yet</p>
            <p className="mt-1 font-body text-sm text-ink-500">
              Results will appear here after you analyze an email.
            </p>
            <Link to="/analyze" className="btn-primary mt-5 inline-flex">
              Analyze an email
            </Link>
          </div>
        )}

        {items && items.length > 0 && (
          <ul className="space-y-3">
            {items.map((item) => {
              const isSpam = item.prediction === "SPAM";
              return (
                <li key={item.id} className="card flex flex-wrap items-center gap-4 p-4 sm:p-5">
                  <span
                    className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-xl ${
                      isSpam ? "bg-threat-500" : "bg-safe-500"
                    } text-white`}
                  >
                    {isSpam ? <ShieldAlert size={18} /> : <ShieldCheck size={18} />}
                  </span>

                  <div className="min-w-0 flex-1">
                    <p className="truncate font-display text-sm font-semibold text-ink-900">
                      {item.subject || "(no subject)"}
                    </p>
                    <p className="truncate font-body text-xs text-ink-500">{item.body_preview}</p>
                  </div>

                  <div className="hidden font-mono text-xs text-ink-300 sm:block">{item.model}</div>

                  <span
                    className={`badge border ${
                      isSpam
                        ? "border-threat-100 bg-threat-50 text-threat-600"
                        : "border-safe-100 bg-safe-50 text-safe-600"
                    }`}
                  >
                    {item.prediction} · {Math.round(item.spam_probability * 100)}%
                  </span>

                  <div className="flex items-center gap-2">
                    <Link
                      to={`/history/${item.id}`}
                      className="flex h-9 w-9 items-center justify-center rounded-lg border border-ink-100 text-ink-500 hover:border-ink-300 hover:text-ink-900"
                      title="View details"
                    >
                      <Eye size={16} />
                    </Link>
                    <button
                      onClick={() => handleDelete(item.id)}
                      disabled={deletingId === item.id}
                      className="flex h-9 w-9 items-center justify-center rounded-lg border border-ink-100 text-ink-500 hover:border-threat-400 hover:text-threat-600 disabled:opacity-50"
                      title="Delete"
                    >
                      <Trash2 size={16} />
                    </button>
                  </div>
                </li>
              );
            })}
          </ul>
        )}
      </div>
    </div>
  );
}
