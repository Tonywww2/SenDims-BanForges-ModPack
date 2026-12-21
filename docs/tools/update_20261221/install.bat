@echo off
setlocal
if not defined SDBF_JAVA if defined JAVA_HOME set "SDBF_JAVA=%JAVA_HOME%\bin\java.exe"
if not defined SDBF_JAVA set "SDBF_JAVA=java"
"%SDBF_JAVA%" -jar "%~dp0install.jar" %*
set "rc=%errorlevel%"
if "%~1"=="" pause
exit /b %rc%
