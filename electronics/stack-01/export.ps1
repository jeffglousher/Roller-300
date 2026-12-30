$ErrorActionPreference='Stop'
$k="$env:LOCALAPPDATA/Programs/KiCad/10.0/bin"
$env:KICAD10_3DMODEL_DIR=(Resolve-Path "$k/../share/kicad/3dmodels").Path
$dest=Join-Path $PSScriptRoot 'G.step'
if(Test-Path $dest){throw 'Already exported'}
& "$k/kicad-cli.exe" pcb export step --user-origin 100x75mm --no-dnp -o $dest "$PSScriptRoot/../power/rev-g/Power.kicad_pcb"
if($LASTEXITCODE){throw 'STEP export failed'}
Get-Item $dest|Select-Object Name,Length

