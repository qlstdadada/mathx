<template>
  <div class="message-list" ref="messageContainer">
    <div class="message-wrapper">
      <component
        v-for="message in messages"
        :key="message.id"
        :is="getMessageComponent(message.type)"
        :message="message"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, nextTick } from 'vue'
import type { Message } from '@/stores/chat'
import UserMessage from './UserMessage.vue'
import AgentMessage from './AgentMessage.vue'
import ThinkingBubble from './ThinkingBubble.vue'
import ToolCallCard from './ToolCallCard.vue'

defineProps<{
  messages: Message[]
}>()

const messageContainer = ref<HTMLDivElement>()

const getMessageComponent = (type: string) => {
  switch (type) {
    case 'user':
      return UserMessage
    case 'agent':
      return AgentMessage
    case 'thinking':
      return ThinkingBubble
    case 'tool_call':
      return ToolCallCard
    default:
      return AgentMessage
  }
}

// 自动滚动到底部
watch(() => messageContainer.value, async () => {
  await nextTick()
  if (messageContainer.value) {
    messageContainer.value.scrollTop = messageContainer.value.scrollHeight
  }
}, { flush: 'post' })
</script>

<style scoped>
.message-list {
  flex: 1;
  overflow-y: auto;
  padding: var(--spacing-xl) var(--spacing-lg);
  background: var(--color-white);
}

.message-wrapper {
  max-width: var(--max-width-chat);
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: var(--spacing-lg);
}

/* 自定义滚动条 */
.message-list::-webkit-scrollbar {
  width: 8px;
}

.message-list::-webkit-scrollbar-track {
  background: var(--color-gray-50);
}

.message-list::-webkit-scrollbar-thumb {
  background: var(--color-gray-400);
}

.message-list::-webkit-scrollbar-thumb:hover {
  background: var(--color-gray-600);
}

/* PC端优化 */
@media (min-width: 1440px) {
  .message-list {
    padding: var(--spacing-xl) var(--spacing-2xl);
  }
}
</style>
