import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Play, Sparkles, Upload } from "lucide-react";
import { recordingApi } from "@/services/api";
import { useToastStore } from "@/store/toastStore";
import { StatusBadge } from "@/components/ui/StatusBadge";
import type { MeetingRecording } from "@/types";

export function RecordingUploadPage() {
  const { meetingId } = useParams<{ meetingId: string }>();
  const addToast = useToastStore((s) => s.addToast);
  const queryClient = useQueryClient();
  const [file, setFile] = useState<File | null>(null);
  const [progress, setProgress] = useState(0);
  const [language, setLanguage] = useState("auto");

  const { data: recordingsData } = useQuery({
    queryKey: ["meeting-recordings", meetingId],
    queryFn: async () => (await recordingApi.list({ meeting: meetingId })).data,
    enabled: !!meetingId,
  });

  const uploadMutation = useMutation({
    mutationFn: async () => {
      if (!file || !meetingId) throw new Error("Select an audio file first.");
      const fd = new FormData();
      fd.append("meeting", meetingId);
      fd.append("file", file);
      return recordingApi.upload(fd, setProgress);
    },
    onSuccess: () => {
      addToast({ type: "success", title: "Recording uploaded successfully" });
      setFile(null);
      setProgress(0);
      queryClient.invalidateQueries({ queryKey: ["meeting-recordings", meetingId] });
      queryClient.invalidateQueries({ queryKey: ["meeting", meetingId] });
    },
    onError: (err: any) => {
      setProgress(0);
      addToast({
        type: "error",
        title: "Upload failed",
        description: err.response?.data?.detail || "Unsupported format or permission denied.",
      });
    },
  });

  const processMutation = useMutation({
    mutationFn: (recordingId: string) => recordingApi.process(recordingId, language),
    onSuccess: () => {
      addToast({
        type: "success",
        title: "AI pipeline queued",
        description: "Transcription, diarization, summary, and action item extraction started.",
      });
      queryClient.invalidateQueries({ queryKey: ["meeting", meetingId] });
    },
    onError: (err: any) => {
      addToast({
        type: "error",
        title: "Could not start AI pipeline",
        description: err.response?.data?.detail || "Check AI provider configuration.",
      });
    },
  });

  const recordings: MeetingRecording[] = recordingsData?.results || [];

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <Link to={`/meetings/${meetingId}`} className="text-xs font-medium text-brand-600 hover:underline">
            Back to Meeting
          </Link>
          <h1 className="mt-1 text-2xl font-bold text-slate-900">Recording Upload & Processing</h1>
          <p className="text-sm text-slate-600">
            Supported formats: MP3, WAV, M4A, AAC, FLAC, OGG (up to 500 MB).
          </p>
        </div>
      </div>

      <div className="card p-6 space-y-4">
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-2">
            Select Audio File
          </label>
          <input
            type="file"
            accept=".mp3,.wav,.m4a,.aac,.flac,.ogg,audio/*"
            onChange={(e) => setFile(e.target.files?.[0] || null)}
            className="block w-full text-sm text-slate-600 file:mr-4 file:rounded-lg file:border-0 file:bg-brand-50 file:px-4 file:py-2 file:text-sm file:font-medium file:text-brand-700 hover:file:bg-brand-100"
          />
        </div>

        {progress > 0 && (
          <div className="space-y-1">
            <div className="flex justify-between text-xs text-slate-600">
              <span>Uploading...</span>
              <span>{progress}%</span>
            </div>
            <div className="h-2 w-full rounded-full bg-slate-100 overflow-hidden">
              <div
                className="h-full bg-brand-600 transition-all"
                style={{ width: `${progress}%` }}
              />
            </div>
          </div>
        )}

        <div className="flex justify-end">
          <button
            type="button"
            onClick={() => uploadMutation.mutate()}
            disabled={!file || uploadMutation.isPending}
            className="btn-primary"
          >
            <Upload className="h-4 w-4" />
            {uploadMutation.isPending ? "Uploading..." : "Upload Recording"}
          </button>
        </div>
      </div>

      <div className="card p-6 space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <h2 className="text-base font-semibold text-slate-900">Uploaded Recordings</h2>
          <div className="flex items-center gap-2">
            <label className="text-xs text-slate-600">Language:</label>
            <select
              className="input-field py-1 text-xs w-32"
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
            >
              <option value="auto">Auto Detect</option>
              <option value="en">English</option>
              <option value="es">Spanish</option>
              <option value="fr">French</option>
              <option value="de">German</option>
              <option value="hi">Hindi</option>
            </select>
          </div>
        </div>

        {recordings.length === 0 ? (
          <p className="text-sm text-slate-500">No recordings uploaded for this meeting yet.</p>
        ) : (
          <div className="divide-y divide-slate-100">
            {recordings.map((rec) => (
              <div key={rec.id} className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 py-3">
                <div>
                  <p className="text-sm font-medium text-slate-900">{rec.file_name}</p>
                  <p className="text-xs text-slate-500">
                    {(rec.file_size / (1024 * 1024)).toFixed(2)} MB · {rec.audio_format.toUpperCase()} ·{" "}
                    {rec.duration_seconds}s
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <StatusBadge status={rec.upload_status} />
                  <Link to={`/meetings/${meetingId}/player`} className="btn-secondary px-3 py-1.5 text-xs">
                    <Play className="h-3.5 w-3.5" /> Play
                  </Link>
                  <button
                    onClick={() => processMutation.mutate(rec.id)}
                    disabled={processMutation.isPending}
                    className="btn-primary px-3 py-1.5 text-xs"
                  >
                    <Sparkles className="h-3.5 w-3.5" /> Run AI Pipeline
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
