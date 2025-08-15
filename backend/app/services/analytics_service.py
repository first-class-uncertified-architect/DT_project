from typing import List
from ..models.analytics import EnergyData, ProductionData

class AnalyticsService:
    """数据分析服务"""
    
    def __init__(self):
        # 模拟历史数据
        self._energy_trend = [1200, 1250, 1300, 1280, 1250, 1270, 1250.5]
        self._production_trend = [1200, 1250, 1300, 1280, 1250, 1270, 1250]
    
    def get_energy_data(self) -> EnergyData:
        """获取能源消耗数据"""
        return EnergyData(
            current=1250.5,
            daily=28500.0,
            monthly=850000.0,
            trend=self._energy_trend
        )
    
    def get_production_data(self) -> ProductionData:
        """获取生产数据"""
        return ProductionData(
            today=1250,
            weekly=8750,
            monthly=35000,
            efficiency=92.5,
            trend=self._production_trend
        )
    
    def update_energy_trend(self, new_value: float):
        """更新能源消耗趋势"""
        self._energy_trend.append(new_value)
        if len(self._energy_trend) > 30:  # 保持最近30天数据
            self._energy_trend.pop(0)
    
    def update_production_trend(self, new_value: int):
        """更新生产趋势"""
        self._production_trend.append(new_value)
        if len(self._production_trend) > 30:  # 保持最近30天数据
            self._production_trend.pop(0)
    
    def calculate_efficiency(self, actual: int, target: int) -> float:
        """计算生产效率"""
        if target == 0:
            return 0.0
        return round((actual / target) * 100, 2)
    
    def get_trend_analysis(self, data: List[float]) -> dict:
        """分析趋势数据"""
        if not data:
            return {"trend": "stable", "change": 0.0}
        
        if len(data) < 2:
            return {"trend": "stable", "change": 0.0}
        
        # 计算变化率
        current = data[-1]
        previous = data[-2]
        change = ((current - previous) / previous) * 100 if previous != 0 else 0
        
        # 判断趋势
        if change > 5:
            trend = "increasing"
        elif change < -5:
            trend = "decreasing"
        else:
            trend = "stable"
        
        return {
            "trend": trend,
            "change": round(change, 2),
            "current": current,
            "previous": previous
        }
