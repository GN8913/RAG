<script setup lang="ts">
import { ref } from "vue";
import { useChat } from "../composables/useChat";
import type { Message } from "../types";

const props = defineProps<{ messageId: string; message: Message }>();
const { sendFeedback } = useChat();
const rated = ref<string | null>(null);

function rate(rating: "up" | "down") {
  if (rated.value) return;
  rated.value = rating;
  sendFeedback(props.messageId, rating);
}
</script>

<template>
  <span class="feedback-btns">
    <button
      :class="{ active: rated === 'up' }"
      :disabled="!!rated"
      @click="rate('up')"
      title="有用"
    >
      👍
    </button>
    <button
      :class="{ active: rated === 'down' }"
      :disabled="!!rated"
      @click="rate('down')"
      title="没用"
    >
      👎
    </button>
  </span>
</template>

<style scoped>
.feedback-btns button {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 14px;
  padding: 2px 4px;
  opacity: 0.5;
}

.feedback-btns button:hover,
.feedback-btns button.active {
  opacity: 1;
}

.feedback-btns button:disabled {
  cursor: default;
}
</style>
