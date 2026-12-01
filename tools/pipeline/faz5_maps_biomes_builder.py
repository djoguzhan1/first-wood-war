#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — LİDER-0 Unified Faz 5 & Full-Chain Integrator.

Orchestrates the deterministic zero-overwrite single build chain:
  Vanilla v2.4 -> DLL Patcher (`build_mod.py --dll-only`) -> Faz 1 -> Faz 2 -> Faz 3 -> Faz 4 -> Faz 5
  -> OBB (`<= 190.5 MiB`, `>= 4.5 MiB` Faz 6 audio/video buffer, 26 `ZIP_STORED` streaming entries)
  + Signed APK (`v1+v2+v3`, `zipalign -c 4`, `settings.xml` `tail_65558_md5`)
  -> Packed-OBB `texture2ddecoder` Back-Decoded Faz 1..5 Visual Proof Sheets (`strict=True`, `MAE = 0.000000`).

Integrates Faz 5 Wave 1 Specialists with Zero Asset Collision:
  - UZM-A (`faz5_worldmap_classic_specialist`): Campaign World Map (`menu.unity` / `sa7` `map1..map6` + central pond
           Diamond-Ring Corona reflection, `MenuMapIcons` white-gold P1 / crimson magma P2 / ember `millwings`,
           `tree`, `PurpleDarknessDots`), `25` `T4M` splats (`ETC_RGB4` `RGBA` `[10%..25%] V`), `25` classic
           `LightmapFar-0`s, `3` `SandAtlas` + `31` standalone props + `7` `FX-Water` mats + `35` `MapsImages` (`RGB24`).
  - UZM-C (`faz5_exotic_biomes_specialist`): Exotic Battle Biomes (`Map 26–35` / `sa34..43` + `sa9:24` `Atlas26`),
           `120/120` custom 3D model UV masks, `100%` Faz 3 Boss `4x4` ETC1 block protection, `34_1024` Cold Moon-Steel
           (`R < G < B`, `0%` purple neon), `11` exotic `Lightmap*`s, `Daylight Water26/30/32`, and `Map 35` Final Arena.
  - UZM-B (`faz5_scene_atmosphere_clr_specialist` + `EclipseVisualPatches.cs`): `MenuPoints.setPointDisabled`
           (`ldc.i4.2 -> ldc.i4.0` `"empty"` `0%` emission), `MenuPoints.showPointNew` (`1.54f`, `1.035f`), `level6` +
           `35` battle scenes (`level8..42` `LevelInfo`/`RenderSettings`, `0.000f` XYZ geography lock across `46,427`
           `Transform`s), `MenuFog`, `Lightbeam`, and `4` `PathSwitcher` junction arrow prefabs + `sa7:48` `Arrow2`.
  - UZM-D (`faz5_obb_proof_specialist`): `2400 × 1920` packed-OBB `texture2ddecoder` Faz 5 Before/After Proof Sheet
           (`synthetic_tinting_used = False`, deterministic `verify_zero_mae_rerender` `mae == 0.0`).
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np
import UnityPy

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.pipeline import etc1_codec_specialist as ecs
from tools.pipeline import obb_pipeline as obbp
from tools.pipeline import faz2_hud_windows_builder as f2
from tools.pipeline import faz3_units_bosses_builder as f3
from tools.pipeline import faz4_structures_vfx_builder as f4
from tools.pipeline import fissure_art_specialist as fas
from tools.pipeline import faz4_castles_towers_villages_specialist as uzm_f4a
from tools.pipeline import faz4_obb_proof_specialist as uzm_f4d
from tools.pipeline import faz5_worldmap_classic_specialist as uzm_a
from tools.pipeline import faz5_scene_atmosphere_clr_specialist as uzm_b
from tools.pipeline import faz5_exotic_biomes_specialist as uzm_c
from tools.pipeline import faz5_obb_proof_specialist as uzm_d
from tools.pipeline.faz2_hud_windows_builder import VanillaArchiveReader

BUILD_DIR = REPO_ROOT / "_build"
OBB_DATA = BUILD_DIR / "obb_merged" / "assets" / "bin" / "Data"
APK_DATA = BUILD_DIR / "apk_data" / "assets" / "bin" / "Data"
DEFAULT_ARTIFACTS_OUT = Path("/working_dir/c_4f0302a2fd165dbd/artifacts/file_generation/ttl=63d/output")
PREVIEW_DIR = BUILD_DIR / "previews_backup"


def _snapshot_pre_faz5_boss_blocks(vanilla: VanillaArchiveReader) -> dict[tuple[str, int], np.ndarray]:
    """Capture Faz 3/4 Boss RGB pixels on exotic shared atlases before Faz 5 runs to prove 0-pixel Boss drift."""
    prot_masks = uzm_f4a._build_shared_atlas_protection_masks(vanilla)
    snaps: dict[tuple[str, int], np.ndarray] = {}
    for (fn, pid) in sorted(prot_masks):
        if fn in uzm_c.OWNED_CONTAINERS and (OBB_DATA / fn).is_file():
            sf = list(UnityPy.load((OBB_DATA / fn).read_bytes()).files.values())[0]
            snaps[(fn, pid)] = ecs.decode_unity_tex2d_rgba_topdown(sf.objects[pid].read_typetree())[..., :3].copy()
    return snaps


def transform_faz5_all(vanilla: VanillaArchiveReader | None = None) -> dict:
    if vanilla is None:
        vanilla = VanillaArchiveReader()

    boss_snaps = _snapshot_pre_faz5_boss_blocks(vanilla)

    print("[Faz 5 - 1/5] Applying UZM-A (`menu.unity` World Map, Pond Corona, `25` T4M Splats, `25` Lightmaps, Classic Props & `35` MapsImages)...")
    res_a = uzm_a.apply_worldmap_and_classic_maps(OBB_DATA, APK_DATA, vanilla)

    print("[Faz 5 - 2/5] Applying UZM-C (`Map 26–35` Exotic Biomes, `120` 3D UV Models, `34_1024` Moon-Steel & `Map 35` Final Arena)...")
    res_c = uzm_c.apply_exotic_biomes_26_35(OBB_DATA, APK_DATA, vanilla)

    print("[Faz 5 - 3/5] Applying UZM-B (`level6` + `level8..42` Scene Atmosphere, `MenuFog`, `Lightbeam` & `PathSwitcher` Arrows)...")
    res_b = uzm_b.apply_faz5_scene_atmosphere_and_prefabs(OBB_DATA, APK_DATA, vanilla)

    print("[Faz 5 - 4/5] Verifying UZM-C Exotic Biomes (`0%` Forbidden HSV, `R < G < B` Moon-Steel & `0 px` Boss Block Drift)...")
    ver_c = uzm_c.verify_exotic_biomes_26_35(OBB_DATA, APK_DATA, vanilla, pre_faz5_boss_snapshots=boss_snaps)

    print("[Faz 5 - 5/5] Verifying UZM-B Scene Atmosphere & `0.000f` Geography Lock (`46,427` Transforms, `35` Meshes)...")
    ver_b = uzm_b.verify_faz5_scene_atmosphere_and_geography(OBB_DATA, APK_DATA, vanilla)

    summary = {
        "phase": 5,
        "uzm_a_worldmap_classic": res_a,
        "uzm_c_exotic_biomes": res_c,
        "uzm_b_scene_atmosphere": res_b,
        "uzm_c_verification": ver_c,
        "uzm_b_verification": ver_b,
    }
    out_sum = BUILD_DIR / "faz5_transform_summary.json"
    out_sum.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[Faz 5] Saved transformation summary -> {out_sum}")
    return summary


def package_faz5_release() -> dict:
    rel_dir = BUILD_DIR / "faz5_release"
    rel_dir.mkdir(parents=True, exist_ok=True)
    out_obb = rel_dir / "main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb"
    out_apk = rel_dir / "FirstWoodWar_2.4_eclipse_faz5.apk"

    src_obb = obbp.resolve_default_obb()
    base_apk = REPO_ROOT / "FirstWoodWar_2.4_phone.apk"

    print("[LİDER-0 Faz 5 Package 1/3] Repacking OBB from `_build/obb_merged` (preserving 26 ZIP_STORED media)...")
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
    obb_res["faz6_headroom_below_195_mib"] = round(195.0 - float(obb_res["size_mib"]), 3)

    assert stored_cnt == 26, f"LOCK-02 FAIL: Expected 26 ZIP_STORED entries, got {stored_cnt}!"
    assert obb_res["size_mib"] <= 190.5, (
        f"LOCK-02 Faz 5 OBB Budget Exceeded: {obb_res['size_mib']} MiB > 190.5 MiB ceiling!"
    )

    print("[LİDER-0 Faz 5 Package 2/3] Repacking & signing `FirstWoodWar_2.4_eclipse_faz5.apk` (`v1+v2+v3` + `zipalign -c 4` + `settings.xml` MD5)...")
    apk_overrides = {
        "assets/bin/Data/Managed/Assembly-UnityScript.dll": (BUILD_DIR / "Assembly-UnityScript.dll").read_bytes(),
        "assets/bin/Data/Managed/Assembly-CSharp-firstpass.dll": (BUILD_DIR / "Assembly-CSharp-firstpass.dll").read_bytes(),
        "assets/bin/Data/splash.png": (APK_DATA / "splash.png").read_bytes(),
        "assets/bin/Data/mainData": (APK_DATA / "mainData").read_bytes(),
    }
    apk_res = obbp.repack_apk_with_obb_md5(base_apk, obb_res["tail_65558_md5"], out_apk, patched_dlls=apk_overrides)
    apk_res["settings_xml_tail_md5"] = apk_res["settings_xml_md5"]

    print("[LİDER-0 Faz 5 Package 3/3] Rebuilding deterministic `faz5_asset_manifest.json`...")
    manifest_out = BUILD_DIR / "faz5_asset_manifest.json"
    manifest = obbp.build_asset_manifest(out_apk, BUILD_DIR / "obb_merged", manifest_out)

    pkg_report = {
        "phase": 5,
        "obb": obb_res,
        "apk": apk_res,
        "manifest_summary": manifest["summary"],
    }
    rep_path = BUILD_DIR / "faz5_package_report.json"
    rep_path.write_text(json.dumps(pkg_report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"=== LİDER-0 FAZ 5 PACKAGE COMPLETE: OBB={obb_res['size_mib']} MiB (<= 190.5 MiB, "
        f"Faz 6 buffer={obb_res['faz6_headroom_below_195_mib']} MiB) | MD5={obb_res['tail_65558_md5']} ==="
    )
    return pkg_report


def render_all_packed_obb_proofs(packed_obb: Path, packed_apk: Path, out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    src_obb = obbp.resolve_default_obb()
    base_apk = REPO_ROOT / "FirstWoodWar_2.4_phone.apk"

    faz1_name = "faz1-pilot-onizleme-before-after.png"
    for cand in (PREVIEW_DIR / faz1_name, DEFAULT_ARTIFACTS_OUT / faz1_name):
        if cand.is_file() and cand.resolve() != (out_dir / faz1_name).resolve():
            shutil.copy2(cand, out_dir / faz1_name)
            break

    faz2_out = out_dir / "faz2-4ekran-onizleme-before-after.png"
    faz3_out = out_dir / "faz3-birimler-bosslar-before-after.png"
    faz4_out = out_dir / "faz4-kaleler-kuleler-koyler-vfx-before-after.png"
    faz5_out = out_dir / "faz5-dunya-haritasi-35harita-before-after.png"

    print("[OBB-Decode Proof 1/4] Rendering Faz 2 Proof Sheet from Faz 5 Packed OBB...")
    fas.verify_and_rerender_faz2_proof_from_packed_obb(packed_obb, packed_apk, faz2_out)

    print("[OBB-Decode Proof 2/4] Rendering Faz 3 Proof Sheet from Faz 5 Packed OBB...")
    fas.render_faz3_proof_from_packed_obb(packed_obb, packed_apk, BUILD_DIR / "faz3_transform_summary.json", faz3_out)

    print("[OBB-Decode Proof 3/4] Rendering Faz 4 Proof Sheet (`strict=True`) from Faz 5 Packed OBB...")
    faz4_proof_rep = uzm_f4d.render_faz4_proof_from_packed_obb(
        src_obb,
        packed_obb,
        faz4_out,
        strict=True,
        vanilla_apk_path=base_apk,
        modded_apk_path=packed_apk,
    )
    (BUILD_DIR / "faz4_proof_report.json").write_text(
        json.dumps(faz4_proof_rep, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print("[OBB-Decode Proof 4/4] Rendering Faz 5 Proof Sheet (`strict=True`) + Deterministic Zero-MAE Rerender...")
    faz5_proof_rep = uzm_d.render_faz5_proof_from_packed_obb(
        src_obb,
        packed_obb,
        faz5_out,
        strict=True,
        vanilla_apk_path=base_apk,
        modded_apk_path=packed_apk,
    )
    rerender_rep = uzm_d.verify_zero_mae_rerender(
        src_obb,
        packed_obb,
        faz5_out,
        vanilla_apk_path=base_apk,
        modded_apk_path=packed_apk,
        strict=True,
    )
    faz5_proof_rep["mae"] = rerender_rep["mae"]
    faz5_proof_rep["zero_mae_rerender"] = rerender_rep

    for src_png in (faz2_out, faz3_out, faz4_out, faz5_out):
        dst_prev = PREVIEW_DIR / src_png.name
        if src_png.resolve() != dst_prev.resolve():
            shutil.copy2(src_png, dst_prev)

    (BUILD_DIR / "faz5_proof_report.json").write_text(
        json.dumps(faz5_proof_rep, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return faz5_proof_rep


def run_full_zero_overwrite_chain(out_dir: Path) -> dict:
    src_obb = obbp.resolve_default_obb()
    base_apk = REPO_ROOT / "FirstWoodWar_2.4_phone.apk"

    print("=== [LİDER-0 CHAIN STEP 1/8] Building Patched CLR Assemblies (`build_mod.py --dll-only`, Gates 1-4) ===")
    subprocess.run([sys.executable, str(REPO_ROOT / "build_mod.py"), "--dll-only"], cwd=str(REPO_ROOT), check=True)

    print("=== [LİDER-0 CHAIN STEP 2/8] Resetting `_build/obb_merged` & `_build/apk_data` from Official v2.4 OBB + APK ===")
    obbp.extract_and_merge_obb(src_obb, BUILD_DIR / "obb_merged", BUILD_DIR / "obb_zip_layout.json")
    APK_DATA.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(base_apk, "r") as za:
        (APK_DATA / "mainData").write_bytes(za.read("assets/bin/Data/mainData"))
        (APK_DATA / "splash.png").write_bytes(za.read("assets/bin/Data/splash.png"))

    print("=== [LİDER-0 CHAIN STEP 3/8] Running Faz 1 (`28` UIAtlases PMA + `8x7` BMFont + `Player1Bump`) ===")
    subprocess.run(
        [sys.executable, str(REPO_ROOT / "tools" / "pipeline" / "faz1_ui_font_builder.py"), "--build-all"],
        cwd=str(REPO_ROOT),
        check=True,
    )

    print("=== [LİDER-0 CHAIN STEP 4/8] Running Faz 2 (`112`-Node Boxless HUD + `36` Windows + `sa9:31` + Podiums) ===")
    vanilla = VanillaArchiveReader()
    f2.transform_faz2_all(vanilla)

    print("=== [LİDER-0 CHAIN STEP 5/8] Running Faz 3 (`54` Units + `28` Bosses + `2x2 Max-Pool` Alpha Polish + `Circle`) ===")
    f3.transform_faz3_all(vanilla)

    print("=== [LİDER-0 CHAIN STEP 6/8] Running Faz 4 (`Castles, 21 Towers, 38 Villages StumpRingsP0..5, 23 Bullets & 91 VFX`) ===")
    f4.transform_faz4_all(vanilla)

    print("=== [LİDER-0 CHAIN STEP 7/8] Running Faz 5 (`UZM-A + UZM-C + UZM-B` World Map, 35 Maps, T4M Splats & Exotic Biomes) ===")
    transform_faz5_all(vanilla)
    pkg = package_faz5_release()

    print("=== [LİDER-0 CHAIN STEP 8/8] Rendering Back-Decoded Packed OBB Proof Sheets (`Faz 2..5 strict=True`, `MAE=0.0`) ===")
    packed_obb = Path(pkg["obb"]["out_obb"])
    packed_apk = Path(pkg["apk"]["out_apk"])
    proof_rep = render_all_packed_obb_proofs(packed_obb, packed_apk, out_dir)
    return {"package": pkg, "proof": proof_rep}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--full-chain",
        action="store_true",
        help="Run clean Vanilla -> Faz 1 -> Faz 2 -> Faz 3 -> Faz 4 -> Faz 5 -> Package -> OBB-Decoded Proofs",
    )
    ap.add_argument("--build-all", action="store_true", help="Run Faz 5 transform on current _build/obb_merged")
    ap.add_argument("--package", action="store_true", help="Repack Faz 5 OBB + Signed APK and build manifest")
    ap.add_argument("--render-obb-proofs", action="store_true", help="Render Faz 2..5 proofs from Faz 5 packed OBB")
    ap.add_argument("--assets-out", type=Path, default=DEFAULT_ARTIFACTS_OUT)
    args = ap.parse_args()

    if args.full_chain:
        run_full_zero_overwrite_chain(args.assets_out)
    else:
        if args.build_all:
            transform_faz5_all()
        if args.package:
            package_faz5_release()
        if args.render_obb_proofs:
            rel_dir = BUILD_DIR / "faz5_release"
            obb_p = rel_dir / "main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb"
            apk_p = rel_dir / "FirstWoodWar_2.4_eclipse_faz5.apk"
            render_all_packed_obb_proofs(obb_p, apk_p, args.assets_out)


if __name__ == "__main__":
    main()
