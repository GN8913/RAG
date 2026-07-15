import { ref } from "vue";
import { sendMessage, sendMessageStream, submitFeedback } from "../api";
import { useChatStore } from "../stores/chatStore";
import type { Message, SourceDoc, WorkOrderInfo } from "../types";

export function useChat() {
  const store = useChatStore();
  const loading = ref(false);
  const error = ref<string | null>(null);

  function userMessageId() {
    return `msg_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`;
  }

  async function send(text: string) {
    if (!text.trim() || loading.value) return;

    error.value = null;
    const userMsg: Message = {
      id: userMessageId(),
      role: "user",
      content: text,
      timestamp: new Date().toISOString(),
    };
    store.addMessage(userMsg);

    loading.value = true;
    store.isStreaming = true;

    const aiMsgId = userMessageId();
    let aiContent = "";

    const aiMsg: Message = {
      id: aiMsgId,
      role: "ai",
      content: "",
      timestamp: new Date().toISOString(),
    };
    store.addMessage(aiMsg);

    try {
      await sendMessageStream(
        text,
        store.patientId,
        (token: string) => {
          aiContent += token;
          store.updateLastAIContent(aiContent);
        },
        (sources: unknown) => {
          store.setLastAISources(sources as SourceDoc[]);
        },
        (workOrder: unknown) => {
          store.setLastAIWorkOrder(workOrder as WorkOrderInfo);
        },
        (_meta: unknown) => {
          // done
        },
        (err: string) => {
          error.value = err;
          store.updateLastAIContent("抱歉，出了点问题，请重试。");
        },
      );
      store.updateLastAIContent(aiContent || "抱歉，未收到回复。");
    } catch (e: any) {
      error.value = e?.message || "Network error";
      // fallback to non-streaming
      try {
        const res = await sendMessage(text, store.patientId);
        store.updateLastAIContent(res.answer);
        store.setLastAISources(res.sources);
        if (res.work_order) {
          store.setLastAIWorkOrder(res.work_order);
        }
      } catch {
        store.updateLastAIContent("抱歉，服务暂时不可用，已为您转接人工客服。");
      }
    } finally {
      loading.value = false;
      store.isStreaming = false;
    }
  }

  async function sendFeedback(msgId: string, rating: "up" | "down") {
    const msg = store.messages.find((m) => m.id === msgId);
    const question = store.messages
      .filter((m) => m.role === "user")
      .slice(-1)[0]?.content || "";
    const answer = msg?.content || "";
    try {
      await submitFeedback(msgId, rating, question, answer);
    } catch {
      // silently fail for feedback
    }
  }

  return { send, sendFeedback, loading, error };
}
