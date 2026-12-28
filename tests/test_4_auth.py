"""Milestone 4: register, log in with a token, and who is calling."""

import jwt
import pytest
from helpers import STAFF_PASSWORD, login, signup


def test_register(client):
    r = client.post("/auth/register", json={"username": "Sara", "password": "chai-lover-99"})
    assert r.status_code == 201
    assert r.json()["username"] == "sara" and r.json()["role"] == "customer"
    assert set(r.json()) == {"id", "username", "role"}  # never the password or its hash


def test_username_taken(client):
    signup(client, "sara")
    r = client.post("/auth/register", json={"username": "sara", "password": "another-pass-1"})
    assert r.status_code == 409 and r.json() == {"detail": "Username already taken"}


def test_register_checks_the_input(client):
    r = client.post("/auth/register", json={"username": "s", "password": "short"})
    assert r.status_code == 422
    assert {error["loc"][-1] for error in r.json()["detail"]} == {"username", "password"}


def test_passwords_are_stored_as_argon2_hashes(client):
    from sqlmodel import Session, select

    from app.database import engine
    from app.models import User

    signup(client, "sara", "chai-lover-99")
    with Session(engine) as session:
        user = session.exec(select(User).where(User.username == "sara")).one()
    assert user.password_hash.startswith("$argon2") and "chai-lover-99" not in user.password_hash


def test_login_gives_a_signed_token(client):
    from app.config import get_settings

    signup(client, "sara", "chai-lover-99")
    r = client.post("/auth/token", data={"username": "sara", "password": "chai-lover-99"})
    assert r.status_code == 200 and r.json()["token_type"] == "bearer"
    payload = jwt.decode(r.json()["access_token"], get_settings().secret_key, algorithms=["HS256"])
    assert payload["sub"] == "sara" and "exp" in payload


def test_wrong_name_and_wrong_password_look_the_same(client):
    signup(client, "sara", "chai-lover-99")
    answers = [
        client.post("/auth/token", data={"username": "sara", "password": "wrong-pass-1"}),
        client.post("/auth/token", data={"username": "nobody", "password": "wrong-pass-1"}),
        client.post("/auth/token", data={"username": "x' OR '1'='1", "password": "x"}),
    ]
    for r in answers:
        assert r.status_code == 401 and r.json() == {"detail": "Incorrect username or password"}


def test_me_needs_a_valid_token(client):
    headers = signup(client, "sara")
    assert client.get("/auth/me", headers=headers).json()["username"] == "sara"
    assert client.get("/auth/me").status_code == 401
    assert client.get("/auth/me", headers={"Authorization": "Bearer not-a-token"}).status_code == 401
    forged = jwt.encode({"sub": "sara"}, "a-different-secret-key-of-40-characters!!", algorithm="HS256")
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {forged}"}).status_code == 401


def test_an_expired_token_is_refused(client):
    from app.security import create_access_token

    signup(client, "sara")
    old = create_access_token("sara", minutes=-1)
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {old}"}).status_code == 401


def test_the_staff_account_comes_from_env(client):
    headers = login(client, "owner", STAFF_PASSWORD)
    assert client.get("/auth/me", headers=headers).json()["role"] == "staff"


def test_require_staff():
    from fastapi import HTTPException

    from app.models import User
    from app.security import require_staff

    with pytest.raises(HTTPException) as info:
        require_staff(User(username="sara", password_hash="x"))
    assert info.value.status_code == 403
    owner = User(username="owner", password_hash="x", role="staff")
    assert require_staff(owner) is owner
