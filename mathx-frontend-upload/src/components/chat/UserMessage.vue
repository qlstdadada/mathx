<template>
  <div class="user-message">
    <div class="message-content">
      {{ message.content }}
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
.user-message {
  display: flex;
  justify-content: flex-end;
  width: 100%;
}

.message-content {
  max-width: 640px;
  padding: 16px 24px;
  background: var(--color-black);
  color: var(--color-white);
  font-size: var(--font-size-body1);
  line-height: var(--line-height-normal);
  border-radius: var(--border-radius);
  white-space: pre-wrap;
  word-wrap: break-word;
}
</style>
