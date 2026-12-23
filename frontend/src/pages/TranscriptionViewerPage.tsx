import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Download, Edit3, Save } from "lucide-react";
import { transcriptionApi } from "@/services/api";
import { useToastStore } from "@/store/toastStore";
import type { TranscriptSegment, Transcription } from "@/types";

export function TranscriptionViewerPage() {
  const { meetingId } = useParams<{ meetingId: string }>();
  const addToast = useToastStore((s) => s.addToast);
  const queryClient = useQueryClient();

  const [editing, setEditing] = useState(false);
  const [editedSegments, setEditedSegments] = useState<TranscriptSegment[]>([]);
  const [editNote, setEditNote] = useState("");
  const [speakerFilter, setSpeakerFilter] = useState("");

  const { data, isLoading } = useQuery({
    queryKey: ["meeting-transcript", meetingId],
    queryFn: async () => (await transcriptionApi.list({ meeting: meetingId })).data,
    enabled: !!meetingId,
  });

  const transcripts: Transcription[] = data?.results || [];
  const current = transcripts.find((t) => t.is_current) || transcripts[0];

  const saveMutation = useMutation({
    mutationFn: () =>
      transcriptionApi.edit(current!.id, {
        segments: editedSegments,
        edit_note: editNote,
      }),
    onSuccess: () => {
      addToast({ type: "success", title: "Saved new transcript version" });
      setEditing(false);
      setEditNote("");
      queryClient.invalidateQueries({ queryKey: ["meeting-transcript", meetingId] });
    },
    onError: (err: any) => {
      addToast({
        type: "error",
        title: "Failed to save transcript",
        description: err.response?.data?.detail || "Permission denied.",
      });
    },
  });

  const startEditing = () => {
    if (!current) return;
    setEditedSegments(current.segments.map((s) => ({ ...s })));
    setEditing(true);
  };

  const speakers = Array.from(
    new Set((current?.segments || []).map((s) => s.speaker_display_name))
  );

  const visibleSegments = (current?.segments || []).filter(
    (s) => !speakerFilter || s.speaker_display_name === speakerFilter
  );

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <Link to={`/meetings/${meetingId}`} className="text-xs font-medium text-brand-600 hover:underline">
            Back to Meeting
          </Link>
          <h1 className="mt-1 text-2xl font-bold text-slate-900">
            Transcript {current ? `(v${current.version})` : ""}
          </h1>
          {current && (
            <p className="text-xs text-slate-500">
              Language: {current.language} · Provider: {current.provider} · {current.word_count} words
            </p>
          )}
        </div>

        {current && (
          <div className="flex flex-wrap gap-2">
            <a
              href={transcriptionApi.exportUrl(current.id, "txt")}
              className="btn-secondary text-xs"
            >
              <Download className="h-3.5 w-3.5" /> Export TXT
            </a>
            {!editing ? (
              <button onClick={startEditing} className="btn-primary text-xs">
                <Edit3 className="h-3.5 w-3.5" /> Edit Transcript
              </button>
            ) : (
              <button
                onClick={() => saveMutation.mutate()}
                disabled={saveMutation.isPending}
                className="btn-primary text-xs"
              >
                <Save className="h-3.5 w-3.5" /> Save New Version
              </button>
            )}
          </div>
        )}
      </div>

      {isLoading ? (
        <p className="text-sm text-slate-500">Loading transcript...</p>
      ) : !current ? (
        <div className="card p-6">
          <p className="text-sm text-slate-600">
            No transcription available yet. Upload a recording and run the AI pipeline.
          </p>
        </div>
      ) : (
        <div className="card p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-3">
            <div className="flex items-center gap-2">
              <label className="text-xs font-medium text-slate-600">Filter Speaker:</label>
              <select
                className="input-field py-1 text-xs w-44"
                value={speakerFilter}
                onChange={(e) => setSpeakerFilter(e.target.value)}
              >
                <option value="">All Speakers</option>
                {speakers.map((sp) => (
                  <option key={sp} value={sp}>
                    {sp}
                  </option>
                ))}
              </select>
            </div>
            <span className="text-xs text-slate-500">
              {transcripts.length} version(s) stored
            </span>
          </div>

          {editing && (
            <div className="rounded-lg bg-slate-50 p-3">
              <label className="block text-xs font-medium text-slate-700 mb-1">
                Edit Note (preserved in version history)
              </label>
              <input
                className="input-field"
                value={editNote}
                onChange={(e) => setEditNote(e.target.value)}
                placeholder="Corrected speaker terms and punctuation"
              />
            </div>
          )}

          <div className="space-y-3">
            {(editing ? editedSegments : visibleSegments).map((seg, idx) => (
              <div key={seg.id} className="flex gap-3 rounded-lg border border-slate-100 p-3">
                <span className="shrink-0 font-mono text-xs text-slate-400 pt-1">
                  {seg.start_time.toFixed(1)}s
                </span>
                <div className="flex-1 space-y-1">
                  <p className="text-xs font-semibold text-brand-700">
                    {seg.speaker_display_name}
                  </p>
                  {editing ? (
                    <textarea
                      rows={2}
                      className="input-field text-sm"
                      value={seg.text}
                      onChange={(e) => {
                        const next = [...editedSegments];
                        next[idx] = { ...next[idx], text: e.target.value, is_edited: true };
                        setEditedSegments(next);
                      }}
                    />
                  ) : (
                    <p className="text-sm text-slate-800 leading-relaxed">{seg.text}</p>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
