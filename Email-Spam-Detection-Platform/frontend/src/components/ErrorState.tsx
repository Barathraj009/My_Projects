import { CircleAlert } from "lucide-react";
import type { ReactNode } from "react";

export default function ErrorState({ message, action }: { message: string; action?: ReactNode }) {
  return (
    <div className="card flex flex-col items-start gap-3 border-threat-100 bg-threat-50 p-6 sm:flex-row sm:items-center">
      <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-threat-500 text-white">
        <CircleAlert size={20} />
      </span>
      <div className="flex-1">
        <p className="font-display text-sm font-semibold text-threat-600">Something needs attention</p>
        <p className="font-body text-sm text-ink-700">{message}</p>
      </div>
      {action}
    </div>
  );
}
