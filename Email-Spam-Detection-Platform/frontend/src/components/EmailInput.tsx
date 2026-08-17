import { Sparkles, Eraser, ScanSearch } from "lucide-react";

export const SPAM_EXAMPLE = {
  subject: "You Won a FREE Prize!",
  body: "Congratulations! You have been selected to receive a FREE reward. Click now to claim your prize.",
};

export const HAM_EXAMPLE = {
  subject: "Meeting Tomorrow",
  body: "Hi, just confirming that our project meeting is scheduled for 10 AM tomorrow.",
};

interface EmailInputProps {
  subject: string;
  body: string;
  onSubjectChange: (value: string) => void;
  onBodyChange: (value: string) => void;
  onAnalyze: () => void;
  onClear: () => void;
  onLoadExample: (example: { subject: string; body: string }) => void;
  loading: boolean;
  validationMessage: string | null;
}

export default function EmailInput({
  subject,
  body,
  onSubjectChange,
  onBodyChange,
  onAnalyze,
  onClear,
  onLoadExample,
  loading,
  validationMessage,
}: EmailInputProps) {
  return (
    <div className="card p-5 sm:p-7">
      <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
        <h2 className="font-display text-lg font-semibold text-ink-900">Email content</h2>
        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            onClick={() => onLoadExample(SPAM_EXAMPLE)}
            className="badge border border-threat-100 bg-threat-50 text-threat-600 hover:bg-threat-100"
          >
            Try Spam Example
          </button>
          <button
            type="button"
            onClick={() => onLoadExample(HAM_EXAMPLE)}
            className="badge border border-safe-100 bg-safe-50 text-safe-600 hover:bg-safe-100"
          >
            Try Legitimate Example
          </button>
        </div>
      </div>

      <label className="mb-1.5 block font-display text-sm font-medium text-ink-700" htmlFor="subject">
        Subject
      </label>
      <input
        id="subject"
        type="text"
        value={subject}
        onChange={(e) => onSubjectChange(e.target.value)}
        placeholder="You have won a FREE prize!"
        maxLength={500}
        className="mb-5 w-full rounded-xl border border-ink-100 bg-paper px-4 py-3 font-body text-ink-900
          placeholder:text-ink-300 focus:border-ink-300 focus:bg-surface focus:outline-none"
      />

      <div className="mb-1.5 flex items-center justify-between">
        <label className="block font-display text-sm font-medium text-ink-700" htmlFor="body">
          Email Body
        </label>
        <span className="font-mono text-xs text-ink-300">{body.length.toLocaleString()} / 20,000</span>
      </div>
      <textarea
        id="body"
        value={body}
        onChange={(e) => onBodyChange(e.target.value)}
        placeholder="Congratulations! You have been selected to receive a $5000 reward. Click here to claim your prize."
        maxLength={20000}
        rows={9}
        className="w-full resize-y rounded-xl border border-ink-100 bg-paper px-4 py-3 font-body text-ink-900
          placeholder:text-ink-300 focus:border-ink-300 focus:bg-surface focus:outline-none"
      />

      {validationMessage && (
        <p role="alert" className="mt-3 rounded-lg bg-threat-50 px-4 py-2.5 text-sm text-threat-600">
          {validationMessage}
        </p>
      )}

      <div className="mt-6 flex flex-wrap gap-3">
        <button type="button" onClick={onAnalyze} disabled={loading} className="btn-primary">
          <ScanSearch size={18} />
          {loading ? "Analyzing…" : "Analyze Email"}
        </button>
        <button type="button" onClick={onClear} className="btn-secondary">
          <Eraser size={18} />
          Clear
        </button>
        {!subject && !body && (
          <span className="flex items-center gap-1.5 font-mono text-xs text-ink-300">
            <Sparkles size={14} /> tip: try a sample above
          </span>
        )}
      </div>
    </div>
  );
}
