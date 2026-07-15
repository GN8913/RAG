<script setup lang="ts">
import { ref } from "vue";
import type { SourceDoc } from "../types";

defineProps<{ sources: SourceDoc[] }>();
const expanded = ref(false);
</script>

<template>
  <div class="source-panel">
    <button class="toggle" @click="expanded = !expanded">
      {{ expanded ? "收起来源" : `查看来源 (${sources.length})` }}
    </button>
    <div v-if="expanded" class="source-list">
      <div v-for="(s, i) in sources" :key="i" class="source-item">
        <span class="source-type">{{ s.source_type }}</span>
        <span class="source-score">{{ (s.score * 100).toFixed(0) }}%</span>
        <p class="source-content">{{ s.content }}</p>
      </div>
    </div>
  </div>
</template>

<style scoped>
.source-panel {
  margin-top: 8px;
}

.toggle {
  background: none;
  border: none;
  color: #2d6a4f;
  font-size: 12px;
  cursor: pointer;
  padding: 0;
}

.source-list {
  margin-top: 8px;
  padding: 8px;
  background: #f8f8f8;
  border-radius: 6px;
}

.source-item {
  margin-bottom: 8px;
  padding-bottom: 8px;
  border-bottom: 1px solid #eee;
}

.source-item:last-child {
  margin-bottom: 0;
  padding-bottom: 0;
  border-bottom: none;
}

.source-type {
  font-size: 11px;
  background: #2d6a4f;
  color: #fff;
  padding: 1px 6px;
  border-radius: 3px;
  margin-right: 6px;
}

.source-score {
  font-size: 11px;
  color: #999;
}

.source-content {
  margin: 4px 0 0;
  font-size: 12px;
  color: #666;
  line-height: 1.5;
}
</style>
