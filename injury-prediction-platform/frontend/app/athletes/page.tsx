"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { EmptyState } from "@/components/EmptyState";
import { ErrorBanner } from "@/components/ErrorBanner";
import { LoadingBlock } from "@/components/LoadingBlock";
import { useAuth } from "@/hooks/useAuth";
import { api } from "@/lib/api";
import type { Athlete } from "@/types/api";

export default function AthletesPage() {
  const { user, loading } = useAuth();
  const [athletes, setAthletes] = useState<Athlete[]>([]);
  const [name, setName] = useState("");
  const [age, setAge] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [ready, setReady] = useState(false);

  async function load() {
    const list = await api.athletes();
    setAthletes(list);
  }

  useEffect(() => {
    if (loading) return;
    if (!user) {
      setReady(true);
      return;
    }
    load()
      .catch((err) => setError(err instanceof Error ? err.message : "Unable to load athletes"))
      .finally(() => setReady(true));
  }, [loading, user]);

  if (loading || !ready) return <LoadingBlock label="Loading athletes" />;
  if (!user) {
    return (
      <EmptyState
        title="Sign in required"
        body="Athlete records are private to each coach account. Sign in to add athletes and view history."
      />
    );
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-semibold">Athletes</h1>
        <p className="mt-2 text-sm text-ink-700">Store only a display name and optional age. No medical records.</p>
      </div>
      {error ? <ErrorBanner message={error} /> : null}

      <form
        className="grid gap-3 rounded-2xl border border-ink-200 bg-white p-5 sm:grid-cols-[1fr_120px_auto]"
        onSubmit={async (event) => {
          event.preventDefault();
          setError(null);
          try {
            await api.createAthlete({ name, age: age ? Number(age) : undefined });
            setName("");
            setAge("");
            await load();
          } catch (err) {
            setError(err instanceof Error ? err.message : "Could not create athlete");
          }
        }}
      >
        <input
          required
          placeholder="Athlete name"
          value={name}
          onChange={(event) => setName(event.target.value)}
          className="rounded-lg border border-ink-200 px-3 py-2 text-sm"
        />
        <input
          type="number"
          min={10}
          max={100}
          placeholder="Age"
          value={age}
          onChange={(event) => setAge(event.target.value)}
          className="rounded-lg border border-ink-200 px-3 py-2 text-sm"
        />
        <button type="submit" className="rounded-xl bg-ink-900 px-4 py-2 text-sm font-semibold text-white">
          Add athlete
        </button>
      </form>

      {athletes.length === 0 ? (
        <EmptyState title="No athletes yet" body="Add a name to start saving weekly estimates." />
      ) : (
        <ul className="grid gap-3 md:grid-cols-2">
          {athletes.map((athlete) => (
            <li key={athlete.id}>
              <Link href={`/athletes/${athlete.id}`} className="block rounded-2xl border border-ink-200 bg-white p-5 hover:border-ink-700">
                <p className="font-semibold">{athlete.name}</p>
                <p className="text-sm text-ink-700">{athlete.age ? `${athlete.age} years` : "Age not set"}</p>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
