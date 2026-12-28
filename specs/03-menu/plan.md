# Plan: Milestone 3 - Menu

- Spec: specs/03-menu/spec.md

## 1. Approach
Use SQLModel query over `Dish`, apply only-provided filters, order by name, return `DishPublic`. For detail, fetch by id and reject missing/unavailable.

## 2. Files
| File | New or changed | What it does |
|---|---|---|
| app/routers/menu.py | Changed | Menu list/detail routes. |

## 3. Data
Reads `Dish` rows; returns `DishPublic` shape.

## 4. Functions
| Function | Input | Output | Rules |
|---|---|---|---|
| read_menu | MenuFilter, session | list[DishPublic] | R1-R3 |
| read_dish | dish_id, session | DishPublic | R4 |

## 5. Screens
Menu cards in existing static page.

## 6. Test plan
| Test name | Checks criterion | Test file |
|---|---|---|
| test_menu_* / test_filter_* / test_one_dish / test_missing_dish_is_404 | R1-R4 | tests/test_3_menu.py |

## 7. Risks
- Leaking unavailable dishes -> filter `available == True` in both endpoints.
