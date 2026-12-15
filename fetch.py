from datetime import datetime
from zoneinfo import ZoneInfo

import requests

import db

URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
TIMEZONE = "Europe/Warsaw"


def fetch_data():
    """Ask the API for data and return it as a Python dictionary."""
    params = {
        "latitude": 50.06,
        "longitude": 19.94,
        "hourly": "pm10,pm2_5,nitrogen_dioxide",
        "timezone": TIMEZONE,
        "past_days": 3,      # also get the last 3 days
        "forecast_days": 1,  # and today (future hours are filtered out below)
    }
    response = requests.get(URL, params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def parse_readings(data):
    """Turn the JSON into a clean list of (time, pm10, pm2_5, no2) rows.
    Only hours that have already passed are kept."""
    now = datetime.now(ZoneInfo(TIMEZONE)).replace(tzinfo=None)
    hourly = data["hourly"]
    readings = []

    for time, pm10, pm2_5, no2 in zip(
            hourly["time"],
            hourly["pm10"],
            hourly["pm2_5"],
            hourly["nitrogen_dioxide"],
    ):
        # skip hours that are still in the future (they are forecasts)
        if datetime.fromisoformat(time) > now:
            continue
        # skip hours where the API has no value
        if pm10 is None or pm2_5 is None or no2 is None:
            continue
        # skip placeholder rows where everything is exactly 0
        if pm10 == 0 and pm2_5 == 0 and no2 == 0:
            continue
        readings.append((time, pm10, pm2_5, no2))

    return readings


if __name__ == "__main__":
    data = fetch_data()
    readings = parse_readings(data)

    conn = db.get_connection()
    db.create_table(conn)
    new_rows = db.insert_readings(conn, readings)

    total = conn.execute("SELECT COUNT(*) FROM readings").fetchone()[0]
    print("Rows from API:", len(readings))
    print("New rows saved:", new_rows)
    print("Total rows in table:", total)
    conn.close()