param(
    [Parameter(Mandatory=$true)][string]$OutputDirectory,
    [string]$MinecraftRoot = (Get-Location).ProviderPath,
    [string]$Libraries = (Join-Path $env:APPDATA 'PrismLauncher\libraries'),
    [string]$JavaBin = 'C:\Program Files\Java\graalvm-jdk-21.0.5+9.1\bin'
)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath $MinecraftRoot).ProviderPath
$output = [IO.Path]::GetFullPath($OutputDirectory)
if ($output -eq $root -or (Test-Path -LiteralPath $output)) {
    throw 'Select a new staging directory, not the live pack.'
}
$classes = Join-Path $output 'builder'
$classpath = @(
    (Join-Path $Libraries 'net\minecraftforge\mergetool\1.1.5\mergetool-1.1.5-api.jar')
    (Join-Path $root 'mods\emberbium-0.3.32-beta.127-mc1.20.1.jar')
    (Join-Path $root 'mods\SlashBladeResharped-1.20.1-1.9.67.jar')
    (Join-Path $Libraries 'org\joml\joml\1.10.5\joml-1.10.5.jar')
    (Join-Path $root 'mods\hotai-1.0.jar')
    (Join-Path $Libraries 'cpw\mods\modlauncher\10.0.9\modlauncher-10.0.9.jar')
    (Join-Path $Libraries 'org\apache\logging\log4j\log4j-api\2.19.0\log4j-api-2.19.0.jar')
    (Join-Path $Libraries 'org\slf4j\slf4j-api\2.0.1\slf4j-api-2.0.1.jar')
    foreach ($name in @('asm','asm-tree','asm-analysis','asm-commons','asm-util')) {
        Join-Path $Libraries "org\ow2\asm\$name\9.7.1\$name-9.7.1.jar"
    }
)
foreach ($jar in $classpath) {
    if (-not (Test-Path -LiteralPath $jar -PathType Leaf)) { throw "Missing $jar" }
}
$cp = ($classpath + $classes) -join ';'
New-Item -ItemType Directory -Path $classes -Force | Out-Null
$stubs = (Get-ChildItem -LiteralPath (Join-Path $PSScriptRoot 'blade_test') -Filter '*.java').FullName
& (Join-Path $JavaBin 'javac.exe') -J-Xmx128m -encoding UTF-8 -proc:none --release 17 -cp $cp $stubs (Join-Path $PSScriptRoot 'TestBladeVertices.java') (Join-Path $PSScriptRoot 'BladeVertex.java') -d $classes (Join-Path $PSScriptRoot 'PatchPipelineRelease.java') (Join-Path $PSScriptRoot 'PatchBladeHand.java') (Join-Path $PSScriptRoot 'TestBladeHand.java')
if ($LASTEXITCODE -ne 0) { throw 'Compilation failed' }
& (Join-Path $JavaBin 'java.exe') -XX:ActiveProcessorCount=2 -Xmx256m -Xverify:all -cp $cp PatchBladeHand $root $output
if ($LASTEXITCODE -ne 0) { throw 'Hand patch validation failed' }
& (Join-Path $JavaBin 'java.exe') -XX:ActiveProcessorCount=2 -Xmx128m -Xverify:all -cp $cp TestBladeHand (Join-Path $output 'verified')
if ($LASTEXITCODE -ne 0) { throw 'Hand selection tests failed' }
& (Join-Path $JavaBin 'java.exe') -XX:ActiveProcessorCount=2 -Xmx128m -Xverify:all -cp $cp TestBladeVertices (Join-Path $output 'verified') (Join-Path $root 'mods\slashblade_sendims-1.1.10.jar')
if ($LASTEXITCODE -ne 0) { throw 'Packed vertex equivalence test failed' }
Get-ChildItem -LiteralPath (Join-Path $output 'hotai') -Recurse -Filter '*.badiff' | Get-FileHash | Format-List
