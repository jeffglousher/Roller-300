param([string]$Project='rev-f')
$ErrorActionPreference="Stop"
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONUTF8='1'
$py="$env:USERPROFILE/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
$skills="$HOME/.codex/skills"
$a="$skills/kicad/scripts"
$b="$skills/kicad-schematic-review/scripts"
$cli="$env:LOCALAPPDATA/Programs/KiCad/10.0/bin/kicad-cli.exe"
$root=(Resolve-Path "$PSScriptRoot/../$Project").Path
$dir=Join-Path $PSScriptRoot "work/$Project"
New-Item -ItemType Directory -Force -Path $dir |Out-Null
Set-Location $dir
foreach($tool in @('inventory_project','extract_kicad_sch','build_review_context')){
 $target=if($tool -eq 'extract_kicad_sch'){"$root/Power.kicad_sch"}else{$root}
 $output=& $py "$b/$tool.py" $target --pretty
 if($LASTEXITCODE){throw $tool}
 [IO.File]::WriteAllLines("$dir/$tool.json",[string[]]$output,[Text.UTF8Encoding]::new($false))
}
& $py "$a/analyze_schematic.py" "$root/Power.kicad_sch" --output schematic.json
& $py "$a/analyze_pcb.py" "$root/Power.kicad_pcb" --full --schematic schematic.json --output pcb.json
foreach($tool in @("$a/cross_analysis","$skills/emc/scripts/analyze_emc","$a/analyze_thermal")){
 $name=Split-Path $tool -Leaf
 & $py "$tool.py" --schematic schematic.json --pcb pcb.json --output "$name.json"
}
& $cli sch erc -o erc.rpt "$root/Power.kicad_sch"
& $cli pcb drc --refill-zones --schematic-parity -o drc.rpt "$root/Power.kicad_pcb"
Get-ChildItem -File |Select-Object Name,Length

