<script setup lang="ts">
import type { WorkOrderInfo } from "../types";

defineProps<{ workOrder: WorkOrderInfo | null }>();
const emit = defineEmits<{ close: [] }>();
</script>

<template>
  <div class="modal-overlay" @click.self="emit('close')">
    <div class="modal">
      <h3>已创建人工工单</h3>
      <p>您的问题已转接人工客服，请稍候。</p>
      <div v-if="workOrder" class="details">
        <span>分类: {{ workOrder.category }}</span>
        <span>紧急度: {{ workOrder.urgency }}</span>
      </div>
      <button @click="emit('close')">知道了</button>
    </div>
  </div>
</template>

<style scoped>
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.4);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
}

.modal {
  background: #fff;
  padding: 28px;
  border-radius: 12px;
  max-width: 360px;
  text-align: center;
}

.modal h3 {
  margin: 0 0 8px;
  color: #e67e22;
}

.details {
  display: flex;
  gap: 12px;
  justify-content: center;
  margin: 12px 0;
  font-size: 13px;
  color: #666;
}

.modal button {
  margin-top: 12px;
  background: #2d6a4f;
  color: #fff;
  border: none;
  padding: 8px 24px;
  border-radius: 6px;
  cursor: pointer;
}
</style>
