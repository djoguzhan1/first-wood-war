"""DEPRECATED — use apply_findik_phone.py for phone mod repack."""
import sys
sys.exit("DEPRECATED: use apply_findik_phone.py (repacks + signs phone APK in one step)")

"""Repack, zipalign, and sign the modded APK."""
import os
import shutil
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(r"c:\Users\salat\Downloads\sohbet\apk_analysis_temp\first-wood-war")
EXTRACTED = ROOT / "apk_extracted"
ORIG = ROOT / "tablet_base.apk"  # phone-installed base (see INSTALL_MOD.md)
OUT_UNSIGNED = ROOT / "FirstWoodWar_2.4_MOD_unsigned.apk"
OUT_ALIGNED = ROOT / "FirstWoodWar_2.4_MOD_aligned.apk"
OUT_FINAL = ROOT / "FirstWoodWar_2.4_MOD_unlimited_nuts_v3.apk"
KEYSTORE = Path.home() / ".android" / "debug.keystore"
DLL_ENTRY = "assets/bin/Data/Managed/Assembly-UnityScript.dll"
from patch_all_mod import (
    CANSPENT_FAT_LANDING_OFF,
    CANSPENT_FAT_PREFIX,
    CANSPENT_HUMAN_TRUE_OFF,
    INIT_PLAYER_RESOURCES_SYNC,
    INIT_PLAYER_RESOURCES_SYNC_OFF,
    SPENT_BOT_LANDING_OFF,
    SPENT_PREFIX,
    TUTORIAL_WAIT_BRANCH_OFF,
    TUTORIAL_WAIT_BRANCH_VANILLA,
)

SPENT_PREFIX_BYTES = SPENT_PREFIX
CANSPENT_FAT_PATCH_BYTES = CANSPENT_FAT_PREFIX
IS_NEXT_LEVEL = bytes.fromhex("172a")
CAN_BUY_VANILLA_HEAD = bytes.fromhex("7ecf060004030416")
SPENT_OFFSETS = (159136, 159268)
CANSPENT_FAT_OFFSET = 159800
IS_NEXT_OFFSET = 299928
CAN_BUY_OFFSET = 268461
CAN_BUY_VANILLA_HEADER = bytes([0x52])  # tiny fmt=2, code size 20
TUTORIAL_WAIT_OFFSET = TUTORIAL_WAIT_BRANCH_OFF
TUTORIAL_WAIT_VANILLA = TUTORIAL_WAIT_BRANCH_VANILLA


def find_zipalign() -> str | None:
    for name in ("zipalign", "zipalign.exe"):
        found = shutil.which(name)
        if found:
            return found
    sdk = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")
    if sdk:
        bt = Path(sdk) / "build-tools"
        if bt.is_dir():
            for ver in sorted(bt.iterdir(), reverse=True):
                candidate = ver / ("zipalign.exe" if os.name == "nt" else "zipalign")
                if candidate.is_file():
                    return str(candidate)
    return None


def pack_unsigned() -> None:
    if not ORIG.is_file():
        raise SystemExit(f"Missing original APK: {ORIG}")

    compress_map = {}
    with zipfile.ZipFile(ORIG, "r") as z:
        for info in z.infolist():
            compress_map[info.filename.replace("\\", "/")] = info.compress_type

    def compress_type(rel: str) -> int:
        rel = rel.replace("\\", "/")
        if rel in compress_map:
            return compress_map[rel]
        if rel.endswith((".so", ".arsc")) or "META-INF" in rel:
            return zipfile.ZIP_STORED
        return zipfile.ZIP_DEFLATED

    for path in (OUT_UNSIGNED, OUT_ALIGNED, OUT_FINAL):
        if path.exists():
            path.unlink()

    count = 0
    with zipfile.ZipFile(OUT_UNSIGNED, "w") as zout:
        for dirpath, _, filenames in os.walk(EXTRACTED):
            if "META-INF" in Path(dirpath).parts:
                continue
            for fn in filenames:
                full = Path(dirpath) / fn
                rel = full.relative_to(EXTRACTED).as_posix()
                if rel.startswith("META-INF/"):
                    continue
                zout.write(full, rel, compress_type=compress_type(rel))
                count += 1

    print(f"Packed {count} files -> {OUT_UNSIGNED} ({OUT_UNSIGNED.stat().st_size} bytes)")


def align_and_sign() -> None:
    src = OUT_UNSIGNED
    zipalign = find_zipalign()
    if zipalign:
        subprocess.run([zipalign, "-f", "4", str(src), str(OUT_ALIGNED)], check=True)
        src = OUT_ALIGNED
        print(f"Aligned -> {OUT_ALIGNED}")
    else:
        shutil.copy2(src, OUT_ALIGNED)
        print("zipalign not found; using unaligned APK")

    shutil.copy2(src, OUT_FINAL)
    if not KEYSTORE.is_file():
        raise SystemExit(f"Missing debug keystore: {KEYSTORE}")

    subprocess.run(
        [
            "jarsigner",
            "-sigalg",
            "SHA256withRSA",
            "-digestalg",
            "SHA-256",
            "-keystore",
            str(KEYSTORE),
            "-storepass",
            "android",
            "-keypass",
            "android",
            str(OUT_FINAL),
            "androiddebugkey",
        ],
        check=True,
    )
    print(f"Signed -> {OUT_FINAL} ({OUT_FINAL.stat().st_size} bytes)")


def verify_apk_dll(apk_path: Path) -> None:
    with zipfile.ZipFile(apk_path, "r") as zin:
        if DLL_ENTRY not in zin.namelist():
            raise SystemExit(f"ABORT: {DLL_ENTRY} missing from {apk_path.name}")
        dll = zin.read(DLL_ENTRY)
    for off in SPENT_OFFSETS:
        chunk = dll[off : off + len(SPENT_PREFIX_BYTES)]
        if chunk != SPENT_PREFIX_BYTES:
            raise SystemExit(
                f"ABORT: {apk_path.name} has unpatched spent at offset {off}: {chunk.hex()}"
            )
        land = dll[off + SPENT_BOT_LANDING_OFF]
        if land not in (0x02, 0x03, 0x16, 0x6F):
            raise SystemExit(f"ABORT: spent bot landing byte 0x{land:02x} at {off + SPENT_BOT_LANDING_OFF}")
    canspent_head = dll[CANSPENT_FAT_OFFSET : CANSPENT_FAT_OFFSET + len(CANSPENT_FAT_PATCH_BYTES)]
    if canspent_head != CANSPENT_FAT_PATCH_BYTES:
        raise SystemExit(
            f"ABORT: {apk_path.name} bad canSpent fat prefix at {CANSPENT_FAT_OFFSET}: {canspent_head.hex()}"
        )
    if dll[CANSPENT_FAT_OFFSET + CANSPENT_FAT_LANDING_OFF] != 0x03:
        raise SystemExit("ABORT: canSpent fat AI landing not ldarg.1")
    if dll[CANSPENT_HUMAN_TRUE_OFF] != 0x17:
        raise SystemExit("ABORT: canSpent human ldc.i4.1 landing missing")
    if dll[159777 : 159777 + 2] != bytes.fromhex("0203"):
        raise SystemExit(f"ABORT: canSpent tiny modified: {dll[159777:159779].hex()}")
    chunk = dll[IS_NEXT_OFFSET : IS_NEXT_OFFSET + len(IS_NEXT_LEVEL)]
    if chunk != IS_NEXT_LEVEL:
        raise SystemExit(
            f"ABORT: {apk_path.name} has unpatched isNextLevel: {chunk.hex()}"
        )
    can_buy_hdr = dll[CAN_BUY_OFFSET - 1 : CAN_BUY_OFFSET]
    if can_buy_hdr != CAN_BUY_VANILLA_HEADER:
        raise SystemExit(
            f"ABORT: {apk_path.name} canBuy header at {CAN_BUY_OFFSET - 1}: {can_buy_hdr.hex()}"
        )
    can_buy = dll[CAN_BUY_OFFSET : CAN_BUY_OFFSET + len(CAN_BUY_VANILLA_HEAD)]
    if can_buy != CAN_BUY_VANILLA_HEAD:
        raise SystemExit(
            f"ABORT: {apk_path.name} canBuy not vanilla at {CAN_BUY_OFFSET}: {can_buy.hex()}"
        )
    sync = dll[
        INIT_PLAYER_RESOURCES_SYNC_OFF : INIT_PLAYER_RESOURCES_SYNC_OFF + len(INIT_PLAYER_RESOURCES_SYNC)
    ]
    if sync != INIT_PLAYER_RESOURCES_SYNC:
        raise SystemExit(
            f"ABORT: {apk_path.name} initPlayer sync at {INIT_PLAYER_RESOURCES_SYNC_OFF}: {sync.hex()}"
        )
    wait = dll[TUTORIAL_WAIT_OFFSET : TUTORIAL_WAIT_OFFSET + len(TUTORIAL_WAIT_VANILLA)]
    if wait != TUTORIAL_WAIT_VANILLA:
        raise SystemExit(
            f"ABORT: {apk_path.name} tutorial wait modified at {TUTORIAL_WAIT_OFFSET}: {wait.hex()}"
        )
    print(f"Verify OK: patched DLL present in {apk_path.name}")


def main():
    pack_unsigned()
    verify_apk_dll(OUT_UNSIGNED)
    align_and_sign()
    verify_apk_dll(OUT_FINAL)


if __name__ == "__main__":
    main()
