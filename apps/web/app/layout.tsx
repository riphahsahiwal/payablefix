import type { Metadata, Viewport } from "next";
import type { ReactNode } from "react";

import "./globals.css";
import { AuthProvider } from "../lib/auth";
import { QueryProvider } from "../lib/query";
import { ThemeProvider } from "../lib/theme";
import { ToastProvider } from "../components/Toast";

export const metadata: Metadata = {
  title: "PayableFix — Invoice exception management",
  description:
    "PayableFix: AI reads and explains supplier invoices. Deterministic code decides. Humans approve.",
};

export const viewport: Viewport = {
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#faf8f6" },
    { media: "(prefers-color-scheme: dark)", color: "#0a0a0c" },
  ],
};

/** Pre-hydration theme (design system §"Dark, light and system"):
 *  resolves the stored Light / Dark / System choice to a data-theme
 *  attribute before first paint so there is no flash of the wrong
 *  theme. lib/theme.tsx takes over after mount with the same key and
 *  the same resolution. CSP allows inline scripts (script-src
 *  'unsafe-inline' in next.config.ts). */
const themeInit = `(function(){try{var m=localStorage.getItem("pf-theme")||"system";var t=m==="light"||m==="dark"?m:(window.matchMedia("(prefers-color-scheme: light)").matches?"light":"dark");document.documentElement.dataset.theme=t}catch(e){}})()`;

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    // data-theme="dark" is the pre-hydration default (dark is the
    // design system's default); the inline script may replace it with
    // the stored choice before React hydrates, hence suppressHydrationWarning.
    <html lang="en" data-theme="dark" suppressHydrationWarning>
      <body>
        {/* Hosts may insert whitespace before head scripts. Keep the
            first-paint theme ahead of the UI, outside the modified head. */}
        <script dangerouslySetInnerHTML={{ __html: themeInit }} />
        <QueryProvider>
          <AuthProvider>
            <ThemeProvider>
              <ToastProvider>{children}</ToastProvider>
            </ThemeProvider>
          </AuthProvider>
        </QueryProvider>
      </body>
    </html>
  );
}
