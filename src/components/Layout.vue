<template>
  <div class="layout">
    <!-- 顶部标题栏 -->
    <div class="header">
      <div class="title-container">
        <h1 class="main-title">东方理工-IDT"未来工厂"数字孪生平台</h1>
      </div>
      <div class="status-bar">
        <a-space>
          <!-- 音频状态和控制 -->
          <div class="audio-status-widget">
            <a-button 
              :type="audioStatus === 'online' ? 'primary' : 'outline'"
              size="mini"
              @click="toggleAudio"
              :loading="audioLoading"
            >
              <template #icon>
                <icon-sound v-if="audioStatus === 'online'" />
                <icon-mute v-else />
              </template>
            </a-button>
            
            <div class="audio-mini-visualizer" v-if="audioStatus === 'online'">
              <canvas 
                ref="miniAudioCanvas"
                :width="60"
                :height="20"
                class="mini-canvas"
              ></canvas>
            </div>
            
            <a-tag 
              :color="audioStatus === 'online' ? 'green' : 'gray'" 
              size="small"
            >
              <template #icon>
                <icon-sound v-if="audioStatus === 'online'" />
                <icon-mute v-else />
              </template>
              {{ audioStatus === 'online' ? '音频在线' : '音频离线' }}
            </a-tag>
          </div>
          
          <a-tag color="green" size="small">
            <template #icon><icon-check-circle /></template>
            系统正常
          </a-tag>
          <a-tag color="blue" size="small">
            <template #icon><icon-clock-circle /></template>
            {{ currentTime }}
          </a-tag>
          <a-tag color="orange" size="small">
            <template #icon><icon-user /></template>
            在线用户: 12
          </a-tag>
        </a-space>
      </div>
    </div>

    <div class="main-content">
      <!-- 左侧导航栏 -->
      <div class="sidebar">
        <div class="nav-container">
          <div class="nav-header">
            <div class="nav-logo">
              <icon-robot class="logo-icon" />
              <span class="logo-text">IDT Platform</span>
            </div>
          </div>
                  <a-menu
          :selected-keys="[activeMenu]"
          :default-open-keys="['baosteel']"
          mode="vertical"
          class="nav-menu"
          @menu-item-click="handleMenuClick"
        >
            <a-menu-item key="home">
              <template #icon><icon-home /></template>
              首页
            </a-menu-item>
            <!-- 暂时隐藏智能问答菜单项，之后可以恢复 -->
            <a-menu-item key="qa">
              <template #icon><icon-message /></template>
              智能问答
            </a-menu-item>
            <a-menu-item key="monitor">
              <template #icon><icon-video-camera /></template>
              视频监控
            </a-menu-item>
            <a-menu-item key="status">
              <template #icon><icon-dashboard /></template>
              设备状态
            </a-menu-item>
            <a-menu-item key="audio">
              <template #icon><icon-sound /></template>
              音频监控
            </a-menu-item>
            <a-sub-menu key="baosteel">
              <template #icon><icon-trophy /></template>
              <template #title>宝钢项目</template>
              <a-menu-item key="baosteel-manyou">漫游展示</a-menu-item>
              <a-menu-item key="baosteel-ai-fire">AI火情监测</a-menu-item>
              <a-menu-item key="baosteel-safety">安全行为监测</a-menu-item>
              <a-menu-item key="baosteel-digital">数字化集成平台</a-menu-item>
              <a-menu-item key="baosteel-oil">无人油库监控</a-menu-item>
              <a-menu-item key="baosteel-steel">钢坯智能追踪</a-menu-item>
              <a-menu-item key="baosteel-splice">视频拼接</a-menu-item>
            </a-sub-menu>
          </a-menu>
          <div class="nav-footer">
            <div class="nav-info">
              <div class="info-item">
                <icon-wifi class="info-icon" />
                <span class="info-text">网络正常</span>
              </div>
              <div class="info-item">
                <icon-server class="info-icon" />
                <span class="info-text">服务运行中</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 主要内容区域 -->
      <div class="content-area">
        <router-view />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { Message } from '@arco-design/web-vue'
import { webcamStore } from '@/stores/webcamStore.js'

const router = useRouter()
const route = useRoute()
const activeMenu = ref('home')
const currentTime = ref('')

// 音频相关状态
const audioStatus = computed(() => webcamStore.audioStatus)
const audioLoading = computed(() => webcamStore.audioLoading)
const miniAudioCanvas = ref(null)

// 时间更新
let timeInterval = null

const updateTime = () => {
  const now = new Date()
  currentTime.value = now.toLocaleString('zh-CN')
}

// 音频控制
const toggleAudio = async () => {
  if (webcamStore.audioStatus === 'online') {
    webcamStore.stopAudio()
    Message.info('音频已关闭')
  } else {
    try {
      await webcamStore.startAudio()
      Message.success('音频已开启')
    } catch (error) {
      Message.error(error.message)
    }
  }
}

const handleMenuClick = (key) => {
  activeMenu.value = key
  
  if (key === 'home') {
    router.push('/')
  } else if (key.startsWith('baosteel-')) {
    // 处理宝钢项目的子菜单
    const videoMap = {
      'baosteel-manyou': 'manyou',
      'baosteel-ai-fire': 'ai-fire',
      'baosteel-safety': 'safety-monitor',
      'baosteel-digital': 'digital-platform',
      'baosteel-oil': 'oil-depot',
      'baosteel-steel': 'steel-tracking',
      'baosteel-splice': 'video-splice'
    }
    const videoId = videoMap[key]
    if (videoId) {
      router.push(`/baosteel?video=${videoId}`)
    }
  } else {
    router.push(`/${key}`)
  }
}

// 监听路由变化，更新选中的菜单项
watch(() => [route.path, route.query], ([newPath, newQuery]) => {
  if (newPath === '/') {
    activeMenu.value = 'home'
  } else if (newPath === '/baosteel' && newQuery.video) {
    // 根据视频参数设置对应的子菜单项为选中状态
    const videoToMenuKey = {
      'manyou': 'baosteel-manyou',
      'ai-fire': 'baosteel-ai-fire',
      'safety-monitor': 'baosteel-safety',
      'digital-platform': 'baosteel-digital',
      'oil-depot': 'baosteel-oil',
      'steel-tracking': 'baosteel-steel',
      'video-splice': 'baosteel-splice'
    }
    activeMenu.value = videoToMenuKey[newQuery.video] || 'baosteel-manyou'
  } else {
    const path = newPath.substring(1) // 去掉开头的 '/'
    activeMenu.value = path
  }
}, { immediate: true })

// 监听迷你音频画布
watch(miniAudioCanvas, (newCanvas) => {
  if (newCanvas) {
    webcamStore.bindAudioCanvas(newCanvas, 'mini')
  }
})

onMounted(() => {
  updateTime()
  timeInterval = setInterval(updateTime, 1000)
  
  // 绑定迷你画布
  setTimeout(() => {
    if (miniAudioCanvas.value) {
      webcamStore.bindAudioCanvas(miniAudioCanvas.value, 'mini')
    }
  }, 100)
})

onUnmounted(() => {
  if (timeInterval) {
    clearInterval(timeInterval)
  }
  // 解绑迷你画布
  webcamStore.unbindAudioCanvas('mini')
})
</script>

<style scoped>
.layout {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #0c1426 0%, #1a2332 100%);
}

.header {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.title-container {
  flex: 1;
}

.main-title {
  font-size: 20px;
  font-weight: 600;
  background: linear-gradient(45deg, #4facfe 0%, #00f2fe 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.status-bar {
  display: flex;
  align-items: center;
}

.main-content {
  flex: 1;
  display: flex;
  overflow: hidden;
}

.sidebar {
  width: 220px;
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(10px);
  border-right: 1px solid rgba(255, 255, 255, 0.1);
  display: flex;
  flex-direction: column;
}

.nav-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  padding: 0;
}

.nav-header {
  padding: 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.nav-logo {
  display: flex;
  align-items: center;
  gap: 12px;
}

.logo-icon {
  font-size: 24px;
  background: linear-gradient(45deg, #4facfe 0%, #00f2fe 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.logo-text {
  font-size: 16px;
  font-weight: 600;
  color: #e8f4fd;
  letter-spacing: 0.5px;
}

.nav-menu {
  flex: 1;
  background: transparent !important;
  border: none;
  padding: 20px 0;
}

/* 强制覆盖Arco Design的默认样式 */
.nav-menu :deep(.arco-menu) {
  background: transparent !important;
}

.nav-menu :deep(.arco-menu-item-title) {
  color: #e8f4fd !important;
}

/* 重置所有菜单项的基础样式 - 使用更高优先级 */
.nav-menu :deep(.arco-menu-item),
.nav-menu :deep(.arco-menu-item .arco-menu-item-title) {
  color: #e8f4fd !important;
  margin: 4px 16px;
  border-radius: 12px;
  transition: all 0.3s ease;
  height: 48px;
  line-height: 48px;
  font-size: 14px;
  font-weight: 500;
  background: transparent !important;
  border: none !important;
}

/* 正常状态 - 透明背景 */
.nav-menu :deep(.arco-menu-item:not(.arco-menu-item-selected):not(:hover)),
.nav-menu :deep(.arco-menu-item:not(.arco-menu-item-selected):not(:hover) .arco-menu-item-title) {
  background: transparent !important;
  color: #e8f4fd !important;
}

/* 悬停状态 - 渐变背景 */
.nav-menu :deep(.arco-menu-item:hover),
.nav-menu :deep(.arco-menu-item:hover .arco-menu-item-title) {
  background: linear-gradient(45deg, #4facfe 0%, #00f2fe 100%) !important;
  color: #ffffff !important;
  transform: translateX(4px);
  box-shadow: 0 4px 12px rgba(79, 172, 254, 0.3);
}

/* 选中状态 - 淡色背景 */
.nav-menu :deep(.arco-menu-item-selected),
.nav-menu :deep(.arco-menu-item-selected .arco-menu-item-title) {
  background: rgba(79, 172, 254, 0.1) !important;
  color: #4facfe !important;
}

.nav-menu :deep(.arco-menu-item .arco-icon) {
  font-size: 16px;
  margin-right: 12px;
}

.nav-footer {
  padding: 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.nav-info {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 8px;
  transition: all 0.3s ease;
}

.info-item:hover {
  background: rgba(79, 172, 254, 0.1);
}

.info-icon {
  font-size: 14px;
  color: #00f2fe;
}

.info-text {
  font-size: 12px;
  color: #b8c5d1;
}

.content-area {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
}

/* 响应式设计 */
@media (max-width: 992px) {
  .sidebar {
    width: 100%;
    height: auto;
  }
  
  .main-content {
    flex-direction: column;
  }
  
  .nav-container {
    flex-direction: row;
    align-items: center;
    padding: 10px 20px;
  }
  
  .nav-header {
    border-bottom: none;
    border-right: 1px solid rgba(255, 255, 255, 0.1);
    padding: 0 20px 0 0;
  }
  
  .nav-menu {
    flex: 1;
    padding: 0 20px;
  }
  
  .nav-menu :deep(.arco-menu-item) {
    margin: 0 8px;
    height: 40px;
    line-height: 40px;
  }
  
  .nav-footer {
    border-top: none;
    border-left: 1px solid rgba(255, 255, 255, 0.1);
    padding: 0 0 0 20px;
  }
  
  .nav-info {
    flex-direction: row;
    gap: 12px;
  }
  
  .info-item {
    padding: 6px 10px;
  }
  
  .audio-status-widget {
    gap: 8px;
  }
  
  .audio-mini-visualizer {
    width: 40px;
  }
}

/* 音频状态组件样式 */
.audio-status-widget {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 4px 8px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 8px;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.audio-mini-visualizer {
  display: flex;
  align-items: center;
  width: 60px;
  height: 20px;
}

.mini-canvas {
  width: 100%;
  height: 100%;
  border-radius: 4px;
  background: rgba(0, 0, 0, 0.3);
}
</style>
