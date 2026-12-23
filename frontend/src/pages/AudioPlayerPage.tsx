import { useRef, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { recordingApi, transcriptionApi } from "@/services/api";
import { useAuthStore } from "@/store/authStore";
import type { MeetingRecording, Transcription } from "@/types";

export function AudioPlayerPage() {
  const { meetingId } = useParams<{ meetingId: string }>();
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const accessToken = useAuthStore((s) => s.accessToken);
  const [playbackRate, setPlaybackRate] = useState(1);

  const { data: recordingsData } = useQuery({
    queryKey: ["meeting-recordings", meetingId],
    queryFn: async () => (await recordingApi.list({ meeting: meetingId })).data,
    enabled: !!meetingId,
  });

  const { data: transcriptData } = useQuery({
    queryKey: ["meeting-transcript", meetingId],
    queryFn: async () =>
      (await transcriptionApi.list({ meeting: meetingId, is_current: true })).data,
    enabled: !!meetingId,
  });

  const recordings: MeetingRecording[] = recordingsData?.results || [];
  const currentRec = recordings.find((r) => r.is_current) || recordings[0];
  const transcript: Transcription | undefined = transcriptData?.results?.[0];

  const jumpTo = (sec: number) => {
    if (audioRef.current) {
      audioRef.current.currentTime = sec;
      audioRef.current.play().catch(() => {});
    }
  };

  const changeRate = (rate: number) => {
    setPlaybackRate(rate);
    if (audioRef.current) {
      audioRef.current.playbackRate = rate;
    }
  };

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div>
        <Link to={`/meetings/${meetingId}`} className="text-xs font-medium text-brand-600 hover:underline">
          Back to Meeting
        </Link>
        <h1 className="mt-1 text-2xl font-bold text-slate-900">Audio Player</h1>
      </div>

      {!currentRec ? (
        <div className="card p-6">
          <p className="text-sm text-slate-600">No audio recording uploaded yet.</p>
          <Link to={`/meetings/${meetingId}/upload`} className="btn-primary mt-4 inline-flex">
            Upload Recording
          </Link>
        </div>
      ) : (
        <div className="card p-6 space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-semibold text-slate-900">{currentRec.file_name}</p>
              <p className="text-xs text-slate-500">
                Format: {currentRec.audio_format.toUpperCase()} · Duration: {currentRec.duration_seconds}s
              </p>
            </div>
            <div className="flex items-center gap-1">
              {[0.75, 1, 1.25, 1.5, 2].map((rate) => (
                <button
                  key={rate}
                  onClick={() => changeRate(rate)}
                  className={`rounded px-2 py-1 text-xs font-medium ${
                    playbackRate === rate
                      ? "bg-brand-600 text-white"
                      : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                  }`}
                >
                  {rate}x
                </button>
              ))}
            </div>
          </div>

          <audio
            ref={audioRef}
            controls
            className="w-full"
            src={`${currentRec.download_url}${accessToken ? "" : ""}`}
          />
        </div>
      )}

      {transcript && transcript.segments.length > 0 && (
        <div className="card p-6 space-y-3">
          <h2 className="text-base font-semibold text-slate-900">Synced Transcript Segments</h2>
          <div className="max-h-96 overflow-y-auto divide-y divide-slate-100">
            {transcript.segments.map((seg) => (
              <button
                key={seg.id}
                onClick={() => jumpTo(seg.start_time)}
                className="w-full text-left py-2.5 px-2 hover:bg-slate-50 rounded-lg flex gap-3"
              >
                <span className="shrink-0 font-mono text-xs text-brand-600 pt-0.5">
                  {seg.start_time.toFixed(1)}s
                </span>
                <div>
                  <span className="text-xs font-semibold text-slate-700 mr-2">
                    {seg.speaker_display_name}:
                  </span>
                  <span className="text-sm text-slate-800">{seg.text}</span>
                </div>
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
