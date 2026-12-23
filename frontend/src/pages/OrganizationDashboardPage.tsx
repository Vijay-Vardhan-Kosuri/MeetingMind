import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { FolderKanban, Plus, Settings, Users } from "lucide-react";
import { orgApi, workspaceApi } from "@/services/api";
import { useToastStore } from "@/store/toastStore";
import { Modal } from "@/components/ui/Modal";
import type { Workspace } from "@/types";

export function OrganizationDashboardPage() {
  const { orgId } = useParams<{ orgId: string }>();
  const addToast = useToastStore((s) => s.addToast);
  const queryClient = useQueryClient();
  const [wsOpen, setWsOpen] = useState(false);
  const [wsName, setWsName] = useState("");
  const [wsDesc, setWsDesc] = useState("");
  const [wsVisibility, setWsVisibility] = useState<"private" | "organization">("private");

  const { data: org } = useQuery({
    queryKey: ["organization", orgId],
    queryFn: async () => (await orgApi.get(orgId!)).data,
    enabled: !!orgId,
  });

  const { data: wsData } = useQuery({
    queryKey: ["workspaces", orgId],
    queryFn: async () => (await workspaceApi.list({ organization: orgId })).data,
    enabled: !!orgId,
  });

  const createWs = useMutation({
    mutationFn: () =>
      workspaceApi.create({
        organization: orgId,
        name: wsName,
        description: wsDesc,
        visibility: wsVisibility,
      }),
    onSuccess: () => {
      addToast({ type: "success", title: "Workspace created" });
      queryClient.invalidateQueries({ queryKey: ["workspaces", orgId] });
      setWsOpen(false);
      setWsName("");
      setWsDesc("");
    },
    onError: (err: any) => {
      addToast({
        type: "error",
        title: "Failed to create workspace",
        description: err.response?.data?.detail || "Permission denied or invalid data.",
      });
    },
  });

  const workspaces: Workspace[] = wsData?.results || wsData || [];

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">{org?.name || "Organization"}</h1>
          <p className="text-sm text-slate-600">{org?.description || "Organization overview"}</p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Link to={`/organizations/${orgId}/members`} className="btn-secondary">
            <Users className="h-4 w-4" /> Members
          </Link>
          <Link to={`/organizations/${orgId}/settings`} className="btn-secondary">
            <Settings className="h-4 w-4" /> Settings
          </Link>
          <button onClick={() => setWsOpen(true)} className="btn-primary">
            <Plus className="h-4 w-4" /> New Workspace
          </button>
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {workspaces.map((ws) => (
          <Link
            key={ws.id}
            to={`/workspaces/${ws.id}`}
            className="card p-5 transition-shadow hover:shadow-md"
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <FolderKanban className="h-5 w-5 text-brand-600" />
                <h2 className="text-base font-semibold text-slate-900">{ws.name}</h2>
              </div>
              <span className="rounded bg-slate-100 px-2 py-0.5 text-xs capitalize text-slate-600">
                {ws.visibility}
              </span>
            </div>
            <p className="mt-2 text-sm text-slate-600 line-clamp-2">
              {ws.description || "No description."}
            </p>
            <p className="mt-4 text-xs text-slate-500">{ws.member_count} members</p>
          </Link>
        ))}
      </div>

      <Modal open={wsOpen} onClose={() => setWsOpen(false)} title="Create Workspace">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            createWs.mutate();
          }}
          className="space-y-4"
        >
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Workspace Name</label>
            <input
              required
              className="input-field"
              value={wsName}
              onChange={(e) => setWsName(e.target.value)}
              placeholder="Engineering"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Visibility</label>
            <select
              className="input-field"
              value={wsVisibility}
              onChange={(e) => setWsVisibility(e.target.value as any)}
            >
              <option value="private">Private (Members Only)</option>
              <option value="organization">Organization-Wide</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Description</label>
            <textarea
              rows={3}
              className="input-field"
              value={wsDesc}
              onChange={(e) => setWsDesc(e.target.value)}
            />
          </div>
          <div className="flex justify-end gap-2">
            <button type="button" className="btn-secondary" onClick={() => setWsOpen(false)}>
              Cancel
            </button>
            <button type="submit" className="btn-primary" disabled={createWs.isPending}>
              {createWs.isPending ? "Creating..." : "Create Workspace"}
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
