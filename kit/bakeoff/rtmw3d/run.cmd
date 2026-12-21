@echo off
setlocal
set "CUDA_CACHE_PATH=%~dp0models\cuda-cache"
set "TEMP=%~dp0models\tmp"
set "TMP=%TEMP%"
if not exist "%CUDA_CACHE_PATH%" mkdir "%CUDA_CACHE_PATH%" || exit /b 1
if not exist "%TEMP%" mkdir "%TEMP%" || exit /b 1
"%~dp0.venv\Scripts\python.exe" "%~dp0run.py" %*
exit /b %ERRORLEVEL%
