"""Milestone 2: Pydantic schemas. These tests do not need the app or a database."""

from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.schemas import MenuFilter, OrderCreate, OrderItemIn, OrderPublic, StatusEvent, UserCreate, UserPublic

ADDRESS = "House 12, Street 4, Gulshan, Karachi"


def test_username_is_cleaned_before_checking():
    user = UserCreate(username="  Sara_1 ", password="chai-lover-99")
    assert user.username == "sara_1"


@pytest.mark.parametrize("name", ["ab", "sara khan", "sara!", "a" * 21])
def test_bad_usernames(name):
    with pytest.raises(ValidationError):
        UserCreate(username=name, password="chai-lover-99")


def test_password_length():
    with pytest.raises(ValidationError):
        UserCreate(username="sara", password="short")
    with pytest.raises(ValidationError):
        UserCreate(username="sara", password="x" * 65)


def test_user_public_never_shows_the_hash():
    row = SimpleNamespace(id=1, username="sara", role="customer", password_hash="$argon2id$secret")
    assert UserPublic.model_validate(row).model_dump() == {"id": 1, "username": "sara", "role": "customer"}


def test_a_good_order():
    order = OrderCreate(items=[{"dish_id": 1, "quantity": 2}, {"dish_id": 7}], address=f"  {ADDRESS} ")
    assert order.items[1].quantity == 1  # default
    assert order.address == ADDRESS  # spaces removed
    assert order.note is None


@pytest.mark.parametrize("quantity", [0, 21, -1])
def test_quantity_from_1_to_20(quantity):
    with pytest.raises(ValidationError):
        OrderItemIn(dish_id=1, quantity=quantity)


def test_an_order_has_1_to_10_items():
    with pytest.raises(ValidationError):
        OrderCreate(items=[], address=ADDRESS)
    with pytest.raises(ValidationError):
        OrderCreate(items=[{"dish_id": i} for i in range(1, 12)], address=ADDRESS)


def test_the_same_dish_twice_is_refused():
    with pytest.raises(ValidationError) as info:
        OrderCreate(items=[{"dish_id": 1}, {"dish_id": 1}], address=ADDRESS)
    assert "only once" in str(info.value)


def test_address_and_note_limits():
    with pytest.raises(ValidationError):
        OrderCreate(items=[{"dish_id": 1}], address="Karachi")
    with pytest.raises(ValidationError):
        OrderCreate(items=[{"dish_id": 1}], address=ADDRESS, note="x" * 201)


def test_order_public_from_database_objects():
    chai = SimpleNamespace(order_id=5, dish_id=1, dish_name="Chai", quantity=2, unit_price=80, line_total=160)
    karahi = SimpleNamespace(order_id=5, dish_id=7, dish_name="Karahi", quantity=1, unit_price=1200, line_total=1200)
    row = SimpleNamespace(id=5, user_id=3, status="placed", total=1360, address=ADDRESS, note=None,
                          delivery_minutes=None, created_at=datetime.now(UTC), items=[chai, karahi])
    data = OrderPublic.model_validate(row).model_dump()
    assert data["item_count"] == 3  # a computed field
    assert data["items"][0] == {"dish_id": 1, "dish_name": "Chai", "quantity": 2, "unit_price": 80, "line_total": 160}
    assert "user_id" not in data


def test_only_known_statuses():
    assert StatusEvent(order_id=1, status="cooking").status == "cooking"
    with pytest.raises(ValidationError):
        StatusEvent(order_id=1, status="lost")


def test_menu_filter():
    menu_filter = MenuFilter.model_validate({"max_price": "300", "spicy": "true"})
    assert menu_filter.max_price == 300 and menu_filter.spicy is True
    with pytest.raises(ValidationError):
        MenuFilter.model_validate({"max_price": 0})
    with pytest.raises(ValidationError):
        MenuFilter.model_validate({"colour": "red"})
