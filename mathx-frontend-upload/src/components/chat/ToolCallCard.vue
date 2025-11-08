<template>
  <div class="tool-call-card">
    <div class="card-header">
      <div class="tool-info">
        <div class="tool-icon">{{ getToolIcon(message.toolName) }}</div>
        <span class="tool-name">{{ message.toolName }}</span>
      </div>
      <div class="tool-status" :class="statusClass">
        {{ statusText }}
      </div>
    </div>
    <div class="card-content" v-html="formattedContent"></div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch, nextTick } from 'vue'
import { marked } from 'marked'
import markedKatex from 'marked-katex-extension'
import 'katex/dist/katex.min.css'
import type { Message } from '@/stores/chat'

// 配置marked
marked.setOptions({
  breaks: true,
  gfm: true
})

// 添加KaTeX支持
marked.use(markedKatex({
  throwOnError: false,
  output: 'html'
}))

const props = defineProps<{
  message: Message
}>()

// 使用ref存储渲染结果
const renderedContent = ref('')
let renderTimer: ReturnType<typeof setTimeout> | null = null

// 渲染函数
const renderContent = async () => {
  try {
    const result = await marked.parse(props.message.content)
    renderedContent.value = result
  } catch (e) {
    console.error('Markdown解析错误:', e)
    renderedContent.value = props.message.content.replace(/\n/g, '<br>')
  }
}

// 监听content变化，防抖渲染
watch(
  () => props.message.content,
  () => {
    if (renderTimer) {
      clearTimeout(renderTimer)
    }
    renderTimer = setTimeout(() => {
      nextTick(() => {
        renderContent()
      })
    }, 50)
  },
  { immediate: true }
)

// 兼容computed接口
const formattedContent = computed(() => renderedContent.value)

const statusClass = computed(() => {
  switch (props.message.toolStatus) {
    case 'running':
      return 'status-running'
    case 'completed':
      return 'status-completed'
    case 'failed':
      return 'status-failed'
    default:
      return ''
  }
})

const statusText = computed(() => {
  switch (props.message.toolStatus) {
    case 'running':
      return '执行中'
    case 'completed':
      return '已完成'
    case 'failed':
      return '失败'
    default:
      return ''
  }
})

// 根据工具名称返回对应的数学符号
const getToolIcon = (toolName?: string) => {
  const iconMap: Record<string, string> = {
    'SymPy': '∫',      // 积分符号
    'SciPy': 'π',      // π
    'CVXPY': '∇',      // 梯度符号
    'Matplotlib': '□', // 几何形
    'CodeExecutor': '∑', // 求和符号
    'Lean': '∀'        // 全称量词
  }
  return iconMap[toolName || ''] || '∂' // 默认使用偏导符号
}
</script>

<style scoped>
.tool-call-card {
  max-width: 640px;
  background: var(--color-white);
  border: var(--border-width-thick) solid var(--color-black);
  border-radius: var(--border-radius);
  overflow: hidden;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  border-bottom: var(--border-width-thin) solid var(--color-gray-200);
}

.tool-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.tool-icon {
  font-size: 20px;
}

.tool-name {
  font-size: var(--font-size-body2);
  font-weight: var(--font-weight-semibold);
  color: var(--color-black);
}

.tool-status {
  font-size: var(--font-size-small);
  font-weight: var(--font-weight-medium);
  padding: 4px 12px;
  border-radius: var(--border-radius);
}

.status-running {
  background: var(--color-gray-50);
  color: var(--color-gray-900);
}

.status-completed {
  background: var(--color-black);
  color: var(--color-white);
}

.status-failed {
  background: var(--color-gray-900);
  color: var(--color-white);
}

.card-content {
  padding: 16px;
  font-size: var(--font-size-body2);
  color: var(--color-gray-900);
  line-height: var(--line-height-normal);
}
</style>
