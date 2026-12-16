@echo off
REM Starts Emmanuel's demo trader and restarts it if it ever stops.
REM MetaTrader 5 is opened automatically if it isn't already.
title Emmanuel trader (demo)
cd /d "%~dp0"
:loop
echo.
echo [%date% %time%] Starting Emmanuel...
python emmanuel_mt5.py run
echo [%date% %time%] Emmanuel stopped. Restarting in 2 minutes. Close this window to stop him for good.
timeout /t 120 /nobreak >nul
goto loop
