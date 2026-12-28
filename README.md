# Dhaba Express Online

Dhaba Express goes online. You turn the restaurant from the Python course into a real **FastAPI** app:

- customers register, log in, see the menu, order several dishes, and cancel
- staff start the kitchen: payment, two stoves, delivery time from the live weather
- customers watch their order change **live** on a web page
- staff see a sales report

The web page is **ready** (`app/static`). You build the API behind it. **67 ready tests** tell you when each part works.

## 1. Set up (15 minutes)

```bash
uv sync                      # installs FastAPI, SQLModel, PyJWT, pwdlib and pytest
cp .env.example .env         # Windows: copy .env.example .env
uv run python -c "import secrets; print(secrets.token_hex(32))"
```

Paste the long text from the last command into `.env` as `SECRET_KEY`. Change `STAFF_PASSWORD` too.

Run the app (after Milestone 1 it starts):

```bash
uv run fastapi dev
```

- API docs: http://127.0.0.1:8000/docs
- Web page: http://127.0.0.1:8000

## 2. The files

| File | Ready or yours | Milestone |
|---|---|---|
| `models.py`, `errors.py`, `logs.py`, `retry.py`, `payment_company.py`, `static/` | Ready: read them first | |
| `config.py`, `database.py`, `main.py` | Yours | 1 |
| `schemas.py` | Yours | 2 |
| `routers/menu.py` | Yours | 3 |
| `security.py`, `routers/auth.py` | Yours | 4 |
| `routers/orders.py` | Yours | 5 and 7 |
| `services.py`, `kitchen.py`, `routers/kitchen.py` | Yours (kitchen.py has 3 ready helpers) | 6 |
| `routers/reports.py` | Yours | 7 |
| `tests/` | Ready: do not change them | |

Every file you write has **TODO** comments that say what to do, with a link to the docs.

## 3. Seven milestones

Do them in order. A milestone is done when its tests pass.

| # | What you build | Test |
|---|---|---|
| 1 | Settings, database, start-up, middleware, error handler, `/health` | `uv run pytest tests/test_1_setup.py -x` |
| 2 | Pydantic schemas: what comes in, what goes out | `uv run pytest tests/test_2_schemas.py -x` |
| 3 | `GET /menu` with filters, `GET /menu/{dish_id}` | `uv run pytest tests/test_3_menu.py -x` |
| 4 | Register, log in (JWT), `/auth/me`, staff only | `uv run pytest tests/test_4_auth.py -x` |
| 5 | Place, list, read and cancel orders | `uv run pytest tests/test_5_orders.py -x` |
| 6 | Weather, payment, kitchen in the background | `uv run pytest tests/test_6_kitchen.py -x` |
| 7 | Live status (SSE), sales report | `uv run pytest tests/test_7_live.py -x` |

Everything: `uv run pytest`

Tests of later milestones fail until you write those parts. That is normal.

## 4. Try it like a user

1. Open http://127.0.0.1:8000, register a customer, order something
2. In a private window, log in as the staff account from `.env` and press **Start cooking**
3. Watch the customer's order change: paying, paid, cooking, delivered
4. The payment company fails sometimes, on purpose. Some orders end as **failed**

## 5. Rules

- `.env`, `db/` and `logs/` never go on GitHub (`.gitignore` is ready)
- Only made-up data: no real names, phone numbers or addresses
- Use AI to learn, but you must explain every line of your code without it
- Do not change the tests

## 6. Hand in

- Your GitHub link with a README that says how to run it
- A short video or screenshots: a customer orders, staff cook, the order is delivered
- Your answer sheet, when your lead gives it to you
