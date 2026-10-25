@echo off
rem Starts CottonKavach for a demo: backend, frontend and the ngrok link.
rem Phone app address (never changes): https://cufflink-trifle-wriggly.ngrok-free.dev
rem Keep all three windows open during the demo. Close them to stop.

cd /d "%~dp0"

start "CottonKavach backend" cmd /k "cd /d backend && venv_new\Scripts\python.exe -m uvicorn main:app --port 8000 --host 0.0.0.0"
start "CottonKavach frontend" cmd /k "cd /d frontend && npx vite --port 5173 --host"

rem Give the servers a few seconds before opening the link.
timeout /t 10 /nobreak >nul
start "CottonKavach link (ngrok)" cmd /k "ngrok http 5173 --url=https://cufflink-trifle-wriggly.ngrok-free.dev"

echo.
echo CottonKavach is starting.
echo Open the CottonKavach app on your phone, or visit:
echo   https://cufflink-trifle-wriggly.ngrok-free.dev
echo.
pause
