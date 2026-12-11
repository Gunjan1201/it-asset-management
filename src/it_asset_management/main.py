from fastapi import FastAPI

from it_asset_management.exception_handlers import (
    register_exception_handlers,
)
from it_asset_management.logging_config import configure_logging
from it_asset_management.middleware import request_logging_middleware
from it_asset_management.routers.asset import router as asset_router
from it_asset_management.routers.assignment import router as assignment_router
from it_asset_management.routers.employee import router as employee_router
from it_asset_management.routers.external_api import router as external_api_router
from it_asset_management.routers.user import router as user_router
from fastapi.middleware.cors import CORSMiddleware

configure_logging()

app = FastAPI(
    title="IT Asset Management API",
    description="REST API for managing IT assets, employees, and assignments.",
    version="1.0.0",
)

app.middleware("http")(request_logging_middleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://it-asset-management-frontend.netlify.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


register_exception_handlers(app)


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    """Check whether the API is running."""
    return {"status": "healthy"}

@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "Welcome to the IT Asset Management API",
        "status": "running",
        "docs": "/docs",
        "health": "/health",
    }


app.include_router(asset_router)
app.include_router(employee_router)
app.include_router(assignment_router)
app.include_router(user_router)
app.include_router(external_api_router)
