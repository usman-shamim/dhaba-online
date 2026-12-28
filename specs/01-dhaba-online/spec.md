# Spec: Dhaba Express Online

- Feature: 01 Dhaba Express Online
- Status: Done
<!-- Draft = being written. Checked = you checked it against the brief. Done = merged. -->

> A spec says WHAT and WHY. Do not write code, file names or libraries here.

## 1. Goal
Turn Dhaba Express into an online food-ordering service. Customers register, log in, browse the menu, place multi-item orders, and watch status live. Staff start cooking, and the system handles payment, limited stoves, weather-based delivery time, and sales reporting.

## 2. User stories
- As a customer, I want to register and log in, so that only I can place and see my orders.
- As a customer, I want to browse available dishes with filters, so that I can choose what to order.
- As a customer, I want to place an order with several dishes and an address, so that I can get food delivered.
- As a customer, I want to cancel a placed order and watch its status live, so that I know what is happening.
- As staff, I want to start the kitchen and see a sales report, so that orders are cooked and tracked.

## 3. Rules
- R1: The app reads settings from environment; required secrets/limits are validated at startup. Database tables and the 8-dish menu are created on startup (seed only when empty).
- R2: Every response includes processing time. Known business errors return a JSON detail message with the correct status code.
- R3: Public user/order/menu data never exposes passwords, password hashes, dish availability, or another user's ownership.
- R4: Usernames are cleaned (trimmed, lowercased) and validated (3-20 chars, `a-z0-9_`). Passwords are 8-64 chars.
- R5: Menu lists only available dishes, sorted by name; supports max price, spicy, and text search filters; unknown filter names are rejected. Missing/unavailable dish by id returns not found.
- R6: Registration rejects duplicate usernames. Login returns a signed token with expiry; wrong username and wrong password give the same 401 response. Expired/invalid tokens are rejected.
- R7: Only staff can start cooking and view sales. Staff account is created from environment settings at startup.
- R8: Orders contain 1-10 items, each quantity 1-20, no repeated dish; address is trimmed and length-limited. Item price/total come from the database, not the request.
- R9: Customers see only their own orders (newest first, filterable/paged). Accessing another user's order returns not found (not forbidden).
- R10: Only a placed order can be cancelled; cancellation is safe against races with the kitchen.
- R11: Starting the kitchen claims placed orders once, processes them in background, and returns immediately. Pressing cook twice does not cook/pay an order twice.
- R12: Payment is retried up to 3 tries and times out; a failed payment marks only that order failed. Cooking uses at most the configured number of stoves at once.
- R13: Delivery time is 50 minutes when it rains in the configured city, else 30; weather problems fall back to 30.
- R14: Order status stream sends each status change and ends at a final status (delivered/failed/cancelled). Sales report counts orders by status, sums revenue for delivered orders only, and names the best-selling delivered dish.

## 4. Acceptance criteria
- R1-a: Given valid env settings, when the app starts, then `/health` returns status ok and the configured app name.
- R1-b: Given a missing/short secret or invalid numeric setting, when settings load, then startup/config validation fails.
- R2-a: Given any request, when it completes, then the response includes `X-Process-Time`.
- R2-b: Given a business error (e.g. sold-out dish), when it is raised, then response is JSON `{"detail": "..."}` with the mapped status code.
- R3-a: Given a registered user, when registration/me is returned, then only id, username, role are shown.
- R4-a: Given username `"  Sara_1 "` and valid password, when registering, then stored/returned username is `sara_1`.
- R5-a: Given menu data with Nihari unavailable, when listing menu, then Nihari is absent and results are sorted by name with only public fields.
- R5-b: Given `max_price=200` or `spicy=true` or `search=KABAB`, when listing menu, then only matching available dishes are returned.
- R5-c: Given an unknown filter or bad value, when listing menu, then response is 422.
- R6-a: Given an existing username, when registering again, then response is 409 "Username already taken".
- R6-b: Given wrong password or wrong username, when logging in, then both return 401 "Incorrect username or password".
- R6-c: Given an expired or forged token, when calling `/auth/me`, then response is 401.
- R7-a: Given a customer token, when calling staff-only endpoints, then response is 403.
- R8-a: Given items with DB prices and a client-sent price/total, when placing order, then stored total uses database prices only.
- R8-b: Given an unknown dish, sold-out dish, empty items, or repeated dish, when placing order, then response is 400/422 with the expected detail.
- R9-a: Given two customers, when one lists/reads the other's order, then list shows only own orders and direct access returns 404 "Order not found".
- R10-a: Given a placed order, when owner cancels, then status becomes cancelled; cancelling again returns 409 "Only placed orders can be cancelled".
- R11-a: Given placed orders, when staff starts cooking, then response is 202 with waiting count and orders are processed in background.
- R11-b: Given an already-claimed/cancelled order, when cook is triggered again, then it is not cooked or paid twice.
- R12-a: Given a flaky payment that fails then succeeds, when charging, then it retries (max 3) and succeeds.
- R12-b: Given payment always failing/slow, when charging/cooking, then payment fails after timeout/retries and only that order becomes failed.
- R12-c: Given 5 orders and 2 stoves, when cooking, then at most 2 dishes cook at the same time.
- R13-a: Given rain > 0, when delivery minutes are calculated, then result is 50; no rain gives 30; weather errors give 30.
- R14-a: Given an order that reaches a final status, when streaming events, then stream emits status changes and ends at delivered/failed/cancelled.
- R14-b: Given mixed delivered/failed/cancelled/placed orders, when staff requests sales report, then revenue counts delivered only and best seller is highest delivered quantity.

## 5. Edge cases
- SQLite file directory may not exist before first startup.
- Token missing/invalid/expired/wrong signature must all be unauthorized.
- Unknown user login must take similar time as wrong password (dummy verify).
- Duplicate dish ids in one order are rejected.
- A customer must not learn another customer's order exists (404, not 403).
- Cancel and kitchen claim race: only one wins.
- Payment timeout and connection errors both count as payment failure; retries cap at 3.
- Weather API down/malformed response defaults to 30 minutes.
- SSE must read fresh status per poll and stop at final status or max duration.

## 6. Not included
- Real payment, real SMS/email, or real delivery tracking.
- Admin UI beyond the provided static web page.
- Editing menu/dishes, profile management, or password reset.
- Non-SQLite production deployment setup.

## 7. Questions and client answers
| Question | Client's answer |
|---|---|
| Do we need separate spec docs or are tests the spec? | Use these spec templates; tests/TODOs/README define the required behavior. |
| Should we change tests? | No. |

## 8. Change log
- v1 (2026-12-28): first version based on README, tests, and course PDF.
