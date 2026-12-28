"""Milestone 1: settings, database, health, middleware and the error handler."""

import asyncio
import inspect
import json

import pytest
from pydantic import ValidationError


def test_settings_come_from_the_environment():
    from app.config import get_settings

    settings = get_settings()
    assert settings.secret_key.startswith("test-secret")
    assert settings.stoves == 2 and isinstance(settings.stoves, int)
    assert settings.payment_timeout == 0.2
    assert get_settings() is settings  # @lru_cache: read once, then reuse


def test_settings_refuse_bad_values():
    from app.config import Settings

    with pytest.raises(ValidationError):
        Settings(secret_key="short", staff_password="long-enough-1")
    with pytest.raises(ValidationError):
        Settings(secret_key="x" * 40, staff_password="long-enough-1", stoves=0)


def test_get_session_is_a_dependency_with_yield():
    from app.database import get_session

    assert inspect.isgeneratorfunction(get_session)


def test_start_up_makes_tables_and_saves_the_menu(client):
    from sqlmodel import Session, select

    from app.database import engine
    from app.models import Dish

    with Session(engine) as session:
        names = [dish.name for dish in session.exec(select(Dish)).all()]
    assert len(names) == 8 and "Karahi" in names


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "app": "Dhaba Express Online"}


def test_every_answer_has_a_process_time(client):
    r = client.get("/health")
    assert float(r.headers["X-Process-Time"]) >= 0


def test_dhaba_errors_become_json():
    from app.errors import BadOrder, DhabaError, OrderNotFound
    from app.main import app, dhaba_error_handler

    assert DhabaError in app.exception_handlers
    response = asyncio.run(dhaba_error_handler(None, BadOrder("We do not sell pizza")))
    assert response.status_code == 400
    assert json.loads(response.body) == {"detail": "We do not sell pizza"}
    response = asyncio.run(dhaba_error_handler(None, OrderNotFound()))
    assert response.status_code == 404
    assert json.loads(response.body) == {"detail": "Order not found"}
