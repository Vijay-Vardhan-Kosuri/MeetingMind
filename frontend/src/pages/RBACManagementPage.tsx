import { useQuery } from "@tanstack/react-query";
import { Shield } from "lucide-react";
import { rbacApi } from "@/services/api";

export function RBACManagementPage() {
  const { data: rolesData } = useQuery({
    queryKey: ["rbac-roles"],
    queryFn: async () => (await rbacApi.roles()).data,
  });

  const { data: history = [] } = useQuery({
    queryKey: ["rbac-history"],
    queryFn: async () => (await rbacApi.history()).data,
  });

  const roles = rolesData?.results || rolesData || [];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Roles & Permissions (RBAC)</h1>
        <p className="text-sm text-slate-600">
          Database-backed role definitions, granular permissions, and assignment audit trail.
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        {roles.map((role: any) => (
          <div key={role.id} className="card p-5 space-y-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Shield className="h-4 w-4 text-brand-600" />
                <h2 className="text-base font-semibold text-slate-900">{role.name}</h2>
              </div>
              <span className="rounded bg-slate-100 px-2 py-0.5 text-xs capitalize text-slate-600">
                {role.scope}
              </span>
            </div>
            <p className="text-xs text-slate-600">{role.description}</p>
            <div className="flex flex-wrap gap-1.5">
              {(role.permissions || []).map((p: any) => (
                <span
                  key={p.id}
                  className="rounded bg-brand-50 px-2 py-0.5 font-mono text-[11px] text-brand-700"
                >
                  {p.code}
                </span>
              ))}
            </div>
          </div>
        ))}
      </div>

      <div className="card p-5">
        <h2 className="text-base font-semibold text-slate-900 mb-3">Role Assignment History</h2>
        <div className="divide-y divide-slate-100 text-xs">
          {history.map((h: any) => (
            <div key={h.id} className="flex items-center justify-between py-2">
              <span>
                <strong>{h.user_email}</strong> · {h.action} <code>{h.role_slug}</code> (by{" "}
                {h.actor_email || "System"})
              </span>
              <span className="text-slate-400">{new Date(h.created_at).toLocaleString()}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
