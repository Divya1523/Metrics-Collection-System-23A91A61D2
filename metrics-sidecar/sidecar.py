import os
import time
import requests
from fastapi import FastAPI, Response
from fastapi.responses import PlainTextResponse
import threading

APP_METRICS_URL = os.getenv("APP_METRICS_URL")
SERVICE_NAME = os.getenv("SERVICE_NAME", "unknown-service")
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")

SCRAPE_INTERVAL = 15  # seconds

app = FastAPI()

latest_metrics = ""


def enrich_metrics(metrics_text: str) -> str:
    enriched_lines = []

    for line in metrics_text.splitlines():
        if line.startswith("#") or line.strip() == "":
            enriched_lines.append(line)
            continue

        # Insert labels before closing brace or create new label set
        if "{" in line:
            metric_name, rest = line.split("{", 1)
            labels, value = rest.split("}", 1)
            labels += f',service_name="{SERVICE_NAME}",environment="{ENVIRONMENT}"'
            enriched_line = f"{metric_name}{{{labels}}}{value}"
        else:
            # No labels originally
            metric_name, value = line.split(" ", 1)
            enriched_line = (
                f'{metric_name}{{service_name="{SERVICE_NAME}",environment="{ENVIRONMENT}"}} {value}'
            )

        enriched_lines.append(enriched_line)

    return "\n".join(enriched_lines) + "\n"


def scrape_metrics():
    global latest_metrics

    while True:
        try:
            response = requests.get(APP_METRICS_URL, timeout=5)
            if response.status_code == 200:
                latest_metrics = enrich_metrics(response.text)
        except Exception as e:
            print(f"Error scraping metrics: {e}")

        time.sleep(SCRAPE_INTERVAL)


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/metrics")
def metrics():
    return PlainTextResponse(
        content=latest_metrics,
        media_type="text/plain"
    )


if __name__ == "__main__":
    thread = threading.Thread(target=scrape_metrics)
    thread.daemon = True
    thread.start()

    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=9100)
