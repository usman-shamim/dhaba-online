# Spec: Milestone 6 - Kitchen

- Feature: 06 Kitchen
- Status: Done

## 1. Goal
Let staff start background cooking that pays, cooks with limited stoves, and delivers orders.

## 2. User stories
- As staff, I want to start cooking placed orders, so that customers get deliveries.
- As the system, I want resilient payment/weather handling, so that one failure doesn't break everything.

## 3. Rules
- R1: `POST /kitchen/cook` is staff-only, returns 202 with waiting count; processing runs in background.
- R2: Claimed orders move placed->paying atomically; cook twice doesn't reprocess.
- R3: Weather gives 50 min when rain>0 else 30; any weather error returns 30.
- R4: Payment uses `@retry(times=3)` and timeout; timeout/connection errors become PaymentFailed.
- R5: Per order flow: paying->paid->cooking->delivered. Payment failure marks only that order failed.
- R6: All orders run concurrently in a TaskGroup but cooking is limited by stove semaphore.

## 4. Acceptance criteria
- R1-a: Given customer, when cook endpoint called, then 403.
- R2-a: Given placed/cancelled orders, when cook called twice, then waiting 1 then 0.
- R4-a: Given flaky payment, when retried, then succeeds on 3rd try; always-fail gives up after 3.
- R5-a: Given one bad payment among orders, when cooked, then only that order fails.
- R6-a: Given 5 orders and 2 stoves, when cooked, then max concurrent cooking is 2.

## 5. Edge cases
- PaymentFailed caught inside per-order task so TaskGroup doesn't cancel others.
- Weather client is lifespan dependency; tests override it.

## 6. Not included
- Real payment provider.

## 7. Questions and client answers
| Question | Client's answer |
|---|---|
| Change tests? | No. |

## 8. Change log
- v1 (2026-12-28): implemented; tests pass.
