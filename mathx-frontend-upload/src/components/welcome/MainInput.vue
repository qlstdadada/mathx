<template>
  <div class="main-input-container">
    <textarea
      ref="textareaRef"
      v-model="inputText"
      class="main-input"
      placeholder="在此输入数学问题或命题..."
      @keydown.enter.exact.prevent="handleSubmit"
      @keydown.enter.shift.exact="handleNewLine"
      @input="adjustHeight"
      rows="1"
    />
    <button 
      class="submit-button"
      @click="handleSubmit"
      :disabled="!inputText.trim()"
      aria-label="提交"
    >
      <svg class="arrow-icon" viewBox="0 0 24 24" fill="currentColor">
        <path d="M12 4l-1.41 1.41L16.17 11H4v2h12.17l-5.58 5.59L12 20l8-8z"/>
      </svg>
    </button>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useChatStore } from '@/stores/chat'

const router = useRouter()
const chatStore = useChatStore()
const inputText = ref('')
const textareaRef = ref<HTMLTextAreaElement>()

const adjustHeight = () => {
  const textarea = textareaRef.value
  if (textarea) {
    textarea.style.height = 'auto'
    const newHeight = Math.min(textarea.scrollHeight, 144) // 最大144px
    textarea.style.height = `${newHeight}px`
  }
}

const handleNewLine = () => {
  inputText.value += '\n'
  adjustHeight()
}

const handleSubmit = () => {
  const text = inputText.value.trim()
  if (text) {
    chatStore.currentInput = text
    chatStore.simulateAgentResponse(text)
    inputText.value = ''
    router.push('/chat')
  }
}
</script>

<style scoped>
.main-input-container {
  position: relative;
  max-width: var(--max-width-content);
  margin: 0 auto;
  width: 100%;
}

.main-input {
  width: 100%;
  min-height: 48px;
  max-height: 144px;
  padding: 12px 56px 12px 16px;
  font-size: var(--font-size-body1);
  font-weight: var(--font-weight-regular);
  line-height: var(--line-height-normal);
  color: var(--color-gray-900);
  background: var(--color-white);
  border: var(--border-width-thin) solid var(--color-gray-400);
  border-radius: var(--border-radius);
  resize: none;
  transition: border-color var(--transition-quick);
  overflow-y: auto;
}

.main-input:focus {
  outline: none;
  border: var(--border-width-thick) solid var(--color-black);
  padding: 11px 55px 11px 15px; /* 调整padding补偿边框增加 */
}

.main-input::placeholder {
  color: var(--color-gray-400);
}

.submit-button {
  position: absolute;
  right: 8px;
  top: calc(50% - 2px);
  transform: translateY(-50%);
  width: 32px;
  height: 32px;
  padding: 0;
  background: var(--color-black);
  border: none;
  cursor: pointer;
  transition: transform var(--transition-quick), background var(--transition-quick);
  display: flex;
  align-items: center;
  justify-content: center;
}

.submit-button:hover:not(:disabled) {
  background: var(--color-gray-900);
  transform: translateY(-50%) scale(0.98);
}

.submit-button:active:not(:disabled) {
  transform: translateY(-50%) scale(0.95);
}

.submit-button:disabled {
  background: var(--color-gray-400);
  cursor: not-allowed;
}

.arrow-icon {
  width: 16px;
  height: 16px;
  color: var(--color-white);
}

/* 隐藏滚动条 */
.main-input::-webkit-scrollbar {
  display: none;
}

.main-input {
  -ms-overflow-style: none;  /* IE and Edge */
  scrollbar-width: none;  /* Firefox */
}
</style>
