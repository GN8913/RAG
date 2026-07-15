import axios from "axios";
import type { ChatResponse } from "../types";

const api = axios.create({
  baseURL: "/api/v1",
  timeout: 30000,
  headers: { "Content-Type": "application/json" },
});

export async function sendMessage(
  question: string,
  patientId?: string | null,
  sessionId?: string | null,
): Promise<ChatResponse> {
  const { data } = await api.post<ChatResponse>("/chat", {
    question,
    patient_id: patientId,
    session_id: sessionId,
  });
  return data;
}

export async function sendMessageStream(
  question: string,
  patientId: string | null,
  onToken: (token: string) => void,
  onSources: (sources: unknown) => void,
  onWorkOrder: (workOrder: unknown) => void,
  onDone: (meta: unknown) => void,
  onError: (err: string) => void,
): Promise<void> {
  const response = await fetch("/api/v1/chat/stream", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, patient_id: patientId }),
  });

  if (!response.ok) {
    onError(`HTTP ${response.status}`);
    return;
  }

  const reader = response.body?.getReader();
  if (!reader) {
    onError("No response body");
    return;
  }

  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split("\n\n");
    buffer = lines.pop() || "";

    for (const line of lines) {
      if (!line.startsWith("data: ")) continue;
      try {
        const event = JSON.parse(line.slice(6));
        switch (event.type) {
          case "token":
            onToken(event.data);
            break;
          case "sources":
            onSources(event.data);
            break;
          case "work_order":
            onWorkOrder(event.data);
            break;
          case "done":
            onDone(event.data);
            break;
        }
      } catch {
        // skip malformed events
      }
    }
  }
}

export async function submitFeedback(
  messageId: string,
  rating: "up" | "down",
  question: string,
  answer: string,
): Promise<void> {
  await api.post("/feedback", {
    message_id: messageId,
    rating,
    question,
    answer,
  });
}
