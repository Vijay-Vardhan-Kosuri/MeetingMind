import { Link, useParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { Plus, Settings, Video } from "lucide-react";
import { meetingApi, workspaceApi } from "@/services/api";
import { StatusBadge } from "@/components/ui/StatusBadge";
import type { Meeting } from "@/types";

export function WorkspaceDashboardPage() {
  const { workspaceId } = useParams<{ workspaceId: string }>();

  const { data: ws } = useQuery({
    queryKey: ["workspace", workspaceId],
    queryFn: async () => (await workspaceApi.get(workspaceId!)).data,
    enabled: !!workspaceId,
  });

  const { data: meetingsData } = useQuery({
    queryKey: ["workspace-meetings", workspaceId],
    queryFn: async () => (await meetingApi.list({ workspace: workspaceId })).data,
    enabled: !!workspaceId,
  });

  const { data: activity } = useQuery({
    queryKey: ["workspace-activity", workspaceId],
    queryFn: async () => (await workspaceApi.activity(workspaceId!)).data,
    enabled: !!workspaceId,
  });

  const meetings: Meeting[] = meetingsData?.results || [];

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p className="text-xs font-medium text-slate-500">{ws?.organization_name}</p>
          <h1 className="text-2xl font-bold text-slate-900">{ws?.name || "Workspace"}</h1>
          <p className="text-sm text-slate-600">{ws?.description}</p>
        </div>
        <div className="flex gap-2">
          <Link to={`/workspaces/${workspaceId}/settings`} className="btn-secondary">
            <Settings className="h-4 w-4" /> Workspace Settings
          </Link>
          <Link to={`/meetings/new?workspace=${workspaceId}`} className="btn-primary">
            <Plus className="h-4 w-4" /> New Meeting
          </Link>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="card p-5 lg:col-span-2">
          <h2 className="text-base font-semibold text-slate-900 mb-4">Workspace Meetings</h2>
          {meetings.length === 0 ? (
            <p className="text-sm text-slate-500">No meetings scheduled in this workspace.</p>
          ) : (
            <div className="divide-y divide-slate-100">
              {meetings.map((m) => (
                <Link
                  key={m.id}
                  to={`/meetings/${m.id}`}
                  className="flex items-center justify-between py-3 hover:bg-slate-50 px-2 -mx-2 rounded-lg"
                >
                  <div className="flex items-center gap-3 min-w-0">
                    <Video className="h-4 w-4 text-slate-400 shrink-0" />
                    <div className="min-w-0">
                      <p className="truncate text-sm font-medium text-slate-900">{m.title}</p>
                      <p className="text-xs text-slate-500">
                        {new Date(m.scheduled_start).toLocaleString()}
                      </p>
                    </div>
                  </div>
                  <StatusBadge status={m.status} />
                </Link>
              ))}
            </div>
          )}
        </div>

        <div className="card p-5">
          <h2 className="text-base font-semibold text-slate-900 mb-4">Activity Log</h2>
          <div className="space-y-3">
            {(activity || []).slice(0, 12).map((log: any) => (
              <div key={log.id} className="text-xs border-l-2 border-slate-200 pl-3">
                <p className="font-medium text-slate-800">{log.action}</p>
                <p className="text-slate-500">
                  {log.actor_email || "System"} · {new Date(log.created_at).toLocaleString()}
                </p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
