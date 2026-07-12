from .auth import router as auth_router
from .main_routes import router as main_router
from .health import router as health_router

__all__ = ["auth_router", "main_router", "health_router"]
