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
  
  // 赛力斯智能问答聊天 - 直连sailisi服务
  sailisiChat(message) {
    console.log('🚀 sailisiChat调用参数:', message)
    console.log('📨 发送到sailisi的数据:', { query: message.text })
    return sailisiAPI.post('/knowledge', { query: message.text })
  },
  
  // 赛力斯直接提问 - 直连sailisi服务
  sailisiAsk(question) {
    return sailisiAPI.post('/knowledge', { query: question })
  },
  
  // 刷新赛力斯对话历史 - 直连sailisi服务
  sailisiRefresh() {
    return sailisiAPI.post('/refresh')
  },
  
  // 检查赛力斯API健康状态 - 直连sailisi服务
  sailisiHealth() {
    return sailisiAPI.get('/health')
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
