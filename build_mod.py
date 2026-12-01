#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — sürdürülebilir çift-DLL Mono.Cecil mod, bugfix & doğrulama pipeline'ı.

Akış:
  1. APK içindeki pure vanilla .bak DLL'leri (Assembly-UnityScript.dll.bak + Assembly-CSharp-firstpass.dll.bak)
     ve tüm Managed/*.dll Unity 4 referanslarını çıkar
  2. mod_src/mod_profile.json -> Mono.Cecil ModPatcher ile HER İKİ DLL'i yamala:
     - Assembly-UnityScript.dll (4-sütun oyuncu modu + oyun içi/menü kök bugfix'leri)
     - Assembly-CSharp-firstpass.dll (MEService offline/slot, PlayerPrefsExt, UnitsPull, RPC cache, event sızıntısı)
  3. 4 katmanlı otomatik doğrulama (HER İKİ DLL için):
     - Gate 1: Unity 4 Mono 2.0 AssemblyRef hijyeni (0 .NET 8 sızıntısı)
     - Gate 2: Her hedeflenen metodun pozitif değişim / ekleme / yeniden adlandırma kontrolü
     - Gate 3: Tüm dokunulmamış ~5.900+ metot + tüm ComputerBot* / ekonomi VANILLA_GUARD birebir eşitlik kontrolü
     - Gate 4: ilspycmd ile HER İKİ yamalı DLL'in tam geri-derleme doğrulaması (_build/verify_decompiled/)
  4. APK repack (iki .bak dosyası korunur) + zipalign (-c 4) + apksigner (verify) + isteğe bağlı adb install

Kullanım:
  python build_mod.py --dll-only            # yalnızca patched DLL'ler + tam 4-kapı statik/decompile doğrulama
  python build_mod.py --no-install          # imzalı + doğrulanmış APK üret, tablete kurma
  python build_mod.py                       # imzalı APK üret + adb install -r (veriyi korur)
  python build_mod.py --pm-clear            # imzalı APK üret + adb install -r + pm clear (OBB korunur)
"""
from __future__ import annotations

import argparse
import hashlib
import json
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

US_DLL_REL = "assets/bin/Data/Managed/Assembly-UnityScript.dll"
US_BAK_REL = "assets/bin/Data/Managed/Assembly-UnityScript.dll.bak"
FP_DLL_REL = "assets/bin/Data/Managed/Assembly-CSharp-firstpass.dll"
FP_BAK_REL = "assets/bin/Data/Managed/Assembly-CSharp-firstpass.dll.bak"
FWW_ENHANCED_REL = "assets/bin/Data/Managed/FwwEnhanced.dll"

EXTRACTED = FWW / "apk_extracted"
MOD_SRC = FWW / "mod_src"
PROFILE_JSON = MOD_SRC / "mod_profile.json"
FWW_ENHANCED_SRC = MOD_SRC / "FwwEnhanced"
PATCHES = MOD_SRC / "patches"
DECOMPILED = MOD_SRC / "decompiled"

VANILLA_US_DLL = MOD_SRC / "vanilla" / "Assembly-UnityScript.dll"
VANILLA_FP_DLL = MOD_SRC / "vanilla" / "Assembly-CSharp-firstpass.dll"
REFS_DIR = FWW / "_build" / "refs"
PATCHED_US_DLL = FWW / "_build" / "Assembly-UnityScript.dll"
PATCHED_FP_DLL = FWW / "_build" / "Assembly-CSharp-firstpass.dll"
FWW_ENHANCED_DLL = FWW / "_build" / "FwwEnhanced.dll"
VERIFY_DECOMPILED = FWW / "_build" / "verify_decompiled"

TOOLS = FWW / "tools"
DOTNET = TOOLS / "dotnet8sdk" / "dotnet.exe"
CSC_DLL = TOOLS / "dotnet8sdk" / "sdk" / "8.0.424" / "Roslyn" / "bincore" / "csc.dll"
ILSPYCMD = TOOLS / "ilspycmd_9.1.0.7988" / "tools" / "net8.0" / "any" / "ilspycmd.dll"
MOD_PATCHER_DLL = TOOLS / "ModPatcher" / "bin" / "Release" / "net8.0" / "ModPatcher.dll"
DOTNET_RUNTIME = TOOLS / "dotnet8" / "dotnet.exe"
KEYSTORE = Path.home() / ".android" / "debug.keystore"
DEVICE = "3GKUN24517G01082"
PACKAGE_NAME = "com.motion.firstwoodwar.strategy.castle.tower.defense"
BACKUP_DIR = ROOT / "archive"

# Critical Bot, economy, and purchase-state methods that MUST remain 100% vanilla.
VANILLA_GUARD_US: list[tuple[str, str, int]] = [
    ("Players", "initPlayer", 0),
    ("Players", "initBot", 0),
    ("Players", "setLevelInfo", 0),
    ("PlayerResources", "spent", 0),       # in-match wood/resource overload
    ("PlayerResources", "canSpent", 0),
    ("PlayerResources", "canSpent", 1),
    ("UnitDataBranchItem", "isBought", 0),
    ("UnitDataBranchItem", "isBought", 1),
    ("UnitDataBranchItem", "canUpgrade", 0),
    ("UnitDataBranchItem", "canUpgrade", 1),
    ("UnitDataBranchItem", "updateNextNodes", 0),
    ("UnitDataBranchItem", "getUpgradeItem", 0),
    ("UpgradesPlatformUnit", "canBuy", 0),
    ("UpgradesPlatformUnit", "BuyUnit", 0),
    ("UpgradesPlatformUnit", "BuyUnitDo", 0),
    ("ShopMain", "buySpecialItem", 0),
    ("ShopMain", "buyBullet", 0),
    ("Skills", "getValueLocal", 0),
    ("Trebuchet", "fire", 0),
    ("UnitMain", "capture", 0),
    ("ComputerBotMain", "OnLoad", 0),
    ("ComputerBot", "Init", 0),
    ("ComputerBotArmy", "Awake", 0),
    ("ComputerBotArmy", "GetDecisionPrior", 0),
    ("ComputerBotArmy", "getUnitObjectForUpgrade", 0),
    ("ComputerBotArmy", "buyUnit", 0),
    ("ComputerBotArmy", "getBuildCost", 0),
    ("ComputerBotArmy", "TempDecision", 0),
    ("ComputerBotFinance", "GetDecisionPrior", 0),
    ("ComputerBotTrebuchet", "DoDecision", 0),
    ("ComputerBotDecision", "canDo", 0),
]

FORBIDDEN_ASSEMBLY_REFS = {"System.Private.CoreLib", "System.Runtime", "netstandard"}
ALLOWED_ENHANCED_REFS = {
    "mscorlib",
    "System",
    "System.Core",
    "UnityEngine",
    "Assembly-CSharp-firstpass",
    "Assembly-UnityScript",
}


def ensure_dotnet() -> Path:
    if not DOTNET.is_file():
        raise SystemExit(f"Portable .NET SDK missing: {DOTNET}")
    return DOTNET


def build_mod_patcher() -> Path:
    ensure_dotnet()
    proj = TOOLS / "ModPatcher"
    subprocess.run(
        [str(DOTNET), "build", str(proj / "ModPatcher.csproj"), "-c", "Release"],
        check=True,
        cwd=str(proj),
    )
    if not MOD_PATCHER_DLL.is_file():
        raise SystemExit(f"ModPatcher build failed: {MOD_PATCHER_DLL}")
    return MOD_PATCHER_DLL


def run_mod_patcher_profile(
    patcher_dll: Path,
    profile_path: Path,
    target: str,
    refs_dir: Path,
    vanilla_path: Path,
    out_path: Path,
) -> None:
    host = DOTNET_RUNTIME if DOTNET_RUNTIME.is_file() else DOTNET
    cmd = [
        str(host),
        "exec",
        str(patcher_dll),
        "--profile",
        str(profile_path),
        "--target",
        target,
        "--refs",
        str(refs_dir),
        str(vanilla_path),
        str(out_path),
    ]
    subprocess.run(cmd, check=True)


def extract_vanilla_dlls() -> tuple[bytes, bytes]:
    if not PHONE_APK.is_file():
        raise SystemExit(f"Missing phone APK: {PHONE_APK}")
    REFS_DIR.mkdir(parents=True, exist_ok=True)
    stale_enh = REFS_DIR / "FwwEnhanced.dll"
    if stale_enh.is_file():
        stale_enh.unlink()
    with zipfile.ZipFile(PHONE_APK) as z:
        names = set(z.namelist())
        if US_BAK_REL not in names:
            raise SystemExit(f"ABORT: APK missing {US_BAK_REL}")
        if FP_BAK_REL not in names:
            raise SystemExit(f"ABORT: APK missing {FP_BAK_REL}")
        us_bak = z.read(US_BAK_REL)
        fp_bak = z.read(FP_BAK_REL)
        for name in names:
            if name.startswith("assets/bin/Data/Managed/") and name.endswith(".dll"):
                if name == FWW_ENHANCED_REL:
                    continue
                (REFS_DIR / Path(name).name).write_bytes(z.read(name))
        # Ensure refs/ always holds pure vanilla versions of both patched DLLs
        (REFS_DIR / "Assembly-UnityScript.dll").write_bytes(us_bak)
        (REFS_DIR / "Assembly-CSharp-firstpass.dll").write_bytes(fp_bak)

    VANILLA_US_DLL.parent.mkdir(parents=True, exist_ok=True)
    VANILLA_US_DLL.write_bytes(us_bak)
    VANILLA_FP_DLL.write_bytes(fp_bak)
    print(
        f"Vanilla DLLs extracted -> UnityScript ({len(us_bak)} B), "
        f"firstpass ({len(fp_bak)} B), {len(list(REFS_DIR.glob('*.dll')))} Unity 4 refs"
    )
    return us_bak, fp_bak


def compile_and_verify_fww_enhanced(profile: dict) -> bytes | None:
    if not profile.get("modules", {}).get("remasteredEnhanced"):
        return None
    ensure_dotnet()
    if not CSC_DLL.is_file():
        raise SystemExit(f"Roslyn csc.dll missing: {CSC_DLL}")
    cs_files = sorted(FWW_ENHANCED_SRC.glob("*.cs"))
    if not cs_files:
        raise SystemExit(f"No C# sources found in {FWW_ENHANCED_SRC}")

    FWW_ENHANCED_DLL.parent.mkdir(parents=True, exist_ok=True)
    tmp_dir = FWW / "_build" / "tmp_enh"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    tmp_dll = tmp_dir / "FwwEnhanced.dll"
    if tmp_dll.exists():
        tmp_dll.unlink()

    ref_names = [
        "mscorlib.dll",
        "System.dll",
        "System.Core.dll",
        "UnityEngine.dll",
        "Assembly-CSharp-firstpass.dll",
        "Assembly-UnityScript.dll",
    ]
    cmd = [
        str(DOTNET),
        "exec",
        str(CSC_DLL),
        "/nologo",
        "/nostdlib",
        "/noconfig",
        "/target:library",
        "/optimize+",
        "/langversion:7.3",
        f"/out:{tmp_dll}",
    ]
    for rname in ref_names:
        rpath = REFS_DIR / rname
        if not rpath.is_file():
            raise SystemExit(f"Missing Unity 4 reference DLL: {rpath}")
        cmd.append(f"/r:{rpath}")
    cmd.extend(str(p) for p in cs_files)

    subprocess.run(cmd, check=True)
    enhanced_bytes = tmp_dll.read_bytes()
    tmp_dll.replace(FWW_ENHANCED_DLL)
    (REFS_DIR / "FwwEnhanced.dll").write_bytes(enhanced_bytes)

    # Gate 1: Unity 4 Mono 2.0 hygiene on FwwEnhanced.dll
    pe = dnfile.dnPE(data=enhanced_bytes)
    asm_name = str(pe.net.mdtables.Assembly.rows[0].Name)
    if asm_name != "FwwEnhanced":
        raise SystemExit(f"ABORT [FwwEnhanced]: Unexpected internal assembly name: {asm_name!r}")
    raw_ver = pe.net.metadata.struct.Version
    rt_ver = (raw_ver.decode("ascii", "replace") if isinstance(raw_ver, (bytes, bytearray)) else str(raw_ver)).rstrip("\x00")
    if not rt_ver.startswith("v2.0."):
        raise SystemExit(f"ABORT [FwwEnhanced]: Unexpected CLR runtime version: {rt_ver!r}")
    refs = [(str(r.Name), f"{r.MajorVersion}.{r.MinorVersion}.{r.BuildNumber}.{r.RevisionNumber}") for r in pe.net.mdtables.AssemblyRef]
    ref_names_set = {n for n, _ in refs}
    leaked = ref_names_set & FORBIDDEN_ASSEMBLY_REFS
    if leaked:
        raise SystemExit(f"ABORT [FwwEnhanced]: Forbidden .NET refs leaked: {sorted(leaked)}")
    disallowed = ref_names_set - ALLOWED_ENHANCED_REFS
    if disallowed:
        raise SystemExit(f"ABORT [FwwEnhanced]: Unexpected AssemblyRef(s): {sorted(disallowed)}")
    mscorlib_vers = [v for n, v in refs if n == "mscorlib"]
    if mscorlib_vers != ["2.0.5.0"]:
        raise SystemExit(f"ABORT [FwwEnhanced]: Expected single mscorlib 2.0.5.0, got {mscorlib_vers}")

    print(
        f"\n--- Compiled & Verified FwwEnhanced.dll ({len(enhanced_bytes)} B, {len(cs_files)} files) ---\n"
        f"Gate 1 PASS (FwwEnhanced Unity 4 hygiene): runtime={rt_ver}, refs={refs}"
    )
    decompile_patched_for_verify(FWW_ENHANCED_DLL, "FwwEnhanced")
    return enhanced_bytes


def decompile_patched_for_verify(dll_path: Path, subdir: str) -> None:
    ensure_dotnet()
    if not ILSPYCMD.is_file():
        raise SystemExit(f"ilspycmd missing: {ILSPYCMD}")
    out_dir = VERIFY_DECOMPILED / subdir
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    subprocess.run(
        [str(DOTNET), "exec", str(ILSPYCMD), "-p", "-r", str(REFS_DIR), "-o", str(out_dir), str(dll_path)],
        check=True,
    )
    n = sum(1 for _ in out_dir.rglob("*.cs"))
    print(f"Gate 4 PASS ({subdir} ilspycmd decompile): {n} C# files -> {out_dir}")


def apply_all_patches() -> tuple[bytes, bytes]:
    if not PROFILE_JSON.is_file():
        raise SystemExit(f"Missing mod profile: {PROFILE_JSON}")
    patcher = build_mod_patcher()
    PATCHED_US_DLL.parent.mkdir(parents=True, exist_ok=True)

    # Patch firstpass FIRST, then copy patched firstpass? No — keep Unity 4 vanilla refs in REFS_DIR
    # because neither DLL introduces any new cross-assembly member referenced by the other.
    fp_tmp = PATCHED_FP_DLL.with_suffix(".tmp.dll")
    run_mod_patcher_profile(patcher, PROFILE_JSON, "firstpass", REFS_DIR, VANILLA_FP_DLL, fp_tmp)
    fp_patched = fp_tmp.read_bytes()
    fp_tmp.replace(PATCHED_FP_DLL)
    print(f"Patched firstpass DLL -> {PATCHED_FP_DLL} ({len(fp_patched)} bytes)")

    us_tmp = PATCHED_US_DLL.with_suffix(".tmp.dll")
    run_mod_patcher_profile(patcher, PROFILE_JSON, "unityscript", REFS_DIR, VANILLA_US_DLL, us_tmp)
    us_patched = us_tmp.read_bytes()
    us_tmp.replace(PATCHED_US_DLL)
    print(f"Patched UnityScript DLL -> {PATCHED_US_DLL} ({len(us_patched)} bytes)")
    return us_patched, fp_patched


def _full_type_names(pe) -> dict[int, str]:
    """Build collision-free full type names (Namespace.Outer/Inner) keyed by 1-based TypeDef RID."""
    typedefs = pe.net.mdtables.TypeDef
    enclosing_by_nested: dict[int, int] = {}
    nested_tbl = getattr(pe.net.mdtables, "NestedClass", None)
    if nested_tbl is not None:
        for row in nested_tbl:
            n_rid = row.NestedClass.row_index
            e_rid = row.EnclosingClass.row_index
            enclosing_by_nested[n_rid] = e_rid

    cache: dict[int, str] = {}

    def resolve(rid: int) -> str:
        if rid in cache:
            return cache[rid]
        trow = typedefs.rows[rid - 1]
        tname = str(trow.TypeName)
        tns = str(trow.TypeNamespace)
        if rid in enclosing_by_nested:
            full = f"{resolve(enclosing_by_nested[rid])}/{tname}"
        elif tns:
            full = f"{tns}.{tname}"
        else:
            full = tname
        cache[rid] = full
        return full

    for idx in range(1, len(typedefs.rows) + 1):
        resolve(idx)
    return cache


def all_method_ils(data: bytes, pe) -> dict[tuple[str, str, int], bytes]:
    full_names = _full_type_names(pe)
    result: dict[tuple[str, str, int], bytes] = {}
    for rid, trow in enumerate(pe.net.mdtables.TypeDef.rows, start=1):
        tname = full_names[rid]
        counts: dict[str, int] = {}
        for idx in trow.MethodList:
            mname = str(idx.row.Name)
            if not idx.row.Rva:
                continue
            ov = counts.get(mname, 0)
            counts[mname] = ov + 1
            base = pe.get_offset_from_rva(idx.row.Rva)
            fmt = data[base] & 3
            if fmt == 2:
                co, sz = base + 1, data[base] >> 2
            else:
                co, sz = base + 12, struct.unpack_from("<I", data, base + 4)[0]
            result[(tname, mname, ov)] = data[co : co + sz]
    return result


def normalize_il(il: bytes) -> bytes:
    """Strip 4-byte metadata token operands for structural IL comparison after Cecil rewrite."""
    out = bytearray()
    i = 0
    token_ops = {
        0x27, 0x28, 0x29, 0x6F, 0x70, 0x71, 0x72, 0x73, 0x74, 0x75, 0x79,
        0x7B, 0x7C, 0x7D, 0x7E, 0x7F, 0x80, 0x81, 0x8C, 0x8D, 0x8F,
        0xA3, 0xA4, 0xA5, 0xC2, 0xC6, 0xD0,
    }
    i32_ops = {0x20, 0x22, 0x38, 0x39, 0x3A, 0x3B, 0x3C, 0x3D, 0x3E, 0x3F, 0x40, 0x41, 0x42, 0x43, 0x44, 0xDD}
    i64_ops = {0x21, 0x23}
    i8_ops = {0x0E, 0x0F, 0x10, 0x11, 0x12, 0x13, 0x1F, 0x2B, 0x2C, 0x2D, 0x2E, 0x2F, 0x30, 0x31, 0x32, 0x33, 0x34, 0x35, 0x36, 0x37, 0xDE}
    while i < len(il):
        b = il[i]
        out.append(b)
        if b in token_ops and i + 4 < len(il):
            out.extend(b"\xAA" * 4)
            i += 5
        elif b in i32_ops and i + 4 < len(il):
            out.extend(il[i + 1 : i + 5])
            i += 5
        elif b in i64_ops and i + 8 < len(il):
            out.extend(il[i + 1 : i + 9])
            i += 9
        elif b in i8_ops and i + 1 < len(il):
            out.append(il[i + 1])
            i += 2
        elif b == 0x45 and i + 4 < len(il):
            n_targets = struct.unpack_from("<I", il, i + 1)[0]
            span = 5 + n_targets * 4
            out.extend(il[i + 1 : i + span])
            i += span
        elif b == 0xFE and i + 1 < len(il):
            b2 = il[i + 1]
            out.append(b2)
            if b2 in (0x06, 0x07, 0x15, 0x16) and i + 5 < len(il):
                out.extend(b"\xAA" * 4)
                i += 6
            elif b2 in (0x09, 0x0A, 0x0B, 0x0C, 0x0D, 0x0E) and i + 3 < len(il):
                out.extend(il[i + 2 : i + 4])
                i += 4
            else:
                i += 2
        else:
            i += 1
    return bytes(out)


def expected_unityscript_changes(profile: dict) -> tuple[set[tuple[str, str, int]], set[tuple[str, str, int]]]:
    mods = profile.get("modules", {})
    fixes = profile.get("bugFixes", {})
    expected: set[tuple[str, str, int]] = set()
    added: set[tuple[str, str, int]] = set()

    if mods.get("unlimitedNuts"):
        expected.update([
            ("PlayerInfo", "setupResources", 0),
            ("MainLoader", "updateUserResources", 0),
            ("PlayerResources", "spent", 1),
        ])
    if mods.get("unlockAllGatesNoLevel"):
        expected.update([
            ("UnitDataBranchItem", "isEnabledNode", 1),
            ("UnitDataBranchItem", "getUpgradeCost", 0),
            ("UnitDataBranchItem", "canUpgrade", 2),
            ("BuildingMain", "OnLateLoad", 0),
            ("BuildingMain", "checkEnabled", 0),
            ("BuildingMain", "checkTowerEnabled", 0),
            ("BuildingMain", "checkUpgrades", 0),
            ("BuildingMain", "upgradeUnitDo", 1),
            ("PlayerMain/$showTurretUpgradeWindow$1663/$", "MoveNext", 0),
            ("PlayerMain", "turretUpgradeWindowUpdate", 0),
            ("UpgradesMain", "OnEnable", 0),
            ("UpgradesMain", "OnDisable", 0),
            ("UpgradesSpecialItem", "updateInfo", 0),
        ])
        added.update([
            ("UnitDataBranchItem", "hasBoughtDescendant", 0),
            ("UnitDataBranchItem", "collectBoughtFrontier", 0),
            ("UnitDataBranchItem", "updateBoughtNextNodes", 0),
        ])
    if mods.get("unlockLevelsUpToMax"):
        expected.add(("MenuPoints", "isNextLevel", 0))
    if mods.get("menuUiAndSaveSafety"):
        expected.update([
            ("UIHideObjectsByPrefs", "OnPrefsUpdate", 0),
            ("UIShowObjectsByPrefs", "OnPrefsUpdate", 0),
            ("UIInnerDrag", "OnDragBegin", 0),
            ("UIInnerDrag", "OnDragMove", 0),
            ("UIInnerDrag", "OnDragEnd", 0),
            ("MainLoader", "continueLoadingAfterRegister", 0),
            ("MainLoader", "setLoadPrefs", 0),
        ])
    if mods.get("calmLevelCappedBot"):
        expected.update([
            ("ComputerBotArmy", "getEnemyOpenedItemsK", 0),
            ("ComputerBotArmy", "getUnitObjectForBuild", 0),
            ("ComputerBotArmy", "canBuildUnit", 0),
            ("ComputerBotArmy", "checkUnitRestrictions", 0),
            ("ComputerBotArmy", "canUpgradeTo", 1),
            ("ComputerBotArmy", "canBuild", 1),
            ("ComputerBotMain", "UpdateHalf", 0),
            ("ComputerBotSpecial", "DoDecision", 0),
            ("Players", "addBonus", 0),
            ("UnitMain", "destroyRPC", 0),
        ])
        added.update([
            ("ComputerBotArmy", "allowUnitByLevel", 0),
            ("ComputerBotArmy", "allowTowerByLevel", 0),
        ])
    if mods.get("eclipseVisualFixes"):
        expected.update([
            ("Players", "getColor", 0),
            ("FxGateA_Add", "LateUpdate", 0),
            ("LinkerVillageCatch", "OnEnable", 0),
            ("LinkerVillageCatch", "setColor", 0),
            ("UnitMain", "setupMaterial", 1),
            ("UpgradesPlatformUnit", "createUnit", 0),
            ("ItemWindow", "updateLight", 0),
            ("GateButton", "lockBuild", 0),
            ("LinkerCastleIcon", "setText", 0),
            ("Window", "lockProcedure", 0),
            ("Window", "show", 4),
            ("Window", "hide", 0),
            ("Window/$_doContentTween$1422/$", "MoveNext", 0),
            ("ItemWindow/$show$1541/$", "MoveNext", 0),
            ("UnitButton", "showUpgrades", 0),
            ("NeutralBotTrigger", "OnTrigger", 0),
            ("NeutralBotRadius", "OnCondition", 0),
            # Faz 4 Castles, Gates, Ash Vortex, Villages, Trebuchet, Spells, Auras & Special VFX
            ("BuildingMain", "startTurret", 0),
            ("BuildingMain", "initBuilding", 0),
            ("BuildingMain", "updateLifes", 0),
            ("BuildingMain", "updateParticlesFire", 0),
            ("BuildingMain", "unitInside", 0),
            ("BuildingMain", "destroyRPC", 0),
            ("TurretGate", "setVectors", 0),
            ("TurretGate", "start", 0),
            ("TurretGate", "open", 0),
            ("TurretGate", "close", 0),
            ("BuildingPlace", "onDestroy", 0),
            ("VillageMain", "OnLateLoad", 0),
            ("VillageMain", "setCatchedRPC", 0),
            ("Trebuchet", "reload", 0),
            ("Trebuchet", "hit", 0),
            ("SpecialEffect", "Play", 0),
            ("UnitAura", "init", 0),
            ("UnitAura", "Update", 0),
            ("UnitSpecial", "showSpecial", 0),
            # Faz 5 Campaign World Map Node States
            ("MenuPoints", "setPointDisabled", 0),
            ("MenuPoints", "showPointNew", 0),
        ])
        added.update([
            ("Players", "getEclipseColor", 0),
            ("Players", "getEclipseUnitMaterialPath", 0),
            ("FxGateA_Add", "resolveOwnerPlayerId", 0),
            ("LinkerVillageCatchColors", "buildRamp", 0),
            ("LinkerVillageCatchColors", "createForPlayer", 0),
            ("LinkerVillageCatch", "ensureEclipsePalette", 0),
            ("LinkerVillageCatch", "updateEclipseStumpRings", 0),
            ("MaterialChanger", "changeUnit", 1),
            ("MaterialChanger", "changeUnitByPath", 0),
            ("ItemWindow", "getStaggerDelay", 0),
            ("UnitButton", "applyUpgradeStagger", 0),
            ("NeutralBot", "spawnSilverAshRuneWarning", 0),
            ("NeutralBotAnimationKill", "OnAnimationTelegraph", 0),
            # Faz 4 helper methods
            ("BuildingMain", "applyTowerMaterialToObject", 0),
            ("BuildingMain", "applyEclipseTowerMaterial", 0),
            ("BuildingMain", "updateEclipseCastleState", 0),
            ("BuildingMain", "playEclipseCastleCollapse", 0),
            ("TurretGate", "updateEclipseGateSeal", 0),
            ("BuildingPlace", "spawnEclipseAshVortex", 0),
            ("BuildingPlace", "Update", 0),
            ("VillageMain", "updateEclipseSawmillState", 0),
            ("VillageMain", "playEclipseCapturePulse", 0),
            ("Trebuchet", "spawnEclipseChargeHalo", 0),
            ("Trebuchet", "spawnEclipseReleaseFlash", 0),
            ("SpecialEffect", "spawnEclipseCrownSeal", 0),
        ])
    if mods.get("remasteredEnhanced"):
        expected.update([
            ("MainLoader", "Start", 0),
            ("App", "Awake", 0),
            ("App", "toggleSpeed", 0),
            ("UnitMain", "OnHit", 0),
            ("Players", "castSpecialMagicRPC", 0),
        ])

    if fixes.get("combatUnitsAndAuras"):
        expected.update([
            ("SpecialItemConfig", "getUnit", 0),
            ("UnitMain", "reset", 0),
            ("UnitMain", "getDamage", 0),
            ("UnitMain", "getSpeed", 0),
            ("UnitMain", "onCreate", 0),
            ("UnitMain", "hit", 0),
            ("UnitMain", "healingRadius", 0),
            ("UnitMain", "destroyRPC", 0),
            ("UnitAura", "Update", 0),
            ("UnitInstance", "onCreate", 0),
            ("UnitInstance", "updateAura", 0),
            ("UnitInstance", "Update", 0),
            ("Trebuchet", "onInitUser", 0),
            ("Trebuchet", "onRegisterUser", 0),
            ("Trebuchet", "OnHit", 0),
            ("PlayerMain", "init", 0),
            ("PlayerMain/$_chooseTurret$1617/$", "MoveNext", 0),
            ("PlayerMain/$_hideTurretWindow$1637/$", "MoveNext", 0),
            ("PlayerMain/$upgradeTower$1653/$", "MoveNext", 0),
            ("PlayerMain", "buildTurretRPC", 0),
            ("PlayerMain", "villageBuildWindowUpdate", 0),
            ("PlayerMain", "turretUpgradeWindowUpdate", 0),
            ("Bullet", "Reset", 0),
            ("Bullet", "hitObject", 0),
            ("VillageMain", "upgradeVillageRPC", 0),
            ("GlobalEvents", "OnUnitDie", 0),
            ("UnitDataBranchItem", "addUnit", 0),
            ("UnitDataBranchItem", "deleteUnit", 0),
            ("UnitDataBranchItem", "getUnitCount", 0),
        ])

    if fixes.get("menuUpgradesAndUi"):
        expected.update([
            ("LocalizationChange/$ChooseLanguage$2094/$", "MoveNext", 0),
            ("InGameSubmenu", "show", 0),
            ("InGameSubmenu", "hide", 0),
            ("InGameSubmenu", "Update", 0),
            ("Server/$checkConfig$1814/$", "MoveNext", 0),
            ("Server", "checkOffers", 0),
            ("Server", "checkBullets", 0),
            ("Server", "checkSales", 0),
            ("Server", "checkTime", 0),
            ("MainLoader/$loadMenu$2223/$", "MoveNext", 0),
            ("MainLoader", "OnServiceInited", 0),
            ("MainLoader", "onSlotCreated", 0),
            ("MainLoader", "onGameCenterAuth", 0),
            ("ShopMain", "OnEnabled", 0),
            ("ShopMain", "buyItem", 1),
            ("UpgradesSpecial", "OnHide", 0),
            ("UpgradesSpecial", "buySpecialItem", 0),
            ("UpgradesSpecial", "onRegisterUser", 0),
            ("UpgradesPlatformUnit", "BuyUnitDo", 1),
            ("UpgradesPlatformUnit/$OnShow$2069/$", "MoveNext", 0),
            ("UpgradesMain", "branchSelectNext", 0),
            ("UpgradesMain", "branchSelectPrev", 0),
            ("MenuPoints", "centerToMap", 0),
            ("MenuPoints", "showPointNew", 0),
            ("ResolutionsExt", "GetHeight", 0),
            ("SetQualitySave/$setValueQuality$1861/$", "MoveNext", 0),
            ("SetQualitySave", "updateRecommended", 0),
            ("SetQualitySave", "load", 0),
        ])
        added.add(("SkillItem", "OnDisable", 0))

    return expected, added


def expected_firstpass_changes(profile: dict) -> tuple[set[tuple[str, str, int]], dict[tuple[str, str, int], tuple[str, str, int]]]:
    fixes = profile.get("bugFixes", {})
    expected: set[tuple[str, str, int]] = set()
    renamed: dict[tuple[str, str, int], tuple[str, str, int]] = {}

    if fixes.get("offlineServicesAndSlots"):
        expected.update([
            ("MEService.Instance", "pingInternet", 0),
            ("MEService.Instance/<_registerUser>c__Iterator2", "MoveNext", 0),
            ("MEService.Service", "Init", 0),
            ("MEService.Service", "AddLogEvent", 0),
            ("MEService.Misc", "CheckAnswer", 0),
            ("MEService.User/Slots", "addSlotRaw", 0),
            ("MEService.User/Slots", "getSlots", 0),
        ])

    if fixes.get("playerPrefsAndPooling"):
        expected.update([
            ("PlayerPrefsExt", "DeleteAll", 0),
            ("PlayerPrefsExt", "SetInt", 1),
            ("PlayerPrefsExt", "SetString", 1),
            ("PlayerPrefsExt", "SetFloat", 1),
            ("PlayerPrefsExt", "SetString", 2),
            ("PlayerPrefsExt", "SetFloat", 2),
            ("UnitsPull/UnitsPullItem", "SetItem", 0),
            ("UnitsPullDestroyTimed", "destroy", 0),
            ("NetworkSolutionMain/<RPCDowncastCall>c__AnonStorey1F", "<>m__1C", 0),
            ("GlobalEventsExt", "remove_OnUnitBuild", 0),
            ("GlobalEventsExt", "remove_OnUnitDie", 0),
        ])
        renamed[("UnitsPullDestroyTimed", "Start", 0)] = ("UnitsPullDestroyTimed", "OnEnable", 0)

    if profile.get("modules", {}).get("eclipseVisualFixes"):
        expected.update([
            ("UIButtonColor", ".ctor", 0),
            ("UIButtonScale", ".ctor", 0),
            ("SpringPanel", ".ctor", 0),
            ("SpringPosition", ".ctor", 0),
            ("UIDraggablePanel", ".ctor", 0),
            ("UITweener", ".ctor", 0),
            ("UITweener", "Sample", 0),
        ])

    return expected, renamed


def verify_assembly(
    label: str,
    patched: bytes,
    vanilla: bytes,
    patched_path: Path,
    expected_modified: set[tuple[str, str, int]],
    expected_added: set[tuple[str, str, int]],
    expected_renamed: dict[tuple[str, str, int], tuple[str, str, int]],
    vanilla_guards: list[tuple[str, str, int]],
    allowed_added_refs: set[str] | None = None,
) -> None:
    print(f"\n--- Verifying {label} ---")
    pe_v = dnfile.dnPE(data=vanilla)
    pe_p = dnfile.dnPE(data=patched)

    # Gate 1: Unity 4 AssemblyRef hygiene
    refs_v = {str(r.Name) for r in pe_v.net.mdtables.AssemblyRef}
    refs_p = {str(r.Name) for r in pe_p.net.mdtables.AssemblyRef}
    leaked = refs_p & FORBIDDEN_ASSEMBLY_REFS
    if leaked:
        raise SystemExit(f"ABORT [{label}]: Forbidden .NET assembly refs leaked: {sorted(leaked)}")
    added_refs = refs_p - refs_v
    unexpected_refs = added_refs - (allowed_added_refs or set())
    if unexpected_refs:
        raise SystemExit(f"ABORT [{label}]: Unexpected new AssemblyRef(s) added: {sorted(unexpected_refs)}")
    bad_mscorlib = [
        f"{r.MajorVersion}.{r.MinorVersion}.{r.BuildNumber}.{r.RevisionNumber}"
        for r in pe_p.net.mdtables.AssemblyRef
        if str(r.Name) == "mscorlib" and r.MajorVersion != 2
    ]
    if bad_mscorlib:
        raise SystemExit(f"ABORT [{label}]: Non-Mono-2.0 mscorlib version(s) detected: {bad_mscorlib}")
    extra_note = f" (+{sorted(added_refs)})" if added_refs else " identical to vanilla"
    print(f"Gate 1 PASS ({label} AssemblyRef hygiene): {len(refs_p)} Unity 4 refs{extra_note}")

    all_v = all_method_ils(vanilla, pe_v)
    all_p = all_method_ils(patched, pe_p)

    # Check exact method-set accounting (allowing explicit added & renamed methods)
    expected_v_keys = set(all_v.keys())
    mapped_v_keys = (expected_v_keys - set(expected_renamed.keys())) | set(expected_renamed.values()) | expected_added
    if mapped_v_keys != set(all_p.keys()):
        missing = sorted(mapped_v_keys - set(all_p.keys()))[:10]
        extra = sorted(set(all_p.keys()) - mapped_v_keys)[:10]
        raise SystemExit(f"ABORT [{label}]: method set mismatch! missing={missing} extra={extra}")

    # Gate 2: Positive diff for every expected modified method + verify renames & additions
    for key in sorted(expected_modified):
        if key not in all_v or key not in all_p:
            raise SystemExit(f"ABORT [{label}]: expected patched method missing: {key}")
        if normalize_il(all_p[key]) == normalize_il(all_v[key]):
            raise SystemExit(f"ABORT [{label}]: expected patched method UNCHANGED: {key}")
    for old_k, new_k in expected_renamed.items():
        if old_k not in all_v or new_k not in all_p:
            raise SystemExit(f"ABORT [{label}]: expected renamed method invalid: {old_k} -> {new_k}")
    for add_k in expected_added:
        if add_k not in all_p:
            raise SystemExit(f"ABORT [{label}]: expected added method missing: {add_k}")
    print(
        f"Gate 2 PASS ({label} Positive diff): {len(expected_modified)} modified, "
        f"{len(expected_added)} added, {len(expected_renamed)} renamed"
    )

    # Gate 3: Exhaustive zero-leak isolation across ALL untouched methods + VANILLA_GUARD
    unexpected_diffs = []
    for key, il_v in all_v.items():
        if key in expected_modified or key in expected_renamed:
            continue
        il_p = all_p[key]
        if normalize_il(il_p) != normalize_il(il_v):
            unexpected_diffs.append((key, len(il_v), len(il_p)))

    if unexpected_diffs:
        for k, lv, lp in unexpected_diffs[:20]:
            print(f"  UNEXPECTED DIFF [{label}]: {k} (vanilla={lv}B, patched={lp}B)")
        raise SystemExit(f"ABORT [{label}]: {len(unexpected_diffs)} unexpected method(s) differ from vanilla!")

    for key in vanilla_guards:
        if key not in all_p:
            raise SystemExit(f"ABORT [{label}]: missing VANILLA_GUARD method {key}")
        if key in expected_modified:
            raise SystemExit(f"ABORT [{label}]: VANILLA_GUARD method was modified: {key}")
    untouched_count = len(all_v) - len(expected_modified) - len(expected_renamed)
    print(
        f"Gate 3 PASS ({label} Zero-leak isolation): {untouched_count} untouched methods + "
        f"{len(vanilla_guards)} Bot/Economy guards 100% structurally identical to vanilla"
    )

    # Gate 4: Decompile patched DLL with ilspycmd
    decompile_patched_for_verify(patched_path, label)


def verify_all(us_patched: bytes, us_vanilla: bytes, fp_patched: bytes, fp_vanilla: bytes) -> None:
    profile = json.loads(PROFILE_JSON.read_text(encoding="utf-8"))
    us_exp, us_add = expected_unityscript_changes(profile)
    fp_exp, fp_ren = expected_firstpass_changes(profile)

    verify_assembly(
        "Assembly-CSharp-firstpass",
        fp_patched,
        fp_vanilla,
        PATCHED_FP_DLL,
        fp_exp,
        set(),
        fp_ren,
        [],
    )
    verify_assembly(
        "Assembly-UnityScript",
        us_patched,
        us_vanilla,
        PATCHED_US_DLL,
        us_exp,
        us_add,
        {},
        VANILLA_GUARD_US,
        allowed_added_refs={"FwwEnhanced"} if profile.get("modules", {}).get("remasteredEnhanced") else None,
    )


def _sdk_roots() -> list[Path]:
    roots: list[Path] = []
    for env_key in ("ANDROID_HOME", "ANDROID_SDK_ROOT"):
        val = os.environ.get(env_key)
        if val:
            roots.append(Path(val))
    default_win = Path.home() / "AppData" / "Local" / "Android" / "Sdk"
    if default_win.is_dir():
        roots.append(default_win)
    return roots


def find_sdk_tool(names: tuple[str, ...], subdir: str) -> str | None:
    for name in names:
        found = shutil.which(name)
        if found:
            return found
    for sdk in _sdk_roots():
        base = sdk / subdir
        if not base.is_dir():
            continue
        if subdir == "build-tools":
            for ver in sorted(base.iterdir(), reverse=True):
                for name in names:
                    candidate = ver / name
                    if candidate.is_file():
                        return str(candidate)
        else:
            for name in names:
                candidate = base / name
                if candidate.is_file():
                    return str(candidate)
    return None


def find_zipalign() -> str:
    found = find_sdk_tool(("zipalign.exe", "zipalign"), "build-tools")
    if found:
        return found
    raise SystemExit("zipalign not found")


def find_apksigner() -> str | None:
    return find_sdk_tool(("apksigner.bat", "apksigner"), "build-tools")


def find_adb() -> str:
    return find_sdk_tool(("adb.exe", "adb"), "platform-tools") or "adb"


def extract_apk(apk: Path, dest: Path) -> None:
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    with zipfile.ZipFile(apk, "r") as z:
        z.extractall(dest)


def pack_apk(
    base_apk: Path,
    extracted: Path,
    out_unsigned: Path,
    extra_files: list[str] | None = None,
    skip_files: set[str] | None = None,
) -> None:
    if out_unsigned.exists():
        out_unsigned.unlink()
    skips = skip_files or set()
    written: set[str] = set()
    with zipfile.ZipFile(base_apk, "r") as zin:
        with zipfile.ZipFile(out_unsigned, "w") as zout:
            for item in zin.infolist():
                if item.filename.endswith("/") or item.filename.startswith("META-INF/"):
                    continue
                if item.filename in skips:
                    continue
                path = extracted / item.filename.replace("/", os.sep)
                payload = path.read_bytes() if path.is_file() else zin.read(item.filename)
                zout.writestr(item, payload, compress_type=item.compress_type)
                written.add(item.filename)
            for rel in extra_files or []:
                if rel in written:
                    continue
                path = extracted / rel.replace("/", os.sep)
                if not path.is_file():
                    raise SystemExit(f"ABORT: Missing extra APK file: {path}")
                zout.writestr(rel, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
                written.add(rel)


def java_env() -> dict[str, str]:
    env = os.environ.copy()
    jh = env.get("JAVA_HOME", "")
    if jh and (Path(jh) / "bin" / "java.exe").is_file():
        return env
    candidates: list[Path] = []
    for base in (
        Path(r"C:\Program Files\Microsoft"),
        Path(r"C:\Program Files\Java"),
        Path(r"C:\Program Files\Android\Android Studio"),
        Path(r"C:\Program Files\Eclipse Adoptium"),
    ):
        if not base.is_dir():
            continue
        for child in sorted(base.iterdir(), reverse=True):
            if (child / "bin" / "java.exe").is_file():
                candidates.append(child)
    if candidates:
        env["JAVA_HOME"] = str(candidates[0])
        env["PATH"] = str(candidates[0] / "bin") + os.pathsep + env.get("PATH", "")
    else:
        env.pop("JAVA_HOME", None)
    return env


def sign_apk(unsigned: Path, aligned: Path, final: Path) -> None:
    zipalign = find_zipalign()
    if aligned.exists():
        aligned.unlink()
    subprocess.run([zipalign, "-f", "-p", "4", str(unsigned), str(aligned)], check=True)
    subprocess.run([zipalign, "-c", "4", str(aligned)], check=True)
    tmp_signed = final.with_suffix(".signed.tmp.apk")
    if tmp_signed.exists():
        tmp_signed.unlink()
    env = java_env()
    apksigner = find_apksigner()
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
                str(tmp_signed),
                str(aligned),
            ],
            check=True,
            env=env,
        )
        subprocess.run([apksigner, "verify", "--verbose", str(tmp_signed)], check=True, env=env)
    else:
        shutil.copy2(aligned, tmp_signed)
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
                str(tmp_signed),
                "androiddebugkey",
            ],
            check=True,
            env=env,
        )
    tmp_signed.replace(final)
    print(f"Signed & Verified -> {final} ({final.stat().st_size} bytes)")


def install_on_device(apk: Path, do_clear: bool) -> int:
    adb = find_adb()
    r = subprocess.run([adb, "devices"], capture_output=True, text=True, timeout=15)
    print(r.stdout.strip())
    if "\tdevice" not in r.stdout:
        print("No adb device; skip install")
        return 1
    ins = subprocess.run(
        [adb, "-s", DEVICE, "install", "-r", str(apk)],
        capture_output=True,
        text=True,
        timeout=180,
    )
    print("adb install:", ins.stdout.strip(), ins.stderr.strip(), "exit=", ins.returncode)
    if ins.returncode != 0:
        return ins.returncode
    if do_clear:
        clr = subprocess.run(
            [adb, "-s", DEVICE, "shell", "pm", "clear", PACKAGE_NAME],
            capture_output=True,
            text=True,
            timeout=60,
        )
        print("pm clear:", clr.stdout.strip(), clr.stderr.strip())
    return 0


def repack_and_sign(
    us_patched: bytes,
    fp_patched: bytes,
    enhanced_bytes: bytes | None,
    backup_apk: Path,
) -> Path:
    extract_apk(backup_apk, EXTRACTED)
    (EXTRACTED / US_DLL_REL.replace("/", os.sep)).write_bytes(us_patched)
    (EXTRACTED / FP_DLL_REL.replace("/", os.sep)).write_bytes(fp_patched)
    extra_files: list[str] = []
    skip_files: set[str] = set()
    enh_path = EXTRACTED / FWW_ENHANCED_REL.replace("/", os.sep)
    if enhanced_bytes is not None:
        enh_path.write_bytes(enhanced_bytes)
        extra_files.append(FWW_ENHANCED_REL)
    else:
        if enh_path.is_file():
            enh_path.unlink()
        skip_files.add(FWW_ENHANCED_REL)
    # Preserve both pure vanilla .bak DLLs untouched
    us_bak_path = EXTRACTED / US_BAK_REL.replace("/", os.sep)
    fp_bak_path = EXTRACTED / FP_BAK_REL.replace("/", os.sep)
    if not us_bak_path.is_file():
        us_bak_path.write_bytes(VANILLA_US_DLL.read_bytes())
    if not fp_bak_path.is_file():
        fp_bak_path.write_bytes(VANILLA_FP_DLL.read_bytes())

    work_unsigned = FWW / "_build" / "phone_mod_unsigned.apk"
    work_aligned = FWW / "_build" / "phone_mod_aligned.apk"
    pack_apk(backup_apk, EXTRACTED, work_unsigned, extra_files=extra_files, skip_files=skip_files)
    sign_apk(work_unsigned, work_aligned, PHONE_APK)
    shutil.copy2(PHONE_APK, FWW / "tablet_base.apk")
    sha = hashlib.sha256(PHONE_APK.read_bytes()).hexdigest().upper()
    print(f"SHA-256: {sha}")
    return PHONE_APK


def main() -> None:
    parser = argparse.ArgumentParser(description="First Wood War dual-DLL mod + bugfix build pipeline")
    parser.add_argument("--dll-only", action="store_true", help="Only build & 4-gate verify both patched DLLs")
    parser.add_argument("--no-install", action="store_true", help="Build, sign, and verify APK without adb install")
    parser.add_argument("--pm-clear", action="store_true", help="Run pm clear after adb install (keeps OBB)")
    args = parser.parse_args()

    profile = json.loads(PROFILE_JSON.read_text(encoding="utf-8"))
    us_vanilla, fp_vanilla = extract_vanilla_dlls()
    enhanced_bytes = compile_and_verify_fww_enhanced(profile)
    us_patched, fp_patched = apply_all_patches()
    verify_all(us_patched, us_vanilla, fp_patched, fp_vanilla)

    if args.dll_only:
        return

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    backup = BACKUP_DIR / f"FirstWoodWar_2.4_phone_pre_bugfix_{datetime.now():%Y%m%d_%H%M%S}.apk"
    shutil.copy2(PHONE_APK, backup)
    print(f"Backup -> {backup}")

    signed_apk = repack_and_sign(us_patched, fp_patched, enhanced_bytes, backup)
    if args.no_install:
        print(f"Ready (not installed): {signed_apk}")
        return

    try:
        install_on_device(signed_apk, do_clear=args.pm_clear)
    except Exception as exc:
        print("adb skipped:", exc)


if __name__ == "__main__":
    main()
