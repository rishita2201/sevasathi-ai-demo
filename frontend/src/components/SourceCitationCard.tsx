import { ExternalLink } from "lucide-react";
import type { SourceCitation } from "@/types";
import { SourceBadge } from "./Badges";

export function SourceCitationCard({ source }: { source: SourceCitation }) {
  return (
    <div className="flex items-start justify-between gap-3 rounded-lg border border-slate-100 dark:border-navy-700 p-3 bg-slate-50/60 dark:bg-navy-800/60">
      <div>
        <p className="text-sm font-semibold">{source.title}</p>
        <p className="text-xs text-slate-500 dark:text-slate-400">{source.department} · {source.source}</p>
      </div>
      <div className="flex flex-col items-end gap-1.5 shrink-0">
        <SourceBadge verified={source.is_verified_source} />
        {source.source_url && (
          <a href={source.source_url} target="_blank" rel="noreferrer"
             className="inline-flex items-center gap-1 text-xs font-medium text-indigo-600 hover:underline">
            View Source <ExternalLink size={12} />
          </a>
        )}
      </div>
    </div>
  );
}
