import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { workspaceApi } from "@/services/api";
import { useToastStore } from "@/store/toastStore";

export function WorkspaceSettingsPage() {
  const { workspaceId } = useParams<{ workspaceId: string }>();
  const addToast = useToastStore((s) => s.addToast);
  const queryClient = useQueryClient();

  const { data: ws } = useQuery({
    queryKey: ["workspace", workspaceId],
    queryFn: async () => (await workspaceApi.get(workspaceId!)).data,
    enabled: !!workspaceId,
  });

  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [visibility, setVisibility] = useState<"private" | "organization">("private");

  useEffect(() => {
    if (ws) {
      setName(ws.name || "");
      setDescription(ws.description || "");
      setVisibility(ws.visibility || "private");
    }
  }, [ws]);

  const updateMutation = useMutation({
    mutationFn: () => workspaceApi.update(workspaceId!, { name, description, visibility }),
    onSuccess: () => {
      addToast({ type: "success", title: "Workspace settings updated" });
      queryClient.invalidateQueries({ queryKey: ["workspace", workspaceId] });
    },
  });

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div>
        <Link to={`/workspaces/${workspaceId}`} className="text-xs font-medium text-brand-600 hover:underline">
          Back to Workspace
        </Link>
        <h1 className="mt-1 text-2xl font-bold text-slate-900">Workspace Settings</h1>
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          updateMutation.mutate();
        }}
        className="card p-6 space-y-4"
      >
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Workspace Name</label>
          <input className="input-field" value={name} onChange={(e) => setName(e.target.value)} />
        </div>
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Visibility</label>
          <select
            className="input-field"
            value={visibility}
            onChange={(e) => setVisibility(e.target.value as any)}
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
            value={description}
            onChange={(e) => setDescription(e.target.value)}
          />
        </div>
        <button type="submit" className="btn-primary" disabled={updateMutation.isPending}>
          Save Settings
        </button>
      </form>
    </div>
  );
}
