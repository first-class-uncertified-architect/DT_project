from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
from datetime import datetime
import json
import os

# 创建FastAPI应用实例
app = FastAPI(
    title="数字孪生平台API",
    description="东方理工-IDT未来工厂数字孪生平台后端API",
    version="1.0.0"
)

# 配置CORS（跨域资源共享）
# 这允许前端（Vue.js）从不同端口访问后端API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # 前端地址
    allow_credentials=True,
    allow_methods=["*"],  # 允许所有HTTP方法
    allow_headers=["*"],  # 允许所有请求头
)

# 数据模型定义（使用Pydantic）
class DeviceStatus(BaseModel):
    """设备状态数据模型"""
    id: int
    name: str
    status: str  # healthy, warning, danger
    health: int  # 0-100
    temperature: float
    pressure: float
    last_update: datetime

class ChatMessage(BaseModel):
    """聊天消息数据模型"""
    id: int
    type: str  # user, assistant
    text: str
    time: str
    is_typing: bool = False

class QAResponse(BaseModel):
    """智能问答响应模型"""
    question: str
    answer: str
    confidence: float

# 模拟数据库数据
devices_data = [
    {
        "id": 1,
        "name": "设备1",
        "status": "healthy",
        "health": 95,
        "temperature": 45.2,
        "pressure": 2.1,
        "last_update": datetime.now()
    },
    {
        "id": 2,
        "name": "设备2", 
        "status": "warning",
        "health": 65,
        "temperature": 78.5,
        "pressure": 3.8,
        "last_update": datetime.now()
    },
    {
        "id": 3,
        "name": "设备3",
        "status": "danger",
        "health": 25,
        "temperature": 95.1,
        "pressure": 5.2,
        "last_update": datetime.now()
    }
]

# API路由定义

@app.get("/")
async def root():
    """根路径，返回API信息"""
    return {
        "message": "数字孪生平台API服务运行中",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/health")
async def health_check():
    """健康检查接口"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/api/dashboard/stats")
async def get_dashboard_stats():
    """获取仪表板统计数据"""
    total_devices = len(devices_data)
    healthy_devices = len([d for d in devices_data if d["status"] == "healthy"])
    warning_devices = len([d for d in devices_data if d["status"] == "warning"])
    danger_devices = len([d for d in devices_data if d["status"] == "danger"])
    
    return {
        "total_devices": total_devices,
        "healthy_devices": healthy_devices,
        "warning_devices": warning_devices,
        "danger_devices": danger_devices,
        "overall_health": round((healthy_devices / total_devices) * 100, 1)
    }

@app.get("/api/devices", response_model=List[DeviceStatus])
async def get_devices():
    """获取所有设备状态"""
    return devices_data

@app.get("/api/devices/{device_id}")
async def get_device(device_id: int):
    """获取单个设备状态"""
    device = next((d for d in devices_data if d["id"] == device_id), None)
    if not device:
        raise HTTPException(status_code=404, detail="设备未找到")
    return device

@app.post("/api/qa/chat")
async def chat_with_ai(message: ChatMessage):
    """智能问答聊天接口"""
    # 模拟AI响应逻辑
    ai_responses = {
        "设备故障": "设备故障通常由以下原因引起：\n1. 温度过高\n2. 压力异常\n3. 机械磨损\n\n建议立即检查设备运行参数。",
        "维护": "设备维护建议：\n1. 定期检查润滑油\n2. 清洁设备表面\n3. 校准传感器\n4. 更新固件",
        "性能": "设备性能优化：\n1. 调整运行参数\n2. 优化工作流程\n3. 升级硬件配置",
        "default": f"感谢您的提问！关于\"{message.text}\"，我为您提供以下建议：\n\n1. 首先检查设备运行状态\n2. 查看相关操作手册\n3. 联系技术支持团队\n\n如果您需要更详细的帮助，请提供更多具体信息。"
    }
    
    # 简单的关键词匹配
    response_text = ai_responses["default"]
    for keyword, response in ai_responses.items():
        if keyword in message.text:
            response_text = response
            break
    
    return {
        "id": message.id + 1,
        "type": "assistant",
        "text": response_text,
        "time": datetime.now().strftime("%H:%M"),
        "is_typing": False
    }

@app.get("/api/monitor/cameras")
async def get_cameras():
    """获取监控摄像头列表"""
    return [
        {
            "id": 1,
            "name": "生产线A",
            "status": "online",
            "url": "rtsp://camera1.example.com/stream"
        },
        {
            "id": 2,
            "name": "生产线B", 
            "status": "online",
            "url": "rtsp://camera2.example.com/stream"
        },
        {
            "id": 3,
            "name": "仓库监控",
            "status": "offline",
            "url": "rtsp://camera3.example.com/stream"
        }
    ]

@app.get("/api/analytics/energy")
async def get_energy_data():
    """获取能源消耗数据"""
    return {
        "current": 1250.5,
        "daily": 28500.0,
        "monthly": 850000.0,
        "trend": [1200, 1250, 1300, 1280, 1250, 1270, 1250.5]
    }

@app.get("/api/analytics/production")
async def get_production_data():
    """获取生产数据"""
    return {
        "today": 1250,
        "weekly": 8750,
        "monthly": 35000,
        "efficiency": 92.5,
        "trend": [1200, 1250, 1300, 1280, 1250, 1270, 1250]
    }

# 启动服务器
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",  # 监听所有网络接口
        port=8000,       # 端口号
        reload=True      # 开发模式下自动重载
    )
