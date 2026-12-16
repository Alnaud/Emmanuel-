@echo off
REM Makes Emmanuel start by himself every time you sign in to Windows.
cd /d "%~dp0"
schtasks /create /f /tn "Emmanuel Trader" /sc onlogon /delay 0002:00 /tr "\"%~dp0start_emmanuel.bat\"" >nul
if errorlevel 1 (
  echo Could not create the task. Right-click this file and choose "Run as administrator", then try again.
) else (
  echo Done. Emmanuel will start 2 minutes after you sign in to Windows.
  echo To start him right now, double-click start_emmanuel.bat
)
pause
