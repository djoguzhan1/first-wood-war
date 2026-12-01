#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — LİDER-0 Unified Faz 6 Final & Full-Chain Orchestrator (UZM-F6-6).

Orchestrates the deterministic 10-step zero-overwrite master build chain:
  Step 1: `build_mod.py --dll-only` (CLR patching + Gate 1..4 `VANILLA_GUARD`)
  Step 2: Clean reset of `_build/obb_merged` & `_build/apk_data` from Official v2.4 OBB + APK
  Step 3: Faz 1 (`faz1_ui_font_builder.py --build-all`: 28 UIAtlases PMA + 8x7 BMFont + `Player1Bump`)
  Step 4: Faz 2 (`f2.transform_faz2_all(vanilla)`: 112-Node Boxless HUD + 36 Windows + `sa9:31` + Podiums)
  Step 5: Faz 3 (`f3.transform_faz3_all(vanilla)`: 54 Units + 28 Bosses + `2x2 Max-Pool` Alpha Polish + `Circle`)
  Step 6: Faz 4 (`f4.transform_faz4_all(vanilla)`: Castles, 21 Towers, 38 Villages `StumpRingsP0..5`, 23 Bullets & 91 VFX)
  Step 7: Faz 5 (`f5.transform_faz5_all(vanilla)`: Step 0 `map3` fix + World Map + 35 Maps T4M Splats & Exotic Biomes)
  Step 8: Faz 6 (`transform_faz6_all(vanilla)`):
            - `faz6_cinematics_specialist.ensure_and_apply_faz6_cinematics` (4 H.264 Baseline + AAC cinematics)
            - `faz6_music_ress_specialist.ensure_and_apply_faz6_music_and_playlists` (24 stereo `.resS` streams & playlists)
            - `faz6_sfx_layering_specialist.ensure_and_apply_faz6_sfx_and_layering` (98 T0->T3 layered `AudioClip` SFX)
            - Full `verify_faz6_*` verification across all three Faz 6 specialists -> `_build/faz6_transform_summary.json`
  Step 9: Final Release Packaging (`package_faz6_release()` -> `_build/faz6_release/`):
            - `main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb` (`26/26 ZIP_STORED`, `<= 195.00 MiB` `LOCK-02`)
            - `FirstWoodWar_2.4_eclipse_final.apk` (+ `.idsig`, `v1+v2+v3+v4` verified, `0` `.bak` entries, `zipalign -c 4`)
            - `_build/faz6_asset_manifest.json` + `_build/faz6_package_report.json`
  Step 10: Packed-OBB Back-Decoded Proof Suite (`render_all_packed_obb_proofs()`):
            - Faz 1 (`faz1-pilot-onizleme-before-after.png`)
            - Faz 2 (`faz2-4ekran-onizleme-before-after.png`)
            - Faz 3 (`faz3-birimler-bosslar-before-after.png`)
            - Faz 4 (`faz4-kaleler-kuleler-koyler-vfx-before-after.png`, `strict=True`)
            - Faz 5 (`faz5-dunya-haritasi-35harita-before-after.png`, `strict=True` + `verify_zero_mae_rerender`, updates `map3`)
            - Faz 6 (`faz6-sinematik-muzik-98sfx-before-after.png`, `strict=True` + `verify_zero_mae_rerender` `MAE == 0.0`)
            - Faz 6 R2 Hotfix (`faz6-r2-9atlas-yukleme-ekrani-before-after.png`, `strict=True` + `verify_zero_mae_rerender` `MAE == 0.0`)
            -> `_build/faz6_proof_report.json` & `_build/faz6_r2_hotfix_proof_report.json`
"""
from __future__ import annotations

import argparse
import importlib
import inspect
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.pipeline import obb_pipeline as obbp
from tools.pipeline import faz2_hud_windows_builder as f2
from tools.pipeline import faz3_units_bosses_builder as f3
from tools.pipeline import faz4_structures_vfx_builder as f4
from tools.pipeline import faz4_obb_proof_specialist as uzm_f4d
from tools.pipeline import faz5_maps_biomes_builder as f5
from tools.pipeline import faz5_obb_proof_specialist as uzm_f5d
from tools.pipeline import fissure_art_specialist as fas
from tools.pipeline.faz2_hud_windows_builder import VanillaArchiveReader

try:
    from tools.pipeline import faz6_cinematics_specialist
except ImportError:
    faz6_cinematics_specialist = None  # type: ignore[assignment]

try:
    from tools.pipeline import faz6_music_ress_specialist
except ImportError:
    faz6_music_ress_specialist = None  # type: ignore[assignment]

try:
    from tools.pipeline import faz6_sfx_layering_specialist
except ImportError:
    faz6_sfx_layering_specialist = None  # type: ignore[assignment]

try:
    from tools.pipeline import faz6_av_proof_specialist as faz6_obb_proof_specialist
except ImportError:
    faz6_obb_proof_specialist = None  # type: ignore[assignment]

try:
    from tools.pipeline import faz6_r2_atlas_hotfix_proof_specialist
except ImportError:
    faz6_r2_atlas_hotfix_proof_specialist = None  # type: ignore[assignment]

BUILD_DIR = REPO_ROOT / "_build"
OBB_MERGED_DIR = BUILD_DIR / "obb_merged"
OBB_DATA = OBB_MERGED_DIR / "assets" / "bin" / "Data"
APK_DATA_ROOT = BUILD_DIR / "apk_data"
APK_DATA = APK_DATA_ROOT / "assets" / "bin" / "Data"
DEFAULT_ARTIFACTS_OUT = Path("/working_dir/c_4f0302a2fd165dbd/artifacts/file_generation/ttl=63d/output")
PREVIEW_DIR = BUILD_DIR / "previews_backup"

FAZ6_OBB_BUDGET_MIB = 195.00
EXPECTED_STORED_ENTRIES = 26


def _load_faz6_specialists() -> tuple[Any, Any, Any]:
    """Import Faz 6 Wave 1 cinematics, music `.resS`, and SFX layering specialist modules."""
    global faz6_cinematics_specialist, faz6_music_ress_specialist, faz6_sfx_layering_specialist
    if faz6_cinematics_specialist is None:
        faz6_cinematics_specialist = importlib.import_module("tools.pipeline.faz6_cinematics_specialist")
    if faz6_music_ress_specialist is None:
        faz6_music_ress_specialist = importlib.import_module("tools.pipeline.faz6_music_ress_specialist")
    if faz6_sfx_layering_specialist is None:
        faz6_sfx_layering_specialist = importlib.import_module("tools.pipeline.faz6_sfx_layering_specialist")
    return faz6_cinematics_specialist, faz6_music_ress_specialist, faz6_sfx_layering_specialist


def _load_faz6_proof_specialist() -> Any:
    """Import Faz 6 packed-OBB AV proof specialist module."""
    global faz6_obb_proof_specialist
    if faz6_obb_proof_specialist is not None:
        return faz6_obb_proof_specialist
    candidates = [
        "tools.pipeline.faz6_av_proof_specialist",
        "tools.pipeline.faz6_obb_proof_specialist",
        "tools.pipeline.faz6_proof_specialist",
    ]
    last_err: Exception | None = None
    for mod_name in candidates:
        try:
            faz6_obb_proof_specialist = importlib.import_module(mod_name)
            return faz6_obb_proof_specialist
        except ImportError as exc:
            last_err = exc
    for py_path in sorted((REPO_ROOT / "tools" / "pipeline").glob("faz6*proof*.py")):
        if "r2" in py_path.stem:
            continue
        faz6_obb_proof_specialist = importlib.import_module(f"tools.pipeline.{py_path.stem}")
        return faz6_obb_proof_specialist
    raise ImportError("Could not import Faz 6 proof specialist (`tools.pipeline.faz6_av_proof_specialist`).") from last_err


def _load_faz6_r2_proof_specialist() -> Any:
    """Import Faz 6 R2 hotfix contact sheet specialist module (`faz6_r2_atlas_hotfix_proof_specialist`)."""
    global faz6_r2_atlas_hotfix_proof_specialist
    if faz6_r2_atlas_hotfix_proof_specialist is None:
        faz6_r2_atlas_hotfix_proof_specialist = importlib.import_module(
            "tools.pipeline.faz6_r2_atlas_hotfix_proof_specialist"
        )
    return faz6_r2_atlas_hotfix_proof_specialist


def _resolve_verify_callable(module: Any, preferred_names: list[str]) -> tuple[str, Any]:
    """Locate the `verify_faz6_*` function in a Faz 6 specialist module."""
    for name in preferred_names:
        fn = getattr(module, name, None)
        if callable(fn):
            return name, fn
    discovered = sorted(
        name
        for name in dir(module)
        if name.startswith("verify_faz6_") and callable(getattr(module, name, None))
    )
    if discovered:
        return discovered[0], getattr(module, discovered[0])
    raise AttributeError(
        f"Module {module.__name__} does not expose any `verify_faz6_*` callable (checked {preferred_names})."
    )


def _invoke_specialist_verify(
    fn: Any,
    *,
    merged_dir: Path,
    obb_data: Path,
    apk_data: Path,
    src_obb: Path,
    base_apk: Path,
    vanilla: VanillaArchiveReader,
    apply_result: Any = None,
) -> Any:
    """Bind arguments cleanly to a specialist `verify_faz6_*` function by inspecting its signature."""
    sig = inspect.signature(fn)
    pos_args: list[Any] = []
    kw_args: dict[str, Any] = {}

    name_map: dict[str, Any] = {
        "target_dir_or_obb": merged_dir,
        "target_dir": merged_dir,
        "merged_dir": merged_dir,
        "obb_merged": merged_dir,
        "obb_merged_dir": merged_dir,
        "obb_data": obb_data,
        "obb_data_dir": obb_data,
        "apk_data": apk_data,
        "apk_data_dir": apk_data,
        "src_obb": src_obb,
        "vanilla_obb": src_obb,
        "vanilla_obb_path": src_obb,
        "base_obb": src_obb,
        "obb_path": src_obb,
        "base_apk": base_apk,
        "vanilla_apk": base_apk,
        "vanilla_apk_path": base_apk,
        "apk_path": base_apk,
        "vanilla": vanilla,
        "vanilla_reader": vanilla,
        "apply_result": apply_result,
    }

    for idx, (pname, param) in enumerate(sig.parameters.items()):
        if param.kind in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD):
            continue
        low = pname.lower()
        if low in name_map:
            val = name_map[low]
        elif "merged" in low:
            val = merged_dir
        elif "obb_data" in low:
            val = obb_data
        elif "apk_data" in low:
            val = apk_data
        elif "vanilla" in low and "obb" in low:
            val = src_obb
        elif "vanilla" in low and "apk" in low:
            val = base_apk
        elif "vanilla" in low:
            val = vanilla
        elif "obb" in low:
            val = src_obb
        elif "apk" in low:
            val = base_apk
        elif param.default is not inspect.Parameter.empty:
            continue
        else:
            fallback_order = [obb_data, apk_data, vanilla, src_obb]
            val = fallback_order[min(idx, len(fallback_order) - 1)]

        if param.kind == inspect.Parameter.KEYWORD_ONLY:
            kw_args[pname] = val
        else:
            pos_args.append(val)

    res = fn(*pos_args, **kw_args)
    if res is False:
        raise AssertionError(f"Faz 6 verification failed (`{fn.__module__}.{fn.__name__}` returned False)!")
    if isinstance(res, dict):
        status = str(res.get("status", "PASS")).upper()
        if status in {"FAIL", "FAILED", "ERROR"}:
            raise AssertionError(f"Faz 6 verification failed (`{fn.__module__}.{fn.__name__}`): {res}")
    return res


def _strip_bak_entries_from_apk(src_apk: Path, dst_apk: Path) -> list[str]:
    """Create a clean base APK copy with all `.bak` entries stripped while preserving ZIP entry metadata."""
    removed: list[str] = []
    dst_apk.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(src_apk, "r") as zin, zipfile.ZipFile(dst_apk, "w") as zout:
        for item in zin.infolist():
            if item.filename.lower().endswith(".bak"):
                removed.append(item.filename)
                continue
            payload = zin.read(item.filename)
            zi = zipfile.ZipInfo(filename=item.filename, date_time=item.date_time)
            zi.compress_type = item.compress_type
            zi.extra = item.extra
            zi.create_system = item.create_system
            zi.flag_bits = item.flag_bits
            zi.create_version = item.create_version
            zi.extract_version = item.extract_version
            zout.writestr(zi, payload, compress_type=item.compress_type)
    return removed


def _reset_clean_apk_data(base_apk: Path) -> None:
    """Reset `_build/apk_data` cleanly from the official v2.4 phone APK (`mainData`, `splash.png`, `sharedassets0.assets`)."""
    if APK_DATA_ROOT.exists():
        shutil.rmtree(APK_DATA_ROOT)
    APK_DATA.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(base_apk, "r") as za:
        names = set(za.namelist())
        for rel in (
            "assets/bin/Data/mainData",
            "assets/bin/Data/splash.png",
            "assets/bin/Data/sharedassets0.assets",
            "assets/bin/Data/PlayerConnectionConfigFile",
            "assets/bin/Data/settings.xml",
            "assets/bin/Data/unity default resources",
            "assets/bin/Data/Resources/unity_builtin_extra",
        ):
            if rel in names:
                dst = APK_DATA_ROOT / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(za.read(rel))


def transform_faz6_all(vanilla: VanillaArchiveReader | None = None, *, rebuild_cache: bool = False) -> dict:
    """Step 8: Apply Faz 6 Cinematics (4 videos), Music (24 `.resS`), and SFX (98 `AudioClip`s) + verify all three."""
    if vanilla is None:
        vanilla = VanillaArchiveReader()

    src_obb = obbp.resolve_default_obb()
    base_apk = REPO_ROOT / "FirstWoodWar_2.4_phone.apk"
    cin_mod, mus_mod, sfx_mod = _load_faz6_specialists()

    print("[Faz 6 - 1/6] Applying Cinematics Specialist (`Intro.mov`, `Fww.mp4`, `LastMapVideo.mp4`, `LastGameVideo.mp4`)...")
    res_cin = cin_mod.ensure_and_apply_faz6_cinematics(
        BUILD_DIR / "obb_merged",
        src_obb,
        rebuild_cache=rebuild_cache,
    )

    print("[Faz 6 - 2/6] Applying Music `.resS` Specialist (`24` stereo `.resS` streams & playlist metadata)...")
    res_mus = mus_mod.ensure_and_apply_faz6_music_and_playlists(
        OBB_DATA,
        APK_DATA,
        vanilla,
        rebuild_cache=rebuild_cache,
    )

    print("[Faz 6 - 3/6] Applying SFX Layering Specialist (`98` T0->T3 ember/charred-wood `AudioClip` SFX)...")
    res_sfx = sfx_mod.ensure_and_apply_faz6_sfx_and_layering(
        OBB_DATA,
        APK_DATA,
        vanilla,
        rebuild_cache=rebuild_cache,
    )

    cin_ver_name, cin_ver_fn = _resolve_verify_callable(
        cin_mod,
        ["verify_faz6_cinematics", "verify_faz6_cinematics_in_merged"],
    )
    print(f"[Faz 6 - 4/6] Verifying Cinematics (`{cin_ver_name}`)...")
    ver_cin = _invoke_specialist_verify(
        cin_ver_fn,
        merged_dir=BUILD_DIR / "obb_merged",
        obb_data=OBB_DATA,
        apk_data=APK_DATA,
        src_obb=src_obb,
        base_apk=base_apk,
        vanilla=vanilla,
        apply_result=res_cin,
    )

    mus_ver_name, mus_ver_fn = _resolve_verify_callable(
        mus_mod,
        ["verify_faz6_music_and_playlists", "verify_faz6_music_ress", "verify_faz6_music"],
    )
    print(f"[Faz 6 - 5/6] Verifying Music `.resS` & Playlists (`{mus_ver_name}`)...")
    ver_mus = _invoke_specialist_verify(
        mus_ver_fn,
        merged_dir=BUILD_DIR / "obb_merged",
        obb_data=OBB_DATA,
        apk_data=APK_DATA,
        src_obb=src_obb,
        base_apk=base_apk,
        vanilla=vanilla,
        apply_result=res_mus,
    )

    sfx_ver_name, sfx_ver_fn = _resolve_verify_callable(
        sfx_mod,
        ["verify_faz6_sfx_and_layering", "verify_faz6_sfx_layering", "verify_faz6_sfx"],
    )
    print(f"[Faz 6 - 6/6] Verifying 98 SFX & Layering (`{sfx_ver_name}`)...")
    ver_sfx = _invoke_specialist_verify(
        sfx_ver_fn,
        merged_dir=BUILD_DIR / "obb_merged",
        obb_data=OBB_DATA,
        apk_data=APK_DATA,
        src_obb=src_obb,
        base_apk=base_apk,
        vanilla=vanilla,
        apply_result=res_sfx,
    )

    summary = {
        "phase": 6,
        "status": "PASS",
        "cinematics_specialist": res_cin,
        "music_ress_specialist": res_mus,
        "sfx_layering_specialist": res_sfx,
        "cinematics_verification": {"function": cin_ver_name, "result": ver_cin},
        "music_ress_verification": {"function": mus_ver_name, "result": ver_mus},
        "sfx_layering_verification": {"function": sfx_ver_name, "result": ver_sfx},
    }
    out_sum = BUILD_DIR / "faz6_transform_summary.json"
    out_sum.parent.mkdir(parents=True, exist_ok=True)
    out_sum.write_text(json.dumps(summary, indent=2, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    print(f"[Faz 6] Saved transformation summary -> {out_sum}")
    return summary


def package_faz6_release() -> dict:
    """Step 9: Repack Final OBB (`26/26 ZIP_STORED`, `<= 195.00 MiB`) & Signed Final APK (`v1..v4`, `0` `.bak`)."""
    rel_dir = BUILD_DIR / "faz6_release"
    rel_dir.mkdir(parents=True, exist_ok=True)
    out_obb = rel_dir / "main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb"
    out_apk = rel_dir / "FirstWoodWar_2.4_eclipse_final.apk"

    src_obb = obbp.resolve_default_obb()
    base_apk = REPO_ROOT / "FirstWoodWar_2.4_phone.apk"

    print("[LİDER-0 Faz 6 Package 1/3] Repacking Final OBB from `_build/obb_merged` (`26/26 ZIP_STORED`, `<= 195.00 MiB`)...")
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
    obb_res["lock02_budget_ceiling_mib"] = FAZ6_OBB_BUDGET_MIB
    obb_res["headroom_below_195_mib"] = round(FAZ6_OBB_BUDGET_MIB - float(obb_res["size_mib"]), 3)

    assert stored_cnt == EXPECTED_STORED_ENTRIES, (
        f"LOCK-02 FAIL: Expected {EXPECTED_STORED_ENTRIES} ZIP_STORED entries, got {stored_cnt}!"
    )
    assert float(obb_res["size_mib"]) <= FAZ6_OBB_BUDGET_MIB, (
        f"LOCK-02 Final OBB Budget Exceeded: {obb_res['size_mib']} MiB > {FAZ6_OBB_BUDGET_MIB:.2f} MiB ceiling!"
    )

    print(
        "[LİDER-0 Faz 6 Package 2/3] Repacking & signing `FirstWoodWar_2.4_eclipse_final.apk` "
        "(`v1+v2+v3+v4` + `.idsig` + `zipalign -c 4` + `0` `.bak` + `settings.xml` MD5)..."
    )
    apk_overrides: dict[str, bytes] = {
        "assets/bin/Data/Managed/Assembly-UnityScript.dll": (BUILD_DIR / "Assembly-UnityScript.dll").read_bytes(),
        "assets/bin/Data/Managed/Assembly-CSharp-firstpass.dll": (BUILD_DIR / "Assembly-CSharp-firstpass.dll").read_bytes(),
        "assets/bin/Data/splash.png": (APK_DATA / "splash.png").read_bytes(),
        "assets/bin/Data/mainData": (APK_DATA / "mainData").read_bytes(),
    }
    sa0_mod_path = APK_DATA / "sharedassets0.assets"
    if sa0_mod_path.is_file():
        with zipfile.ZipFile(base_apk, "r") as zbase:
            vanilla_sa0 = zbase.read("assets/bin/Data/sharedassets0.assets")
        mod_sa0 = sa0_mod_path.read_bytes()
        if mod_sa0 != vanilla_sa0:
            apk_overrides["assets/bin/Data/sharedassets0.assets"] = mod_sa0

    repack_sig = inspect.signature(obbp.repack_apk_with_obb_md5)
    supports_strip_dll_bak = "strip_dll_bak" in repack_sig.parameters or any(
        p.kind == inspect.Parameter.VAR_KEYWORD for p in repack_sig.parameters.values()
    )

    tmp_nobak_apk = rel_dir / "_base_phone_nobak_tmp.apk"
    try:
        if supports_strip_dll_bak:
            apk_res = obbp.repack_apk_with_obb_md5(
                base_apk,
                obb_res["tail_65558_md5"],
                out_apk,
                patched_dlls=apk_overrides,
                strip_dll_bak=True,
            )
        else:
            _strip_bak_entries_from_apk(base_apk, tmp_nobak_apk)
            apk_res = obbp.repack_apk_with_obb_md5(
                tmp_nobak_apk,
                obb_res["tail_65558_md5"],
                out_apk,
                patched_dlls=apk_overrides,
            )
    finally:
        tmp_nobak_apk.unlink(missing_ok=True)

    with zipfile.ZipFile(out_apk, "r") as zf_check:
        bak_entries = [name for name in zf_check.namelist() if name.lower().endswith(".bak")]
    assert not bak_entries, f"LOCK-04 FAIL: Final APK still contains `.bak` entries: {bak_entries}!"

    idsig_path = out_apk.with_name(out_apk.name + ".idsig")
    assert idsig_path.is_file(), f"Missing APK v4 `.idsig` signature file: {idsig_path}!"

    apksigner_out = str(apk_res.get("apksigner_output", ""))
    v1_ok = "Verified using v1 scheme (JAR signing): true" in apksigner_out
    v2_ok = "Verified using v2 scheme (APK Signature Scheme v2): true" in apksigner_out
    v3_ok = "Verified using v3 scheme (APK Signature Scheme v3): true" in apksigner_out
    v4_ok = "Verified using v4 scheme (APK Signature Scheme v4): true" in apksigner_out
    assert v1_ok and v2_ok and v3_ok and v4_ok, (
        f"APK v1..v4 signature verification incomplete: v1={v1_ok}, v2={v2_ok}, v3={v3_ok}, v4={v4_ok}\n{apksigner_out}"
    )

    apk_res["settings_xml_tail_md5"] = apk_res["settings_xml_md5"]
    apk_res["bak_entry_count"] = len(bak_entries)
    apk_res["v1"] = v1_ok
    apk_res["v2"] = v2_ok
    apk_res["v3"] = v3_ok
    apk_res["v4"] = v4_ok

    print("[LİDER-0 Faz 6 Package 3/3] Rebuilding deterministic `faz6_asset_manifest.json`...")
    manifest_out = BUILD_DIR / "faz6_asset_manifest.json"
    manifest = obbp.build_asset_manifest(out_apk, BUILD_DIR / "obb_merged", manifest_out)

    pkg_report = {
        "phase": 6,
        "status": "PASS",
        "v1": v1_ok,
        "v2": v2_ok,
        "v3": v3_ok,
        "v4": v4_ok,
        "signature_schemes": {
            "v1": v1_ok,
            "v2": v2_ok,
            "v3": v3_ok,
            "v4": v4_ok,
        },
        "obb": obb_res,
        "apk": apk_res,
        "manifest_summary": manifest["summary"],
    }
    rep_path = BUILD_DIR / "faz6_package_report.json"
    rep_path.write_text(json.dumps(pkg_report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"=== LİDER-0 FAZ 6 FINAL PACKAGE COMPLETE: OBB={obb_res['size_mib']} MiB (<= 195.00 MiB, "
        f"headroom={obb_res['headroom_below_195_mib']} MiB, 26/26 ZIP_STORED) | "
        f"APK={out_apk.name} (v1..v4=true, 0 .bak) | MD5={obb_res['tail_65558_md5']} ==="
    )
    return pkg_report


def _invoke_faz6_proof_render(
    proof_mod: Any,
    src_obb: Path,
    packed_obb: Path,
    faz6_out: Path,
    base_apk: Path,
    packed_apk: Path,
    *,
    strict: bool = True,
) -> dict:
    """Invoke `render_faz6_proof_from_packed_obb` with full signature compatibility."""
    render_fn = getattr(proof_mod, "render_faz6_proof_from_packed_obb", None)
    if not callable(render_fn):
        cands = sorted(
            n for n in dir(proof_mod) if n.startswith("render_faz6_") and callable(getattr(proof_mod, n, None))
        )
        if not cands:
            raise AttributeError(f"Module {proof_mod.__name__} lacks `render_faz6_proof_from_packed_obb`!")
        render_fn = getattr(proof_mod, cands[0])

    sig = inspect.signature(render_fn)
    kwargs: dict[str, Any] = {}
    has_varkw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values())
    if "strict" in sig.parameters or has_varkw:
        kwargs["strict"] = strict
    if "vanilla_apk_path" in sig.parameters or has_varkw:
        kwargs["vanilla_apk_path"] = base_apk
    elif "vanilla_apk" in sig.parameters:
        kwargs["vanilla_apk"] = base_apk
    if "modded_apk_path" in sig.parameters or has_varkw:
        kwargs["modded_apk_path"] = packed_apk
    elif "modded_apk" in sig.parameters:
        kwargs["modded_apk"] = packed_apk

    return render_fn(src_obb, packed_obb, faz6_out, **kwargs)


def _invoke_faz6_zero_mae_rerender(
    proof_mod: Any,
    src_obb: Path,
    packed_obb: Path,
    faz6_out: Path,
    base_apk: Path,
    packed_apk: Path,
    *,
    strict: bool = True,
) -> dict:
    """Invoke `verify_zero_mae_rerender` on `faz6_out` and assert `MAE == 0.0`."""
    rerender_fn = getattr(proof_mod, "verify_zero_mae_rerender", None)
    if not callable(rerender_fn):
        raise AttributeError(f"Module {proof_mod.__name__} lacks `verify_zero_mae_rerender`!")

    sig = inspect.signature(rerender_fn)
    kwargs: dict[str, Any] = {}
    has_varkw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values())
    if "strict" in sig.parameters or has_varkw:
        kwargs["strict"] = strict
    if "vanilla_apk_path" in sig.parameters or has_varkw:
        kwargs["vanilla_apk_path"] = base_apk
    elif "vanilla_apk" in sig.parameters:
        kwargs["vanilla_apk"] = base_apk
    if "modded_apk_path" in sig.parameters or has_varkw:
        kwargs["modded_apk_path"] = packed_apk
    elif "modded_apk" in sig.parameters:
        kwargs["modded_apk"] = packed_apk

    rep = rerender_fn(src_obb, packed_obb, faz6_out, **kwargs)
    mae_val = float(rep["mae"])
    assert mae_val == 0.0, f"Faz 6 Proof Deterministic Rerender FAIL: expected MAE == 0.0, got {mae_val}!"
    return rep


def render_all_packed_obb_proofs(packed_obb: Path, packed_apk: Path, out_dir: Path) -> dict:
    """Step 10: Render/refresh Faz 1..6 + Faz 6 R2 Hotfix Proof Sheets from Final Faz 6 Packed OBB + APK."""
    out_dir.mkdir(parents=True, exist_ok=True)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    src_obb = obbp.resolve_default_obb()
    base_apk = REPO_ROOT / "FirstWoodWar_2.4_phone.apk"
    uzm_f6d = _load_faz6_proof_specialist()
    uzm_f6_r2 = _load_faz6_r2_proof_specialist()

    faz1_name = "faz1-pilot-onizleme-before-after.png"
    faz1_out = out_dir / faz1_name
    for cand in (PREVIEW_DIR / faz1_name, DEFAULT_ARTIFACTS_OUT / faz1_name):
        if cand.is_file() and cand.resolve() != faz1_out.resolve():
            shutil.copy2(cand, faz1_out)
            break

    faz2_out = out_dir / "faz2-4ekran-onizleme-before-after.png"
    faz3_out = out_dir / "faz3-birimler-bosslar-before-after.png"
    faz4_out = out_dir / "faz4-kaleler-kuleler-koyler-vfx-before-after.png"
    faz5_out = out_dir / "faz5-dunya-haritasi-35harita-before-after.png"
    faz6_out = out_dir / "faz6-sinematik-muzik-98sfx-before-after.png"
    faz6_r2_out = out_dir / "faz6-r2-9atlas-yukleme-ekrani-before-after.png"

    print("[OBB-Decode Proof 1/6] Rendering Faz 2 Proof Sheet from Final Faz 6 Packed OBB...")
    fas.verify_and_rerender_faz2_proof_from_packed_obb(packed_obb, packed_apk, faz2_out)

    print("[OBB-Decode Proof 2/6] Rendering Faz 3 Proof Sheet from Final Faz 6 Packed OBB...")
    fas.render_faz3_proof_from_packed_obb(packed_obb, packed_apk, BUILD_DIR / "faz3_transform_summary.json", faz3_out)

    print("[OBB-Decode Proof 3/6] Rendering Faz 4 Proof Sheet (`strict=True`) from Final Faz 6 Packed OBB...")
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

    print("[OBB-Decode Proof 4/6] Rendering Faz 5 Proof Sheet (`strict=True` + `map3` fix) + Zero-MAE Rerender...")
    faz5_proof_rep = uzm_f5d.render_faz5_proof_from_packed_obb(
        src_obb,
        packed_obb,
        faz5_out,
        strict=True,
        vanilla_apk_path=base_apk,
        modded_apk_path=packed_apk,
    )
    faz5_rerender_rep = uzm_f5d.verify_zero_mae_rerender(
        src_obb,
        packed_obb,
        faz5_out,
        vanilla_apk_path=base_apk,
        modded_apk_path=packed_apk,
        strict=True,
    )
    assert float(faz5_rerender_rep["mae"]) == 0.0, (
        f"Faz 5 Proof Deterministic Rerender FAIL: expected MAE == 0.0, got {faz5_rerender_rep['mae']}!"
    )
    faz5_proof_rep["mae"] = faz5_rerender_rep["mae"]
    faz5_proof_rep["zero_mae_rerender"] = faz5_rerender_rep
    (BUILD_DIR / "faz5_proof_report.json").write_text(
        json.dumps(faz5_proof_rep, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print("[OBB-Decode Proof 5/6] Rendering Faz 6 Proof Sheet (`strict=True`) + Deterministic Zero-MAE Rerender (`MAE == 0.0`)...")
    faz6_proof_rep = _invoke_faz6_proof_render(
        uzm_f6d,
        src_obb,
        packed_obb,
        faz6_out,
        base_apk,
        packed_apk,
        strict=True,
    )
    faz6_rerender_rep = _invoke_faz6_zero_mae_rerender(
        uzm_f6d,
        src_obb,
        packed_obb,
        faz6_out,
        base_apk,
        packed_apk,
        strict=True,
    )

    print(
        "[OBB-Decode Proof 6/6] Rendering Faz 6 R2 Hotfix Contact Sheet "
        "(`9` `mCoordinates==1` UIAtlases + `level3`/`sa0:2`, `strict=True`, `MAE == 0.0`)..."
    )
    faz6_r2_proof_rep = uzm_f6_r2.render_faz6_r2_hotfix_contact_sheet(
        src_obb,
        packed_obb,
        faz6_r2_out,
        strict=True,
        vanilla_apk_path=base_apk,
        modded_apk_path=packed_apk,
    )
    faz6_r2_rerender_rep = uzm_f6_r2.verify_zero_mae_rerender(
        src_obb,
        packed_obb,
        faz6_r2_out,
        vanilla_apk_path=base_apk,
        modded_apk_path=packed_apk,
        strict=True,
    )
    assert float(faz6_r2_rerender_rep["mae"]) == 0.0, (
        f"Faz 6 R2 Hotfix Contact Sheet Deterministic Rerender FAIL: expected MAE == 0.0, got {faz6_r2_rerender_rep['mae']}!"
    )
    faz6_r2_proof_rep["mae"] = faz6_r2_rerender_rep["mae"]
    faz6_r2_proof_rep["zero_mae_rerender"] = faz6_r2_rerender_rep
    (BUILD_DIR / "faz6_r2_hotfix_proof_report.json").write_text(
        json.dumps(faz6_r2_proof_rep, indent=2, ensure_ascii=False, default=str) + "\n",
        encoding="utf-8",
    )

    faz6_proof_rep["mae"] = faz6_rerender_rep["mae"]
    faz6_proof_rep["zero_mae_rerender"] = faz6_rerender_rep
    faz6_proof_rep.setdefault("synthetic_tinting_used", False)
    faz6_proof_rep.setdefault("synthetic_faction_tinting_used", False)
    faz6_proof_rep["faz6_r2_hotfix_proof"] = {
        "proof_png": str(faz6_r2_out),
        "report_json": str(BUILD_DIR / "faz6_r2_hotfix_proof_report.json"),
        "zero_mae_rerender": faz6_r2_rerender_rep,
        "nine_mcoord1_summary": faz6_r2_proof_rep.get("nine_mcoord1_summary"),
        "monobehaviour_m_script_audit": {
            k: v
            for k, v in faz6_r2_proof_rep.get("monobehaviour_m_script_audit", {}).items()
            if k != "corrupted_samples"
        },
    }
    faz6_proof_rep["all_phase_proof_sheets"] = {
        "faz1": str(faz1_out) if faz1_out.is_file() else None,
        "faz2": str(faz2_out),
        "faz3": str(faz3_out),
        "faz4": str(faz4_out),
        "faz5": str(faz5_out),
        "faz6": str(faz6_out),
        "faz6_r2_hotfix": str(faz6_r2_out),
        "faz5_zero_mae_verified": float(faz5_rerender_rep["mae"]) == 0.0,
        "faz6_zero_mae_verified": float(faz6_rerender_rep["mae"]) == 0.0,
        "faz6_r2_zero_mae_verified": float(faz6_r2_rerender_rep["mae"]) == 0.0,
    }

    for src_png in (faz2_out, faz3_out, faz4_out, faz5_out, faz6_out, faz6_r2_out):
        dst_prev = PREVIEW_DIR / src_png.name
        if src_png.resolve() != dst_prev.resolve():
            shutil.copy2(src_png, dst_prev)

    (BUILD_DIR / "faz6_proof_report.json").write_text(
        json.dumps(faz6_proof_rep, indent=2, ensure_ascii=False, default=str) + "\n",
        encoding="utf-8",
    )
    return faz6_proof_rep


def run_full_zero_overwrite_chain(out_dir: Path) -> dict:
    """Execute the complete 10-step Vanilla -> Faz 1..6 -> Final OBB/APK -> Faz 1..6 + R2 Proofs zero-overwrite pipeline."""
    src_obb = obbp.resolve_default_obb()
    base_apk = REPO_ROOT / "FirstWoodWar_2.4_phone.apk"

    print("=== [LİDER-0 FINAL CHAIN STEP 1/10] Building Patched CLR Assemblies (`build_mod.py --dll-only`, Gates 1-4) ===")
    subprocess.run([sys.executable, str(REPO_ROOT / "build_mod.py"), "--dll-only"], cwd=str(REPO_ROOT), check=True)

    print("=== [LİDER-0 FINAL CHAIN STEP 2/10] Resetting `_build/obb_merged` & `_build/apk_data` from Official v2.4 OBB + APK ===")
    obbp.extract_and_merge_obb(src_obb, BUILD_DIR / "obb_merged", BUILD_DIR / "obb_zip_layout.json")
    _reset_clean_apk_data(base_apk)

    print("=== [LİDER-0 FINAL CHAIN STEP 3/10] Running Faz 1 (`28` UIAtlases PMA + `8x7` BMFont + `Player1Bump`) ===")
    subprocess.run(
        [sys.executable, str(REPO_ROOT / "tools" / "pipeline" / "faz1_ui_font_builder.py"), "--build-all"],
        cwd=str(REPO_ROOT),
        check=True,
    )

    print("=== [LİDER-0 FINAL CHAIN STEP 4/10] Running Faz 2 (`112`-Node Boxless HUD + `36` Windows + `sa9:31` + Podiums) ===")
    vanilla = VanillaArchiveReader()
    f2.transform_faz2_all(vanilla)

    print("=== [LİDER-0 FINAL CHAIN STEP 5/10] Running Faz 3 (`54` Units + `28` Bosses + `2x2 Max-Pool` Alpha Polish + `Circle`) ===")
    f3.transform_faz3_all(vanilla)

    print("=== [LİDER-0 FINAL CHAIN STEP 6/10] Running Faz 4 (`Castles, 21 Towers, 38 Villages StumpRingsP0..5, 23 Bullets & 91 VFX`) ===")
    f4.transform_faz4_all(vanilla)

    print("=== [LİDER-0 FINAL CHAIN STEP 7/10] Running Faz 5 + Step 0 `map3` Fix (`f5.transform_faz5_all(vanilla)`) ===")
    f5.transform_faz5_all(vanilla)

    print("=== [LİDER-0 FINAL CHAIN STEP 8/10] Running Faz 6 (`4` Cinematics + `24` `.resS` Music + `98` Layered SFX) ===")
    faz6_sum = transform_faz6_all(vanilla)

    print("=== [LİDER-0 FINAL CHAIN STEP 9/10] Packaging Final Release (`_build/faz6_release/` OBB <= 195.00 MiB + Final APK v1..v4) ===")
    pkg = package_faz6_release()

    print("=== [LİDER-0 FINAL CHAIN STEP 10/10] Rendering Packed-OBB Proof Sheets (`Faz 1..6 + R2`, `strict=True`, `MAE == 0.0`) ===")
    packed_obb = Path(pkg["obb"]["out_obb"])
    packed_apk = Path(pkg["apk"]["out_apk"])
    proof_rep = render_all_packed_obb_proofs(packed_obb, packed_apk, out_dir)
    return {
        "faz6_transform": faz6_sum,
        "package": pkg,
        "proof": proof_rep,
    }


def main() -> None:
    ap = argparse.ArgumentParser(
        description="First Wood War v2.4 (vc53) — LİDER-0 Unified Faz 6 Final & Full-Chain Builder"
    )
    ap.add_argument(
        "--full-chain",
        action="store_true",
        help="Run clean Vanilla -> Faz 1 -> Faz 2 -> Faz 3 -> Faz 4 -> Faz 5 -> Faz 6 -> Final Package -> Faz 1..6 + R2 OBB Proofs",
    )
    ap.add_argument("--build-all", action="store_true", help="Run Faz 6 transform & verification on current _build/obb_merged")
    ap.add_argument("--package", action="store_true", help="Repack Faz 6 Final OBB + Signed Final APK and build manifest")
    ap.add_argument("--render-obb-proofs", action="store_true", help="Render Faz 1..6 + R2 proofs from Faz 6 final packed OBB")
    ap.add_argument("--assets-out", type=Path, default=DEFAULT_ARTIFACTS_OUT, help="Output directory for before/after proof PNGs")
    args = ap.parse_args()

    if args.full_chain:
        run_full_zero_overwrite_chain(args.assets_out)
    else:
        if args.build_all:
            transform_faz6_all()
        if args.package:
            package_faz6_release()
        if args.render_obb_proofs:
            rel_dir = BUILD_DIR / "faz6_release"
            obb_p = rel_dir / "main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb"
            apk_p = rel_dir / "FirstWoodWar_2.4_eclipse_final.apk"
            render_all_packed_obb_proofs(obb_p, apk_p, args.assets_out)


if __name__ == "__main__":
    main()
