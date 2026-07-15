import { defineStore } from "pinia";
import { ref } from "vue";
import type { Message, SourceDoc, WorkOrderInfo } from "../types";

export const useChatStore = defineStore("chat", () => {
  const messages = ref<Message[]>([]);
  const isStreaming = ref(false);
  const sessionId = ref(crypto.randomUUID());
  const patientId = ref<string | null>(null);
  const showWorkOrderModal = ref(false);
  const currentWorkOrder = ref<WorkOrderInfo | null>(null);

  function addMessage(msg: Message) {
    messages.value.push(msg);
  }

  function updateLastAIContent(content: string) {
    const last = messages.value[messages.value.length - 1];
    if (last && last.role === "ai") {
      last.content = content;
    }
  }

  function setLastAISources(sources: SourceDoc[]) {
    const last = messages.value[messages.value.length - 1];
    if (last && last.role === "ai") {
      last.sources = sources;
    }
  }

  function setLastAIWorkOrder(wo: WorkOrderInfo) {
    const last = messages.value[messages.value.length - 1];
    if (last && last.role === "ai") {
      last.workOrder = wo;
    }
    currentWorkOrder.value = wo;
    showWorkOrderModal.value = true;
  }

  function acknowledgeWorkOrder() {
    showWorkOrderModal.value = false;
  }

  function clearSession() {
    messages.value = [];
    sessionId.value = crypto.randomUUID();
  }

  return {
    messages,
    isStreaming,
    sessionId,
    patientId,
    showWorkOrderModal,
    currentWorkOrder,
    addMessage,
    updateLastAIContent,
    setLastAISources,
    setLastAIWorkOrder,
    acknowledgeWorkOrder,
    clearSession,
  };
});
