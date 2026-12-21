@echo off
setlocal
for %%D in ("%~dp0..") do set "base=%%~fD"
set "UV_CACHE_DIR=%base%\_cache\uv"
set "UV_PYTHON_INSTALL_DIR=%base%\_cache\python"
set "PIP_CACHE_DIR=%base%\_cache\pip"
set "HF_HOME=%base%\_cache\hf"
set "HF_HUB_DISABLE_IMPLICIT_TOKEN=1"
set "HF_TOKEN="
set "TORCH_HOME=%base%\_cache\torch"
set "CUDA_CACHE_PATH=%base%\_cache\mh2_cuda"
set "TORCHINDUCTOR_CACHE_DIR=%base%\_cache\mh2_inductor"
set "TRITON_CACHE_DIR=%base%\_cache\mh2_triton"
set "TRITON_HOME=%base%\_cache\mh2_triton"
set "WARP_CACHE_PATH=%base%\_cache\mh2_warp"
set "TEMP=%base%\_cache\mh2_temp"
set "TMP=%TEMP%"
set "XDG_CACHE_HOME=%~dp0models"
set "ANNY_ROOT_DIR=%~dp0models\anny"
set "ANNY_CACHE_DIR=%~dp0models\anny_cache"
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
"%~dp0.venv\Scripts\python.exe" -u "%~dp0run.py" %*
exit /b %errorlevel%
