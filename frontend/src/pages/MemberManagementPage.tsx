import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Trash2, UserPlus } from "lucide-react";
import { orgApi } from "@/services/api";
import { useToastStore } from "@/store/toastStore";
import type { OrganizationMembership } from "@/types";

export function MemberManagementPage() {
  const { orgId } = useParams<{ orgId: string }>();
  const addToast = useToastStore((s) => s.addToast);
  const queryClient = useQueryClient();
  const [email, setEmail] = useState("");
  const [roleSlug, setRoleSlug] = useState("member");

  const { data: members = [] } = useQuery<OrganizationMembership[]>({
    queryKey: ["org-members", orgId],
    queryFn: async () => (await orgApi.members(orgId!)).data,
    enabled: !!orgId,
  });

  const inviteMutation = useMutation({
    mutationFn: () => orgApi.invite(orgId!, { email, role_slug: roleSlug }),
    onSuccess: () => {
      addToast({ type: "success", title: "Invitation sent" });
      setEmail("");
      queryClient.invalidateQueries({ queryKey: ["org-invitations", orgId] });
    },
    onError: (err: any) => {
      addToast({
        type: "error",
        title: "Failed to invite",
        description: err.response?.data?.detail || "Permission denied.",
      });
    },
  });

  const updateRoleMutation = useMutation({
    mutationFn: ({ userId, role }: { userId: string; role: string }) =>
      orgApi.updateMemberRole(orgId!, userId, role),
    onSuccess: () => {
      addToast({ type: "success", title: "Member role updated" });
      queryClient.invalidateQueries({ queryKey: ["org-members", orgId] });
    },
  });

  const removeMutation = useMutation({
    mutationFn: (userId: string) => orgApi.removeMember(orgId!, userId),
    onSuccess: () => {
      addToast({ type: "info", title: "Member removed" });
      queryClient.invalidateQueries({ queryKey: ["org-members", orgId] });
    },
  });

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div>
        <Link to={`/organizations/${orgId}`} className="text-xs font-medium text-brand-600 hover:underline">
          Back to Organization
        </Link>
        <h1 className="mt-1 text-2xl font-bold text-slate-900">Member Directory & Invitations</h1>
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          inviteMutation.mutate();
        }}
        className="card p-4 flex flex-col sm:flex-row gap-3"
      >
        <input
          type="email"
          required
          className="input-field flex-1"
          placeholder="colleague@company.com"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />
        <select
          className="input-field sm:w-48"
          value={roleSlug}
          onChange={(e) => setRoleSlug(e.target.value)}
        >
          <option value="organization_admin">Organization Admin</option>
          <option value="workspace_admin">Workspace Admin</option>
          <option value="meeting_manager">Meeting Manager</option>
          <option value="team_lead">Team Lead</option>
          <option value="member">Member</option>
          <option value="viewer">Viewer</option>
          <option value="auditor">Auditor</option>
        </select>
        <button type="submit" className="btn-primary shrink-0" disabled={inviteMutation.isPending}>
          <UserPlus className="h-4 w-4" /> Invite Member
        </button>
      </form>

      <div className="card overflow-hidden">
        <table className="min-w-full divide-y divide-slate-200 text-sm">
          <thead className="bg-slate-50 text-left text-xs font-semibold uppercase tracking-wider text-slate-500">
            <tr>
              <th className="px-4 py-3">Member</th>
              <th className="px-4 py-3">Email</th>
              <th className="px-4 py-3">Role</th>
              <th className="px-4 py-3 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 bg-white">
            {members.map((m) => (
              <tr key={m.id}>
                <td className="px-4 py-3 font-medium text-slate-900">
                  {m.user_details.full_name}
                </td>
                <td className="px-4 py-3 text-slate-600">{m.user_details.email}</td>
                <td className="px-4 py-3">
                  <select
                    className="input-field py-1 text-xs w-44"
                    value={m.role_slug}
                    onChange={(e) =>
                      updateRoleMutation.mutate({ userId: m.user, role: e.target.value })
                    }
                  >
                    <option value="organization_admin">Organization Admin</option>
                    <option value="workspace_admin">Workspace Admin</option>
                    <option value="meeting_manager">Meeting Manager</option>
                    <option value="team_lead">Team Lead</option>
                    <option value="member">Member</option>
                    <option value="viewer">Viewer</option>
                    <option value="auditor">Auditor</option>
                  </select>
                </td>
                <td className="px-4 py-3 text-right">
                  <button
                    onClick={() => removeMutation.mutate(m.user)}
                    className="text-red-600 hover:text-red-800"
                    title="Remove member"
                  >
                    <Trash2 className="h-4 w-4 inline" />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
