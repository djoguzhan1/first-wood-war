"""Verify whether human and AI share the same PlayerResources instance."""
import struct
from pathlib import Path

import dnfile

BAK = Path(
    r"c:\Users\salat\Downloads\sohbet\apk_analysis_temp\first-wood-war"
    r"\apk_extracted\assets\bin\Data\Managed\Assembly-UnityScript.dll.bak"
)


def bounds(pe, data, rva):
    base = pe.get_offset_from_rva(rva)
    fmt = data[base] & 3
    if fmt == 2:
        return base + 1, data[base] >> 2
    return base + 12, struct.unpack_from("<I", data, base + 4)[0]


def field_name(pe, tok):
    rid = tok & 0xFFFFFF
    try:
        row = pe.net.mdtables.Field.rows[rid - 1]
        for trow in pe.net.mdtables.TypeDef:
            for f in trow.FieldList:
                if f.row.index + 1 == rid:
                    return f"{trow.TypeName}.{row.Name}"
    except Exception:
        pass
    return f"0x{tok:08X}"


def disasm(pe, data, co, sz, limit=500):
    i = 0
    while i < min(sz, limit):
        b = data[co + i]
        if b in (0x7B, 0x7D):
            tok = struct.unpack_from("<I", data, co + i + 1)[0]
            op = "ldfld" if b == 0x7B else "stfld"
            print(f"  +{i:03d} {op} {field_name(pe, tok)}")
            i += 5
        elif b == 0x7E:
            tok = struct.unpack_from("<I", data, co + i + 1)[0]
            print(f"  +{i:03d} ldsfld {field_name(pe, tok)}")
            i += 5
        elif b in (0x6F, 0x70):
            tok = struct.unpack_from("<I", data, co + i + 1)[0]
            op = "callvirt" if b == 0x6F else "call"
            rid = tok & 0xFFFFFF
            mn = str(pe.net.mdtables.MethodDef.rows[rid - 1].Name) if rid else "?"
            print(f"  +{i:03d} {op} {mn}")
            i += 5
        elif b == 0x73:
            tok = struct.unpack_from("<I", data, co + i + 1)[0]
            print(f"  +{i:03d} newobj {field_name(pe, tok)}")
            i += 5
        elif b == 0x17:
            print(f"  +{i:03d} ldc.i4.1")
            i += 1
        elif b == 0x16:
            print(f"  +{i:03d} ldc.i4.0")
            i += 1
        elif b in (0x02, 0x03, 0x04):
            print(f"  +{i:03d} ldarg.{b - 2}")
            i += 1
        elif b == 0x2A:
            print(f"  +{i:03d} ret")
            i += 1
        elif b == 0x39:
            off = struct.unpack_from("<i", data, co + i + 1)[0]
            print(f"  +{i:03d} brfalse -> {i + 5 + off}")
            i += 5
        elif b == 0x38:
            off = struct.unpack_from("<i", data, co + i + 1)[0]
            print(f"  +{i:03d} br -> {i + 5 + off}")
            i += 5
        else:
            print(f"  +{i:03d} 0x{b:02x}")
            i += 1


def dump_method(pe, data, tn, mn):
    for trow in pe.net.mdtables.TypeDef:
        if str(trow.TypeName) != tn:
            continue
        for idx in trow.MethodList:
            if str(idx.row.Name) != mn:
                continue
            co, sz = bounds(pe, data, idx.row.Rva)
            print(f"\n{'='*60}\n{tn}.{mn} off={co} sz={sz}")
            disasm(pe, data, co, sz)
            return


def main():
    data = BAK.read_bytes()
    pe = dnfile.dnPE(str(BAK))

    print("=== PlayerInfo static field 0x040006CF ===")
    print(field_name(pe, 0x040006CF))

    print("\n=== PlayerInfo fields ===")
    for trow in pe.net.mdtables.TypeDef:
        if str(trow.TypeName) != "PlayerInfo":
            continue
        for f in trow.FieldList:
            for i, row in enumerate(pe.net.mdtables.Field.rows):
                if row is f.row:
                    tok = 0x04000000 | (i + 1)
                    print(f"  {row.Name} 0x{tok:08X}")

    dump_method(pe, data, "PlayerInfo", "setupResources")
    dump_method(pe, data, "Players", "initPlayer")
    dump_method(pe, data, "Players", "initBot")
    dump_method(pe, data, "PlayerMain", "init")

    # Who assigns PlayerMain.resources?
    print("\n=== stfld PlayerMain.resources (7DE6060004) ===")
    pat = bytes([0x7D, 0xE6, 0x06, 0x00, 0x04])
    for trow in pe.net.mdtables.TypeDef:
        tn = str(trow.TypeName)
        for idx in trow.MethodList:
            m = idx.row
            if not m.Rva:
                continue
            co, sz = bounds(pe, data, m.Rva)
            if pat in data[co : co + sz]:
                print(f"  {tn}.{m.Name}")

    # Who calls setupResources - search string in metadata / UnitySendMessage
    print("\n=== setupResources string refs ===")
    for i, row in enumerate(pe.net.mdtables.StringHeap.rows if hasattr(pe.net.mdtables, 'StringHeap') else []):
        pass
    # brute: search UTF8 in file
    if b"setupResources" in data:
        print("  setupResources string exists in DLL")

    # App.playerMain assignment
    print("\n=== stfld App.playerMain ===")
    pat2 = bytes([0x7D, 0x97, 0x00, 0x00, 0x04])
    for trow in pe.net.mdtables.TypeDef:
        tn = str(trow.TypeName)
        for idx in trow.MethodList:
            m = idx.row
            if not m.Rva:
                continue
            co, sz = bounds(pe, data, m.Rva)
            if pat2 in data[co : co + sz]:
                print(f"  {tn}.{m.Name}")


if __name__ == "__main__":
    main()
