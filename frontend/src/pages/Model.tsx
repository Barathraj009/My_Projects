import { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import LoadingState from "../components/LoadingState";
import ErrorState from "../components/ErrorState";
import ModelInfo from "../components/ModelInfo";
import ModelLimitations from "../components/ModelLimitations";
import { api, extractErrorMessage } from "../services/api";
import type { ModelInfoResponse, ModelMetrics } from "../types";

const METRIC_EXPLANATIONS: { key: Exclude<keyof ModelMetrics, "confusion_matrix">; label: string; desc: string }[] = [
  { key: "accuracy", label: "Accuracy", desc: "Share of all test emails classified correctly." },
  { key: "precision", label: "Precision", desc: "Of emails predicted spam, the share that were actually spam." },
  { key: "recall", label: "Recall", desc: "Of all actual spam emails, the share the model caught." },
  { key: "f1_score", label: "F1-score", desc: "The balance between precision and recall (used to pick the active model)." },
  { key: "roc_auc", label: "ROC-AUC", desc: "How well the model ranks spam above legitimate emails across all thresholds." },
];

const MODEL_DISPLAY_NAMES: Record<string, string> = {
  naive_bayes: "Naive Bayes",
  logistic_regression: "Logistic Regression",
};

export default function Model() {
  const [info, setInfo] = useState<ModelInfoResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.getModelInfo().then(setInfo).catch((err) => setError(extractErrorMessage(err)));
  }, []);

  if (error) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-14 sm:px-6">
        <ErrorState message={error} />
      </div>
    );
  }

  if (!info) {
    return <LoadingState label="Loading model performance…" />;
  }

  if (!info.model_available || !info.metrics) {
    return (
      <div className="mx-auto max-w-2xl px-4 py-14 sm:px-6">
        <ErrorState
          message={
            info.message ??
            "Model metrics unavailable. Train the model first: cd backend && python -m ml.train"
          }
        />
      </div>
    );
  }

  const chartData = METRIC_EXPLANATIONS.map(({ key, label }) => {
    const row: Record<string, string | number> = { metric: label };
    for (const [modelKey, metrics] of Object.entries(info.metrics!)) {
      row[MODEL_DISPLAY_NAMES[modelKey] ?? modelKey] = Math.round(metrics[key] * 1000) / 10;
    }
    return row;
  });

  return (
    <div className="mx-auto max-w-4xl px-4 py-10 sm:px-6 sm:py-14">
      <h1 className="font-display text-3xl font-bold tracking-tight text-ink-900">Model performance</h1>
      <p className="mt-2 font-body text-ink-500">
        Metrics computed on a held-out 20% test split during training — see{" "}
        <code className="rounded bg-ink-50 px-1.5 py-0.5 font-mono text-xs">backend/ml/train.py</code>. Nothing here is invented.
      </p>

      <div className="mt-8 space-y-6">
        <ModelInfo info={info} />

        <div className="card p-5 sm:p-6">
          <h2 className="mb-4 font-display text-base font-semibold text-ink-900">Naive Bayes vs. Logistic Regression</h2>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={chartData} margin={{ top: 8, right: 16, bottom: 0, left: -16 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#EEF1F8" vertical={false} />
              <XAxis dataKey="metric" tick={{ fontSize: 12, fill: "#8C9AC2" }} axisLine={false} tickLine={false} />
              <YAxis domain={[0, 100]} tickFormatter={(v) => `${v}%`} tick={{ fontSize: 12, fill: "#8C9AC2" }} axisLine={false} tickLine={false} />
              <Tooltip formatter={(v: number) => `${v}%`} contentStyle={{ borderRadius: 12, border: "1px solid #D7DDEC", fontFamily: "IBM Plex Sans" }} />
              <Legend wrapperStyle={{ fontFamily: "IBM Plex Sans", fontSize: 13 }} />
              <Bar dataKey="Naive Bayes" fill="#8C9AC2" radius={[6, 6, 0, 0]} />
              <Bar dataKey="Logistic Regression" fill="#128F68" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {Object.entries(info.metrics).map(([modelKey, metrics]) => (
          <div key={modelKey} className="card p-5 sm:p-6">
            <div className="mb-4 flex items-center justify-between">
              <h2 className="font-display text-base font-semibold text-ink-900">
                {MODEL_DISPLAY_NAMES[modelKey] ?? modelKey}
              </h2>
              {info.active_model === (MODEL_DISPLAY_NAMES[modelKey] ?? modelKey) && (
                <span className="badge border border-safe-100 bg-safe-50 text-safe-600">Active Model</span>
              )}
            </div>

            <div className="grid grid-cols-2 gap-3 sm:grid-cols-5">
              {METRIC_EXPLANATIONS.map(({ key, label, desc }) => (
                <div key={key} className="rounded-xl bg-paper px-3 py-3" title={desc}>
                  <p className="font-mono text-xl font-semibold text-ink-900">
                    {Math.round(metrics[key] * 1000) / 10}%
                  </p>
                  <p className="mt-0.5 font-body text-xs text-ink-500">{label}</p>
                </div>
              ))}
            </div>

            <div className="mt-4 grid grid-cols-2 gap-3 sm:w-1/2">
              <div className="rounded-xl bg-safe-50 px-3 py-2 text-center">
                <p className="font-mono text-lg font-semibold text-safe-600">{metrics.confusion_matrix.true_positive}</p>
                <p className="font-body text-xs text-ink-500">True Positive (spam caught)</p>
              </div>
              <div className="rounded-xl bg-safe-50 px-3 py-2 text-center">
                <p className="font-mono text-lg font-semibold text-safe-600">{metrics.confusion_matrix.true_negative}</p>
                <p className="font-body text-xs text-ink-500">True Negative (ham correct)</p>
              </div>
              <div className="rounded-xl bg-threat-50 px-3 py-2 text-center">
                <p className="font-mono text-lg font-semibold text-threat-600">{metrics.confusion_matrix.false_positive}</p>
                <p className="font-body text-xs text-ink-500">False Positive (ham flagged)</p>
              </div>
              <div className="rounded-xl bg-threat-50 px-3 py-2 text-center">
                <p className="font-mono text-lg font-semibold text-threat-600">{metrics.confusion_matrix.false_negative}</p>
                <p className="font-body text-xs text-ink-500">False Negative (spam missed)</p>
              </div>
            </div>
          </div>
        ))}

        <div className="card p-5 sm:p-6">
          <h2 className="mb-3 font-display text-base font-semibold text-ink-900">What these metrics mean</h2>
          <dl className="space-y-2">
            {METRIC_EXPLANATIONS.map(({ key, label, desc }) => (
              <div key={key} className="font-body text-sm">
                <dt className="inline font-semibold text-ink-900">{label}: </dt>
                <dd className="inline text-ink-500">{desc}</dd>
              </div>
            ))}
          </dl>
        </div>

        {info.dataset_source && (
          <div className="card p-5 sm:p-6">
            <h2 className="mb-2 font-display text-base font-semibold text-ink-900">Dataset source</h2>
            <p className="font-body text-sm text-ink-500">{info.dataset_source}</p>
          </div>
        )}

        <ModelLimitations />
      </div>
    </div>
  );
}
