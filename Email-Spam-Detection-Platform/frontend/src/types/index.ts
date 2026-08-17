export interface EmailStatistics {
  characters: number;
  words: number;
  sentences: number;
  urls: number;
  numbers: number;
  exclamation_marks: number;
  special_characters: number;
  capital_letters: number;
  currency_symbols: number;
  suspicious_keywords: number;
}

export interface ImportantTerm {
  term: string;
  weight: number;
  direction: "spam" | "ham";
}

export type Prediction = "SPAM" | "NOT SPAM";
export type RiskLevel = "LOW" | "MEDIUM" | "HIGH";

export interface AnalyzeRequest {
  subject: string;
  body: string;
}

export interface AnalyzeResponse {
  prediction: Prediction;
  risk_level: RiskLevel;
  spam_probability: number;
  ham_probability: number;
  model: string;
  statistics: EmailStatistics;
  indicators: string[];
  important_terms: ImportantTerm[];
  analyzed_at: string;
  history_id: number | null;
}

export interface HistoryListItem {
  id: number;
  subject: string;
  body_preview: string;
  prediction: Prediction;
  risk_level: RiskLevel;
  spam_probability: number;
  model: string;
  created_at: string;
}

export interface HistoryDetail {
  id: number;
  subject: string;
  body_preview: string;
  prediction: Prediction;
  risk_level: RiskLevel;
  spam_probability: number;
  ham_probability: number;
  model: string;
  indicators: string[];
  important_terms: ImportantTerm[];
  statistics: EmailStatistics;
  created_at: string;
}

export interface ConfusionMatrix {
  true_negative: number;
  false_positive: number;
  false_negative: number;
  true_positive: number;
}

export interface ModelMetrics {
  accuracy: number;
  precision: number;
  recall: number;
  f1_score: number;
  roc_auc: number;
  confusion_matrix: ConfusionMatrix;
}

export interface ModelInfoResponse {
  model_available: boolean;
  active_model?: string | null;
  trained_at?: string | null;
  dataset_source?: string | null;
  dataset_size?: number | null;
  spam_count?: number | null;
  ham_count?: number | null;
  vectorizer_config?: Record<string, unknown> | null;
  metrics?: Record<string, ModelMetrics> | null;
  message?: string | null;
}

export interface HealthResponse {
  status: string;
  model_available: boolean;
  active_model?: string | null;
  database_available: boolean;
}

export interface ApiErrorShape {
  detail: string;
}
