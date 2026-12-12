[CmdletBinding(DefaultParameterSetName='Build')]
param(
    [Parameter(Mandatory=$true,ParameterSetName='Build')][string]$BuildRoot,
    [Parameter(Mandatory=$true,ParameterSetName='Direct')][string]$OutputDirectory,
    [string]$MinecraftRoot = (Get-Location).ProviderPath,
    [Alias('Libraries')][string]$PrismLibraries = (Join-Path $env:APPDATA 'PrismLauncher\libraries'),
    [ValidateRange(1,100)][int]$Pairs = 6,
    [string]$JavaBin = 'C:\Program Files\Java\graalvm-jdk-21.0.5+9.1\bin'
)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath $MinecraftRoot).ProviderPath
if ($PSCmdlet.ParameterSetName -eq 'Build') {
    $OutputDirectory = Join-Path $BuildRoot 'release'
}
$output = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputDirectory)
if ($output -eq $root -or (Test-Path -LiteralPath $output)) {
    throw 'Select a new staging directory, not the live pack.'
}
$classes = Join-Path $output 'builder'
$classpath = @(
    (Join-Path $root 'mods\hotai-1.0.jar')
    (Join-Path $PrismLibraries 'cpw\mods\modlauncher\10.0.9\modlauncher-10.0.9.jar')
    (Join-Path $PrismLibraries 'org\apache\logging\log4j\log4j-api\2.19.0\log4j-api-2.19.0.jar')
    (Join-Path $PrismLibraries 'org\slf4j\slf4j-api\2.0.1\slf4j-api-2.0.1.jar')
    (Join-Path $PrismLibraries 'org\joml\joml\1.10.5\joml-1.10.5.jar')
    (Join-Path $PrismLibraries 'it\unimi\dsi\fastutil\8.5.9\fastutil-8.5.9.jar')
    foreach ($name in @('asm','asm-tree','asm-analysis','asm-commons','asm-util')) {
        Join-Path $PrismLibraries "org\ow2\asm\$name\9.7.1\$name-9.7.1.jar"
    }
)
foreach ($jar in $classpath) {
    if (-not (Test-Path -LiteralPath $jar -PathType Leaf)) { throw "Missing $jar" }
}
$cp = ($classpath + $classes) -join ';'
New-Item -ItemType Directory -Path $classes -Force | Out-Null
& (Join-Path $JavaBin 'javac.exe') -J-Xmx128m -encoding UTF-8 -proc:none --release 17 -cp $cp -d $classes (Join-Path $PSScriptRoot 'CaveTemplate.java') (Join-Path $PSScriptRoot 'PatchCaves.java') (Join-Path $PSScriptRoot 'TestCaves.java')
if ($LASTEXITCODE -ne 0) { throw 'Compilation failed' }
& (Join-Path $JavaBin 'java.exe') '-XX:ActiveProcessorCount=2' -Xmx384m -cp $cp PatchCaves $root $output
if ($LASTEXITCODE -ne 0) { throw 'Patch verification failed' }
& (Join-Path $JavaBin 'java.exe') '-XX:ActiveProcessorCount=3' -Xmx384m '-XX:-UseCompressedOops' '-Xverify:all' -cp $cp TestCaves $root $output $Pairs | Tee-Object -FilePath (Join-Path $output 'replay.csv')
if ($LASTEXITCODE -ne 0) { throw 'Behavior verification failed' }
Get-ChildItem -LiteralPath (Join-Path $output 'hotai') -Recurse -Filter '*.badiff' | Get-FileHash | Format-List
