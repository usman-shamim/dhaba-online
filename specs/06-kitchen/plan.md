# Plan: Milestone 6 - Kitchen

- Spec: specs/06-kitchen/spec.md

## 1. Approach
Use services for weather/payment, kitchen for orchestration, router for staff trigger/background task. Keep DB writes in small helper functions with fresh sessions.

## 2. Files
| File | New or changed | What it does |
|---|---|---|
| app/services.py | Changed | weather client, delivery minutes, retry+timeout payment. |
| app/kitchen.py | Changed | process_order/process_all with TaskGroup+Semaphore. |
| app/routers/kitchen.py | Changed | staff cook endpoint. |

## 3. Data
Order status transitions persisted in DB; delivery_minutes saved on delivery.

## 4. Functions
| Function | Input | Output | Rules |
|---|---|---|---|
| weather_client/delivery_minutes | client/settings | client/int | R3 |
| take_payment | order_id, amount | receipt | R4 |
| claim_waiting_orders/set_status/process_order/process_all | ids/client | claimed/None | R2,R5,R6 |
| start_cooking | staff, client, bg tasks | CookStarted | R1 |

## 5. Screens
Staff kitchen card/button in existing static page.

## 6. Test plan
| Test name | Checks criterion | Test file |
|---|---|---|
| weather/payment/kitchen tests | R1-R6 | tests/test_6_kitchen.py |

## 7. Risks
- TaskGroup cancellation -> catch PaymentFailed per order.
- Double-cook -> atomic SQL claim.
