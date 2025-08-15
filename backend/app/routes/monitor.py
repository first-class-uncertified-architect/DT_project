from fastapi import APIRouter, HTTPException
from typing import List
from ..models.monitor import Camera, CameraCreate, CameraUpdate
from ..services.monitor_service import MonitorService

router = APIRouter(prefix="/api/monitor", tags=["监控管理"])

# 创建服务实例
monitor_service = MonitorService()

@router.get("/cameras", response_model=List[Camera])
async def get_cameras():
    """获取监控摄像头列表"""
    try:
        return monitor_service.get_all_cameras()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取摄像头列表失败: {str(e)}")

@router.get("/cameras/{camera_id}", response_model=Camera)
async def get_camera(camera_id: int):
    """获取单个摄像头信息"""
    try:
        camera = monitor_service.get_camera_by_id(camera_id)
        if not camera:
            raise HTTPException(status_code=404, detail="摄像头未找到")
        return camera
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取摄像头信息失败: {str(e)}")

@router.post("/cameras", response_model=Camera)
async def create_camera(camera_data: CameraCreate):
    """创建摄像头"""
    try:
        return monitor_service.create_camera(camera_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建摄像头失败: {str(e)}")

@router.put("/cameras/{camera_id}", response_model=Camera)
async def update_camera(camera_id: int, camera_data: CameraUpdate):
    """更新摄像头"""
    try:
        camera = monitor_service.update_camera(camera_id, camera_data)
        if not camera:
            raise HTTPException(status_code=404, detail="摄像头未找到")
        return camera
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新摄像头失败: {str(e)}")

@router.delete("/cameras/{camera_id}")
async def delete_camera(camera_id: int):
    """删除摄像头"""
    try:
        success = monitor_service.delete_camera(camera_id)
        if not success:
            raise HTTPException(status_code=404, detail="摄像头未找到")
        return {"message": "摄像头删除成功"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除摄像头失败: {str(e)}")

@router.get("/cameras/online", response_model=List[Camera])
async def get_online_cameras():
    """获取在线摄像头"""
    try:
        return monitor_service.get_online_cameras()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取在线摄像头失败: {str(e)}")

@router.get("/cameras/offline", response_model=List[Camera])
async def get_offline_cameras():
    """获取离线摄像头"""
    try:
        return monitor_service.get_offline_cameras()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取离线摄像头失败: {str(e)}")

@router.put("/cameras/{camera_id}/status")
async def update_camera_status(camera_id: int, status: str):
    """更新摄像头状态"""
    try:
        if status not in ["online", "offline"]:
            raise HTTPException(status_code=400, detail="状态必须是 'online' 或 'offline'")
        
        camera = monitor_service.update_camera_status(camera_id, status)
        if not camera:
            raise HTTPException(status_code=404, detail="摄像头未找到")
        return {"message": f"摄像头状态已更新为 {status}", "camera": camera}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新摄像头状态失败: {str(e)}")

@router.get("/cameras/location/{location}", response_model=List[Camera])
async def get_cameras_by_location(location: str):
    """根据位置获取摄像头"""
    try:
        return monitor_service.get_cameras_by_location(location)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"根据位置获取摄像头失败: {str(e)}")
