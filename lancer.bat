@echo off
title Christmas 2026
cd /d "%~dp0"
set "PY=python"
where py >nul 2>&1
if not errorlevel 1 set "PY=py"
%PY% -c "import numpy, PIL.ImageTk" >nul 2>&1
if errorlevel 1 %PY% -m pip install -r requirements.txt
%PY% christmas.py %*
if errorlevel 1 pause
