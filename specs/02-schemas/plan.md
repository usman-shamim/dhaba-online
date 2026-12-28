# Plan: Milestone 2 - Pydantic Schemas

- Spec: specs/02-schemas/spec.md

> A plan says HOW. Do not add new rules here. If a rule is missing, add it to the spec first.

## 1. Approach
Implement all schema classes in `app/schemas.py` using Pydantic models/Field/validators. Keep schemas as data-shape only (no DB calls). Use `from_attributes=True` for models built from ORM rows. Add small validators only where rules require (username normalize, address strip, duplicate dish ids).

## 2. Files
| File | New or changed | What it does |
|---|---|---|
| specs/02-schemas/spec.md | New | Milestone 2 rules/acceptance criteria. |
| specs/02-schemas/plan.md | New | How to implement milestone 2. |
| specs/02-schemas/tasks.md | New | Task checklist. |
| app/schemas.py | Changed | All request/response schemas. |

## 3. Data
Examples (shape only):
- UserCreate in: `{"username":"  Sara_1 ","password":"chai-lover-99"}` -> username becomes `sara_1`
- OrderCreate in: `{"items":[{"dish_id":1,"quantity":2},{"dish_id":7}],"address":"  House 12... ","note":null}`
- OrderPublic out: includes `item_count` (sum qty), nested item lines, no `user_id`, no password/hash.

## 4. Functions
| Function | Input | Output | Rules |
|---|---|---|---|
| UserCreate.username validator | raw username | cleaned username | R1 |
| OrderCreate.address validator | raw address | stripped address | R7 |
| OrderCreate.items validator | item list | item list or error | R7 |
| OrderPublic.item_count | order with items | int sum of quantities | R9 |

## 5. Screens
No screens. API-only data contracts used by later routes and the existing web page.

## 6. Test plan
| Test name | Checks criterion | Test file |
|---|---|---|
| test_username_is_cleaned_before_checking / bad usernames / password length | R1 | tests/test_2_schemas.py |
| test_user_public_never_shows_the_hash | R2,R3 context | tests/test_2_schemas.py |
| test_menu_filter | R5 | tests/test_2_schemas.py |
| test_a_good_order / quantity / items count / same dish twice / address_note_limits | R6,R7 | tests/test_2_schemas.py |
| test_order_public_from_database_objects | R8,R9 | tests/test_2_schemas.py |
| test_only_known_statuses | R10 | tests/test_2_schemas.py |

## 7. Risks
- Validator runs at wrong stage -> username/address must be normalized before checks (`mode="before"`).
- Leaking fields -> only declare allowed public fields; use `from_attributes=True`.
- Wrong computed count -> sum quantities, not number of lines.