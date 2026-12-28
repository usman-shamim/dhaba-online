# Spec: Milestone 4 - Auth

- Feature: 04 Auth
- Status: Done

## 1. Goal
Allow customers to register/login and let the app identify the current user and staff.

## 2. User stories
- As a customer, I want to register and log in, so that I can place orders.
- As staff, I want a staff-only role, so that only I can run kitchen/report actions.

## 3. Rules
- R1: Register creates a customer with hashed password (argon2); never returns password/hash.
- R2: Duplicate username returns 409 "Username already taken".
- R3: Login uses OAuth2 form; wrong username/password both return 401 "Incorrect username or password" with bearer header.
- R4: Token is JWT containing `sub` and `exp`; invalid/expired/forged tokens return 401.
- R5: `GET /auth/me` returns current user from valid token.
- R6: `require_staff` allows only role staff (403 otherwise). Staff account is ensured from env at startup.

## 4. Acceptance criteria
- R1-a: Given valid register, when posted, then 201 with id/username/role only.
- R3-a: Given wrong creds, when login, then same 401 detail.
- R4-a: Given expired/forged token, when `/auth/me`, then 401.
- R6-a: Given env staff creds, when login/me, then role is staff.

## 5. Edge cases
- Unknown username still verifies dummy hash (timing-safe behavior).
- Username normalized before lookup.

## 6. Not included
- Refresh tokens/password reset.

## 7. Questions and client answers
| Question | Client's answer |
|---|---|
| Change tests? | No. |

## 8. Change log
- v1 (2026-12-28): implemented; tests pass.
