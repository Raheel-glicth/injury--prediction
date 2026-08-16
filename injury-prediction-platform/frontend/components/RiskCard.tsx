import { formatPercent, riskClasses, riskLabel } from "@/lib/format";
import type { RiskLevel } from "@/types/api";

export function RiskCard({
  probability,
  riskLevel,
  compact = false,
}: {
  probability: number;
  riskLevel: RiskLevel;
  compact?: boolean;
}) {
  return (
    <div className={`rounded-2xl border p-6 ${riskClasses(riskLevel)}`}>
      <p className="text-xs font-semibold uppercase tracking-[0.18em]">Injury risk estimate</p>
      <p className={`${compact ? "mt-2 text-4xl" : "mt-3 text-6xl"} font-semibold tabular-nums`}>
        {formatPercent(probability)}
      </p>
      <p className="mt-2 text-sm font-medium uppercase tracking-wide">{riskLabel(riskLevel)}</p>
      <p className="mt-3 text-xs opacity-80">Model probability, not a diagnosis.</p>
    </div>
  );
}
