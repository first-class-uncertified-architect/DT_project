<template>
  <div class="qa-page">
    <div class="qa-container">
      <div class="qa-header">
        <h2><icon-message /> 智能问答系统</h2>
        <p>基于AI的工厂智能问答助手，为您解答生产相关问题</p>
        <div class="qa-mode-selector">
          <a-radio-group v-model="qaMode" size="small">
            <a-radio value="sailisi">赛力斯智能问答</a-radio>
            <a-radio value="graph">Graph数据问答</a-radio>
            <a-radio value="csv">CSV数据问答</a-radio>
          </a-radio-group>
          <a-button 
            v-if="qaMode === 'sailisi'" 
            type="text" 
            size="small"
            @click="checkSailisiHealth"
            :loading="sailisiHealthChecking"
          >
            <icon-check-circle /> 检查连接
          </a-button>
          <a-button 
            v-if="qaMode === 'graph'" 
            type="text" 
            size="small"
            @click="checkGraphHealth"
            :loading="graphHealthChecking"
          >
            <icon-check-circle /> 检查连接
          </a-button>
          <a-button 
            v-if="qaMode === 'csv'" 
            type="text" 
            size="small"
            @click="checkCSVHealth"
            :loading="csvHealthChecking"
          >
            <icon-check-circle /> 检查CSV连接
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
const qaMode = ref('sailisi') // 问答模式：sailisi、graph 或 csv
const sailisiHealthChecking = ref(false)
const graphHealthChecking = ref(false)
const csvHealthChecking = ref(false)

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
  { id: 5, text: '供应商有哪些？' },
  { id: 6, text: '我现在有一批ECU控制器在发运场发现短路问题，帮我分析一下具体的零部件是什么？' },
  { id: 7, text: '请分析一下供应商质量问题的主要原因' }
])

const stats = ref({
  totalQuestions: 1250,
  accuracy: 95.8,
  responseTime: 1.2
})

const sendMessage = async (message) => {
  if (!message || !message.trim()) return;
  
  console.log('📤 发送消息:', message);
  
  // 清空输入框
  inputMessage.value = '';
  
  // 添加用户消息到聊天记录
  messages.value.push({
    id: Date.now(),
    type: 'user',
    text: message,
    time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
  });

  // 添加AI消息占位符
  const aiMessageId = Date.now() + 1;
  messages.value.push({
    id: aiMessageId,
    type: 'assistant',
    text: 'AI正在思考中...',
    time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }),
    isTyping: true
  });

  // 滚动到底部
  nextTick(() => {
    scrollToBottom();
  });

  try {
    console.log('🔍 当前模式:', qaMode.value);
    
    let response;
    if (qaMode.value === 'sailisi') {
      console.log('🤖 使用赛力斯模式发送请求...');
      response = await qaAPI.sailisiChat(message);
      console.log('📥 赛力斯原始响应:', response);
    } else if (qaMode.value === 'graph') {
      console.log('🤖 使用Graph模式发送请求...');
      response = await qaAPI.graphChat(message);
      console.log('📥 Graph原始响应:', response);
    } else if (qaMode.value === 'csv') {
      console.log('🤖 使用CSV模式发送请求...');
      response = await qaAPI.csvChat(message);
      console.log('📥 CSV原始响应:', response);
    }

    console.log('🔍 响应类型检查:', typeof response);
    console.log('🔍 响应数据结构:', response);

    // 提取回答内容
    let fullResponse;
    if (qaMode.value === 'sailisi') {
      // 处理赛力斯响应格式（流式响应）
      if (response && response.answer) {
        fullResponse = response.answer;
        console.log('✅ 从赛力斯响应中提取到answer:', fullResponse);
      } else if (response && response.response) {
        fullResponse = response.response;
        console.log('✅ 从赛力斯响应中提取到response:', fullResponse);
      } else if (typeof response === 'string') {
        fullResponse = response;
        console.log('✅ 赛力斯响应是字符串:', fullResponse);
      } else {
        fullResponse = JSON.stringify(response);
        console.log('⚠️ 赛力斯响应格式未知，转换为字符串:', fullResponse);
      }
    } else if (qaMode.value === 'graph') {
      // 处理Graph响应格式
      if (response && response.text) {
        fullResponse = response.text;
        console.log('✅ 从Graph响应中提取到text:', fullResponse);
      } else if (response && response.answer) {
        fullResponse = response.answer;
        console.log('✅ 从Graph响应中提取到answer:', fullResponse);
      } else if (typeof response === 'string') {
        fullResponse = response;
        console.log('✅ Graph响应是字符串:', fullResponse);
      } else {
        fullResponse = JSON.stringify(response);
        console.log('⚠️ Graph响应格式未知，转换为字符串:', fullResponse);
      }
    } else if (qaMode.value === 'csv') {
      // 处理CSV响应格式
      if (response && response.text) {
        fullResponse = response.text;
        console.log('✅ 从CSV响应中提取到text:', fullResponse);
      } else if (response && response.answer) {
        fullResponse = response.answer;
        console.log('✅ 从CSV响应中提取到answer:', fullResponse);
      } else if (typeof response === 'string') {
        fullResponse = response;
        console.log('✅ CSV响应是字符串:', fullResponse);
      } else {
        fullResponse = JSON.stringify(response);
        console.log('⚠️ CSV响应格式未知，转换为字符串:', fullResponse);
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
          // 完成后滚动到底部
          nextTick(() => {
            scrollToBottom();
          });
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
  sendMessage(question)
}

const scrollToBottom = () => {
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

// 检查赛力斯API健康状态
const checkSailisiHealth = async () => {
  sailisiHealthChecking.value = true
  try {
    const result = await qaAPI.sailisiHealth()
    if (result.status === 'healthy') {
      Message.success('赛力斯API连接正常')
    } else {
      Message.error(`赛力斯API连接失败: ${result.error}`)
    }
  } catch (error) {
    Message.error('赛力斯健康检查失败: ' + error.message)
  } finally {
    sailisiHealthChecking.value = false
  }
}

// 检查Graph问答API健康状态
const checkGraphHealth = async () => {
  graphHealthChecking.value = true
  try {
    const result = await qaAPI.graphHealth()
    if (result.status === 'healthy') {
      Message.success('Graph问答API连接正常')
    } else {
      Message.error(`Graph问答API连接失败: ${result.error}`)
    }
  } catch (error) {
    Message.error('Graph健康检查失败: ' + error.message)
  } finally {
    graphHealthChecking.value = false
  }
}

// 检查CSV问答服务健康状态
const checkCSVHealth = async () => {
  csvHealthChecking.value = true
  try {
    const result = await qaAPI.csvHealth()
    if (result.status === 'healthy') {
      Message.success('CSV问答服务连接正常')
    } else {
      Message.error(`CSV问答服务连接失败: ${result.message || result.error}`)
    }
  } catch (error) {
    Message.error('CSV健康检查失败: ' + error.message)
  } finally {
    csvHealthChecking.value = false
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
  position: relative;
  z-index: 1;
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
  position: relative;
  z-index: 2;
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
  width: 100%;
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
