import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { demoLogin } from "@/services/api";

interface UserT {
  id: string;
  full_name: string;
  email: string;
  is_demo: boolean;
}

interface AuthContextT {
  user: UserT | null;
  loading: boolean;
  startDemo: () => Promise<void>;
}

const AuthContext = createContext<AuthContextT | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<UserT | null>(null);
  const [loading, setLoading] = useState(true);

  const startDemo = async () => {
    setLoading(true);
    try {
      const data = await demoLogin();
      setUser(data.user);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const token = localStorage.getItem("sevasathi_token");
    if (token) {
      startDemo().catch(() => setLoading(false));
    } else {
      setLoading(false);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <AuthContext.Provider value={{ user, loading, startDemo }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
