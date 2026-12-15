import sqlite3

import db
import fetch


def make_data(rows):
    """Build a fake API answer from a list of (time, pm10, pm2_5, no2) rows."""
    times, pm10, pm2_5, no2 = zip(*rows)
    return {
        "hourly": {
            "time": list(times),
            "pm10": list(pm10),
            "pm2_5": list(pm2_5),
            "nitrogen_dioxide": list(no2),
        }
    }


def test_parse_keeps_good_rows():
    data = make_data([("2020-01-01T00:00", 20.0, 15.0, 10.0)])

    result = fetch.parse_readings(data)

    assert result == [("2020-01-01T00:00", 20.0, 15.0, 10.0)]


def test_parse_skips_missing_and_placeholder_rows():
    data = make_data([
        ("2020-01-01T00:00", 20.0, 15.0, 10.0),  # good row
        ("2020-01-01T01:00", None, None, None),  # missing values
        ("2020-01-01T02:00", 0.0, 0.0, 0.0),     # placeholder zeros
    ])

    result = fetch.parse_readings(data)

    assert len(result) == 1
    assert result[0][0] == "2020-01-01T00:00"


def test_insert_ignores_duplicates():
    conn = sqlite3.connect(":memory:")  # temporary database, only in memory
    db.create_table(conn)
    rows = [("2020-01-01T00:00", 20.0, 15.0, 10.0)]

    first = db.insert_readings(conn, rows)
    second = db.insert_readings(conn, rows)  # same row again

    count = conn.execute("SELECT COUNT(*) FROM readings").fetchone()[0]
    assert first == 1
    assert second == 0
    assert count == 1