@echo off
setlocal
set "UV_CACHE_DIR=%~dp0..\_cache\uv"
set "UV_PYTHON_INSTALL_DIR=%~dp0..\_cache\python"
set "PIP_CACHE_DIR=%~dp0..\_cache\pip"
set "HF_HOME=%~dp0..\_cache\hf"
set "TORCH_HOME=%~dp0..\_cache\torch"
set "HF_HUB_DISABLE_IMPLICIT_TOKEN=1"
set "CUDA_CACHE_PATH=%~dp0..\_cache\cuda"
set "RF_HOME=%~dp0models\rfdetr"
set "TEMP=%~dp0models\scratch"
set "TMP=%TEMP%"
if not exist "%TEMP%" mkdir "%TEMP%"
"%~dp0.venv\Scripts\python.exe" -u "%~dp0run.py" %*
exit /b %ERRORLEVEL%
