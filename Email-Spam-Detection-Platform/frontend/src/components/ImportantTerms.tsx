import type { ImportantTerm } from "../types";

export default function ImportantTerms({ terms }: { terms: ImportantTerm[] }) {
  if (terms.length === 0) {
    return null;
  }

  return (
    <div className="card p-5 sm:p-6">
      <h3 className="mb-1 font-display text-base font-semibold text-ink-900">Detected terms</h3>
      <p className="mb-4 font-body text-sm text-ink-500">
        Words in this email that most influenced the model's decision, ranked by contribution weight.
      </p>
      <div className="flex flex-wrap gap-2">
        {terms.map((term) => (
          <span
            key={term.term}
            className={`badge border ${
              term.direction === "spam"
                ? "border-threat-100 bg-threat-50 text-threat-600"
                : "border-safe-100 bg-safe-50 text-safe-600"
            }`}
            title={`Contribution weight: ${term.weight}`}
          >
            {term.term}
          </span>
        ))}
      </div>
    </div>
  );
}
