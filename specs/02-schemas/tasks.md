# Tasks: Milestone 2 - Pydantic Schemas

- Plan: specs/02-schemas/plan.md

> Each task takes 30 minutes or less. Write tests before code. Tick [x] only when the check passes.

- [x] 1 (R1-R3): Add `UserCreate` (clean/lower username, length/pattern, password length), `UserPublic` (from_attributes, safe fields), `Token` | Files: app/schemas.py | Done when: user/token-related schema tests pass
- [x] 2 (R4-R5): Add `DishPublic` and `MenuFilter` (optional filters, limits, `extra="forbid"`) | Files: app/schemas.py | Done when: menu filter + dish public tests pass
- [x] 3 (R6-R8): Add `OrderItemIn`, `OrderCreate` (trim address, 1-10 items, no duplicate dish_id), `OrderItemPublic` | Files: app/schemas.py | Done when: order input validation tests pass
- [x] 4 (R9-R11): Add `OrderPublic` (`item_count` computed, from_attributes), `StatusEvent`, `CookStarted`, `SalesReport` | Files: app/schemas.py | Done when: `uv run pytest tests/test_2_schemas.py -x` passes
- [x] 5: Mark spec/task status after verification | Files: specs/02-schemas/spec.md, specs/02-schemas/tasks.md | Done when: tests green and statuses updated