import type {
  Athlete,
  AthletePrediction,
  HealthStatus,
  ModelInfo,
  PredictionResult,
  TokenResponse,
  User,
  WeeklyFeatures,
} from "@/types/api";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

function token(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("ipp_token");
}

export function setToken(value: string | null) {
  if (typeof window === "undefined") return;
  if (value) localStorage.setItem("ipp_token", value);
  else localStorage.removeItem("ipp_token");
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  headers.set("Content-Type", "application/json");
  const auth = token();
  if (auth) headers.set("Authorization", `Bearer ${auth}`);

  const res = await fetch(`${API_URL}${path}`, { ...init, headers });
  if (res.status === 204) return undefined as T;
  const body = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new ApiError(body.detail || body.error || "Request failed", res.status);
  }
  return body as T;
}

export const api = {
  health: () => request<HealthStatus>("/api/v1/health"),
  modelInfo: () => request<ModelInfo>("/api/v1/model/info"),
  predict: (features: WeeklyFeatures, athleteId?: string) =>
    request<PredictionResult>(
      `/api/v1/predictions${athleteId ? `?athlete_id=${athleteId}` : ""}`,
      { method: "POST", body: JSON.stringify(features) },
    ),
  register: (email: string, password: string) =>
    request<User>("/api/v1/auth/register", { method: "POST", body: JSON.stringify({ email, password }) }),
  login: (email: string, password: string) =>
    request<TokenResponse>("/api/v1/auth/login", { method: "POST", body: JSON.stringify({ email, password }) }),
  me: () => request<User>("/api/v1/auth/me"),
  athletes: () => request<Athlete[]>("/api/v1/athletes"),
  createAthlete: (payload: { name: string; age?: number; notes?: string }) =>
    request<Athlete>("/api/v1/athletes", { method: "POST", body: JSON.stringify(payload) }),
  athlete: (id: string) => request<Athlete>(`/api/v1/athletes/${id}`),
  athletePredictions: (id: string) => request<AthletePrediction[]>(`/api/v1/athletes/${id}/predictions`),
};
