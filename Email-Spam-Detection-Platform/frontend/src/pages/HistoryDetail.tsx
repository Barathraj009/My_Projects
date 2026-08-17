import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { ArrowLeft } from "lucide-react";
import PredictionCard from "../components/PredictionCard";
import ProbabilityChart from "../components/ProbabilityChart";
import StatisticsCard from "../components/StatisticsCard";
import IndicatorList from "../components/IndicatorList";
import ImportantTerms from "../components/ImportantTerms";
import LoadingState from "../components/LoadingState";
import ErrorState from "../components/ErrorState";
import { api, extractErrorMessage } from "../services/api";
import type { HistoryDetail as HistoryDetailType } from "../types";

export default function HistoryDetail() {
  const { id } = useParams<{ id: string }>();
  const [item, setItem] = useState<HistoryDetailType | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;
    setError(null);
    setItem(null);
    api
      .getHistoryItem(Number(id))
      .then(setItem)
      .catch((err) => setError(extractErrorMessage(err)));
  }, [id]);

  return (
    <div className="mx-auto max-w-4xl px-4 py-10 sm:px-6 sm:py-14">
      <Link to="/history" className="flex items-center gap-1.5 font-body text-sm text-ink-500 hover:text-ink-900">
        <ArrowLeft size={16} /> Back to History
      </Link>

      <div className="mt-6">
        {error && <ErrorState message={error} />}
        {!error && !item && <LoadingState label="Loading analysis…" />}

        {item && (
          <div className="space-y-6">
            <div>
              <h1 className="font-display text-3xl font-bold tracking-tight text-ink-900">
                {item.subject || "(no subject)"}
              </h1>
              {item.body_preview && (
                <p className="mt-2 max-w-2xl font-body text-sm text-ink-500">{item.body_preview}</p>
              )}
            </div>

            <PredictionCard result={item} timestamp={item.created_at} />

            <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
              <ProbabilityChart spamProbability={item.spam_probability} hamProbability={item.ham_probability} />
              <StatisticsCard statistics={item.statistics} />
            </div>

            <IndicatorList indicators={item.indicators} prediction={item.prediction} />
            <ImportantTerms terms={item.important_terms} />
          </div>
        )}
      </div>
    </div>
  );
}
