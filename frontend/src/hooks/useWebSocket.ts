import { useEffect, useRef, useState } from "react";
import { useAuthStore } from "@/store/authStore";

interface UseWebSocketOptions {
  path: string;
  enabled?: boolean;
  onMessage?: (data: any) => void;
}

export function useWebSocket({ path, enabled = true, onMessage }: UseWebSocketOptions) {
  const accessToken = useAuthStore((s) => s.accessToken);
  const [connected, setConnected] = useState(false);
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    if (!enabled || !accessToken || !path) return;
    const base =
      import.meta.env.VITE_WS_BASE_URL ||
      `${window.location.protocol === "https:" ? "wss:" : "ws:"}//${window.location.host}/ws`;
    const url = `${base}${path}?token=${encodeURIComponent(accessToken)}`;
    const ws = new WebSocket(url);
    wsRef.current = ws;

    ws.onopen = () => setConnected(true);
    ws.onclose = () => setConnected(false);
    ws.onmessage = (event) => {
      try {
        const parsed = JSON.parse(event.data);
        onMessage?.(parsed);
      } catch {
        // ignore malformed frames
      }
    };

    return () => {
      ws.close();
      wsRef.current = null;
    };
  }, [path, enabled, accessToken, onMessage]);

  return { connected };
}
