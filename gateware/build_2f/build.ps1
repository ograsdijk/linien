# Build the 2f gateware image and bundle it as linien-server/linien_server/gateware.bin.
#
#   pwsh -File gateware\build_2f\build.ps1
#
# Toolchain (see TOOLCHAIN.md): Vivado 2026.2, Python 3.12 venv in .venv with
# migen==0.10.0 and misoc @ 98227d90be73ead8b797eca74da7c58d0c18f378.
param(
    [string]$Vivado = 'C:\AMDDesignTools\2026.2\Vivado\bin\vivado.bat',
    [string]$Python = ''
)
$ErrorActionPreference = 'Stop'
$here = $PSScriptRoot
$repo = (Resolve-Path "$here\..\..").Path
$py = if ($Python) { $Python } else { "$repo\.venv\Scripts\python.exe" }
$work = "$here\work"

& $py "$here\gen_sources.py" --src-root $repo --out "$work\gen"
if ($LASTEXITCODE) { throw 'gen_sources failed' }
# the generated CSR map must match the one the server uses
& $py -c "import sys; a, b = (open(f).read().split() for f in sys.argv[1:]); sys.exit(a != b)" "$work\gen\csrmap.py" "$repo\linien-server\linien_server\csrmap.py"
if ($LASTEXITCODE) { throw 'generated csrmap.py differs from linien-server/linien_server/csrmap.py' }

New-Item -ItemType Directory -Force "$work\vivado" | Out-Null
& $Vivado -mode batch -nojournal -log "$work\vivado\vivado.log" -source "$here\vivado_flow.tcl" `
    -tclargs "$work\gen\build" "$repo\gateware\verilog" "$work\vivado"
if ($LASTEXITCODE) { throw 'Vivado failed' }

& $py -c "import sys; sys.path.insert(0, sys.argv[1]); from gateware.bit2bin import bit2bin; bit2bin(sys.argv[2], sys.argv[3], flip=True)" `
    $repo "$work\vivado\top.bit" "$repo\linien-server\linien_server\gateware.bin"
if ($LASTEXITCODE) { throw 'bit2bin failed' }
Copy-Item "$work\vivado\timing_summary_short.rpt", "$work\vivado\utilization.rpt", "$work\vivado\route_status.rpt" "$here\reports" -Force
Get-FileHash "$repo\linien-server\linien_server\gateware.bin" -Algorithm SHA256
