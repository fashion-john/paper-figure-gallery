@echo off
setlocal
cd /d "%~dp0"
python -u gallery.py --open
if errorlevel 1 pause
