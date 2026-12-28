"""Milestone 5: place, list, read and cancel orders."""

from helpers import ADDRESS, DISH, place, signup, staff_headers


def test_place_an_order(client):
    sara = signup(client, "sara")
    body = {"items": [{"dish_id": DISH["Chai"], "quantity": 2}, {"dish_id": DISH["Karahi"]}],
            "address": ADDRESS, "note": "Less spicy please"}
    r = client.post("/orders", headers=sara, json=body)
    assert r.status_code == 201
    order = r.json()
    assert order["status"] == "placed" and order["total"] == 1360 and order["item_count"] == 3
    assert order["note"] == "Less spicy please"
    assert order["items"][0] == {"dish_id": 1, "dish_name": "Chai", "quantity": 2, "unit_price": 80, "line_total": 160}


def test_the_price_always_comes_from_our_database(client):
    sara = signup(client, "sara")
    body = {"items": [{"dish_id": DISH["Karahi"], "quantity": 1, "price": 1}], "address": ADDRESS, "total": 1}
    r = client.post("/orders", headers=sara, json=body)
    assert r.status_code == 201 and r.json()["total"] == 1200


def test_orders_need_login(client):
    assert client.post("/orders", json={"items": [{"dish_id": 1}], "address": ADDRESS}).status_code == 401
    assert client.get("/orders").status_code == 401


def test_unknown_or_sold_out_dish(client):
    sara = signup(client, "sara")
    assert place(client, sara, {999: 1}, expect=400).json() == {"detail": "We do not sell dish 999"}
    assert place(client, sara, {DISH["Nihari"]: 1}, expect=400).json() == {"detail": "Nihari is sold out today"}


def test_a_bad_body_is_422(client):
    sara = signup(client, "sara")
    assert client.post("/orders", headers=sara, json={"items": [], "address": ADDRESS}).status_code == 422


def test_my_orders_only_mine_newest_first(client):
    sara, ali = signup(client, "sara"), signup(client, "ali")
    first = place(client, sara, {1: 1}).json()["id"]
    second = place(client, sara, {2: 3}).json()["id"]
    place(client, ali, {7: 1})
    assert [order["id"] for order in client.get("/orders", headers=sara).json()] == [second, first]


def test_pages_and_status_filter(client):
    sara = signup(client, "sara")
    ids = [place(client, sara, {1: 1}).json()["id"] for _ in range(3)]
    client.post(f"/orders/{ids[0]}/cancel", headers=sara)
    page = client.get("/orders", headers=sara, params={"limit": 2, "offset": 1}).json()
    assert [order["id"] for order in page] == [ids[1], ids[0]]
    cancelled = client.get("/orders", headers=sara, params={"status": "cancelled"}).json()
    assert [order["id"] for order in cancelled] == [ids[0]]
    assert client.get("/orders", headers=sara, params={"limit": 51}).status_code == 422
    assert client.get("/orders", headers=sara, params={"status": "lost"}).status_code == 422


def test_other_peoples_orders_are_hidden(client):
    sara, ali = signup(client, "sara"), signup(client, "ali")
    order_id = place(client, sara, {1: 1}).json()["id"]
    assert client.get(f"/orders/{order_id}", headers=sara).status_code == 200
    r = client.get(f"/orders/{order_id}", headers=ali)
    assert r.status_code == 404 and r.json() == {"detail": "Order not found"}
    assert client.get("/orders/999", headers=ali).json() == {"detail": "Order not found"}
    assert client.get(f"/orders/{order_id}", headers=staff_headers(client)).status_code == 200


def test_cancel_only_placed_orders(client):
    sara, ali = signup(client, "sara"), signup(client, "ali")
    order_id = place(client, sara, {1: 1}).json()["id"]
    assert client.post(f"/orders/{order_id}/cancel", headers=ali).status_code == 404
    r = client.post(f"/orders/{order_id}/cancel", headers=sara)
    assert r.status_code == 200 and r.json()["status"] == "cancelled"
    r = client.post(f"/orders/{order_id}/cancel", headers=sara)
    assert r.status_code == 409 and r.json() == {"detail": "Only placed orders can be cancelled"}
