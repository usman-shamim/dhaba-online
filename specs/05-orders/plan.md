# Plan: Milestone 5 - Orders

- Spec: specs/05-orders/spec.md

## 1. Approach
Use an ownership dependency (`OwnedOrder`) returning 404 on missing/not-owned. Build orders from DB dishes in one query. Cancel with `UPDATE ... WHERE id AND status='placed'`.

## 2. Files
| File | New or changed | What it does |
|---|---|---|
| app/routers/orders.py | Changed | place/list/get/cancel routes + ownership dep. |

## 3. Data
Order + OrderItem rows; totals/line totals computed from Dish DB rows.

## 4. Functions
| Function | Input | Output | Rules |
|---|---|---|---|
| get_owned_order | id,user,session | Order or 404 | R4 |
| place_order | OrderCreate,user,session | OrderPublic | R1-R2 |
| list_orders/read_order/cancel_order | user/session/order | OrderPublic(s) | R3-R5 |

## 5. Screens
Cart/place/list/cancel in existing static page.

## 6. Test plan
| Test name | Checks criterion | Test file |
|---|---|---|
| order placement/list/cancel/ownership tests | R1-R5 | tests/test_5_orders.py |

## 7. Risks
- Price tampering -> ignore client price; use DB dish price.
- Race cancel/cook -> atomic conditional update.
