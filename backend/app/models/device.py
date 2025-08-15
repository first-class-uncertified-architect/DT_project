from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class DeviceStatus(BaseModel):
    """设备状态数据模型"""
    id: int
    name: str
    status: str  # healthy, warning, danger
    health: int  # 0-100
    temperature: float
    pressure: float
    last_update: datetime
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class DeviceCreate(BaseModel):
    """创建设备请求模型"""
    name: str
    status: str = "healthy"
    health: int = 100
    temperature: float = 0.0
    pressure: float = 0.0

class DeviceUpdate(BaseModel):
    """更新设备请求模型"""
    name: Optional[str] = None
    status: Optional[str] = None
    health: Optional[int] = None
    temperature: Optional[float] = None
    pressure: Optional[float] = None
