import { useEffect, useRef, useState } from "react";
import { Bell } from "lucide-react";
import { listNotifications } from "@/services/api";
import type { NotificationT } from "@/types";

const levelDot: Record<string, string> = {
  critical: "bg-red-500", warning: "bg-amber-500", success: "bg-emerald-500", info: "bg-blue-500",
};

export function NotificationBell() {
  const [notifications, setNotifications] = useState<NotificationT[]>([]);
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    listNotifications().then(setNotifications).catch(() => {});
  }, []);

  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  const unread = notifications.filter((n) => !n.is_read).length;

  return (
    <div className="relative" ref={ref}>
      <button onClick={() => setOpen((o) => !o)} className="btn-secondary relative !px-3 !py-2">
        <Bell size={16} />
        {unread > 0 && (
          <span className="absolute -top-1 -right-1 flex h-4 w-4 items-center justify-center rounded-full bg-red-500 text-[10px] font-bold text-white">
            {unread}
          </span>
        )}
      </button>
      {open && (
        <div className="absolute right-0 z-30 mt-2 w-80 max-h-96 overflow-y-auto rounded-xl border border-slate-100 dark:border-navy-700 bg-white dark:bg-navy-800 p-2 shadow-soft">
          {notifications.length === 0 && <p className="p-4 text-center text-sm text-slate-400">No notifications yet.</p>}
          {notifications.map((n) => (
            <div key={n.id} className="flex gap-2 rounded-lg p-2.5 hover:bg-slate-50 dark:hover:bg-navy-700">
              <span className={`mt-1.5 h-2 w-2 shrink-0 rounded-full ${levelDot[n.level] ?? "bg-slate-400"}`} />
              <div>
                <p className="text-sm font-medium">{n.title}</p>
                <p className="text-xs text-slate-400">{n.message}</p>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
