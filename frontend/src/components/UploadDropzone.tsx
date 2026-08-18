import { useRef, useState } from "react";
import { UploadCloud } from "lucide-react";

export function UploadDropzone({ onFile, uploading }: { onFile: (f: File) => void; uploading: boolean }) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [dragOver, setDragOver] = useState(false);

  return (
    <div
      onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
      onDragLeave={() => setDragOver(false)}
      onDrop={(e) => {
        e.preventDefault();
        setDragOver(false);
        const file = e.dataTransfer.files?.[0];
        if (file) onFile(file);
      }}
      onClick={() => inputRef.current?.click()}
      className={`card flex cursor-pointer flex-col items-center justify-center gap-3 border-2 border-dashed p-12 text-center transition
        ${dragOver ? "border-indigo-500 bg-indigo-50/50 dark:bg-indigo-900/10" : "border-slate-200 dark:border-navy-700"}`}
    >
      <UploadCloud size={36} className="text-indigo-500" />
      <div>
        <p className="font-semibold">{uploading ? "Analyzing document..." : "Drag & drop a document, or click to browse"}</p>
        <p className="text-xs text-slate-400 mt-1">Supports PDF, DOCX, JPG, PNG (max 15MB)</p>
      </div>
      <input ref={inputRef} type="file" accept=".pdf,.docx,.jpg,.jpeg,.png" className="hidden"
             onChange={(e) => { const f = e.target.files?.[0]; if (f) onFile(f); }} />
    </div>
  );
}
