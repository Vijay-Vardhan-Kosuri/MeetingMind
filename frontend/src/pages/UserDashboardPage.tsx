import { Link } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Calendar, CheckCircle2, Clock, FileAudio, Plus, Video } from "lucide-react";
import { analyticsApi, meetingApi, orgApi, taskApi } from "@/services/api";
import { useAuthStore } from "@/store/authStore";
import { useToastStore } from "@/store/toastStore";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { EmptyState } from "@/components/ui/EmptyState";
import type { Meeting, Task } from "@/types";

export function UserDashboardPage() {
  const { user, activeOrgId, setActiveOrg } = useAuthStore();
  const addToast = useToastStore((s) => s.addToast);
  const queryClient = useQueryClient();

  const { data: analytics } = useQuery({
    queryKey: ["analytics-personal", activeOrgId],
    queryFn: async () =>
      (await analyticsApi.overview({ organization: activeOrgId || undefined })).data,
  });

  const { data: meetingsData, isLoading: meetingsLoading } = useQuery({
    queryKey: ["dashboard-meetings", activeOrgId],
    queryFn: async () =>
      (await meetingApi.list({ organization: activeOrgId || undefined, page_size: 5 })).data,
  });

  const { data: tasksData, isLoading: tasksLoading } = useQuery({
    queryKey: ["dashboard-tasks"],
    queryFn: async () => (await taskApi.list({ scope: "mine", page_size: 5 })).data,
  });

  const { data: invitations } = useQuery({
    queryKey: ["my-invitations"],
    queryFn: async () => (await orgApi.myInvitations()).data,
  });

  const respondMutation = useMutation({
    mutationFn: ({ token, decision }: { token: string; decision: "accept" | "reject" }) =>
      orgApi.respondInvitation(token, decision),
    onSuccess: (res, vars) => {
      addToast({
        type: "success",
        title: vars.decision === "accept" ? "Invitation accepted" : "Invitation declined",
      });
      if (res.data?.organization_id) {
        setActiveOrg(res.data.organization_id);
      }
      queryClient.invalidateQueries({ queryKey: ["my-invitations"] });
      queryClient.invalidateQueries({ queryKey: ["organizations"] });
    },
  });

  const meetings: Meeting[] = meetingsData?.results || [];
  const tasks: Task[] = tasksData?.results || [];
  const summary = analytics?.summary;

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            Welcome back, {user?.first_name || user?.email}
          </h1>
          <p className="text-sm text-slate-600">
            Here is your live meeting, transcription, and task overview.
          </p>
        </div>
        <div className="flex gap-2">
          <Link to="/organizations" className="btn-secondary">
            Manage Organizations
          </Link>
          <Link to="/meetings/new" className="btn-primary">
            <Plus className="h-4 w-4" /> Schedule Meeting
          </Link>
        </div>
      </div>

      {/* Pending Invitations Banner */}
      {Array.isArray(invitations) && invitations.length > 0 && (
        <div className="card border-brand-200 bg-brand-50/50 p-4 space-y-2">
          <h2 className="text-sm font-semibold text-brand-900">Pending Organization Invitations</h2>
          {invitations.map((inv: any) => (
            <div
              key={inv.id}
              className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 rounded-lg bg-white p-3 border border-brand-100"
            >
              <p className="text-sm text-slate-700">
                You were invited to join <strong>{inv.organization_name}</strong> as{" "}
                <span className="font-medium">{inv.role_slug.replace(/_/g, " ")}</span>.
              </p>
              <div className="flex gap-2">
                <button
                  onClick={() => respondMutation.mutate({ token: inv.token, decision: "accept" })}
                  className="btn-primary px-3 py-1 text-xs"
                >
                  Accept
                </button>
                <button
                  onClick={() => respondMutation.mutate({ token: inv.token, decision: "reject" })}
                  className="btn-secondary px-3 py-1 text-xs"
                >
                  Decline
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* KPI Grid */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="card p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium uppercase tracking-wider text-slate-500">
              Total Meetings
            </span>
            <Video className="h-4 w-4 text-brand-600" />
          </div>
          <p className="mt-2 text-2xl font-bold text-slate-900">
            {summary?.total_meetings ?? 0}
          </p>
          <p className="mt-1 text-xs text-slate-500">
            {summary?.meetings_conducted ?? 0} with recordings
          </p>
        </div>

        <div className="card p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium uppercase tracking-wider text-slate-500">
              Transcription Rate
            </span>
            <FileAudio className="h-4 w-4 text-emerald-600" />
          </div>
          <p className="mt-2 text-2xl font-bold text-slate-900">
            {summary?.transcription_completion_rate ?? 0}%
          </p>
          <p className="mt-1 text-xs text-slate-500">
            {Math.round((summary?.total_recording_seconds ?? 0) / 60)} mins recorded
          </p>
        </div>

        <div className="card p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium uppercase tracking-wider text-slate-500">
              Pending Tasks
            </span>
            <Clock className="h-4 w-4 text-amber-600" />
          </div>
          <p className="mt-2 text-2xl font-bold text-slate-900">
            {summary?.pending_tasks ?? 0}
          </p>
          <p className="mt-1 text-xs text-red-600">
            {summary?.overdue_tasks ?? 0} overdue
          </p>
        </div>

        <div className="card p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium uppercase tracking-wider text-slate-500">
              Completed Tasks
            </span>
            <CheckCircle2 className="h-4 w-4 text-emerald-600" />
          </div>
          <p className="mt-2 text-2xl font-bold text-slate-900">
            {summary?.tasks_completed ?? 0}
          </p>
          <p className="mt-1 text-xs text-slate-500">
            Avg {summary?.avg_task_completion_hours ?? 0}h completion
          </p>
        </div>
      </div>

      {/* Recent Meetings & My Tasks */}
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-semibold text-slate-900">Recent Meetings</h2>
            <Link to="/meetings" className="text-xs font-medium text-brand-600 hover:underline">
              View all
            </Link>
          </div>
          {meetingsLoading ? (
            <p className="text-sm text-slate-500">Loading meetings...</p>
          ) : meetings.length === 0 ? (
            <EmptyState
              icon={<Calendar className="h-8 w-8" />}
              title="No meetings yet"
              description="Create an organization and workspace, then schedule your first meeting."
              action={
                <Link to="/meetings/new" className="btn-primary text-xs">
                  Create Meeting
                </Link>
              }
            />
          ) : (
            <div className="divide-y divide-slate-100">
              {meetings.map((m) => (
                <Link
                  key={m.id}
                  to={`/meetings/${m.id}`}
                  className="flex items-center justify-between py-3 hover:bg-slate-50 rounded-lg px-2 -mx-2"
                >
                  <div className="min-w-0">
                    <p className="truncate text-sm font-medium text-slate-900">{m.title}</p>
                    <p className="text-xs text-slate-500">
                      {new Date(m.scheduled_start).toLocaleString()} · {m.workspace_name}
                    </p>
                  </div>
                  <StatusBadge status={m.status} />
                </Link>
              ))}
            </div>
          )}
        </div>

        <div className="card p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-semibold text-slate-900">My Assigned Tasks</h2>
            <Link to="/tasks" className="text-xs font-medium text-brand-600 hover:underline">
              View all
            </Link>
          </div>
          {tasksLoading ? (
            <p className="text-sm text-slate-500">Loading tasks...</p>
          ) : tasks.length === 0 ? (
            <EmptyState
              title="No assigned tasks"
              description="Tasks assigned to you from meetings or team leads will appear here."
            />
          ) : (
            <div className="divide-y divide-slate-100">
              {tasks.map((t) => (
                <Link
                  key={t.id}
                  to={`/tasks/${t.id}`}
                  className="flex items-center justify-between py-3 hover:bg-slate-50 rounded-lg px-2 -mx-2"
                >
                  <div className="min-w-0">
                    <p className="truncate text-sm font-medium text-slate-900">{t.title}</p>
                    <p className="text-xs text-slate-500">
                      Due: {t.due_date || "No deadline"} · Priority: {t.priority}
                    </p>
                  </div>
                  <StatusBadge status={t.status} />
                </Link>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
