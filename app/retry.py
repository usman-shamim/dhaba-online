"""@retry from the Python course. READY: you do not need to change this file.

    @retry(times=3, on=PaymentFailed)
    async def take_payment(...): ...

runs take_payment again when it raises PaymentFailed, three tries in total.
After the last try the error goes out.
"""

import logging
from functools import wraps

log = logging.getLogger(__name__)


def retry(times: int, on: type[Exception]):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return await func(*args, **kwargs)
                except on as error:
                    log.warning("%s failed (try %d of %d): %s", func.__name__, attempt, times, error)
                    if attempt == times:
                        raise

        return wrapper

    return decorator
