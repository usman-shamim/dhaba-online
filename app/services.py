"""Other companies' services: the weather API and the payment company. (Milestone 6)

Docs: https://fastapi.tiangolo.com/advanced/lifespan/
      https://docs.python.org/3/library/asyncio-task.html#timeouts
      https://open-meteo.com/en/docs
"""

import asyncio
import logging
from typing import Annotated

import httpx2
from fastapi import Depends

from app import payment_company
from app.config import get_settings
from app.errors import PaymentFailed
from app.retry import retry

log = logging.getLogger(__name__)


async def weather_client():
    """Lifespan dependency: ONE http client for the whole app, closed when the app stops."""
    async with httpx2.AsyncClient(timeout=5) as client:
        yield client


WeatherClient = Annotated[httpx2.AsyncClient, Depends(weather_client, scope="lifespan")]


async def delivery_minutes(client: httpx2.AsyncClient) -> int:
    """50 minutes when it rains in the city, otherwise 30. Any problem: 30."""
    settings = get_settings()
    params = {"latitude": settings.city_lat, "longitude": settings.city_lon, "current": "rain"}
    try:
        response = await client.get(settings.weather_url, params=params)
        response.raise_for_status()
        rain = float(response.json()["current"]["rain"])
    except (httpx2.HTTPError, KeyError, TypeError, ValueError) as error:
        log.warning("Weather unavailable, using default delivery time: %s", error)
        return 30
    return 50 if rain > 0 else 30


@retry(times=3, on=PaymentFailed)
async def take_payment(order_id: int, amount: int) -> str:
    """Charge within PAYMENT_TIMEOUT seconds. Slow or broken: PaymentFailed."""
    settings = get_settings()
    try:
        async with asyncio.timeout(settings.payment_timeout):
            return await payment_company.charge(order_id, amount)
    except (TimeoutError, ConnectionError) as error:
        raise PaymentFailed(str(error)) from error
