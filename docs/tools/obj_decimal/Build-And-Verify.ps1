param(
    [string]$MinecraftRoot = '',
    [string]$JavaBin = 'C:\Program Files\Java\graalvm-jdk-21.0.5+9.1\bin',
    [string]$PrismLibraries = (Join-Path $env:APPDATA 'PrismLauncher\libraries'),
    [string]$BuildRoot = ''
)
$ErrorActionPreference='Stop'
if (!$MinecraftRoot) { $MinecraftRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..\..')) }
if (!$BuildRoot) { $BuildRoot=Join-Path $MinecraftRoot '.codex-tmp\obj-decimal-verification' }
$jar=Join-Path $MinecraftRoot 'mods\slashblade_sendims-1.1.10.jar'
$builder=Join-Path $BuildRoot 'builder'
$null=New-Item -ItemType Directory -Force -Path $builder
$asm=@('asm','asm-tree','asm-analysis','asm-commons') | ForEach-Object { Join-Path $PrismLibraries "org\ow2\asm\$_\9.9.1\$_-9.9.1.jar" }
$libs=$asm+@((Join-Path $PrismLibraries 'cpw\mods\modlauncher\10.0.9\modlauncher-10.0.9.jar'),
    (Join-Path $PrismLibraries 'org\slf4j\slf4j-api\2.0.1\slf4j-api-2.0.1.jar'),(Join-Path $MinecraftRoot 'mods\hotai-1.0.jar'),$jar)
foreach($dep in $libs){ if(!(Test-Path -LiteralPath $dep -PathType Leaf)){throw "Dependency missing $dep"} }
$cp=($libs+$builder) -join ';'
$java=Join-Path $JavaBin 'java.exe'
& (Join-Path $JavaBin 'javac.exe') --release 17 -encoding UTF-8 -proc:none -cp $cp -d $builder (Join-Path $PSScriptRoot 'PatchObjDecimal.java') (Join-Path $PSScriptRoot 'VerifyObjDecimal.java')
if($LASTEXITCODE){throw 'Compile failed'}
& $java -Xverify:all -cp $cp PatchObjDecimal $jar $BuildRoot
if($LASTEXITCODE){throw 'HotAI validation failed'}
$orig=Join-Path $BuildRoot 'baseline.txt'
$test=Join-Path $BuildRoot 'patched.txt'
& $java -Xverify:all -cp "$builder;$jar" VerifyObjDecimal $MinecraftRoot $orig
if($LASTEXITCODE){throw 'Original verification failed'}
$replay=Join-Path $BuildRoot 'replay'
& $java -Xverify:all -cp "$replay;$builder;$jar" VerifyObjDecimal $MinecraftRoot $test
if($LASTEXITCODE){throw 'Patched verification failed'}
$a=Get-Content -LiteralPath $orig
$b=Get-Content -LiteralPath $test
if($a[0] -ne $b[0] -or $a[2] -ne $b[2]){throw 'Mesh digest mismatch'}
if([long]$b[1] -ge [long]$a[1]){throw 'No cold parse allocation reduction'}
$verified='hotai\com\tonywww\slashblade_sendims\startup\ObjMeshData$Tokens.badiff'
$dest=Join-Path $BuildRoot "release\$verified"
$null=New-Item -ItemType Directory -Force -Path (Split-Path -Path $dest -Parent)
Copy-Item -LiteralPath (Join-Path $BuildRoot "candidate\$verified") -Destination $dest
Write-Output "Identical $($a[2]) meshes, saved $([Math]::Round(([long]$a[1]-[long]$b[1])/1MB,2)) MiB of cumulative allocations for an uncached replay"
Write-Output "Verified delta $dest"
