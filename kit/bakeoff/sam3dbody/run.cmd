@echo off
setlocal
set "HF_TOKEN="
set "UV_CACHE_DIR=%~dp0..\_cache\uv"
set "UV_PYTHON_INSTALL_DIR=%~dp0..\_cache\python"
set "PIP_CACHE_DIR=%~dp0..\_cache\pip"
set "HF_HOME=%~dp0..\_cache\hf"
set "TORCH_HOME=%~dp0..\_cache\torch"
set "YOLO_CONFIG_DIR=%~dp0..\_cache\sam_yolo"
set "MPLCONFIGDIR=%~dp0..\_cache\sam_mpl"
set "TEMP=%~dp0..\_cache"
set "TMP=%TEMP%"
set "PYTHONUTF8=1"
set "HF_HUB_OFFLINE=1"
set "LAYER_DTYPE=fp32"
set "SKIP_KEYPOINT_PROMPT=0"
set "MHR_NO_CORRECTIVES=0"
"%~dp0.venv\Scripts\python.exe" -u "%~dp0run.py" %*
exit /b %errorlevel%
