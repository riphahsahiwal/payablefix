"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";

/** Theme mode (design system §"Dark, light and system"): Light /
 * Dark / System. The resolved theme lives on <html data-theme> so
 * the whole UI is a token swap; System follows the OS live.
 *
 * The initial attribute is set before hydration by an inline script
 * in app/layout.tsx (same key, same resolution) to avoid a flash of
 * the wrong theme; this provider takes over after mount. */

export type ThemeMode = "light" | "dark" | "system";

const STORAGE_KEY = "pf-theme";

interface ThemeContextValue {
  mode: ThemeMode;
  resolved: "light" | "dark";
  setMode: (mode: ThemeMode) => void;
}

const ThemeContext = createContext<ThemeContextValue>({
  mode: "system",
  resolved: "dark",
  setMode: () => {},
});

function readStoredMode(): ThemeMode {
  try {
    const stored = window.localStorage.getItem(STORAGE_KEY);
    return stored === "light" || stored === "dark" ? stored : "system";
  } catch {
    // Private mode: fall back to system.
    return "system";
  }
}

function resolve(mode: ThemeMode): "light" | "dark" {
  if (mode !== "system") return mode;
  try {
    return window.matchMedia("(prefers-color-scheme: light)").matches
      ? "light"
      : "dark";
  } catch {
    return "dark";
  }
}

function apply(mode: ThemeMode): "light" | "dark" {
  const resolved = resolve(mode);
  document.documentElement.dataset.theme = resolved;
  return resolved;
}

export function ThemeProvider({ children }: { children: ReactNode }) {
  const [mode, setModeState] = useState<ThemeMode>("system");
  const [resolved, setResolved] = useState<"light" | "dark">("dark");

  // Adopt the pre-hydration choice after mount (and the resolved
  // theme, which the script may have set to "light").
  useEffect(() => {
    const stored = readStoredMode();
    setModeState(stored);
    setResolved(apply(stored));
  }, []);

  // System mode follows the OS live.
  useEffect(() => {
    if (mode !== "system") return;
    const mq = window.matchMedia("(prefers-color-scheme: light)");
    const onChange = () => setResolved(apply("system"));
    mq.addEventListener?.("change", onChange);
    return () => mq.removeEventListener?.("change", onChange);
  }, [mode]);

  const setMode = useCallback((next: ThemeMode) => {
    setModeState(next);
    setResolved(apply(next));
    try {
      window.localStorage.setItem(STORAGE_KEY, next);
    } catch {
      // Private mode: the preference is not persisted.
    }
  }, []);

  const value = useMemo(() => ({ mode, resolved, setMode }), [mode, resolved, setMode]);

  return <ThemeContext.Provider value={value}>{children}</ThemeContext.Provider>;
}

export function useTheme(): ThemeContextValue {
  return useContext(ThemeContext);
}
