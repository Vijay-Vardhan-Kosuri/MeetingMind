interface StatusBadgeProps {
  status: string;
}

const COLOR_MAP: Record<string, string> = {
  scheduled: "bg-slate-100 text-slate-700",
  recording_uploaded: "bg-blue-50 text-blue-700",
  queued: "bg-indigo-50 text-indigo-700",
  processing: "bg-amber-50 text-amber-700",
  transcription_completed: "bg-cyan-50 text-cyan-700",
  analysis_completed: "bg-emerald-50 text-emerald-700",
  completed: "bg-emerald-50 text-emerald-700",
  approved: "bg-emerald-50 text-emerald-700",
  converted: "bg-emerald-50 text-emerald-700",
  pending: "bg-slate-100 text-slate-700",
  pending_review: "bg-amber-50 text-amber-700",
  accepted: "bg-blue-50 text-blue-700",
  in_progress: "bg-indigo-50 text-indigo-700",
  blocked: "bg-red-50 text-red-700",
  failed: "bg-red-50 text-red-700",
  rejected: "bg-red-50 text-red-700",
  cancelled: "bg-slate-100 text-slate-500",
  archived: "bg-slate-100 text-slate-500",
  high: "bg-orange-50 text-orange-700",
  urgent: "bg-red-50 text-red-700",
  medium: "bg-blue-50 text-blue-700",
  low: "bg-slate-100 text-slate-600",
};

export function StatusBadge({ status }: StatusBadgeProps) {
  const cls = COLOR_MAP[status] || "bg-slate-100 text-slate-700";
  const label = status.replace(/_/g, " ");
  return (
    <span
      className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium capitalize ${cls}`}
    >
      {label}
    </span>
  );
}
