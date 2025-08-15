<template>
  <div class="qa-page">
    <div class="qa-container">
      <div class="qa-header">
        <h2><icon-message /> 智能问答系统</h2>
        <p>基于AI的工厂智能问答助手，为您解答生产相关问题</p>
        <div class="qa-mode-selector">
          <a-radio-group v-model="qaMode" size="small">
            <a-radio value="basic">基础问答</a-radio>
            <a-radio value="sailisi">赛力斯智能问答</a-radio>
          </a-radio-group>
          <a-button 
            v-if="qaMode === 'sailisi'" 
            type="text" 
            size="small"
            @click="checkSailisiHealth"
            :loading="healthChecking"
          >
            <icon-check-circle /> 检查连接
          </a-button>
        </div>
      </div>
      
      <div class="qa-content">
        <div class="chat-container">
          <div class="chat-messages" ref="messagesContainer">
            <div 
              v-for="message in messages" 
              :key="message.id"
              class="message"
              :class="message.type"
            >
              <div class="message-avatar">
                <icon-user v-if="message.type === 'user'" />
                <icon-robot v-else />
              </div>
              <div class="message-content">
                <div class="message-text">
                  {{ message.text || (message.isTyping && !message.text ? 'AI正在思考中...' : '') }}<span v-if="message.isTyping" class="typing-cursor">|</span>
                </div>
                <div class="message-time">{{ message.time }}</div>
              </div>
            </div>
          </div>
          
          <div class="chat-input">
            <a-input-group compact>
              <a-input
                v-model="inputMessage"
                placeholder="请输入您的问题..."
                size="large"
                @keyup.enter="() => sendMessage(inputMessage)"
              />
              <a-button 
                type="primary" 
                size="large"
                @click="() => sendMessage(inputMessage)"
                :loading="loading"
              >
                <template #icon><icon-send /></template>
                发送
              </a-button>
            </a-input-group>
          </div>
        </div>
        
        <div class="qa-sidebar">
          <div class="quick-questions">
            <h3>常见问题</h3>
            <div class="question-list">
              <a-button
                v-for="question in quickQuestions"
                :key="question.id"
                type="text"
                class="quick-question-btn"
                @click="askQuickQuestion(question.text)"
              >
                {{ question.text }}
              </a-button>
            </div>
          </div>
          
          <div class="qa-stats">
            <h3>问答统计</h3>
            <div class="stats-grid">
              <div class="stat-item">
                <div class="stat-value">{{ stats.totalQuestions }}</div>
                <div class="stat-label">总问题数</div>
              </div>
              <div class="stat-item">
                <div class="stat-value">{{ stats.accuracy }}%</div>
                <div class="stat-label">准确率</div>
              </div>
              <div class="stat-item">
                <div class="stat-value">{{ stats.responseTime }}s</div>
                <div class="stat-label">平均响应</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted } from 'vue'
import { Message } from '@arco-design/web-vue'
import { qaAPI } from '@/utils/api'

const messagesContainer = ref(null)
const inputMessage = ref('')
const loading = ref(false)
const qaMode = ref('basic') // 问答模式：basic 或 sailisi
const healthChecking = ref(false)

const messages = ref([
  {
    id: 1,
    type: 'assistant',
    text: '您好！我是工厂智能问答助手，很高兴为您服务。请问有什么可以帮助您的吗？',
    time: '14:30'
  }
])

const quickQuestions = ref([
  { id: 1, text: '陈小红是哪个部门的？' },
  { id: 2, text: 'ECU控制器的常见问题有哪些？' },
  { id: 3, text: '前门密封条的供应商有哪些？' },
  { id: 4, text: '零部件有哪些？' },
  { id: 5, text: '供应商有哪些？' }
])

const stats = ref({
  totalQuestions: 1250,
  accuracy: 95.8,
  responseTime: 1.2
})

const sendMessage = async (message) => {
  console.log('📤 发送消息:', message);
  
  // 添加用户消息到聊天记录
  messages.value.push({
    id: Date.now(),
    text: message,
    isUser: true,
    timestamp: new Date()
  });

  // 添加AI消息占位符
  const aiMessageId = Date.now() + 1;
  messages.value.push({
    id: aiMessageId,
    text: 'AI正在思考中...',
    isUser: false,
    timestamp: new Date(),
    isTyping: true
  });

  try {
    console.log('🔍 当前模式:', qaMode.value);
    
    let response;
    if (qaMode.value === 'sailisi') {
      console.log('🤖 使用sailisi模式发送请求...');
      response = await qaAPI.sailisiChat(message);
      console.log('📥 Sailisi原始响应:', response);
    } else {
      console.log('🤖 使用默认模式发送请求...');
      response = await qaAPI.chat(message);
      console.log('📥 默认模式原始响应:', response);
    }

    console.log('🔍 响应类型检查:', typeof response);
    console.log('🔍 响应数据结构:', response);

    // 提取回答内容
    let fullResponse;
    if (qaMode.value === 'sailisi') {
      // 处理sailisi响应格式
      if (response && response.answer) {
        fullResponse = response.answer;
        console.log('✅ 从sailisi响应中提取到answer:', fullResponse);
      } else if (response && response.response) {
        fullResponse = response.response;
        console.log('✅ 从sailisi响应中提取到response:', fullResponse);
      } else if (typeof response === 'string') {
        fullResponse = response;
        console.log('✅ Sailisi响应是字符串:', fullResponse);
      } else {
        fullResponse = JSON.stringify(response);
        console.log('⚠️ Sailisi响应格式未知，转换为字符串:', fullResponse);
      }
    } else {
      // 处理默认响应格式
      if (response && response.message) {
        fullResponse = response.message;
        console.log('✅ 从默认响应中提取到message:', fullResponse);
      } else if (typeof response === 'string') {
        fullResponse = response;
        console.log('✅ 默认响应是字符串:', fullResponse);
      } else {
        fullResponse = JSON.stringify(response);
        console.log('⚠️ 默认响应格式未知，转换为字符串:', fullResponse);
      }
    }

    console.log('📝 最终提取的回答:', fullResponse);

    // 更新AI消息
    const aiMessageIndex = messages.value.findIndex(msg => msg.id === aiMessageId);
    if (aiMessageIndex !== -1) {
      messages.value[aiMessageIndex].text = '';
      messages.value[aiMessageIndex].isTyping = false;
      
      // 逐字显示回答
      const chars = fullResponse.split('');
      let currentIndex = 0;
      
      const typeInterval = setInterval(() => {
        if (currentIndex < chars.length) {
          messages.value[aiMessageIndex].text += chars[currentIndex];
          currentIndex++;
          // 强制更新响应式数据
          messages.value = [...messages.value];
        } else {
          clearInterval(typeInterval);
        }
      }, 30);
    }

  } catch (error) {
    console.error('❌ 发送消息时出错:', error);
    console.error('❌ 错误详情:', {
      message: error.message,
      status: error.response?.status,
      data: error.response?.data,
      config: error.config
    });

    // 更新错误消息
    const aiMessageIndex = messages.value.findIndex(msg => msg.id === aiMessageId);
    if (aiMessageIndex !== -1) {
      let errorMessage = '抱歉，服务暂时不可用。';
      
      if (error.code === 'ECONNABORTED') {
        errorMessage = '请求超时，请稍后重试。';
      } else if (error.response?.status >= 500) {
        errorMessage = '服务器内部错误，请稍后重试。';
      } else if (error.response?.status >= 400) {
        errorMessage = '请求错误，请检查网络连接。';
      }
      
      messages.value[aiMessageIndex].text = errorMessage;
      messages.value[aiMessageIndex].isTyping = false;
    }
  }
};

const askQuickQuestion = (question) => {
  inputMessage.value = question
  sendMessage(question)
}

const scrollToBottom = () => {
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

// 检查赛力斯API健康状态
const checkSailisiHealth = async () => {
  healthChecking.value = true
  try {
    const result = await qaAPI.sailisiHealth()
    if (result.status === 'healthy') {
      Message.success('赛力斯API连接正常')
    } else {
      Message.error(`赛力斯API连接失败: ${result.error}`)
    }
  } catch (error) {
    Message.error('健康检查失败: ' + error.message)
  } finally {
    healthChecking.value = false
  }
}

// 刷新赛力斯对话历史
const refreshSailisiHistory = async () => {
  try {
    await qaAPI.sailisiRefresh()
    Message.success('对话历史已刷新')
  } catch (error) {
    Message.error('刷新历史失败: ' + error.message)
  }
}

onMounted(() => {
  scrollToBottom()
})
</script>

<style scoped>
.qa-page {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.qa-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 20px;
  height: 100%;
}

.qa-header {
  text-align: center;
  padding: 20px;
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(10px);
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.qa-header h2 {
  margin: 0 0 8px 0;
  font-size: 24px;
  font-weight: 600;
  color: #e8f4fd;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.qa-header p {
  margin: 0;
  color: #b8c5d1;
  font-size: 14px;
}

.qa-mode-selector {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-top: 12px;
  padding: 12px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 8px;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.qa-mode-selector .arco-radio-group {
  display: flex;
  gap: 16px;
}

.qa-mode-selector .arco-radio {
  color: #e8f4fd;
}

.qa-mode-selector .arco-radio-checked {
  color: #4facfe;
}

.qa-content {
  flex: 1;
  display: grid;
  grid-template-columns: 1fr 340px;
  gap: 20px;
  height: calc(100vh - 200px);
}

.chat-container {
  display: flex;
  flex-direction: column;
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(10px);
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  overflow: hidden;
}

.chat-messages {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.message {
  display: flex;
  gap: 12px;
  animation: fadeIn 0.3s ease;
}

.message.user {
  flex-direction: row-reverse;
}

.message-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  color: #ffffff;
  flex-shrink: 0;
}

.message.user .message-avatar {
  background: linear-gradient(45deg, #4facfe 0%, #00f2fe 100%);
}

.message.assistant .message-avatar {
  background: linear-gradient(45deg, #667eea 0%, #764ba2 100%);
}

.message-content {
  display: flex;
  flex-direction: column;
  max-width: 70%;
}

.message.user .message-content {
  align-items: flex-end;
}

.message.assistant .message-content {
  align-items: flex-start;
}

.message-text {
  padding: 12px 16px;
  border-radius: 12px;
  font-size: 14px;
  line-height: 1.5;
  white-space: pre-wrap;
  word-wrap: break-word;
  display: inline-block;
  max-width: fit-content;
  min-width: 60px;
  width: auto;
}

.message.user .message-text {
  background: linear-gradient(45deg, #4facfe 0%, #00f2fe 100%);
  color: #ffffff;
  border-bottom-right-radius: 4px;
}

.message.assistant .message-text {
  background: rgba(255, 255, 255, 0.1);
  color: #e8f4fd;
  border-bottom-left-radius: 4px;
}

.message-time {
  font-size: 12px;
  color: #8b9bb4;
  margin-top: 4px;
}

.typing-cursor {
  color: #00f2fe;
  animation: blink 1s infinite;
  font-weight: bold;
}

@keyframes blink {
  0%, 50% {
    opacity: 1;
  }
  51%, 100% {
    opacity: 0;
  }
}

.chat-input {
  padding: 20px;
  background: rgba(255, 255, 255, 0.05);
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.chat-input .arco-input-group {
  width: 90%;
  display: flex;
  gap: 8px;
}

.chat-input .arco-input {
  flex: 1;
  min-width: 0;
  height: 48px;
  
}

.chat-input .arco-btn {
  flex-shrink: 0;
  height: 48px;
  min-width: 80px;
}

.qa-sidebar {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.quick-questions,
.qa-stats {
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(10px);
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  padding: 20px;
}

.quick-questions h3,
.qa-stats h3 {
  margin: 0 0 16px 0;
  font-size: 16px;
  font-weight: 600;
  color: #e8f4fd;
}

.question-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.quick-question-btn {
  text-align: left;
  color: #b8c5d1;
  border: none;
  background: transparent;
  padding: 8px 12px;
  border-radius: 6px;
  transition: all 0.3s ease;
  white-space: normal;
  height: auto;
  line-height: 1.4;
}

.quick-question-btn:hover {
  background: rgba(79, 172, 254, 0.1);
  color: #4facfe;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.stat-item {
  text-align: center;
  padding: 12px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 8px;
  transition: all 0.3s ease;
}

.stat-item:hover {
  background: rgba(79, 172, 254, 0.1);
  transform: translateY(-2px);
}

.stat-value {
  font-size: 20px;
  font-weight: 700;
  color: #4facfe;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 12px;
  color: #8b9bb4;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* 响应式设计 */
@media (max-width: 992px) {
  .qa-content {
    grid-template-columns: 1fr;
  }
  
  .qa-sidebar {
    order: -1;
  }
  
  .message-content {
    max-width: 80%;
  }
}
</style>
