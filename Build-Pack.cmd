@echo off
setlocal
cd /d "%~dp0" || exit /b 1
python -X utf8 -u "docs\tools\server_pack\release.py" %*
set "rc=%errorlevel%"
if "%~1"=="" pause
exit /b %rc%
