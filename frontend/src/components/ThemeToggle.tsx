import { Moon, Sun } from "lucide-react";
import { useTheme } from "@/hooks/useTheme";

export function ThemeToggle() {
  const { dark, toggle } = useTheme();
  return (
    <button onClick={toggle} aria-label="Toggle dark mode" className="btn-secondary !px-3 !py-2">
      {dark ? <Sun size={16} /> : <Moon size={16} />}
    </button>
  );
}
