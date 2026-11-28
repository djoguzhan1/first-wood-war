"""DEPRECATED — use patch_all_mod.py (RVA-based, tutorial-safe patches)."""
import sys

raise SystemExit(
    "patch_nuts_apply.py is deprecated and applies broken full-method patches. "
    "Run patch_all_mod.py instead."
)

import os, shutil, struct  # noqa: E402

DLL = r"c:\Users\salat\Downloads\sohbet\apk_analysis_temp\first-wood-war\apk_extracted\assets\bin\Data\Managed\Assembly-UnityScript.dll"
BACKUP = DLL + ".bak"

PATCHES = [
    {
        "name": "PlayerResources.spent",
        "header_off": 151444,
        "code_off": 151452,
        "old_code_size": 249,
        "new_il": bytes([0x2a]),
    },
    {
        "name": "PlayerResources.canSpent (overload)",
        "header_off": 152106,
        "code_off": 152114,
        "old_code_size": 39,
        "new_il": bytes([0x17, 0x2a]),
    },
]

def patch_file(dry_run=False):
    if not os.path.isfile(DLL):
        raise SystemExit(f"Missing DLL: {DLL}")
    data = bytearray(open(DLL, "rb").read())
    for p in PATCHES:
        hdr = p["header_off"]
        code_off = p["code_off"]
        new_il = p["new_il"]
        old_sz = p["old_code_size"]
        cur_sz = struct.unpack_from("<I", data, hdr + 4)[0]
        if cur_sz != old_sz:
            raise SystemExit(f"ABORT {p['name']}: code size {cur_sz} != expected {old_sz}")
        if data[code_off:code_off+4].hex() != bytes([0x02,0x7b,0x02,0x07]).hex() and p['name'].startswith('PlayerResources.spent'):
            # spent starts with 027b0207
            if data[code_off:code_off+2] != bytes([0x02, 0x7b]):
                raise SystemExit(f"ABORT spent: unexpected IL prefix {data[code_off:code_off+4].hex()}")
        if p["name"].endswith("overload") and data[code_off:code_off+2] != bytes([0x02, 0x7b]):
            raise SystemExit(f"ABORT canSpent: unexpected IL prefix")
        if dry_run:
            print(f"OK (dry) {p['name']}")
            continue
        struct.pack_into("<I", data, hdr + 4, len(new_il))
        for i in range(old_sz):
            data[code_off + i] = 0
        data[code_off:code_off + len(new_il)] = new_il
        print(f"Patched {p['name']} code_off={code_off} new_il={new_il.hex()}")
    if not dry_run:
        open(DLL, "wb").write(data)
        print("Written", DLL)

if __name__ == "__main__":
    patch_file(dry_run=True)
    patch_file(dry_run=False)
