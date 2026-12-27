@echo off
title Nocom
cd /d "%~dp0"
set PYTHONPATH=
set PYTHONHOME=
set P=
for %%d in (. .. Nocom ..\Nocom ..\..) do if not defined P if exist "%%d\python\python.exe" set "P=%%~fd\python\python.exe"
if not defined P (
  echo Move the folder "Nocom-FIX" into your "Nocom" folder, next to RENDER.bat, and start FIX.bat again.
  pause
  exit /b
)
"%P%" -X utf8 fix_nc.py
echo.
pause
