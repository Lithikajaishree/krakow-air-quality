import sqlite3
from pathlib import Path

# Always put the database next to this file, wherever the script is started from
DB_PATH = Path(__file__).parent / "air_quality.db"


def get_connection():
    """Open (or create) the database file."""
    return sqlite3.connect(DB_PATH)


def create_table(conn):
    """Create the readings table if it doesn't exist yet."""
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS readings (
            id    INTEGER PRIMARY KEY,
            time  TEXT NOT NULL UNIQUE,
            pm10  REAL,
            pm2_5 REAL,
            no2   REAL
        )
        """
    )
    conn.commit()
    def insert_readings(conn, readings):
        """Save rows into the table. Hours that already exist are skipped.
        Returns how many NEW rows were saved."""
    before = conn.total_changes
    conn.executemany(
        "INSERT OR IGNORE INTO readings (time, pm10, pm2_5, no2) VALUES (?, ?, ?, ?)",
        readings,
    )
    conn.commit()
    return conn.total_changes - before


if __name__ == "__main__":
    conn = get_connection()
    create_table(conn)
    # show the columns so we can check the table is right
    for column in conn.execute("PRAGMA table_info(readings)"):
        print(column)
    conn.close()