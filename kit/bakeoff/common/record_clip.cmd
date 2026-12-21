@echo off
setlocal
set "UV_CACHE_DIR=%~dp0..\_cache\uv"
set "UV_PYTHON_INSTALL_DIR=%~dp0..\_cache\python"
set "PIP_CACHE_DIR=%~dp0..\_cache\pip"
set "HF_HOME=%~dp0..\_cache\hf"
set "TORCH_HOME=%~dp0..\_cache\torch"
"%~dp0.venv\Scripts\python.exe" "%~dp0record_clip.py" %*
exit /b %errorlevel%
