import { useState } from "react";
import { AlertTriangle, Calendar, ListChecks, Tag } from "lucide-react";
import { uploadDocument } from "@/services/api";
import type { DocumentAnalysis } from "@/types";
import { UploadDropzone } from "@/components/UploadDropzone";
import { RiskBadge } from "@/components/Badges";
import { useToast } from "@/components/Toast";

export default function Documents() {
  const [uploading, setUploading] = useState(false);
  const [analysis, setAnalysis] = useState<DocumentAnalysis | null>(null);
  const { push } = useToast();

  const handleFile = async (file: File) => {
    setUploading(true);
    setAnalysis(null);
    try {
      const result = await uploadDocument(file);
      setAnalysis(result);
      push("Document analyzed successfully", "success");
    } catch (e: any) {
      push(e?.response?.data?.detail ?? "Document could not be processed.", "error");
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Upload &amp; Understand</h1>
        <p className="text-sm text-slate-400">Upload a government notice, certificate, or compliance document — AI extracts what matters.</p>
      </div>

      <UploadDropzone onFile={handleFile} uploading={uploading} />

      {analysis && (
        <div className="card space-y-4 p-6">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="font-semibold">Document Analysis</h3>
              <p className="text-xs text-slate-400">{analysis.filename}</p>
            </div>
            <RiskBadge level={analysis.risk_level} />
          </div>

          <p className="rounded-lg bg-slate-50 dark:bg-navy-800 p-3 text-sm">{analysis.summary}</p>

          <div className="grid gap-4 sm:grid-cols-2">
            <InfoBlock icon={Tag} title="Document Type" items={[analysis.document_type ?? "Unknown"]} />
            <InfoBlock icon={Calendar} title="Important Dates" items={analysis.important_dates.length ? analysis.important_dates : ["None detected"]} />
            <InfoBlock icon={AlertTriangle} title="Detected Obligations"
                       items={analysis.detected_obligations.length ? analysis.detected_obligations : ["None detected"]} />
            <InfoBlock icon={ListChecks} title="Recommended Action Items" items={analysis.action_items} />
          </div>

          {Object.keys(analysis.entities).length > 0 && (
            <div>
              <p className="text-xs font-semibold uppercase text-slate-400">Extracted Entities (masked)</p>
              <div className="mt-1 flex flex-wrap gap-2">
                {Object.entries(analysis.entities).map(([k, v]) => (
                  <span key={k} className="badge bg-slate-100 dark:bg-navy-700">{k}: {v}</span>
                ))}
              </div>
            </div>
          )}

          <p className="text-xs text-slate-400">Confidence: {analysis.confidence}</p>
        </div>
      )}
    </div>
  );
}

function InfoBlock({ icon: Icon, title, items }: { icon: any; title: string; items: string[] }) {
  return (
    <div className="rounded-xl border border-slate-100 dark:border-navy-700 p-4">
      <p className="mb-2 flex items-center gap-1.5 text-xs font-semibold uppercase text-slate-400">
        <Icon size={13} /> {title}
      </p>
      <ul className="space-y-1">
        {items.map((it, i) => <li key={i} className="text-sm">{it}</li>)}
      </ul>
    </div>
  );
}
