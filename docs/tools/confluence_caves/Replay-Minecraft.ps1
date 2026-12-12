param(
    [Parameter(Mandatory=$true)][string]$Release,
    [string]$MinecraftRoot = (Resolve-Path (Join-Path $PSScriptRoot '../../..')).ProviderPath,
    [string]$PrismLibraries = (Join-Path $env:APPDATA 'PrismLauncher\libraries'),
    [string]$JavaBin = 'C:\Program Files\Java\graalvm-jdk-21.0.5+9.1\bin',
    [ValidateRange(1,100)][int]$Pairs = 10,
    [string]$SeedWorld
)
$ErrorActionPreference='Stop'
$releasePath=(Resolve-Path -LiteralPath $Release).ProviderPath
$root=(Resolve-Path -LiteralPath $MinecraftRoot).ProviderPath
$classes=Join-Path $releasePath 'builder'
if (!(Test-Path -LiteralPath (Join-Path $classes 'PatchCaves.class')) -or $releasePath -eq $root) {
    throw 'Use a separate release directory produced by Build-And-Verify.ps1'
}
$meta=Join-Path (Split-Path -Parent $PrismLibraries) 'meta\net.minecraft\1.20.1.json'
$version='1.20.1-20230612.114412'
$entries=@(
    $classes
    Join-Path $PrismLibraries "net\minecraft\client\$version\client-$version-srg.jar"
    Join-Path $root 'mods\ConfluenceOtherworld-forge-1.2.14-1.20.1-261210.jar'
    Join-Path $root 'mods\hotai-1.0.jar'
    foreach ($name in @('asm','asm-tree','asm-analysis','asm-commons','asm-util')) {
        Join-Path $PrismLibraries "org\ow2\asm\$name\9.7.1\$name-9.7.1.jar"
    }
    foreach ($item in (Get-Content -LiteralPath $meta -Raw | ConvertFrom-Json).libraries) {
        $group,$key,$ver,$classifier=$item.name.Split(':')
        if ($classifier -or $group -eq 'org.lwjgl' -or $key -eq 'log4j-slf4j2-impl') {continue}
        $path=Join-Path $PrismLibraries ($group.Replace('.','/') + "/$key/$ver/$key-$ver.jar")
        if (Test-Path -LiteralPath $path) {$path}
    }
)
$cp=$entries -join ';'
& (Join-Path $JavaBin 'javac.exe') -J-Xmx128m -proc:none -encoding UTF-8 --release 17 -cp $cp -d $classes (Join-Path $PSScriptRoot 'TestCaves.java') (Join-Path $PSScriptRoot 'RealCaves.java')
if ($LASTEXITCODE) {throw 'Compilation failed'}
if ($SeedWorld) {
    $levelPath=(Resolve-Path -LiteralPath (Join-Path $SeedWorld 'level.dat')).ProviderPath
    $worldSeed = & python -B -c 'import sys,nbtlib; print(int(nbtlib.load(sys.argv[1])["Data"]["WorldGenSettings"]["seed"]))' $levelPath
    if ($LASTEXITCODE -or !$worldSeed) {throw 'Missing world seed'}
}
Push-Location -LiteralPath $releasePath
try {
    if ($SeedWorld) {
        $worldSeed | & (Join-Path $JavaBin 'java.exe') '-XX:ActiveProcessorCount=3' -Xmx384m '-XX:-UseCompressedOops' '-Xverify:all' -cp $cp RealCaves $root $releasePath $Pairs saved | Tee-Object -FilePath 'seed-replay.csv'
    } else {
        & (Join-Path $JavaBin 'java.exe') '-XX:ActiveProcessorCount=3' -Xmx384m '-XX:-UseCompressedOops' '-Xverify:all' -cp $cp RealCaves $root $releasePath $Pairs | Tee-Object -FilePath 'minecraft-replay.csv'
    }
    if ($LASTEXITCODE) {throw 'Minecraft replay failed'}
} finally {
    Pop-Location
}
