# Plan: Milestone 4 - Auth

- Spec: specs/04-auth/spec.md

## 1. Approach
Use pwdlib/Argon2 for hashing, PyJWT for tokens, OAuth2PasswordBearer/RequestForm for login flow. Centralize auth in `security.py`; keep router thin.

## 2. Files
| File | New or changed | What it does |
|---|---|---|
| app/security.py | Changed | Hash/verify/authenticate/JWT/current-user/staff/staff-seed. |
| app/routers/auth.py | Changed | register/token/me routes. |

## 3. Data
User row stores `password_hash` and `role`; token carries `sub` + `exp`.

## 4. Functions
| Function | Input | Output | Rules |
|---|---|---|---|
| hash_password/verify_password | password/hash | hash/bool | R1 |
| authenticate | session, username, password | User/None | R3,R5-edge |
| create_access_token | username, minutes | JWT string | R4 |
| get_current_user/require_staff | token/user | User/User or 401/403 | R4-R6 |
| ensure_staff_account | startup | None | R6 |

## 5. Screens
Login/register form in existing static page.

## 6. Test plan
| Test name | Checks criterion | Test file |
|---|---|---|
| auth register/login/me/staff tests | R1-R6 | tests/test_4_auth.py |

## 7. Risks
- Leaking account existence/timing -> same 401 and dummy hash verify.
