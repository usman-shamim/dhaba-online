"""Place, list, read, cancel and watch orders. (Milestones 5 and 7)

Docs: https://fastapi.tiangolo.com/tutorial/body/
      https://fastapi.tiangolo.com/tutorial/dependencies/sub-dependencies/
      https://fastapi.tiangolo.com/tutorial/server-sent-events/
"""

import asyncio
import time
from collections.abc import AsyncIterable
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from fastapi.sse import EventSourceResponse, ServerSentEvent
from sqlalchemy import update
from sqlmodel import Session, col, select

from app.config import get_settings
from app.database import SessionDep, engine
from app.errors import BadOrder, CannotCancel, OrderNotFound
from app.models import Dish, Order, OrderItem
from app.schemas import FINAL_STATUSES, OrderCreate, OrderPublic, OrderStatus, StatusEvent
from app.security import CurrentUser

router = APIRouter(prefix="/orders", tags=["orders"])


def get_owned_order(order_id: Annotated[int, Path(ge=1)], user: CurrentUser, session: SessionDep) -> Order:
    """A dependency: the order, if it is yours (staff may see all). Otherwise 404, never 403:
    a stranger must not even learn that the order exists."""
    order = session.get(Order, order_id)
    if order is None or (order.user_id != user.id and user.role != "staff"):
        raise OrderNotFound()
    return order


OwnedOrder = Annotated[Order, Depends(get_owned_order)]


@router.post("", status_code=201)
def place_order(data: OrderCreate, user: CurrentUser, session: SessionDep) -> OrderPublic:
    ids = [item.dish_id for item in data.items]
    dishes = session.exec(select(Dish).where(col(Dish.id).in_(ids))).all()
    by_id = {dish.id: dish for dish in dishes}
    order = Order(user_id=user.id, address=data.address, note=data.note)
    for item in data.items:
        dish = by_id.get(item.dish_id)
        if dish is None:
            raise BadOrder(f"We do not sell dish {item.dish_id}")
        if not dish.available:
            raise BadOrder(f"{dish.name} is sold out today")
        line_total = dish.price * item.quantity
        order.items.append(OrderItem(dish_id=dish.id, dish_name=dish.name, quantity=item.quantity, unit_price=dish.price, line_total=line_total))
    order.total = sum(item.line_total for item in order.items)
    session.add(order)
    session.commit()
    session.refresh(order)
    return OrderPublic.model_validate(order)


@router.get("")
def list_orders(user: CurrentUser, session: SessionDep, status: OrderStatus | None = None, limit: Annotated[int, Query(ge=1, le=50)] = 20, offset: Annotated[int, Query(ge=0)] = 0) -> list[OrderPublic]:
    query = select(Order).where(Order.user_id == user.id)
    if status is not None:
        query = query.where(Order.status == status)
    query = query.order_by(Order.created_at.desc(), Order.id.desc()).offset(offset).limit(limit)
    return [OrderPublic.model_validate(order) for order in session.exec(query).all()]


@router.get("/{order_id}")
def read_order(order: OwnedOrder) -> OrderPublic:
    return OrderPublic.model_validate(order)


@router.post("/{order_id}/cancel")
def cancel_order(order: OwnedOrder, session: SessionDep) -> OrderPublic:
    result = session.execute(update(Order).where(Order.id == order.id, Order.status == "placed").values(status="cancelled"))
    session.commit()
    if result.rowcount != 1:
        raise CannotCancel()
    session.refresh(order)
    return OrderPublic.model_validate(order)


def current_status(order_id: int) -> StatusEvent:
    """READY. A NEW session each time, so we always read the latest status."""
    with Session(engine) as session:
        order = session.get(Order, order_id)
        return StatusEvent(order_id=order.id, status=order.status, delivery_minutes=order.delivery_minutes)


@router.get("/{order_id}/events", response_class=EventSourceResponse)
async def order_events(order: OwnedOrder) -> AsyncIterable[ServerSentEvent]:
    settings = get_settings()
    deadline = time.monotonic() + settings.events_max_seconds
    last = None
    while time.monotonic() < deadline:
        event = current_status(order.id)
        if event != last:
            yield ServerSentEvent(data=event, event="status")
            last = event
        if event.status in FINAL_STATUSES:
            return
        await asyncio.sleep(settings.poll_seconds)
