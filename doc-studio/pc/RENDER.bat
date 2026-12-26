@echo off
title MC Case - film
cd /d "%~dp0"
set PYTHONPATH=
set PYTHONHOME=
python\python.exe -X utf8 render_pc.py
echo.
pause
