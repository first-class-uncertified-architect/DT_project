# 数字孪生平台后端API

## 项目简介

这是数字孪生平台的Python后端API服务，使用FastAPI框架构建。提供设备监控、智能问答、数据分析等功能的RESTful API接口。

## 技术栈

- **FastAPI**: 现代、快速的Python Web框架
- **Uvicorn**: ASGI服务器，用于运行FastAPI应用
- **Pydantic**: 数据验证和序列化
- **SQLAlchemy**: 数据库ORM（预留）
- **Redis**: 缓存和消息队列（预留）
- **Celery**: 异步任务处理（预留）

## 项目结构

```
backend/
├── main.py              # 主应用文件
├── requirements.txt     # Python依赖包
├── README.md           # 项目说明
├── .env               # 环境变量（需要创建）
└── app/               # 应用模块（预留）
    ├── models/        # 数据模型
    ├── routes/        # API路由
    ├── services/      # 业务逻辑
    └── utils/         # 工具函数
```

## 安装和运行

### 1. 安装Python依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 运行开发服务器

```bash
python main.py
```

或者使用uvicorn直接运行：

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 3. 访问API文档

启动服务器后，可以访问以下地址：

- **API文档**: http://localhost:8000/docs
- **ReDoc文档**: http://localhost:8000/redoc
- **健康检查**: http://localhost:8000/api/health

## API接口说明

### 基础接口

- `GET /` - 根路径，返回API信息
- `GET /api/health` - 健康检查

### 仪表板接口

- `GET /api/dashboard/stats` - 获取仪表板统计数据
- `GET /api/devices` - 获取所有设备状态
- `GET /api/devices/{device_id}` - 获取单个设备状态

### 智能问答接口

- `POST /api/qa/chat` - 智能问答聊天

### 监控接口

- `GET /api/monitor/cameras` - 获取监控摄像头列表

### 数据分析接口

- `GET /api/analytics/energy` - 获取能源消耗数据
- `GET /api/analytics/production` - 获取生产数据

## 数据模型

### DeviceStatus (设备状态)
```python
{
    "id": 1,
    "name": "设备1",
    "status": "healthy",  # healthy, warning, danger
    "health": 95,         # 0-100
    "temperature": 45.2,
    "pressure": 2.1,
    "last_update": "2024-01-01T12:00:00"
}
```

### ChatMessage (聊天消息)
```python
{
    "id": 1,
    "type": "user",       # user, assistant
    "text": "设备故障怎么办？",
    "time": "12:00",
    "is_typing": false
}
```

## 开发说明

### 1. 添加新的API接口

在 `main.py` 中添加新的路由函数：

```python
@app.get("/api/new-endpoint")
async def new_endpoint():
    return {"message": "新接口"}
```

### 2. 数据验证

使用Pydantic模型进行数据验证：

```python
class NewModel(BaseModel):
    name: str
    value: int
```

### 3. 错误处理

使用HTTPException抛出错误：

```python
from fastapi import HTTPException

@app.get("/api/items/{item_id}")
async def get_item(item_id: int):
    if item_id not in items:
        raise HTTPException(status_code=404, detail="项目未找到")
    return items[item_id]
```

## 部署说明

### 生产环境部署

1. 创建 `.env` 文件配置环境变量
2. 使用Gunicorn或Uvicorn作为WSGI服务器
3. 配置Nginx作为反向代理
4. 设置数据库连接（PostgreSQL/MySQL）

### Docker部署

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 注意事项

1. 当前使用模拟数据，生产环境需要连接真实数据库
2. CORS配置允许前端访问，生产环境需要限制允许的域名
3. 建议添加身份验证和授权机制
4. 考虑添加API限流和日志记录

## 联系方式

如有问题，请联系开发团队。
