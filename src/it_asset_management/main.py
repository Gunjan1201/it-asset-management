from contextlib import asynccontextmanager

from fastapi import FastAPI

from it_asset_management.database.init_db import initialize_database
from it_asset_management.routers.asset import router as asset_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize application resources during startup."""
    initialize_database()
    yield


app = FastAPI(
    title="IT Asset Management API",
    description=(
        "REST API for managing company IT assets, "
        "including laptops, desktops, monitors, and other equipment."
    ),
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health", tags=["Health"])
def health_check():
    """Check whether the API is running."""
    return {
        "status": "healthy",
        "application": "IT Asset Management API",
    }


app.include_router(asset_router)
