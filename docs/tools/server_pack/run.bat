@echo off
cd /d "%~dp0"
if not defined SDBF_JAVA if exist "C:\Program Files\Java\graalvm-jdk-21.0.5+9.1\bin\java.exe" set "SDBF_JAVA=C:\Program Files\Java\graalvm-jdk-21.0.5+9.1\bin\java.exe"
if not defined SDBF_JAVA set "SDBF_JAVA=java"
"%SDBF_JAVA%" @user_jvm_args.txt @libraries/net/minecraftforge/forge/@VERSION@/win_args.txt nogui %*
if errorlevel 1 pause
