import os
import time
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import redis
from typing import List, Dict

app = FastAPI(title="API Usage Leaderboard")

# Redis Configuration
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_DB = int(os.getenv("REDIS_DB", 0))

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB, decode_responses=True)

LEADERBOARD_KEY = "api_usage_leaderboard"

# Middleware to track API calls
@app.middleware("http")
async def track_api_usage(request: Request, call_next):
    # For this demo, we'll use a header 'X-API-Key' or fallback to Client IP
    client_id = request.headers.get("X-API-Key") or request.client.host
    
    # Exclude leaderboard itself from tracking
    if not request.url.path.startswith("/leaderboard"):
        # Increment the user's score in the Redis Sorted Set
        r.zincrby(LEADERBOARD_KEY, 1, client_id)
    
    response = await call_next(request)
    return response

@app.get("/")
async def root():
    return {"message": "Welcome to the API Usage Tracker. Use X-API-Key header to simulate different users."}

@app.get("/hello")
async def hello():
    return {"message": "Hello World!"}

@app.get("/data")
async def data():
    return {"data": "Some sample data package."}

@app.get("/leaderboard")
async def get_leaderboard(limit: int = 10):
    """
    Returns the top N users/clients with the highest API call counts.
    """
    # ZREVRANGE returns members sorted from high to low score
    top_users = r.zrevrange(LEADERBOARD_KEY, 0, limit - 1, withscores=True)
    
    return [
        {"client_id": user, "call_count": int(score)}
        for user, score in top_users
    ]

@app.delete("/leaderboard")
async def reset_leaderboard():
    r.delete(LEADERBOARD_KEY)
    return {"message": "Leaderboard reset successfully."}

# Simple Frontend Dashboard (HTML/JS)
@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>API Usage Leaderboard</title>
        <style>
            body { font-family: sans-serif; margin: 40px; }
            table { width: 100%; border-collapse: collapse; }
            th, td { padding: 12px; border: 1px solid #ddd; text-align: left; }
            th { background-color: #f4f4f4; }
            tr:nth-child(even) { background-color: #f9f9f9; }
        </style>
    </head>
    <body>
        <h1>Real-Time API Usage Leaderboard</h1>
        <p>This table updates every 2 seconds via simple polling.</p>
        <div id="leaderboard">Loading...</div>

        <script>
            async function fetchLeaderboard() {
                const response = await fetch('/leaderboard');
                const data = await response.json();
                let html = '<table><tr><th>Rank</th><th>Client ID</th><th>Call Count</th></tr>';
                data.forEach((item, index) => {
                    html += `<tr><td>${index + 1}</td><td>${item.client_id}</td><td>${item.call_count}</td></tr>`;
                });
                html += '</table>';
                document.getElementById('leaderboard').innerHTML = html;
            }

            setInterval(fetchLeaderboard, 2000);
            fetchLeaderboard();
        </script>
    </body>
    </html>
    """
