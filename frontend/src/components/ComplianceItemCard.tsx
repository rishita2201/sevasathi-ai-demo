import { Calendar, CheckCircle2, FileStack } from "lucide-react";
import type { ComplianceItem } from "@/types";
import { StatusBadge, PriorityBadge } from "./Badges";

export function ComplianceItemCard({ item, onComplete }: { item: ComplianceItem; onComplete: (id: string) => void }) {
  const nearestDeadline = item.deadlines?.find((d) => !d.completed);
  return (
    <div className="card p-4">
      <div className="flex items-start justify-between gap-2">
        <div>
          <p className="font-semibold text-sm">{item.title}</p>
          <p className="text-xs text-slate-400">{item.category} · {item.frequency}</p>
        </div>
        <div className="flex flex-col items-end gap-1.5">
          <StatusBadge status={item.status} />
          <PriorityBadge priority={item.priority} />
        </div>
      </div>
      <p className="mt-2 text-xs text-slate-600 dark:text-slate-300">{item.description}</p>
      {item.is_demo_data && (
        <p className="mt-1 text-[11px] text-amber-600 dark:text-amber-400">⚠ Demo/synthetic compliance data</p>
      )}
      {nearestDeadline && (
        <div className="mt-3 flex items-center gap-1.5 text-xs text-slate-500">
          <Calendar size={13} /> Due {new Date(nearestDeadline.due_date).toLocaleDateString()}
        </div>
      )}
      {item.documents_required?.length > 0 && (
        <div className="mt-1 flex items-center gap-1.5 text-xs text-slate-500">
          <FileStack size={13} /> {item.documents_required.slice(0, 2).join(", ")}
          {item.documents_required.length > 2 ? ` +${item.documents_required.length - 2}` : ""}
        </div>
      )}
      {item.status !== "completed" && (
        <button onClick={() => onComplete(item.id)}
                className="mt-3 inline-flex items-center gap-1.5 text-xs font-semibold text-emerald-600 hover:underline">
          <CheckCircle2 size={14} /> Mark Complete
        </button>
      )}
    </div>
  );
}
