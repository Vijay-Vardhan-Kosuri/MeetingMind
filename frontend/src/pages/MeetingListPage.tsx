import { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { Plus, Search, Video } from "lucide-react";
import { meetingApi } from "@/services/api";
import { useAuthStore } from "@/store/authStore";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { EmptyState } from "@/components/ui/EmptyState";
import type { Meeting } from "@/types";

export function MeetingListPage() {
  const activeOrgId = useAuthStore((s) => s.activeOrgId);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [typeFilter, setTypeFilter] = useState("");

  const { data, isLoading } = useQuery({
    queryKey: ["meetings", activeOrgId, search, statusFilter, typeFilter],
    queryFn: async () =>
      (
        await meetingApi.list({
          organization: activeOrgId || undefined,
          search: search || undefined,
          status: statusFilter || undefined,
          meeting_type: typeFilter || undefined,
        })
      ).data,
  });

  const meetings: Meeting[] = data?.results || [];

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Meetings</h1>
          <p className="text-sm text-slate-600">
            Browse, filter, and manage scheduled and processed meetings.
          </p>
        </div>
        <Link to="/meetings/new" className="btn-primary">
          <Plus className="h-4 w-4" /> Create Meeting
        </Link>
      </div>

      <div className="card p-4 flex flex-col gap-3 sm:flex-row sm:items-center">
        <div className="relative flex-1">
          <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
          <input
            type="search"
            className="input-field pl-9"
            placeholder="Search by title, description, or notes..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        <select
          className="input-field sm:w-48"
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
        >
          <option value="">All Statuses</option>
          <option value="scheduled">Scheduled</option>
          <option value="recording_uploaded">Recording Uploaded</option>
          <option value="queued">Queued</option>
          <option value="processing">Processing</option>
          <option value="transcription_completed">Transcription Completed</option>
          <option value="analysis_completed">Analysis Completed</option>
          <option value="failed">Failed</option>
          <option value="archived">Archived</option>
        </select>
        <select
          className="input-field sm:w-44"
          value={typeFilter}
          onChange={(e) => setTypeFilter(e.target.value)}
        >
          <option value="">All Types</option>
          <option value="standup">Daily Standup</option>
          <option value="planning">Planning</option>
          <option value="review">Review</option>
          <option value="client">Client Meeting</option>
          <option value="executive">Executive</option>
          <option value="one_on_one">1:1</option>
          <option value="general">General</option>
        </select>
      </div>

      {isLoading ? (
        <p className="text-sm text-slate-500">Loading meetings...</p>
      ) : meetings.length === 0 ? (
        <EmptyState
          icon={<Video className="h-10 w-10" />}
          title="No meetings match your filters"
          description="Try clearing your search filters or schedule a new meeting."
          action={
            <Link to="/meetings/new" className="btn-primary">
              Create Meeting
            </Link>
          }
        />
      ) : (
        <div className="card overflow-hidden">
          <table className="min-w-full divide-y divide-slate-200 text-sm">
            <thead className="bg-slate-50 text-left text-xs font-semibold uppercase tracking-wider text-slate-500">
              <tr>
                <th className="px-4 py-3">Meeting</th>
                <th className="px-4 py-3">Workspace</th>
                <th className="px-4 py-3">Scheduled</th>
                <th className="px-4 py-3">Type</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 bg-white">
              {meetings.map((m) => (
                <tr key={m.id} className="hover:bg-slate-50">
                  <td className="px-4 py-3">
                    <Link to={`/meetings/${m.id}`} className="font-medium text-slate-900 hover:text-brand-600">
                      {m.title}
                    </Link>
                    {m.is_confidential && (
                      <span className="ml-2 rounded bg-amber-50 px-1.5 py-0.5 text-[10px] font-medium text-amber-700">
                        Confidential
                      </span>
                    )}
                  </td>
                  <td className="px-4 py-3 text-slate-600">{m.workspace_name}</td>
                  <td className="px-4 py-3 text-slate-600">
                    {new Date(m.scheduled_start).toLocaleString()}
                  </td>
                  <td className="px-4 py-3 capitalize text-slate-600">
                    {m.meeting_type.replace(/_/g, " ")}
                  </td>
                  <td className="px-4 py-3">
                    <StatusBadge status={m.status} />
                  </td>
                  <td className="px-4 py-3 text-right">
                    <Link
                      to={`/meetings/${m.id}`}
                      className="text-xs font-medium text-brand-600 hover:underline"
                    >
                      Open
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
