export type RiskLevel = "low" | "medium" | "high";

export interface FeatureContribution {
  feature: string;
  label: string;
  importance: number;
  value: number | null;
}

export interface PredictionResult {
  id: string;
  prediction: number;
  probability: number;
  risk_level: RiskLevel;
  model_version: string;
  threshold_used: number;
  top_factors: FeatureContribution[];
  created_at: string;
  disclaimer: string;
}

export interface HealthStatus {
  status: string;
  model_loaded: boolean;
  model_name: string | null;
  environment: string;
}

export interface ModelInfo {
  model_name: string;
  version: string;
  feature_count: number;
  prediction_type: string;
  threshold: number;
  risk_levels: string[];
  disclaimer: string;
}

export interface Athlete {
  id: string;
  name: string;
  age: number | null;
  notes: string | null;
  created_at: string;
}

export interface AthletePrediction {
  id: string;
  probability: number;
  risk_level: RiskLevel;
  prediction: number;
  model_version: string;
  created_at: string;
}

export interface User {
  id: string;
  email: string;
  is_active: boolean;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export interface WeeklyFeatures {
  "total kms": number;
  "max km one day": number;
  "total km Z3-4": number;
  "total km Z5-T1-T2": number;
  "total km Z3-Z4-Z5-T1-T2": number;
  "nr. sessions": number;
  "nr. tough sessions (effort in Z5, T1 or T2)": number;
  "nr. days with interval session": number;
  "nr. rest days": number;
  "avg recovery": number;
  "min recovery": number;
  "max recovery": number;
  "avg exertion": number;
  "min exertion": number;
  "max exertion": number;
  "avg training success": number;
  "min training success": number;
  "max training success": number;
  "nr. strength trainings": number;
  "total hours alternative training": number;
  "max km Z3-4 one day": number;
  "max km Z5-T1-T2 one day": number;
}

export interface FieldSpec {
  key: keyof WeeklyFeatures;
  label: string;
  unit: string;
  min: number;
  max: number;
  step: number;
  hint: string;
}

export const FIELD_SECTIONS: { title: string; description: string; fields: FieldSpec[] }[] = [
  {
    title: "Training load",
    description: "Distance and session volume for the current week.",
    fields: [
      { key: "total kms", label: "Weekly running distance", unit: "km/week", min: 0, max: 250, step: 0.5, hint: "Total kilometres run this week." },
      { key: "max km one day", label: "Longest single day", unit: "km", min: 0, max: 80, step: 0.5, hint: "Longest run on any one day." },
      { key: "nr. sessions", label: "Running sessions", unit: "sessions", min: 0, max: 21, step: 1, hint: "Number of running workouts this week." },
      { key: "nr. rest days", label: "Rest days", unit: "days", min: 0, max: 7, step: 1, hint: "Full rest days with no training." },
    ],
  },
  {
    title: "Intensity",
    description: "Time and distance spent in harder heart-rate zones.",
    fields: [
      { key: "total km Z3-4", label: "Zone 3–4 distance", unit: "km", min: 0, max: 150, step: 0.5, hint: "Moderate-to-hard aerobic work." },
      { key: "total km Z5-T1-T2", label: "Zone 5 / T1 / T2 distance", unit: "km", min: 0, max: 80, step: 0.5, hint: "High-intensity and race-pace work." },
      { key: "total km Z3-Z4-Z5-T1-T2", label: "All quality distance", unit: "km", min: 0, max: 200, step: 0.5, hint: "Combined quality kilometres." },
      { key: "nr. tough sessions (effort in Z5, T1 or T2)", label: "Tough sessions", unit: "sessions", min: 0, max: 10, step: 1, hint: "Sessions with Z5, T1, or T2 effort." },
      { key: "nr. days with interval session", label: "Interval days", unit: "days", min: 0, max: 7, step: 1, hint: "Days that included interval work." },
      { key: "max km Z3-4 one day", label: "Longest Z3–4 day", unit: "km", min: 0, max: 50, step: 0.5, hint: "Most Z3–4 kilometres in a single day." },
      { key: "max km Z5-T1-T2 one day", label: "Longest high-intensity day", unit: "km", min: 0, max: 30, step: 0.5, hint: "Most Z5/T1/T2 kilometres in a single day." },
    ],
  },
  {
    title: "Recovery & perceived effort",
    description: "Subjective scores on a 0–1 scale from the original dataset.",
    fields: [
      { key: "avg recovery", label: "Average recovery", unit: "0–1", min: 0, max: 1, step: 0.01, hint: "How recovered the athlete felt on average." },
      { key: "min recovery", label: "Lowest recovery", unit: "0–1", min: 0, max: 1, step: 0.01, hint: "Worst recovery score this week." },
      { key: "max recovery", label: "Highest recovery", unit: "0–1", min: 0, max: 1, step: 0.01, hint: "Best recovery score this week." },
      { key: "avg exertion", label: "Average exertion", unit: "0–1", min: 0, max: 1, step: 0.01, hint: "Average perceived training strain." },
      { key: "min exertion", label: "Lowest exertion", unit: "0–1", min: 0, max: 1, step: 0.01, hint: "Easiest session this week." },
      { key: "max exertion", label: "Highest exertion", unit: "0–1", min: 0, max: 1, step: 0.01, hint: "Hardest session this week." },
    ],
  },
  {
    title: "Performance & other training",
    description: "Training-success ratings and non-running work.",
    fields: [
      { key: "avg training success", label: "Average training success", unit: "0–1", min: 0, max: 1, step: 0.01, hint: "How well sessions went overall." },
      { key: "min training success", label: "Lowest training success", unit: "0–1", min: 0, max: 1, step: 0.01, hint: "Least successful session." },
      { key: "max training success", label: "Highest training success", unit: "0–1", min: 0, max: 1, step: 0.01, hint: "Most successful session." },
      { key: "nr. strength trainings", label: "Strength sessions", unit: "sessions", min: 0, max: 10, step: 1, hint: "Gym or strength workouts." },
      { key: "total hours alternative training", label: "Alternative training", unit: "hours", min: 0, max: 20, step: 0.25, hint: "Cycling, swimming, or other cross-training." },
    ],
  },
];

export const DEFAULT_FEATURES: WeeklyFeatures = {
  "total kms": 45,
  "max km one day": 16,
  "total km Z3-4": 12,
  "total km Z5-T1-T2": 3,
  "total km Z3-Z4-Z5-T1-T2": 15,
  "nr. sessions": 6,
  "nr. tough sessions (effort in Z5, T1 or T2)": 2,
  "nr. days with interval session": 2,
  "nr. rest days": 1,
  "avg recovery": 0.45,
  "min recovery": 0.25,
  "max recovery": 0.7,
  "avg exertion": 0.5,
  "min exertion": 0.2,
  "max exertion": 0.8,
  "avg training success": 0.55,
  "min training success": 0.3,
  "max training success": 0.8,
  "nr. strength trainings": 2,
  "total hours alternative training": 1,
  "max km Z3-4 one day": 8,
  "max km Z5-T1-T2 one day": 2,
};
