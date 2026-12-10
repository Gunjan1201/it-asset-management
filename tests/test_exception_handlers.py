
import logging

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field
from sqlalchemy.exc import SQLAlchemyError

from it_asset_management.exception_handlers import (
    register_exception_handlers,
)


def create_test_app() -> FastAPI:
    """Create an isolated FastAPI application for exception testing."""

    test_app = FastAPI()

    register_exception_handlers(test_app)

    class ItemCreate(BaseModel):
        name: str = Field(min_length=3)
        quantity: int = Field(gt=0)

    @test_app.get("/http-error")
    def raise_http_error():
        raise HTTPException(
            status_code=404,
            detail="Resource not found.",
        )

    @test_app.post("/items")
    def create_item(item: ItemCreate):
        return item

    @test_app.get("/database-error")
    def raise_database_error():
        raise SQLAlchemyError("Database connection failed.")

    @test_app.get("/unexpected-error")
    def raise_unexpected_error():
        raise RuntimeError("Unexpected internal error.")

    return test_app


def test_http_exception_handler():
    """Verify that HTTP errors use the standard response structure."""

    test_app = create_test_app()

    with TestClient(test_app) as client:
        response = client.get("/http-error")

    assert response.status_code == 404
    assert response.json() == {
        "success": False,
        "error": {
            "message": "Resource not found.",
        },
    }


def test_validation_exception_handler():
    """Verify that invalid request data returns structured validation errors."""

    test_app = create_test_app()

    with TestClient(test_app) as client:
        response = client.post(
            "/items",
            json={
                "name": "PC",
                "quantity": -1,
            },
        )

    assert response.status_code == 422

    response_data = response.json()

    assert response_data["success"] is False
    assert response_data["error"]["message"] == (
        "Request validation failed."
    )
    assert len(response_data["error"]["details"]) == 2


def test_database_exception_handler(caplog):
    """Verify that database errors return a safe response and are logged."""

    test_app = create_test_app()

    with caplog.at_level(logging.ERROR):
        with TestClient(
            test_app,
            raise_server_exceptions=False,
        ) as client:
            response = client.get("/database-error")

    assert response.status_code == 500
    assert response.json() == {
        "success": False,
        "error": {
            "message": "A database error occurred.",
        },
    }

    assert "Database error while processing" in caplog.text


def test_unexpected_exception_handler(caplog):
    """Verify that unexpected errors return a safe response and are logged."""

    test_app = create_test_app()

    with caplog.at_level(logging.ERROR):
        with TestClient(
            test_app,
            raise_server_exceptions=False,
        ) as client:
            response = client.get("/unexpected-error")

    assert response.status_code == 500
    assert response.json() == {
        "success": False,
        "error": {
            "message": "An unexpected server error occurred.",
        },
    }

    assert "Unexpected application error while processing" in caplog.text
