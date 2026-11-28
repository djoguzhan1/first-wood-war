"""Dump PlayerResources fields, init IL, and App.playerMain tokens."""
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


def field_map(pe):
    out = {}
    for i, row in enumerate(pe.net.mdtables.Field.rows):
        out[0x04000000 | (i + 1)] = str(row.Name)
    return out


def method_name(pe, tok):
    idx = tok & 0xFFFFFF
    if 1 <= idx <= len(pe.net.mdtables.MethodDef.rows):
        return str(pe.net.mdtables.MethodDef.rows[idx - 1].Name)
    return f"0x{tok:08X}"


def disasm_fields(il, fields, limit=400):
    i = 0
    while i < min(len(il), limit):
        b = il[i]
        if b in (0x7B, 0x7D):
            tok = struct.unpack_from("<I", il, i + 1)[0]
            op = "ldfld" if b == 0x7B else "stfld"
            print(f"  +{i:03d} {op} {fields.get(tok, tok)}")
            i += 5
        elif b == 0x7E:
            tok = struct.unpack_from("<I", il, i + 1)[0]
            print(f"  +{i:03d} ldsfld {fields.get(tok, tok)}")
            i += 5
        elif b == 0x6F:
            tok = struct.unpack_from("<I", il, i + 1)[0]
            print(f"  +{i:03d} callvirt {method_name(pe, tok)}")
            i += 5
        elif b == 0x17:
            print(f"  +{i:03d} ldc.i4.1")
            i += 1
        elif b == 0x16:
            print(f"  +{i:03d} ldc.i4.0")
            i += 1
        elif b == 0x2A:
            print(f"  +{i:03d} ret")
            i += 1
        elif b in (0x02, 0x03):
            print(f"  +{i:03d} ldarg.{b - 2}")
            i += 1
        elif b == 0x2C:
            print(f"  +{i:03d} brfalse.s +{il[i + 1]}")
            i += 2
        elif b == 0x2D:
            print(f"  +{i:03d} brtrue.s +{il[i + 1]}")
            i += 2
        elif b == 0x39:
            off = struct.unpack_from("<i", il, i + 1)[0]
            print(f"  +{i:03d} brfalse -> {i + 5 + off}")
            i += 5
        elif b == 0xFE and i + 1 < len(il) and il[i + 1] == 0x01:
            print(f"  +{i:03d} ceq")
            i += 2
        elif b == 0x14:
            print(f"  +{i:03d} ldnull")
            i += 1
        else:
            print(f"  +{i:03d} 0x{b:02x}")
            i += 1


def main():
    data = BAK.read_bytes()
    pe = dnfile.dnPE(str(BAK))
    fields = field_map(pe)

    print("=== PlayerResources fields ===")
    for trow in pe.net.mdtables.TypeDef:
        if str(trow.TypeName) != "PlayerResources":
            continue
        for f in trow.FieldList:
            for i, row in enumerate(pe.net.mdtables.Field.rows):
                if row is f.row:
                    tok = 0x04000000 | (i + 1)
                    print(f"  {row.Name:25s} 0x{tok:08X} IL={tok.to_bytes(4,'little').hex()}")

    for tok in (0x0400074C, 0x0400074D, 0x04000755):
        print(f"\nToken 0x{tok:08X} = {fields.get(tok, '?')}")

    print("\n=== PlayerMain.init (field ops) ===")
    for trow in pe.net.mdtables.TypeDef:
        if str(trow.TypeName) != "PlayerMain":
            continue
        for idx in trow.MethodList:
            if str(idx.row.Name) != "init":
                continue
            co, sz = bounds(pe, data, idx.row.Rva)
            disasm_fields(data[co : co + sz], fields)

    print("\n=== PlayerResources.start ===")
    for trow in pe.net.mdtables.TypeDef:
        if str(trow.TypeName) != "PlayerResources":
            continue
        for idx in trow.MethodList:
            if str(idx.row.Name) != "start":
                continue
            co, sz = bounds(pe, data, idx.row.Rva)
            print(f"  sz={sz}")
            disasm_fields(data[co : co + sz], fields)

    print("\n=== ComputerBot.copyDecision ===")
    for trow in pe.net.mdtables.TypeDef:
        if str(trow.TypeName) != "ComputerBot":
            continue
        for idx in trow.MethodList:
            if str(idx.row.Name) != "copyDecision":
                continue
            co, sz = bounds(pe, data, idx.row.Rva)
            disasm_fields(data[co : co + sz], fields, 150)

    print("\n=== App static fields ===")
    for trow in pe.net.mdtables.TypeDef:
        if str(trow.TypeName) != "App":
            continue
        for f in trow.FieldList:
            for i, row in enumerate(pe.net.mdtables.Field.rows):
                if row is f.row:
                    tok = 0x04000000 | (i + 1)
                    print(f"  {row.Name:20s} ldsfld=7E{tok.to_bytes(4,'little').hex()}")

    print("\n=== PlayerMain fields ===")
    for trow in pe.net.mdtables.TypeDef:
        if str(trow.TypeName) != "PlayerMain":
            continue
        for f in trow.FieldList:
            for i, row in enumerate(pe.net.mdtables.Field.rows):
                if row is f.row:
                    tok = 0x04000000 | (i + 1)
                    print(f"  {row.Name:25s} 0x{tok:08X}")

    print("\n=== stfld mainResources (0x55) writers ===")
    pat = bytes([0x7D, 0x55, 0x07, 0x00, 0x04])
    for trow in pe.net.mdtables.TypeDef:
        tn = str(trow.TypeName)
        for idx in trow.MethodList:
            m = idx.row
            if not m.Rva:
                continue
            co, sz = bounds(pe, data, m.Rva)
            if pat in data[co : co + sz]:
                print(f"  {tn}.{m.Name}")

    print("\n=== stfld defaultLevel (0x4C) writers ===")
    pat4c = bytes([0x7D, 0x4C, 0x07, 0x00, 0x04])
    for trow in pe.net.mdtables.TypeDef:
        tn = str(trow.TypeName)
        for idx in trow.MethodList:
            m = idx.row
            if not m.Rva:
                continue
            co, sz = bounds(pe, data, m.Rva)
            if pat4c in data[co : co + sz]:
                print(f"  {tn}.{m.Name}")

    print("\n=== canSpent fat field refs ===")
    for trow in pe.net.mdtables.TypeDef:
        if str(trow.TypeName) != "PlayerResources":
            continue
        for idx in trow.MethodList:
            if str(idx.row.Name) != "canSpent":
                continue
            m = idx.row
            if not m.Rva:
                continue
            base = pe.get_offset_from_rva(m.Rva)
            if (data[base] & 3) == 2:
                continue
            co, sz = bounds(pe, data, m.Rva)
            print(f"  fat sz={sz}")
            il = data[co : co + sz]
            i = 0
            while i < sz - 4:
                if il[i] in (0x7B, 0x7D):
                    tok = struct.unpack_from("<I", il, i + 1)[0]
                    op = "ldfld" if il[i] == 0x7B else "stfld"
                    print(f"    +{i}: {op} {fields.get(tok, tok)}")
                    i += 5
                else:
                    i += 1


if __name__ == "__main__":
    main()
