"""Milestone 6: weather, payment, and the kitchen in the background."""

import asyncio
import time

import httpx2
import pytest
from helpers import place, signup, staff_headers, status_of

from app import kitchen, payment_company, services
from app.errors import PaymentFailed


def minutes_for(answer):
    async def run():
        async with httpx2.AsyncClient(transport=httpx2.MockTransport(answer)) as fake:
            return await services.delivery_minutes(fake)

    return asyncio.run(run())


def test_rain_means_50_minutes():
    assert minutes_for(lambda request: httpx2.Response(200, json={"current": {"rain": 1.4}})) == 50
    assert minutes_for(lambda request: httpx2.Response(200, json={"current": {"rain": 0}})) == 30


def test_the_weather_request_asks_for_rain_in_our_city():
    seen = {}

    def answer(request):
        seen.update(request.url.params)
        return httpx2.Response(200, json={"current": {"rain": 0}})

    minutes_for(answer)
    assert seen["current"] == "rain" and seen["latitude"] == "24.86" and seen["longitude"] == "67.01"


def test_weather_problems_mean_30_minutes():
    assert minutes_for(lambda request: httpx2.Response(500)) == 30
    assert minutes_for(lambda request: httpx2.Response(200, json={"hello": 1})) == 30

    def down(request):
        raise httpx2.ConnectError("no internet")

    assert minutes_for(down) == 30


def test_payment_tries_again(monkeypatch):
    calls = []

    async def flaky(order_id, amount):
        calls.append(order_id)
        if len(calls) < 3:
            raise ConnectionError("down")
        return "PAY-OK"

    monkeypatch.setattr(payment_company, "charge", flaky)
    assert asyncio.run(services.take_payment(5, 1200)) == "PAY-OK"
    assert calls == [5, 5, 5]


def test_payment_gives_up_after_three_tries(monkeypatch):
    calls = []

    async def down(order_id, amount):
        calls.append(order_id)
        raise ConnectionError("down")

    monkeypatch.setattr(payment_company, "charge", down)
    with pytest.raises(PaymentFailed):
        asyncio.run(services.take_payment(5, 1200))
    assert len(calls) == 3


def test_a_slow_payment_times_out(monkeypatch):
    async def slow(order_id, amount):
        await asyncio.sleep(1)
        return "too late"

    monkeypatch.setattr(payment_company, "charge", slow)
    start = time.perf_counter()
    with pytest.raises(PaymentFailed):
        asyncio.run(services.take_payment(5, 1200))
    assert time.perf_counter() - start < 1.5  # 3 tries x 0.2 seconds, not 3 x 1 second


def test_only_staff_can_start_the_kitchen(client):
    sara = signup(client, "sara")
    assert client.post("/kitchen/cook", headers=sara).status_code == 403
    assert client.post("/kitchen/cook").status_code == 401


def test_cook_delivers_every_placed_order(client, weather):
    weather["rain"] = 2.0
    sara = signup(client, "sara")
    first = place(client, sara, {1: 2}).json()["id"]
    second = place(client, sara, {7: 1}).json()["id"]
    r = client.post("/kitchen/cook", headers=staff_headers(client))
    assert r.status_code == 202 and r.json() == {"waiting": 2}
    for order_id in (first, second):  # the test client finishes background tasks before it returns
        order = client.get(f"/orders/{order_id}", headers=sara).json()
        assert order["status"] == "delivered" and order["delivery_minutes"] == 50


def test_no_order_is_cooked_twice_or_after_cancel(client):
    sara = signup(client, "sara")
    keep = place(client, sara, {1: 1}).json()["id"]
    drop = place(client, sara, {2: 1}).json()["id"]
    client.post(f"/orders/{drop}/cancel", headers=sara)
    staff = staff_headers(client)
    assert client.post("/kitchen/cook", headers=staff).json() == {"waiting": 1}
    assert client.post("/kitchen/cook", headers=staff).json() == {"waiting": 0}
    assert status_of(client, sara, keep) == "delivered"
    assert status_of(client, sara, drop) == "cancelled"


def test_a_failed_payment_stops_only_that_order(client, monkeypatch):
    sara = signup(client, "sara")
    good = place(client, sara, {1: 1}).json()["id"]
    bad = place(client, sara, {7: 1}).json()["id"]

    async def charge(order_id, amount):
        if order_id == bad:
            raise ConnectionError("card declined")
        return "PAY-OK"

    monkeypatch.setattr(payment_company, "charge", charge)
    client.post("/kitchen/cook", headers=staff_headers(client))
    assert status_of(client, sara, good) == "delivered"
    assert status_of(client, sara, bad) == "failed"


def test_together_but_never_more_than_two_stoves(client, monkeypatch):
    now = {"cooking": 0, "most": 0}

    async def cook_dish(order_id):
        now["cooking"] += 1
        now["most"] = max(now["most"], now["cooking"])
        await asyncio.sleep(0.05)
        now["cooking"] -= 1

    monkeypatch.setattr(kitchen, "cook_dish", cook_dish)
    sara = signup(client, "sara")
    for _ in range(5):
        place(client, sara, {1: 1})
    client.post("/kitchen/cook", headers=staff_headers(client))
    assert now["most"] == 2
