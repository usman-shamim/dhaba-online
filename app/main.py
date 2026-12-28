"""The app: settings, start-up, middleware, errors, routers and the web page. (Milestone 1)

Run it:   uv run fastapi dev
Docs:     http://127.0.0.1:8000/docs
Web page: http://127.0.0.1:8000
"""

import logging
import time
from pathlib import Path

from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.config import SettingsDep
from app.database import init_db
from app.errors import DhabaError
from app.logs import setup_logging
from app.routers import auth, kitchen, menu, orders, reports
from app.security import ensure_staff_account

setup_logging()
log = logging.getLogger("app")

# READY
app = FastAPI(
    title="Dhaba Express Online",
    description="Order food from a small restaurant. Built while learning FastAPI.",
    version="1.0.0",
    # Lifespan dependencies run ONCE when the app starts (and clean up when it stops)
    dependencies=[
        Depends(init_db, scope="lifespan"),
        Depends(ensure_staff_account, scope="lifespan"),
    ],
)


@app.middleware("http")
async def add_process_time(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    ms = (time.perf_counter() - start) * 1000
    response.headers["X-Process-Time"] = f"{ms:.1f}"
    log.info("%s %s -> %d (%.1f ms)", request.method, request.url.path, response.status_code, ms)
    return response


@app.exception_handler(DhabaError)
async def dhaba_error_handler(request: Request, exc: DhabaError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})


@app.get("/health", tags=["health"])
def health(settings: SettingsDep):
    return {"status": "ok", "app": settings.app_name}


# READY: the routers. Each file in app/routers adds its own paths.
app.include_router(menu.router)
app.include_router(auth.router)
app.include_router(orders.router)
app.include_router(kitchen.router)
app.include_router(reports.router)

# READY: the web page. Mounted LAST, so the API routes above are matched first.
app.mount("/", StaticFiles(directory=Path(__file__).parent / "static", html=True), name="web")
