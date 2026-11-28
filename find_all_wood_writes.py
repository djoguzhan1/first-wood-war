"""Find all wood/resource modification paths in Assembly-UnityScript.dll."""
import struct
from pathlib import Path

import dnfile

BAK = Path(
    r"c:\Users\salat\Downloads\sohbet\apk_analysis_temp\first-wood-war"
    r"\apk_extracted\assets\bin\Data\Managed\Assembly-UnityScript.dll.bak"
)

WOOD_STFLD = bytes([0x7D])  # will match any stfld, filter by token
# PlayerResources.__wood token - resolved at runtime
RESOURCE_METHODS = {
    "add", "remove", "spent", "mining", "setResource", "changeResource",
    "get_wood", "getWood", "set_wood", "update", "start", "canSpent",
}


def bounds(pe, data, rva):
    base = pe.get_offset_from_rva(rva)
    fmt = data[base] & 3
    if fmt == 2:
        return base + 1, data[base] >> 2
    return base + 12, struct.unpack_from("<I", data, base + 4)[0]


def field_map(pe):
    return {0x04000000 | (i + 1): str(row.Name) for i, row in enumerate(pe.net.mdtables.Field.rows)}


def method_map(pe):
    return {0x06000000 | (i + 1): str(row.Name) for i, row in enumerate(pe.net.mdtables.MethodDef.rows)}


def find_wood_token(pe, fields):
    for tok, name in fields.items():
        if name == "__wood" or name == "wood":
            return tok
    for tok, name in fields.items():
        if "wood" in name.lower():
            print(f"  wood-like field: {name} 0x{tok:08X}")
    return None


def scan_stfld_token(pe, data, token, label):
    pat = bytes([0x7D]) + struct.pack("<I", token)
    hits = []
    for trow in pe.net.mdtables.TypeDef:
        tn = str(trow.TypeName)
        for idx in trow.MethodList:
            m = idx.row
            if not m.Rva:
                continue
            co, sz = bounds(pe, data, m.Rva)
            if pat in data[co : co + sz]:
                hits.append(f"{tn}.{m.Name}")
    print(f"\n=== stfld {label} ({pat.hex()}) count={len(hits)} ===")
    for h in hits:
        print(f"  {h}")


def scan_callvirt(pe, data, method_name, methods):
    toks = [t for t, n in methods.items() if n == method_name]
    for tok in toks:
        pat = bytes([0x6F]) + struct.pack("<I", tok)
        hits = []
        for trow in pe.net.mdtables.TypeDef:
            tn = str(trow.TypeName)
            for idx in trow.MethodList:
                m = idx.row
                if not m.Rva:
                    continue
                co, sz = bounds(pe, data, m.Rva)
                if pat in data[co : co + sz]:
                    hits.append(f"{tn}.{m.Name}")
        print(f"\n=== callvirt {method_name} ({tok:#x}) count={len(hits)} ===")
        for h in hits[:50]:
            print(f"  {h}")
        if len(hits) > 50:
            print(f"  ... +{len(hits)-50}")


def dump_method(pe, data, tn, mn, nbytes=300):
    for trow in pe.net.mdtables.TypeDef:
        if str(trow.TypeName) != tn:
            continue
        for idx in trow.MethodList:
            if str(idx.row.Name) != mn:
                continue
            co, sz = bounds(pe, data, idx.row.Rva)
            print(f"\n--- {tn}.{mn} off={co} sz={sz} ---")
            print(data[co : co + min(sz, nbytes)].hex())
            return


def main():
    data = BAK.read_bytes()
    pe = dnfile.dnPE(str(BAK))
    fields = field_map(pe)
    methods = method_map(pe)

    wood_tok = find_wood_token(pe, fields)
    print(f"wood field token: {wood_tok:#x if wood_tok else 'NOT FOUND'}")

    if wood_tok:
        scan_stfld_token(pe, data, wood_tok, fields.get(wood_tok, "wood"))

    for mn in ("add", "remove", "spent", "mining", "canSpent"):
        scan_callvirt(pe, data, mn, methods)

    for tn, mn in [
        ("ComputerBotArmy", "buildUnit"),
        ("ComputerBotArmy", "DoDecision"),
        ("ComputerBot", "DoDecision"),
        ("ComputerBot", "Init"),
        ("PlayerInfo", "setupResources"),
        ("Players", "initBot"),
        ("Players", "initPlayer"),
        ("BuildingMain", "addUnitList"),
        ("PlayerResources", "add"),
        ("PlayerResources", "mining"),
    ]:
        dump_method(pe, data, tn, mn)

    # Search ResourceType.Wood enum usage - ldc.i4 with getValue patterns
    print("\n=== ComputerBot* methods (names containing build/spawn/unit) ===")
    for trow in pe.net.mdtables.TypeDef:
        tn = str(trow.TypeName)
        if not tn.startswith("Computer"):
            continue
        for idx in trow.MethodList:
            mn = str(idx.row.Name)
            if any(k in mn.lower() for k in ("build", "spawn", "unit", "army", "wood", "resource")):
                m = idx.row
                if m.Rva:
                    co, sz = bounds(pe, data, m.Rva)
                    print(f"  {tn}.{mn} sz={sz}")


if __name__ == "__main__":
    main()
