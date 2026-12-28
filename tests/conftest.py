"""Test set-up. READY: do not change this file.

The tests use their own temporary database, a fake weather API and a payment
company that never fails, so they are fast and give the same result every time.
"""

import os
import tempfile
from pathlib import Path

import httpx2
import pytest

TMP = Path(tempfile.mkdtemp(prefix="dhaba-tests-"))
os.environ.update({
    "DATABASE_URL": f"sqlite:///{TMP / 'test.db'}",
    "SECRET_KEY": "test-secret-key-that-is-long-enough-0123456789abcdef",
    "STAFF_USERNAME": "owner",
    "STAFF_PASSWORD": "owner-pass-123",
    "TOKEN_MINUTES": "30",
    "STOVES": "2",
    "COOK_SECONDS": "0",
    "PAYMENT_TIMEOUT": "0.2",
    "PAYMENT_FAIL_RATE": "0",
    "PAYMENT_MAX_DELAY": "0",
    "POLL_SECONDS": "0.01",
    "EVENTS_MAX_SECONDS": "5",
})


@pytest.fixture
def weather():
    """Change it inside a test, for example: weather["rain"] = 2.0"""
    return {"rain": 0.0, "status": 200}


@pytest.fixture
def client(weather):
    """A test client with a fresh database and a fake weather API."""
    from fastapi.testclient import TestClient
    from sqlmodel import SQLModel

    from app.database import engine
    from app.main import app
    from app.services import weather_client

    SQLModel.metadata.drop_all(engine)  # start every test with an empty database

    async def fake_weather_client():
        def answer(request):
            return httpx2.Response(weather["status"], json={"current": {"rain": weather["rain"]}})

        async with httpx2.AsyncClient(transport=httpx2.MockTransport(answer)) as fake:
            yield fake

    app.dependency_overrides[weather_client] = fake_weather_client
    with TestClient(app) as test_client:  # "with" runs the lifespan dependencies
        yield test_client
    app.dependency_overrides.clear()
