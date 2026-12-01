from fastapi import APIRouter

from app.api.routes.eligibility import router as eligibility_router
from app.api.routes.health import router as health_router
from app.api.routes.schemes import router as schemes_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(schemes_router, prefix="/api/v1")
api_router.include_router(eligibility_router, prefix="/api/v1")
