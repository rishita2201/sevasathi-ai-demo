import { useEffect, useMemo, useState } from "react";
import { AlertTriangle, CheckCircle2, Clock, ShieldCheck } from "lucide-react";
import { listCompliance, updateComplianceStatus, getComplianceCalendar, getComplianceRisk } from "@/services/api";
import type { ComplianceItem, CalendarEvent, RiskAssessment } from "@/types";
import { ComplianceItemCard } from "@/components/ComplianceItemCard";
import { LoadingSkeleton } from "@/components/LoadingSkeleton";
import { CircularProgress } from "@/components/CircularProgress";
import { useToast } from "@/components/Toast";

const dotColor: Record<string, string> = { green: "bg-emerald-500", yellow: "bg-amber-500", red: "bg-red-500", blue: "bg-blue-500" };
const riskBandColor: Record<string, string> = {
  LOW: "text-emerald-600", MEDIUM: "text-amber-600", HIGH: "text-orange-600", CRITICAL: "text-red-600",
};

export default function Compliance() {
  const [items, setItems] = useState<ComplianceItem[]>([]);
  const [events, setEvents] = useState<CalendarEvent[]>([]);
  const [risk, setRisk] = useState<RiskAssessment | null>(null);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<string>("all");
  const [selectedEvent, setSelectedEvent] = useState<CalendarEvent | null>(null);
  const { push } = useToast();

  const load = () => {
    setLoading(true);
    Promise.all([listCompliance(), getComplianceCalendar(), getComplianceRisk()])
      .then(([i, e, r]) => { setItems(i); setEvents(e); setRisk(r); })
      .finally(() => setLoading(false));
  };

  useEffect(load, []);

  const handleComplete = async (id: string) => {
    await updateComplianceStatus(id, "completed");
    push("Marked as complete", "success");
    load();
  };

  const filteredItems = useMemo(
    () => (filter === "all" ? items : items.filter((i) => i.status === filter)),
    [items, filter]
  );

  const counts = useMemo(() => ({
    total: items.length,
    completed: items.filter((i) => i.status === "completed").length,
    upcoming: items.filter((i) => i.status === "upcoming").length,
    overdue: items.filter((i) => i.status === "overdue").length,
    at_risk: items.filter((i) => i.status === "at_risk").length,
  }), [items]);

  if (loading) return <LoadingSkeleton rows={5} />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">MSME Compliance Center</h1>
        <p className="text-sm text-slate-400">
          Demo/synthetic compliance rules for illustration — always verify with an official source or professional.
        </p>
      </div>

      <div className="grid gap-5 lg:grid-cols-4">
        <div className="card flex flex-col items-center justify-center p-5">
          {risk && <CircularProgress value={risk.score} size={110} />}
          <p className={`mt-2 text-xs font-semibold ${risk ? riskBandColor[risk.risk_level] : ""}`}>
            Risk: {risk?.risk_level}
          </p>
        </div>
        <MiniStat icon={CheckCircle2} label="Completed" value={counts.completed} color="emerald" />
        <MiniStat icon={Clock} label="Upcoming" value={counts.upcoming} color="amber" />
        <MiniStat icon={AlertTriangle} label="Overdue" value={counts.overdue} color="red" />
      </div>

      {risk && (
        <div className="card p-5">
          <h3 className="mb-2 flex items-center gap-2 font-semibold"><ShieldCheck size={16} className="text-indigo-600" /> Why this score?</h3>
          <ul className="grid gap-1.5 sm:grid-cols-2">
            {risk.reasons.map((r, i) => <li key={i} className="text-sm text-slate-600 dark:text-slate-300">{r}</li>)}
          </ul>
          <div className="mt-3 flex flex-wrap gap-2">
            {risk.recommendations.map((r, i) => (
              <span key={i} className="badge bg-indigo-50 text-indigo-700 dark:bg-indigo-900/30 dark:text-indigo-300">{r}</span>
            ))}
          </div>
        </div>
      )}

      {/* Calendar strip */}
      <div className="card p-5">
        <h3 className="mb-3 font-semibold">Compliance Calendar</h3>
        <div className="flex gap-2 overflow-x-auto pb-2">
          {events
            .sort((a, b) => new Date(a.due_date).getTime() - new Date(b.due_date).getTime())
            .map((e) => (
            <button key={e.id} onClick={() => setSelectedEvent(e)}
                    className="flex min-w-[140px] shrink-0 flex-col gap-1 rounded-xl border border-slate-100 dark:border-navy-700 p-3 text-left hover:shadow-soft">
              <span className={`h-2 w-2 rounded-full ${dotColor[e.color]}`} />
              <p className="text-xs font-semibold line-clamp-2">{e.title}</p>
              <p className="text-[11px] text-slate-400">{new Date(e.due_date).toLocaleDateString()}</p>
            </button>
          ))}
        </div>
        <div className="mt-2 flex gap-4 text-[11px] text-slate-400">
          <span className="flex items-center gap-1"><span className="h-2 w-2 rounded-full bg-emerald-500" /> Completed</span>
          <span className="flex items-center gap-1"><span className="h-2 w-2 rounded-full bg-amber-500" /> Upcoming</span>
          <span className="flex items-center gap-1"><span className="h-2 w-2 rounded-full bg-red-500" /> Overdue</span>
        </div>
      </div>

      {/* Filters + item list */}
      <div className="flex gap-2">
        {["all", "upcoming", "overdue", "at_risk", "completed"].map((f) => (
          <button key={f} onClick={() => setFilter(f)}
                  className={`badge cursor-pointer capitalize ${filter === f ? "bg-indigo-600 text-white" : "bg-slate-100 dark:bg-navy-700"}`}>
            {f.replace("_", " ")}
          </button>
        ))}
      </div>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {filteredItems.map((item) => <ComplianceItemCard key={item.id} item={item} onComplete={handleComplete} />)}
      </div>

      {selectedEvent && (
        <div className="fixed inset-0 z-40 flex items-center justify-center bg-black/40 p-4" onClick={() => setSelectedEvent(null)}>
          <div className="card w-full max-w-md p-6" onClick={(e) => e.stopPropagation()}>
            <h3 className="font-bold">{selectedEvent.title}</h3>
            <p className="text-xs text-slate-400">{selectedEvent.category}</p>
            <p className="mt-3 text-sm">Due: {new Date(selectedEvent.due_date).toLocaleDateString()}</p>
            <p className="text-sm">Responsible: {selectedEvent.responsible_person}</p>
            <p className="text-sm">Documents: {selectedEvent.documents_required.join(", ") || "—"}</p>
            {selectedEvent.source && <p className="mt-2 text-xs text-slate-400">Source: {selectedEvent.source}</p>}
            <button className="btn-secondary mt-4 w-full" onClick={() => setSelectedEvent(null)}>Close</button>
          </div>
        </div>
      )}
    </div>
  );
}

function MiniStat({ icon: Icon, label, value, color }: { icon: any; label: string; value: number; color: string }) {
  const colorMap: Record<string, string> = {
    emerald: "bg-emerald-50 text-emerald-600 dark:bg-emerald-900/30 dark:text-emerald-300",
    amber: "bg-amber-50 text-amber-600 dark:bg-amber-900/30 dark:text-amber-300",
    red: "bg-red-50 text-red-600 dark:bg-red-900/30 dark:text-red-300",
  };
  return (
    <div className="card p-5">
      <div className={`inline-flex h-10 w-10 items-center justify-center rounded-lg ${colorMap[color]}`}><Icon size={18} /></div>
      <p className="mt-3 text-2xl font-bold">{value}</p>
      <p className="text-xs text-slate-400">{label}</p>
    </div>
  );
}
