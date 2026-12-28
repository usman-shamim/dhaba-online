# Dhaba Express Online — Learning Guide

This guide explains what I built, how it works, and what you should know at the end.

## 1. What this project is
A small FastAPI restaurant app:
- Customers register/login, browse menu, place/cancel orders, watch status live.
- Staff starts kitchen and views sales report.
- Data is stored in SQLite via SQLModel.
- Tests (`67`) define the required behavior.

Run:
```bash
cp .env.example .env
# set SECRET_KEY (>=32 chars) and STAFF_PASSWORD (>=8 chars)
uv run fastapi dev
# docs: http://127.0.0.1:8000/docs
# web:  http://127.0.0.1:8000
```

## 2. Request flow (mental model)
Request -> FastAPI route -> dependencies run (settings/session/auth) -> Pydantic validates input -> business logic/DB -> Pydantic shapes output -> JSON response.
Middleware wraps every request to add `X-Process-Time` and logs.

## 3. Milestone map (what to know)

### Milestone 1 — Setup (`app/config.py`, `app/database.py`, `app/main.py`)
- `BaseSettings` reads `.env`; `Field(...)` validates config (secret length, ranges).
- One SQLModel `engine`; SQLite needs `check_same_thread=False` for FastAPI.
- `init_db()` (lifespan dep) creates DB folder/tables and seeds menu once.
- `get_session()` uses `yield` for one session per request, always closed.
- Middleware adds `X-Process-Time`; exception handler maps `DhabaError` to `{"detail": ...}`.

### Milestone 2 — Schemas (`app/schemas.py`)
- Schemas are the API border: validate input, shape output.
- `@field_validator(..., mode="before")` cleans data before checks (username lower/strip, address strip).
- `ConfigDict(from_attributes=True)` builds responses from ORM objects.
- Never expose secrets/internal fields (`password_hash`, `user_id`, dish `available`).
- `extra="forbid"` rejects unknown query params.
- `@computed_field item_count` is calculated, not trusted from client.

### Milestone 3 — Menu (`app/routers/menu.py`)
- List only `available` dishes, ordered by name.
- Apply filters only when provided (`max_price`, `spicy`, `search` with `icontains`).
- Return 404 for missing/unavailable dish; 422 for invalid path/query.

### Milestone 4 — Auth (`app/security.py`, `app/routers/auth.py`)
- Hash passwords with `pwdlib` Argon2; never store plain passwords.
- `authenticate()` verifies dummy hash when user missing (same timing shape).
- JWT (`pyjwt`) contains `sub` and `exp`, signed with `SECRET_KEY`.
- `get_current_user` -> 401 on bad/missing/expired token. `require_staff` -> 403.
- OAuth2 login uses form data (`OAuth2PasswordRequestForm`), not JSON.
- Staff account seeded from env at startup.

### Milestone 5 — Orders (`app/routers/orders.py`)
- Ownership dependency: only owner/staff can access; strangers get 404 (not 403).
- Place order: load dishes in one query; reject unknown/sold-out.
- Price/total come from DB dish rows (ignore client price).
- List own orders newest-first with `status/limit/offset`.
- Cancel uses atomic SQL update `WHERE id=... AND status='placed'` -> prevents race with kitchen.

### Milestone 6 — Kitchen (`app/services.py`, `app/kitchen.py`, `app/routers/kitchen.py`)
- `weather_client` is a lifespan dependency (one shared AsyncClient).
- `delivery_minutes`: rain>0 => 50 else 30; any weather/parse error => 30.
- `take_payment` has `@retry(times=3, on=PaymentFailed)` and `asyncio.timeout`.
- `process_order`: paying->paid->cooking->delivered; catches `PaymentFailed` and marks only that order failed.
- `process_all`: gets delivery time once, uses `TaskGroup` for concurrency and `Semaphore(stoves)` to limit cooking.
- `/kitchen/cook` is staff-only, returns `202` immediately, work runs via `BackgroundTasks`.

### Milestone 7 — Live + Report (`app/routers/orders.py`, `app/routers/reports.py`)
- SSE endpoint streams `ServerSentEvent` when status changes; ends on final status.
- Status is re-read in a fresh session per poll (`current_status`) to see committed updates.
- Sales report: staff-only; counts by status, revenue only for delivered orders, best seller by delivered quantity.

## 4. Security rules to remember
- Validate input (Pydantic) at the boundary.
- Hash passwords; never expose hashes/secrets.
- Use signed, expiring tokens.
- 401 = not authenticated, 403 = authenticated but not allowed.
- Return 404 for other users' resources to avoid leaking existence.
- Keep secrets in `.env` (never commit).

## 5. Async/background rules to remember
- Use `async def` when awaiting async work (`httpx`, asyncio sleep/timeout/task group).
- Background task returns response first; work continues after.
- Bound external calls with timeouts.
- Catch per-task expected failures (`PaymentFailed`) so one order doesn't cancel others.

## 6. Files you should be able to explain
- `app/config.py` — settings/validation
- `app/database.py` — engine/session/init/seed
- `app/main.py` — app wiring, middleware, error handler
- `app/schemas.py` — validation and safe output
- `app/security.py` — hashing/JWT/deps
- `app/routers/*.py` — endpoint behavior
- `app/services.py` + `app/kitchen.py` — weather/payment/concurrency

## 7. Test evidence (this workspace)
All tests pass:
```bash
uv run pytest -q
# 67 passed
```

## 8. Common bugs this project teaches you to avoid
- Trusting client price/total (always use DB).
- Leaking data (return public schemas only).
- Wrong status codes (400/401/403/404/409/422/202).
- Race conditions (atomic conditional updates).
- Blocking/fragile external calls (timeout + retry + fallback).
