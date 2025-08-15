from fastapi import APIRouter, HTTPException
from typing import List
from ..models.device import DeviceStatus, DeviceCreate, DeviceUpdate
from ..services.device_service import DeviceService

router = APIRouter(prefix="/api/devices", tags=["设备管理"])

# 创建服务实例
device_service = DeviceService()

@router.get("/", response_model=List[DeviceStatus])
async def get_devices():
    """获取所有设备状态"""
    try:
        return device_service.get_all_devices()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取设备列表失败: {str(e)}")

@router.get("/{device_id}", response_model=DeviceStatus)
async def get_device(device_id: int):
    """获取单个设备状态"""
    try:
        device = device_service.get_device_by_id(device_id)
        if not device:
            raise HTTPException(status_code=404, detail="设备未找到")
        return device
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取设备信息失败: {str(e)}")

@router.post("/", response_model=DeviceStatus)
async def create_device(device_data: DeviceCreate):
    """创建设备"""
    try:
        return device_service.create_device(device_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建设备失败: {str(e)}")

@router.put("/{device_id}", response_model=DeviceStatus)
async def update_device(device_id: int, device_data: DeviceUpdate):
    """更新设备"""
    try:
        device = device_service.update_device(device_id, device_data)
        if not device:
            raise HTTPException(status_code=404, detail="设备未找到")
        return device
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新设备失败: {str(e)}")

@router.delete("/{device_id}")
async def delete_device(device_id: int):
    """删除设备"""
    try:
        success = device_service.delete_device(device_id)
        if not success:
            raise HTTPException(status_code=404, detail="设备未找到")
        return {"message": "设备删除成功"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除设备失败: {str(e)}")

@router.get("/{device_id}/status")
async def get_device_status(device_id: int):
    """获取设备详细状态"""
    try:
        device = device_service.get_device_by_id(device_id)
        if not device:
            raise HTTPException(status_code=404, detail="设备未找到")
        
        # 根据健康度判断状态
        if device.health >= 80:
            status_level = "excellent"
        elif device.health >= 60:
            status_level = "good"
        elif device.health >= 40:
            status_level = "warning"
        else:
            status_level = "critical"
        
        return {
            "device_id": device.id,
            "name": device.name,
            "health": device.health,
            "status": device.status,
            "status_level": status_level,
            "temperature": device.temperature,
            "pressure": device.pressure,
            "last_update": device.last_update
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取设备状态失败: {str(e)}")
