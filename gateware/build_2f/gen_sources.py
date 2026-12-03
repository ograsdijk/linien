"""Generate Verilog, XDC and the CSR map for one Linien gateware variant.

Runs Migen only (``platform.build(..., run=False)``); Vivado is driven separately by
``vivado_flow.tcl`` so both variants go through an identical, explicit flow.

Usage:
    python gen_sources.py --src-root <repo root containing gateware/> --out <dir>

Unlike ``gateware/fpga_image_helper.py`` this never writes into ``linien-server/``.
"""

import argparse
import shutil
import sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src-root", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()

    src_root = args.src_root.resolve()
    out = args.out.resolve()
    sys.path.insert(0, str(src_root))

    from gateware.fpga_image_helper import get_csrmap, py_csrmap
    from gateware.hw_platform import Platform
    from gateware.linien_module import RootModule

    # make sure we imported the requested tree, not some other copy
    import gateware

    assert Path(gateware.__file__).resolve().parent == src_root / "gateware", (
        gateware.__file__
    )

    platform = Platform()
    root = RootModule(platform)

    if out.exists():
        shutil.rmtree(out)
    (out / "build").mkdir(parents=True)

    with open(out / "csrmap.py", "w") as fil:
        fil.write("csr_constants = {\n")
        for k, v in root.linien.csrbanks.constants:
            fil.write("    '{}_{}': {},\n".format(k, v.name, v.value.value))
        fil.write("}\n\n")
        py_csrmap(get_csrmap(root.linien.csrbanks.banks), fil)
        fil.write("states = {}\n".format(repr(root.linien.state_names)))
        fil.write("signals = {}\n".format(repr(root.linien.signal_names)))

    platform.add_source_dir(str(src_root / "gateware" / "verilog"))
    platform.build(root, build_name="top", build_dir=str(out / "build"), run=False)
    print("generated", out)


if __name__ == "__main__":
    main()
