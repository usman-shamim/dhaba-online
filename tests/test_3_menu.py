"""Milestone 3: GET /menu and GET /menu/{dish_id}."""

from helpers import DISH


def test_menu_lists_what_we_sell_by_name(client):
    r = client.get("/menu")
    assert r.status_code == 200
    names = [dish["name"] for dish in r.json()]
    assert names == sorted(names)
    assert len(names) == 7 and "Nihari" not in names  # Nihari is sold out


def test_menu_shows_only_public_fields(client):
    dish = client.get("/menu").json()[0]
    assert set(dish) == {"id", "name", "price", "spicy"}


def test_filter_by_price_and_spicy(client):
    cheap = client.get("/menu", params={"max_price": 200}).json()
    assert {dish["name"] for dish in cheap} == {"Chai", "Naan", "Lassi"}
    spicy = client.get("/menu", params={"spicy": True}).json()
    assert len(spicy) == 3 and all(dish["spicy"] for dish in spicy)


def test_search_ignores_capitals(client):
    found = client.get("/menu", params={"search": "KABAB"}).json()
    assert [dish["name"] for dish in found] == ["Seekh Kabab"]


def test_bad_filters_get_422(client):
    assert client.get("/menu", params={"max_price": 0}).status_code == 422
    assert client.get("/menu", params={"colour": "red"}).status_code == 422


def test_one_dish(client):
    r = client.get(f"/menu/{DISH['Karahi']}")
    assert r.status_code == 200
    assert r.json() == {"id": 7, "name": "Karahi", "price": 1200, "spicy": True}


def test_missing_dish_is_404(client):
    r = client.get("/menu/999")
    assert r.status_code == 404 and r.json() == {"detail": "Dish not found"}
    assert client.get(f"/menu/{DISH['Nihari']}").status_code == 404
    assert client.get("/menu/0").status_code == 422
