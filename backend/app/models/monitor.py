from pydantic import BaseModel
from typing import Optional

class Camera(BaseModel):
    """摄像头数据模型"""
    id: int
    name: str
    status: str  # online, offline
    url: str
    location: Optional[str] = None
    description: Optional[str] = None

class CameraCreate(BaseModel):
    """创建摄像头请求模型"""
    name: str
    url: str
    location: Optional[str] = None
    description: Optional[str] = None

class CameraUpdate(BaseModel):
    """更新摄像头请求模型"""
    name: Optional[str] = None
    url: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
