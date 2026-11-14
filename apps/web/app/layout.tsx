import type { Metadata } from "next";
import type { ReactNode } from "react";

import "./globals.css";
import { AuthProvider } from "../lib/auth";
import { QueryProvider } from "../lib/query";
import { ToastProvider } from "../components/Toast";

export const metadata: Metadata = {
  title: "AP Invoice Exception Agent",
  description:
    "AI-assisted accounts-payable workflow: only the exceptions reach a human approver.",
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
