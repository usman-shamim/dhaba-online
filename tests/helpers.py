"""Small helpers for the tests. READY: do not change this file."""

ADDRESS = "House 12, Street 4, Gulshan, Karachi"
STAFF_PASSWORD = "owner-pass-123"
DISH = {"Chai": 1, "Naan": 2, "Lassi": 3, "Daal": 4, "Biryani": 5, "Seekh Kabab": 6, "Karahi": 7, "Nihari": 8}


def login(client, username, password):
    r = client.post("/auth/token", data={"username": username, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def signup(client, username="sara", password="chai-lover-99"):
    r = client.post("/auth/register", json={"username": username, "password": password})
    assert r.status_code == 201, r.text
    return login(client, username, password)


def staff_headers(client):
    return login(client, "owner", STAFF_PASSWORD)


def place(client, headers, dishes, expect=201):
    """dishes is {dish_id: quantity}"""
    body = {"items": [{"dish_id": d, "quantity": q} for d, q in dishes.items()], "address": ADDRESS}
    r = client.post("/orders", headers=headers, json=body)
    assert r.status_code == expect, r.text
    return r


def status_of(client, headers, order_id):
    return client.get(f"/orders/{order_id}", headers=headers).json()["status"]
