import { FileText } from "lucide-react";
import type { GovernmentService } from "@/types";

export function ServiceCard({ service, onOpen }: { service: GovernmentService; onOpen: () => void }) {
  return (
    <button onClick={onOpen} className="card p-5 text-left transition hover:-translate-y-0.5 hover:shadow-soft">
      <div className="flex items-center gap-3">
        <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-indigo-50 dark:bg-indigo-900/30 text-indigo-600">
          <FileText size={18} />
        </div>
        <div>
          <p className="font-semibold text-sm">{service.name}</p>
          <p className="text-xs text-slate-400">{service.category}</p>
        </div>
      </div>
      <p className="mt-3 text-sm text-slate-600 dark:text-slate-300 line-clamp-2">{service.description}</p>
    </button>
  );
}
