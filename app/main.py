from fastapi import FastAPI, Request
from starlette.responses import JSONResponse

from app.limiter import is_allowed
from app.redis_client import redis_client

app = FastAPI()


@app.middleware("http")
async def rate_limit(request: Request, call_next):
    client_id = request.client.host if request.client else "unknown"

    try:
        if not is_allowed(client_id, redis_client):
            return JSONResponse(
                status_code=429,
                content={"detail": "Too Many Requests"}
            )
    except Exception:
        # If Redis fails, allow the request (fail-open strategy)
        # In production, you might want to log this and use a fail-closed strategy
        pass

    return await call_next(request)


@app.get("/health")
def health():
    return {"status": "ok"}
