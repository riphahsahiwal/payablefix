import type { ReactNode } from "react";

/** Empty state (DESIGN.md §11): one sentence + a primary action. */
export function EmptyState({ message, action }: { message: string; action?: ReactNode }) {
  return (
    <div className="card" style={{ textAlign: "center", padding: 32 }}>
      <p>{message}</p>
      {action}
    </div>
  );
}
