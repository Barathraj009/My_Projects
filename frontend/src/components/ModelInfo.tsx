import { Cpu, Database, Layers } from "lucide-react";
import type { ModelInfoResponse } from "../types";

export default function ModelInfo({ info }: { info: ModelInfoResponse }) {
  return (
    <div className="card grid grid-cols-1 divide-y divide-ink-100 sm:grid-cols-3 sm:divide-x sm:divide-y-0">
      <div className="flex items-start gap-3 p-6">
        <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-ink-900 text-safe-400">
          <Cpu size={18} />
        </span>
        <div>
          <p className="font-mono text-xs uppercase tracking-wide text-ink-300">Active Model</p>
          <p className="font-display text-lg font-semibold text-ink-900">{info.active_model}</p>
        </div>
      </div>
      <div className="flex items-start gap-3 p-6">
        <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-ink-900 text-safe-400">
          <Database size={18} />
        </span>
        <div>
          <p className="font-mono text-xs uppercase tracking-wide text-ink-300">Training Dataset</p>
          <p className="font-display text-lg font-semibold text-ink-900">
            {info.dataset_size?.toLocaleString()} emails
          </p>
          <p className="font-body text-xs text-ink-500">
            {info.spam_count?.toLocaleString()} spam / {info.ham_count?.toLocaleString()} ham
          </p>
        </div>
      </div>
      <div className="flex items-start gap-3 p-6">
        <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-ink-900 text-safe-400">
          <Layers size={18} />
        </span>
        <div>
          <p className="font-mono text-xs uppercase tracking-wide text-ink-300">TF-IDF Vocabulary</p>
          <p className="font-display text-lg font-semibold text-ink-900">
            {String(info.vectorizer_config?.vocabulary_size ?? "—")} terms
          </p>
          <p className="font-body text-xs text-ink-500">
            n-grams {String(info.vectorizer_config?.ngram_range ?? "")}
          </p>
        </div>
      </div>
    </div>
  );
}
