import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Copy, RefreshCw, Save } from "lucide-react";
import { summaryApi } from "@/services/api";
import { useToastStore } from "@/store/toastStore";
import type { SummaryVersion } from "@/types";

export function AISummaryViewerPage() {
  const { meetingId } = useParams<{ meetingId: string }>();
  const addToast = useToastStore((s) => s.addToast);
  const queryClient = useQueryClient();

  const [length, setLength] = useState<"short" | "medium" | "detailed">("medium");
  const [editing, setEditing] = useState(false);
  const [execDraft, setExecDraft] = useState("");
  const [detailDraft, setDetailDraft] = useState("");

  const { data, isLoading } = useQuery({
    queryKey: ["meeting-summary", meetingId],
    queryFn: async () => (await summaryApi.list({ meeting: meetingId })).data,
    enabled: !!meetingId,
  });

  const summaries: SummaryVersion[] = data?.results || [];
  const current = summaries.find((s) => s.is_current) || summaries[0];

  const generateMutation = useMutation({
    mutationFn: () => summaryApi.generate(meetingId!, length),
    onSuccess: () => {
      addToast({ type: "success", title: "Summary generated" });
      queryClient.invalidateQueries({ queryKey: ["meeting-summary", meetingId] });
    },
    onError: (err: any) => {
      addToast({
        type: "error",
        title: "Summary generation failed",
        description: err.response?.data?.detail || "Check AI LLM provider settings.",
      });
    },
  });

  const saveMutation = useMutation({
    mutationFn: () =>
      summaryApi.update(current!.id, {
        executive_summary: execDraft,
        detailed_summary: detailDraft,
      }),
    onSuccess: () => {
      addToast({ type: "success", title: "Summary version saved" });
      setEditing(false);
      queryClient.invalidateQueries({ queryKey: ["meeting-summary", meetingId] });
    },
  });

  const handleCopy = () => {
    if (!current) return;
    navigator.clipboard.writeText(
      `Executive Summary:\n${current.executive_summary}\n\nDetailed Summary:\n${current.detailed_summary}`
    );
    addToast({ type: "info", title: "Summary copied to clipboard" });
  };

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <Link to={`/meetings/${meetingId}`} className="text-xs font-medium text-brand-600 hover:underline">
            Back to Meeting
          </Link>
          <h1 className="mt-1 text-2xl font-bold text-slate-900">
            AI Meeting Summary {current ? `(v${current.version})` : ""}
          </h1>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <select
            className="input-field py-1.5 text-xs w-32"
            value={length}
            onChange={(e) => setLength(e.target.value as any)}
          >
            <option value="short">Short</option>
            <option value="medium">Medium</option>
            <option value="detailed">Detailed</option>
          </select>
          <button
            onClick={() => generateMutation.mutate()}
            disabled={generateMutation.isPending}
            className="btn-primary text-xs"
          >
            <RefreshCw className="h-3.5 w-3.5" />
            {generateMutation.isPending ? "Generating..." : current ? "Regenerate" : "Generate"}
          </button>
          {current && (
            <>
              <button onClick={handleCopy} className="btn-secondary text-xs">
                <Copy className="h-3.5 w-3.5" /> Copy
              </button>
              {!editing ? (
                <button
                  onClick={() => {
                    setExecDraft(current.executive_summary);
                    setDetailDraft(current.detailed_summary);
                    setEditing(true);
                  }}
                  className="btn-secondary text-xs"
                >
                  Edit
                </button>
              ) : (
                <button onClick={() => saveMutation.mutate()} className="btn-primary text-xs">
                  <Save className="h-3.5 w-3.5" /> Save Version
                </button>
              )}
            </>
          )}
        </div>
      </div>

      {isLoading ? (
        <p className="text-sm text-slate-500">Loading summary...</p>
      ) : !current ? (
        <div className="card p-6">
          <p className="text-sm text-slate-600">
            No summary generated yet. Ensure a transcription exists and click Generate.
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          <div className="card p-6 space-y-3">
            <h2 className="text-base font-semibold text-slate-900">Executive Summary</h2>
            {editing ? (
              <textarea
                rows={4}
                className="input-field"
                value={execDraft}
                onChange={(e) => setExecDraft(e.target.value)}
              />
            ) : (
              <p className="text-sm text-slate-700 leading-relaxed">{current.executive_summary}</p>
            )}
          </div>

          <div className="card p-6 space-y-3">
            <h2 className="text-base font-semibold text-slate-900">Detailed Summary</h2>
            {editing ? (
              <textarea
                rows={6}
                className="input-field"
                value={detailDraft}
                onChange={(e) => setDetailDraft(e.target.value)}
              />
            ) : (
              <p className="text-sm text-slate-700 whitespace-pre-line leading-relaxed">
                {current.detailed_summary}
              </p>
            )}
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div className="card p-5">
              <h3 className="text-sm font-semibold text-slate-900 mb-2">Key Discussion Points</h3>
              <ul className="list-disc pl-5 space-y-1 text-sm text-slate-700">
                {current.key_points.map((pt, i) => (
                  <li key={i}>{pt}</li>
                ))}
              </ul>
            </div>
            <div className="card p-5">
              <h3 className="text-sm font-semibold text-slate-900 mb-2">Decisions Made</h3>
              {current.decisions.length === 0 ? (
                <p className="text-sm text-slate-500">No explicit decisions recorded.</p>
              ) : (
                <ul className="space-y-2">
                  {current.decisions.map((d) => (
                    <li key={d.id} className="rounded-lg bg-slate-50 p-2.5 text-sm">
                      <p className="font-medium text-slate-900">{d.title}</p>
                      {d.decision_owner && (
                        <p className="text-xs text-slate-500">Owner: {d.decision_owner}</p>
                      )}
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
