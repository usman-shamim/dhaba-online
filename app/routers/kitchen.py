"""POST /kitchen/cook: staff start the kitchen. (Milestone 6)

Docs: https://fastapi.tiangolo.com/tutorial/background-tasks/
"""

from fastapi import APIRouter, BackgroundTasks, status

from app.kitchen import claim_waiting_orders, process_all
from app.schemas import CookStarted
from app.security import StaffUser
from app.services import WeatherClient

router = APIRouter(prefix="/kitchen", tags=["kitchen"])


@router.post("/cook", status_code=status.HTTP_202_ACCEPTED)
def start_cooking(staff: StaffUser, client: WeatherClient, background_tasks: BackgroundTasks) -> CookStarted:
    claimed = claim_waiting_orders()
    if claimed:
        background_tasks.add_task(process_all, claimed, client)
    return CookStarted(waiting=len(claimed))
