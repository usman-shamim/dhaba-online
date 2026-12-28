"""Milestone 7: live status with Server-Sent Events, the sales report, and the web page."""

import json
import threading
import time

from helpers import place, signup, staff_headers

from app import payment_company


def read_events(client, headers, order_id):
    with client.stream("GET", f"/orders/{order_id}/events", headers=headers) as r:
        assert r.status_code == 200
        assert r.headers["content-type"].startswith("text/event-stream")
        text = r.read().decode()
    return [json.loads(line[5:]) for line in text.splitlines() if line.startswith("data:")]


def test_the_stream_ends_with_the_final_status(client):
    sara = signup(client, "sara")
    order_id = place(client, sara, {1: 1}).json()["id"]
    client.post("/kitchen/cook", headers=staff_headers(client))
    events = read_events(client, sara, order_id)
    assert events == [{"order_id": order_id, "status": "delivered", "delivery_minutes": 30}]


def test_the_stream_sends_every_change(client):
    from app.kitchen import set_status

    sara = signup(client, "sara")
    order_id = place(client, sara, {1: 1}).json()["id"]

    def pretend_kitchen():
        for status in ("paying", "paid", "cooking"):
            time.sleep(0.2)
            set_status(order_id, status)
        time.sleep(0.2)
        set_status(order_id, "delivered", minutes=30)

    threading.Thread(target=pretend_kitchen).start()
    statuses = [event["status"] for event in read_events(client, sara, order_id)]
    assert statuses == ["placed", "paying", "paid", "cooking", "delivered"]


def test_a_cancelled_order_stream_ends_at_once(client):
    sara = signup(client, "sara")
    order_id = place(client, sara, {1: 1}).json()["id"]
    client.post(f"/orders/{order_id}/cancel", headers=sara)
    assert [e["status"] for e in read_events(client, sara, order_id)] == ["cancelled"]


def test_nobody_can_watch_someone_elses_order(client):
    sara, ali = signup(client, "sara"), signup(client, "ali")
    order_id = place(client, sara, {1: 1}).json()["id"]
    r = client.get(f"/orders/{order_id}/events", headers=ali)
    assert r.status_code == 404 and r.json() == {"detail": "Order not found"}


def test_sales_report(client, monkeypatch):
    sara = signup(client, "sara")
    delivered = place(client, sara, {1: 2, 7: 1}).json()["id"]  # Rs 1360
    failed = place(client, sara, {1: 3}).json()["id"]
    cancelled = place(client, sara, {5: 1}).json()["id"]
    client.post(f"/orders/{cancelled}/cancel", headers=sara)

    async def charge(order_id, amount):
        if order_id == failed:
            raise ConnectionError("card declined")
        return "PAY-OK"

    monkeypatch.setattr(payment_company, "charge", charge)
    staff = staff_headers(client)
    client.post("/kitchen/cook", headers=staff)
    place(client, sara, {2: 1})  # placed after cooking: still waiting

    assert client.get("/reports/sales", headers=sara).status_code == 403
    report = client.get("/reports/sales", headers=staff).json()
    assert report == {
        "orders": 4,
        "by_status": {"cancelled": 1, "delivered": 1, "failed": 1, "placed": 1},
        "revenue": 1360,  # only delivered orders bring money
        "best_seller": "Chai",
    }
    assert delivered


def test_the_web_page_is_served(client):
    r = client.get("/")
    assert r.status_code == 200 and "Dhaba Express" in r.text
    assert client.get("/app.js").status_code == 200
