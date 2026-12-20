import type { ThemeMode } from "../types/lookup";
import { MoonIcon, SunIcon } from "./ui/Icons";

interface TopBarProps {
  theme: ThemeMode;
  onToggleTheme: () => void;
}

export function TopBar({ theme, onToggleTheme }: TopBarProps) {
  const isDark = theme === "dark";

  return (
    <header className="topbar">
      <div className="container topbar-inner">
        <h1 className="brand-line">
          <span className="wordmark">
            <span aria-hidden="true">&gt;</span>whoami<span aria-hidden="true">_</span>
          </span>
          <span className="brand-sep" aria-hidden="true">
            —
          </span>
          <span className="brand-tagline">Not sure which is the first name?</span>
        </h1>
        <button
          className="iconbtn"
          type="button"
          onClick={onToggleTheme}
          aria-label={isDark ? "Switch to light mode" : "Switch to dark mode"}
          title="Toggle theme"
        >
          {isDark ? <SunIcon /> : <MoonIcon />}
        </button>
      </div>
    </header>
  );
}
