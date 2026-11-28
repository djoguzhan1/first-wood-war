"""DEPRECATED — use build_mod.py instead.

This file previously applied raw byte patches at fixed file offsets.
The maintainable pipeline is now:

  python build_mod.py

See MOD_SOURCE.md for architecture and patch definitions in mod_src/patches/.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

BUILD = Path(__file__).resolve().parent / "build_mod.py"


def main() -> None:
    print("apply_findik_phone.py is DEPRECATED. Running build_mod.py ...")
    raise SystemExit(subprocess.call([sys.executable, str(BUILD), *sys.argv[1:]]))


if __name__ == "__main__":
    main()
