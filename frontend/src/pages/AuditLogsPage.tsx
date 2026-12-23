import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { auditApi } from "@/services/api";
import { useAuthStore } from "@/store/authStore";
import type { AuditLog } from "@/types";

export function AuditLogsPage() {
  const activeOrgId = useAuthStore((s) => s.activeOrgId);
  const [search, setSearch] = useState("");

  const { data, isLoading } = useQuery({
    queryKey: ["audit-logs", activeOrgId, search],
    queryFn: async () =>
      (
        await auditApi.logs({
          organization_id: activeOrgId || undefined,
          search: search || undefined,
        })
      ).data,
  });

  const logs: AuditLog[] = data?.results || [];

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Audit Logs</h1>
          <p className="text-sm text-slate-600">
            Immutable security and compliance trail across organizations and workspaces.
          </p>
        </div>
        <input
          type="search"
          className="input-field sm:w-64"
          placeholder="Filter by action or actor..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
      </div>

      <div className="card overflow-hidden">
        {isLoading ? (
          <p className="p-6 text-sm text-slate-500">Loading audit logs...</p>
        ) : (
          <table className="min-w-full divide-y divide-slate-200 text-xs">
            <thead className="bg-slate-50 text-left font-semibold uppercase tracking-wider text-slate-500">
              <tr>
                <th className="px-4 py-3">Timestamp</th>
                <th className="px-4 py-3">Actor</th>
                <th className="px-4 py-3">Action</th>
                <th className="px-4 py-3">Resource</th>
                <th className="px-4 py-3">IP Address</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 bg-white">
              {logs.map((log) => (
                <tr key={log.id}>
                  <td className="px-4 py-3 text-slate-500">
                    {new Date(log.created_at).toLocaleString()}
                  </td>
                  <td className="px-4 py-3 font-medium text-slate-900">
                    {log.actor_email || "System / Anonymous"}
                  </td>
                  <td className="px-4 py-3 font-mono text-brand-700">{log.action}</td>
                  <td className="px-4 py-3 text-slate-600">
                    {log.resource_type} ({log.resource_id.slice(0, 8)})
                  </td>
                  <td className="px-4 py-3 text-slate-500">{log.ip_address || "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
