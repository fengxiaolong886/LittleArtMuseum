@echo off
setlocal
cd /d "%~dp0"
title Little Art Museum - Keep this window open
python -B -c "import PIL" >nul 2>&1
if errorlevel 1 (
 echo Python and Pillow are required. Check your Python installation.
 pause
 exit /b 1
)
python -B studio/server.py
if errorlevel 1 pause
