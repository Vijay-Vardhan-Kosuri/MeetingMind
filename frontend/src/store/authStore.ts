import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { User } from "@/types";

interface AuthState {
  user: User | null;
  accessToken: string | null;
  refreshToken: string | null;
  sessionId: string | null;
  activeOrgId: string | null;
  activeWorkspaceId: string | null;
  setAuth: (payload: {
    user: User;
    access: string;
    refresh: string;
    sessionId?: string;
  }) => void;
  setUser: (user: User) => void;
  setTokens: (access: string, refresh?: string) => void;
  setActiveOrg: (orgId: string | null) => void;
  setActiveWorkspace: (wsId: string | null) => void;
  logout: () => void;
  hasPermission: (perm: string) => boolean;
  hasRole: (role: string) => boolean;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      user: null,
      accessToken: null,
      refreshToken: null,
      sessionId: null,
      activeOrgId: null,
      activeWorkspaceId: null,
      setAuth: ({ user, access, refresh, sessionId }) =>
        set({
          user,
          accessToken: access,
          refreshToken: refresh,
          sessionId: sessionId || null,
        }),
      setUser: (user) => set({ user }),
      setTokens: (access, refresh) =>
        set((state) => ({
          accessToken: access,
          refreshToken: refresh ?? state.refreshToken,
        })),
      setActiveOrg: (orgId) => set({ activeOrgId: orgId, activeWorkspaceId: null }),
      setActiveWorkspace: (wsId) => set({ activeWorkspaceId: wsId }),
      logout: () =>
        set({
          user: null,
          accessToken: null,
          refreshToken: null,
          sessionId: null,
          activeOrgId: null,
          activeWorkspaceId: null,
        }),
      hasPermission: (perm) => {
        const user = get().user;
        if (!user || !user.is_active) return false;
        if (user.is_superuser) return true;
        return user.permissions?.includes(perm) ?? false;
      },
      hasRole: (role) => {
        const user = get().user;
        if (!user) return false;
        if (user.is_superuser && role === "super_admin") return true;
        return user.roles?.includes(role) ?? false;
      },
    }),
    {
      name: "meetingmind-auth",
    }
  )
);
