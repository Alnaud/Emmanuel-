@echo off
REM Stops Emmanuel from starting by himself.
schtasks /delete /f /tn "Emmanuel Trader"
pause
