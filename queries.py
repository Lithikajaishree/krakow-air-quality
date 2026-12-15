import db

DAILY_AVERAGE = """
    SELECT substr(time, 1, 10) AS day,
           ROUND(AVG(pm2_5), 1) AS avg_pm2_5,
           COUNT(*) AS hours
    FROM readings
    GROUP BY day
    ORDER BY day
"""

WORST_HOURS = """
    SELECT time, pm10, pm2_5, no2
    FROM readings
    ORDER BY pm2_5 DESC
    LIMIT 5
"""

AVERAGE_BY_HOUR = """
    SELECT substr(time, 12, 2) AS hour,
           ROUND(AVG(pm2_5), 1) AS avg_pm2_5
    FROM readings
    GROUP BY hour
    ORDER BY hour
"""


def run_query(conn, sql):
    """Run a SELECT query and return all rows."""
    return conn.execute(sql).fetchall()


if __name__ == "__main__":
    conn = db.get_connection()

    print("Daily average PM2.5:")
    for row in run_query(conn, DAILY_AVERAGE):
        print("  ", row)

    print("\nTop 5 worst hours (by PM2.5):")
    for row in run_query(conn, WORST_HOURS):
        print("  ", row)

    print("\nAverage PM2.5 by hour of day:")
    for row in run_query(conn, AVERAGE_BY_HOUR):
        print("  ", row)

    conn.close()