import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { AppLayout } from "@/layouts/AppLayout";
import { ProtectedRoute } from "@/components/auth/ProtectedRoute";
import { ToastContainer } from "@/components/ui/ToastContainer";

import { LandingPage } from "@/pages/LandingPage";
import { LoginPage } from "@/pages/LoginPage";
import { RegisterPage } from "@/pages/RegisterPage";
import { ForgotPasswordPage } from "@/pages/ForgotPasswordPage";
import { UserDashboardPage } from "@/pages/UserDashboardPage";
import { OrganizationsPage } from "@/pages/OrganizationsPage";
import { OrganizationDashboardPage } from "@/pages/OrganizationDashboardPage";
import { OrganizationSettingsPage } from "@/pages/OrganizationSettingsPage";
import { MemberManagementPage } from "@/pages/MemberManagementPage";
import { WorkspaceDashboardPage } from "@/pages/WorkspaceDashboardPage";
import { WorkspaceSettingsPage } from "@/pages/WorkspaceSettingsPage";
import { MeetingListPage } from "@/pages/MeetingListPage";
import { CreateMeetingPage } from "@/pages/CreateMeetingPage";
import { MeetingDetailsPage } from "@/pages/MeetingDetailsPage";
import { RecordingUploadPage } from "@/pages/RecordingUploadPage";
import { AudioPlayerPage } from "@/pages/AudioPlayerPage";
import { TranscriptionViewerPage } from "@/pages/TranscriptionViewerPage";
import { SpeakerManagementPage } from "@/pages/SpeakerManagementPage";
import { AISummaryViewerPage } from "@/pages/AISummaryViewerPage";
import { ActionItemReviewPage } from "@/pages/ActionItemReviewPage";
import { TaskDashboardPage } from "@/pages/TaskDashboardPage";
import { TaskDetailsPage } from "@/pages/TaskDetailsPage";
import { CalendarPage } from "@/pages/CalendarPage";
import { SearchResultsPage } from "@/pages/SearchResultsPage";
import { AnalyticsDashboardPage } from "@/pages/AnalyticsDashboardPage";
import { ReportsPage } from "@/pages/ReportsPage";
import { NotificationsPage } from "@/pages/NotificationsPage";
import { ProfilePage } from "@/pages/ProfilePage";
import { RBACManagementPage } from "@/pages/RBACManagementPage";
import { AuditLogsPage } from "@/pages/AuditLogsPage";
import { SuperAdminPage } from "@/pages/SuperAdminPage";
import { ForbiddenPage, NotFoundPage } from "@/pages/ErrorPages";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      staleTime: 15000,
    },
  },
});

function WithLayout({ children }: { children: React.ReactNode }) {
  return (
    <ProtectedRoute>
      <AppLayout>{children}</AppLayout>
    </ProtectedRoute>
  );
}

export function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/forgot-password" element={<ForgotPasswordPage />} />
          <Route path="/reset-password" element={<ForgotPasswordPage />} />

          <Route path="/dashboard" element={<WithLayout><UserDashboardPage /></WithLayout>} />
          <Route path="/organizations" element={<WithLayout><OrganizationsPage /></WithLayout>} />
          <Route path="/organizations/:orgId" element={<WithLayout><OrganizationDashboardPage /></WithLayout>} />
          <Route path="/organizations/:orgId/settings" element={<WithLayout><OrganizationSettingsPage /></WithLayout>} />
          <Route path="/organizations/:orgId/members" element={<WithLayout><MemberManagementPage /></WithLayout>} />
          <Route path="/workspaces/:workspaceId" element={<WithLayout><WorkspaceDashboardPage /></WithLayout>} />
          <Route path="/workspaces/:workspaceId/settings" element={<WithLayout><WorkspaceSettingsPage /></WithLayout>} />

          <Route path="/meetings" element={<WithLayout><MeetingListPage /></WithLayout>} />
          <Route path="/meetings/new" element={<WithLayout><CreateMeetingPage /></WithLayout>} />
          <Route path="/meetings/:meetingId" element={<WithLayout><MeetingDetailsPage /></WithLayout>} />
          <Route path="/meetings/:meetingId/upload" element={<WithLayout><RecordingUploadPage /></WithLayout>} />
          <Route path="/meetings/:meetingId/player" element={<WithLayout><AudioPlayerPage /></WithLayout>} />
          <Route path="/meetings/:meetingId/transcript" element={<WithLayout><TranscriptionViewerPage /></WithLayout>} />
          <Route path="/meetings/:meetingId/speakers" element={<WithLayout><SpeakerManagementPage /></WithLayout>} />
          <Route path="/meetings/:meetingId/summary" element={<WithLayout><AISummaryViewerPage /></WithLayout>} />
          <Route path="/meetings/:meetingId/action-items" element={<WithLayout><ActionItemReviewPage /></WithLayout>} />

          <Route path="/tasks" element={<WithLayout><TaskDashboardPage /></WithLayout>} />
          <Route path="/tasks/:taskId" element={<WithLayout><TaskDetailsPage /></WithLayout>} />
          <Route path="/calendar" element={<WithLayout><CalendarPage /></WithLayout>} />
          <Route path="/search" element={<WithLayout><SearchResultsPage /></WithLayout>} />
          <Route path="/analytics" element={<WithLayout><AnalyticsDashboardPage /></WithLayout>} />
          <Route path="/reports" element={<WithLayout><ReportsPage /></WithLayout>} />
          <Route path="/notifications" element={<WithLayout><NotificationsPage /></WithLayout>} />
          <Route path="/profile" element={<WithLayout><ProfilePage /></WithLayout>} />

          <Route
            path="/rbac"
            element={
              <ProtectedRoute requiredPermission="role.manage">
                <AppLayout><RBACManagementPage /></AppLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/audit-logs"
            element={
              <ProtectedRoute requiredPermission="audit.view">
                <AppLayout><AuditLogsPage /></AppLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/admin"
            element={
              <ProtectedRoute requiredPermission="system.configure">
                <AppLayout><SuperAdminPage /></AppLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/admin/config"
            element={
              <ProtectedRoute requiredPermission="system.configure">
                <AppLayout><SuperAdminPage /></AppLayout>
              </ProtectedRoute>
            }
          />

          <Route path="/403" element={<ForbiddenPage />} />
          <Route path="/404" element={<NotFoundPage />} />
          <Route path="*" element={<Navigate to="/404" replace />} />
        </Routes>
        <ToastContainer />
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export default App;
