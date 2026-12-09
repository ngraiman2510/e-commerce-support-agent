import type { ChatResponse, EscalationRecord } from "../types/chat";
const BASE = (
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1"
).replace(/\/$/, "");

async function request<T>(
  path: string,
  sessionId: string,
  options: RequestInit = {},
): Promise<T> {
  const headers = new Headers(options.headers);
  headers.set("Content-Type", "application/json");
  headers.set("X-Session-ID", sessionId);
  const response = await fetch(`${BASE}${path}`, { ...options, headers });
  const data = await response.json().catch(() => null);
  if (!response.ok)
    throw new Error(
      typeof data?.detail === "string"
        ? data.detail
        : `Request failed (${response.status})`,
    );
  if (data === null) throw new Error("Invalid server response.");
  return data as T;
}

export const sendChatMessage = (message: string, sessionId: string) =>
  request<ChatResponse>("/chat", sessionId, {
    method: "POST",
    body: JSON.stringify({ message }),
  });

export const getEscalation = (id: string, sessionId: string) =>
  request<EscalationRecord>(
    `/escalations/${encodeURIComponent(id)}`,
    sessionId,
  );

export const approveEscalation = (id: string, sessionId: string) =>
  request<EscalationRecord>(
    `/escalations/${encodeURIComponent(id)}/approve`,
    sessionId,
    { method: "POST" },
  );

export const cancelEscalation = (id: string, sessionId: string) =>
  request<EscalationRecord>(
    `/escalations/${encodeURIComponent(id)}/cancel`,
    sessionId,
    { method: "POST" },
  );
