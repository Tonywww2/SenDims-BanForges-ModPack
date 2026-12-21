@echo off
setlocal
cd /d "%~dp0" || exit /b 1
if not defined SDBF_JAVA if defined JAVA_HOME set "SDBF_JAVA=%JAVA_HOME%\bin\java.exe"
if not defined SDBF_JAVA set "SDBF_JAVA=java"
set "SETUP=win"
if /i "%~1"=="--mods-only" set "SETUP=--mods-only"
echo [SDBF 1/4] Checking the mod list and local files...
"%SDBF_JAVA%" -Dfile.encoding=UTF-8 InstallMods.java %SETUP% || goto failed
if /i "%~1"=="--mods-only" exit /b 0
if /i "%~1"=="--install-only" (
    echo [SDBF] Installation complete. Server not started.
    exit /b 0
)
set "FORGE_DIR=libraries\net\minecraftforge\forge\@VERSION@"
echo [SDBF 4/4] Starting Minecraft. Wait for the server's Done message.
start "" /b "%SDBF_JAVA%" -Xmx64m -XX:+UseSerialGC -XX:TieredStopAtLevel=1 StartupProgress.java
"%SDBF_JAVA%" @user_jvm_args.txt @"%FORGE_DIR%\win_args.txt" nogui %*
if errorlevel 1 goto failed
exit /b 0
:failed
echo Setup or launch failed. Check JDK 21, the network, installer hash and logs.
if "%~1"=="" pause
exit /b 1
