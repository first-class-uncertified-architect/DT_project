from typing import List, Optional
from ..models.monitor import Camera, CameraCreate, CameraUpdate

class MonitorService:
    """监控服务"""
    
    def __init__(self):
        # 模拟摄像头数据
        self._cameras = [
            {
                "id": 1,
                "name": "生产线A",
                "status": "online",
                "url": "rtsp://camera1.example.com/stream",
                "location": "生产车间A区",
                "description": "监控生产线A的运行状态"
            },
            {
                "id": 2,
                "name": "生产线B", 
                "status": "online",
                "url": "rtsp://camera2.example.com/stream",
                "location": "生产车间B区",
                "description": "监控生产线B的运行状态"
            },
            {
                "id": 3,
                "name": "仓库监控",
                "status": "offline",
                "url": "rtsp://camera3.example.com/stream",
                "location": "仓库区域",
                "description": "监控仓库安全和库存状态"
            },
            {
                "id": 4,
                "name": "设备监控",
                "status": "online",
                "url": "rtsp://camera4.example.com/stream",
                "location": "设备区域",
                "description": "监控关键设备运行状态"
            }
        ]
    
    def get_all_cameras(self) -> List[Camera]:
        """获取所有摄像头"""
        return [Camera(**camera) for camera in self._cameras]
    
    def get_camera_by_id(self, camera_id: int) -> Optional[Camera]:
        """根据ID获取摄像头"""
        camera = next((c for c in self._cameras if c["id"] == camera_id), None)
        return Camera(**camera) if camera else None
    
    def create_camera(self, camera_data: CameraCreate) -> Camera:
        """创建摄像头"""
        new_id = max(c["id"] for c in self._cameras) + 1 if self._cameras else 1
        camera_dict = {
            "id": new_id,
            **camera_data.dict(),
            "status": "online"  # 默认在线
        }
        self._cameras.append(camera_dict)
        return Camera(**camera_dict)
    
    def update_camera(self, camera_id: int, camera_data: CameraUpdate) -> Optional[Camera]:
        """更新摄像头"""
        camera = next((c for c in self._cameras if c["id"] == camera_id), None)
        if not camera:
            return None
        
        # 只更新提供的字段
        update_data = camera_data.dict(exclude_unset=True)
        camera.update(update_data)
        
        return Camera(**camera)
    
    def delete_camera(self, camera_id: int) -> bool:
        """删除摄像头"""
        camera = next((c for c in self._cameras if c["id"] == camera_id), None)
        if camera:
            self._cameras.remove(camera)
            return True
        return False
    
    def get_online_cameras(self) -> List[Camera]:
        """获取在线摄像头"""
        return [Camera(**camera) for camera in self._cameras if camera["status"] == "online"]
    
    def get_offline_cameras(self) -> List[Camera]:
        """获取离线摄像头"""
        return [Camera(**camera) for camera in self._cameras if camera["status"] == "offline"]
    
    def update_camera_status(self, camera_id: int, status: str) -> Optional[Camera]:
        """更新摄像头状态"""
        camera = next((c for c in self._cameras if c["id"] == camera_id), None)
        if camera:
            camera["status"] = status
            return Camera(**camera)
        return None
    
    def get_cameras_by_location(self, location: str) -> List[Camera]:
        """根据位置获取摄像头"""
        return [Camera(**camera) for camera in self._cameras if location.lower() in camera["location"].lower()]
