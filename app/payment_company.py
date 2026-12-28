"""A PRETEND payment company. READY: you do not need to change this file.

No real money moves. Like a real company, it is sometimes slow and sometimes down.
How often is set in .env: PAYMENT_FAIL_RATE and PAYMENT_MAX_DELAY.
"""

import asyncio
import random
import secrets

from app.config import get_settings


async def charge(order_id: int, amount: int) -> str:
    """Charge the customer. Returns a receipt code, or raises ConnectionError."""
    settings = get_settings()
    await asyncio.sleep(random.uniform(0, settings.payment_max_delay))
    if random.random() < settings.payment_fail_rate:
        raise ConnectionError("The payment company is not answering")
    return f"PAY-{order_id}-{secrets.token_hex(4)}"
