
from fastapi import FastAPI

from it_asset_management.exception_handlers import (
    register_exception_handlers,
)
from it_asset_management.routers.asset import router as asset_router
from it_asset_management.routers.assignment import router as assignment_router
from it_asset_management.routers.employee import router as employee_router
from it_asset_management.routers.user import router as user_router

app = FastAPI(
    title="IT Asset Management API",
    description="REST API for managing IT assets, employees, and assignments.",
    version="1.0.0",
)

register_exception_handlers(app)


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    """Check whether the API is running."""
    return {"status": "healthy"}


app.include_router(asset_router)
app.include_router(employee_router)
app.include_router(assignment_router)
app.include_router(user_router)
