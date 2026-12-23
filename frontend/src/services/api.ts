import axios from "axios";
import { useAuthStore } from "@/store/authStore";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "/api/v1";

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

api.interceptors.request.use((config) => {
  const { accessToken, activeOrgId, activeWorkspaceId } = useAuthStore.getState();
  if (accessToken) {
    config.headers.Authorization = `Bearer ${accessToken}`;
  }
  if (activeOrgId) {
    config.headers["X-Organization-Id"] = activeOrgId;
  }
  if (activeWorkspaceId) {
    config.headers["X-Workspace-Id"] = activeWorkspaceId;
  }
  return config;
});

api.interceptors.response.use(
  (resp) => resp,
  async (error) => {
    const originalRequest = error.config;
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      const { refreshToken, setTokens, logout } = useAuthStore.getState();
      if (refreshToken) {
        try {
          const res = await axios.post(`${API_BASE_URL}/auth/token/refresh/`, {
            refresh: refreshToken,
          });
          setTokens(res.data.access, res.data.refresh);
          originalRequest.headers.Authorization = `Bearer ${res.data.access}`;
          return api(originalRequest);
        } catch {
          logout();
        }
      } else {
        logout();
      }
    }
    return Promise.reject(error);
  }
);

export const authApi = {
  register: (data: any) => api.post("/auth/register/", data),
  login: (data: any) => api.post("/auth/login/", data),
  logout: (data: any) => api.post("/auth/logout/", data),
  profile: () => api.get("/auth/profile/"),
  updateProfile: (data: any) => api.patch("/auth/profile/", data),
  uploadAvatar: (formData: FormData) =>
    api.post("/auth/profile/avatar/", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    }),
  changePassword: (data: any) => api.post("/auth/change-password/", data),
  requestPasswordReset: (email: string) => api.post("/auth/password-reset/", { email }),
  confirmPasswordReset: (data: any) => api.post("/auth/password-reset/confirm/", data),
  setupMfa: () => api.post("/auth/mfa/setup/"),
  enableMfa: (code: string) => api.post("/auth/mfa/enable/", { code }),
  disableMfa: () => api.post("/auth/mfa/disable/"),
  sessions: () => api.get("/auth/sessions/"),
  revokeSession: (id: string) => api.post(`/auth/sessions/${id}/revoke/`),
  loginHistory: () => api.get("/auth/login-history/"),
  adminUsers: (params?: any) => api.get("/auth/users/", { params }),
  deactivateUser: (id: string) => api.post(`/auth/users/${id}/deactivate/`),
  activateUser: (id: string) => api.post(`/auth/users/${id}/activate/`),
};

export const orgApi = {
  list: (params?: any) => api.get("/organizations/", { params }),
  get: (id: string) => api.get(`/organizations/${id}/`),
  create: (data: any) => api.post("/organizations/", data),
  update: (id: string, data: any) => api.patch(`/organizations/${id}/`, data),
  members: (id: string) => api.get(`/organizations/${id}/members/`),
  invite: (id: string, data: any) => api.post(`/organizations/${id}/invite/`, data),
  invitations: (id: string) => api.get(`/organizations/${id}/invitations/`),
  myInvitations: () => api.get("/organizations/invitations/mine/"),
  respondInvitation: (token: string, decision: "accept" | "reject") =>
    api.post(`/organizations/invitations/${token}/respond/`, { decision }),
  updateMemberRole: (orgId: string, userId: string, role_slug: string) =>
    api.post(`/organizations/${orgId}/members/${userId}/role/`, { role_slug }),
  removeMember: (orgId: string, userId: string) =>
    api.delete(`/organizations/${orgId}/members/${userId}/`),
};

export const workspaceApi = {
  list: (params?: any) => api.get("/workspaces/", { params }),
  get: (id: string) => api.get(`/workspaces/${id}/`),
  create: (data: any) => api.post("/workspaces/", data),
  update: (id: string, data: any) => api.patch(`/workspaces/${id}/`, data),
  members: (id: string) => api.get(`/workspaces/${id}/members/`),
  addMember: (id: string, data: any) => api.post(`/workspaces/${id}/members/`, data),
  removeMember: (id: string, userId: string) => api.delete(`/workspaces/${id}/members/${userId}/`),
  activity: (id: string) => api.get(`/workspaces/${id}/activity/`),
};

export const meetingApi = {
  list: (params?: any) => api.get("/meetings/", { params }),
  get: (id: string) => api.get(`/meetings/${id}/`),
  create: (data: any) => api.post("/meetings/", data),
  update: (id: string, data: any) => api.patch(`/meetings/${id}/`, data),
  delete: (id: string) => api.delete(`/meetings/${id}/`),
  archive: (id: string) => api.post(`/meetings/${id}/archive/`),
  addParticipant: (id: string, data: any) => api.post(`/meetings/${id}/participants/`, data),
  addAgenda: (id: string, data: any) => api.post(`/meetings/${id}/agendas/`, data),
};

export const recordingApi = {
  list: (params?: any) => api.get("/recordings/", { params }),
  upload: (formData: FormData, onProgress?: (pct: number) => void) =>
    api.post("/recordings/", formData, {
      headers: { "Content-Type": "multipart/form-data" },
      onUploadProgress: (e) => {
        if (onProgress && e.total) {
          onProgress(Math.round((e.loaded * 100) / e.total));
        }
      },
    }),
  process: (id: string, language = "auto") =>
    api.post(`/recordings/${id}/process/`, { language }),
  jobs: (id: string) => api.get(`/recordings/${id}/jobs/`),
  delete: (id: string) => api.delete(`/recordings/${id}/`),
};

export const transcriptionApi = {
  list: (params?: any) => api.get("/transcriptions/", { params }),
  edit: (id: string, data: any) => api.post(`/transcriptions/${id}/edit/`, data),
  versions: (id: string) => api.get(`/transcriptions/${id}/versions/`),
  exportUrl: (id: string, fmt = "txt") =>
    `${API_BASE_URL}/transcriptions/${id}/export/?export_format=${fmt}`,
};

export const speakerApi = {
  list: (params?: any) => api.get("/diarization/speakers/", { params }),
  assignParticipant: (id: string, data: any) =>
    api.post(`/diarization/speakers/${id}/assign_participant/`, data),
  timeline: (meetingId: string) =>
    api.get("/diarization/speakers/timeline/", { params: { meeting: meetingId } }),
};

export const summaryApi = {
  list: (params?: any) => api.get("/summaries/", { params }),
  generate: (meetingId: string, summary_length = "medium") =>
    api.post("/summaries/generate/", { meeting: meetingId, summary_length }),
  update: (id: string, data: any) => api.put(`/summaries/${id}/`, data),
};

export const actionItemApi = {
  list: (params?: any) => api.get("/action-items/", { params }),
  create: (data: any) => api.post("/action-items/", data),
  extract: (meetingId: string) => api.post("/action-items/extract/", { meeting: meetingId }),
  approve: (id: string, data: any) => api.post(`/action-items/${id}/approve/`, data),
  reject: (id: string) => api.post(`/action-items/${id}/reject/`),
};

export const taskApi = {
  list: (params?: any) => api.get("/tasks/", { params }),
  get: (id: string) => api.get(`/tasks/${id}/`),
  create: (data: any) => api.post("/tasks/", data),
  update: (id: string, data: any) => api.patch(`/tasks/${id}/`, data),
  delete: (id: string) => api.delete(`/tasks/${id}/`),
  assign: (id: string, assignee: string, note = "") =>
    api.post(`/tasks/${id}/assign/`, { assignee, note }),
  addComment: (id: string, content: string) =>
    api.post(`/tasks/${id}/comments/`, { content }),
};

export const calendarApi = {
  feed: (params?: any) => api.get("/calendar/feed/", { params }),
  createEvent: (data: any) => api.post("/calendar/events/", data),
  rescheduleMeeting: (meeting_id: string, scheduled_start: string) =>
    api.post("/calendar/events/reschedule_meeting/", { meeting_id, scheduled_start }),
};

export const searchApi = {
  query: (params: any) => api.get("/search/", { params }),
  history: () => api.get("/search/history/"),
  saved: () => api.get("/search/saved/"),
  saveSearch: (data: any) => api.post("/search/saved/", data),
};

export const analyticsApi = {
  overview: (params?: any) => api.get("/analytics/overview/", { params }),
};

export const notificationApi = {
  list: (params?: any) => api.get("/notifications/", { params }),
  unreadCount: () => api.get("/notifications/unread_count/"),
  markRead: (id: string) => api.post(`/notifications/${id}/mark_read/`),
  markAllRead: () => api.post("/notifications/mark_all_read/"),
  preferences: () => api.get("/notifications/preferences/"),
  updatePreferences: (data: any) => api.patch("/notifications/preferences/", data),
};

export const reportApi = {
  list: () => api.get("/reports/"),
  create: (data: any) => api.post("/reports/", data),
  downloadBlob: (id: string) => api.get(`/reports/${id}/download/`, { responseType: "blob" }),
};

export const rbacApi = {
  roles: () => api.get("/rbac/roles/"),
  permissions: () => api.get("/rbac/permissions/"),
  userRoles: (params?: any) => api.get("/rbac/user-roles/", { params }),
  assignRole: (data: any) => api.post("/rbac/user-roles/", data),
  revokeRole: (data: any) => api.delete("/rbac/user-roles/", { data }),
  history: () => api.get("/rbac/history/"),
};

export const auditApi = {
  logs: (params?: any) => api.get("/audit/logs/", { params }),
};

export const systemApi = {
  health: () => api.get("/health/"),
  configurations: () => api.get("/system/configurations/"),
  createConfig: (data: any) => api.post("/system/configurations/", data),
  updateConfig: (id: string, data: any) => api.patch(`/system/configurations/${id}/`, data),
};

export const integrationApi = {
  status: () => api.get("/integrations/status/"),
};
