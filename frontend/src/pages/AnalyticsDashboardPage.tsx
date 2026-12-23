import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { analyticsApi } from "@/services/api";
import { useAuthStore } from "@/store/authStore";

export function AnalyticsDashboardPage() {
  const activeOrgId = useAuthStore((s) => s.activeOrgId);
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");
  const [scope, setScope] = useState<"organization" | "personal">("organization");

  const { data, isLoading } = useQuery({
    queryKey: ["analytics-overview", activeOrgId, dateFrom, dateTo, scope],
    queryFn: async () =>
      (
        await analyticsApi.overview({
          organization: activeOrgId || undefined,
          date_from: dateFrom || undefined,
          date_to: dateTo || undefined,
          scope,
        })
      ).data,
  });

  const summary = data?.summary;
  const trends = data?.activity_trends || [];
  const taskBreakdown = data?.task_breakdown || [];

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Analytics</h1>
          <p className="text-sm text-slate-600">
            Real-time metrics computed from meeting, transcription, and task records.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <select
            className="input-field w-36 py-1.5 text-xs"
            value={scope}
            onChange={(e) => setScope(e.target.value as any)}
          >
            <option value="organization">Organization</option>
            <option value="personal">Personal</option>
          </select>
          <input
            type="date"
            className="input-field w-36 py-1.5 text-xs"
            value={dateFrom}
            onChange={(e) => setDateFrom(e.target.value)}
          />
          <input
            type="date"
            className="input-field w-36 py-1.5 text-xs"
            value={dateTo}
            onChange={(e) => setDateTo(e.target.value)}
          />
        </div>
      </div>

      {isLoading ? (
        <p className="text-sm text-slate-500">Calculating analytics...</p>
      ) : (
        <>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <div className="card p-5">
              <p className="text-xs font-medium text-slate-500 uppercase">Total Meetings</p>
              <p className="mt-2 text-2xl font-bold">{summary?.total_meetings ?? 0}</p>
            </div>
            <div className="card p-5">
              <p className="text-xs font-medium text-slate-500 uppercase">Transcription Rate</p>
              <p className="mt-2 text-2xl font-bold">{summary?.transcription_completion_rate ?? 0}%</p>
            </div>
            <div className="card p-5">
              <p className="text-xs font-medium text-slate-500 uppercase">Tasks Generated</p>
              <p className="mt-2 text-2xl font-bold">{summary?.tasks_generated ?? 0}</p>
            </div>
            <div className="card p-5">
              <p className="text-xs font-medium text-slate-500 uppercase">Overdue Tasks</p>
              <p className="mt-2 text-2xl font-bold text-red-600">{summary?.overdue_tasks ?? 0}</p>
            </div>
          </div>

          <div className="grid gap-6 lg:grid-cols-2">
            <div className="card p-5">
              <h2 className="text-sm font-semibold text-slate-900 mb-4">Meeting Activity Trend</h2>
              {trends.length === 0 ? (
                <p className="text-sm text-slate-500 py-12 text-center">No meeting data in selected range.</p>
              ) : (
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={trends}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                      <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Line type="monotone" dataKey="meetings" stroke="#2563eb" strokeWidth={2} />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              )}
            </div>

            <div className="card p-5">
              <h2 className="text-sm font-semibold text-slate-900 mb-4">Task Status Distribution</h2>
              {taskBreakdown.length === 0 ? (
                <p className="text-sm text-slate-500 py-12 text-center">No tasks recorded yet.</p>
              ) : (
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={taskBreakdown}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis dataKey="status" tick={{ fontSize: 11 }} />
                      <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Bar dataKey="count" fill="#2563eb" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
