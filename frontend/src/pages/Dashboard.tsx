import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Landmark, ShieldAlert, FileStack, MessageSquareText, ArrowRight } from "lucide-react";
import { getDashboard } from "@/services/api";
import type { DashboardData } from "@/types";
import { CircularProgress } from "@/components/CircularProgress";
import { LoadingSkeleton } from "@/components/LoadingSkeleton";
import { SchemeMatchCard } from "@/components/SchemeCard";
import { useLanguage } from "@/i18n";

function greetingWord() {
  const h = new Date().getHours();
  if (h < 12) return "Good morning";
  if (h < 17) return "Good afternoon";
  return "Good evening";
}

export default function Dashboard() {
  const [data, setData] = useState<DashboardData | null>(null);
  const { t } = useLanguage();

  useEffect(() => {
    getDashboard().then(setData).catch(() => {});
  }, []);

  if (!data) return <LoadingSkeleton rows={4} />;

  const health = data.msme_compliance.compliance_health;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">{greetingWord()}, {data.greeting_name} 👋</h1>
        <p className="text-sm text-slate-400">Here's what needs your attention today.</p>
      </div>

      <div className="grid gap-5 lg:grid-cols-3">
        {/* Compliance health */}
        <div className="card flex flex-col items-center justify-center p-6 lg:col-span-1">
          <CircularProgress value={health.score} label={t("complianceHealth")} />
          <p className="mt-3 text-center text-xs text-slate-500 dark:text-slate-400">
            {health.reasons[0] ?? "All obligations tracked."}
          </p>
          <Link to="/app/compliance" className="mt-3 text-xs font-semibold text-indigo-600 hover:underline">
            View compliance center →
          </Link>
        </div>

        <div className="grid gap-5 sm:grid-cols-2 lg:col-span-2">
          <StatCard icon={Landmark} label="Eligible Schemes" value={data.government_services.eligible_schemes}
                    to="/app/services" color="indigo" />
          <StatCard icon={ShieldAlert} label="Upcoming Deadlines" value={data.msme_compliance.upcoming_deadlines}
                    to="/app/compliance" color="amber" />
          <StatCard icon={ShieldAlert} label="Overdue Items" value={data.msme_compliance.overdue_items}
                    to="/app/compliance" color="red" />
          <StatCard icon={FileStack} label="Documents Needing Attention" value={data.documents.requiring_attention}
                    to="/app/documents" color="orange" />
        </div>
      </div>

      <div className="grid gap-5 lg:grid-cols-2">
        {/* Recommended schemes */}
        <div>
          <div className="mb-3 flex items-center justify-between">
            <h2 className="font-semibold">Recommended Government Schemes</h2>
            <Link to="/app/services" className="text-xs font-semibold text-indigo-600 hover:underline">See all</Link>
          </div>
          <div className="space-y-3">
            {data.government_services.recommended_schemes.length === 0 && (
              <p className="card p-4 text-sm text-slate-400">Complete your business profile to see personalized recommendations.</p>
            )}
            {data.government_services.recommended_schemes.map((s) => <SchemeMatchCard key={s.scheme_id} scheme={s} />)}
          </div>
        </div>

        {/* AI Assistant */}
        <div>
          <div className="mb-3 flex items-center justify-between">
            <h2 className="font-semibold">AI Assistant</h2>
            <Link to="/app/assistant" className="text-xs font-semibold text-indigo-600 hover:underline">Open chat</Link>
          </div>
          <div className="card p-5">
            <div className="flex items-center gap-2 text-indigo-600">
              <MessageSquareText size={18} />
              <p className="font-medium text-sm text-slate-700 dark:text-slate-200">Recent conversations</p>
            </div>
            <div className="mt-3 space-y-2">
              {data.ai_assistant.recent_conversations.length === 0 && (
                <p className="text-sm text-slate-400">No conversations yet — ask your first question.</p>
              )}
              {data.ai_assistant.recent_conversations.map((c) => (
                <Link key={c.id} to="/app/assistant"
                      className="flex items-center justify-between rounded-lg px-3 py-2 text-sm hover:bg-slate-50 dark:hover:bg-navy-800">
                  {c.title} <ArrowRight size={14} className="text-slate-300" />
                </Link>
              ))}
            </div>
            <Link to="/app/assistant" className="btn-primary mt-4 w-full !py-2.5 text-sm">Ask SevaSathi</Link>
          </div>
        </div>
      </div>
    </div>
  );
}

function StatCard({ icon: Icon, label, value, to, color }: {
  icon: any; label: string; value: number; to: string; color: "indigo" | "amber" | "red" | "orange";
}) {
  const colorMap = {
    indigo: "bg-indigo-50 text-indigo-600 dark:bg-indigo-900/30 dark:text-indigo-300",
    amber: "bg-amber-50 text-amber-600 dark:bg-amber-900/30 dark:text-amber-300",
    red: "bg-red-50 text-red-600 dark:bg-red-900/30 dark:text-red-300",
    orange: "bg-orange-50 text-orange-600 dark:bg-orange-900/30 dark:text-orange-300",
  };
  return (
    <Link to={to} className="card p-5 transition hover:-translate-y-0.5 hover:shadow-soft">
      <div className={`inline-flex h-10 w-10 items-center justify-center rounded-lg ${colorMap[color]}`}>
        <Icon size={18} />
      </div>
      <p className="mt-3 text-2xl font-bold">{value}</p>
      <p className="text-xs text-slate-400">{label}</p>
    </Link>
  );
}
