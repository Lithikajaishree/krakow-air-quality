from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw straight into image files, no window needed
import matplotlib.pyplot as plt

import db
import queries

CHARTS_DIR = Path(__file__).parent / "charts"

HOURLY = "SELECT time, pm2_5 FROM readings ORDER BY time"

WHO_DAILY_PM25 = 15  # WHO 2021 guideline for the 24-hour average, in ug/m3


def line_chart(conn):
    """PM2.5 for every hour, drawn as a line."""
    rows = queries.run_query(conn, HOURLY)
    times = [datetime.fromisoformat(row[0]) for row in rows]
    values = [row[1] for row in rows]

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(times, values, color="tab:red")
    ax.set_title("Kraków: hourly PM2.5")
    ax.set_xlabel("Time")
    ax.set_ylabel("PM2.5 (µg/m³)")
    ax.grid(True, alpha=0.3)
    fig.autofmt_xdate()  # tilt the dates so they don't overlap

    path = CHARTS_DIR / "hourly_pm25.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def bar_chart(conn):
    """Average PM2.5 per day, drawn as bars."""
    rows = queries.run_query(conn, queries.DAILY_AVERAGE)
    days = [row[0] for row in rows]
    averages = [row[1] for row in rows]

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(days, averages, color="tab:blue")
    ax.axhline(WHO_DAILY_PM25, color="black", linestyle="--",
               label=f"WHO 24h guideline ({WHO_DAILY_PM25} µg/m³)")
    ax.set_title("Kraków: daily average PM2.5")
    ax.set_xlabel("Day")
    ax.set_ylabel("PM2.5 (µg/m³)")
    ax.legend(loc="upper left")

    path = CHARTS_DIR / "daily_average_pm25.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


if __name__ == "__main__":
    CHARTS_DIR.mkdir(exist_ok=True)
    conn = db.get_connection()
    print("Saved:", line_chart(conn))
    print("Saved:", bar_chart(conn))
    conn.close()