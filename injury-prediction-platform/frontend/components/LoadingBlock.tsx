export function LoadingBlock({ label = "Loading" }: { label?: string }) {
  return (
    <div role="status" className="animate-pulse rounded-2xl border border-ink-200 bg-white p-6">
      <div className="h-3 w-24 rounded bg-ink-100" />
      <div className="mt-4 h-10 w-32 rounded bg-ink-100" />
      <div className="mt-3 h-3 w-40 rounded bg-ink-100" />
      <span className="sr-only">{label}</span>
    </div>
  );
}
