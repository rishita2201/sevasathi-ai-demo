import type { SchemeRecommendation, GovernmentScheme } from "@/types";

export function SchemeMatchCard({ scheme }: { scheme: SchemeRecommendation }) {
  return (
    <div className="card p-4">
      <div className="flex items-start justify-between">
        <div>
          <p className="font-semibold">{scheme.name}</p>
          {scheme.short_code && <p className="text-xs text-slate-400">{scheme.short_code}</p>}
        </div>
        <span className="rounded-full bg-indigo-600 px-2.5 py-1 text-xs font-bold text-white">
          {scheme.match_score}% match
        </span>
      </div>
      <ul className="mt-3 space-y-1">
        {scheme.reasons.slice(0, 3).map((r, i) => (
          <li key={i} className="text-xs text-slate-600 dark:text-slate-300">{r}</li>
        ))}
      </ul>
    </div>
  );
}

export function SchemeDetailCard({ scheme }: { scheme: GovernmentScheme }) {
  return (
    <div className="card p-5 space-y-3">
      <div className="flex items-start justify-between gap-2">
        <div>
          <h3 className="font-semibold text-lg">{scheme.name}</h3>
          {scheme.short_code && <p className="text-xs text-indigo-500 font-medium">{scheme.short_code}</p>}
        </div>
        <span className="badge bg-slate-100 text-slate-600 dark:bg-navy-700 dark:text-slate-300">{scheme.category}</span>
      </div>
      <p className="text-sm text-slate-600 dark:text-slate-300">{scheme.description}</p>
      <div>
        <p className="text-xs font-semibold uppercase text-slate-400">Benefits</p>
        <p className="text-sm">{scheme.benefits}</p>
      </div>
      <div>
        <p className="text-xs font-semibold uppercase text-slate-400">Documents Required</p>
        <ul className="mt-1 flex flex-wrap gap-1.5">
          {scheme.documents_required.map((d, i) => (
            <li key={i} className="rounded-full bg-slate-100 dark:bg-navy-700 px-2.5 py-1 text-xs">{d}</li>
          ))}
        </ul>
      </div>
      <div>
        <p className="text-xs font-semibold uppercase text-slate-400">How to Apply</p>
        <p className="text-sm">{scheme.how_to_apply}</p>
      </div>
      <div className="flex items-center justify-between pt-2 border-t border-slate-100 dark:border-navy-700">
        <span className="text-xs text-slate-400">{scheme.department} · {scheme.source}</span>
        <button className="btn-primary !px-4 !py-2 text-xs">Check Eligibility</button>
      </div>
    </div>
  );
}
