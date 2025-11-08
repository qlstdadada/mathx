<template>
  <Teleport to="body">
    <Transition name="modal-fade">
      <div v-if="isOpen" class="modal-overlay" @click="handleClose">
        <div class="modal-container" @click.stop>
          <button class="close-button" @click="handleClose" aria-label="关闭">
            <svg viewBox="0 0 24 24" fill="currentColor">
              <path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/>
            </svg>
          </button>
          
          <div class="modal-header">
            <h2 class="modal-title">💭 开发者想说的话</h2>
          </div>
          
          <!-- Tabs -->
          <div class="tabs-container">
            <button 
              class="tab-button"
              :class="{ active: activeTab === 'thoughts' }"
              @click="activeTab = 'thoughts'"
            >
              开发者的话
            </button>
            <button 
              class="tab-button"
              :class="{ active: activeTab === 'about' }"
              @click="activeTab = 'about'"
            >
              关于MathX
            </button>
          </div>
          
          <div class="modal-content">
            <!-- 开发者的话标签页 -->
            <div v-if="activeTab === 'thoughts'" class="message-section">
              <p class="message-text">
                感谢你体验 MathX！
              </p>
              
              <p class="message-text">
                "X"指代的是未知数，它类似一个虚无的容器，由我们为其指定形式上的映射意义。但它本身绝非虚无，因为未知与符号关联本身就是一种存在。
              </p>
              
              <p class="message-text">
                数学是文明的基石，它是抽象形式科学的完美表征。也是空间与形式智力卓越者的超验理念世界。或者形式科学的最佳智慧竞技场
              </p>

              <p class="message-text">
                我不是一个纯粹形式科学领域的卓越者，至少我的归纳抽象与泛化迁移更多作用于实际意义层面的对象，我自己的心流构建体验也是如此。现在的我暂时无法在脑中即时的，轻松的模拟一个复杂的几何体或者物理系统。至少肯定无法像我别的天赋那样做到本能。
              </p>

              <p class="message-text">
                无理数工作室的无理数是个数学概念，但是它更多映射或者演绎的是其历史隐喻和文学意义传达。每个人都受困于各自的洞穴，我们在自己建构的意义世界活着，践行着对虚无的逃逸。但盲人永远无法认识到视觉世界的“影子”。
              </p>

              <p class="message-text">
                我没有生离死别的爱情，我就无法体验这种经历带来的体验和感受。就像我不具备形式科学的天赋，我也无法捕捉到那些只有形式智慧范畴被赐福的天赋者能感知到的美。我们始终不能演绎完美，但我们的意义不应来自于他人的影子，而是对自我洞穴意义的解构，以及敢于直面洞穴外炽热阳光的勇气。
              </p>

              <p class="message-text">
                我或许是别的范畴的既得利益者，但是现在的我绝对不是形式科学范畴的卓越者，更不是数学的被赐福者。无理数工作室本身我也极少埋入纯粹数学领域的隐喻。但我就是要这样做，我在用其它范畴带给我的叛逆去演绎它。
              </p>
              
              <p class="message-text signature">
                — 无理数工作室：TheWhite
              </p>
            </div>
            
            <!-- 关于MathX标签页 -->
            <div v-else-if="activeTab === 'about'" class="message-section">
              <p class="message-text">
                MathX：数学求解器是让LLM以Agent形式对给出的数学命题求解。AI应用的范式有两种:Workflow,Agent。而该应用采用LLM-as-Brain架构。具体细节请关注详细技术文档。
              </p>
              
              <p class="message-text">
                我为Agent内置了一系列数学工具，它们包含SymPy（符号计算系统），可以很好的用于代数运算、微积分、方程求解、线性代数、离散数学等范畴。SciPy（科学计算系统）可以很好的用于数值计算、优化、积分、插值、线性代数等范畴。CVXPY（凸优化建模语言）可以很好的用于凸优化问题求解。Lean（定理证明）等等。
              </p>
              
              <p class="message-text">
                该Agent在纯粹技术层面实现可能依然存在相当多不足之处。尤其是Long-term Memory层面，我没有使用RAG。整体实现参考基于ReAct（Reasoning + Acting）思想。
              </p>
              
              <p class="message-text">
                我不清楚它是否能够用于数学科研辅助。这个工具具有相当多我能够意识到的不足之处，因为它仅仅是个DEMO。但我想或许可以尝试一下。
              </p>
              
              <p class="message-text">
                感谢你愿意使用它，它的本质目的是我开发另一款应用产品时进行的尝试。
              </p>
              
              <p class="message-text signature">
                — 无理数工作室：TheWhite
              </p>
            </div>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup lang="ts">
import { ref } from 'vue'

defineProps<{
  isOpen: boolean
}>()

const emit = defineEmits<{
  close: []
}>()

const activeTab = ref<'about' | 'thoughts'>('thoughts')

const handleClose = () => {
  emit('close')
  // 关闭后重置为第一个标签
  setTimeout(() => {
    activeTab.value = 'thoughts'
  }, 300)
}
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
  padding: var(--spacing-lg);
}

.modal-container {
  position: relative;
  width: 100%;
  max-width: 600px;
  max-height: 80vh;
  background: var(--color-white);
  border: var(--border-width-thick) solid var(--color-black);
  border-radius: var(--border-radius);
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.close-button {
  position: absolute;
  top: var(--spacing-sm);
  right: var(--spacing-sm);
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--color-white);
  border: var(--border-width-thin) solid var(--color-black);
  border-radius: var(--border-radius);
  cursor: pointer;
  transition: all var(--transition-quick);
  z-index: 1;
}

.close-button:hover {
  background: var(--color-black);
  color: var(--color-white);
}

.close-button svg {
  width: 20px;
  height: 20px;
}

.modal-header {
  padding: var(--spacing-lg);
  border-bottom: none;
}

.modal-title {
  font-size: var(--font-size-h3);
  font-weight: var(--font-weight-semibold);
  color: var(--color-black);
  margin: 0;
  padding-right: var(--spacing-xl);
}

/* Tabs 样式 */
.tabs-container {
  display: flex;
  border-bottom: var(--border-width-thin) solid var(--color-gray-200);
  padding: 0 var(--spacing-lg);
  gap: var(--spacing-xs);
}

.tab-button {
  padding: var(--spacing-sm) var(--spacing-md);
  font-size: var(--font-size-body2);
  font-weight: var(--font-weight-regular);
  color: var(--color-gray-600);
  background: transparent;
  border: none;
  border-bottom: 2px solid transparent;
  cursor: pointer;
  transition: all var(--transition-quick);
  position: relative;
  bottom: -1px;
}

.tab-button:hover {
  color: var(--color-black);
}

.tab-button.active {
  color: var(--color-black);
  font-weight: var(--font-weight-medium);
  border-bottom-color: var(--color-black);
}

.modal-content {
  flex: 1;
  overflow-y: auto;
  padding: var(--spacing-lg);
}

.message-section {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-sm);
}

.message-text {
  font-size: var(--font-size-body1);
  line-height: var(--line-height-relaxed);
  color: var(--color-gray-900);
  margin: 0;
}

.message-text strong {
  font-weight: var(--font-weight-semibold);
  color: var(--color-black);
}

.section-title {
  font-size: var(--font-size-h4);
  font-weight: var(--font-weight-semibold);
  color: var(--color-black);
  margin: var(--spacing-sm) 0;
}

.divider {
  height: 1px;
  background: var(--color-gray-200);
  margin: var(--spacing-md) 0;
}

.feature-list,
.tech-list {
  list-style: none;
  padding: 0;
  margin: var(--spacing-sm) 0;
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
}

.feature-list li,
.tech-list li {
  font-size: var(--font-size-body1);
  color: var(--color-gray-900);
  padding-left: var(--spacing-md);
  position: relative;
}

.feature-list li::before {
  content: '▪';
  position: absolute;
  left: 0;
  color: var(--color-black);
  font-weight: bold;
}

.tech-list li::before {
  content: '□';
  position: absolute;
  left: 0;
  color: var(--color-black);
}

.signature {
  text-align: right;
  font-style: italic;
  color: var(--color-gray-600);
  margin-top: var(--spacing-md);
}

/* 滚动条样式 */
.modal-content::-webkit-scrollbar {
  width: 6px;
}

.modal-content::-webkit-scrollbar-track {
  background: var(--color-gray-50);
}

.modal-content::-webkit-scrollbar-thumb {
  background: var(--color-gray-400);
}

/* 过渡动画 */
.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity var(--transition-normal);
}

.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}

.modal-fade-enter-active .modal-container {
  animation: modal-slide-in var(--transition-normal) var(--ease-out);
}

.modal-fade-leave-active .modal-container {
  animation: modal-slide-out var(--transition-normal) var(--ease-in);
}

@keyframes modal-slide-in {
  from {
    transform: translateY(-20px) scale(0.95);
    opacity: 0;
  }
  to {
    transform: translateY(0) scale(1);
    opacity: 1;
  }
}

@keyframes modal-slide-out {
  from {
    transform: translateY(0) scale(1);
    opacity: 1;
  }
  to {
    transform: translateY(-20px) scale(0.95);
    opacity: 0;
  }
}
</style>
