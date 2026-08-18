import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import type { ReactElement } from "react";
import { AuthProvider, useAuth } from "@/hooks/useAuth";
import { ThemeProvider } from "@/hooks/useTheme";
import { LanguageProvider } from "@/i18n";
import { ToastProvider } from "@/components/Toast";
import { AppLayout } from "@/layouts/AppLayout";

import Landing from "@/pages/Landing";
import Dashboard from "@/pages/Dashboard";
import Assistant from "@/pages/Assistant";
import Services from "@/pages/Services";
import Compliance from "@/pages/Compliance";
import Documents from "@/pages/Documents";
import Analytics from "@/pages/Analytics";
import Admin from "@/pages/Admin";
import NotFound from "@/pages/NotFound";

function RequireAuth({ children }: { children: ReactElement }) {
  const { user, loading } = useAuth();
  if (loading) return <div className="flex h-screen items-center justify-center text-slate-400">Loading SevaSathi AI...</div>;
  if (!user) return <Navigate to="/" replace />;
  return children;
}

export default function App() {
  return (
    <ThemeProvider>
      <LanguageProvider>
        <ToastProvider>
          <AuthProvider>
            <BrowserRouter>
              <Routes>
                <Route path="/" element={<Landing />} />
                <Route path="/app" element={<RequireAuth><AppLayout /></RequireAuth>}>
                  <Route index element={<Navigate to="dashboard" replace />} />
                  <Route path="dashboard" element={<Dashboard />} />
                  <Route path="assistant" element={<Assistant />} />
                  <Route path="services" element={<Services />} />
                  <Route path="compliance" element={<Compliance />} />
                  <Route path="documents" element={<Documents />} />
                  <Route path="analytics" element={<Analytics />} />
                  <Route path="admin" element={<Admin />} />
                </Route>
                <Route path="*" element={<NotFound />} />
              </Routes>
            </BrowserRouter>
          </AuthProvider>
        </ToastProvider>
      </LanguageProvider>
    </ThemeProvider>
  );
}
