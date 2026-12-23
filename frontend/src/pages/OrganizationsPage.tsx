import { useState } from "react";
import { Link } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Building2, Plus } from "lucide-react";
import { orgApi } from "@/services/api";
import { useAuthStore } from "@/store/authStore";
import { useToastStore } from "@/store/toastStore";
import { Modal } from "@/components/ui/Modal";
import { EmptyState } from "@/components/ui/EmptyState";
import type { Organization } from "@/types";

export function OrganizationsPage() {
  const [open, setOpen] = useState(false);
  const [name, setName] = useState("");
  const [industry, setIndustry] = useState("");
  const [description, setDescription] = useState("");
  const setActiveOrg = useAuthStore((s) => s.setActiveOrg);
  const addToast = useToastStore((s) => s.addToast);
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["organizations"],
    queryFn: async () => (await orgApi.list()).data,
  });

  const createMutation = useMutation({
    mutationFn: () => orgApi.create({ name, industry, description }),
    onSuccess: (res) => {
      addToast({ type: "success", title: "Organization created" });
      setActiveOrg(res.data.id);
      queryClient.invalidateQueries({ queryKey: ["organizations"] });
      setOpen(false);
      setName("");
      setIndustry("");
      setDescription("");
    },
    onError: (err: any) => {
      addToast({
        type: "error",
        title: "Failed to create organization",
        description: err.response?.data?.detail || "Check your inputs.",
      });
    },
  });

  const orgs: Organization[] = data?.results || data || [];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Organizations</h1>
          <p className="text-sm text-slate-600">
            Manage your organizations, workspaces, and member permissions.
          </p>
        </div>
        <button onClick={() => setOpen(true)} className="btn-primary">
          <Plus className="h-4 w-4" /> New Organization
        </button>
      </div>

      {isLoading ? (
        <p className="text-sm text-slate-500">Loading organizations...</p>
      ) : orgs.length === 0 ? (
        <EmptyState
          icon={<Building2 className="h-10 w-10" />}
          title="No organizations yet"
          description="Create your first organization to start adding workspaces and meetings."
          action={
            <button onClick={() => setOpen(true)} className="btn-primary">
              Create Organization
            </button>
          }
        />
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {orgs.map((org) => (
            <Link
              key={org.id}
              to={`/organizations/${org.id}`}
              onClick={() => setActiveOrg(org.id)}
              className="card p-5 transition-shadow hover:shadow-md"
            >
              <div className="flex items-start justify-between">
                <h2 className="text-base font-semibold text-slate-900">{org.name}</h2>
                <span className="rounded-md bg-slate-100 px-2 py-0.5 text-xs text-slate-600">
                  {org.industry || "General"}
                </span>
              </div>
              <p className="mt-2 line-clamp-2 text-sm text-slate-600">
                {org.description || "No description provided."}
              </p>
              <div className="mt-4 flex gap-4 text-xs text-slate-500">
                <span>{org.member_count} members</span>
                <span>{org.workspace_count} workspaces</span>
              </div>
            </Link>
          ))}
        </div>
      )}

      <Modal open={open} onClose={() => setOpen(false)} title="Create Organization">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            createMutation.mutate();
          }}
          className="space-y-4"
        >
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              Organization Name
            </label>
            <input
              required
              className="input-field"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="Acme Corp"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Industry</label>
            <input
              className="input-field"
              value={industry}
              onChange={(e) => setIndustry(e.target.value)}
              placeholder="Software & Technology"
            />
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
          <div className="flex justify-end gap-2">
            <button type="button" className="btn-secondary" onClick={() => setOpen(false)}>
              Cancel
            </button>
            <button type="submit" className="btn-primary" disabled={createMutation.isPending}>
              {createMutation.isPending ? "Creating..." : "Create"}
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
