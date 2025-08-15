from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import uvicorn

# 导入路由
from app.routes import (
    dashboard_router,
    devices_router,
    qa_router,
    monitor_router,
    analytics_router
)

# 创建FastAPI应用实例
app = FastAPI(
    title="数字孪生平台API",
    description="东方理工-IDT未来工厂数字孪生平台后端API",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 配置CORS（跨域资源共享）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(dashboard_router)
app.include_router(devices_router)
app.include_router(qa_router)
app.include_router(monitor_router)
app.include_router(analytics_router)

# 根路径
@app.get("/")
async def root():
    """根路径，返回API信息"""
    return {
        "message": "数字孪生平台API服务运行中",
        "version": "2.0.0",
        "architecture": "模块化架构",
        "timestamp": datetime.now().isoformat(),
        "docs": "/docs",
        "redoc": "/redoc"
    }

# 健康检查
@app.get("/api/health")
async def health_check():
    """健康检查接口"""
    return {
        "status": "healthy",
        "version": "2.0.0",
        "timestamp": datetime.now().isoformat(),
        "architecture": "模块化架构"
    }

# 启动服务器
if __name__ == "__main__":
    uvicorn.run(
        "main_new:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
