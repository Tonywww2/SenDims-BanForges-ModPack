@echo off
setlocal
cd /d "%~dp0"
python -X utf8 -u "docs\tools\server_pack\pack.py" --curseforge %*
set "rc=%errorlevel%"
if "%~1"=="" pause
exit /b %rc%
