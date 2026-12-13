param(
    [string]$MinecraftRoot = (Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path,
    [string]$JavaBin = 'C:\Program Files\Java\graalvm-jdk-21.0.5+9.1\bin',
    [string]$PrismLibraries = (Join-Path $env:APPDATA 'PrismLauncher/libraries'),
    [string]$BuildRoot = (Join-Path $MinecraftRoot 'docs/archive/pack-fixes-build')
)
$ErrorActionPreference = 'Stop'
$builder = Join-Path $BuildRoot 'builder'
New-Item -ItemType Directory -Force -Path $builder | Out-Null
$dependencies = @('asm', 'asm-tree', 'asm-analysis') | ForEach-Object {
    Join-Path $PrismLibraries "org/ow2/asm/$_/9.9.1/$_-9.9.1.jar"
}
$dependencies += @(
    (Join-Path $PrismLibraries 'org/slf4j/slf4j-api/2.0.1/slf4j-api-2.0.1.jar'),
    (Join-Path $PrismLibraries 'cpw/mods/modlauncher/10.0.9/modlauncher-10.0.9.jar'),
    (Join-Path $MinecraftRoot 'mods/hotai-1.0.jar')
)
$classpath = ($dependencies + $builder) -join ';'
& (Join-Path $JavaBin 'javac.exe') --release 17 -proc:none -encoding UTF-8 -cp $classpath -d $builder (Join-Path $PSScriptRoot 'PackFixes.java')
if ($LASTEXITCODE -ne 0) { throw 'Pack patch compilation failed' }
& (Join-Path $JavaBin 'java.exe') -Xverify:all -cp $classpath PackFixes $MinecraftRoot $BuildRoot (Join-Path $PSScriptRoot 'targets.txt')
if ($LASTEXITCODE -ne 0) { throw 'Pack patch verification failed' }
