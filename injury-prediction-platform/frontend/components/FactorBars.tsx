import type { FeatureContribution } from "@/types/api";

export function FactorBars({ factors }: { factors: FeatureContribution[] }) {
  if (!factors.length) {
    return <p className="text-sm text-ink-700">No factor attributions are available for this model run.</p>;
  }
  const max = Math.max(...factors.map((f) => f.importance), 0.001);
  return (
    <div>
      <h3 className="text-sm font-semibold text-ink-800">Model factors</h3>
      <p className="mt-1 text-xs text-ink-700">
        Global permutation importance from the trained model. These are associations, not medical causes.
      </p>
      <ul className="mt-4 space-y-3">
        {factors.map((factor) => (
          <li key={factor.feature}>
            <div className="mb-1 flex items-baseline justify-between gap-3 text-sm">
              <span className="font-medium text-ink-800">{factor.label}</span>
              <span className="tabular-nums text-ink-700">{factor.importance.toFixed(3)}</span>
            </div>
            <div className="h-2 overflow-hidden rounded-full bg-ink-100">
              <div
                className="h-full rounded-full bg-ink-700"
                style={{ width: `${Math.max(6, (factor.importance / max) * 100)}%` }}
              />
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}
