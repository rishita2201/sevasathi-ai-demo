import { NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  LayoutDashboard, MessageSquareText, Landmark, ShieldCheck, FileStack,
  BarChart3, Settings, Server, LogOut,
} from "lucide-react";
import { LanguageSelector } from "@/components/LanguageSelector";
import { ThemeToggle } from "@/components/ThemeToggle";
import { NotificationBell } from "@/components/NotificationBell";
import { useLanguage } from "@/i18n";
import { useAuth } from "@/hooks/useAuth";

const navItems = [
  { to: "/app/dashboard", label: "dashboard", icon: LayoutDashboard },
  { to: "/app/assistant", label: "aiAssistant", icon: MessageSquareText },
  { to: "/app/services", label: "services", icon: Landmark },
  { to: "/app/compliance", label: "compliance", icon: ShieldCheck },
  { to: "/app/documents", label: "documents", icon: FileStack },
  { to: "/app/analytics", label: "analytics", icon: BarChart3 },
  { to: "/app/admin", label: "admin", icon: Server },
] as const;

export function AppLayout() {
  const { t } = useLanguage();
  const { user } = useAuth();
  const navigate = useNavigate();

  return (
    <div className="flex h-screen overflow-hidden bg-slate-50 dark:bg-navy-950">
      <aside className="hidden w-64 shrink-0 flex-col border-r border-slate-100 dark:border-navy-800 bg-white dark:bg-navy-900 md:flex">
        <div className="flex items-center gap-2 px-5 py-5">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-indigo-600 font-bold text-white">S</div>
          <div>
            <p className="font-bold leading-none">SevaSathi AI</p>
            <p className="text-[11px] text-slate-400">Gov + MSME Copilot</p>
          </div>
        </div>
        <nav className="flex-1 space-y-1 px-3">
          {navItems.map(({ to, label, icon: Icon }) => (
            <NavLink key={to} to={to}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition
                 ${isActive ? "bg-indigo-50 text-indigo-700 dark:bg-indigo-900/30 dark:text-indigo-300"
                            : "text-slate-600 hover:bg-slate-50 dark:text-slate-300 dark:hover:bg-navy-800"}`
              }>
              <Icon size={17} /> {t(label as any)}
            </NavLink>
          ))}
        </nav>
        <div className="border-t border-slate-100 dark:border-navy-800 p-3">
          <div className="flex items-center gap-2 rounded-xl px-3 py-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-slate-200 dark:bg-navy-700 text-xs font-bold">
              {user?.full_name?.[0] ?? "U"}
            </div>
            <div className="flex-1 truncate">
              <p className="truncate text-sm font-medium">{user?.full_name ?? "Guest"}</p>
              <p className="truncate text-[11px] text-slate-400">{user?.email}</p>
            </div>
            <button onClick={() => { localStorage.removeItem("sevasathi_token"); navigate("/"); }}
                    aria-label="Log out" className="text-slate-400 hover:text-red-500">
              <LogOut size={16} />
            </button>
          </div>
        </div>
      </aside>

      <div className="flex flex-1 flex-col overflow-hidden">
        <header className="flex items-center justify-between border-b border-slate-100 dark:border-navy-800 bg-white dark:bg-navy-900 px-5 py-3">
          <p className="text-sm font-medium text-slate-500 dark:text-slate-400 md:hidden">SevaSathi AI</p>
          <div className="flex-1" />
          <div className="flex items-center gap-2">
            <LanguageSelector />
            <ThemeToggle />
            <NotificationBell />
          </div>
        </header>
        <main className="flex-1 overflow-y-auto p-5 md:p-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
