#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — LİDER-0 Unified Faz 4 & Full-Chain Integrator.

Orchestrates the deterministic zero-overwrite single build chain:
  Vanilla v2.4 -> DLL Patcher (`build_mod.py --dll-only`) -> Faz 1 -> Faz 2 -> Faz 3 -> Faz 4
  -> OBB (`<= 188.0 MiB`, 26 `ZIP_STORED` streaming entries) + Signed APK (`v1+v2+v3`, `zipalign -c 4`)
  -> Packed-OBB `texture2ddecoder` Back-Decoded Faz 1..4 Visual Proof Sheets (`strict=True`).

Integrates Wave 1 Specialists with Zero Asset Collision:
  - UZM-A (`faz4_castles_towers_villages_specialist`): `sa9:550..579` (`TurretP1/2_L0..L4`, `CastleHearthP1/2`,
           `StumpRingsDecal`, `GateChainSeal`, `RebuildAshVortex`), `19` `RGBA` `ETC_RGB4` building/prop atlases,
           `Players` (`sa9:27`), `villages` (`sa8:6` `38` icons), `atlas0` (`sa9:31` `BuildingPlace` basalt circle).
  - UZM-C (`faz4_vfx_bullets_trebuchet_specialist`): `sa9:580..588` (`EclipseAuraAtlas` 4 quadrants + `Catapult`
           `Illumin-Diffuse`), `23` bullets, `Effect0..2`, `6` area spells, `IceBlock`, `Sparkle*` (`0%` purple/cyan/green).
  - UZM-B (`faz4_clr_prefab_specialist` + `EclipseVisualPatches.cs`): `19` battle-scene prefabs (`13` `special/*`
           `VETO-01` outlined labels, normalized `Circle` root, `turreticon`, `villageicon`, `trebucheteffect` `4.0s`).
  - UZM-D (`faz4_obb_proof_specialist`): `2400 × 1920` packed-OBB `texture2ddecoder` Faz 4 Before/After Proof Sheet.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.pipeline import obb_pipeline as obbp
from tools.pipeline import faz2_hud_windows_builder as f2
from tools.pipeline import faz3_units_bosses_builder as f3
from tools.pipeline import fissure_art_specialist as fas
from tools.pipeline import faz4_castles_towers_villages_specialist as uzm_a
from tools.pipeline import faz4_clr_prefab_specialist as uzm_b
from tools.pipeline import faz4_vfx_bullets_trebuchet_specialist as uzm_c
from tools.pipeline import faz4_obb_proof_specialist as uzm_d
from tools.pipeline.faz2_hud_windows_builder import VanillaArchiveReader

BUILD_DIR = REPO_ROOT / "_build"
OBB_DATA = BUILD_DIR / "obb_merged" / "assets" / "bin" / "Data"
APK_DATA = BUILD_DIR / "apk_data" / "assets" / "bin" / "Data"
DEFAULT_ARTIFACTS_OUT = Path("/working_dir/c_4f0302a2fd165dbd/artifacts/file_generation/ttl=63d/output")
PREVIEW_DIR = REPO_ROOT / "design_concept_eclipse" / "previews"


def transform_faz4_all(vanilla: VanillaArchiveReader | None = None) -> dict:
    if vanilla is None:
        vanilla = VanillaArchiveReader()

    print("[Faz 4 - 1/4] Applying UZM-A (`Castles, 21 Towers T0..T3, BuildingPlace & 38 Villages`, `sa9:550..579`)...")
    res_a = uzm_a.apply_castles_towers_villages(OBB_DATA, APK_DATA, vanilla)

    print("[Faz 4 - 2/4] Applying UZM-C (`Trebuchet, 23 Bullets, Effect0..2, 6 Area Spells & 4 Auras`, `sa9:580..588`)...")
    res_c = uzm_c.apply_vfx_bullets_trebuchet(OBB_DATA, APK_DATA, vanilla)

    print("[Faz 4 - 3/4] Applying UZM-B (`19 Battle-Scene Prefabs, Special VFX Outlines & KİLİT-5 Curves`)...")
    res_b = uzm_b.apply_faz4_prefab_wiring(OBB_DATA, APK_DATA, vanilla)

    print("[Faz 4 - 4/4] Verifying UZM-B Runtime `Resources.Load` Registry & Prefab Wiring...")
    ver_b = uzm_b.verify_faz4_prefab_wiring(OBB_DATA, APK_DATA)

    summary = {
        "phase": 4,
        "uzm_a_structures": res_a,
        "uzm_c_vfx_bullets": res_c,
        "uzm_b_prefab_wiring": res_b,
        "uzm_b_verification": ver_b,
    }
    out_sum = BUILD_DIR / "faz4_transform_summary.json"
    out_sum.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[Faz 4] Saved transformation summary -> {out_sum}")
    return summary


def package_faz4_release() -> dict:
    rel_dir = BUILD_DIR / "faz4_release"
    rel_dir.mkdir(parents=True, exist_ok=True)
    out_obb = rel_dir / "main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb"
    out_apk = rel_dir / "FirstWoodWar_2.4_eclipse_faz4.apk"

    src_obb = obbp.resolve_default_obb()
    base_apk = REPO_ROOT / "FirstWoodWar_2.4_phone.apk"

    print("[LİDER-0 Faz 4 Package 1/3] Repacking OBB from `_build/obb_merged` (preserving 26 ZIP_STORED media)...")
    obb_res = obbp.repack_obb_from_merged(
        BUILD_DIR / "obb_merged",
        BUILD_DIR / "obb_zip_layout.json",
        src_obb,
        out_obb,
        force_redeflate=False,
    )
    with zipfile.ZipFile(out_obb, "r") as zo:
        stored_cnt = sum(1 for info in zo.infolist() if info.compress_type == zipfile.ZIP_STORED)
    obb_res["stored_streaming_entries"] = stored_cnt

    assert obb_res["size_mib"] <= 188.0, (
        f"LOCK-02 Faz 4 OBB Budget Exceeded: {obb_res['size_mib']} MiB > 188.0 MiB!"
    )

    print("[LİDER-0 Faz 4 Package 2/3] Repacking & signing `FirstWoodWar_2.4_eclipse_faz4.apk` (`v1+v2+v3` + `zipalign -c 4` + `settings.xml` MD5)...")
    apk_overrides = {
        "assets/bin/Data/Managed/Assembly-UnityScript.dll": (BUILD_DIR / "Assembly-UnityScript.dll").read_bytes(),
        "assets/bin/Data/Managed/Assembly-CSharp-firstpass.dll": (BUILD_DIR / "Assembly-CSharp-firstpass.dll").read_bytes(),
        "assets/bin/Data/splash.png": (APK_DATA / "splash.png").read_bytes(),
        "assets/bin/Data/mainData": (APK_DATA / "mainData").read_bytes(),
    }
    apk_res = obbp.repack_apk_with_obb_md5(base_apk, obb_res["tail_65558_md5"], out_apk, patched_dlls=apk_overrides)
    apk_res["settings_xml_tail_md5"] = apk_res["settings_xml_md5"]

    print("[LİDER-0 Faz 4 Package 3/3] Rebuilding deterministic `faz4_asset_manifest.json`...")
    manifest_out = BUILD_DIR / "faz4_asset_manifest.json"
    manifest = obbp.build_asset_manifest(out_apk, BUILD_DIR / "obb_merged", manifest_out)

    pkg_report = {
        "phase": 4,
        "obb": obb_res,
        "apk": apk_res,
        "manifest_summary": manifest["summary"],
    }
    rep_path = BUILD_DIR / "faz4_package_report.json"
    rep_path.write_text(json.dumps(pkg_report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"=== LİDER-0 FAZ 4 PACKAGE COMPLETE: OBB={obb_res['size_mib']} MiB (<= 188 MiB) | MD5={obb_res['tail_65558_md5']} ===")
    return pkg_report


def render_all_packed_obb_proofs(packed_obb: Path, packed_apk: Path, out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    src_obb = obbp.resolve_default_obb()
    base_apk = REPO_ROOT / "FirstWoodWar_2.4_phone.apk"

    # Copy Faz 1 proof if present in repo previews or output dir
    faz1_name = "faz1-pilot-onizleme-before-after.png"
    for cand in (PREVIEW_DIR / faz1_name, DEFAULT_ARTIFACTS_OUT / faz1_name):
        if cand.is_file() and cand.resolve() != (out_dir / faz1_name).resolve():
            shutil.copy2(cand, out_dir / faz1_name)
            break

    faz2_out = out_dir / "faz2-4ekran-onizleme-before-after.png"
    faz3_out = out_dir / "faz3-birimler-bosslar-before-after.png"
    faz4_out = out_dir / "faz4-kaleler-kuleler-koyler-vfx-before-after.png"

    print("[OBB-Decode Proof 1/3] Rendering Faz 2 Proof Sheet from Faz 4 Packed OBB...")
    fas.verify_and_rerender_faz2_proof_from_packed_obb(packed_obb, packed_apk, faz2_out)

    print("[OBB-Decode Proof 2/3] Rendering Faz 3 Proof Sheet from Faz 4 Packed OBB (`p50~156` Max-Pool Alpha)...")
    fas.render_faz3_proof_from_packed_obb(packed_obb, packed_apk, BUILD_DIR / "faz3_transform_summary.json", faz3_out)

    print("[OBB-Decode Proof 3/3] Rendering Faz 4 Proof Sheet (`strict=True`) from Faz 4 Packed OBB...")
    faz4_proof_rep = uzm_d.render_faz4_proof_from_packed_obb(
        src_obb,
        packed_obb,
        faz4_out,
        strict=True,
        vanilla_apk_path=base_apk,
        modded_apk_path=packed_apk,
    )

    for src_png in (faz2_out, faz3_out, faz4_out):
        dst_prev = PREVIEW_DIR / src_png.name
        if src_png.resolve() != dst_prev.resolve():
            shutil.copy2(src_png, dst_prev)

    (BUILD_DIR / "faz4_proof_report.json").write_text(
        json.dumps(faz4_proof_rep, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return faz4_proof_rep


def run_full_zero_overwrite_chain(out_dir: Path) -> dict:
    src_obb = obbp.resolve_default_obb()
    base_apk = REPO_ROOT / "FirstWoodWar_2.4_phone.apk"

    print("=== [LİDER-0 CHAIN STEP 1/7] Building Patched CLR Assemblies (`build_mod.py --dll-only`, Gates 1-4) ===")
    subprocess.run([sys.executable, str(REPO_ROOT / "build_mod.py"), "--dll-only"], cwd=str(REPO_ROOT), check=True)

    print("=== [LİDER-0 CHAIN STEP 2/7] Resetting `_build/obb_merged` & `_build/apk_data` from Official v2.4 OBB + APK ===")
    obbp.extract_and_merge_obb(src_obb, BUILD_DIR / "obb_merged", BUILD_DIR / "obb_zip_layout.json")
    APK_DATA.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(base_apk, "r") as za:
        (APK_DATA / "mainData").write_bytes(za.read("assets/bin/Data/mainData"))
        (APK_DATA / "splash.png").write_bytes(za.read("assets/bin/Data/splash.png"))

    print("=== [LİDER-0 CHAIN STEP 3/7] Running Faz 1 (`28` UIAtlases PMA + `8x7` BMFont + `Player1Bump`) ===")
    subprocess.run([sys.executable, str(REPO_ROOT / "tools" / "pipeline" / "faz1_ui_font_builder.py"), "--build-all"], cwd=str(REPO_ROOT), check=True)

    print("=== [LİDER-0 CHAIN STEP 4/7] Running Faz 2 (`112`-Node Boxless HUD + `36` Windows + `sa9:31` + Podiums) ===")
    vanilla = VanillaArchiveReader()
    f2.transform_faz2_all(vanilla)

    print("=== [LİDER-0 CHAIN STEP 5/7] Running Faz 3 (`54` Units + `28` Bosses + `2x2 Max-Pool` Alpha Polish + `Circle`) ===")
    f3.transform_faz3_all(vanilla)

    print("=== [LİDER-0 CHAIN STEP 6/7] Running Faz 4 (`UZM-A + UZM-C + UZM-B` Castles, 21 Towers, 38 Villages, 23 Bullets & 91 VFX) ===")
    transform_faz4_all(vanilla)
    pkg = package_faz4_release()

    print("=== [LİDER-0 CHAIN STEP 7/7] Rendering Back-Decoded Packed OBB Proof Sheets (`Faz 2 + Faz 3 + Faz 4 strict=True`) ===")
    packed_obb = Path(pkg["obb"]["out_obb"])
    packed_apk = Path(pkg["apk"]["out_apk"])
    proof_rep = render_all_packed_obb_proofs(packed_obb, packed_apk, out_dir)
    return {"package": pkg, "proof": proof_rep}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--full-chain", action="store_true", help="Run clean Vanilla -> Faz 1 -> Faz 2 -> Faz 3 -> Faz 4 -> Package -> OBB-Decoded Proofs")
    ap.add_argument("--build-all", action="store_true", help="Run Faz 4 transform on current _build/obb_merged")
    ap.add_argument("--package", action="store_true", help="Repack Faz 4 OBB + Signed APK and build manifest")
    ap.add_argument("--render-obb-proofs", action="store_true", help="Render Faz 2..4 proofs from Faz 4 packed OBB")
    ap.add_argument("--assets-out", type=Path, default=DEFAULT_ARTIFACTS_OUT)
    args = ap.parse_args()

    if args.full_chain:
        run_full_zero_overwrite_chain(args.assets_out)
    else:
        if args.build_all:
            transform_faz4_all()
        if args.package:
            package_faz4_release()
        if args.render_obb_proofs:
            rel_dir = BUILD_DIR / "faz4_release"
            obb_p = rel_dir / "main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb"
            apk_p = rel_dir / "FirstWoodWar_2.4_eclipse_faz4.apk"
            render_all_packed_obb_proofs(obb_p, apk_p, args.assets_out)


if __name__ == "__main__":
    main()
