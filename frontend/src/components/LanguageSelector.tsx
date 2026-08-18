import { useState, useRef, useEffect } from "react";
import { Languages } from "lucide-react";
import { LANGUAGES, useLanguage } from "@/i18n";

export function LanguageSelector() {
  const { language, setLanguage } = useLanguage();
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  const current = LANGUAGES.find((l) => l.code === language);

  return (
    <div className="relative" ref={ref}>
      <button onClick={() => setOpen((o) => !o)}
              aria-label="Select language"
              className="btn-secondary !px-3 !py-2 text-xs">
        <Languages size={14} /> {current?.label}
      </button>
      {open && (
        <div className="absolute right-0 z-30 mt-2 w-40 rounded-xl border border-slate-100 dark:border-navy-700 bg-white dark:bg-navy-800 p-1.5 shadow-soft">
          {LANGUAGES.map((l) => (
            <button key={l.code} onClick={() => { setLanguage(l.code); setOpen(false); }}
                    className={`block w-full rounded-lg px-3 py-1.5 text-left text-sm hover:bg-slate-50 dark:hover:bg-navy-700
                      ${l.code === language ? "font-semibold text-indigo-600" : ""}`}>
              {l.label}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
