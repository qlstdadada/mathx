<template>
  <div class="welcome-view" @click="handleClick">
    <!-- 背景数学符号雨 -->
    <div class="math-rain-container">
      <div v-for="(symbol, index) in rainSymbols" :key="index" class="math-rain-item" :style="getRainStyle(index)">
        {{ symbol }}
      </div>
    </div>
    
    <!-- 几何体容器 -->
    <div class="geometry-container">
      <div v-for="shape in floatingShapes" :key="shape.id" class="floating-shape" :style="shape.style">
        {{ shape.symbol }}
      </div>
    </div>
    
    <!-- 点击产生的几何体 -->
    <div class="click-shapes-container">
      <div v-for="shape in clickShapes" :key="shape.id" class="click-shape" :style="shape.style">
        {{ shape.symbol }}
      </div>
    </div>
    
    <div class="welcome-content">
      <MathSymbolCarousel />
      <h2 class="welcome-title">嗨！我是MathX</h2>
      <GuidanceText />
      <MainInput />
      
      <!-- 开发者按钮 -->
      <button class="developer-button" @click="showDeveloperModal = true">
        <span class="developer-icon">💭</span>
        <span>开发者想说</span>
      </button>
    </div>
    
    <!-- 开发者弹窗 -->
    <DeveloperModal :is-open="showDeveloperModal" @close="showDeveloperModal = false" />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import MathSymbolCarousel from '@/components/welcome/MathSymbolCarousel.vue'
import GuidanceText from '@/components/welcome/GuidanceText.vue'
import MainInput from '@/components/welcome/MainInput.vue'
import DeveloperModal from '@/components/common/DeveloperModal.vue'

const mathSymbols = ['∫', '∑', '∏', '√', '∞', 'π', 'e', 'φ', '∂', '∇', '∆', '∈', '∀', '∃', '≈', '≠', '≤', '≥', '→', '⇒', '⊕', '⊗', '∪', '∩', '⊂', 'ℝ', 'ℂ', 'ℤ', 'ℕ']
const geometrySymbols = ['□', '△', '○', '◇', '▽', '▱', '▷', '◁']

// 背景数学符号雨
const showDeveloperModal = ref(false)
const rainSymbols = ref<string[]>([])
const floatingShapes = ref<Array<{ id: number; symbol: string; style: any }>>([])
const clickShapes = ref<Array<{ id: number; symbol: string; style: any }>>([])

// 生成符号雨
const initRain = () => {
  rainSymbols.value = Array.from({ length: 25 }, () => 
    mathSymbols[Math.floor(Math.random() * mathSymbols.length)]
  )
}

// 获取符号雨样式
const getRainStyle = (index: number) => {
  const delay = Math.random() * 10
  const duration = 15 + Math.random() * 10
  const left = (index * 4) % 100
  
  return {
    left: `${left}%`,
    animationDelay: `${delay}s`,
    animationDuration: `${duration}s`,
    fontSize: `${24 + Math.random() * 16}px`,
    opacity: 0.08 + Math.random() * 0.06
  }
}

// 生成浮动几何体
const initFloatingShapes = () => {
  floatingShapes.value = Array.from({ length: 12 }, (_, i) => {
    const symbol = geometrySymbols[Math.floor(Math.random() * geometrySymbols.length)]
    const x = Math.random() * 100
    const y = Math.random() * 100
    const duration = 20 + Math.random() * 15
    const delay = Math.random() * 5
    
    return {
      id: Date.now() + i,
      symbol,
      style: {
        left: `${x}%`,
        top: `${y}%`,
        animationDuration: `${duration}s`,
        animationDelay: `${delay}s`,
        fontSize: `${40 + Math.random() * 40}px`,
        opacity: 0.1 + Math.random() * 0.1
      }
    }
  })
}

// 点击产生几何体
const handleClick = (e: MouseEvent) => {
  const symbol = geometrySymbols[Math.floor(Math.random() * geometrySymbols.length)]
  const id = Date.now() + Math.random()
  
  const newShape = {
    id,
    symbol,
    style: {
      left: `${e.clientX}px`,
      top: `${e.clientY}px`,
      fontSize: `${30 + Math.random() * 20}px`
    }
  }
  
  clickShapes.value.push(newShape)
  
  // 2秒后移除
  setTimeout(() => {
    clickShapes.value = clickShapes.value.filter(s => s.id !== id)
  }, 2000)
}

onMounted(() => {
  initRain()
  initFloatingShapes()
})
</script>

<style scoped>
.welcome-view {
  width: 100%;
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--color-white);
  padding: var(--spacing-lg);
  position: relative;
  overflow: hidden;
  cursor: crosshair;
}

/* 背景数学符号雨 */
.math-rain-container {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 0;
}

.math-rain-item {
  position: absolute;
  top: -50px;
  font-family: var(--font-math);
  color: var(--color-gray-400);
  user-select: none;
  animation: rain-fall linear infinite;
}

@keyframes rain-fall {
  0% {
    transform: translateY(-50px) rotate(0deg);
  }
  100% {
    transform: translateY(100vh) rotate(360deg);
  }
}

/* 浮动几何体 */
.geometry-container {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 0;
}

.floating-shape {
  position: absolute;
  color: var(--color-gray-200);
  user-select: none;
  animation: float-around linear infinite;
}

@keyframes float-around {
  0%, 100% {
    transform: translate(0, 0) rotate(0deg) scale(1);
  }
  25% {
    transform: translate(80px, -60px) rotate(90deg) scale(1.1);
  }
  50% {
    transform: translate(60px, 80px) rotate(180deg) scale(0.9);
  }
  75% {
    transform: translate(-70px, 40px) rotate(270deg) scale(1.05);
  }
}

/* 点击产生的几何体 */
.click-shapes-container {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 1;
}

.click-shape {
  position: absolute;
  color: var(--color-black);
  user-select: none;
  animation: pop-and-fade 2s ease-out forwards;
  transform: translate(-50%, -50%);
}

@keyframes pop-and-fade {
  0% {
    transform: translate(-50%, -50%) scale(0) rotate(0deg);
    opacity: 1;
  }
  50% {
    transform: translate(-50%, -50%) scale(1.2) rotate(180deg);
    opacity: 0.8;
  }
  100% {
    transform: translate(-50%, -50%) scale(0.5) rotate(360deg);
    opacity: 0;
  }
}

.welcome-content {
  width: 100%;
  max-width: var(--max-width-page);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  position: relative;
  z-index: 2;
}

.welcome-title {
  font-size: var(--font-size-h2);
  font-weight: var(--font-weight-semibold);
  color: var(--color-black);
  margin: var(--spacing-sm) 0 var(--spacing-xs) 0;
  letter-spacing: -0.02em;
  text-align: center;
}

.developer-button {
  margin-top: var(--spacing-lg);
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 24px;
  font-size: var(--font-size-body2);
  font-weight: var(--font-weight-regular);
  color: var(--color-black);
  background: var(--color-white);
  border: var(--border-width-thick) solid var(--color-black);
  cursor: pointer;
  transition: all var(--transition-quick);
}

.developer-button:hover {
  background: var(--color-gray-50);
}

.developer-icon {
  font-size: 18px;
  line-height: 1;
}

/* PC端优化 - 大屏幕上增加更多留白 */
@media (min-width: 1440px) {
  .welcome-view {
    padding: var(--spacing-2xl);
  }
}
</style>
