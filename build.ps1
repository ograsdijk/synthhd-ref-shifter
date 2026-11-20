param([switch]$SkipRender)
$ErrorActionPreference='Stop'
$root=$PSScriptRoot
$name='SynthHD_Ref_Shifter_RevA'
$tools=Join-Path $root 'tools'
$bin=if ($env:KICAD_BIN) { $env:KICAD_BIN } else { Join-Path $env:LOCALAPPDATA 'Programs/KiCad/10.0/bin' }
$cli=Join-Path $bin 'kicad-cli.exe'
$python=Join-Path $bin 'python.exe'
foreach ($executable in $cli,$python) {
    if (!(Test-Path -LiteralPath $executable -PathType Leaf)) {
        throw "Missing $executable. Set KICAD_BIN to the bin directory of KiCad 10."
    }
}
$env:KICAD_BIN=(Resolve-Path -LiteralPath $bin).Path
$hw=Join-Path $root 'hardware'
$pcb=Join-Path $hw "$name.kicad_pcb"
$sch=Join-Path $hw "$name.kicad_sch"
$fab=Join-Path $root 'fab'
$docs=Join-Path $root 'docs'
function Run-Checked([string]$exe,[string[]]$arguments) {
    & $exe @arguments
    if ($LASTEXITCODE -ne 0) { throw "Failed ($LASTEXITCODE): $exe $arguments" }
}
New-Item -ItemType Directory -Force -Path $fab,$docs,(Join-Path $docs 'img') | Out-Null

# scripts/ is the source of truth: regenerate the native KiCad files from it.
Run-Checked $python @((Join-Path $root 'scripts/gen_footprints.py'))
Run-Checked $python @((Join-Path $root 'scripts/symbols.py'),(Join-Path $hw 'RefShifter.kicad_sym'))
Run-Checked $python @((Join-Path $root 'scripts/gen_schematic.py'),$sch)
Run-Checked $python @((Join-Path $root 'scripts/gen_pcb.py'),$pcb)

& (Join-Path $tools 'kicad/validate.ps1') -Project $root -Name $name
Run-Checked $python @((Join-Path $root 'scripts/check_design.py'))

# Every part is JLCPCB-assembled (SMT and THT), so there is no hand-fit list.
$geometry=Join-Path $docs 'board_geometry.json'
Run-Checked $python @((Join-Path $tools 'kicad/export_board.py'),$pcb,$fab,$geometry,'--group-bom')
Run-Checked $python @((Join-Path $root 'scripts/check_cpl.py'))
Run-Checked $python @((Join-Path $tools 'jlcpcb/audit_bom.py'),$geometry,(Join-Path $fab 'BOM_jlcpcb.csv'),(Join-Path $fab 'CPL_jlcpcb.csv'),(Join-Path $fab 'hand_fit.csv'),(Join-Path $fab 'assembly_audit.json'))

& (Join-Path $tools 'kicad/export_release.ps1') -Project $root -Name $name -SkipRender:$SkipRender
Write-Output 'Build complete: generated KiCad sources, ERC/DRC, design assertions, BOM/CPL audit, verified fabrication release.'
