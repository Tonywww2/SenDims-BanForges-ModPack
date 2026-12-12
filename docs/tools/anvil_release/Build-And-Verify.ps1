param(
    [string]$MinecraftRoot = '',
    [string]$JavaBin = 'C:\Program Files\Java\graalvm-jdk-21.0.5+9.1\bin',
    [string]$PrismLibraries = (Join-Path $env:APPDATA 'PrismLauncher\libraries'),
    [string]$BuildRoot = ''
)
$ErrorActionPreference = 'Stop'
if (-not $MinecraftRoot) { $MinecraftRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..\..')) }
if (-not $BuildRoot) { $BuildRoot = Join-Path $MinecraftRoot '.codex-tmp\mem-impl\anvil_release' }
$jei = Join-Path $MinecraftRoot 'mods\jei-1.20.1-forge-15.74.0.228.jar'
$hotai = Join-Path $MinecraftRoot 'mods\hotai-1.0.jar'
$builder = Join-Path $BuildRoot 'builder'
$tools = @($jei, $hotai, $builder)
$tools += @('asm','asm-tree','asm-analysis','asm-commons') | ForEach-Object {
    Join-Path $PrismLibraries "org\ow2\asm\$_\9.9.1\$_-9.9.1.jar"
}
$tools += @(
    'cpw\mods\modlauncher\10.0.9\modlauncher-10.0.9.jar',
    'org\slf4j\slf4j-api\2.0.1\slf4j-api-2.0.1.jar',
    'net\minecraft\client\1.20.1-20230612.114412\client-1.20.1-20230612.114412-srg.jar'
) | ForEach-Object { Join-Path $PrismLibraries $_ }
New-Item -ItemType Directory -Path $builder -Force | Out-Null
foreach ($p in $tools) {
    if (-not (Test-Path -LiteralPath $p)) { throw "Missing dependency: $p" }
}
$cp = $tools -join ';'
$sources = @('JeiMenuTemplate.java','PatchJeiMenus.java') | ForEach-Object { Join-Path $PSScriptRoot $_ }
& (Join-Path $JavaBin 'javac.exe') --release 17 -proc:none -encoding UTF-8 -cp $cp -d $builder @sources
if ($LASTEXITCODE -ne 0) { throw "JEI menu builder compilation failed: $LASTEXITCODE" }
& (Join-Path $JavaBin 'java.exe') -Xverify:all -cp $cp PatchJeiMenus $jei $BuildRoot
if ($LASTEXITCODE -ne 0) { throw "JEI menu verification failed: $LASTEXITCODE" }
