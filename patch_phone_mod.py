"""Canonical phone mod (vanilla embedded .bak base).

- PlayerInfo.Awake: resources.start() then set_wood(int.MaxValue) via relocated fat IL
- spent overload 2: PlayerInfo.resources prefix only (meta findik)
- Vanilla: initPlayer, spent1, canSpent, canBuy, ShopMain, isNextLevel, ComputerBot*, TutorialItem
"""
import hashlib
import os
import shutil
import struct
import subprocess
import zipfile
from datetime import datetime
from pathlib import Path

import dnfile

ROOT = Path(__file__).resolve().parent
FWW = ROOT
PHONE_APK = ROOT / "FirstWoodWar_2.4_phone.apk"
EXTRACTED = FWW / "apk_extracted"
DLL_REL = "assets/bin/Data/Managed/Assembly-UnityScript.dll"
BAK_REL = "assets/bin/Data/Managed/Assembly-UnityScript.dll.bak"
KEYSTORE = Path.home() / ".android" / "debug.keystore"
DEVICE = "3GKUN24517G01082"
BACKUP = ROOT / "archive" / f"FirstWoodWar_2.4_phone_pre_canonical_{datetime.now():%Y%m%d_%H%M%S}.apk"
WORK_UNSIGNED = FWW / "_phone_canonical_unsigned.apk"
WORK_ALIGNED = FWW / "_phone_canonical_aligned.apk"

SPENT2_CODE_OFF = 159268
SPENT2_PINFO_PREFIX = bytes.fromhex("027ecf0600043a052b080000002a00000000")
SPENT2_VANILLA_LANDING_OFF = 18

AWAKE_NEW_BODY_FO = 641
AWAKE_NEW_RVA = AWAKE_NEW_BODY_FO - 512 + 0x2000
AWAKE_RVA_FIELD_FO = 378980
AWAKE_IL = bytes.fromhex(
    "73f606000680cf0600047ecf0600046f06070006"
    "7ecf06000420ffffff7f6f0e0700062a"
)


def find_zipalign():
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


def method_il_slice(dll, pe, tn, mn):
    for trow in pe.net.mdtables.TypeDef:
        if str(trow.TypeName) != tn:
            continue
        for idx in trow.MethodList:
            if str(idx.row.Name) != mn or not idx.row.Rva:
                continue
            p = bounds_from_rva(pe, dll, idx.row.Rva)
            co, sz = p["code_off"], p["old_code_size"]
            return co, sz, dll[co : co + sz], p
    return None


def apply_playerinfo_awake(data: bytearray, bak: bytes) -> None:
    hdr = struct.pack("<HHI", 0x3003, 8, len(AWAKE_IL)) + AWAKE_IL
    end = AWAKE_NEW_BODY_FO + len(hdr)
    if bak[AWAKE_NEW_BODY_FO:end] != b"\x00" * (end - AWAKE_NEW_BODY_FO):
        raise SystemExit("ABORT Awake slack region not zero in .bak")
    data[AWAKE_NEW_BODY_FO:end] = hdr
    struct.pack_into("<I", data, AWAKE_RVA_FIELD_FO, AWAKE_NEW_RVA)
    print(f"Patched PlayerInfo.Awake -> RVA {AWAKE_NEW_RVA:#x} ({len(hdr)}b fat body)")


def apply_spent2_pinfo(data: bytearray, bak: bytes) -> None:
    co = SPENT2_CODE_OFF
    data[co : co + 109] = bak[co : co + 109]
    if data[co + SPENT2_VANILLA_LANDING_OFF] != 0x6F:
        raise SystemExit(f"ABORT spent2 landing 0x{data[co + SPENT2_VANILLA_LANDING_OFF]:02x}")
    data[co : co + len(SPENT2_PINFO_PREFIX)] = SPENT2_PINFO_PREFIX
    print(f"Patched spent2@{co}: PlayerInfo.resources skip ({len(SPENT2_PINFO_PREFIX)}b)")


def verify_patched_dll(dll: bytes, bak: bytes) -> int:
    pe = dnfile.dnPE(data=bak)
    pe_dll = dnfile.dnPE(data=dll)

    a = method_il_slice(dll, pe_dll, "PlayerInfo", "Awake")
    if a is None:
        raise SystemExit("ABORT Awake missing")
    if a[3]["kind"] != "fat" or a[0] != AWAKE_NEW_BODY_FO + 12:
        raise SystemExit(f"ABORT Awake not at relocated fat body (fo={a[0]})")
    expect = struct.pack("<HHI", 0x3003, 8, len(AWAKE_IL)) + AWAKE_IL
    if dll[AWAKE_NEW_BODY_FO : AWAKE_NEW_BODY_FO + len(expect)] != expect:
        raise SystemExit("ABORT Awake IL body")

    if dll[SPENT2_CODE_OFF : SPENT2_CODE_OFF + len(SPENT2_PINFO_PREFIX)] != SPENT2_PINFO_PREFIX:
        raise SystemExit("ABORT spent2 prefix")

    _, _, il1, _ = method_il_slice(dll, pe_dll, "PlayerResources", "spent")
    _, _, il1b, _ = method_il_slice(bak, pe, "PlayerResources", "spent")
    if il1 != il1b:
        raise SystemExit("ABORT spent1 modified")

    for tn, mn in [
        ("PlayerResources", "canSpent"),
        ("UpgradesPlatformUnit", "canBuy"),
        ("TutorialItem", "Update"),
        ("ShopMain", "buySpecialItem"),
        ("ShopMain", "buyBullet"),
        ("ComputerBotArmy", "buyUnit"),
        ("ComputerBotArmy", "canBuildUnit"),
        ("MenuPoints", "isNextLevel"),
        ("Players", "initPlayer"),
    ]:
        x = method_il_slice(dll, pe_dll, tn, mn)
        y = method_il_slice(bak, pe, tn, mn)
        if x is None or y is None:
            raise SystemExit(f"ABORT missing {tn}.{mn}")
        if x[2] != y[2]:
            raise SystemExit(f"ABORT {tn}.{mn} differs from vanilla")

    n_diff = sum(1 for a, b in zip(dll, bak) if a != b)
    print(f"Verify OK: Awake wood + spent2-only; initPlayer/bot/spent1 vanilla; {n_diff} byte(s) differ")
    return n_diff


def extract_apk(apk: Path, dest: Path) -> None:
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    with zipfile.ZipFile(apk, "r") as z:
        z.extractall(dest)


def pack_apk(base_apk: Path, extracted: Path, out_unsigned: Path) -> None:
    if out_unsigned.exists():
        out_unsigned.unlink()
    with zipfile.ZipFile(base_apk, "r") as zin:
        with zipfile.ZipFile(out_unsigned, "w") as zout:
            for item in zin.infolist():
                if item.filename.endswith("/"):
                    continue
                path = extracted / item.filename.replace("/", os.sep)
                pdata = path.read_bytes() if path.is_file() else zin.read(item.filename)
                zout.writestr(item, pdata, compress_type=item.compress_type)


def sign_apk(unsigned: Path, aligned: Path, final: Path) -> None:
    zipalign = find_zipalign()
    if not zipalign:
        raise SystemExit("zipalign not found")
    if aligned.exists():
        aligned.unlink()
    subprocess.run([zipalign, "-f", "-p", "4", str(unsigned), str(aligned)], check=True)
    if final.exists():
        final.unlink()
    apksigner = shutil.which("apksigner") or shutil.which("apksigner.bat")
    if apksigner:
        subprocess.run(
            [
                apksigner,
                "sign",
                "--ks",
                str(KEYSTORE),
                "--ks-key-alias",
                "androiddebugkey",
                "--ks-pass",
                "pass:android",
                "--key-pass",
                "pass:android",
                "--out",
                str(final),
                str(aligned),
            ],
            check=True,
        )
    else:
        shutil.copy2(aligned, final)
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
                str(final),
                "androiddebugkey",
            ],
            check=True,
        )
    print(f"Signed -> {final} ({final.stat().st_size} bytes)")


def main():
    if not PHONE_APK.is_file():
        raise SystemExit("Missing phone APK")

    BACKUP.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(PHONE_APK, BACKUP)
    print(f"Backup -> {BACKUP}")

    with zipfile.ZipFile(PHONE_APK) as z:
        if BAK_REL not in z.namelist():
            raise SystemExit("ABORT missing .bak in APK")
        bak_dll = z.read(BAK_REL)

    data = bytearray(bak_dll)
    apply_playerinfo_awake(data, bak_dll)
    apply_spent2_pinfo(data, bak_dll)
    patched_dll = bytes(data)
    n_diff = verify_patched_dll(patched_dll, bak_dll)

    extract_apk(BACKUP, EXTRACTED)
    dll_path = EXTRACTED / DLL_REL.replace("/", os.sep)
    bak_path = EXTRACTED / BAK_REL.replace("/", os.sep)
    dll_path.write_bytes(patched_dll)
    if not bak_path.is_file():
        bak_path.write_bytes(bak_dll)

    pack_apk(BACKUP, EXTRACTED, WORK_UNSIGNED)
    sign_apk(WORK_UNSIGNED, WORK_ALIGNED, PHONE_APK)

    sha = hashlib.sha256(PHONE_APK.read_bytes()).hexdigest().upper()
    print(f"SHA-256: {sha}")
    print(f"DLL diff bytes vs vanilla: {n_diff}")

    r = subprocess.run(["adb", "devices"], capture_output=True, text=True, timeout=15)
    print(r.stdout.strip())
    if "\tdevice" not in r.stdout:
        print("No adb device; skip install")
        return

    ins = subprocess.run(
        ["adb", "-s", DEVICE, "install", "-r", str(PHONE_APK)],
        capture_output=True,
        text=True,
        timeout=180,
    )
    print("adb install stdout:", ins.stdout.strip())
    print("adb install stderr:", ins.stderr.strip())
    print("adb install exit:", ins.returncode)
    if ins.returncode == 0:
        clr = subprocess.run(
            [
                "adb",
                "-s",
                DEVICE,
                "shell",
                "pm",
                "clear",
                "com.motion.firstwoodwar.strategy.castle.tower.defense",
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )
        print("pm clear:", clr.stdout.strip(), clr.stderr.strip())


if __name__ == "__main__":
    main()
