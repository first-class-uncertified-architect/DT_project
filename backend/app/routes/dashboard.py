from fastapi import APIRouter, HTTPException
from ..services.device_service import DeviceService

router = APIRouter(prefix="/api/dashboard", tags=["仪表板"])

# 创建服务实例
device_service = DeviceService()

@router.get("/stats")
async def get_dashboard_stats():
    """获取仪表板统计数据"""
    try:
        return device_service.get_dashboard_stats()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计数据失败: {str(e)}")

@router.get("/health")
async def get_system_health():
    """获取系统健康状态"""
    try:
        stats = device_service.get_dashboard_stats()
        overall_health = stats["overall_health"]
        
        if overall_health >= 80:
            status = "healthy"
        elif overall_health >= 60:
            status = "warning"
        else:
            status = "critical"
        
        return {
            "status": status,
            "overall_health": overall_health,
            "message": f"系统整体健康度: {overall_health}%"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取系统健康状态失败: {str(e)}")
