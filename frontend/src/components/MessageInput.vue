<script setup lang="ts">
import { ref } from "vue";

defineProps<{ disabled: boolean }>();
const emit = defineEmits<{ send: [text: string] }>();

const text = ref("");

function handleSend() {
  if (!text.value.trim()) return;
  emit("send", text.value.trim());
  text.value = "";
}

function handleKeydown(e: KeyboardEvent) {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    handleSend();
  }
}
</script>

<template>
  <div class="message-input">
    <textarea
      v-model="text"
      :disabled="disabled"
      placeholder="输入您的问题，按 Enter 发送..."
      rows="2"
      @keydown="handleKeydown"
    ></textarea>
    <button :disabled="disabled || !text.trim()" @click="handleSend">
      发送
    </button>
  </div>
</template>

<style scoped>
.message-input {
  display: flex;
  align-items: flex-end;
  gap: 10px;
  padding: 12px 16px;
  background: #fff;
  border-top: 1px solid #eee;
  flex-shrink: 0;
}

.message-input textarea {
  flex: 1;
  border: 1px solid #ddd;
  border-radius: 8px;
  padding: 10px 12px;
  resize: none;
  font-size: 14px;
  font-family: inherit;
  outline: none;
}

.message-input textarea:focus {
  border-color: #2d6a4f;
}

.message-input button {
  background: #2d6a4f;
  color: #fff;
  border: none;
  padding: 10px 22px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  white-space: nowrap;
}

.message-input button:disabled {
  background: #ccc;
  cursor: not-allowed;
}
</style>
