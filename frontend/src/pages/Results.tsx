import { Link, useLocation, useNavigate } from "react-router-dom";
import { ArrowLeft, History as HistoryIcon } from "lucide-react";
import PredictionCard from "../components/PredictionCard";
import ProbabilityChart from "../components/ProbabilityChart";
import StatisticsCard from "../components/StatisticsCard";
import IndicatorList from "../components/IndicatorList";
import ImportantTerms from "../components/ImportantTerms";
import ModelLimitations from "../components/ModelLimitations";
import ErrorState from "../components/ErrorState";
import type { AnalyzeResponse } from "../types";

interface LocationState {
  result: AnalyzeResponse;
  subject: string;
  body: string;
}

export default function Results() {
  const location = useLocation();
  const navigate = useNavigate();
  const state = location.state as LocationState | null;

  if (!state?.result) {
    return (
      <div className="mx-auto max-w-2xl px-4 py-14 sm:px-6">
        <ErrorState
          message="No analysis result to show. Analyze an email first."
          action={
            <button onClick={() => navigate("/analyze")} className="btn-primary shrink-0">
              Go to Analyze
            </button>
          }
        />
      </div>
    );
  }

  const { result, subject, body } = state;

  return (
    <div className="mx-auto max-w-4xl px-4 py-10 sm:px-6 sm:py-14">
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <Link to="/analyze" className="flex items-center gap-1.5 font-body text-sm text-ink-500 hover:text-ink-900">
          <ArrowLeft size={16} /> Back to Analyze
        </Link>
        <Link to="/history" className="flex items-center gap-1.5 font-body text-sm text-ink-500 hover:text-ink-900">
          <HistoryIcon size={16} /> View History
        </Link>
      </div>

      <h1 className="font-display text-3xl font-bold tracking-tight text-ink-900">Analysis result</h1>
      {subject && (
        <p className="mt-1 truncate font-body text-ink-500">
          Subject: <span className="text-ink-700">{subject}</span>
        </p>
      )}
      {body && (
        <p className="mt-1 max-w-2xl truncate font-body text-xs text-ink-300" title={body}>
          {body}
        </p>
      )}

      <div className="mt-8 space-y-6">
        <PredictionCard result={result} timestamp={result.analyzed_at} />

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <ProbabilityChart spamProbability={result.spam_probability} hamProbability={result.ham_probability} />
          <StatisticsCard statistics={result.statistics} />
        </div>

        <IndicatorList indicators={result.indicators} prediction={result.prediction} />
        <ImportantTerms terms={result.important_terms} />
        <ModelLimitations />
      </div>
    </div>
  );
}
