@echo off
"%~dp0.venv\Scripts\python.exe" "%~dp0capture_all.py" --ports 39639-39643,12351 %*
exit /b %errorlevel%
