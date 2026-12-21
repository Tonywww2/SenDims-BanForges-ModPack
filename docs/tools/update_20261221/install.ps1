param(
    [Parameter(Position=0)][string] $GameDir,
    [ValidateSet('Auto','Client','Server')][string] $Side='Auto',
    [switch] $Check
)
$ErrorActionPreference='Stop'
$java=if ($env:SDBF_JAVA) { $env:SDBF_JAVA } elseif ($env:JAVA_HOME) { Join-Path $env:JAVA_HOME 'bin/java.exe' } else { 'java' }
$parameters=@('-jar',(Join-Path $PSScriptRoot 'install.jar'),'-Side',$Side)
if ($GameDir) { $parameters += $GameDir }
if ($Check) { $parameters += '--check' }
& $java @parameters
exit $LASTEXITCODE
