param(
    [string]$MinecraftRoot = (Resolve-Path (Join-Path $PSScriptRoot '../../..')).ProviderPath,
    [string]$BuildRoot = '',
    [string]$JavaBin = 'C:\Program Files\Java\graalvm-jdk-21.0.5+9.1\bin',
    [string]$PrismLibraries = (Join-Path $env:APPDATA 'PrismLauncher\libraries'),
    [switch]$CheckInstalled
)
# Build in a new directory. Never replace installed patches during verification.
$ErrorActionPreference = 'Stop'
if (!$BuildRoot) {
    $BuildRoot = Join-Path $MinecraftRoot ('.codex-tmp\memory-build-' + [guid]::NewGuid().ToString('N'))
}
$BuildRoot = [IO.Path]::GetFullPath($BuildRoot)
if (Test-Path -LiteralPath $BuildRoot) { throw "Select a fresh directory. Already exists $BuildRoot" }
$toolRoot = Split-Path -Parent $PSScriptRoot
$manifest = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'patches.json') -Raw | ConvertFrom-Json
$count = 0
foreach ($group in $manifest.PSObject.Properties) {
    $source = Join-Path $toolRoot $group.Name
    $output = Join-Path $BuildRoot $group.Name
    if ($group.Name -eq 'pipeline_release') {
        & (Join-Path $source 'Build-PipelineRelease.ps1') -MinecraftRoot $MinecraftRoot -OutputDirectory $output -JavaBin $JavaBin -Libraries $PrismLibraries
        $artifacts = $output
    } else {
        & (Join-Path $source 'Build-And-Verify.ps1') -MinecraftRoot $MinecraftRoot -BuildRoot $output -JavaBin $JavaBin -PrismLibraries $PrismLibraries
        $artifacts = Join-Path $output 'release'
    }
    foreach ($patch in $group.Value.PSObject.Properties) {
        $generated = Join-Path $artifacts $patch.Name
        $digest = (Get-FileHash -LiteralPath $generated -Algorithm SHA256).Hash
        if ($digest -ne $patch.Value) { throw "Unexpected patch output $generated" }
        if ($CheckInstalled) {
            $installed = Join-Path $MinecraftRoot $patch.Name
            if ((Get-FileHash -LiteralPath $installed -Algorithm SHA256).Hash -ne $digest) {
                throw "Installed delta differs from the verified build $installed"
            }
            if (Test-Path -LiteralPath ([IO.Path]::ChangeExtension($installed, 'class'))) {
                throw "Competing HotAI class for $installed"
            }
        }
        $count++
    }
}
Write-Output "Verified $count HotAI deltas in $BuildRoot"

