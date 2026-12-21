@echo off
setlocal
set "ROOT=%~dp0..\_cache"
set "UV_CACHE_DIR=%ROOT%\uv"
set "UV_PYTHON_INSTALL_DIR=%ROOT%\python"
set "PIP_CACHE_DIR=%ROOT%\pip"
set "HF_HOME=%ROOT%\hf"
set "TORCH_HOME=%ROOT%\torch"
set "HF_HUB_DISABLE_IMPLICIT_TOKEN=1"
set "HF_HUB_OFFLINE=1"
set "TEMP=%ROOT%\gemtmp"
set "TMP=%TEMP%"
if not exist "%TEMP%" mkdir "%TEMP%"
set "CUDA_CACHE_PATH=%TEMP%\cuda"
set "TORCHINDUCTOR_CACHE_DIR=%TEMP%\inductor"
set "TRITON_CACHE_DIR=%TEMP%\triton"
set "WARP_CACHE_PATH=%TEMP%\warp"
set "MPLCONFIGDIR=%TEMP%\mpl"
set "TORCH_ALLOW_TF32_CUBLAS_OVERRIDE=0"
"%~dp0.venv\Scripts\python.exe" -u "%~dp0run.py" %*
exit /b %errorlevel%
