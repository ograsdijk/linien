# Reproduce the fast_b input-MUX timing comparison end to end.
#
#   pwsh -File study\fast_b_mux\run_comparison.ps1
#
# Requirements: Vivado 2026.1 with Zynq-7000 devices; the repo venv (.venv, Python 3.12)
# with: pytest pytest-plt migen git+https://github.com/m-labs/misoc ./linien-common ./linien-server
#
# Original = gateware of tag v2.1.0 (exported with git archive).
# Modified = gateware in the working tree (the fast_b input MUX patch).
# Each variant: one synthesis, then three implementation runs from the same synth.dcp
# with the directive sets that place on xc7z010 (see vivado_flow.tcl).
#
# Other Vivado versions: pass -Vivado and an -Out suffix so their files go to
# work<Out>\ and results<Out>\, e.g. for upstream's version:
#   pwsh -File run_comparison.ps1 -Vivado C:\Xilinx\Vivado\2020.2\bin\vivado.bat `
#        -Out _v2020.2 -Runs r1_default,x_optarea,x_optarea_spread,x_optarea_extratiming `
#        -BitRun r1_default
param(
    [string]$Vivado = 'C:\AMDDesignTools\2026.1\Vivado\bin\vivado.bat',
    [string[]]$Runs = @('x_optarea', 'x_optarea_spread', 'x_optarea_extratiming'),
    [string]$BitRun = 'x_optarea',
    [string]$Out = '',
    # Python that generates the Verilog; the Migen/misoc versions in it change the
    # netlist (see REPORT.md). Defaults to the repo venv, which also runs the tests.
    [string]$GenPython = '',
    [switch]$SkipTests,
    # build only these variants (the others keep their existing work/ files)
    [string[]]$Only = @()
)
$ErrorActionPreference = 'Stop'
# "pwsh -File" passes "-Runs a,b" as one string; split it
$Runs = @($Runs | ForEach-Object { $_ -split ',' } | Where-Object { $_ })
$study = $PSScriptRoot
$repo = (Resolve-Path "$study\..\..").Path
$py = "$repo\.venv\Scripts\python.exe"
$work = "$study\work$Out"
$results = "$study\results$Out"

# 1. RTL tests (new MUX tests + the existing suite)
if (-not $SkipTests) {
    & $py -m pytest "$repo\tests" -q -p no:cacheprovider -W ignore::DeprecationWarning
    if ($LASTEXITCODE) { throw 'pytest failed' }
}
$genpy = if ($GenPython) { $GenPython } else { $py }

# 2. sources for both variants
Remove-Item -Recurse -Force "$work\src_original" -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force "$work\src_original" | Out-Null
git -C $repo archive -o "$work\src_original.tar" v2.1.0 gateware
# Windows' own tar: Git's tar (first on PATH under Git Bash) reads "C:" as a remote host
& "$env:SystemRoot\System32\tar.exe" -xf "$work\src_original.tar" -C "$work\src_original"
if ($LASTEXITCODE) { throw 'extracting v2.1.0 failed' }
$variants = @{ original = "$work\src_original"; modified = $repo }
$allVariants = @($variants.Keys)
$Only = @($Only | ForEach-Object { $_ -split ',' } | Where-Object { $_ })
if ($Only) { foreach ($k in $allVariants) { if ($k -notin $Only) { $variants.Remove($k) } } }
foreach ($v in $variants.Keys) {
    & $genpy "$study\scripts\gen_sources.py" --src-root $variants[$v] --out "$work\gen_$v"
    if ($LASTEXITCODE) { throw "gen_sources $v failed" }
}

# 3. synthesis (both variants in parallel), then all implementation runs in parallel
$jobs = foreach ($v in $variants.Keys) {
    $o = "$work\vivado_$v"; New-Item -ItemType Directory -Force $o | Out-Null
    Start-Process $Vivado -ArgumentList @('-mode', 'batch', '-nojournal', '-log', "$o\synth.log",
        '-source', "$study\scripts\vivado_flow.tcl", '-tclargs', 'synth', "$work\gen_$v\build",
        "$($variants[$v])\gateware\verilog", "$o\synth") -WorkingDirectory $o -WindowStyle Hidden -PassThru
}
$jobs | Wait-Process
$jobs = foreach ($v in $variants.Keys) {
    foreach ($r in $Runs) {
        $o = "$work\vivado_$v\$r"; New-Item -ItemType Directory -Force $o | Out-Null
        $wb = if ($r -eq $BitRun) { '1' } else { '0' }
        Start-Process $Vivado -ArgumentList @('-mode', 'batch', '-nojournal', '-log', "$work\vivado_$v\$r.log",
            '-source', "$study\scripts\vivado_flow.tcl", '-tclargs', 'impl', "$work\vivado_$v\synth\synth.dcp",
            $o, $r, $wb) -WorkingDirectory $o -WindowStyle Hidden -PassThru
    }
}
$jobs | Wait-Process

# 4. path analysis of every routed checkpoint
$jobs = foreach ($v in $variants.Keys) {
    foreach ($r in $Runs) {
        $o = "$work\vivado_$v\$r"
        Start-Process $Vivado -ArgumentList @('-mode', 'batch', '-nojournal', '-log', "$o\analysis.log",
            '-source', "$study\scripts\analyze_paths.tcl", '-tclargs', "$o\route.dcp", "$o\analysis") `
            -WorkingDirectory $o -WindowStyle Hidden -PassThru
    }
}
$jobs | Wait-Process

# 5. copy reports, CSR maps and images into results/, then summarise
foreach ($v in $variants.Keys) {
    $dst = "$results\$v"; New-Item -ItemType Directory -Force $dst | Out-Null
    Copy-Item "$work\gen_$v\csrmap.py" $dst -Force
    Copy-Item "$work\vivado_$v\synth\*.rpt" (New-Item -ItemType Directory -Force "$dst\synth") -Force
    foreach ($r in $Runs) {
        $src = "$work\vivado_$v\$r"; $d = New-Item -ItemType Directory -Force "$dst\$r"
        Copy-Item "$src\*.rpt" $d -Force
        Copy-Item "$src\analysis" $d -Recurse -Force
        Copy-Item "$work\vivado_$v\$r.log" "$d\vivado.log" -Force
    }
    $bit = "$work\vivado_$v\$BitRun\top.bit"
    if (Test-Path $bit) {
        Copy-Item $bit "$dst\linien_$v.bit" -Force
        & $py -c "import sys; sys.path.insert(0, r'$repo'); from gateware.bit2bin import bit2bin; bit2bin(r'$bit', r'$dst\gateware_$v.bin', flip=True)"
    }
}
& $py "$study\scripts\collect.py" $results @Runs
