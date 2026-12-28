# Spec: Milestone 5 - Orders

- Feature: 05 Orders
- Status: Done

## 1. Goal
Let customers place and manage their own orders safely.

## 2. User stories
- As a customer, I want to place a multi-item order, so that I can buy several dishes.
- As a customer, I want to view/cancel only my orders, so that my data stays private.

## 3. Rules
- R1: Placing an order requires login; dish ids loaded in one query; unknown/sold-out dishes return 400 with specific detail.
- R2: Prices/totals come from DB dishes, never client input.
- R3: List orders returns only current user's orders, newest first; supports status/limit/offset.
- R4: Reading another user's order returns 404 "Order not found" (not 403). Staff may read any.
- R5: Cancel only works for placed orders via atomic update; otherwise 409.

## 4. Acceptance criteria
- R1-a: Given valid items/address, when placed, then 201 with placed status, totals, item lines.
- R2-a: Given client sends fake price/total, when placed, then DB total used.
- R4-a: Given another user's order id, when fetched, then 404.
- R5-a: Given non-placed/cancelled order, when cancel requested, then 409.

## 5. Edge cases
- Duplicate dish rejected by schema; unknown/sold-out by route.
- Cancel race handled by conditional SQL update.

## 6. Not included
- Payment/cooking/status progression.

## 7. Questions and client answers
| Question | Client's answer |
|---|---|
| Change tests? | No. |

## 8. Change log
- v1 (2026-12-28): implemented; tests pass.
