"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { Disclaimer } from "@/components/Disclaimer";
import { EmptyState } from "@/components/EmptyState";
import { ErrorBanner } from "@/components/ErrorBanner";
import { LoadingBlock } from "@/components/LoadingBlock";
import { RiskCard } from "@/components/RiskCard";
import { useAuth } from "@/hooks/useAuth";
import { api } from "@/lib/api";
import { formatDate } from "@/lib/format";
import type { Athlete, AthletePrediction, HealthStatus, ModelInfo } from "@/types/api";

export default function DashboardPage() {
  const { user, loading: authLoading } = useAuth();
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [model, setModel] = useState<ModelInfo | null>(null);
  const [athletes, setAthletes] = useState<Athlete[]>([]);
  const [latest, setLatest] = useState<Record<string, AthletePrediction | undefined>>({});
  const [error, setError] = useState<string | null>(null);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        const [h, m] = await Promise.all([api.health(), api.modelInfo()]);
        if (cancelled) return;
        setHealth(h);
        setModel(m);
        if (user) {
          const list = await api.athletes();
          if (cancelled) return;
          setAthletes(list);
          const pairs = await Promise.all(
            list.map(async (athlete) => {
              const history = await api.athletePredictions(athlete.id);
              return [athlete.id, history[0]] as const;
            }),
          );
          if (!cancelled) setLatest(Object.fromEntries(pairs));
        }
      } catch (err) {
        if (!cancelled) setError(err instanceof Error ? err.message : "Unable to load dashboard");
      } finally {
        if (!cancelled) setReady(true);
      }
    }
    if (!authLoading) load();
    return () => {
      cancelled = true;
    };
  }, [authLoading, user]);

  if (authLoading || !ready) {
    return (
      <div className="grid gap-4 md:grid-cols-2">
        <LoadingBlock />
        <LoadingBlock />
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-semibold tracking-tight">Dashboard</h1>
        <p className="mt-2 max-w-2xl text-sm text-ink-700">
          Review athlete risk estimates from the trained HistGradientBoosting model. The system reports
          probabilities, not diagnoses.
        </p>
      </div>

      {error ? <ErrorBanner message={error} /> : null}
      <Disclaimer text={model?.disclaimer} />

      <section className="grid gap-4 md:grid-cols-3">
        <div className="rounded-2xl border border-ink-200 bg-white p-5">
          <p className="text-xs uppercase tracking-wide text-ink-700">API status</p>
          <p className="mt-2 text-xl font-semibold">{health?.status ?? "unknown"}</p>
          <p className="mt-1 text-sm text-ink-700">Model loaded: {health?.model_loaded ? "yes" : "no"}</p>
        </div>
        <div className="rounded-2xl border border-ink-200 bg-white p-5">
          <p className="text-xs uppercase tracking-wide text-ink-700">Model</p>
          <p className="mt-2 text-xl font-semibold">{model?.model_name ?? "—"}</p>
          <p className="mt-1 text-sm text-ink-700">
            {model?.feature_count ?? 0} features · threshold {model?.threshold ?? "—"}
          </p>
        </div>
        <div className="rounded-2xl border border-ink-200 bg-white p-5">
          <p className="text-xs uppercase tracking-wide text-ink-700">Athletes</p>
          <p className="mt-2 text-xl font-semibold">{user ? athletes.length : "Sign in"}</p>
          <p className="mt-1 text-sm text-ink-700">History is stored per signed-in coach account.</p>
        </div>
      </section>

      {!user ? (
        <EmptyState
          title="Sign in to track athletes"
          body="You can still generate a one-off estimate without an account. Sign in to save athletes and compare weekly history."
        />
      ) : athletes.length === 0 ? (
        <EmptyState
          title="No athletes yet"
          body="Add an athlete, then generate a weekly estimate to see risk history here."
        />
      ) : (
        <section className="grid gap-4 md:grid-cols-2">
          {athletes.map((athlete) => {
            const last = latest[athlete.id];
            return (
              <Link
                key={athlete.id}
                href={`/athletes/${athlete.id}`}
                className="rounded-2xl border border-ink-200 bg-white p-5 transition hover:border-ink-700"
              >
                <div className="flex items-start justify-between gap-4">
                  <div>
                    <h2 className="text-lg font-semibold">{athlete.name}</h2>
                    <p className="text-sm text-ink-700">{athlete.age ? `${athlete.age} years` : "Age not set"}</p>
                  </div>
                  {last ? (
                    <span className="text-sm tabular-nums text-ink-700">{formatDate(last.created_at)}</span>
                  ) : null}
                </div>
                <div className="mt-4">
                  {last ? (
                    <RiskCard probability={last.probability} riskLevel={last.risk_level} compact />
                  ) : (
                    <p className="text-sm text-ink-700">No estimates yet</p>
                  )}
                </div>
              </Link>
            );
          })}
        </section>
      )}

      <div className="flex flex-col gap-3 sm:flex-row">
        <Link href="/predict" className="rounded-xl bg-ink-900 px-4 py-3 text-center text-sm font-semibold text-white">
          New weekly estimate
        </Link>
        <Link href="/athletes" className="rounded-xl border border-ink-200 bg-white px-4 py-3 text-center text-sm font-semibold">
          Manage athletes
        </Link>
      </div>
    </div>
  );
}
