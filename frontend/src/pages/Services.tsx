import { useEffect, useState, type ReactNode } from "react";
import { Search, X } from "lucide-react";
import { listServices, listSchemes, recommendSchemes } from "@/services/api";
import type { GovernmentService, GovernmentScheme, SchemeRecommendation, BusinessProfile } from "@/types";
import { ServiceCard } from "@/components/ServiceCard";
import { SchemeDetailCard, SchemeMatchCard } from "@/components/SchemeCard";
import { LoadingSkeleton } from "@/components/LoadingSkeleton";
import { EmptyState } from "@/components/EmptyState";

const CATEGORIES = ["Business", "Education", "Healthcare", "Certificates", "Finance",
  "Employment", "Agriculture", "Social Welfare", "MSME", "Licenses"];

export default function Services() {
  const [tab, setTab] = useState<"services" | "schemes" | "recommend">("services");
  const [services, setServices] = useState<GovernmentService[]>([]);
  const [schemes, setSchemes] = useState<GovernmentScheme[]>([]);
  const [category, setCategory] = useState<string | undefined>();
  const [search, setSearch] = useState("");
  const [selected, setSelected] = useState<GovernmentService | null>(null);
  const [loading, setLoading] = useState(true);
  const [recs, setRecs] = useState<SchemeRecommendation[] | null>(null);
  const [profile, setProfile] = useState<BusinessProfile>({
    business_name: "", industry: "", business_type: "Manufacturing", state: "Tamil Nadu",
    employees: 10, annual_turnover_lakh: 20, age_years: 1, owner_gender: "Woman",
    registration_status: "unregistered",
  });

  useEffect(() => {
    setLoading(true);
    Promise.all([listServices(category, search || undefined), listSchemes()])
      .then(([s, sc]) => { setServices(s); setSchemes(sc); })
      .finally(() => setLoading(false));
  }, [category, search]);

  const handleRecommend = async () => {
    const results = await recommendSchemes(profile);
    setRecs(results);
    setTab("recommend");
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Government Service Explorer</h1>
        <p className="text-sm text-slate-400">Discover services, schemes, and check your personalized eligibility.</p>
      </div>

      <div className="flex gap-2 border-b border-slate-100 dark:border-navy-800">
        {(["services", "schemes", "recommend"] as const).map((tb) => (
          <button key={tb} onClick={() => setTab(tb)}
                  className={`px-4 py-2.5 text-sm font-medium capitalize border-b-2 transition
                    ${tab === tb ? "border-indigo-600 text-indigo-600" : "border-transparent text-slate-400"}`}>
            {tb === "recommend" ? "Check Eligibility" : tb}
          </button>
        ))}
      </div>

      {tab === "services" && (
        <>
          <div className="flex flex-wrap items-center gap-2">
            <div className="relative">
              <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
              <input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search services..."
                     className="rounded-xl border border-slate-200 dark:border-navy-700 bg-white dark:bg-navy-800 py-2 pl-8 pr-3 text-sm" />
            </div>
            <button onClick={() => setCategory(undefined)}
                    className={`badge cursor-pointer ${!category ? "bg-indigo-600 text-white" : "bg-slate-100 dark:bg-navy-700"}`}>
              All
            </button>
            {CATEGORIES.map((c) => (
              <button key={c} onClick={() => setCategory(c)}
                      className={`badge cursor-pointer ${category === c ? "bg-indigo-600 text-white" : "bg-slate-100 dark:bg-navy-700"}`}>
                {c}
              </button>
            ))}
          </div>

          {loading ? <LoadingSkeleton rows={4} /> : services.length === 0 ? (
            <EmptyState title="No services found" description="Try a different search or category." />
          ) : (
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {services.map((s) => <ServiceCard key={s.id} service={s} onOpen={() => setSelected(s)} />)}
            </div>
          )}
        </>
      )}

      {tab === "schemes" && (
        loading ? <LoadingSkeleton rows={4} /> : (
          <div className="grid gap-4 sm:grid-cols-2">
            {schemes.map((s) => <SchemeDetailCard key={s.id} scheme={s} />)}
          </div>
        )
      )}

      {tab === "recommend" && (
        <div className="grid gap-6 lg:grid-cols-2">
          <div className="card space-y-4 p-6">
            <h3 className="font-semibold">Tell us about your business</h3>
            <Field label="Business type">
              <select value={profile.business_type} onChange={(e) => setProfile({ ...profile, business_type: e.target.value })}
                      className="input-field">
                <option>Manufacturing</option><option>Services</option><option>Trading</option>
              </select>
            </Field>
            <Field label="State">
              <input value={profile.state} onChange={(e) => setProfile({ ...profile, state: e.target.value })} className="input-field" />
            </Field>
            <div className="grid grid-cols-2 gap-3">
              <Field label="Employees">
                <input type="number" value={profile.employees}
                       onChange={(e) => setProfile({ ...profile, employees: Number(e.target.value) })} className="input-field" />
              </Field>
              <Field label="Turnover (₹ lakh)">
                <input type="number" value={profile.annual_turnover_lakh}
                       onChange={(e) => setProfile({ ...profile, annual_turnover_lakh: Number(e.target.value) })} className="input-field" />
              </Field>
              <Field label="Business age (years)">
                <input type="number" value={profile.age_years}
                       onChange={(e) => setProfile({ ...profile, age_years: Number(e.target.value) })} className="input-field" />
              </Field>
              <Field label="Owner gender (optional)">
                <select value={profile.owner_gender} onChange={(e) => setProfile({ ...profile, owner_gender: e.target.value })}
                        className="input-field">
                  <option>Woman</option><option>Man</option><option>Other</option>
                </select>
              </Field>
            </div>
            <button onClick={handleRecommend} className="btn-primary w-full">Check Eligibility</button>
          </div>

          <div>
            <h3 className="mb-3 font-semibold">Recommended for you</h3>
            {!recs && <p className="text-sm text-slate-400">Fill the form and click "Check Eligibility" to see explainable matches.</p>}
            {recs && recs.length === 0 && <EmptyState title="No strong matches yet" description="Try adjusting your business details." />}
            <div className="space-y-3">
              {recs?.map((r) => <SchemeMatchCard key={r.scheme_id} scheme={r} />)}
            </div>
          </div>
        </div>
      )}

      {selected && (
        <div className="fixed inset-0 z-40 flex items-center justify-center bg-black/40 p-4" onClick={() => setSelected(null)}>
          <div className="card max-h-[85vh] w-full max-w-lg overflow-y-auto p-6" onClick={(e) => e.stopPropagation()}>
            <div className="flex items-start justify-between">
              <h2 className="text-lg font-bold">{selected.name}</h2>
              <button onClick={() => setSelected(null)}><X size={18} /></button>
            </div>
            <p className="mt-2 text-sm text-slate-500">{selected.description}</p>
            <Detail label="Eligibility" value={selected.eligibility} />
            <Detail label="Documents Required" value={selected.documents_required.join(", ")} />
            <Detail label="Process Steps" value={selected.process_steps.join(" → ")} />
            <p className="mt-4 text-xs text-slate-400">{selected.department} · {selected.source}</p>
            <button className="btn-primary mt-4 w-full">Apply</button>
          </div>
        </div>
      )}
    </div>
  );
}

function Field({ label, children }: { label: string; children: ReactNode }) {
  return (
    <label className="block">
      <span className="mb-1 block text-xs font-medium text-slate-500">{label}</span>
      {children}
    </label>
  );
}

function Detail({ label, value }: { label: string; value: string }) {
  return (
    <div className="mt-3">
      <p className="text-xs font-semibold uppercase text-slate-400">{label}</p>
      <p className="text-sm">{value}</p>
    </div>
  );
}
