@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
set PYTHONUNBUFFERED=1
"D:\software\python3.6\python.exe" src\local_update.py >> local_update.log 2>&1
