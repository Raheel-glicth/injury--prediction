"use client";

import { useMemo, useState } from "react";
import { DEFAULT_FEATURES, FIELD_SECTIONS, type WeeklyFeatures } from "@/types/api";

export function PredictionForm({
  submitting,
  onSubmit,
}: {
  submitting: boolean;
  onSubmit: (features: WeeklyFeatures) => Promise<void>;
}) {
  const [values, setValues] = useState<WeeklyFeatures>(DEFAULT_FEATURES);
  const [error, setError] = useState<string | null>(null);

  const invalid = useMemo(() => {
    return FIELD_SECTIONS.flatMap((s) => s.fields).some((field) => {
      const value = values[field.key];
      return Number.isNaN(value) || value < field.min || value > field.max;
    });
  }, [values]);

  return (
    <form
      noValidate
      className="space-y-8"
      onSubmit={async (event) => {
        event.preventDefault();
        setError(null);
        if (invalid) {
          setError("Check the highlighted fields. Values must stay within the allowed ranges.");
          return;
        }
        await onSubmit(values);
      }}
    >
      {FIELD_SECTIONS.map((section) => (
        <section key={section.title} className="rounded-2xl border border-ink-200 bg-white p-5 sm:p-6">
          <h2 className="text-lg font-semibold text-ink-900">{section.title}</h2>
          <p className="mt-1 text-sm text-ink-700">{section.description}</p>
          <div className="mt-5 grid gap-5 sm:grid-cols-2">
            {section.fields.map((field) => {
              const value = values[field.key];
              const out = value < field.min || value > field.max;
              return (
                <label key={field.key} className="block">
                  <span className="flex items-baseline justify-between gap-2 text-sm font-medium text-ink-800">
                    {field.label}
                    <span className="text-xs font-normal text-ink-700">{field.unit}</span>
                  </span>
                  <input
                    type="number"
                    min={field.min}
                    max={field.max}
                    step={field.step}
                    value={value}
                    aria-describedby={`${field.key}-hint`}
                    className={`mt-1 w-full rounded-lg border px-3 py-2 text-sm ${
                      out ? "border-red-400 bg-red-50" : "border-ink-200 bg-white"
                    }`}
                    onChange={(event) =>
                      setValues((current) => ({
                        ...current,
                        [field.key]: Number(event.target.value),
                      }))
                    }
                  />
                  <span id={`${field.key}-hint`} className="mt-1 block text-xs text-ink-700">
                    {field.hint}
                  </span>
                </label>
              );
            })}
          </div>
        </section>
      ))}

      {error ? <p className="text-sm text-red-700">{error}</p> : null}

      <button
        type="submit"
        disabled={submitting}
        className="w-full rounded-xl bg-ink-900 px-4 py-3 text-sm font-semibold text-white disabled:opacity-60 sm:w-auto"
      >
        {submitting ? "Estimating risk…" : "Generate risk estimate"}
      </button>
    </form>
  );
}
