import { LoaderCircle } from "lucide-react";

export default function LoadingState({ label = "Loading…" }: { label?: string }) {
  return (
    <div className="flex flex-col items-center justify-center gap-3 py-16 text-ink-500">
      <LoaderCircle size={28} className="animate-spin text-safe-500" />
      <p className="font-body text-sm">{label}</p>
    </div>
  );
}
