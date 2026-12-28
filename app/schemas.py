"""What comes in and what goes out, with Pydantic. (Milestone 2)

Table models (models.py) stay inside the app. These schemas are the public shape
of our API: they check every request and decide every answer.

Docs: https://pydantic.dev/docs/validation/latest/concepts/models/
      https://pydantic.dev/docs/validation/latest/concepts/fields/
      https://pydantic.dev/docs/validation/latest/concepts/validators/
Test: uv run pytest tests/test_2_schemas.py -x
"""

from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, computed_field, field_validator

# READY: the only statuses an order can have, and the ones where it stops
OrderStatus = Literal["placed", "paying", "paid", "cooking", "delivered", "failed", "cancelled"]
FINAL_STATUSES = ("delivered", "failed", "cancelled")


class UserCreate(BaseModel):
    username: Annotated[str, Field(min_length=3, max_length=20, pattern=r"^[a-z0-9_]+$")]
    password: Annotated[str, Field(min_length=8, max_length=64)]

    @field_validator("username", mode="before")
    @classmethod
    def clean_username(cls, value: str) -> str:
        return value.strip().lower() if isinstance(value, str) else value


class UserPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    role: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class DishPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    price: int
    spicy: bool


class MenuFilter(BaseModel):
    model_config = ConfigDict(extra="forbid")
    max_price: Annotated[int, Field(ge=1)] | None = None
    spicy: bool | None = None
    search: Annotated[str, Field(max_length=30)] | None = None


class OrderItemIn(BaseModel):
    dish_id: Annotated[int, Field(ge=1)]
    quantity: Annotated[int, Field(ge=1, le=20)] = 1


class OrderCreate(BaseModel):
    items: Annotated[list[OrderItemIn], Field(min_length=1, max_length=10)]
    address: Annotated[str, Field(min_length=10, max_length=200)]
    note: Annotated[str, Field(max_length=200)] | None = None

    @field_validator("address", mode="before")
    @classmethod
    def strip_address(cls, value: str) -> str:
        return value.strip() if isinstance(value, str) else value

    @field_validator("items")
    @classmethod
    def unique_dishes(cls, items: list[OrderItemIn]) -> list[OrderItemIn]:
        if len({item.dish_id for item in items}) != len(items):
            raise ValueError("each dish can appear only once")
        return items


class OrderItemPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    dish_id: int
    dish_name: str
    quantity: int
    unit_price: int
    line_total: int


class OrderPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: OrderStatus
    total: int
    address: str
    note: str | None
    delivery_minutes: int | None
    created_at: datetime
    items: list[OrderItemPublic]

    @computed_field
    @property
    def item_count(self) -> int:
        return sum(item.quantity for item in self.items)


class StatusEvent(BaseModel):
    order_id: int
    status: OrderStatus
    delivery_minutes: int | None = None


class CookStarted(BaseModel):
    waiting: int


class SalesReport(BaseModel):
    orders: int
    by_status: dict[str, int]
    revenue: int
    best_seller: str | None
