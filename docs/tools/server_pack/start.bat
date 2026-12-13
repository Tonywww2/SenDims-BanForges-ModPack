@echo off
setlocal
cd /d "%~dp0" || exit /b 1
if not defined SDBF_JAVA if defined JAVA_HOME set "SDBF_JAVA=%JAVA_HOME%\bin\java.exe"
if not defined SDBF_JAVA set "SDBF_JAVA=java"
"%SDBF_JAVA%" -Dfile.encoding=UTF-8 InstallMods.java || goto failed
if /i "%~1"=="--mods-only" exit /b 0
set "FORGE_DIR=libraries\net\minecraftforge\forge\@VERSION@"
set "INSTALLER=forge-@VERSION@-installer.jar"
if exist "%FORGE_DIR%\win_args.txt" if exist "%FORGE_DIR%\forge-@VERSION@-server.jar" if exist "%FORGE_DIR%\forge-@VERSION@-universal.jar" goto ready
echo Installing Forge @VERSION@ with Java 21. Internet access is required.
if exist "%INSTALLER%" goto verify
curl.exe -fL --retry 3 --proto "=https" --proto-redir "=https" -o "%INSTALLER%.part" "@URL@" || goto failed
move /Y "%INSTALLER%.part" "%INSTALLER%" >nul || goto failed
:verify
powershell.exe -NoProfile -NonInteractive -Command "$ErrorActionPreference = 'Stop'; $sha = [Security.Cryptography.SHA256]::Create(); $bytes = [IO.File]::ReadAllBytes([IO.Path]::GetFullPath($env:INSTALLER)); if ([BitConverter]::ToString($sha.ComputeHash($bytes)).Replace('-', '') -ne '@SHA256@') { throw 'Forge installer hash mismatch' }" || goto failed
"%SDBF_JAVA%" -jar "%INSTALLER%" --installServer . || goto failed
if not exist "%FORGE_DIR%\forge-@VERSION@-server.jar" goto failed
:ready
if /i "%~1"=="--install-only" exit /b 0
"%SDBF_JAVA%" @user_jvm_args.txt @"%FORGE_DIR%\win_args.txt" nogui %*
if errorlevel 1 goto failed
exit /b 0
:failed
echo Setup or launch failed. Check JDK 21, the network, installer hash and logs.
if "%~1"=="" pause
exit /b 1
