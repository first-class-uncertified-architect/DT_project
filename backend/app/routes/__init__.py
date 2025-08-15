# API路由包
from .dashboard import router as dashboard_router
from .devices import router as devices_router
from .qa import router as qa_router
from .monitor import router as monitor_router
from .analytics import router as analytics_router

__all__ = [
    'dashboard_router',
    'devices_router',
    'qa_router',
    'monitor_router',
    'analytics_router'
]
