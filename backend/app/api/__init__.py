from .goals import router as goals_router
from .allocations import router as allocations_router
from .excel import router as excel_router
from .analytics import router as analytics_router

__all__ = ["goals_router", "allocations_router", "excel_router", "analytics_router"]
