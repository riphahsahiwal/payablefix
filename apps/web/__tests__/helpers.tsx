/**
 * Test helpers: mocked Next.js navigation, mocked fetch, and a render
 * wrapper with React Query + Auth + Toast providers.
 *
 * `vi.mock` calls here are hoisted before any page module is imported,
 * so test files must import this helper before the page under test.
 */
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { cleanup, render, type RenderResult } from "@testing-library/react";
import type { ReactNode } from "react";
import { afterEach, vi } from "vitest";

import { AuthContext, type AuthContextValue } from "../lib/auth";
import { ToastProvider } from "../components/Toast";
import type { Me } from "../lib/types";
import { navMocks } from "./nav-state";

export { navMocks } from "./nav-state";

// Vitest is not run with `globals: true`, so @testing-library/react does
// not auto-cleanup between tests; do it explicitly here.
afterEach(() => {
  cleanup();
});

vi.mock("next/navigation", () => ({
  useRouter: () => ({
    push: navMocks.push,
    replace: navMocks.replace,
    back: vi.fn(),
    forward: vi.fn(),
    refresh: vi.fn(),
    prefetch: vi.fn(),
  }),
  usePathname: () => navMocks.pathname,
  useParams: () => navMocks.params,
  useSearchParams: () => new URLSearchParams(navMocks.search),
}));

vi.mock("next/link", () => ({
  default: ({
    href,
    children,
    ...rest
  }: {
    href: string;
    children: ReactNode;
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    [key: string]: any;
  }) => (
    <a href={typeof href === "string" ? href : "#"} {...rest}>
      {children}
    </a>
  ),
}));

export const DEMO_USER: Me = {
  id: "user-clerk",
  email: "clerk@demo.test",
  memberships: [
    {
      tenant_id: "11111111-1111-4111-8111-111111111111",
      role: "ap_clerk",
      approval_limit: null,
    },
  ],
};

export const APPROVER_USER: Me = {
  id: "user-approver",
  email: "approver@demo.test",
  memberships: [
    {
      tenant_id: "11111111-1111-4111-8111-111111111111",
      role: "approver",
      approval_limit: "500000.0000",
    },
  ],
};

export interface FetchRoute {
  match: (url: string, init?: RequestInit) => boolean;
  response: unknown;
  status?: number;
}

export interface FetchMock {
  calls: Array<{ url: string; init?: RequestInit }>;
  routes: FetchRoute[];
  fetchMock: ReturnType<typeof vi.fn>;
}

/** Installs a global fetch mock. Tests add routes; unmatched URLs get
 *  an empty page `{ items: [], next_cursor: null }`. */
export function installFetchMock(): FetchMock {
  const calls: FetchMock["calls"] = [];
  const routes: FetchRoute[] = [];
  const fetchMock = vi.fn(async (url: string | URL | Request, init?: RequestInit) => {
    const urlStr = String(url);
    calls.push({ url: urlStr, init });
    const route = routes.find((r) => r.match(urlStr,init));
    const status = route?.status ?? 200;
    const body = route ? route.response : { items: [], next_cursor: null };
    return {
      ok: status >= 200 && status < 300,
      status,
      text: async () => JSON.stringify(body),
    } as Response;
  });
  global.fetch = fetchMock as unknown as typeof fetch;
  return { calls, routes, fetchMock };
}

export function renderPage(
  ui: ReactNode,
  options: {
    user?: Me | null | undefined;
    login?: AuthContextValue["login"];
    sessionEnded?: boolean;
  } = {},
): RenderResult {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false, staleTime: 0 } },
  });
  const authValue: AuthContextValue = {
    user: options.user === undefined ? DEMO_USER : options.user,
    mfaRequired: false,
    sessionEnded: options.sessionEnded ?? false,
    login: options.login ?? (vi.fn() as AuthContextValue["login"]),
    logout: vi.fn(),
    refresh: vi.fn(),
  };
  return render(
    <QueryClientProvider client={queryClient}>
      <AuthContext.Provider value={authValue}>
        <ToastProvider>{ui}</ToastProvider>
      </AuthContext.Provider>
    </QueryClientProvider>,
  );
}
