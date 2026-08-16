"use client";

import { useEffect, useState } from "react";
import { Disclaimer } from "@/components/Disclaimer";
import { ErrorBanner } from "@/components/ErrorBanner";
import { FactorBars } from "@/components/FactorBars";
import { PredictionForm } from "@/components/PredictionForm";
import { RiskCard } from "@/components/RiskCard";
import { useAuth } from "@/hooks/useAuth";
import { api } from "@/lib/api";
import { formatDateTime } from "@/lib/format";
import type { Athlete, PredictionResult, WeeklyFeatures } from "@/types/api";

export default function PredictPage() {
  const { user } = useAuth();
  const [athletes, setAthletes] = useState<Athlete[]>([]);
  const [athleteId, setAthleteId] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<PredictionResult | null>(null);

  useEffect(() => {
    if (!user) return;
    api.athletes().then(setAthletes).catch(() => undefined);
  }, [user]);

  async function onSubmit(features: WeeklyFeatures) {
    setSubmitting(true);
    setError(null);
    try {
      const prediction = await api.predict(features, athleteId || undefined);
      setResult(prediction);
      window.scrollTo({ top: 0, behavior: "smooth" });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Prediction failed");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-semibold tracking-tight">Weekly risk estimate</h1>
        <p className="mt-2 max-w-2xl text-sm text-ink-700">
          Enter one week of training data. The backend applies the trained threshold and returns a
          probability, not a diagnosis.
        </p>
      </div>

      <Disclaimer />
      {error ? <ErrorBanner message={error} /> : null}

      {result ? (
        <section className="grid gap-6 lg:grid-cols-[280px_1fr]">
          <RiskCard probability={result.probability} riskLevel={result.risk_level} />
          <div className="rounded-2xl border border-ink-200 bg-white p-6">
            <dl className="grid gap-3 text-sm sm:grid-cols-2">
              <div>
                <dt className="text-ink-700">Model prediction</dt>
                <dd className="font-medium">{result.prediction === 1 ? "Elevated risk class" : "Below threshold"}</dd>
              </div>
              <div>
                <dt className="text-ink-700">Model version</dt>
                <dd className="font-medium">{result.model_version}</dd>
              </div>
              <div>
                <dt className="text-ink-700">Threshold used</dt>
                <dd className="font-medium">{result.threshold_used}</dd>
              </div>
              <div>
                <dt className="text-ink-700">Generated</dt>
                <dd className="font-medium">{formatDateTime(result.created_at)}</dd>
              </div>
            </dl>
            <p className="mt-4 text-sm text-ink-700">{result.disclaimer}</p>
            <div className="mt-6">
              <FactorBars factors={result.top_factors} />
            </div>
          </div>
        </section>
      ) : null}

      {user ? (
        <label className="block max-w-md text-sm">
          <span className="font-medium text-ink-800">Attach to athlete (optional)</span>
          <select
            className="mt-1 w-full rounded-lg border border-ink-200 bg-white px-3 py-2"
            value={athleteId}
            onChange={(event) => setAthleteId(event.target.value)}
          >
            <option value="">Do not attach</option>
            {athletes.map((athlete) => (
              <option key={athlete.id} value={athlete.id}>
                {athlete.name}
              </option>
            ))}
          </select>
        </label>
      ) : (
        <p className="text-sm text-ink-700">Sign in if you want this estimate saved to an athlete history.</p>
      )}

      <PredictionForm submitting={submitting} onSubmit={onSubmit} />
    </div>
  );
}
