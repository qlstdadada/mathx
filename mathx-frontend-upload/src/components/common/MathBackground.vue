<template>
  <div class="math-background">
    <!-- 数学符号雨 -->
    <div class="math-rain-container">
      <div v-for="(symbol, index) in rainSymbols" :key="index" class="math-rain-item" :style="getRainStyle(index)">
        {{ symbol }}
      </div>
    </div>
    
    <!-- 浮动几何体 -->
    <div class="geometry-container">
      <div v-for="shape in floatingShapes" :key="shape.id" class="floating-shape" :style="shape.style">
        {{ shape.symbol }}
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'

const mathSymbols = ['∫', '∑', '∏', '√', '∞', 'π', 'e', 'φ', '∂', '∇', '∆', '∈', '∀', '∃', '≈', '≠', '≤', '≥', '→', '⇒', '⊕', '⊗', '∪', '∩', '⊂', 'ℝ', 'ℂ', 'ℤ', 'ℕ']
const geometrySymbols = ['□', '△', '○', '◇', '▽', '▱', '▷', '◁']

const rainSymbols = ref<string[]>([])
const floatingShapes = ref<Array<{ id: number; symbol: string; style: any }>>([])

const initRain = () => {
  rainSymbols.value = Array.from({ length: 25 }, () => 
    mathSymbols[Math.floor(Math.random() * mathSymbols.length)]
  )
}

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

onMounted(() => {
  initRain()
  initFloatingShapes()
})
</script>

<style scoped>
.math-background {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 0;
  overflow: hidden;
}

.math-rain-container {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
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

.geometry-container {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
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
</style>
