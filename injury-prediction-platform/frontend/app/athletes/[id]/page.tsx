"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { EmptyState } from "@/components/EmptyState";
import { ErrorBanner } from "@/components/ErrorBanner";
import { LoadingBlock } from "@/components/LoadingBlock";
import { RiskCard } from "@/components/RiskCard";
import { api } from "@/lib/api";
import { formatDate, formatPercent, riskLabel } from "@/lib/format";
import type { Athlete, AthletePrediction } from "@/types/api";

export default function AthleteHistoryPage() {
  const params = useParams<{ id: string }>();
  const [athlete, setAthlete] = useState<Athlete | null>(null);
  const [history, setHistory] = useState<AthletePrediction[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    async function load() {
      try {
        const [a, h] = await Promise.all([api.athlete(params.id), api.athletePredictions(params.id)]);
        setAthlete(a);
        setHistory(h);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Unable to load athlete");
      } finally {
        setReady(true);
      }
    }
    load();
  }, [params.id]);

  if (!ready) return <LoadingBlock label="Loading history" />;
  if (error) return <ErrorBanner message={error} />;
  if (!athlete) return <EmptyState title="Athlete not found" body="This athlete does not exist or you do not have access." />;

  const latest = history[0];
  const maxProb = Math.max(...history.map((item) => item.probability), 0.01);

  return (
    <div className="space-y-8">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-3xl font-semibold">{athlete.name}</h1>
          <p className="mt-1 text-sm text-ink-700">{athlete.age ? `${athlete.age} years` : "Age not set"}</p>
        </div>
        <Link href={`/predict`} className="rounded-xl bg-ink-900 px-4 py-2 text-center text-sm font-semibold text-white">
          New estimate
        </Link>
      </div>

      {latest ? <RiskCard probability={latest.probability} riskLevel={latest.risk_level} /> : null}

      {history.length === 0 ? (
        <EmptyState title="No history yet" body="Generate a weekly estimate and attach it to this athlete." />
      ) : (
        <>
          <section className="rounded-2xl border border-ink-200 bg-white p-5">
            <h2 className="text-sm font-semibold">Probability over time</h2>
            <div className="mt-4 flex h-32 items-end gap-2">
              {[...history].reverse().map((item) => (
                <div key={item.id} className="flex flex-1 flex-col items-center gap-1">
                  <div
                    className="w-full rounded-t bg-ink-700"
                    style={{ height: `${Math.max(8, (item.probability / maxProb) * 100)}%` }}
                    title={formatPercent(item.probability)}
                  />
                  <span className="text-[10px] text-ink-700">{formatDate(item.created_at).split(",")[0]}</span>
                </div>
              ))}
            </div>
          </section>

          <div className="overflow-x-auto rounded-2xl border border-ink-200 bg-white">
            <table className="min-w-full text-left text-sm">
              <thead className="border-b border-ink-200 text-xs uppercase tracking-wide text-ink-700">
                <tr>
                  <th className="px-4 py-3">Date</th>
                  <th className="px-4 py-3">Probability</th>
                  <th className="px-4 py-3">Risk</th>
                  <th className="px-4 py-3">Model</th>
                </tr>
              </thead>
              <tbody>
                {history.map((item) => (
                  <tr key={item.id} className="border-b border-ink-100 last:border-0">
                    <td className="px-4 py-3">{formatDate(item.created_at)}</td>
                    <td className="px-4 py-3 tabular-nums">{formatPercent(item.probability)}</td>
                    <td className="px-4 py-3">{riskLabel(item.risk_level)}</td>
                    <td className="px-4 py-3">{item.model_version}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
}
