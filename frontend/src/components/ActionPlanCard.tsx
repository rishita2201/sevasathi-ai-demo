import { ArrowRight } from "lucide-react";
import type { RecommendedAction } from "@/types";
import { PriorityBadge } from "./Badges";

export function ActionPlanCard({ actions, title = "Your Next 3 Actions" }: { actions: RecommendedAction[]; title?: string }) {
  if (!actions?.length) return null;
  return (
    <div className="card p-5">
      <h4 className="font-semibold mb-3 flex items-center gap-2">🎯 {title}</h4>
      <ol className="space-y-3">
        {actions.slice(0, 3).map((a, i) => (
          <li key={i} className="flex items-start gap-3">
            <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-indigo-600 text-xs font-bold text-white">
              {i + 1}
            </span>
            <div className="flex-1">
              <p className="text-sm font-medium">{a.title}</p>
              <div className="mt-1 flex flex-wrap items-center gap-2 text-xs text-slate-500">
                <PriorityBadge priority={a.priority} />
                <span>⏱ {a.estimated_effort}</span>
                {a.deadline && <span>📅 {a.deadline}</span>}
              </div>
            </div>
            <ArrowRight size={16} className="mt-1 text-slate-300" />
          </li>
        ))}
      </ol>
    </div>
  );
}
