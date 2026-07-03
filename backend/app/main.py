import logging
import time
import uuid as uuid_lib
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from app.api.health import router as health_router
from app.api.search import router as search_router
from app.api.learning_path import router as learning_path_router
from app.api.learning_paths import router as learning_paths_router
from app.api.auth import router as auth_router
from app.core.config import settings
from app.core.auth_middleware import AuthMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

# ── Logging ─────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("mvp")


# ── Lifespan ─────────────────────────────────────────────────────────────────
limiter = Limiter(key_func=get_remote_address)


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


# ── Request ID + Execution Time Middleware ───────────────────────────────────
class RequestLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = str(uuid_lib.uuid4())[:8]
        request.state.request_id = request_id
        start = time.time()
        response = await call_next(request)
        elapsed = round((time.time() - start) * 1000)
        logger.info(
            "request completed",
            extra={
                "request_id": request_id,
                "api": request.url.path,
                "method": request.method,
                "execution_time": elapsed,
                "status": response.status_code,
            },
        )
        response.headers["X-Request-ID"] = request_id
        return response


# ── CORS Middleware ──────────────────────────────────────────────────────────
class CORSMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        origins = [o.strip() for o in settings.CORS_ORIGINS.split(",") if o.strip()]
        origin = request.headers.get("Origin", "")
        allowed = origin in origins or "*" in origins

        if request.method == "OPTIONS":
            return Response(
                status_code=200,
                headers={
                    "Access-Control-Allow-Origin": origin if allowed else "",
                    "Access-Control-Allow-Methods": "*",
                    "Access-Control-Allow-Headers": "*",
                    "Access-Control-Allow-Credentials": "true",
                    "Access-Control-Max-Age": "600",
                },
            )
        response = await call_next(request)
        if allowed:
            response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Methods"] = "*"
        response.headers["Access-Control-Allow-Headers"] = "*"
        response.headers["Access-Control-Allow-Credentials"] = "true"
        return response


# ── FastAPI App ──────────────────────────────────────────────────────────────
app = FastAPI(
    title=settings.APP_NAME,
    debug=settings.DEBUG,
    lifespan=lifespan,
)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(AuthMiddleware)
app.add_middleware(RequestLogMiddleware)
app.add_middleware(CORSMiddleware)

app.include_router(auth_router)
app.include_router(health_router)
app.include_router(search_router)
app.include_router(learning_path_router)
app.include_router(learning_paths_router)


# ── Global Exception Handlers ────────────────────────────────────────────────
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    request_id = getattr(request.state, "request_id", "N/A")
    logger.exception("Unhandled exception", extra={"request_id": request_id, "api": request.url.path})
    return JSONResponse(
        status_code=500,
        content={
            "code": 5999,
            "message": "系统暂时不可用",
            "data": None,
        },
    )


@app.exception_handler(500)
async def internal_error_handler(request: Request, exc: Exception):
    request_id = getattr(request.state, "request_id", "N/A")
    logger.exception("Internal server error", extra={"request_id": request_id, "api": request.url.path})
    return JSONResponse(
        status_code=500,
        content={
            "code": 5000,
            "message": "系统暂时不可用",
            "data": None,
        },
    )


@app.get("/")
async def root():
    return {"message": "MVP Learning Platform API"}
