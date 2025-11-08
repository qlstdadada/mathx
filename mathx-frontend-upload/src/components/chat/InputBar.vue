<template>
  <div class="input-bar">
    <div class="input-container">
      <textarea
        ref="textareaRef"
        v-model="inputText"
        class="chat-input"
        placeholder="继续输入..."
        :disabled="isAgentRunning"
        @keydown.enter.exact.prevent="handleSubmit"
        @keydown.enter.shift.exact="handleNewLine"
        @input="adjustHeight"
        rows="1"
      />
      <button 
        class="send-button"
        @click="handleSubmit"
        :disabled="!inputText.trim() || isAgentRunning"
        aria-label="发送"
      >
        <svg class="send-icon" viewBox="0 0 24 24" fill="currentColor">
          <path d="M12 4l-1.41 1.41L16.17 11H4v2h12.17l-5.58 5.59L12 20l8-8z"/>
        </svg>
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useChatStore } from '@/stores/chat'

const chatStore = useChatStore()
const inputText = ref('')
const textareaRef = ref<HTMLTextAreaElement>()

const isAgentRunning = computed(() => chatStore.isAgentRunning)

const adjustHeight = () => {
  const textarea = textareaRef.value
  if (textarea) {
    textarea.style.height = 'auto'
    const newHeight = Math.min(textarea.scrollHeight, 120)
    textarea.style.height = `${newHeight}px`
  }
}

const handleNewLine = () => {
  inputText.value += '\n'
  adjustHeight()
}

const handleSubmit = () => {
  const text = inputText.value.trim()
  if (text && !chatStore.isAgentRunning) {
    chatStore.simulateAgentResponse(text)
    inputText.value = ''
    if (textareaRef.value) {
      textareaRef.value.style.height = 'auto'
    }
  }
}
</script>

<script lang="ts">
import { computed } from 'vue'
export default {
  name: 'InputBar'
}
</script>

<style scoped>
.input-bar {
  border-top: var(--border-width-thin) solid var(--color-gray-200);
  background: var(--color-white);
  padding: var(--spacing-sm) var(--spacing-lg);
}

.input-container {
  max-width: var(--max-width-chat);
  margin: 0 auto;
  position: relative;
  display: flex;
  align-items: flex-end;
  gap: var(--spacing-sm);
}

.chat-input {
  flex: 1;
  min-height: 48px;
  max-height: 120px;
  padding: 12px 16px;
  font-size: var(--font-size-body1);
  line-height: var(--line-height-normal);
  color: var(--color-gray-900);
  background: var(--color-white);
  border: var(--border-width-thin) solid var(--color-gray-400);
  border-radius: var(--border-radius);
  resize: none;
  transition: border-color var(--transition-quick);
  overflow-y: auto;
  -ms-overflow-style: none;
  scrollbar-width: none;
}

.chat-input::-webkit-scrollbar {
  display: none;
}

.chat-input:focus {
  outline: none;
  border: var(--border-width-thick) solid var(--color-black);
  padding: 11px 15px;
}

.chat-input:disabled {
  background: var(--color-gray-50);
  cursor: not-allowed;
}

.chat-input::placeholder {
  color: var(--color-gray-400);
}

.send-button {
  width: 48px;
  height: 48px;
  background: var(--color-black);
  border: var(--border-width-thick) solid var(--color-black);
  border-radius: var(--border-radius);
  cursor: pointer;
  transition: all var(--transition-quick);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.send-button:hover:not(:disabled) {
  background: var(--color-gray-900);
  transform: scale(0.98);
}

.send-button:active:not(:disabled) {
  transform: scale(0.95);
}

.send-button:disabled {
  background: var(--color-gray-400);
  border-color: var(--color-gray-400);
  cursor: not-allowed;
}

.send-icon {
  width: 20px;
  height: 20px;
  color: var(--color-white);
}

/* PC端优化 */
@media (min-width: 1440px) {
  .input-bar {
    padding: var(--spacing-sm) var(--spacing-2xl);
  }
}
</style>
