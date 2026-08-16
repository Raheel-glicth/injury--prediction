export function Disclaimer({ text }: { text?: string }) {
  return (
    <p className="rounded-lg border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-950">
      {text ??
        "This is a model-generated injury-risk estimate based on training-load data. It is not a medical diagnosis and does not mean an athlete will get injured."}
    </p>
  );
}
