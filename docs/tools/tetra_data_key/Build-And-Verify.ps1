param(
    [string]$MinecraftRoot = '',
    [string]$JavaBin = 'C:\Program Files\Java\graalvm-jdk-21.0.5+9.1\bin',
    [string]$PrismLibraries = (Join-Path $env:APPDATA 'PrismLauncher\libraries'),
    [string]$BuildRoot = ''
)
$ErrorActionPreference = 'Stop'
if (-not $MinecraftRoot) { $MinecraftRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..\..')) }
if (-not $BuildRoot) { $BuildRoot = Join-Path $MinecraftRoot '.codex-tmp\mem-impl\tetra' }
$tetra = Join-Path $MinecraftRoot 'mods\tetra-1.20.1-6.9.0.jar'
$hotai = Join-Path $MinecraftRoot 'mods\hotai-1.0.jar'
$builder = Join-Path $BuildRoot 'builder'
$tools = @($tetra, $hotai, $builder)
$tools += @('asm','asm-tree','asm-analysis','asm-commons') | ForEach-Object {
    Join-Path $PrismLibraries "org\ow2\asm\$_\9.9.1\$_-9.9.1.jar"
}
$tools += @(
    'cpw\mods\modlauncher\10.0.9\modlauncher-10.0.9.jar',
    'org\slf4j\slf4j-api\2.0.1\slf4j-api-2.0.1.jar',
    'net\minecraft\client\1.20.1-20230612.114412\client-1.20.1-20230612.114412-srg.jar',
    'com\google\code\gson\gson\2.10\gson-2.10.jar',
    'com\google\guava\failureaccess\1.0.1\failureaccess-1.0.1.jar',
    'com\google\guava\guava\31.1-jre\guava-31.1-jre.jar',
    'com\mojang\brigadier\1.1.8\brigadier-1.1.8.jar',
    'com\mojang\datafixerupper\6.0.8\datafixerupper-6.0.8.jar',
    'com\mojang\logging\1.1.1\logging-1.1.1.jar',
    'it\unimi\dsi\fastutil\8.5.9\fastutil-8.5.9.jar',
    'org\apache\commons\commons-lang3\3.12.0\commons-lang3-3.12.0.jar'
) | ForEach-Object { Join-Path $PrismLibraries $_ }
New-Item -ItemType Directory -Path $builder -Force | Out-Null
foreach ($p in $tools) {
    if (-not (Test-Path -LiteralPath $p)) { throw "Missing dependency: $p" }
}
$cp = $tools -join ';'
$sources = @('DataKeyTemplate.java','PatchTetraDataKey.java','VerifyTetraDataKey.java') | ForEach-Object { Join-Path $PSScriptRoot $_ }
& (Join-Path $JavaBin 'javac.exe') --release 17 -proc:none -encoding UTF-8 -cp $cp -d $builder @sources
if ($LASTEXITCODE -ne 0) { throw "Tetra data key builder compilation failed: $LASTEXITCODE" }
& (Join-Path $JavaBin 'java.exe') -Xverify:all -cp $cp PatchTetraDataKey $tetra $BuildRoot
if ($LASTEXITCODE -ne 0) { throw "Tetra data key verification failed: $LASTEXITCODE" }
