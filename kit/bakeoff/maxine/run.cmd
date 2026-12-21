@echo off
setlocal
set "NGC_CLI_API_KEY="
set "TEMP=%~dp0third_party\tmp"
set "TMP=%TEMP%"
set "CUDA_CACHE_PATH=%~dp0third_party\cuda_cache"
if not exist "%TEMP%" mkdir "%TEMP%"
"%~dp0..\common\.venv\Scripts\python.exe" -B "%~dp0track.py" %*
exit /b %errorlevel%
