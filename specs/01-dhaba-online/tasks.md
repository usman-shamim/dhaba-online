# Tasks: Dhaba Express Online

- Plan: specs/01-dhaba-online/plan.md

> Each task takes 30 minutes or less. Write tests before code. Tick [x] only when the check passes.

- [x] 1 (R1,R2): Settings, DB engine/init/session, middleware, DhabaError handler, `/health` | Files: app/config.py, app/database.py, app/main.py | Done when: `uv run pytest tests/test_1_setup.py -x` passes (7 passed)
- [x] 2 (R3,R4,R5,R8,R14): Pydantic schemas (users, menu filter, orders, status/report models) | Files: app/schemas.py | Done when: `uv run pytest tests/test_2_schemas.py -x` passes
- [x] 3 (R5): Menu endpoints with filters and 404/422 behavior | Files: app/routers/menu.py | Done when: `uv run pytest tests/test_3_menu.py -x` passes
- [x] 4 (R3,R4,R6,R7): Password hashing, JWT auth, staff seed, register/token/me | Files: app/security.py, app/routers/auth.py | Done when: `uv run pytest tests/test_4_auth.py -x` passes
- [x] 5 (R8,R9,R10): Order place/list/get/cancel with ownership and atomic cancel | Files: app/routers/orders.py | Done when: `uv run pytest tests/test_5_orders.py -x` passes
- [x] 6 (R11,R12,R13): Weather, payment retry/timeout, kitchen TaskGroup+semaphore, cook endpoint | Files: app/services.py, app/kitchen.py, app/routers/kitchen.py | Done when: `uv run pytest tests/test_6_kitchen.py -x` passes
- [x] 7 (R14): SSE order events and staff sales report | Files: app/routers/orders.py, app/routers/reports.py | Done when: `uv run pytest tests/test_7_live.py -x` passes
- [ ] 8: Full run + spec status update | Files: specs/01-dhaba-online/spec.md | Done when: `uv run pytest` is green and spec status set to Done