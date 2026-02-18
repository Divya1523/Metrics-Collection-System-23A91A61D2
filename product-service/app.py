import os
import json
from datetime import datetime
from fastapi import FastAPI, Response
from fastapi.responses import PlainTextResponse

app = FastAPI()

LOG_FILE_PATH = "/var/log/app/app.log"
SERVICE_NAME = os.getenv("SERVICE_NAME", "product-service")

# In-memory counter for metrics
http_requests_total = 0


def write_log(level: str, message: str):
    log_entry = {
        "level": level,
        "message": message,
        "timestamp": datetime.utcnow().isoformat()
    }

    os.makedirs(os.path.dirname(LOG_FILE_PATH), exist_ok=True)

    with open(LOG_FILE_PATH, "a") as f:
        f.write(json.dumps(log_entry) + "\n")


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/users")
def get_users():
    global http_requests_total
    http_requests_total += 1

    write_log("info", "GET /users called")

    return {"users": ["Alice", "Bob", "Charlie"]}


@app.get("/metrics")
def metrics():
    global http_requests_total

    metrics_output = f"""# HELP http_requests_total The total number of HTTP requests.
# TYPE http_requests_total counter
http_requests_total{{method="GET",path="/users"}} {http_requests_total}
"""

    return PlainTextResponse(
        content=metrics_output,
        media_type="text/plain"
    )
