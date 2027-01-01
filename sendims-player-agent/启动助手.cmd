@echo off
setlocal
cd /d "%~dp0" || exit /b 1
where.exe node.exe >nul 2>&1 || (echo Please install Node.js 22.12+ first. & pause & exit /b 1)
if not exist dist\index.html (
    if not exist node_modules call npm.cmd ci --ignore-scripts
    call npm.cmd run build || (pause & exit /b 1)
)
node.exe serve.mjs --open
if errorlevel 1 pause
