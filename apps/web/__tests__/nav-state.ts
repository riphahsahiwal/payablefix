/**
 * Mutable navigation state shared by the test helpers and the
 * `next/navigation` mock. Kept in its own module so the mock factory in
 * helpers.tsx can reference it (vi.mock factories may only reference
 * hoisted or imported bindings).
 */
import { vi } from "vitest";

export const navMocks = {
  params: {} as Record<string, string>,
  pathname: "/",
  search: "",
  push: vi.fn(),
  replace: vi.fn(),
};
