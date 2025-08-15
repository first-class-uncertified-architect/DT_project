from pydantic import BaseModel
from typing import List

class EnergyData(BaseModel):
    """能源消耗数据模型"""
    current: float
    daily: float
    monthly: float
    trend: List[float]

class ProductionData(BaseModel):
    """生产数据模型"""
    today: int
    weekly: int
    monthly: int
    efficiency: float
    trend: List[int]

class DashboardStats(BaseModel):
    """仪表板统计数据模型"""
    total_devices: int
    healthy_devices: int
    warning_devices: int
    danger_devices: int
    overall_health: float
