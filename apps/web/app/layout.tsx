import type { Metadata } from "next";
import type { ReactNode } from "react";

import "./globals.css";
import { AuthProvider } from "../lib/auth";
import { QueryProvider } from "../lib/query";
import { ToastProvider } from "../components/Toast";

export const metadata: Metadata = {
  title: "PayableFix — Invoice exception management",
  description:
    "PayableFix: AI reads and explains supplier invoices. Deterministic code decides. Humans approve.",
};

export const viewport = {
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#F7F9FC" },
    { media: "(prefers-color-scheme: dark)", color: "#0B1220" },
  ],
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        <QueryProvider>
          <AuthProvider>
            <ToastProvider>{children}</ToastProvider>
          </AuthProvider>
        </QueryProvider>
      </body>
    </html>
  );
}
