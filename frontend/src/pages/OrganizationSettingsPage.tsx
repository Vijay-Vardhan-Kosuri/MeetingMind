import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { orgApi } from "@/services/api";
import { useToastStore } from "@/store/toastStore";

export function OrganizationSettingsPage() {
  const { orgId } = useParams<{ orgId: string }>();
  const addToast = useToastStore((s) => s.addToast);
  const queryClient = useQueryClient();

  const { data: org } = useQuery({
    queryKey: ["organization", orgId],
    queryFn: async () => (await orgApi.get(orgId!)).data,
    enabled: !!orgId,
  });

  const [name, setName] = useState("");
  const [industry, setIndustry] = useState("");
  const [retentionDays, setRetentionDays] = useState(365);
  const [allowTraining, setAllowTraining] = useState(false);

  useEffect(() => {
    if (org) {
      setName(org.name || "");
      setIndustry(org.industry || "");
      setRetentionDays(org.data_retention_days ?? 365);
      setAllowTraining(!!org.allow_ai_training);
    }
  }, [org]);

  const updateMutation = useMutation({
    mutationFn: () =>
      orgApi.update(orgId!, {
        name,
        industry,
        data_retention_days: Number(retentionDays),
        allow_ai_training: allowTraining,
      }),
    onSuccess: () => {
      addToast({ type: "success", title: "Organization settings updated" });
      queryClient.invalidateQueries({ queryKey: ["organization", orgId] });
    },
  });

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div>
        <Link to={`/organizations/${orgId}`} className="text-xs font-medium text-brand-600 hover:underline">
          Back to Organization
        </Link>
        <h1 className="mt-1 text-2xl font-bold text-slate-900">Organization Settings</h1>
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          updateMutation.mutate();
        }}
        className="card p-6 space-y-4"
      >
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Organization Name</label>
          <input className="input-field" value={name} onChange={(e) => setName(e.target.value)} />
        </div>
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Industry</label>
          <input className="input-field" value={industry} onChange={(e) => setIndustry(e.target.value)} />
        </div>
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">
            Data Retention Period (Days)
          </label>
          <input
            type="number"
            min={30}
            className="input-field"
            value={retentionDays}
            onChange={(e) => setRetentionDays(Number(e.target.value))}
          />
        </div>
        <label className="flex items-center gap-2 text-sm text-slate-700">
          <input
            type="checkbox"
            checked={allowTraining}
            onChange={(e) => setAllowTraining(e.target.checked)}
            className="rounded border-slate-300"
          />
          Allow AI providers to use recordings for model training (disabled by default for privacy)
        </label>
        <button type="submit" className="btn-primary" disabled={updateMutation.isPending}>
          Save Settings
        </button>
      </form>
    </div>
  );
}
