import type { EmailStatistics } from "../types";

const STAT_LABELS: { key: keyof EmailStatistics; label: string }[] = [
  { key: "characters", label: "Characters" },
  { key: "words", label: "Words" },
  { key: "sentences", label: "Sentences" },
  { key: "urls", label: "URLs" },
  { key: "numbers", label: "Numbers" },
  { key: "exclamation_marks", label: "Exclamation Marks" },
  { key: "special_characters", label: "Special Characters" },
  { key: "capital_letters", label: "Capital Letters" },
  { key: "currency_symbols", label: "Currency Symbols" },
  { key: "suspicious_keywords", label: "Suspicious Keywords" },
];

export default function StatisticsCard({ statistics }: { statistics: EmailStatistics }) {
  return (
    <div className="card p-5 sm:p-6">
      <h3 className="mb-4 font-display text-base font-semibold text-ink-900">Email statistics</h3>
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-5">
        {STAT_LABELS.map(({ key, label }) => (
          <div key={key} className="rounded-xl bg-paper px-3 py-3">
            <p className="font-mono text-2xl font-semibold text-ink-900">{statistics[key]}</p>
            <p className="mt-0.5 font-body text-xs text-ink-500">{label}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
