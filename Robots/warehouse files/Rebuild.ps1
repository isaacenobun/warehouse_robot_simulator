param([string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe')
$ErrorActionPreference = 'Stop'
if (-not (Test-Path -LiteralPath $Blender)) { throw "Blender was not found: $Blender" }
$projectRoot = $PSScriptRoot
$buildTemp = Join-Path $projectRoot '.build_temp'
New-Item -ItemType Directory -Path $buildTemp -Force | Out-Null
New-Item -ItemType Directory -Path (Join-Path $projectRoot 'reports') -Force | Out-Null
$previousTemp = $env:TEMP
$previousTmp = $env:TMP
try {
    $env:TEMP = $buildTemp
    $env:TMP = $buildTemp
    Push-Location $projectRoot
    & $Blender --background --factory-startup --python-exit-code 1 --python scripts/build_markthal.py *> reports/build.log
    if ($LASTEXITCODE -ne 0) { throw 'Build failed. See reports/build.log' }
    & $Blender --background --factory-startup --python-exit-code 1 --python scripts/render_previews.py -- final *> reports/render_final.log
    if ($LASTEXITCODE -ne 0) { throw 'Rendering failed. See reports/render_final.log' }
    & $Blender --background --factory-startup --python-exit-code 1 --python scripts/validate_markthal.py -- native *> reports/validation_native.log
    if ($LASTEXITCODE -ne 0) { throw 'Native validation failed.' }
    & $Blender --background --factory-startup --python-exit-code 1 --python scripts/validate_markthal.py -- glb *> reports/validation_glb.log
    if ($LASTEXITCODE -ne 0) { throw 'GLB validation failed.' }
    & $Blender --background --factory-startup --python-exit-code 1 --python scripts/render_previews.py -- draft glb Hero_Interior *> reports/render_glb.log
    if ($LASTEXITCODE -ne 0) { throw 'GLB preview failed.' }
    & $Blender --background --factory-startup --python-exit-code 1 --python scripts/package_markthal.py
    if ($LASTEXITCODE -ne 0) { throw 'Package verification failed.' }
    Write-Host 'Complete: Centrale_Markthal_Complete.zip'
} finally {
    Pop-Location
    $env:TEMP = $previousTemp
    $env:TMP = $previousTmp
}
