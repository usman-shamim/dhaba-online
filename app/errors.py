"""Our own errors. READY: you do not need to change this file.

Each error knows its HTTP status code and a friendly message.
In Milestone 5 you write ONE exception handler in main.py that turns
any DhabaError into a JSON answer like {"detail": "Order not found"}.
"""


class DhabaError(Exception):
    status_code = 400
    message = "Something went wrong"

    def __init__(self, message: str | None = None):
        self.message = message or self.message
        super().__init__(self.message)


class BadOrder(DhabaError):
    status_code = 400
    message = "This order is not possible"


class OrderNotFound(DhabaError):
    status_code = 404
    message = "Order not found"


class CannotCancel(DhabaError):
    status_code = 409
    message = "Only placed orders can be cancelled"


class UsernameTaken(DhabaError):
    status_code = 409
    message = "Username already taken"


class PaymentFailed(DhabaError):
    status_code = 402
    message = "Payment failed"
