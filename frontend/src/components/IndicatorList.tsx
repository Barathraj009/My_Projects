import { AlertTriangle } from "lucide-react";

export default function IndicatorList({ indicators, prediction }: { indicators: string[]; prediction: string }) {
  return (
    <div className="card p-5 sm:p-6">
      <h3 className="mb-1 font-display text-base font-semibold text-ink-900">
        Why was this classified as {prediction}?
      </h3>
      <p className="mb-4 font-body text-sm text-ink-500">
        Indicators detected in this specific email — not a fixed template.
      </p>
      <ul className="space-y-2.5">
        {indicators.map((indicator, i) => (
          <li key={i} className="flex items-start gap-2.5 rounded-xl bg-paper px-4 py-3">
            <AlertTriangle size={16} className="mt-0.5 shrink-0 text-flag-500" />
            <span className="font-body text-sm text-ink-700">{indicator}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
