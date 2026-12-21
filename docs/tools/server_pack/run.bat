@echo off
cd /d "%~dp0"
if not defined SDBF_JAVA if exist "C:\Program Files\Java\graalvm-jdk-21.0.5+9.1\bin\java.exe" set "SDBF_JAVA=C:\Program Files\Java\graalvm-jdk-21.0.5+9.1\bin\java.exe"
if not defined SDBF_JAVA set "SDBF_JAVA=java"
echo [SDBF] Starting Minecraft. Wait for the server's Done message.
start "" /b "%SDBF_JAVA%" -Xmx64m -XX:+UseSerialGC -XX:TieredStopAtLevel=1 StartupProgress.java
"%SDBF_JAVA%" @user_jvm_args.txt @libraries/net/minecraftforge/forge/@VERSION@/win_args.txt nogui %*
if errorlevel 1 (
    if "%~1"=="" pause
    exit /b 1
)
