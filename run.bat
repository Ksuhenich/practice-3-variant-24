@echo off
setlocal
cd /d "%~dp0"
set "PYTHONPATH=%~dp0src"
if defined PYTHON_EXE (
  "%PYTHON_EXE%" -m uvm %*
) else (
  py -3 -m uvm %*
)
exit /b %errorlevel%
