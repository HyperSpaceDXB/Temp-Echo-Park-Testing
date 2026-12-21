@echo off
"%~dp0.venv\Scripts\python.exe" "%~dp0record_window.py" %*
exit /b %errorlevel%
