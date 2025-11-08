<template>
  <header class="chat-header">
    <h1 class="logo">MathX</h1>
    
    <div class="header-actions">
      <!-- 开发者想说的话按钮 -->
      <button 
        class="header-button developer-button"
        @click="showDeveloperModal = true"
      >
        <span class="developer-icon">💭</span>
        <span>开发者想说</span>
      </button>
      
      <!-- 暂停/继续按钮 -->
      <button 
        v-if="isAgentRunning" 
        class="header-button pause-button"
        @click="handlePause"
      >
        <svg class="button-icon" viewBox="0 0 24 24" fill="currentColor">
          <rect x="6" y="4" width="4" height="16"/>
          <rect x="14" y="4" width="4" height="16"/>
        </svg>
        <span>暂停</span>
      </button>
      
      <!-- 新建对话按钮 -->
      <button 
        class="header-button new-chat-button"
        @click="handleNewChat"
      >
        <svg class="button-icon" viewBox="0 0 24 24" fill="currentColor">
          <path d="M19 13h-6v6h-2v-6H5v-2h6V5h2v6h6v2z"/>
        </svg>
        <span>新建</span>
      </button>
    </div>
    
    <!-- 开发者弹窗 -->
    <DeveloperModal :is-open="showDeveloperModal" @close="showDeveloperModal = false" />
  </header>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useChatStore } from '@/stores/chat'
import DeveloperModal from '@/components/common/DeveloperModal.vue'

const router = useRouter()
const chatStore = useChatStore()

const showDeveloperModal = ref(false)
const isAgentRunning = computed(() => chatStore.isAgentRunning)

const handlePause = () => {
  chatStore.setAgentRunning(false)
  // 模拟暂停功能
  console.log('Agent paused')
}

const handleNewChat = () => {
  chatStore.clearMessages()
  router.push('/')
}
</script>

<style scoped>
.chat-header {
  height: var(--header-height);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 var(--spacing-lg);
  background: var(--color-white);
  border-bottom: var(--border-width-thin) solid var(--color-gray-200);
}

.logo {
  font-size: var(--font-size-h3);
  font-weight: var(--font-weight-semibold);
  color: var(--color-black);
  margin: 0;
  letter-spacing: -0.02em;
}

.header-actions {
  display: flex;
  gap: var(--spacing-sm);
}

.header-button {
  display: flex;
  align-items: center;
  gap: 8px;
  height: 40px;
  padding: 0 var(--spacing-sm);
  font-size: var(--font-size-body2);
  font-weight: var(--font-weight-regular);
  color: var(--color-black);
  background: var(--color-white);
  border: var(--border-width-thick) solid var(--color-black);
  border-radius: var(--border-radius);
  cursor: pointer;
  transition: all var(--transition-quick);
}

.header-button:hover {
  background: var(--color-gray-50);
}

.header-button:active {
  transform: scale(0.98);
}

.button-icon {
  width: 16px;
  height: 16px;
}

.pause-button {
  background: var(--color-black);
  color: var(--color-white);
}

.pause-button .button-icon {
  fill: var(--color-white);
}

.pause-button:hover {
  background: var(--color-gray-900);
}

.new-chat-button .button-icon {
  fill: var(--color-black);
}


.developer-icon {
  font-size: 18px;
  line-height: 1;
}

/* PC端优化 */
@media (min-width: 1440px) {
  .chat-header {
    padding: 0 var(--spacing-2xl);
  }
}
</style>
