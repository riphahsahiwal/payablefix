"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
} from "react";

import {
  getMe,
  login as apiLogin,
  logout as apiLogout,
  type LoginResult,
} from "./api";
import type { Me } from "./types";

export interface AuthContextValue {
  /** `null` while loading, `undefined` when known-unauthenticated. */
  user: Me | null | undefined;
  /** True when the session exists but MFA must still be completed
   *  (approver/admin at AAL1) — the app routes to /mfa/verify. */
  mfaRequired: boolean;
  /** True when the last restore failed because a presented session
   *  was refused (expired / revoked) — as opposed to no session at
   *  all. The shell routes to /login?session=ended so the login
   *  page can tell the user their session ended. */
  sessionEnded: boolean;
  login: (email: string, password: string) => Promise<LoginResult>;
  logout: () => void;
  /** Re-read the session from the server (after MFA verify, when
   *  the session's AAL changes without a page reload). */
  refresh: () => Promise<void>;
}

export const AuthContext = createContext<AuthContextValue>({
  user: null,
  mfaRequired: false,
  sessionEnded: false,
  login: async () => ({}),
  logout: () => {},
  refresh: async () => {},
});

export function useAuth(): AuthContextValue {
  return useContext(AuthContext);
}

/** Provides the signed-in user (via GET /api/auth/session) to the
 *  app shell and pages. Unauthenticated users are left as
 *  `undefined` so pages can redirect to /login. The browser never
 *  sees a token: the session lives in HttpOnly cookies the server
 *  sets, and this provider only ever sees the user object (Phase
 *  4a, FR-16 option (b)). */
export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<Me | null | undefined>(null);
  const [mfaRequired, setMfaRequired] = useState(false);
  const [sessionEnded, setSessionEnded] = useState(false);
  const mountedRef = useRef(true);

  useEffect(() => {
    mountedRef.current = true;
    void restore();
    return () => {
      mountedRef.current = false;
    };
  }, []);

  async function restore(): Promise<void> {
    try {
      const me = await getMe();
      if (!mountedRef.current) return;
      setUser(me);
      setMfaRequired(false);
      setSessionEnded(false);
    } catch (err) {
      if (!mountedRef.current) return;
      // MFA_REQUIRED (403) means the session exists but the
      // second factor is still owed — not "signed out".
      if (
        err !== null &&
        typeof err === "object" &&
        "code" in err &&
        (err as { code?: unknown }).code === "MFA_REQUIRED"
      ) {
        setMfaRequired(true);
      }
      // SESSION_ENDED means a session was presented and refused
      // (expired / revoked) — distinct from "no session at all",
      // so the login page can explain the redirect.
      setSessionEnded(
        err !== null &&
          typeof err === "object" &&
          "code" in err &&
          (err as { code?: unknown }).code === "SESSION_ENDED",
      );
      setUser(undefined);
    }
  }

  const refresh = useCallback(async () => {
    await restore();
  }, []);

  const login = useCallback(async (email: string, password: string) => {
    const result = await apiLogin(email, password);
    if (result.mfa_required) {
      setMfaRequired(true);
      setUser(undefined);
      return result;
    }
    if (result.user) {
      setUser(result.user);
      setMfaRequired(false);
      setSessionEnded(false);
    }
    return result;
  }, []);

  // NOTE: signing out revokes the access token server-side (the API
  // records its revocation key — `jti`, else `session_id` — in
  // `public.revoked_tokens`) and, in Supabase mode, revokes the
  // refresh token too (Supabase signOut, global scope). A token
  // stolen before sign-out stays usable until it expires or is
  // revoked — HttpOnly cookies stop JS theft, they do not
  // retroactively kill a copied token. See
  // docs/security/SESSION_REVOCATION_LIMITS.md.
  const logout = useCallback(() => {
    // Clear local state synchronously, so the redirect to /login
    // can never race with a still-valid session.
    setUser(undefined);
    setMfaRequired(false);
    setSessionEnded(false);
    void apiLogout();
  }, []);

  const value = useMemo(
    () => ({ user, mfaRequired, sessionEnded, login, logout, refresh }),
    [user, mfaRequired, sessionEnded, login, logout, refresh],
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
