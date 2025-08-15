from fastapi import APIRouter, HTTPException
from ..models.analytics import EnergyData, ProductionData
from ..services.analytics_service import AnalyticsService

router = APIRouter(prefix="/api/analytics", tags=["数据分析"])

# 创建服务实例
analytics_service = AnalyticsService()

@router.get("/energy", response_model=EnergyData)
async def get_energy_data():
    """获取能源消耗数据"""
    try:
        return analytics_service.get_energy_data()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取能源数据失败: {str(e)}")

@router.get("/production", response_model=ProductionData)
async def get_production_data():
    """获取生产数据"""
    try:
        return analytics_service.get_production_data()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取生产数据失败: {str(e)}")

@router.post("/energy/update")
async def update_energy_data(value: float):
    """更新能源消耗数据"""
    try:
        analytics_service.update_energy_trend(value)
        return {"message": "能源数据更新成功", "value": value}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新能源数据失败: {str(e)}")

@router.post("/production/update")
async def update_production_data(value: int):
    """更新生产数据"""
    try:
        analytics_service.update_production_trend(value)
        return {"message": "生产数据更新成功", "value": value}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新生产数据失败: {str(e)}")

@router.get("/efficiency")
async def calculate_efficiency(actual: int, target: int):
    """计算生产效率"""
    try:
        efficiency = analytics_service.calculate_efficiency(actual, target)
        return {
            "actual": actual,
            "target": target,
            "efficiency": efficiency,
            "status": "excellent" if efficiency >= 90 else "good" if efficiency >= 80 else "warning" if efficiency >= 60 else "critical"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"计算效率失败: {str(e)}")

@router.get("/trend/energy")
async def get_energy_trend_analysis():
    """获取能源趋势分析"""
    try:
        energy_data = analytics_service.get_energy_data()
        trend_analysis = analytics_service.get_trend_analysis(energy_data.trend)
        return {
            "data": energy_data.trend,
            "analysis": trend_analysis,
            "current_value": energy_data.current
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取能源趋势分析失败: {str(e)}")

@router.get("/trend/production")
async def get_production_trend_analysis():
    """获取生产趋势分析"""
    try:
        production_data = analytics_service.get_production_data()
        trend_analysis = analytics_service.get_trend_analysis(production_data.trend)
        return {
            "data": production_data.trend,
            "analysis": trend_analysis,
            "current_value": production_data.today
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取生产趋势分析失败: {str(e)}")

@router.get("/summary")
async def get_analytics_summary():
    """获取数据分析摘要"""
    try:
        energy_data = analytics_service.get_energy_data()
        production_data = analytics_service.get_production_data()
        
        energy_trend = analytics_service.get_trend_analysis(energy_data.trend)
        production_trend = analytics_service.get_trend_analysis(production_data.trend)
        
        return {
            "energy": {
                "current": energy_data.current,
                "trend": energy_trend["trend"],
                "change": energy_trend["change"]
            },
            "production": {
                "today": production_data.today,
                "efficiency": production_data.efficiency,
                "trend": production_trend["trend"],
                "change": production_trend["change"]
            },
            "overall_status": "good" if production_data.efficiency >= 80 else "warning"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取分析摘要失败: {str(e)}")
