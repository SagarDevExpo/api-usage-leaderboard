# Real-Time API Usage Leaderboard

This project tracks which clients/users consume the most API calls in real-time using **Python (FastAPI)** and **Redis**.

## Features
- **FastAPI Middleware**: Intercepts every request and logs usage.
- **Redis Sorted Sets**: Efficiently handles real-time ranking and score increments.
- **Live Dashboard**: A simple HTML dashboard that polls the leaderboard every 2 seconds.
- **Simulate Users**: Easily simulate different clients using the `X-API-Key` header.

## Prerequisites
- Python 3.10+
- Redis (installed locally or via Docker)

## Quick Start (Using Docker)

1. **Run the application**:
   ```bash
   docker-compose up --build
   ```
2. **Open the dashboard**: [http://localhost:8000/dashboard](http://localhost:8000/dashboard)

## Manual Setup

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
2. **Start Redis server** (ensure it's running on localhost:6379).
3. **Run the app**:
   ```bash
   uvicorn main:app --reload
   ```

## How to Test / Simulate Traffic

You can use `curl` to simulate different users making API calls.

**User "Alice" calls the API:**
```bash
curl -H "X-API-Key: alice" http://localhost:8000/hello
```

**User "Bob" calls the API 5 times:**
```bash
for i in {1..5}; do curl -H "X-API-Key: bob" http://localhost:8000/data; done
```

**View the Leaderboard JSON:**
```bash
curl http://localhost:8000/leaderboard
```

## API Endpoints
- `GET /hello`: Sample endpoint.
- `GET /data`: Sample endpoint.
- `GET /leaderboard`: Returns top 10 most active clients.
- `GET /dashboard`: HTML view of the rankings.
- `DELETE /leaderboard`: Resets all stats.
