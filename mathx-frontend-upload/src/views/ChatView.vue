<template>
  <div class="chat-view">
    <MathBackground />
    <ChatHeader />
    <MessageList :messages="messages" />
    <InputBar />
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useChatStore } from '@/stores/chat'
import MathBackground from '@/components/common/MathBackground.vue'
import ChatHeader from '@/components/chat/ChatHeader.vue'
import MessageList from '@/components/chat/MessageList.vue'
import InputBar from '@/components/chat/InputBar.vue'

const chatStore = useChatStore()
const messages = computed(() => chatStore.messages)
</script>

<style scoped>
.chat-view {
  width: 100%;
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--color-white);
}
</style>
