@echo off
setlocal
for %%I in ("%~dp0..") do set "BASE=%%~fI"
set "UV_CACHE_DIR=%BASE%\_cache\uv"
set "UV_PYTHON_INSTALL_DIR=%BASE%\_cache\python"
set "PIP_CACHE_DIR=%BASE%\_cache\pip"
set "HF_HOME=%BASE%\_cache\hf"
set "TORCH_HOME=%BASE%\_cache\torch"
set "FAB_HOME=%~dp0models"
set "FAB_WEIGHTS=%FAB_HOME%"
set "HF_HUB_DISABLE_IMPLICIT_TOKEN=1"
set "HF_HUB_OFFLINE=1"
set "HF_TOKEN="
set "CUDA_CACHE_PATH=%BASE%\_cache\fab_cuda"
set "TORCHINDUCTOR_CACHE_DIR=%BASE%\_cache\fab_inductor"
set "TRITON_CACHE_DIR=%BASE%\_cache\fab_triton"
set "TEMP=%BASE%\_cache\fab_temp"
set "TMP=%TEMP%"
set "PYTHONDONTWRITEBYTECODE=1"
set "PYTHONPATH=%~dp0third_party\FAB;%BASE%\common"
"%~dp0.venv\Scripts\python.exe" -X utf8 -u "%~dp0run.py" %*
exit /b %errorlevel%
