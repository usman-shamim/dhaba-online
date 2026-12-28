# Spec: Milestone 3 - Menu

- Feature: 03 Menu
- Status: Done

## 1. Goal
Let anyone browse available dishes and view one dish by id.

## 2. User stories
- As a customer, I want to see today's available menu, so that I can choose dishes.
- As a customer, I want to filter/search dishes, so that I find what I want quickly.

## 3. Rules
- R1: `GET /menu` returns only available dishes, sorted by name.
- R2: Filters: `max_price` (>=1), `spicy` (bool), `search` (case-insensitive name match). Unknown filters rejected.
- R3: Response exposes only public dish fields (no `available`).
- R4: `GET /menu/{dish_id}` returns dish when it exists and is available; else 404 "Dish not found". `dish_id < 1` is 422.

## 4. Acceptance criteria
- R1-a: Given menu, when listed, then Nihari is absent and names are sorted.
- R2-a: Given `max_price=200`/`spicy=true`/`search=KABAB`, when listed, then matching dishes returned.
- R4-a: Given sold-out or missing id, when fetched, then 404.

## 5. Edge cases
- `search` matches case-insensitively.

## 6. Not included
- Menu editing.

## 7. Questions and client answers
| Question | Client's answer |
|---|---|
| Change tests? | No. |

## 8. Change log
- v1 (2026-12-28): implemented; tests pass.
