# ShieldAPI

A lightweight API rate-limiting and abuse-prevention service built with FastAPI and Redis. ShieldAPI uses a **token bucket algorithm** to enforce request quotas per client while allowing short bursts of traffic.

## Features

- 🚀 FastAPI-based REST API
- 🪣 Token bucket rate limiting algorithm
- ⚡ Redis-backed state management
- 🐳 Dockerized for easy deployment
- 🛡️ Per-client (IP-based) rate limiting
- 🔄 Automatic token refill over time

## Rate Limiting Configuration

- **MAX_TOKENS:** 10 (maximum burst size)
- **REFILL_RATE:** 1 token per second

## Quick Start

### Local Development

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd shieldapi
   ```

2. **Start with Docker Compose**
   ```bash
   docker-compose up -d
   ```

3. **Test the API**
   ```bash
   curl http://localhost:8000/health
   ```

4. **Test rate limiting**
   ```bash
   # Make 11 rapid requests - the 11th should return 429
   for i in {1..11}; do curl -w "\n" http://localhost:8000/health; done
   ```

## API Endpoints

- `GET /health` - Health check endpoint (returns `{"status": "ok"}`)

## Project Structure

```
shieldapi/
├── app/
│   ├── main.py          # FastAPI app + middleware
│   ├── limiter.py       # Token bucket rate limiter
│   ├── redis_client.py  # Redis connection
│   └── config.py        # Rate limit configuration
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## Deployment Options

### Option 1: Railway (Easiest - Recommended)

1. **Sign up at [Railway.app](https://railway.app)**
2. **Create a new project** → "Deploy from GitHub repo"
3. **Add services:**
   - **API Service:** Connect your repo**
     - **Build Command:** (auto-detected)
     - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
     - **Environment Variables:** None needed (uses docker-compose)
   - **Redis Service:** Add Redis from Railway's marketplace
4. **Update `app/redis_client.py`** to use Railway's Redis URL:
   ```python
   import os
   import redis
   
   redis_url = os.getenv("REDIS_URL", "redis://redis:6379")
   redis_client = redis.from_url(redis_url, decode_responses=True)
   ```
5. **Deploy!** Railway will auto-deploy on git push

### Option 2: Render

1. **Sign up at [Render.com](https://render.com)**
2. **Create a new Web Service:**
   - Connect your GitHub repo
   - **Build Command:** `docker build -t shieldapi .`
   - **Start Command:** `docker-compose up`
   - **Environment:** Add `REDIS_URL` if using external Redis
3. **Add Redis:** Create a Redis instance in Render dashboard
4. **Deploy!**

### Option 3: Fly.io

1. **Install Fly CLI:** `curl -L https://fly.io/install.sh | sh`
2. **Login:** `fly auth login`
3. **Create app:** `fly launch` (follow prompts)
4. **Add Redis:** `fly redis create`
5. **Deploy:** `fly deploy`

### Option 4: DigitalOcean App Platform

1. **Sign up at [DigitalOcean](https://www.digitalocean.com)**
2. **Create App** → Connect GitHub repo
3. **Configure:**
   - **Build:** Dockerfile
   - **Run:** `docker-compose up`
4. **Add Redis:** Add managed Redis database
5. **Deploy!**

### Option 5: AWS/GCP/Azure (More Complex)

For production deployments, consider:
- **AWS:** ECS with Fargate + ElastiCache (Redis)
- **GCP:** Cloud Run + Memorystore (Redis)
- **Azure:** Container Instances + Azure Cache for Redis

## Environment Variables

For production, you may want to configure:

- `REDIS_URL` - Redis connection string (if not using docker-compose)
- `MAX_TOKENS` - Override default max tokens (modify `app/config.py`)
- `REFILL_RATE` - Override default refill rate (modify `app/config.py`)

## Testing

```bash
# Health check
curl http://localhost:8000/health

# Test rate limiting (should allow 10, then block)
for i in {1..15}; do 
  echo "Request $i:"
  curl -s -w " Status: %{http_code}\n" http://localhost:8000/health
done

# Test token refill (wait 3 seconds, should get 3 more requests)
sleep 3
curl http://localhost:8000/health
```

## License

MIT

