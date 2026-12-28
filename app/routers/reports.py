"""GET /reports/sales for staff. (Milestone 7)"""

from collections import Counter

from fastapi import APIRouter
from sqlmodel import select

from app.database import SessionDep
from app.models import Order
from app.schemas import SalesReport
from app.security import StaffUser

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/sales")
def sales_report(staff: StaffUser, session: SessionDep) -> SalesReport:
    orders = session.exec(select(Order)).all()
    by_status = dict(sorted(Counter(order.status for order in orders).items()))
    delivered = [order for order in orders if order.status == "delivered"]
    revenue = sum(order.total for order in delivered)
    sold: Counter[str] = Counter()
    for order in delivered:
        for item in order.items:
            sold[item.dish_name] += item.quantity
    best_seller = sold.most_common(1)[0][0] if sold else None
    return SalesReport(orders=len(orders), by_status=by_status, revenue=revenue, best_seller=best_seller)
