import axios, { AxiosError } from "axios";
import type {
  AnalyzeRequest,
  AnalyzeResponse,
  HealthResponse,
  HistoryDetail,
  HistoryListItem,
  ModelInfoResponse,
} from "../types";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

const client = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
});

/**
 * Every backend error response follows FastAPI's { detail: string } shape
 * (see app/main.py's global exception handler and HTTPException usages).
 * This turns that into a single friendly, readable message.
 */
export function extractErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const axiosError = error as AxiosError<{ detail?: string }>;
    if (axiosError.response?.data?.detail) {
      return axiosError.response.data.detail;
    }
    if (axiosError.response?.status === 503) {
      return "The ML model is not available on the server right now.";
    }
    if (axiosError.code === "ECONNABORTED") {
      return "The request timed out. Please try again.";
    }
    if (!axiosError.response) {
      return "Could not reach the MailGuard backend. Is it running?";
    }
  }
  return "Something went wrong. Please try again.";
}

export const api = {
  async health(): Promise<HealthResponse> {
    const res = await client.get<HealthResponse>("/api/health");
    return res.data;
  },

  async analyze(payload: AnalyzeRequest): Promise<AnalyzeResponse> {
    const res = await client.post<AnalyzeResponse>("/api/analyze", payload);
    return res.data;
  },

  async getHistory(limit = 50): Promise<HistoryListItem[]> {
    const res = await client.get<HistoryListItem[]>("/api/history", {
      params: { limit },
    });
    return res.data;
  },

  async getHistoryItem(id: number): Promise<HistoryDetail> {
    const res = await client.get<HistoryDetail>(`/api/history/${id}`);
    return res.data;
  },

  async deleteHistoryItem(id: number): Promise<void> {
    await client.delete(`/api/history/${id}`);
  },

  async getModelInfo(): Promise<ModelInfoResponse> {
    const res = await client.get<ModelInfoResponse>("/api/model-info");
    return res.data;
  },
};
