"""Disassemble Players.initPlayer / initBot with resolved field names."""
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
    row = pe.net.mdtables.Field.rows[rid - 1]
    for trow in pe.net.mdtables.TypeDef:
        for f in trow.FieldList:
            if f.row.index + 1 == rid:
                return f"{trow.TypeName}.{row.Name}"
    return f"0x{tok:08X}"


def method_name(pe, tok):
    rid = tok & 0xFFFFFF
    if 1 <= rid <= len(pe.net.mdtables.MethodDef.rows):
        return str(pe.net.mdtables.MethodDef.rows[rid - 1].Name)
    return f"0x{tok:08X}"


def disasm(pe, il):
    i = 0
    while i < len(il):
        b = il[i]
        if b in (0x7B, 0x7D, 0x7E):
            tok = struct.unpack_from("<I", il, i + 1)[0]
            op = {0x7B: "ldfld", 0x7D: "stfld", 0x7E: "ldsfld"}[b]
            print(f"+{i:03d} {op} {field_name(pe, tok)}")
            i += 5
        elif b in (0x6F, 0x70, 0x28):
            tok = struct.unpack_from("<I", il, i + 1)[0]
            op = {0x6F: "callvirt", 0x70: "call", 0x28: "call"}[b]
            print(f"+{i:03d} {op} {method_name(pe, tok)}")
            i += 5
        elif b == 0x17:
            print(f"+{i:03d} ldc.i4.1")
            i += 1
        elif b == 0x16:
            print(f"+{i:03d} ldc.i4.0")
            i += 1
        elif b in (0x02, 0x03, 0x04):
            print(f"+{i:03d} ldarg.{b - 2}")
            i += 1
        elif b == 0x2A:
            print(f"+{i:03d} ret")
            i += 1
        elif b == 0x39:
            off = struct.unpack_from("<i", il, i + 1)[0]
            print(f"+{i:03d} brfalse -> {i + 5 + off}")
            i += 5
        elif b == 0x38:
            off = struct.unpack_from("<i", il, i + 1)[0]
            print(f"+{i:03d} br -> {i + 5 + off}")
            i += 5
        elif b == 0x73:
            tok = struct.unpack_from("<I", il, i + 1)[0]
            print(f"+{i:03d} newobj {method_name(pe, tok)}")
            i += 5
        else:
            i += 1


def main():
    data = BAK.read_bytes()
    pe = dnfile.dnPE(str(BAK))
    for mn in ("initPlayer", "initBot"):
        print(f"\n{'='*60}\nPlayers.{mn}")
        for trow in pe.net.mdtables.TypeDef:
            if str(trow.TypeName) != "Players":
                continue
            for idx in trow.MethodList:
                if str(idx.row.Name) != mn:
                    continue
                co, sz = bounds(pe, data, idx.row.Rva)
                disasm(pe, data[co : co + sz])


if __name__ == "__main__":
    main()
