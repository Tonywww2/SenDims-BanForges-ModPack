param(
    [string]$MinecraftRoot = '',
    [string]$JavaBin = 'C:\Program Files\Java\graalvm-jdk-21.0.5+9.1\bin',
    [string]$PrismLibraries = (Join-Path $env:APPDATA 'PrismLauncher\libraries'),
    [string]$BuildRoot = ''
)
$ErrorActionPreference='Stop'
if (!$MinecraftRoot) { $MinecraftRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..\..')) }
if (!$BuildRoot) { $BuildRoot=Join-Path $MinecraftRoot '.codex-tmp\gecko-runners-verification' }
$jar=Join-Path $MinecraftRoot 'mods\ConfluenceOtherworld-forge-1.2.13+1.20.1-261123.jar'
$builder=Join-Path $BuildRoot 'builder'
$null=New-Item -ItemType Directory -Force -Path $builder
$asm=@('asm','asm-tree','asm-analysis','asm-commons') | ForEach-Object { Join-Path $PrismLibraries "org\ow2\asm\$_\9.9.1\$_-9.9.1.jar" }
$libs=$asm+@((Join-Path $PrismLibraries 'it\unimi\dsi\fastutil\8.5.9\fastutil-8.5.9.jar'),(Join-Path $PrismLibraries 'cpw\mods\modlauncher\10.0.9\modlauncher-10.0.9.jar'),
    (Join-Path $PrismLibraries 'org\slf4j\slf4j-api\2.0.1\slf4j-api-2.0.1.jar'),(Join-Path $MinecraftRoot 'mods\hotai-1.0.jar'),$jar)
foreach($dep in $libs){ if(!(Test-Path -LiteralPath $dep -PathType Leaf)){throw "Dependency missing $dep"} }
$cp=($libs+$builder) -join ';'
$java=Join-Path $JavaBin 'java.exe'
& (Join-Path $JavaBin 'javac.exe') --release 17 -encoding UTF-8 -proc:none -cp $cp -d $builder (Join-Path $PSScriptRoot 'PatchGeckoRunners.java') (Join-Path $PSScriptRoot 'VerifyGeckoRunners.java')
if($LASTEXITCODE){throw 'Compile failed'}
& $java -Xverify:all -cp $cp PatchGeckoRunners $jar $BuildRoot
if($LASTEXITCODE){throw 'HotAI validation failed'}

& $java -Xverify:all -cp $cp VerifyGeckoRunners $BuildRoot
if($LASTEXITCODE){throw 'Callback lifetime verification failed'}
foreach ($path in 'api\geckolib\GeckoLibHelper.badiff','mixin\integration\geckolib\AnimationControllerMixin.badiff','mixin\integration\geckolib\AnimatableInstanceCacheMixin.badiff') {
    $verified="hotai\org\mesdag\particlestorm\$path"
    $dest=Join-Path $BuildRoot "release\$verified"
    $null=New-Item -ItemType Directory -Force -Path (Split-Path -Path $dest -Parent)
    Copy-Item -LiteralPath (Join-Path $BuildRoot "candidate\$verified") -Destination $dest
    Write-Output "Verified delta $dest"
}
