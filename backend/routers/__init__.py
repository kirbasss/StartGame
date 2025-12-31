from .games import router as games_router
from .users import router as users_router
from .reports import router as reports_router

__all__ = ["games_router", "users_router", "reports_router"]