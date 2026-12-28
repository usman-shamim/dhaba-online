# Spec: Milestone 2 - Pydantic Schemas

- Feature: 02 Schemas (request/response validation)
- Status: Done
<!-- Draft = being written. Checked = you checked it against the brief. Done = merged. -->

> A spec says WHAT and WHY. Do not write code, file names or libraries here.

## 1. Goal
Define the public data shapes for the API. Schemas validate incoming data and control what goes out, so bad input fails early and secrets/internal fields never leak.

## 2. User stories
- As a customer, I want my username cleaned and checked, so that small typing differences don't create bad accounts.
- As a customer, I want clear validation when an order is malformed, so that I can fix it.
- As the system, I want responses to expose only safe fields, so that passwords/hashes/internal IDs are never returned.

## 3. Rules
- R1: `UserCreate` accepts `username` (3-20 chars, only `a-z`, `0-9`, `_`) and `password` (8-64 chars). Before pattern checks, username is trimmed and lowercased (e.g. `"  Sara_1 "` -> `"sara_1"`).
- R2: `UserPublic` exposes only `id`, `username`, `role` and can be built from database objects.
- R3: `Token` contains `access_token` (text) and `token_type` (text, default `"bearer"`).
- R4: `DishPublic` exposes only `id`, `name`, `price`, `spicy` (no availability) and can be built from database objects.
- R5: `MenuFilter` allows optional `max_price` (>=1), `spicy` (bool), `search` (max 30 chars). Unknown query parameters are rejected.
- R6: `OrderItemIn` requires `dish_id` (>=1) and `quantity` (1-20, default 1).
- R7: `OrderCreate` requires `items` (1-10 `OrderItemIn`) and `address` (10-200 chars, trimmed before validation). `note` is optional text up to 200 chars (default none). The same `dish_id` appearing twice is rejected with an error mentioning "only once".
- R8: `OrderItemPublic` exposes `dish_id`, `dish_name`, `quantity`, `unit_price`, `line_total` from database objects.
- R9: `OrderPublic` exposes `id`, `status`, `total`, `address`, `note`, `delivery_minutes`, `created_at`, `items`; built from database objects. It includes computed `item_count` = sum of item quantities. It does not expose `user_id`.
- R10: `StatusEvent` contains `order_id`, `status` (known order status only), and optional `delivery_minutes` (default none).
- R11: `CookStarted` contains `waiting` (whole number). `SalesReport` contains `orders`, `by_status` (status->count), `revenue`, `best_seller` (text or none).

## 4. Acceptance criteria
- R1-a: Given username `"  Sara_1 "`, when validated, then username becomes `"sara_1"`.
- R1-b: Given username `"ab"` / `"sara khan"` / `"sara!"` / 21-char name, when validated, then validation fails.
- R1-c: Given password shorter than 8 or longer than 64, when validated, then validation fails.
- R2-a: Given a user-like object with `password_hash`, when converted to `UserPublic`, then output is only `id, username, role`.
- R4-a: Given a dish object, when converted to `DishPublic`, then `available` is not present.
- R5-a: Given `{"max_price":"300","spicy":"true"}`, when validated as `MenuFilter`, then values are `300` and `True`.
- R5-b: Given `max_price=0` or unknown field `colour`, when validated, then validation fails.
- R6-a: Given quantity 0, 21, or -1, when validated, then validation fails.
- R7-a: Given address with surrounding spaces, when validated, then address is trimmed.
- R7-b: Given empty items or 11 items, when validated, then validation fails.
- R7-c: Given the same `dish_id` twice, when validated, then validation fails with "only once".
- R7-d: Given address shorter than 10 chars or note longer than 200 chars, when validated, then validation fails.
- R9-a: Given an order object with item objects, when converted to `OrderPublic`, then `item_count` is sum of quantities and `user_id` is absent.
- R10-a: Given status `"cooking"`, when validated, then accepted; given `"lost"`, then validation fails.

## 5. Edge cases
- Username cleaning happens before pattern validation.
- Address cleaning happens before length validation.
- `quantity` defaults to 1 when omitted.
- `note` and `delivery_minutes` default to none.
- `OrderPublic` must compute `item_count` from items, not trust input.
- Extra/unknown menu filter keys must be rejected (not ignored).

## 6. Not included
- Database lookups (dish existence, ownership) — handled in routers/services.
- Password hashing or token creation.
- Any route/HTTP behavior.

## 7. Questions and client answers
| Question | Client's answer |
|---|---|
| Are tests the source of truth for exact behavior? | Yes; do not weaken or change tests. |

## 8. Change log
- v1 (2026-12-28): milestone 2 schema spec from tests/test_2_schemas.py and TODOs.
