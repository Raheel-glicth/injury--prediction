import type { RiskLevel } from "@/types/api";

export function formatPercent(value: number): string {
  return `${Math.round(value * 100)}%`;
}

export function formatDate(iso: string): string {
  return new Intl.DateTimeFormat("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  }).format(new Date(iso));
}

export function formatDateTime(iso: string): string {
  return new Intl.DateTimeFormat("en-US", {
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit",
  }).format(new Date(iso));
}

export function riskLabel(level: RiskLevel): string {
  if (level === "high") return "High risk";
  if (level === "medium") return "Medium risk";
  return "Low risk";
}

export function riskClasses(level: RiskLevel): string {
  if (level === "high") return "bg-red-50 text-risk-high border-red-200";
  if (level === "medium") return "bg-amber-50 text-risk-medium border-amber-200";
  return "bg-emerald-50 text-risk-low border-emerald-200";
}
