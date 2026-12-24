"""API routes."""

from api.routes.auth import router as auth_router
from api.routes.users import router as users_router
from api.routes.contracts import router as contracts_router
from api.routes.documents import router as documents_router
from api.routes.scams import router as scams_router
from api.routes.business import router as business_router
from api.routes.reports import router as reports_router
from api.routes.legal import router as legal_router
from api.routes.settings import router as settings_router
from api.routes.quick_checks import router as quick_checks_router

__all__ = [
    "auth_router",
    "users_router",
    "contracts_router",
    "documents_router",
    "scams_router",
    "business_router",
    "reports_router",
    "legal_router",
    "settings_router",
    "quick_checks_router",
]
