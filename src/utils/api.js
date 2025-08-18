import axios from 'axios'

// 创建axios实例
const api = axios.create({
  baseURL: 'http://localhost:8000/api', // 后端API地址
  timeout: 10000, // 请求超时时间
  headers: {
    'Content-Type': 'application/json'
  }
})

// 创建专门用于sailisi服务的API实例
const sailisiAPI = axios.create({
  baseURL: 'http://localhost:83/api',
  timeout: 600000, // 10分钟超时
  headers: {
    'Content-Type': 'application/json',
  }
});

// 添加请求拦截器
sailisiAPI.interceptors.request.use(
  (config) => {
    console.log('🚀 Sailisi API 请求:', {
      method: config.method,
      url: config.url,
      data: config.data,
      headers: config.headers
    });
    return config;
  },
  (error) => {
    console.error('❌ Sailisi API 请求错误:', error);
    return Promise.reject(error);
  }
);

// 添加响应拦截器
sailisiAPI.interceptors.response.use(
  (response) => {
    console.log('✅ Sailisi API 响应成功:', {
      status: response.status,
      statusText: response.statusText,
      data: response.data,
      headers: response.headers
    });
    return response;
  },
  (error) => {
    console.error('❌ Sailisi API 响应错误:', {
      message: error.message,
      status: error.response?.status,
      statusText: error.response?.statusText,
      data: error.response?.data,
      config: error.config
    });
    return Promise.reject(error);
  }
);

// 请求拦截器
api.interceptors.request.use(
  config => {
    console.log('发送请求:', config.method?.toUpperCase(), config.url)
    return config
  },
  error => {
    console.error('请求错误:', error)
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  response => {
    console.log('收到响应:', response.status, response.config.url)
    return response.data
  },
  error => {
    console.error('响应错误:', error.response?.status, error.message)
    return Promise.reject(error)
  }
)

// API接口函数
export const dashboardAPI = {
  // 获取仪表板统计数据
  getStats() {
    return api.get('/dashboard/stats')
  },
  
  // 获取所有设备状态
  getDevices() {
    return api.get('/devices')
  },
  
  // 获取单个设备状态
  getDevice(id) {
    return api.get(`/devices/${id}`)
  }
}

export const qaAPI = {
  // 智能问答聊天
  chat(message) {
    return api.post('/qa/chat', message)
  },
  
  // 赛力斯智能问答聊天 - 调用main.py的综合问答服务（流式响应）
  async sailisiChat(message) {
    console.log('🚀 sailisiChat调用参数:', message)
    try {
      // message可能是字符串或对象，需要处理两种情况
      const questionText = typeof message === 'string' ? message : message.text
      
      console.log('📝 提取的问题文本:', questionText)
      
      const response = await fetch('http://localhost:83/api/knowledge', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: questionText
        })
      })
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`)
      }

      // 处理流式响应
      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      let finalAnswer = ''
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() // 保留不完整的行

        for (const line of lines) {
          if (line.startsWith('data:')) {
            try {
              const data = JSON.parse(line.slice(5))
              if (data.content && data.content.stage === 'llm_processing') {
                finalAnswer += data.content.message || ''
              }
              if (data.content && data.content.stage === 'complete') {
                console.log('✅ 赛力斯流式响应完成')
                return { answer: finalAnswer }
              }
            } catch (e) {
              console.log('解析SSE数据失败:', e)
            }
          }
        }
      }
      
      return { answer: finalAnswer || '赛力斯服务响应完成，但未收到内容' }
    } catch (error) {
      console.error('赛力斯问答执行失败:', error)
      throw error
    }
  },
  
  // 赛力斯直接提问 - 直连sailisi服务
  sailisiAsk(question) {
    return sailisiAPI.post('/knowledge', { query: question })
  },
  
  // 刷新赛力斯对话历史 - 调用main.py服务
  async sailisiRefresh() {
    try {
      const response = await fetch('http://localhost:83/api/refresh', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        }
      })
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`)
      }
      
      const data = await response.json()
      return data
    } catch (error) {
      console.error('刷新赛力斯历史失败:', error)
      throw error
    }
  },
  
  // 检查赛力斯API健康状态 - 检查main.py服务
  async sailisiHealth() {
    try {
      // 由于main.py没有专门的健康检查接口，我们通过测试API来检查
      const response = await fetch('http://localhost:83/api/refresh', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        }
      })
      
      if (response.ok) {
        return {
          status: 'healthy',
          message: '赛力斯服务连接正常'
        }
      } else {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`)
      }
    } catch (error) {
      return {
        status: 'unhealthy',
        error: error.message,
        message: '赛力斯服务连接失败'
      }
    }
  },
  
  // CSV数据问答聊天 - 调用独立的CSV问答服务
  async csvChat(message) {
    console.log('🚀 csvChat调用参数:', message)
    try {
      // message可能是字符串或对象，需要处理两种情况
      const questionText = typeof message === 'string' ? message : message.text
      
      console.log('📝 提取的问题文本:', questionText)
      
      const response = await fetch('http://localhost:5001/ask', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          question: questionText
        })
      })
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`)
      }
      
      const data = await response.json()
      
      if (data.status === 'error') {
        throw new Error(data.error || data.message)
      }
      
      return { text: data.answer }
    } catch (error) {
      console.error('CSV问答执行失败:', error)
      throw error
    }
  },
  
  // 检查CSV问答服务健康状态
  async csvHealth() {
    try {
      const response = await fetch('http://localhost:5001/health', {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        }
      })
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`)
      }
      
      const data = await response.json()
      return data
    } catch (error) {
      return {
        status: 'unhealthy',
        error: error.message,
        message: 'CSV问答服务连接失败'
      }
    }
  },

  // Graph知识图谱问答聊天 - 调用独立的Graph问答服务
  async graphChat(message) {
    console.log('🚀 graphChat调用参数:', message)
    try {
      // message可能是字符串或对象，需要处理两种情况
      const questionText = typeof message === 'string' ? message : message.text
      
      console.log('📝 提取的问题文本:', questionText)
      
      const response = await fetch('http://localhost:5002/ask', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          question: questionText
        })
      })
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`)
      }
      
      const data = await response.json()
      
      if (data.status === 'error') {
        throw new Error(data.error || data.message)
      }
      
      return { text: data.answer }
    } catch (error) {
      console.error('Graph问答执行失败:', error)
      throw error
    }
  },
  
  // 检查Graph问答服务健康状态
  async graphHealth() {
    try {
      const response = await fetch('http://localhost:5002/health', {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        }
      })
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`)
      }
      
      const data = await response.json()
      return data
    } catch (error) {
      return {
        status: 'unhealthy',
        error: error.message,
        message: 'Graph问答服务连接失败'
      }
    }
  },

  // 获取Graph数据库Schema信息
  async getGraphSchema() {
    try {
      const response = await fetch('http://localhost:5002/schema', {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        }
      })
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`)
      }
      
      const data = await response.json()
      return data
    } catch (error) {
      console.error('获取Graph Schema失败:', error)
      throw error
    }
  }
}

export const monitorAPI = {
  // 获取监控摄像头列表
  getCameras() {
    return api.get('/monitor/cameras')
  }
}

export const analyticsAPI = {
  // 获取能源消耗数据
  getEnergyData() {
    return api.get('/analytics/energy')
  },
  
  // 获取生产数据
  getProductionData() {
    return api.get('/analytics/production')
  }
}

export const systemAPI = {
  // 健康检查
  healthCheck() {
    return api.get('/health')
  }
}

export default api
