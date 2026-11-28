"""Trace setMain/setupResources and App.playerMain.resources comparison patch design."""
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


def field_token(pe, type_name, field_name):
    for trow in pe.net.mdtables.TypeDef:
        if str(trow.TypeName) != type_name:
            continue
        for f in trow.FieldList:
            if str(f.row.Name) == field_name:
                for i, row in enumerate(pe.net.mdtables.Field.rows):
                    if row is f.row:
                        return 0x04000000 | (i + 1)
    return None


def find_method_token(pe, type_name, method_name):
    for trow in pe.net.mdtables.TypeDef:
        if str(trow.TypeName) != type_name:
            continue
        for idx in trow.MethodList:
            if str(idx.row.Name) == method_name:
                for i, row in enumerate(pe.net.mdtables.MethodDef.rows):
                    if row is idx.row:
                        return 0x06000000 | (i + 1)
    return None


def scan_calls(pe, data, target_tok, label):
    pat_call = bytes([0x70]) + struct.pack("<I", target_tok)
    pat_cv = bytes([0x6F]) + struct.pack("<I", target_tok)
    hits = []
    for trow in pe.net.mdtables.TypeDef:
        tn = str(trow.TypeName)
        for idx in trow.MethodList:
            m = idx.row
            if not m.Rva:
                continue
            co, sz = bounds(pe, data, m.Rva)
            il = data[co : co + sz]
            if pat_call in il or pat_cv in il:
                hits.append(f"{tn}.{m.Name}")
    print(f"\n=== Callers of {label} ({target_tok:#x}) count={len(hits)} ===")
    for h in hits:
        print(f"  {h}")


def main():
    data = BAK.read_bytes()
    pe = dnfile.dnPE(str(BAK))

    app_pm = field_token(pe, "App", "playerMain")
    pm_res = field_token(pe, "PlayerMain", "resources")
    pr_main = field_token(pe, "PlayerResources", "mainResources")
    pr_bot = field_token(pe, "PlayerResources", "bot")
    pr_level = field_token(pe, "PlayerResources", "defaultLevel")

    print("Field tokens:")
    for name, tok in [
        ("App.playerMain", app_pm),
        ("PlayerMain.resources", pm_res),
        ("PlayerResources.mainResources", pr_main),
        ("PlayerResources.bot", pr_bot),
        ("PlayerResources.defaultLevel", pr_level),
    ]:
        print(f"  {name}: 0x{tok:08X} IL_ldsfld=7E{tok.to_bytes(4,'little').hex()} ldfld=7B{tok.to_bytes(4,'little').hex()}")

    setup_tok = find_method_token(pe, "PlayerInfo", "setupResources")
    setmain_tok = find_method_token(pe, "PlayerResources", "setMain")
    scan_calls(pe, data, setup_tok, "PlayerInfo.setupResources")
    scan_calls(pe, data, setmain_tok, "PlayerResources.setMain")

    # PlayerInfo.setupResources full disasm
    print("\n=== PlayerInfo.setupResources IL ===")
    for trow in pe.net.mdtables.TypeDef:
        if str(trow.TypeName) != "PlayerInfo":
            continue
        for idx in trow.MethodList:
            if str(idx.row.Name) != "setupResources":
                continue
            co, sz = bounds(pe, data, idx.row.Rva)
            print(data[co : co + sz].hex())

    # Players.initPlayer - search setupResources call pattern
    print("\n=== initPlayer / initBot - search setupResources/setMain ===")
    for mn in ("initPlayer", "initBot"):
        for trow in pe.net.mdtables.TypeDef:
            if str(trow.TypeName) != "Players":
                continue
            for idx in trow.MethodList:
                if str(idx.row.Name) != mn:
                    continue
                co, sz = bounds(pe, data, idx.row.Rva)
                il = data[co : co + sz]
                if setup_tok:
                    if bytes([0x6F]) + struct.pack("<I", setup_tok) in il:
                        print(f"  {mn} calls setupResources")
                    if bytes([0x70]) + struct.pack("<I", setup_tok) in il:
                        print(f"  {mn} calls setupResources (call)")
                if setmain_tok:
                    if bytes([0x6F]) + struct.pack("<I", setmain_tok) in il:
                        print(f"  {mn} calls setMain directly")

    # Proposed App.playerMain.resources prefix for spent:
    # 02 7E97000004 7BD0060004 FE01 2C03 2A
  # ldarg.0; ldsfld App.playerMain; ldfld resources; ceq; brfalse.s +3; ret
    prefix = bytes([0x02])
    prefix += bytes([0x7E]) + app_pm.to_bytes(4, "little")
    prefix += bytes([0x7B]) + pm_res.to_bytes(4, "little")
    prefix += bytes([0xFE, 0x01, 0x2C, 0x03, 0x2A])
    print(f"\nProposed spent prefix ({len(prefix)} bytes): {prefix.hex()}")
    print("Flow: this==App.playerMain.resources -> ceq true -> brfalse NOT taken -> ret (no spend)")
    print("      AI resources != App.playerMain.resources -> brfalse -> byte 11 vanilla")

    prefix2 = prefix + bytes([0x00, 0x00])  # pad to 12 for canSpent
    prefix2_can = bytes([0x02])
    prefix2_can += bytes([0x7E]) + app_pm.to_bytes(4, "little")
    prefix2_can += bytes([0x7B]) + pm_res.to_bytes(4, "little")
    prefix2_can += bytes([0xFE, 0x01, 0x2C, 0x0A, 0x17, 0x2A, 0x00, 0x00])
    print(f"Proposed canSpent prefix ({len(prefix2_can)} bytes): {prefix2_can.hex()}")
    print("AI landing at byte", len(prefix2_can), "should be ldarg.1 (0x03)")

    # Verify vanilla spent byte 11
    for trow in pe.net.mdtables.TypeDef:
        if str(trow.TypeName) != "PlayerResources":
            continue
        for idx in trow.MethodList:
            if str(idx.row.Name) != "spent":
                continue
            co, sz = bounds(pe, data, idx.row.Rva)
            print(f"\nspent off={co} byte11=0x{data[co+11]:02x} byte18=0x{data[co+18]:02x}")
            co2, sz2 = bounds(pe, data, idx.row.Rva)
            if idx.row.Rva != idx.row.Rva:
                pass
        break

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
            land = len(prefix2_can)
            print(f"canSpent fat off={co} byte@{land}=0x{data[co+land]:02x} (want 0x03 ldarg.1)")


if __name__ == "__main__":
    main()
