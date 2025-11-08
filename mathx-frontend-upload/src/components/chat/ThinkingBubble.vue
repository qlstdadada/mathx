<template>
  <div class="thinking-bubble">
    <div class="thinking-content">
      <span class="thinking-text">{{ message.content }}</span>
      <span class="dots">
        <span class="dot">.</span>
        <span class="dot">.</span>
        <span class="dot">.</span>
      </span>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { Message } from '@/stores/chat'

defineProps<{
  message: Message
}>()
</script>

<style scoped>
.thinking-bubble {
  display: flex;
  justify-content: flex-start;
  width: 100%;
}

.thinking-content {
  padding: 16px 20px;
  background: var(--color-gray-50);
  border-radius: var(--border-radius);
  display: flex;
  align-items: center;
  gap: 8px;
}

.thinking-text {
  font-size: var(--font-size-body2);
  color: var(--color-gray-600);
  font-weight: var(--font-weight-medium);
}

.dots {
  display: flex;
  gap: 4px;
}

.dot {
  animation: bounce var(--transition-slower) infinite;
  color: var(--color-gray-600);
  font-weight: bold;
}

.dot:nth-child(1) {
  animation-delay: 0ms;
}

.dot:nth-child(2) {
  animation-delay: 150ms;
}

.dot:nth-child(3) {
  animation-delay: 300ms;
}

@keyframes bounce {
  0%, 60%, 100% {
    transform: translateY(0);
    opacity: 0.7;
  }
  30% {
    transform: translateY(-8px);
    opacity: 1;
  }
}
</style>
