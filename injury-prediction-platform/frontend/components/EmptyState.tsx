export function EmptyState({ title, body }: { title: string; body: string }) {
  return (
    <div className="rounded-2xl border border-dashed border-ink-200 bg-white px-6 py-12 text-center">
      <h3 className="text-base font-semibold text-ink-800">{title}</h3>
      <p className="mx-auto mt-2 max-w-md text-sm text-ink-700">{body}</p>
    </div>
  );
}
