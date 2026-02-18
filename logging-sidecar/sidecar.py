import os
import time
import json
import requests

LOG_FILE_PATH = "/var/log/app/app.log"
SERVICE_NAME = os.getenv("SERVICE_NAME", "unknown-service")
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
LOG_AGGREGATOR_URL = os.getenv("LOG_AGGREGATOR_URL")

POLL_INTERVAL = 1  # seconds


def enrich_log(log_entry: dict) -> dict:
    log_entry["service_name"] = SERVICE_NAME
    log_entry["environment"] = ENVIRONMENT
    return log_entry


def send_log(log_entry: dict):
    try:
        response = requests.post(LOG_AGGREGATOR_URL, json=log_entry, timeout=2)
        if response.status_code != 202:
            print(f"Failed to send log: {response.status_code}")
    except Exception as e:
        print(f"Error sending log: {e}")


def tail_file():
    print(f"Starting logging sidecar for {SERVICE_NAME}")

    # Wait until log file exists
    while not os.path.exists(LOG_FILE_PATH):
        print("Waiting for log file...")
        time.sleep(1)

    with open(LOG_FILE_PATH, "r") as file:
        file.seek(0, os.SEEK_END)

        while True:
            line = file.readline()

            if not line:
                time.sleep(POLL_INTERVAL)
                continue

            try:
                log_entry = json.loads(line.strip())
                enriched_log = enrich_log(log_entry)
                send_log(enriched_log)
            except json.JSONDecodeError:
                print("Invalid JSON log line")


if __name__ == "__main__":
    tail_file()
