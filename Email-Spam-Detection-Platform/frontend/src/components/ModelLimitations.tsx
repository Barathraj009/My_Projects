import { Info } from "lucide-react";

const LIMITATIONS = [
  "Spam detection is probabilistic, not a certainty.",
  "Legitimate marketing emails may occasionally be classified as spam.",
  "New spam patterns not present in the training dataset may be missed.",
  "Model performance depends heavily on the quality and coverage of the dataset.",
  "The model analyzes text content only — not sender reputation, headers, or attachments.",
  "MailGuard is a portfolio/educational project, not a complete email security solution.",
];

export default function ModelLimitations() {
  return (
    <div className="card p-5 sm:p-6">
      <div className="mb-3 flex items-center gap-2">
        <Info size={16} className="text-ink-500" />
        <h3 className="font-display text-base font-semibold text-ink-900">Limitations to keep in mind</h3>
      </div>
      <ul className="grid grid-cols-1 gap-2 sm:grid-cols-2">
        {LIMITATIONS.map((l) => (
          <li key={l} className="font-body text-sm text-ink-500">
            • {l}
          </li>
        ))}
      </ul>
      <p className="mt-4 border-t border-ink-100 pt-3 font-body text-xs text-ink-300">
        Privacy: emails entered here are processed by this application's own local backend and
        are not automatically sent to third-party AI services. This does not guarantee absolute
        privacy or security — treat this as a portfolio/educational tool.
      </p>
    </div>
  );
}
