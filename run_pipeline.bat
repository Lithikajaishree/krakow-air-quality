@echo off
cd /d "%~dp0"
if not exist logs mkdir logs

echo ===== %date% %time% ===== >> logs\run.log

".venv\Scripts\python.exe" fetch.py >> logs\run.log 2>&1
if errorlevel 1 (
    echo FETCH FAILED >> logs\run.log
    exit /b 1
)

".venv\Scripts\python.exe" charts.py >> logs\run.log 2>&1
echo Finished OK >> logs\run.log