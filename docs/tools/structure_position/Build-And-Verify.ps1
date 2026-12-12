param(
    [string]$MinecraftRoot = (Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path,
    [string]$JavaBin = 'C:\Program Files\Java\graalvm-jdk-21.0.5+9.1\bin',
    [string]$PrismLibraries = (Join-Path $env:APPDATA 'PrismLauncher/libraries'),
    [string]$BuildRoot = ''
)
$ErrorActionPreference = 'Stop'
if (-not $BuildRoot) { $BuildRoot = Join-Path $MinecraftRoot '.codex-tmp/structure-position-verification' }
$builder = Join-Path $BuildRoot 'builder'
New-Item -ItemType Directory -Path $builder -Force | Out-Null
$dependencies = @('asm','asm-tree','asm-analysis','asm-commons') | ForEach-Object {
    Join-Path $PrismLibraries "org/ow2/asm/$_/9.9.1/$_-9.9.1.jar"
}
$dependencies += @(
    (Join-Path $PrismLibraries 'cpw/mods/modlauncher/10.0.9/modlauncher-10.0.9.jar'),
    (Join-Path $PrismLibraries 'org/slf4j/slf4j-api/2.0.1/slf4j-api-2.0.1.jar'),
    (Join-Path $MinecraftRoot 'mods/hotai-1.0.jar')
)
$forge = Join-Path $PrismLibraries 'net/minecraftforge/forge/1.20.1-47.4.28/forge-1.20.1-47.4.28-client.jar'
foreach ($library in ($dependencies + $forge)) {
    if (-not (Test-Path -LiteralPath $library -PathType Leaf)) { throw "Missing dependency $library" }
}
$classpath = ($dependencies + $builder) -join ';'
& (Join-Path $JavaBin 'javac.exe') --release 17 -proc:none -encoding UTF-8 -cp $classpath -d $builder (Join-Path $PSScriptRoot 'PatchStructure.java') (Join-Path $PSScriptRoot 'TemplatePool.java')
if ($LASTEXITCODE -ne 0) { throw 'Compilation failed' }
& (Join-Path $JavaBin 'java.exe') -Xverify:all -cp $classpath PatchStructure $forge $BuildRoot
if ($LASTEXITCODE -ne 0) { throw 'Structure position patch verification failed' }
