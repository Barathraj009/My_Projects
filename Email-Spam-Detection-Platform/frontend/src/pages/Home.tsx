import { Link } from "react-router-dom";
import {
  ArrowRight,
  Binary,
  BrainCircuit,
  FileSearch,
  Gauge,
  Mail,
  ShieldCheck,
  SplitSquareVertical,
} from "lucide-react";

const PIPELINE = [
  { n: "01", title: "Subject + Body", desc: "You provide the raw email text — nothing is pre-labeled.", icon: Mail },
  { n: "02", title: "Text Preprocessing", desc: "Lowercasing, whitespace and punctuation normalization, stopword handling — while preserving spam signals like URLs, $ amounts, and \"!!!\".", icon: FileSearch },
  { n: "03", title: "TF-IDF Vectorization", desc: "The cleaned text is converted into weighted unigram + bigram features using the vectorizer fitted during training.", icon: Binary },
  { n: "04", title: "ML Classification", desc: "A trained Naive Bayes or Logistic Regression model — whichever scored higher on F1 — scores the vector.", icon: BrainCircuit },
  { n: "05", title: "Probability + Explanation", desc: "You get a spam/legitimate probability, a risk level, and the specific terms and patterns that influenced it.", icon: Gauge },
];

const FEATURES = [
  "Real scikit-learn models, trained on a real labeled email dataset",
  "TF-IDF term explanations generated per-email, not templated",
  "Interpretable statistics: URLs, currency symbols, capitalization, more",
  "Model comparison page with genuine accuracy / F1 / ROC-AUC",
  "Local SQLite analysis history you can review or delete",
  "Plain-text rendering of email content — never executed as HTML",
];

const STACK = [
  "React + TypeScript + Vite", "Tailwind CSS", "FastAPI", "SQLAlchemy + SQLite",
  "scikit-learn", "pandas / NumPy", "TF-IDF", "Recharts",
];

export default function Home() {
  return (
    <div className="mx-auto max-w-6xl px-4 pb-24 sm:px-6">
      {/* Hero */}
      <section className="grid grid-cols-1 items-center gap-10 py-14 sm:py-20 lg:grid-cols-2">
        <div>
          <span className="badge border border-safe-100 bg-safe-50 text-safe-600">
            <ShieldCheck size={13} /> NLP + Machine Learning
          </span>
          <h1 className="mt-5 font-display text-4xl font-bold leading-[1.1] tracking-tight text-ink-900 sm:text-5xl">
            Is this email spam?
          </h1>
          <p className="mt-4 max-w-md font-body text-lg text-ink-500">
            Analyze email content using NLP and machine learning. MailGuard detects
            unwanted, promotional, and scam-style emails — and explains exactly why.
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <Link to="/analyze" className="btn-primary">
              Analyze Email <ArrowRight size={18} />
            </Link>
            <Link to="/model" className="btn-secondary">
              View Model Performance
            </Link>
          </div>
        </div>

        {/* Signature element: scanning envelope */}
        <div className="relative mx-auto flex h-64 w-full max-w-sm items-center justify-center overflow-hidden rounded-3xl border border-ink-100 bg-ink-900 sm:h-72">
          <div className="absolute inset-x-8 top-0 h-1/2 overflow-hidden opacity-70">
            <div className="h-1 w-full bg-gradient-to-r from-transparent via-safe-400 to-transparent animate-scan" />
          </div>
          <Mail size={110} strokeWidth={1.1} className="text-ink-300" />
          <span className="absolute bottom-5 left-1/2 -translate-x-1/2 rounded-full border border-white/10 bg-white/5 px-3 py-1 font-mono text-[11px] tracking-wide text-safe-400">
            scanning content…
          </span>
        </div>
      </section>

      {/* How it works */}
      <section className="py-10">
        <h2 className="font-display text-2xl font-bold text-ink-900">How it works</h2>
        <p className="mt-2 max-w-2xl font-body text-ink-500">
          Every email you submit runs through the same five-stage pipeline used to train the model.
        </p>
        <div className="mt-8 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-5">
          {PIPELINE.map(({ n, title, desc, icon: Icon }) => (
            <div key={n} className="card flex flex-col gap-3 p-5">
              <div className="flex items-center justify-between">
                <span className="font-mono text-xs text-ink-300">{n}</span>
                <Icon size={18} className="text-safe-500" />
              </div>
              <p className="font-display text-sm font-semibold text-ink-900">{title}</p>
              <p className="font-body text-xs leading-relaxed text-ink-500">{desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* ML models */}
      <section className="py-10">
        <h2 className="font-display text-2xl font-bold text-ink-900">Two models, compared honestly</h2>
        <div className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div className="card p-6">
            <SplitSquareVertical size={20} className="text-safe-500" />
            <p className="mt-3 font-display text-base font-semibold text-ink-900">Multinomial Naive Bayes</p>
            <p className="mt-1 font-body text-sm text-ink-500">
              A fast, probabilistic baseline well suited to sparse text features like TF-IDF counts.
            </p>
          </div>
          <div className="card p-6">
            <BrainCircuit size={20} className="text-safe-500" />
            <p className="mt-3 font-display text-base font-semibold text-ink-900">Logistic Regression</p>
            <p className="mt-1 font-body text-sm text-ink-500">
              A linear classifier whose coefficients also power the per-email term explanations.
            </p>
          </div>
        </div>
        <p className="mt-4 font-body text-sm text-ink-500">
          The better performer by F1-score on a held-out test set is selected automatically —
          see the <Link to="/model" className="font-medium text-safe-600 underline underline-offset-2">Model page</Link> for real numbers.
        </p>
      </section>

      {/* Features + stack */}
      <section className="grid grid-cols-1 gap-8 py-10 lg:grid-cols-2">
        <div>
          <h2 className="font-display text-2xl font-bold text-ink-900">Features</h2>
          <ul className="mt-6 space-y-3">
            {FEATURES.map((f) => (
              <li key={f} className="flex items-start gap-2.5 font-body text-sm text-ink-700">
                <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-safe-500" />
                {f}
              </li>
            ))}
          </ul>
        </div>
        <div>
          <h2 className="font-display text-2xl font-bold text-ink-900">Technology stack</h2>
          <div className="mt-6 flex flex-wrap gap-2">
            {STACK.map((s) => (
              <span key={s} className="badge border border-ink-100 bg-surface text-ink-700">
                {s}
              </span>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}
