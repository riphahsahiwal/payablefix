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

import { clearToken, getMe, getToken, login as apiLogin, setToken } from "./api";
import {
  SUPABASE_SESSION_COOKIE,
  cookieStorage,
  getSupabaseClient,
  mirrorSessionToApiToken,
  startTokenSync,
} from "./supabase";
import type { Me } from "./types";

export interface AuthContextValue {
  /** `null` while loading, `undefined` when known-unauthenticated. */
  user: Me | null | undefined;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
}

export const AuthContext = createContext<AuthContextValue>({
  user: null,
  login: async () => {},
  logout: () => {},
});

export function useAuth(): AuthContextValue {
  return useContext(AuthContext);
}

/** Provides the signed-in user (via GET /auth/me) to the app shell and
 *  pages. Unauthenticated users are left as `undefined` so pages can
 *  redirect to /login. */
export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<Me | null | undefined>(null);

  useEffect(() => {
    let cancelled = false;
    const stopTokenSync = startTokenSync();
    void (async () => {
      // Supabase mode: restore the session first — the stored session's
      // access token becomes the API token, so a returning pilot user is
      // signed in without typing credentials again.
      const sb = getSupabaseClient();
      if (sb) {
        try {
          const { data } = await sb.auth.getSession();
          if (data.session?.access_token) setToken(data.session.access_token);
        } catch {
          // Fall through to the token check below; a failed restore is
          // treated as unauthenticated, not as an error.
        }
      }
      if (!getToken()) {
        if (!cancelled) setUser(undefined);
        return;
      }
      getMe()
        .then((me) => {
          if (!cancelled) setUser(me);
        })
        .catch(() => {
          if (!cancelled) {
            clearToken();
            setUser(undefined);
          }
        });
    })();
    return () => {
      cancelled = true;
      stopTokenSync();
    };
  }, []);

  const login = useCallback(async (email: string, password: string) => {
    const sb = getSupabaseClient();
    if (sb) {
      // Supabase mode (pilot): sign in against the Supabase project,
      // then mirror the session's access token into the existing
      // `ap_token` cookie — the API verifies the Supabase JWT itself.
      const { data, error } = await sb.auth.signInWithPassword({ email, password });
      if (error || !data.session) {
        throw new Error(error?.message ?? "Sign-in failed.");
      }
      mirrorSessionToApiToken(data.session);
    } else {
      // Stub mode (local dev / E2E): the demo password login.
      const { access_token } = await apiLogin(email, password);
      setToken(access_token);
    }
    const me = await getMe();
    setUser(me);
  }, []);

  // NOTE (F3): signing out revokes the refresh token server-side
  // (global scope) and deletes the session from this browser, but an
  // already-issued access JWT stays valid until it expires (Supabase
  // default 1 hour; 8 hours for stub tokens). The API verifies tokens
  // statelessly and keeps no revocation list, so a copied token can
  // still call the API inside that window. That is standard JWT
  // behaviour, not something this logout can change.
  const logout = useCallback(() => {
    // Clear local credentials and UI state synchronously, so the
    // redirect to /login can never race with a still-valid token.
    clearToken();
    setUser(undefined);
    const sb = getSupabaseClient();
    if (!sb) return;
    void (async () => {
      const clearSessionCookie = () =>
        cookieStorage.removeItem(SUPABASE_SESSION_COOKIE);
      try {
        const { error } = await sb.auth.signOut();
        if (!error) return;
        // With the default (global) scope, supabase-js keeps the
        // local session when the server call fails. Fall back to the
        // local scope, which removes the session before its network
        // call — the library's own guidance for exactly this case.
        const { error: localError } = await sb.auth.signOut({
          scope: "local",
        });
        if (localError) clearSessionCookie();
      } catch {
        // signOut itself threw (e.g. a storage failure): try the
        // local scope, then remove the stored session directly.
        try {
          const { error: localError } = await sb.auth.signOut({
            scope: "local",
          });
          if (localError) clearSessionCookie();
        } catch {
          clearSessionCookie();
        }
      }
    })();
  }, []);

  const value = useMemo(() => ({ user, login, logout }), [user, login, logout]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
