from fastapi import FastAPI, status
from pydantic import BaseModel
from typing import List
from fastapi.responses import JSONResponse

app = FastAPI()

# In-memory storage for last 10 logs
logs: List[dict] = []


class LogEntry(BaseModel):
    level: str
    message: str
    timestamp: str
    service_name: str
    environment: str


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/logs")
def receive_log(log: LogEntry):
    global logs

    logs.append(log.dict())

    # Keep only last 10 logs
    if len(logs) > 10:
        logs = logs[-10:]

    return JSONResponse(
        content={"status": "accepted"},
        status_code=status.HTTP_202_ACCEPTED
    )


@app.get("/logs")
def get_logs():
    return logs
