# ShieldAPI — Build Guide

ShieldAPI is a lightweight API rate-limiting and abuse-prevention service built with FastAPI and Redis.  
It uses a **token bucket algorithm** to enforce request quotas per client while allowing short bursts of traffic.

---

## Architecture Overview

**Request Flow**

Client → FastAPI Middleware → Redis → API Route

- All incoming requests pass through a middleware layer.
- Redis stores rate-limit state per client.
- Requests exceeding the limit receive HTTP 429 responses.

---

## Project Structure

shieldapi/
├── app/
│ ├── main.py # FastAPI app + middleware
│ ├── limiter.py # Token bucket rate limiter
│ ├── redis_client.py # Redis connection
│ └── config.py # Rate limit configuration
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md


---

## Rate Limiting Strategy

ShieldAPI implements the **token bucket algorithm**:

- Each client has a bucket with a maximum number of tokens
- Tokens refill at a fixed rate over time
- Each request consumes one token
- If no tokens are available, the request is rejected

### Configuration
- **MAX_TOKENS:** Maximum burst size
- **REFILL_RATE:** Tokens added per second

---

## Step-by-Step Implementation

### 1. Dependencies

`requirements.txt`
```txt
fastapi
uvicorn
redis
python-dotenv

### app/redis_client.py
import redis

redis_client = redis.Redis(
    host="redis",
    port=6379,
    decode_responses=True
)

### app/limiter.py

import time

MAX_TOKENS = 10
REFILL_RATE = 1  # tokens per second

def is_allowed(client_id: str, redis):
    now = time.time()
    key = f"bucket:{client_id}"

    bucket = redis.hgetall(key)

    tokens = float(bucket.get("tokens", MAX_TOKENS))
    last = float(bucket.get("last", now))

    # Refill tokens
    tokens = min(MAX_TOKENS, tokens + (now - last) * REFILL_RATE)

    if tokens < 1:
        return False

    redis.hset(key, mapping={
        "tokens": tokens - 1,
        "last": now
    })
    return True

### app/main.py 

from fastapi import FastAPI, Request, HTTPException
from app.redis_client import redis_client
from app.limiter import is_allowed

app = FastAPI()

@app.middleware("http")
async def rate_limit(request: Request, call_next):
    client_id = request.client.host

    if not is_allowed(client_id, redis_client):
        raise HTTPException(status_code=429, detail="Too Many Requests")

    return await call_next(request)

@app.get("/health")
def health():
    return {"status": "ok"}

### Containerization / Dockerfile

FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]


### 

version: "3.9"

services:
  api:
    build: .
    ports:
      - "8000:8000"
    depends_on:
      - redis

  redis:
    image: redis:7-alpine



