import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { authApi, integrationApi, systemApi } from "@/services/api";
import { useToastStore } from "@/store/toastStore";
import { StatusBadge } from "@/components/ui/StatusBadge";

export function SuperAdminPage() {
  const addToast = useToastStore((s) => s.addToast);
  const queryClient = useQueryClient();
  const [cfgKey, setCfgKey] = useState("");
  const [cfgVal, setCfgVal] = useState("");

  const { data: usersData } = useQuery({
    queryKey: ["admin-users"],
    queryFn: async () => (await authApi.adminUsers()).data,
  });

  const { data: aiStatus } = useQuery({
    queryKey: ["ai-provider-status"],
    queryFn: async () => (await integrationApi.status()).data,
  });

  const { data: configsData } = useQuery({
    queryKey: ["system-configs"],
    queryFn: async () => (await systemApi.configurations()).data,
  });

  const toggleUser = useMutation({
    mutationFn: ({ id, active }: { id: string; active: boolean }) =>
      active ? authApi.deactivateUser(id) : authApi.activateUser(id),
    onSuccess: () => {
      addToast({ type: "success", title: "User status updated" });
      queryClient.invalidateQueries({ queryKey: ["admin-users"] });
    },
  });

  const addConfig = useMutation({
    mutationFn: () => systemApi.createConfig({ key: cfgKey, value: cfgVal, category: "platform" }),
    onSuccess: () => {
      addToast({ type: "success", title: "Configuration saved" });
      setCfgKey("");
      setCfgVal("");
      queryClient.invalidateQueries({ queryKey: ["system-configs"] });
    },
  });

  const users = usersData?.results || [];
  const configs = configsData?.results || [];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Super Admin & System Configuration</h1>
        <p className="text-sm text-slate-600">
          Platform-wide user management, AI provider diagnostics, and system configuration.
        </p>
      </div>

      {aiStatus && (
        <div className="grid gap-4 sm:grid-cols-3">
          {["stt", "diarization", "llm"].map((k) => (
            <div key={k} className="card p-4">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold uppercase text-slate-500">{k} Provider</span>
                <StatusBadge status={aiStatus[k].configured ? "completed" : "pending"} />
              </div>
              <p className="mt-2 text-sm font-semibold text-slate-900">{aiStatus[k].provider}</p>
              <p className="text-xs text-slate-500">{aiStatus[k].status}</p>
            </div>
          ))}
        </div>
      )}

      <div className="card p-5 space-y-4">
        <h2 className="text-base font-semibold text-slate-900">Platform Users</h2>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-slate-200 text-sm">
            <thead className="bg-slate-50 text-left text-xs font-semibold uppercase text-slate-500">
              <tr>
                <th className="px-3 py-2">User</th>
                <th className="px-3 py-2">Email</th>
                <th className="px-3 py-2">Status</th>
                <th className="px-3 py-2 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {users.map((u: any) => (
                <tr key={u.id}>
                  <td className="px-3 py-2 font-medium">{u.full_name}</td>
                  <td className="px-3 py-2 text-slate-600">{u.email}</td>
                  <td className="px-3 py-2">
                    <StatusBadge status={u.is_active ? "completed" : "failed"} />
                  </td>
                  <td className="px-3 py-2 text-right">
                    <button
                      onClick={() => toggleUser.mutate({ id: u.id, active: u.is_active })}
                      className="text-xs font-medium text-brand-600 hover:underline"
                    >
                      {u.is_active ? "Deactivate" : "Activate"}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="card p-5 space-y-4">
        <h2 className="text-base font-semibold text-slate-900">System Configuration</h2>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            addConfig.mutate();
          }}
          className="flex gap-2"
        >
          <input
            required
            className="input-field"
            placeholder="CONFIG_KEY"
            value={cfgKey}
            onChange={(e) => setCfgKey(e.target.value)}
          />
          <input
            required
            className="input-field"
            placeholder="Value"
            value={cfgVal}
            onChange={(e) => setCfgVal(e.target.value)}
          />
          <button type="submit" className="btn-primary shrink-0">
            Save
          </button>
        </form>
        <div className="divide-y divide-slate-100 text-xs">
          {configs.map((c: any) => (
            <div key={c.id} className="flex justify-between py-2">
              <span className="font-mono font-semibold">{c.key}</span>
              <span className="text-slate-600">{c.value}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
