<script setup lang="ts">
import { useChat } from "../composables/useChat";
import { useChatStore } from "../stores/chatStore";
import MessageBubble from "./MessageBubble.vue";
import MessageInput from "./MessageInput.vue";
import TypingIndicator from "./TypingIndicator.vue";
import WorkOrderModal from "./WorkOrderModal.vue";

const store = useChatStore();
const { send } = useChat();
</script>

<template>
  <div class="chat-window">
    <header class="chat-header">
      <h1>中医诊所智能客服</h1>
      <button class="btn-clear" @click="store.clearSession()">新对话</button>
    </header>

    <div class="chat-messages" ref="msgContainer">
      <MessageBubble
        v-for="msg in store.messages"
        :key="msg.id"
        :message="msg"
      />
      <TypingIndicator v-if="store.isStreaming" />
    </div>

    <MessageInput :disabled="store.isStreaming" @send="send" />

    <WorkOrderModal
      v-if="store.showWorkOrderModal"
      :work-order="store.currentWorkOrder"
      @close="store.acknowledgeWorkOrder()"
    />
  </div>
</template>

<style scoped>
.chat-window {
  display: flex;
  flex-direction: column;
  height: 100vh;
  max-width: 800px;
  margin: 0 auto;
  background: #f5f7fa;
}

.chat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  background: #2d6a4f;
  color: #fff;
  flex-shrink: 0;
}

.chat-header h1 {
  margin: 0;
  font-size: 18px;
}

.btn-clear {
  background: rgba(255, 255, 255, 0.2);
  border: none;
  color: #fff;
  padding: 6px 14px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 13px;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
}
</style>
