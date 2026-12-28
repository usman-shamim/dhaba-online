# Spec: Milestone 7 - Live Status and Sales Report

- Feature: 07 Live status + report
- Status: Done

## 1. Goal
Show customers live order progress and give staff a sales summary.

## 2. User stories
- As a customer, I want live order updates, so that I know progress without refreshing manually.
- As staff, I want a sales report, so that I know revenue and best seller.

## 3. Rules
- R1: `GET /orders/{order_id}/events` is owner/staff-only (404 for others) and streams SSE status events.
- R2: Stream emits each changed status, polls with configured interval, ends at final status or max duration.
- R3: `GET /reports/sales` is staff-only.
- R4: Report returns total orders, by_status counts (sorted), revenue from delivered orders only, best_seller by delivered quantity (or null).

## 4. Acceptance criteria
- R1-a: Given another user's order, when requesting events, then 404.
- R2-a: Given status changes, when streaming, then statuses include changes and end at delivered/cancelled.
- R4-a: Given mixed orders, when sales requested, then revenue only delivered and best_seller is Chai in test case.

## 5. Edge cases
- Read status with a fresh session each poll.
- No delivered items => best_seller null.

## 6. Not included
- WebSocket chat.

## 7. Questions and client answers
| Question | Client's answer |
|---|---|
| Change tests? | No. |

## 8. Change log
- v1 (2026-12-28): implemented; tests pass.
