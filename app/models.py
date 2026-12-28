"""Database tables with SQLModel. READY: you do not need to change this file.

A table model is a Pydantic model AND a database table.
We never send these straight to the user: schemas.py decides what goes out.
"""

from datetime import UTC, datetime

from sqlmodel import Field, Relationship, SQLModel


def now() -> datetime:
    return datetime.now(UTC)


class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True)
    password_hash: str
    role: str = "customer"  # "customer" or "staff"
    created_at: datetime = Field(default_factory=now)


class Dish(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(unique=True)
    price: int  # in rupees
    spicy: bool = False
    available: bool = True


class Order(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    status: str = Field(default="placed", index=True)
    total: int = 0
    address: str
    note: str | None = None
    delivery_minutes: int | None = None
    created_at: datetime = Field(default_factory=now)

    items: list["OrderItem"] = Relationship(back_populates="order")


class OrderItem(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    order_id: int = Field(foreign_key="order.id", index=True)
    dish_id: int = Field(foreign_key="dish.id")
    dish_name: str
    quantity: int
    unit_price: int  # the price on the day of the order
    line_total: int

    order: Order | None = Relationship(back_populates="items")


# The menu that is saved when the database is empty: Dish(**row) for each row
MENU = [
    {"name": "Chai", "price": 80},
    {"name": "Naan", "price": 40},
    {"name": "Lassi", "price": 150},
    {"name": "Daal", "price": 250},
    {"name": "Biryani", "price": 350, "spicy": True},
    {"name": "Seekh Kabab", "price": 450, "spicy": True},
    {"name": "Karahi", "price": 1200, "spicy": True},
    {"name": "Nihari", "price": 600, "spicy": True, "available": False},  # sold out today
]
