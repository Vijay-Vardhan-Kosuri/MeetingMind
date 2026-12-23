import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { meetingApi, speakerApi } from "@/services/api";
import { useToastStore } from "@/store/toastStore";
import type { Meeting, Speaker } from "@/types";

export function SpeakerManagementPage() {
  const { meetingId } = useParams<{ meetingId: string }>();
  const addToast = useToastStore((s) => s.addToast);
  const queryClient = useQueryClient();
  const [nameEdits, setNameEdits] = useState<Record<string, string>>({});

  const { data: speakersData, isLoading } = useQuery({
    queryKey: ["meeting-speakers", meetingId],
    queryFn: async () => (await speakerApi.list({ meeting: meetingId })).data,
    enabled: !!meetingId,
  });

  const { data: meeting } = useQuery<Meeting>({
    queryKey: ["meeting", meetingId],
    queryFn: async () => (await meetingApi.get(meetingId!)).data,
    enabled: !!meetingId,
  });

  const assignMutation = useMutation({
    mutationFn: ({ speakerId, payload }: { speakerId: string; payload: any }) =>
      speakerApi.assignParticipant(speakerId, payload),
    onSuccess: () => {
      addToast({ type: "success", title: "Speaker updated" });
      queryClient.invalidateQueries({ queryKey: ["meeting-speakers", meetingId] });
    },
    onError: (err: any) => {
      addToast({
        type: "error",
        title: "Failed to update speaker",
        description: err.response?.data?.detail || "Permission denied.",
      });
    },
  });

  const speakers: Speaker[] = speakersData?.results || [];
  const totalSec = speakers.reduce((acc, s) => acc + s.total_speaking_seconds, 0) || 1;

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div>
        <Link to={`/meetings/${meetingId}`} className="text-xs font-medium text-brand-600 hover:underline">
          Back to Meeting
        </Link>
        <h1 className="mt-1 text-2xl font-bold text-slate-900">Speaker Identification & Diarization</h1>
        <p className="text-sm text-slate-600">
          Rename detected speakers or map them to meeting participants.
        </p>
      </div>

      {isLoading ? (
        <p className="text-sm text-slate-500">Loading speakers...</p>
      ) : speakers.length === 0 ? (
        <div className="card p-6">
          <p className="text-sm text-slate-600">No speakers detected yet.</p>
        </div>
      ) : (
        <div className="space-y-4">
          {speakers.map((spk) => {
            const pct = Math.round((spk.total_speaking_seconds / totalSec) * 100);
            return (
              <div key={spk.id} className="card p-5 space-y-3">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                  <div className="flex items-center gap-3">
                    <span
                      className="h-3.5 w-3.5 rounded-full shrink-0"
                      style={{ backgroundColor: spk.color }}
                    />
                    <div>
                      <p className="text-sm font-semibold text-slate-900">
                        {spk.display_name}{" "}
                        <span className="text-xs font-normal text-slate-500">
                          ({spk.speaker_label})
                        </span>
                      </p>
                      <p className="text-xs text-slate-500">
                        {spk.total_speaking_seconds.toFixed(1)}s ({pct}%) · {spk.segment_count} segments
                      </p>
                    </div>
                  </div>

                  <div className="flex flex-wrap items-center gap-2">
                    <input
                      className="input-field w-44 py-1 text-xs"
                      placeholder="Rename speaker..."
                      value={nameEdits[spk.id] ?? spk.display_name}
                      onChange={(e) =>
                        setNameEdits((prev) => ({ ...prev, [spk.id]: e.target.value }))
                      }
                    />
                    <button
                      onClick={() =>
                        assignMutation.mutate({
                          speakerId: spk.id,
                          payload: { display_name: nameEdits[spk.id] ?? spk.display_name },
                        })
                      }
                      className="btn-secondary py-1 px-3 text-xs"
                    >
                      Save Name
                    </button>
                    {meeting && (
                      <select
                        className="input-field w-48 py-1 text-xs"
                        value={spk.participant || ""}
                        onChange={(e) => {
                          if (e.target.value) {
                            assignMutation.mutate({
                              speakerId: spk.id,
                              payload: { participant_id: e.target.value },
                            });
                          }
                        }}
                      >
                        <option value="">Map to participant...</option>
                        {meeting.participants.map((p) => (
                          <option key={p.id} value={p.id}>
                            {p.display_name || p.email}
                          </option>
                        ))}
                      </select>
                    )}
                  </div>
                </div>
                <div className="h-2 w-full rounded-full bg-slate-100 overflow-hidden">
                  <div
                    className="h-full rounded-full"
                    style={{ width: `${pct}%`, backgroundColor: spk.color }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
