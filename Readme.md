# Kraków Air Quality Tracker

A small Python data pipeline that collects hourly air quality data for Kraków
(PM10, PM2.5 and NO2), stores it in SQLite, analyses it with SQL, draws charts
and runs automatically every hour.

## Charts

![Hourly PM2.5](charts/hourly_pm25.png)

![Daily average PM2.5](charts/daily_average_pm25.png)

The dashed line is the WHO 24-hour guideline for PM2.5 (15 µg/m³).

## How it works

```
Open-Meteo API  ->  fetch.py (clean)  ->  SQLite  ->  queries.py (SQL)  ->  charts.py  ->  PNG charts
                         
          run_pipeline.bat, started every hour by Windows Task Scheduler
```

1. `fetch.py` downloads the last 3 days of hourly data, retries if the API is
   slow, removes missing and placeholder values, and keeps only hours that
   have already passed.
2. `db.py` saves the rows in SQLite. A `UNIQUE` constraint on the timestamp
   and `INSERT OR IGNORE` mean the script can run any number of times
   without creating duplicates.
3. `queries.py` holds the SQL: daily average, worst hours, average by hour of day.
4. `charts.py` draws the charts with Matplotlib.
5. `run_pipeline.bat` runs the steps, writes a log and stops if the fetch fails.

## Tech

Python, SQLite, SQL, Matplotlib, requests, pytest, Windows Task Scheduler, Git.

## Run it yourself (Windows)

```
git clone https://github.com/Lithikajaishree/krakow-air-quality.git
cd krakow-air-quality
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe fetch.py
.\.venv\Scripts\python.exe queries.py
.\.venv\Scripts\python.exe charts.py
```

To run the tests:

```
.\.venv\Scripts\python.exe -m pytest -v
```

To run it every hour, create a Windows Task Scheduler task that starts
`run_pipeline.bat`. Each run writes to `logs\run.log`.

## Limitations

- The data comes from the free Open-Meteo air quality API. It is
  model-based data, not readings from a single sensor.
- The data collected depends on how long the pipeline has been running,
  so daily averages are more meaningful after several days.
- The scheduled run only works while the computer is on. Gaps are filled
  at the next run, because each run asks for the last 3 days.

## Possible next steps

- More locations or pollutants
- Compare with a real measuring station
- Alerts when PM2.5 is above the WHO guideline