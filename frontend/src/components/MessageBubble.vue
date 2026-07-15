<script setup lang="ts">
import type { Message } from "../types";
import SourcePanel from "./SourcePanel.vue";
import FeedbackButtons from "./FeedbackButtons.vue";

defineProps<{ message: Message }>();
</script>

<template>
  <div :class="['message-row', message.role]">
    <div class="bubble">
      <div class="content" v-text="message.content"></div>
      <SourcePanel
        v-if="message.sources && message.sources.length > 0"
        :sources="message.sources"
      />
      <div v-if="message.role === 'ai'" class="meta">
        <FeedbackButtons :message-id="message.id" :message="message" />
        <span v-if="message.confidence" class="confidence">
          置信度: {{ (message.confidence * 100).toFixed(0) }}%
        </span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.message-row {
  display: flex;
  margin-bottom: 16px;
}

.message-row.user {
  justify-content: flex-end;
}

.message-row.system {
  justify-content: center;
}

.bubble {
  max-width: 75%;
  padding: 12px 16px;
  border-radius: 12px;
  line-height: 1.6;
  word-break: break-word;
}

.user .bubble {
  background: #2d6a4f;
  color: #fff;
}

.ai .bubble {
  background: #fff;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.system .bubble {
  background: #e8e8e8;
  color: #666;
  font-size: 13px;
}

.meta {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 8px;
  font-size: 12px;
  color: #999;
}
</style>
