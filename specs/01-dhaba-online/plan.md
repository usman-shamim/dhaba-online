# Plan: Dhaba Express Online

- Spec: specs/01-dhaba-online/spec.md

> A plan says HOW. Do not add new rules here. If a rule is missing, add it to the spec first.

## 1. Approach
Build in the 7 milestone order defined by tests. Reuse existing models/errors/retry/payment/static files. Keep handlers thin: schemas validate input/output, dependencies provide session/current user/staff/weather client, services/kitchen own external calls and background cooking. Verify each milestone with its test file before moving on.

## 2. Files
| File | New or changed | What it does |
|---|---|---|
| specs/_templates/* | New (copied) | Spec/plan/tasks templates. |
| specs/01-dhaba-online/spec.md | New | Feature rules and acceptance criteria. |
| specs/01-dhaba-online/plan.md | New | Implementation plan. |
| specs/01-dhaba-online/tasks.md | New | Milestone task checklist. |
| app/config.py | Changed | Load/validate settings from env. |
| app/database.py | Changed | Engine, init_db, per-request session dependency. |
| app/main.py | Changed | App, middleware, error handler, health, router wiring. |
| app/schemas.py | Changed | Pydantic request/response models. |
| app/routers/menu.py | Changed | Menu list/detail endpoints. |
| app/security.py | Changed | Password hashing, JWT, auth dependencies, staff seed. |
| app/routers/auth.py | Changed | Register/login/me endpoints. |
| app/routers/orders.py | Changed | Order CRUD-lite, cancel, SSE events. |
| app/services.py | Changed | Weather client, delivery minutes, payment with retry/timeout. |
| app/kitchen.py | Changed | Claim/process orders with TaskGroup and stove semaphore. |
| app/routers/kitchen.py | Changed | Staff-only cook trigger (background task). |
| app/routers/reports.py | Changed | Staff sales report. |

## 3. Data
Stored in SQLite via SQLModel tables (already defined):
- User: `{"id":1,"username":"sara","password_hash":"$argon2...","role":"customer"}`
- Dish: `{"id":7,"name":"Karahi","price":1200,"spicy":true,"available":true}`
- Order: `{"id":12,"user_id":1,"status":"placed","total":1360,"address":"House 12...","note":null,"delivery_minutes":null}`
- OrderItem: `{"id":1,"order_id":12,"dish_id":7,"dish_name":"Karahi","quantity":1,"unit_price":1200,"line_total":1200}`

## 4. Functions
| Function | Input | Output | Rules |
|---|---|---|---|
| get_settings/init_db/get_session | env / engine | Settings / None / Session | R1 |
| add_process_time / dhaba_error_handler / health | request/exception/settings | response/JSON/health | R2, R3 |
| UserCreate/OrderCreate/MenuFilter validators | raw request data | validated models | R3,R4,R5,R8 |
| read_menu/read_dish | filters/session/id | DishPublic/list | R5 |
| hash/verify/authenticate/create_access_token/get_current_user/require_staff | creds/token/user | hash/bool/User/str/User | R4,R6,R7 |
| register/login/read_me | body/form/current user | UserPublic/Token | R3,R6,R7 |
| get_owned_order/place/list/read/cancel | user/session/order data | Order/OrderPublic | R8,R9,R10 |
| weather_client/delivery_minutes/take_payment | http client/order | client/minutes/receipt | R12,R13 |
| claim_waiting_orders/process_order/process_all | db rows/client | claimed/side effects | R10,R11,R12 |
| start_cooking/order_events/sales_report | staff/client/session | CookStarted/SSE/SalesReport | R11,R14 |

## 5. Screens
Existing static web page (`app/static`) consumes the API: register/login, menu, place order, live status, staff cook, sales report. No new UI built.

## 6. Test plan
| Test name | Checks criterion | Test file |
|---|---|---|
| test_settings_* / db / health / middleware / handler | R1-R2 | tests/test_1_setup.py |
| schema validation/serialization tests | R3-R5,R8,R14 shape | tests/test_2_schemas.py |
| menu list/filter/detail tests | R5 | tests/test_3_menu.py |
| register/login/me/staff tests | R3,R4,R6,R7 | tests/test_4_auth.py |
| order place/list/read/cancel tests | R8-R10 | tests/test_5_orders.py |
| weather/payment/kitchen tests | R11-R13 | tests/test_6_kitchen.py |
| SSE/report/web page tests | R14 | tests/test_7_live.py |

## 7. Risks
- SQLite concurrency/race bugs -> use atomic status update (`WHERE status='placed'`) and DB-derived prices.
- Payment/weather flakiness -> timeout + retry + safe fallback; catch PaymentFailed per order.
- Leaking data/ownership -> response models exclude secrets; other users get 404.
- Stuck background work -> tests use fast settings; keep cooking async and bounded.