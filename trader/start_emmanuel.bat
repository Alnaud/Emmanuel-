@echo off
REM Starts Emmanuel's demo trader and restarts it if it ever stops.
REM MetaTrader 5 is opened automatically if it isn't already.
title Emmanuel trader (demo)
cd /d "%~dp0"
REM Use Python 3.13 if it is installed (the MetaTrader5 package does not support 3.15 yet).
set PY=python
py -3.13 -c "import MetaTrader5" >nul 2>&1 && set PY=py -3.13
:loop
echo.
echo [%date% %time%] Starting Emmanuel...
%PY% emmanuel_mt5.py run
echo [%date% %time%] Emmanuel stopped. Restarting in 2 minutes. Close this window to stop him for good.
timeout /t 120 /nobreak >nul
goto loop
