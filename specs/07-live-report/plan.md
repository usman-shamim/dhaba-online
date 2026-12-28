# Plan: Milestone 7 - Live Status and Sales Report

- Spec: specs/07-live-report/spec.md

## 1. Approach
Add SSE endpoint in orders router using `EventSourceResponse` and existing `current_status`. Add report aggregation in reports router using `Counter`.

## 2. Files
| File | New or changed | What it does |
|---|---|---|
| app/routers/orders.py | Changed | SSE order events endpoint. |
| app/routers/reports.py | Changed | sales report endpoint. |

## 3. Data
Reads Order/OrderItem rows; emits `StatusEvent`; returns `SalesReport`.

## 4. Functions
| Function | Input | Output | Rules |
|---|---|---|---|
| order_events | owned order | Async SSE events | R1-R2 |
| sales_report | staff, session | SalesReport | R3-R4 |

## 5. Screens
Order status/live refresh and sales report in existing static page.

## 6. Test plan
| Test name | Checks criterion | Test file |
|---|---|---|
| SSE/report/web tests | R1-R4 | tests/test_7_live.py |

## 7. Risks
- Stale reads -> fresh session per poll (`current_status`).
- Wrong revenue/best seller -> filter delivered only.
