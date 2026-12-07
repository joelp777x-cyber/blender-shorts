# One-time setup for Windows: powershell -ExecutionPolicy Bypass -File setup.ps1
# Finds a Blender (or downloads one into tools\), then runs setup.py with Blender's own Python,
# so the computer needs no Python or admin rights of its own. See setup.py for the rest.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
$Tools = Join-Path $Here 'tools'
New-Item -ItemType Directory -Force $Tools | Out-Null
$Arch = if ($env:PROCESSOR_ARCHITECTURE -eq 'ARM64') { 'arm64' } else { 'x64' }

# Without Blender (setup.ps1 -NoBlender): use the computer's own Python 3 if it has one.
# (On Windows "python" may be only the Store shortcut, so it must answer with a real version.)
if ($args -contains '-NoBlender' -or $args -contains '--no-blender') {
  foreach ($p in @('py', 'python', 'python3')) {
    $v = (& $p -c "import sys; print(sys.version_info >= (3, 8))" 2>$null)
    if ($v -eq 'True') { & $p (Join-Path $Here 'setup.py') --no-blender; exit $LASTEXITCODE }
  }
  Write-Host "=== no Python 3 on this computer: fetching Blender anyway, only for the Python inside it ==="
}

function Test-Blender($path) {
  if (-not $path -or -not (Test-Path $path)) { return $false }
  $line = (& $path --version 2>$null | Select-Object -First 1)
  if ($line -match 'Blender (\d+)\.(\d+)') { return ([int]$Matches[1] -gt 4) -or ([int]$Matches[1] -eq 4 -and [int]$Matches[2] -ge 2) }
  return $false
}

$Candidates = @(Get-ChildItem (Join-Path $Tools 'blender-*\blender.exe') -ErrorAction SilentlyContinue | ForEach-Object FullName)
if (-not $env:BLENDER_SHORTS_FRESH) {
  $Candidates += $env:BLENDER
  $Candidates += (Get-Command blender -ErrorAction SilentlyContinue).Source
  $Candidates += 'C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe'
  $Candidates += @(Get-ChildItem 'C:\Program Files\Blender Foundation\Blender*\blender.exe' -ErrorAction SilentlyContinue |
                   Sort-Object FullName -Descending | ForEach-Object FullName)
}
$Blender = $Candidates | Where-Object { Test-Blender $_ } | Select-Object -First 1

if (-not $Blender) {
  Write-Host "=== Blender is not on this computer: downloading it (free, from blender.org) into the skill's tools folder ==="
  $Zip = Join-Path $Tools "blender-5.3.0-windows-$Arch.zip"
  curl.exe -fL --retry 3 --progress-bar -o $Zip "https://download.blender.org/release/Blender5.3/blender-5.3.0-windows-$Arch.zip"
  if ($LASTEXITCODE -ne 0) { throw 'Blender download failed: check the internet connection and run setup again.' }
  Expand-Archive $Zip -DestinationPath $Tools -Force
  Remove-Item $Zip
  $Blender = Get-ChildItem (Join-Path $Tools 'blender-*\blender.exe') | Select-Object -First 1 -ExpandProperty FullName
}

$Py = Get-ChildItem (Join-Path (Split-Path $Blender) '*\python\bin\python.exe') | Select-Object -First 1 -ExpandProperty FullName
if (-not $Py) { throw "Could not find the Python inside Blender ($Blender)" }
& $Py (Join-Path $Here 'setup.py') --blender $Blender
exit $LASTEXITCODE
