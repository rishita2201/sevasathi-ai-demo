import { useEffect, useState, type ReactNode } from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, CartesianGrid } from "recharts";
import { getAnalytics } from "@/services/api";
import { LoadingSkeleton } from "@/components/LoadingSkeleton";

const COLORS = ["#4f46e5", "#1a9c6b", "#f5a623", "#f97316", "#ef4444", "#0ea5e9"];

export default function Analytics() {
  const [data, setData] = useState<any>(null);

  useEffect(() => { getAnalytics().then(setData).catch(() => {}); }, []);

  if (!data) return <LoadingSkeleton rows={4} />;

  const intentData = Object.entries(data.queries_by_category ?? {}).map(([name, value]) => ({ name, value }));
  const confidenceData = Object.entries(data.average_response_confidence ?? {}).map(([name, value]) => ({ name, value }));
  const languageData = Object.entries(data.language_distribution ?? {}).map(([name, value]) => ({ name, value }));

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Analytics</h1>
        <p className="text-sm text-slate-400">Prototype usage analytics — demonstrates system observability.</p>
      </div>

      <div className="grid gap-5 sm:grid-cols-3">
        <StatBox label="Documents Processed" value={data.document_processing_count} />
        <StatBox label="Intent Categories Tracked" value={intentData.length} />
        <StatBox label="Languages in Use" value={languageData.length} />
      </div>

      <div className="grid gap-5 lg:grid-cols-2">
        <ChartCard title="AI Queries by Category">
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={intentData}>
              <CartesianGrid strokeDasharray="3 3" opacity={0.15} />
              <XAxis dataKey="name" tick={{ fontSize: 10 }} interval={0} angle={-20} textAnchor="end" height={60} />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Bar dataKey="value" fill="#4f46e5" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard title="Average Response Confidence">
          <ResponsiveContainer width="100%" height={260}>
            <PieChart>
              <Pie data={confidenceData} dataKey="value" nameKey="name" outerRadius={90} label>
                {confidenceData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard title="Language Usage Distribution">
          <ResponsiveContainer width="100%" height={260}>
            <PieChart>
              <Pie data={languageData} dataKey="value" nameKey="name" outerRadius={90} label>
                {languageData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard title="Document Types Processed">
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={Object.entries(data.document_types ?? {}).map(([name, value]) => ({ name, value }))}>
              <CartesianGrid strokeDasharray="3 3" opacity={0.15} />
              <XAxis dataKey="name" tick={{ fontSize: 11 }} />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Bar dataKey="value" fill="#1a9c6b" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>
      </div>
    </div>
  );
}

function StatBox({ label, value }: { label: string; value: number }) {
  return (
    <div className="card p-5">
      <p className="text-2xl font-bold">{value}</p>
      <p className="text-xs text-slate-400">{label}</p>
    </div>
  );
}

function ChartCard({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className="card p-5">
      <h3 className="mb-2 font-semibold">{title}</h3>
      {children}
    </div>
  );
}
