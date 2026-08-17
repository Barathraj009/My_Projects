import { ShieldAlert, ShieldCheck, Gauge, Cpu, Clock } from "lucide-react";
import type { AnalyzeResponse, HistoryDetail } from "../types";

interface PredictionCardProps {
  result: AnalyzeResponse | HistoryDetail;
  timestamp: string;
}

const riskStyles: Record<string, string> = {
  LOW: "bg-safe-50 text-safe-600 border-safe-100",
  MEDIUM: "bg-flag-400/10 text-flag-500 border-flag-400/30",
  HIGH: "bg-threat-50 text-threat-600 border-threat-100",
};

export default function PredictionCard({ result, timestamp }: PredictionCardProps) {
  const isSpam = result.prediction === "SPAM";
  const spamPct = Math.round(result.spam_probability * 100);
  const hamPct = Math.round(result.ham_probability * 100);

  return (
    <div
      className={`card overflow-hidden border-2 ${
        isSpam ? "border-threat-100" : "border-safe-100"
      }`}
    >
      <div className={`flex items-center gap-4 px-6 py-6 sm:px-8 ${isSpam ? "bg-threat-50" : "bg-safe-50"}`}>
        <span
          className={`flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl ${
            isSpam ? "bg-threat-500 text-white" : "bg-safe-500 text-white"
          }`}
        >
          {isSpam ? <ShieldAlert size={28} /> : <ShieldCheck size={28} />}
        </span>
        <div>
          <p className={`font-display text-2xl font-bold tracking-tight ${isSpam ? "text-threat-600" : "text-safe-600"}`}>
            {result.prediction}
          </p>
          <p className="font-body text-sm text-ink-500">
            {isSpam
              ? "This email has characteristics associated with spam."
              : "This email is consistent with legitimate messages."}
          </p>
        </div>
        <span
          className={`badge ml-auto border ${riskStyles[result.risk_level]}`}
          title="Application-level risk interpretation, not a universal standard"
        >
          <Gauge size={13} /> {result.risk_level} RISK
        </span>
      </div>

      <div className="grid grid-cols-2 divide-x divide-ink-100 border-t border-ink-100 sm:grid-cols-4">
        <div className="px-5 py-4">
          <p className="font-mono text-xs uppercase tracking-wide text-ink-300">Spam probability</p>
          <p className="font-display text-xl font-semibold text-threat-600">{spamPct}%</p>
        </div>
        <div className="px-5 py-4">
          <p className="font-mono text-xs uppercase tracking-wide text-ink-300">Legitimate probability</p>
          <p className="font-display text-xl font-semibold text-safe-600">{hamPct}%</p>
        </div>
        <div className="px-5 py-4">
          <p className="flex items-center gap-1 font-mono text-xs uppercase tracking-wide text-ink-300">
            <Cpu size={12} /> Model
          </p>
          <p className="font-display text-sm font-semibold text-ink-900">{result.model}</p>
        </div>
        <div className="px-5 py-4">
          <p className="flex items-center gap-1 font-mono text-xs uppercase tracking-wide text-ink-300">
            <Clock size={12} /> Analyzed
          </p>
          <p className="font-display text-sm font-semibold text-ink-900">
            {new Date(timestamp).toLocaleString(undefined, {
              month: "short",
              day: "numeric",
              hour: "2-digit",
              minute: "2-digit",
            })}
          </p>
        </div>
      </div>
    </div>
  );
}
