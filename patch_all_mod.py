"""DEPRECATED tablet/workspace patch — use apply_findik_phone.py for phone."""
import sys
sys.exit("DEPRECATED: use apply_findik_phone.py for phone APK patching")

"""First Wood War mod: human-only unlimited nuts + first 20 map nodes unlocked."""
import os
import shutil
import struct
from pathlib import Path

import dnfile

ROOT = Path(r"c:\Users\salat\Downloads\sohbet\apk_analysis_temp\first-wood-war")
MANAGED = ROOT / "apk_extracted" / "assets" / "bin" / "Data" / "Managed"
US_DLL = MANAGED / "Assembly-UnityScript.dll"
US_BAK = MANAGED / "Assembly-UnityScript.dll.bak"
FP_DLL = MANAGED / "Assembly-CSharp-firstpass.dll"
FP_BAK = MANAGED / "Assembly-CSharp-firstpass.dll.bak"

# Human detection: this == App.playerMain.resources (reference equality).
APP_PLAYER_MAIN_LDSFLD = bytes([0x7E, 0x97, 0x00, 0x00, 0x04])
PLAYER_MAIN_RESOURCES_LDFLD = bytes([0x7B, 0xE6, 0x06, 0x00, 0x04])
# ldarg.0; ldsfld App.playerMain; brfalse.s +10 (null->vanilla@18);
# ldfld resources; bne.un.s +3 (AI->vanilla@18); br.s +21 (human skip Wood/fındık only)
SPENT_PREFIX = (
    bytes([0x02])
    + APP_PLAYER_MAIN_LDSFLD
    + bytes([0x2C, 0x0A])
    + PLAYER_MAIN_RESOURCES_LDFLD
    + bytes([0x3E, 0x03, 0x2B, 0x15, 0x00])
)
SPENT_BOT_LANDING_OFF = 18
# Fat canSpent: bne.un.s +3 -> vanilla@18 (AI); ldc.i4.1; ret (human unlimited UI).
# Avoids ceq (Unity Mono InvalidProgram on this device). Null -> brfalse.s -> byte 18.
CANSPENT_FAT_LANDING_OFF = 18
CANSPENT_FAT_PREFIX = (
    bytes([0x02])
    + APP_PLAYER_MAIN_LDSFLD
    + bytes([0x2C, 0x0A])
    + PLAYER_MAIN_RESOURCES_LDFLD
    + bytes([0x3E, 0x03, 0x17, 0x2A, 0x00])
)
CANSPENT_HUMAN_TRUE_OFF = 159876  # ldc.i4.1 before bool return epilogue
IS_NEXT_LEVEL_PARSE_PROLOGUE = bytes.fromhex(
    "0372ab2c00706fe400000ad04c020002283800000a6f0701000a744c020002754c0200020a"
)
IS_NEXT_LEVEL_INJECT_OFF = len(IS_NEXT_LEVEL_PARSE_PROLOGUE)
IS_NEXT_LEVEL_UNLOCK = bytes([0x17, 0x2A])
# canBuy stays vanilla: uses PlayerInfo.resources.canSpent after initPlayer sync below.
# Link HUD PlayerInfo.resources to human gameplay pool (canBuy/tutorial uses PlayerInfo.resources).
INIT_PLAYER_RESOURCES_CALL = bytes([0x28, 0x88, 0x01, 0x00, 0x06])
INIT_PLAYER_STFLD_MAIN_RES = bytes([0x7D, 0xE6, 0x06, 0x00, 0x04])
INIT_PLAYER_STSFLD_PINFO_RES = bytes([0x80, 0xCF, 0x06, 0x00, 0x04])
INIT_PLAYER_RESOURCES_SYNC = (
    INIT_PLAYER_RESOURCES_CALL
    + bytes([0x25])  # dup
    + INIT_PLAYER_STFLD_MAIN_RES
    + INIT_PLAYER_STSFLD_PINFO_RES
)
INIT_PLAYER_RESOURCES_SYNC_OFF = 49105
# TutorialItem.Update wait branch stays vanilla (NOP bypass caused InvalidProgram at IL_00ff ret).
TUTORIAL_WAIT_BRANCH_OFF = 74956
TUTORIAL_WAIT_BRANCH_VANILLA = bytes([0x39, 0x26, 0x00, 0x00, 0x00])


def bounds_from_rva(pe, data, rva):
    base = pe.get_offset_from_rva(rva)
    fmt = data[base] & 3
    if fmt == 2:
        sz = data[base] >> 2
        return {"kind": "tiny", "header_off": base, "code_off": base + 1, "old_code_size": sz}
    if fmt == 3:
        code_sz = struct.unpack_from("<I", data, base + 4)[0]
        return {"kind": "fat", "header_off": base, "code_off": base + 12, "old_code_size": code_sz}
    raise SystemExit(f"Unknown method header fmt={fmt} at offset {base}")


def apply_spent_prefix(data: bytearray, code_off: int, old_sz: int, label: str):
    if len(SPENT_PREFIX) > old_sz:
        raise SystemExit(f"ABORT {label}: prefix too large ({len(SPENT_PREFIX)} > {old_sz})")
    data[code_off : code_off + len(SPENT_PREFIX)] = SPENT_PREFIX
    print(f"Patched {label}: {len(SPENT_PREFIX)}b prefix at file offset {code_off}")


def apply_canspent_fat_prefix(data: bytearray, code_off: int, old_sz: int, label: str):
    if len(CANSPENT_FAT_PREFIX) != CANSPENT_FAT_LANDING_OFF:
        raise SystemExit(
            f"ABORT {label}: prefix must be {CANSPENT_FAT_LANDING_OFF}b, got {len(CANSPENT_FAT_PREFIX)}"
        )
    if len(CANSPENT_FAT_PREFIX) > old_sz:
        raise SystemExit(f"ABORT {label}: prefix too large ({len(CANSPENT_FAT_PREFIX)} > {old_sz})")
    land = data[code_off + CANSPENT_FAT_LANDING_OFF]
    if land != 0x03:
        raise SystemExit(
            f"ABORT {label}: AI landing byte 0x{land:02x} (want ldarg.1 0x03)"
        )
    data[code_off : code_off + len(CANSPENT_FAT_PREFIX)] = CANSPENT_FAT_PREFIX
    print(f"Patched {label}: {len(CANSPENT_FAT_PREFIX)}b human-only prefix at file offset {code_off}")


def apply_is_next_level(data: bytearray, code_off: int, old_sz: int, header_off: int):
    new_il = bytes([0x17, 0x2A])
    if len(new_il) > old_sz:
        raise SystemExit("ABORT isNextLevel: new body larger than method slot")
    data[code_off : code_off + len(new_il)] = new_il
    if old_sz > len(new_il):
        data[code_off + len(new_il) : code_off + old_sz] = b"\x00" * (old_sz - len(new_il))
    struct.pack_into("<H", data, header_off + 2, 1)
    struct.pack_into("<I", data, header_off + 4, len(new_il))
    print(
        f"Patched MenuPoints.isNextLevel: always-true body {new_il.hex()} at file offset {code_off}; code size {len(new_il)}b"
    )


def apply_init_player_resources_sync(data: bytearray, pe, bak: bytes):
    """Players.initPlayer: dup + stsfld PlayerInfo.resources; compact 6 NOPs to keep method size."""
    init_rvas = find_rvas(pe, "Players", "initPlayer")
    if len(init_rvas) != 1:
        raise SystemExit(f"ABORT expected 1 initPlayer RVA, got {len(init_rvas)}")
    bounds = bounds_from_rva(pe, bak, init_rvas[0])
    if bounds["kind"] != "fat":
        raise SystemExit("ABORT initPlayer expected fat method")
    code_off = bounds["code_off"]
    old_sz = bounds["old_code_size"]
    il = bytearray(data[code_off : code_off + old_sz])
    vanilla = INIT_PLAYER_RESOURCES_CALL + INIT_PLAYER_STFLD_MAIN_RES
    sync_rel = INIT_PLAYER_RESOURCES_SYNC_OFF - code_off
    if il[sync_rel : sync_rel + len(vanilla)] != vanilla:
        raise SystemExit(
            f"ABORT initPlayer resources assign: {il[sync_rel:sync_rel+len(vanilla)].hex()}"
        )
    nop_offsets = sorted(
        [o - code_off for o in (49253, 49227)],
        reverse=True,
    )
    for rel in nop_offsets:
        if il[rel : rel + 3] != bytes([0x00, 0x00, 0x00]):
            raise SystemExit(f"ABORT initPlayer NOP run missing at rel {rel}")
        del il[rel : rel + 3]
    il[sync_rel : sync_rel + len(vanilla)] = INIT_PLAYER_RESOURCES_SYNC
    if len(il) != old_sz:
        raise SystemExit(f"ABORT initPlayer size {len(il)} != {old_sz}")
    data[code_off : code_off + old_sz] = il
    print(
        f"Patched Players.initPlayer: PlayerInfo.resources sync at file offset "
        f"{INIT_PLAYER_RESOURCES_SYNC_OFF} (size-neutral NOP compact)"
    )


def verify(data: bytes, pe, spent_offs, canspent_fat_offs, is_next_code_off):
    for off in spent_offs:
        pfx = data[off : off + len(SPENT_PREFIX)]
        if pfx != SPENT_PREFIX:
            raise SystemExit(f"ABORT bad spent prefix at {off}: {pfx.hex()}")
        land = data[off + SPENT_BOT_LANDING_OFF]
        if land not in (0x02, 0x03, 0x16, 0x6F):
            raise SystemExit(f"ABORT spent AI landing byte 0x{land:02x} at {off + SPENT_BOT_LANDING_OFF}")

    for off in canspent_fat_offs:
        pfx = data[off : off + len(CANSPENT_FAT_PREFIX)]
        if pfx != CANSPENT_FAT_PREFIX:
            raise SystemExit(f"ABORT bad canSpent fat prefix at {off}: {pfx.hex()}")
        if data[off + CANSPENT_FAT_LANDING_OFF] != 0x03:
            raise SystemExit(f"ABORT canSpent AI landing at {off + CANSPENT_FAT_LANDING_OFF}")
        if data[CANSPENT_HUMAN_TRUE_OFF] != 0x17:
            raise SystemExit("ABORT canSpent human true landing missing ldc.i4.1")

    sync = data[
        INIT_PLAYER_RESOURCES_SYNC_OFF : INIT_PLAYER_RESOURCES_SYNC_OFF + len(INIT_PLAYER_RESOURCES_SYNC)
    ]
    if sync != INIT_PLAYER_RESOURCES_SYNC:
        raise SystemExit(f"ABORT initPlayer resources sync: {sync.hex()}")

    if data[is_next_code_off : is_next_code_off + 2] != bytes([0x17, 0x2A]):
        raise SystemExit(f"ABORT isNextLevel body: {data[is_next_code_off:is_next_code_off+2].hex()}")
    hdr_off = is_next_code_off - 12
    trimmed = struct.unpack_from("<I", data, hdr_off + 4)[0]
    if trimmed != 2:
        raise SystemExit(f"ABORT isNextLevel code size {trimmed} != 2")

    bak = US_BAK.read_bytes()
    pe_bak = dnfile.dnPE(str(US_BAK))
    for rva in find_rvas(pe_bak, "UpgradesPlatformUnit", "canBuy"):
        p = bounds_from_rva(pe_bak, bak, rva)
        co, sz = p["code_off"], p["old_code_size"]
        if data[co : co + sz] != bak[co : co + sz]:
            raise SystemExit(f"ABORT canBuy modified at {co}")

    if FP_BAK.is_file() and FP_DLL.is_file():
        if FP_DLL.read_bytes() != FP_BAK.read_bytes():
            raise SystemExit("ABORT Assembly-CSharp-firstpass.dll was modified (tutorial DLL must stay vanilla)")

    print(
        "Verify OK: human-only spent+canSpent (playerMain.resources, null-safe); "
        "vanilla canBuy; initPlayer PlayerInfo sync; isNextLevel unlock; "
        "tutorial Update vanilla; firstpass untouched"
    )


def find_rvas(pe, type_name, method_name):
    out = []
    for trow in pe.net.mdtables.TypeDef:
        if str(trow.TypeName) != type_name:
            continue
        for idx in trow.MethodList:
            if str(idx.row.Name) == method_name:
                out.append(idx.row.Rva)
    return out


def main():
    if not US_BAK.is_file():
        raise SystemExit(f"Missing backup: {US_BAK}")
    shutil.copy2(US_BAK, US_DLL)
    print(f"Restored {US_DLL.name} from .bak")

    data = bytearray(US_DLL.read_bytes())
    pe = dnfile.dnPE(str(US_BAK))

    spent_offs = []
    for rva in find_rvas(pe, "PlayerResources", "spent"):
        p = bounds_from_rva(pe, data, rva)
        apply_spent_prefix(data, p["code_off"], p["old_code_size"], f"spent@{p['code_off']}")
        spent_offs.append(p["code_off"])

    canspent_fat_offs = []
    for rva in find_rvas(pe, "PlayerResources", "canSpent"):
        p = bounds_from_rva(pe, data, rva)
        if p["kind"] == "tiny":
            print(f"Skip canSpent tiny at {p['code_off']}: vanilla wrapper")
            continue
        apply_canspent_fat_prefix(data, p["code_off"], p["old_code_size"], f"canSpent@{p['code_off']}")
        canspent_fat_offs.append(p["code_off"])

    apply_init_player_resources_sync(data, pe, bytes(US_BAK.read_bytes()))

    is_next_rvas = find_rvas(pe, "MenuPoints", "isNextLevel")
    if len(is_next_rvas) != 1:
        raise SystemExit(f"ABORT expected 1 isNextLevel RVA, got {len(is_next_rvas)}")
    is_next_p = bounds_from_rva(pe, data, is_next_rvas[0])
    apply_is_next_level(
        data, is_next_p["code_off"], is_next_p["old_code_size"], is_next_p["header_off"]
    )
    is_next_code_off = is_next_p["code_off"]

    verify(bytes(data), pe, spent_offs, canspent_fat_offs, is_next_code_off)

    tmp = US_DLL.with_suffix(".dll.tmp")
    tmp.write_bytes(data)
    os.replace(tmp, US_DLL)
    print(
        "=== Patch complete: human-only nuts, vanilla canBuy+tutorial Update, PlayerInfo sync ==="
    )


if __name__ == "__main__":
    main()
