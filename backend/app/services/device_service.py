from datetime import datetime
from typing import List, Optional
from ..models.device import DeviceStatus, DeviceCreate, DeviceUpdate

class DeviceService:
    """设备管理服务"""
    
    def __init__(self):
        # 模拟数据库数据
        self._devices = [
            {
                "id": 1,
                "name": "设备1",
                "status": "healthy",
                "health": 95,
                "temperature": 45.2,
                "pressure": 2.1,
                "last_update": datetime.now()
            },
            {
                "id": 2,
                "name": "设备2", 
                "status": "warning",
                "health": 65,
                "temperature": 78.5,
                "pressure": 3.8,
                "last_update": datetime.now()
            },
            {
                "id": 3,
                "name": "设备3",
                "status": "danger",
                "health": 25,
                "temperature": 95.1,
                "pressure": 5.2,
                "last_update": datetime.now()
            }
        ]
    
    def get_all_devices(self) -> List[DeviceStatus]:
        """获取所有设备"""
        return [DeviceStatus(**device) for device in self._devices]
    
    def get_device_by_id(self, device_id: int) -> Optional[DeviceStatus]:
        """根据ID获取设备"""
        device = next((d for d in self._devices if d["id"] == device_id), None)
        return DeviceStatus(**device) if device else None
    
    def create_device(self, device_data: DeviceCreate) -> DeviceStatus:
        """创建设备"""
        new_id = max(d["id"] for d in self._devices) + 1 if self._devices else 1
        device_dict = {
            "id": new_id,
            **device_data.dict(),
            "last_update": datetime.now()
        }
        self._devices.append(device_dict)
        return DeviceStatus(**device_dict)
    
    def update_device(self, device_id: int, device_data: DeviceUpdate) -> Optional[DeviceStatus]:
        """更新设备"""
        device = next((d for d in self._devices if d["id"] == device_id), None)
        if not device:
            return None
        
        # 只更新提供的字段
        update_data = device_data.dict(exclude_unset=True)
        device.update(update_data)
        device["last_update"] = datetime.now()
        
        return DeviceStatus(**device)
    
    def delete_device(self, device_id: int) -> bool:
        """删除设备"""
        device = next((d for d in self._devices if d["id"] == device_id), None)
        if device:
            self._devices.remove(device)
            return True
        return False
    
    def get_dashboard_stats(self) -> dict:
        """获取仪表板统计数据"""
        total_devices = len(self._devices)
        healthy_devices = len([d for d in self._devices if d["status"] == "healthy"])
        warning_devices = len([d for d in self._devices if d["status"] == "warning"])
        danger_devices = len([d for d in self._devices if d["status"] == "danger"])
        
        return {
            "total_devices": total_devices,
            "healthy_devices": healthy_devices,
            "warning_devices": warning_devices,
            "danger_devices": danger_devices,
            "overall_health": round((healthy_devices / total_devices) * 100, 1) if total_devices > 0 else 0
        }
