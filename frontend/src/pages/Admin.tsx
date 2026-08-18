import { useEffect, useState } from "react";
import { Server, Database, Cpu, CheckCircle2, XCircle } from "lucide-react";
import { getHealth, listKnowledgeDocs } from "@/services/api";
import { LoadingSkeleton } from "@/components/LoadingSkeleton";
import { SourceBadge } from "@/components/Badges";

export default function Admin() {
  const [health, setHealth] = useState<any>(null);
  const [docs, setDocs] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([getHealth(), listKnowledgeDocs()])
      .then(([h, d]) => { setHealth(h); setDocs(d); })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingSkeleton rows={4} />;

  const ollamaUp = health?.llm?.reachable;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Admin &amp; Knowledge Base</h1>
        <p className="text-sm text-slate-400">System health, RAG pipeline status, and indexed documents.</p>
      </div>

      <div className="grid gap-5 sm:grid-cols-3">
        <StatusCard icon={Cpu} title="LLM (Ollama)" ok={ollamaUp}
                    detail={ollamaUp ? `${health.llm.configured_model} reachable` : "Ollama not reachable — start it with `ollama serve`"} />
        <StatusCard icon={Database} title="Vector DB (ChromaDB)" ok={health?.vector_db?.status === "healthy"}
                    detail={`${health?.vector_db?.chunk_count ?? 0} chunks indexed`} />
        <StatusCard icon={Server} title="Database (SQLite)" ok={true} detail={health?.database?.url} />
      </div>

      <div className="card p-5">
        <h3 className="mb-3 font-semibold">RAG Status</h3>
        <div className="grid gap-3 sm:grid-cols-2 text-sm">
          <p><span className="text-slate-400">Embedding model:</span> {health?.embedding_model}</p>
          <p><span className="text-slate-400">Configured LLM:</span> {health?.llm?.configured_model}</p>
          <p><span className="text-slate-400">RAG status:</span> {ollamaUp ? "Healthy" : "Degraded (retrieval-only fallback active)"}</p>
          <p><span className="text-slate-400">Models available:</span> {health?.llm?.models_available?.join(", ") || "—"}</p>
        </div>
      </div>

      <div className="card p-5">
        <h3 className="mb-3 font-semibold">Indexed Knowledge Documents</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-100 dark:border-navy-700 text-xs uppercase text-slate-400">
                <th className="py-2 pr-4">Title</th>
                <th className="py-2 pr-4">Department</th>
                <th className="py-2 pr-4">Language</th>
                <th className="py-2 pr-4">Chunks</th>
                <th className="py-2 pr-4">Source</th>
              </tr>
            </thead>
            <tbody>
              {docs.map((d) => (
                <tr key={d.id} className="border-b border-slate-50 dark:border-navy-800">
                  <td className="py-2 pr-4 font-medium">{d.title}</td>
                  <td className="py-2 pr-4 text-slate-500">{d.department}</td>
                  <td className="py-2 pr-4 text-slate-500 uppercase">{d.language}</td>
                  <td className="py-2 pr-4 text-slate-500">{d.chunk_count}</td>
                  <td className="py-2 pr-4"><SourceBadge verified={d.is_verified_source} /></td>
                </tr>
              ))}
              {docs.length === 0 && (
                <tr><td colSpan={5} className="py-6 text-center text-slate-400">
                  No documents indexed yet. Run <code>python scripts/ingest_knowledge.py</code>.
                </td></tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

function StatusCard({ icon: Icon, title, ok, detail }: { icon: any; title: string; ok: boolean; detail: string }) {
  return (
    <div className="card p-5">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Icon size={16} className="text-indigo-600" />
          <p className="font-semibold text-sm">{title}</p>
        </div>
        {ok ? <CheckCircle2 size={16} className="text-emerald-500" /> : <XCircle size={16} className="text-red-500" />}
      </div>
      <p className="mt-2 text-xs text-slate-400">{detail}</p>
    </div>
  );
}
