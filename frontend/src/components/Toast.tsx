import { createContext, useCallback, useContext, useState, type ReactNode } from "react";
import { CheckCircle2, XCircle, Info, X } from "lucide-react";

interface ToastT { id: number; message: string; type: "success" | "error" | "info"; }
interface ToastContextT { push: (message: string, type?: ToastT["type"]) => void; }

const ToastContext = createContext<ToastContextT | null>(null);

const icons = { success: CheckCircle2, error: XCircle, info: Info };
const colors = {
  success: "border-emerald-200 bg-emerald-50 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-300",
  error: "border-red-200 bg-red-50 text-red-700 dark:bg-red-900/30 dark:text-red-300",
  info: "border-indigo-200 bg-indigo-50 text-indigo-700 dark:bg-indigo-900/30 dark:text-indigo-300",
};

export function ToastProvider({ children }: { children: ReactNode }) {
  const [toasts, setToasts] = useState<ToastT[]>([]);

  const push = useCallback((message: string, type: ToastT["type"] = "info") => {
    const id = Date.now();
    setToasts((t) => [...t, { id, message, type }]);
    setTimeout(() => setToasts((t) => t.filter((x) => x.id !== id)), 4000);
  }, []);

  return (
    <ToastContext.Provider value={{ push }}>
      {children}
      <div className="fixed bottom-4 right-4 z-50 space-y-2">
        {toasts.map((t) => {
          const Icon = icons[t.type];
          return (
            <div key={t.id} className={`flex items-center gap-2 rounded-xl border px-4 py-3 text-sm shadow-soft ${colors[t.type]}`}>
              <Icon size={16} /> {t.message}
              <button onClick={() => setToasts((ts) => ts.filter((x) => x.id !== t.id))}><X size={14} /></button>
            </div>
          );
        })}
      </div>
    </ToastContext.Provider>
  );
}

export function useToast() {
  const ctx = useContext(ToastContext);
  if (!ctx) throw new Error("useToast must be used within ToastProvider");
  return ctx;
}
