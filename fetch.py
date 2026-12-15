import logging
import sys
import time
from datetime import datetime
from zoneinfo import ZoneInfo

import requests

import db

URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
TIMEZONE = "Europe/Warsaw"
MAX_ATTEMPTS = 3
WAIT_SECONDS = 5

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
log = logging.getLogger(__name__)


def fetch_data():
    """Ask the API for data. Try up to 3 times before giving up."""
    params = {
        "latitude": 50.06,
        "longitude": 19.94,
        "hourly": "pm10,pm2_5,nitrogen_dioxide",
        "timezone": TIMEZONE,
        "past_days": 3,      # also get the last 3 days
        "forecast_days": 1,  # and today (future hours are filtered out later)
    }
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            response = requests.get(URL, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except (requests.exceptions.RequestException, ValueError) as error:
            log.warning("Attempt %d of %d failed: %s", attempt, MAX_ATTEMPTS, error)
            if attempt == MAX_ATTEMPTS:
                raise  # out of attempts: pass the error on
            time.sleep(WAIT_SECONDS * attempt)  # wait 5 s, then 10 s


def parse_readings(data):
    """Turn the JSON into a clean list of (time, pm10, pm2_5, no2) rows.
    Only hours that have already passed are kept."""
    if "hourly" not in data:
        raise ValueError("The API answer has no 'hourly' data")

    now = datetime.now(ZoneInfo(TIMEZONE)).replace(tzinfo=None)
    hourly = data["hourly"]
    readings = []

    for hour, pm10, pm2_5, no2 in zip(
            hourly["time"],
            hourly["pm10"],
            hourly["pm2_5"],
            hourly["nitrogen_dioxide"],
    ):
        # skip hours that are still in the future (they are forecasts)
        if datetime.fromisoformat(hour) > now:
            continue
        # skip hours where the API has no value
        if pm10 is None or pm2_5 is None or no2 is None:
            continue
        # skip placeholder rows where everything is exactly 0
        if pm10 == 0 and pm2_5 == 0 and no2 == 0:
            continue
        readings.append((hour, pm10, pm2_5, no2))

    return readings


def main():
    """Run one fetch. Returns 0 if it worked and 1 if it failed."""
    try:
        data = fetch_data()
        readings = parse_readings(data)
    except (requests.exceptions.RequestException, ValueError, KeyError) as error:
        log.error("Could not get data: %s", error)
        return 1

    conn = db.get_connection()
    try:
        db.create_table(conn)
        new_rows = db.insert_readings(conn, readings)
        total = conn.execute("SELECT COUNT(*) FROM readings").fetchone()[0]
    finally:
        conn.close()  # always close, even if something went wrong

    log.info("Rows from API: %d | new rows saved: %d | total in table: %d",
             len(readings), new_rows, total)
    return 0


if __name__ == "__main__":
    sys.exit(main())