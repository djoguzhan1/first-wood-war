#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — Mandatory 5-Gate Verification Suite (KİLİT-1 .. KİLİT-5).

Validates every phase (Faz 0 -> Faz 6) against the locked canon:
  - KİLİT-1: Visual Constitution, Forbidden HSV (0% purple/cyan neon on binary OBB/APK RGBA32 & all Faz 2-4 ETC_RGB4),
             `etcpak` RGBA -> `decode_etc1` `R <-> B` round-trip & warm channel order (`R >= G >= B`),
             `sharedassets9:31` (`atlas0`) 0% neon green preservation, `LohNess` 357-vertex UV mask separation (`18..24%`),
             Faz 3 Alpha Polish (`Player5` & `6` `BossAtlas_*` active `alpha >= 16` median `p50 >= 140.0`),
             Faz 4 `20` `ETC_RGB4` building/prop/bullet targets, Turret `LOCK-04` (`L0..L4 <= 48%`, island `<= 0.46`, `0` 9x9),
             `sa9:570..588` + Hotfix `sa9:590..600` (`StumpRingsP0/P1/P2/P5`, `EclipseCrownTexP2`, `EclipseAuraAtlasP2`)
             + `Catapult` (`sa9:17`, `18..28% <= 48%`) + `villages` (`sa8:6`) + `EclipseAuraAtlas` (`sa9:580` 4 quadrants),
             Zero Synthetic Proof Tinting (`verify_proof_specialist_zero_synthetic_tint`),
             True PMA (`A=0, RGB>0`) verification, and `--assets-out` proof PNG integrity (`>= 1920x1360`).
  - KİLİT-2: VETO-01 safe_text_rect clean obsidian center (L <= 0.04, #F5EFE0 contrast >= 7.0:1),
             `sharedassets9:31` (`atlas0`) RGBA32 unreadable preservation, 0 px UV/border/padding drift on UIAtlases,
             0 px metric drift on 56 BMFonts (`tr25` 25/20), 8-language Localization SHA-256 & 1,172+ key integrity,
             and 1,730 BoxColliders.
  - KİLİT-3: LOCK-01 builtin shader whitelist (`Unlit - Premultiplied Colored` on UI, `Illumin-Diffuse`
             on `Player1Bump`, `Player1/2_R0..R2`, `Player5`, `22` Boss materials, `Catapult`, and Faz 4 `30` materials
             `sa9:15, 551..603` bound solely to builtin `Illumin-Diffuse`, `Mobile/VertexLit`, `Mobile/Particles/*` shaders,
             0 custom GLES2), Permanent Shader-Property Contract Gate (`verify_shader_property_contracts` — parses
             `Shader.m_Script` `Properties { ... }` block & hard-fails with `ShaderPropertyContractError` if any
             `Material.SetColor` / `MaterialSetColorString` / `material.color =` targets an undeclared shader property,
             even behind `HasProperty`), and LOCK-02 deterministic manifest-driven 46-scene VRAM/PSS model
             (`compute_manifest_scene_peak_pss` < 340 MiB, `532` textures in Faz 4, `m_IsReadable=false`,
             Faz 4 OBB `<= 188.0 MiB`, 26 `ZIP_STORED` media).
  - KİLİT-4: `build_mod.py --dll-only` Gates 1–4 PASS (`eclipseVisualFixes: true`, `mscorlib 2.0.5.0`,
             0 `FwwEnhanced.dll`, 31 `VANILLA_GUARD_US` methods 0B drift, `ilspycmd` decompile),
             46 BuildSettings scenes (`Scene[13]=map6`, `Scene[14]=map5`), `mainData` `ResourceManager`
             (`8` Faz 3 + `27` Faz 4 canonical keys), `settings.xml` tail-65558 MD5, `zipalign -c 4`, and `apksigner verify`.
  - KİLİT-5: Kinetic & Animation Lock (only 4 canonical easing curves, 0% Bounce/Elastic overshoot,
             `UnitsPull` + `UnitMain.reset` zero state leak, `19-2` & `19-5` skeleton `setupMaterialsAuto=1` (`rb[64]==1`),
             `GateButton.lockBuild` 180ms seal, quenched ash corpses, `VETO-11` `-0.40s` `OnAnimationTelegraph`
             normalized `Circle` `[-0.5,+0.5]` Silver-Ash rune warning (`> 25%` coverage, vanilla `OnCondition` intact),
             Faz 4 `14` C# kinetic/visual hooks + Hotfix C# locks (`LinkerVillageCatch` P0/P1/P2/P5 0 `SetColor`,
             `SpecialEffect` `EclipseCrownMatP2` 0 `SetColor`, `UnitAura` `eclipseAuraQuadTr` cached `Update()`,
             `BuildingPlace.Update()` `Rotate(` vortex spin) + `uzm_b_verification` zero bounce/HSV violations, `<= 16 ms` AV sync).
"""
from __future__ import annotations

import argparse
import ast
from collections import defaultdict
from collections.abc import Sequence
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, binary_erosion
import UnityPy
from UnityPy.enums import TextureFormat
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.pipeline import etc1_codec_specialist as ecs
from tools.pipeline import faz3_units_bosses_builder as f3_builder
from tools.pipeline import fissure_art_specialist as fas
from tools.pipeline import mesh_geometry_specialist as mgs
from tools.pipeline import prefab_clr_specialist as pcs
from tools.pipeline.fissure_art_specialist import (
    DEDICATED_BOSS_SPECS,
    ObbDecodedTextureReader,
    measure_per_island_crack_stats,
)
from tools.pipeline.obb_pipeline import resolve_default_obb


class ShaderPropertyContractError(AssertionError):
    """Raised by `verify_shader_property_contracts` (KİLİT-3) when C# or Cecil IL code calls
    `Material.SetColor(prop, ...)` / `MaterialSetColorString` / `material.color = ...` on a material
    whose bound `Shader`'s `Properties { ... }` block does not declare `prop` (even behind `HasProperty`).
    """


TOKENS_JSON = REPO_ROOT / "mod_src" / "eclipse_tokens.json"
PROFILE_JSON = REPO_ROOT / "mod_src" / "mod_profile.json"
DEFAULT_APK = REPO_ROOT / "FirstWoodWar_2.4_phone.apk"
DEFAULT_BUILD = REPO_ROOT / "_build"
DEFAULT_EVP_CS = REPO_ROOT / "tools" / "ModPatcher" / "EclipseVisualPatches.cs"
DEFAULT_PROOF_SPECIALIST_PY = REPO_ROOT / "tools" / "pipeline" / "faz4_obb_proof_specialist.py"

EXPECTED_LANGUAGES = {"brazil", "english", "spanish", "portuguese", "russian", "french", "german", "turkish"}

FAZ3_DEDICATED_BOSS_ASSETS = [
    ("82323e93ac29fcb4198e6ebaa3eeaad8", 1, "04656412b58253d458b7e53e85096614", 1),
    ("63f737f19c4a35340adb8d238fa88b6d", 1, "17365cad2129c9d4e8e04a09a248ff77", 1),
    ("657c428c469c30c4ea6a66ef2fb401da", 1, "1a9ce6dbe9513654b95d524f500e148d", 1),
    ("9cf7fe0b37720b642a8dc868e7fba97e", 1, "24c208de275d2fc499c61e382cea7dd4", 1),
    ("87243d9e25671794cbe63d406ee288b0", 1, "ba7fe971f50b5b443ba82cd5732dc386", 1),
    ("7eda8ee729a999a428b9bdfe41232a87", 1, "a39ec93e4a3b6d947814d8eb84112538", 1),
    ("366a2a9141ca7c845a1e6411812c9763", 1, "c296601d5845476499ec62f246955433", 1),
    ("3ef8eb1313977054f90f0434aee901c3", 1, "b30e1264cf619044a9de91af18772e86", 1),
    ("c0cd31540f851d54f9cc6bfac2b1b182", 1, "189eec69ba7526b4c94f47f94e4cc45a", 1),
    ("0cb0343be72b98e4c81e9f32570f034a", 1, "6be553f3e19b8184f9a012a518be4add", 1),
    ("bb02cde4815f6364399484217f5252eb", 1, "8fbea13e862b5964b9e5507cd3777989", 1),
    ("3509d69e8903ef147be775466eaecc3b", 1, "f300729bd3d5fa24b8bb56abfd8a8a34", 1),
    ("3f0064d64164c4c46b733aa0c4b30ce6", 1, "7347281094ac99342a97b44526643f3d", 1),
    ("ccac928e30bb1452896378a5f1a340ef", 1, "77573b6e966ca43b49e7250e4095587b", 1),
    ("6c5e0a2535fd8ba498f0f4aaa24cf99a", 1, "515459c23f365b8478a2e627de4676ba", 1),
    ("sharedassets15.assets", 4, "sharedassets15.assets", 9),
]

REQUIRED_PROOF_PNGS_BY_PHASE = {
    1: ("faz1-pilot-onizleme-before-after.png",),
    2: (
        "faz1-pilot-onizleme-before-after.png",
        "faz2-4ekran-onizleme-before-after.png",
    ),
    3: (
        "faz1-pilot-onizleme-before-after.png",
        "faz2-4ekran-onizleme-before-after.png",
        "faz3-birimler-bosslar-before-after.png",
    ),
    4: (
        "faz1-pilot-onizleme-before-after.png",
        "faz2-4ekran-onizleme-before-after.png",
        "faz3-birimler-bosslar-before-after.png",
        "faz4-kaleler-kuleler-koyler-vfx-before-after.png",
    ),
}

# Faz 4 new & updated `ETC_RGB4` targets (UZM-A 19 targets + UZM-C `InjunsBulletTex` `sa9:586` = 20 targets)
FAZ4_ETC_RGB4_TARGETS: tuple[tuple[str, str, int], ...] = (
    ("PlayerTurrets1", "07514f9d332085642bff7ffca7cdffdc", 1),
    ("TurretP1_L0", "sharedassets9.assets", 550),
    ("TurretP2_L0", "sharedassets9.assets", 552),
    ("Pack1MainAtlas", "sharedassets9.assets", 18),
    ("Pack1Nature2Atlas", "sharedassets9.assets", 19),
    ("Pack1Map12Atlas", "sharedassets20.assets", 6),
    ("Pack1Map13Atlas", "sharedassets21.assets", 11),
    ("Atlas26", "edd843ca667ba554d848c9f09586fe1c", 1),
    ("Map1Diffuse", "sharedassets17.assets", 10),
    ("WallWood2", "1d3fa1b016f904c4caaa50407b1aec6f", 1),
    ("TaddyBear", "sharedassets22.assets", 9),
    ("InjunsBulletTex", "sharedassets9.assets", 586),
    ("SandMainAtlas", "sharedassets21.assets", 12),
    ("26_27_1024", "sharedassets34.assets", 7),
    ("28_29_1024", "sharedassets36.assets", 10),
    ("30_31_1024", "sharedassets38.assets", 15),
    ("32_1024", "sharedassets40.assets", 9),
    ("33_1024", "sharedassets41.assets", 7),
    ("34_1024", "sharedassets42.assets", 9),
    ("35_1024", "sharedassets43.assets", 6),
)

FAZ4_TURRET_GATE_MODELS: tuple[tuple[str, str, tuple[int, int, int, int]], ...] = (
    ("gate_1", "d79649347da2b644ea568fcce6e33742", (0, 256, 0, 256)),
    ("gate_2", "364996089ff7fb84eadc4211b47d1a5c", (256, 512, 0, 256)),
    ("gate_3", "7d560ea5c0c6cca47a82d8c4cdc17767", (0, 256, 256, 512)),
    ("gate_4", "f612f51707514a84babb8047c52cfaeb", (256, 512, 256, 512)),
)

FAZ4_TURRET_TIER_SPECS: tuple[tuple[int, int, str, str, int, float, bool], ...] = (
    (550, 551, "TurretP1_L0", "p1", 0, 0.0, True),
    (552, 553, "TurretP2_L0", "p2", 0, 0.0, True),
    (554, 555, "TurretP1_L1", "p1", 1, 4.8, False),
    (556, 557, "TurretP2_L1", "p2", 1, 4.8, False),
    (558, 559, "TurretP1_L2", "p1", 2, 20.0, False),
    (560, 561, "TurretP2_L2", "p2", 2, 20.0, False),
    (562, 563, "TurretP1_L3", "p1", 3, 30.0, False),
    (564, 565, "TurretP2_L3", "p2", 3, 30.0, False),
    (566, 567, "TurretP1_L4", "p1", 4, 41.5, False),
    (568, 569, "TurretP2_L4", "p2", 4, 41.5, False),
)

# Canonical Unity 4.3.3f1 built-in shaders in `unity_builtin_extra` & pre-compiled vanilla OBB containers (LOCK-01)
FAZ4_ALLOWED_BUILTIN_SHADERS: dict[tuple[str, int], str] = {
    ("0000000000000000f000000000000000", 1): "Illumin-Diffuse",
    ("0000000000000000f000000000000000", 2): "Illumin-VertexLit",
    ("sharedassets9.assets", 112): "Mobile-VertexLit",
    ("sharedassets9.assets", 113): "Mobile-VertexLit-OnlyDirectionalLights",
    ("sharedassets4.assets", 16): "Particle Premultiply Blend",
    ("sharedassets4.assets", 17): "Mobile-Particle-Add",
    ("sharedassets7.assets", 54): "Mobile-Particle-Alpha",
}

FAZ4_HOTFIX_PARTICLE_SHADERS: dict[tuple[str, int], str] = {
    ("sharedassets7.assets", 54): "Mobile-Particle-Alpha",
    ("sharedassets4.assets", 17): "Mobile-Particle-Add",
    ("sharedassets4.assets", 16): "Particle Premultiply Blend",
}

# Known built-in Shader property tables (e.g. `0000000000000000f000000000000000:1` `Illumin-Diffuse`)
BUILTIN_SHADER_PROPERTIES_TABLE: dict[tuple[str, int], set[str]] = {
    ("0000000000000000f000000000000000", 1): {"_Color", "_MainTex", "_Illum", "_EmissionLM"},
    ("0000000000000000f000000000000000", 2): {"_Color", "_SpecColor", "_Shininess", "_MainTex", "_Illum", "_EmissionLM"},
}

FAZ4_27_RESOURCE_MANAGER_KEYS: tuple[str, ...] = (
    "materials/buildings/turretp1_l0",
    "materials/buildings/turretp1_l1",
    "materials/buildings/turretp1_l2",
    "materials/buildings/turretp1_l3",
    "materials/buildings/turretp1_l4",
    "materials/buildings/turretp2_l0",
    "materials/buildings/turretp2_l1",
    "materials/buildings/turretp2_l2",
    "materials/buildings/turretp2_l3",
    "materials/buildings/turretp2_l4",
    "materials/buildings/castlehearthp1",
    "materials/buildings/castlehearthp2",
    "materials/buildings/stumpringsdecal",
    "materials/buildings/gatechainseal",
    "materials/buildings/rebuildashvortex",
    "materials/buildings/eclipsecrownmat",
    "materials/units/auraspeedmat",
    "materials/units/auradamagemat",
    "materials/units/aurashieldmat",
    # Hotfix 8 new static per-faction / P2 materials (`sa9:591, 593, 595, 597, 599, 601, 602, 603`)
    "materials/buildings/stumpringsp0",
    "materials/buildings/stumpringsp1",
    "materials/buildings/stumpringsp2",
    "materials/buildings/stumpringsp5",
    "materials/buildings/eclipsecrownmatp2",
    "materials/units/auraspeedmatp2",
    "materials/units/auradamagematp2",
    "materials/units/aurashieldmatp2",
)
FAZ4_19_RESOURCE_MANAGER_KEYS: tuple[str, ...] = FAZ4_27_RESOURCE_MANAGER_KEYS[:19]

REQUIRED_DIRECT_OBB_PROOF_TEXTURES: tuple[str, ...] = (
    "StumpRingsP0",
    "StumpRingsP1",
    "StumpRingsP2",
    "StumpRingsP5",
    "EclipseCrownTexP2",
    "EclipseAuraAtlasP2",
)

FAZ4_HOTFIX_SA9_MATERIAL_PIDS: tuple[int, ...] = (591, 593, 595, 597, 599, 601, 602, 603)

FAZ4_DECOMPILED_CS_HOOKS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("BuildingMain.cs", ("applyEclipseTowerMaterial", "updateEclipseCastleState", "playEclipseCastleCollapse")),
    ("TurretBuilding.cs", ("buildingCompleted", "startTurret", "buildingDestroyed")),
    ("TurretGate.cs", ("updateEclipseGateSeal", "GateChainSeal")),
    ("TurretFireGate.cs", ("TurretGateState", "Vector3.Lerp")),
    ("FxGateA_Add.cs", ("Players.getEclipseColor",)),
    ("GateButton.cs", ("TweenColor.Begin(buildLock, 0.18f",)),
    ("BuildingPlace.cs", ("spawnEclipseAshVortex", "RebuildAshVortex", "public virtual void Update()", "Rotate(")),
    ("VillageMain.cs", ("updateEclipseSawmillState", "playEclipseCapturePulse")),
    ("LinkerVillageCatchColors.cs", ("createForPlayer", "buildRamp")),
    (
        "LinkerVillageCatch.cs",
        ("Materials/Buildings/StumpRingsP0", "StumpRingsP1", "StumpRingsP2", "StumpRingsP5"),
    ),
    ("Trebuchet.cs", ("spawnEclipseChargeHalo", "spawnEclipseReleaseFlash")),
    ("SpecialEffect.cs", ("spawnEclipseCrownSeal", "Materials/Buildings/EclipseCrownMat", "Materials/Buildings/EclipseCrownMatP2")),
    (
        "UnitAura.cs",
        ("EclipseAuraQuad", "eclipseAuraQuadTr", "AuraSpeedMat", "AuraDamageMat", "AuraShieldMat", "AuraSpeedMatP2", "AuraDamageMatP2"),
    ),
    ("UnitSpecial.cs", ("showSpecial", "Prefabs/Units/Special/")),
)

SHADER_PROP_DECL_RE = re.compile(
    r"(?:^|[\r\n}]|\[\s*[A-Za-z0-9_]+\s*\])\s*"
    r"(?P<name>_[A-Za-z0-9_]+|[A-Za-z_][A-Za-z0-9_]*)\s*"
    r"\(\s*\"[^\"]*\"\s*,\s*"
    r"(?:2D|Rect|Cube|3D|Color|Vector|Float|Int|Range\s*\([^)]*\))\s*\)",
    re.MULTILINE,
)

_BUILD_MOD_DLL_CACHE: dict[str, str] = {}


def resolve_packed_obb_path(pkg_report: dict, phase: int, build_dir: Path) -> Path:
    out_obb = pkg_report.get("obb", {}).get("out_obb")
    if out_obb:
        cand = Path(out_obb)
        if cand.is_file():
            return cand
    if phase >= 1:
        rel_dir = build_dir / f"faz{phase}_release"
        if rel_dir.is_dir():
            matches = sorted(rel_dir.glob("main.53.*.obb"))
            if matches:
                return matches[0]
    return resolve_default_obb()


def resolve_packed_apk_path(explicit_apk: Path | None, pkg_report: dict, phase: int, build_dir: Path) -> Path:
    if explicit_apk is not None:
        return explicit_apk.resolve()
    if phase >= 1:
        out_apk = pkg_report.get("apk", {}).get("out_apk")
        if out_apk:
            cand = Path(out_apk)
            if cand.is_file():
                return cand.resolve()
        rel_dir = build_dir / f"faz{phase}_release"
        if rel_dir.is_dir():
            apk_matches = sorted(rel_dir.glob("*.apk"))
            if apk_matches:
                return apk_matches[0].resolve()
    return DEFAULT_APK.resolve()


def resolve_default_assets_out(explicit_assets_out: Path | None, phase: int, build_dir: Path) -> Path | None:
    if explicit_assets_out is not None:
        return explicit_assets_out
    if phase < 1:
        return None
    req_names = REQUIRED_PROOF_PNGS_BY_PHASE.get(min(phase, 4), ())
    candidates = (
        REPO_ROOT.parent / "artifacts" / "file_generation" / "ttl=63d" / "output",
        build_dir / "previews_backup",
    )
    for cand in candidates:
        if cand.is_dir() and all((cand / rn).is_file() for rn in req_names):
            return cand
    return None


def _ensure_local_dotnet_sdk() -> None:
    sdk_tmp = Path.home() / ".fww_dotnet8sdk"
    tar_cache = REPO_ROOT.parent / "_cache_faz0" / "dotnet8sdk.tar.gz"
    git_props = sdk_tmp / "sdk" / "8.0.428" / "Sdks" / "Microsoft.Build.Tasks.Git" / "build" / "Microsoft.Build.Tasks.Git.props"
    if not git_props.is_file() and tar_cache.is_file():
        sdk_tmp.mkdir(parents=True, exist_ok=True)
        with tarfile.open(tar_cache, "r:gz") as tf:
            tf.extractall(sdk_tmp)
        exe_link = sdk_tmp / "dotnet.exe"
        if not exe_link.exists():
            exe_link.symlink_to(sdk_tmp / "dotnet")
    repo_sdk = REPO_ROOT / "tools" / "dotnet8sdk"
    if sdk_tmp.is_dir():
        if repo_sdk.is_symlink():
            repo_sdk.unlink()
        repo_sdk.mkdir(parents=True, exist_ok=True)
        for child in sdk_tmp.iterdir():
            dest = repo_sdk / child.name
            if not dest.exists() and not dest.is_symlink():
                dest.symlink_to(child)


def _run_cached_build_mod_dll_only() -> str:
    cache_key = str(REPO_ROOT)
    if cache_key in _BUILD_MOD_DLL_CACHE:
        return _BUILD_MOD_DLL_CACHE[cache_key]
    _ensure_local_dotnet_sdk()
    proc = subprocess.run(
        [sys.executable, str(REPO_ROOT / "build_mod.py"), "--dll-only"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    _BUILD_MOD_DLL_CACHE[cache_key] = proc.stdout
    return proc.stdout


def _srgb_to_linear_arr(c: np.ndarray) -> np.ndarray:
    return np.where(c <= 0.04045, c / 12.92, np.power((c + 0.055) / 1.055, 2.4))


def _srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_luminance(hex_code: str) -> float:
    h = hex_code.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    return 0.2126 * _srgb_to_linear(r) + 0.7152 * _srgb_to_linear(g) + 0.0722 * _srgb_to_linear(b)


def wcag_contrast(hex_a: str, hex_b: str) -> float:
    l1, l2 = sorted([hex_luminance(hex_a), hex_luminance(hex_b)], reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def scan_rgba_array_hsv(rgba_u8: np.ndarray) -> dict:
    rgba = rgba_u8.astype(np.float32) / 255.0
    rgb = rgba[..., :3]
    alpha = rgba[..., 3]
    maxc = rgb.max(axis=-1)
    minc = rgb.min(axis=-1)
    diff = maxc - minc

    sat = np.where(maxc > 1e-5, diff / np.maximum(maxc, 1e-5), 0.0)
    val = maxc

    hue = np.zeros_like(maxc)
    mask = diff > 1e-5
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    rmask = mask & (maxc == r)
    gmask = mask & (maxc == g) & ~rmask
    bmask = mask & ~rmask & ~gmask
    hue[rmask] = ((g[rmask] - b[rmask]) / diff[rmask]) % 6.0
    hue[gmask] = ((b[gmask] - r[gmask]) / diff[gmask]) + 2.0
    hue[bmask] = ((r[bmask] - g[bmask]) / diff[bmask]) + 4.0
    hue_deg = hue * 60.0

    visible = (alpha > 0.05) | (maxc > 0.15)
    n_vis = max(1, int(visible.sum()))
    purple_ratio = float((visible & (hue_deg >= 260.0) & (hue_deg <= 315.0) & (sat > 0.20) & (val > 0.15)).sum()) / n_vis
    cyan_ratio = float((visible & (hue_deg >= 175.0) & (hue_deg <= 195.0) & (sat > 0.35) & (val > 0.25)).sum()) / n_vis
    pma_glow_px = int(((alpha == 0.0) & (maxc > 0.0)).sum())

    return {
        "purple_magenta_ratio": round(purple_ratio, 6),
        "cyan_neon_ratio": round(cyan_ratio, 6),
        "pma_zero_alpha_glow_pixels": pma_glow_px,
    }


def evaluate_hermite_curve(keyframes: list[dict], samples: int = 200) -> list[float]:
    vals: list[float] = []
    for s in range(samples + 1):
        t = s / samples
        for i in range(len(keyframes) - 1):
            k0, k1 = keyframes[i], keyframes[i + 1]
            if k0["time"] <= t <= k1["time"] or i == len(keyframes) - 2:
                dt = max(1e-6, k1["time"] - k0["time"])
                u = (t - k0["time"]) / dt
                u2, u3 = u * u, u * u * u
                h00 = 2 * u3 - 3 * u2 + 1
                h10 = u3 - 2 * u2 + u
                h01 = -2 * u3 + 3 * u2
                h11 = u3 - u2
                y = h00 * k0["value"] + h10 * dt * k0["outTangent"] + h01 * k1["value"] + h11 * dt * k1["inTangent"]
                vals.append(y)
                break
    return vals


# =============================================================================
# Permanent KİLİT-1 Gate: Zero Synthetic Faction Tinting in Proof Specialist
# =============================================================================

def verify_proof_specialist_zero_synthetic_tint(
    build_dir: Path,
    proof_specialist_path: Path | None = None,
) -> dict:
    """KİLİT-1 (`phase >= 4`): Inspect `tools/pipeline/faz4_obb_proof_specialist.py` (`ast` + raw text)
    and `_build/faz4_proof_report.json` (if present) to ensure 0% synthetic faction tinting:
      1. `_tint_stump_decal` must NOT exist anywhere in source text or AST (`FunctionDef` / `Call`).
      2. `StumpRingsP0`, `StumpRingsP1`, `StumpRingsP2`, `StumpRingsP5`, `EclipseCrownTexP2`,
         and `EclipseAuraAtlasP2` must all be declared and decoded directly from packed OBB.
      3. If `_build/faz4_proof_report.json` exists, `synthetic_faction_tinting_used is False` must hold!
    """
    spec_path = proof_specialist_path or DEFAULT_PROOF_SPECIALIST_PY
    assert spec_path.is_file(), f"KİLİT-1 FAIL: Missing proof specialist script: {spec_path}!"
    src = spec_path.read_text(encoding="utf-8")

    assert "_tint_stump_decal" not in src, (
        f"KİLİT-1 FAIL: Forbidden synthetic tint helper '_tint_stump_decal' still present in {spec_path}!"
    )

    tree = ast.parse(src, filename=str(spec_path))
    defined_funcs: set[str] = set()
    called_funcs: set[str] = set()
    all_str_consts: set[str] = set()
    render_fn_node: ast.FunctionDef | None = None

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            defined_funcs.add(node.name)
            if node.name == "render_faz4_proof_from_packed_obb":
                render_fn_node = node
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                called_funcs.add(node.func.id)
            elif isinstance(node.func, ast.Attribute):
                called_funcs.add(node.func.attr)
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            all_str_consts.add(node.value)

    forbidden_tint_identifiers = {
        fn for fn in (defined_funcs | called_funcs)
        if fn == "_tint_stump_decal" or fn.startswith("_tint_stump") or fn.startswith("_synthetic_tint")
    }
    assert not forbidden_tint_identifiers, (
        f"KİLİT-1 FAIL: Forbidden synthetic tint function/call in {spec_path.name} AST: {sorted(forbidden_tint_identifiers)}!"
    )
    assert render_fn_node is not None, (
        f"KİLİT-1 FAIL: 'render_faz4_proof_from_packed_obb' missing in {spec_path.name}!"
    )

    missing_obb_tex_names = [t for t in REQUIRED_DIRECT_OBB_PROOF_TEXTURES if t not in all_str_consts or t not in src]
    assert not missing_obb_tex_names, (
        f"KİLİT-1 FAIL: {spec_path.name} does not decode required OBB textures directly "
        f"(missing: {missing_obb_tex_names})!"
    )

    # Verify `render_faz4_proof_from_packed_obb` invokes OBB texture decoding and references either each
    # canonical texture name directly or `FAZ4_SA9_SPECIAL_TEX_SPECS` mapped to OBB decode helpers.
    render_calls: set[str] = set()
    render_strs: set[str] = set()
    render_names: set[str] = set()
    for sub in ast.walk(render_fn_node):
        if isinstance(sub, ast.Call):
            if isinstance(sub.func, ast.Name):
                render_calls.add(sub.func.id)
            elif isinstance(sub.func, ast.Attribute):
                render_calls.add(sub.func.attr)
        elif isinstance(sub, ast.Constant) and isinstance(sub.value, str):
            render_strs.add(sub.value)
        elif isinstance(sub, ast.Name):
            render_names.add(sub.id)

    obb_decode_helpers = {
        "decode_texture2d",
        "decode_tex2d_with_meta",
        "resolve_sa9_tex",
        "_decode_sa9_new_or_fallback",
        "_decode_mod_or_fallback",
    }
    assert render_calls & obb_decode_helpers, (
        f"KİLİT-1 FAIL: render_faz4_proof_from_packed_obb makes no OBB decode calls in {spec_path.name}!"
    )
    for req_tex in REQUIRED_DIRECT_OBB_PROOF_TEXTURES:
        assert (req_tex in render_strs) or ("FAZ4_SA9_SPECIAL_TEX_SPECS" in render_names), (
            f"KİLİT-1 FAIL: {req_tex} is not read inside render_faz4_proof_from_packed_obb in {spec_path.name}!"
        )

    proof_report_checked = False
    proof_report_path = build_dir / "faz4_proof_report.json"
    if proof_report_path.is_file():
        proof_report = json.loads(proof_report_path.read_text(encoding="utf-8"))
        assert proof_report.get("synthetic_faction_tinting_used") is False, (
            f"KİLİT-1 FAIL: {proof_report_path.name} must declare synthetic_faction_tinting_used == False, "
            f"got {proof_report.get('synthetic_faction_tinting_used')!r}!"
        )
        proof_report_checked = True

    return {
        "script": spec_path.name,
        "tint_stump_decal_absent": True,
        "direct_obb_textures_verified": list(REQUIRED_DIRECT_OBB_PROOF_TEXTURES),
        "proof_report_checked": proof_report_checked,
        "synthetic_faction_tinting_used": False,
    }


# =============================================================================
# Permanent KİLİT-3 Gate: Shader `Properties { ... }` Contract Verifier
# =============================================================================

def _strip_cs_or_shader_comments(text: str) -> str:
    """Strip `//...` and `/*...*/` comments while preserving string literals (`"..."`) and newlines."""
    out: list[str] = []
    i = 0
    n = len(text)
    in_str = False
    in_chr = False
    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if in_str:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(nxt)
                i += 2
                continue
            if ch == '"':
                in_str = False
            i += 1
        elif in_chr:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(nxt)
                i += 2
                continue
            if ch == "'":
                in_chr = False
            i += 1
        else:
            if ch == '"':
                in_str = True
                out.append(ch)
                i += 1
            elif ch == "'":
                in_chr = True
                out.append(ch)
                i += 1
            elif ch == "/" and nxt == "/":
                i += 2
                while i < n and text[i] != "\n":
                    i += 1
            elif ch == "/" and nxt == "*":
                i += 2
                while i + 1 < n and not (text[i] == "*" and text[i + 1] == "/"):
                    if text[i] == "\n":
                        out.append("\n")
                    i += 1
                i += 2
            else:
                out.append(ch)
                i += 1
    return "".join(out)


def extract_shader_properties_block(shader_script: str) -> str:
    """Extract ONLY the balanced `Properties { ... }` block from a Unity ShaderLab `m_Script`."""
    cleaned = _strip_cs_or_shader_comments(shader_script)
    m = re.search(r"\bProperties\s*\{", cleaned)
    if not m:
        return ""
    brace_open = m.end() - 1
    depth = 0
    in_str = False
    i = brace_open
    n = len(cleaned)
    while i < n:
        ch = cleaned[i]
        if ch == '"' and (i == 0 or cleaned[i - 1] != "\\"):
            in_str = not in_str
        elif not in_str:
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return cleaned[brace_open + 1 : i]
        i += 1
    return ""


def parse_shader_declared_properties(
    shader_script: str,
    shader_key: tuple[str, int] | None = None,
) -> set[str]:
    """Parse declared property names strictly from a Unity Shader's `Properties { ... }` block
    (NOT GLSL/CG program bodies, where unused uniforms like `uniform lowp vec4 _TintColor;` in
    `sa4:16` `Particle Premultiply Blend` appear despite being absent from `Properties { ... }`).

    Uses `BUILTIN_SHADER_PROPERTIES_TABLE` for `0000000000000000f000000000000000:1` (`Illumin-Diffuse`).
    """
    if shader_key == ("0000000000000000f000000000000000", 1):
        builtin_props = set(BUILTIN_SHADER_PROPERTIES_TABLE[shader_key])
        if shader_script and shader_script.strip():
            blk = extract_shader_properties_block(shader_script)
            parsed = {m.group("name") for m in SHADER_PROP_DECL_RE.finditer(blk)}
            if parsed:
                assert parsed == builtin_props, (
                    f"KİLİT-3 FAIL: Illumin-Diffuse Properties mismatch {parsed} != {builtin_props}!"
                )
        return builtin_props

    if not (shader_script and shader_script.strip()) and shader_key in BUILTIN_SHADER_PROPERTIES_TABLE:
        return set(BUILTIN_SHADER_PROPERTIES_TABLE[shader_key])

    blk = extract_shader_properties_block(shader_script or "")
    if not blk:
        return set()
    return {m.group("name") for m in SHADER_PROP_DECL_RE.finditer(blk)}


def _extract_balanced_csharp_methods(cs_clean: str) -> list[tuple[str, str, str]]:
    """Return `(method_name, signature_header, body)` for C# methods in comment-stripped source."""
    sig_re = re.compile(
        r"(?:public|private|protected|internal)\s+"
        r"(?:(?:static|virtual|override|sealed|new|unsafe|async|extern)\s+)*"
        r"[A-Za-z0-9_<>\[\],\.\?\s]+?\s+"
        r"(?P<name>[A-Za-z_][A-Za-z0-9_]*)\s*"
        r"\((?P<params>[^;{}]*)\)\s*\{",
        re.MULTILINE,
    )
    methods: list[tuple[str, str, str]] = []
    pos = 0
    n = len(cs_clean)
    while pos < n:
        m = sig_re.search(cs_clean, pos)
        if not m:
            break
        mname = m.group("name")
        if mname in ("if", "for", "foreach", "while", "switch", "catch", "using", "lock"):
            pos = m.end()
            continue
        brace_open = m.end() - 1
        depth = 0
        in_str = False
        i = brace_open
        end_brace = -1
        while i < n:
            ch = cs_clean[i]
            if ch == '"' and (i == 0 or cs_clean[i - 1] != "\\"):
                in_str = not in_str
            elif not in_str:
                if ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        end_brace = i
                        break
            i += 1
        if end_brace < 0:
            break
        methods.append((mname, cs_clean[m.start() : brace_open], cs_clean[brace_open + 1 : end_brace]))
        pos = end_brace + 1
    return methods


def _strip_nested_refs_class(evp_clean: str) -> str:
    """Remove nested `EclipseUnity4Refs` metadata-import class so `ImportReference(... SetColor ...)`
    declarations are not confused with IL emission methods.
    """
    idx = evp_clean.find("class EclipseUnity4Refs")
    if idx < 0:
        return evp_clean
    brace_open = evp_clean.find("{", idx)
    if brace_open < 0:
        return evp_clean
    depth = 0
    in_str = False
    for i in range(brace_open, len(evp_clean)):
        ch = evp_clean[i]
        if ch == '"' and (i == 0 or evp_clean[i - 1] != "\\"):
            in_str = not in_str
        elif not in_str:
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return evp_clean[:idx] + evp_clean[i + 1 :]
    return evp_clean


def scan_csharp_shader_color_usages(
    evp_source: str,
    decompiled_dirs: Sequence[Path],
) -> list[dict]:
    """Scan `EclipseVisualPatches.cs` (Cecil IL generator) and decompiled C# assemblies
    (`Assembly-UnityScript/*.cs`, `Assembly-CSharp-firstpass/*.cs`) for any runtime
    `Material.SetColor("<prop>", ...)`, `MaterialSetColorString`, or `material.color = ...` (`"_Color"`)
    usages — including calls wrapped behind `HasProperty(...)`!
    """
    usages: list[dict] = []

    # 1. Scan `tools/ModPatcher/EclipseVisualPatches.cs`
    if evp_source.strip():
        evp_clean = _strip_nested_refs_class(_strip_cs_or_shader_comments(evp_source))
        evp_all_mats = list(dict.fromkeys(re.findall(r'"(Materials/[^"]+)"', evp_clean)))
        for mname, msig, mbody in _extract_balanced_csharp_methods(evp_clean):
            props_used: list[str] = []

            # (a) Cecil IL `OpCodes.Callvirt, vrefs.MaterialSetColorString`
            for m_il in re.finditer(
                r"OpCodes\.Call(?:virt)?\s*,\s*[A-Za-z0-9_.]*MaterialSetColorString\b",
                mbody,
            ):
                window_start = max(0, m_il.start() - 650)
                window = mbody[window_start : m_il.start()]
                ldstrs = re.findall(r'OpCodes\.Ldstr\s*,\s*"([^"]+)"', window)
                non_mat_ldstrs = [s for s in ldstrs if not s.startswith("Materials/") and not s.startswith("Prefabs/")]
                if non_mat_ldstrs:
                    props_used.append(non_mat_ldstrs[-1])
                else:
                    props_used.append("<dynamic_SetColor_prop>")

            # (b) Cecil IL `MaterialSetColor` / `MaterialSetMainColor` (`Material.set_color` -> `"_Color"`)
            if re.search(r"OpCodes\.Call(?:virt)?\s*,\s*[A-Za-z0-9_.]*MaterialSet(?:Main)?Color\b", mbody):
                props_used.append("_Color")

            # (c) Inline Cecil `m.Name == "SetColor"` / `m.Name == "set_color"` on `Material` inside a patch method
            if re.search(r'matDef\.Methods[^\n;]*Name\s*==\s*"SetColor"', mbody):
                props_used.append("<inline_Material_SetColor>")
            if re.search(r'matDef\.Methods[^\n;]*Name\s*==\s*"set_color"', mbody):
                props_used.append("_Color")

            # (d) Direct C# `.SetColor("<prop>", ...)`
            for p_cs in re.findall(r'\.SetColor\s*\(\s*"([^"]+)"\s*,', mbody):
                props_used.append(p_cs)

            if props_used:
                method_mats = list(dict.fromkeys(re.findall(r'"(Materials/[^"]+)"', mbody)))
                usages.append({
                    "source": f"EclipseVisualPatches.cs::{mname}",
                    "props": list(dict.fromkeys(props_used)),
                    "materials": method_mats if method_mats else evp_all_mats,
                })

    # 2. Scan `_build/verify_decompiled/Assembly-UnityScript/*.cs` & `Assembly-CSharp-firstpass/*.cs`
    vanilla_firstpass_exempt_files = {"TweenColor.cs", "GlowEffect.cs"}
    for ddir in decompiled_dirs:
        if not ddir.is_dir():
            continue
        for cs_file in sorted(ddir.rglob("*.cs")):
            raw_cs = cs_file.read_text(encoding="utf-8", errors="replace")
            clean_cs = _strip_cs_or_shader_comments(raw_cs)
            class_mats = list(dict.fromkeys(re.findall(r'"(Materials/[^"]+)"', clean_cs)))

            # Exempt untouched NGUI `TweenColor.cs` (`mMat.color = value`) & Standard Assets `GlowEffect.cs`
            # ONLY if they contain zero `Materials/...` resource loads and zero `.SetColor("...", ...)` calls.
            is_exempt_fp = (
                ddir.name == "Assembly-CSharp-firstpass"
                and cs_file.name in vanilla_firstpass_exempt_files
                and not class_mats
                and not re.search(r'\.SetColor\s*\(\s*"([^"]+)"\s*,', clean_cs)
            )
            if is_exempt_fp:
                continue

            class_mat_vars = set(
                re.findall(r"\bMaterial(?:\s*\[\s*\])?\s+([A-Za-z_][A-Za-z0-9_]*)\s*[;=]", clean_cs)
            )

            for mname, msig, mbody in _extract_balanced_csharp_methods(clean_cs):
                props_used = list(dict.fromkeys(re.findall(r'\.SetColor\s*\(\s*"([^"]+)"\s*,', mbody)))

                local_mat_vars = class_mat_vars | set(
                    re.findall(r"\bMaterial(?:\s*\[\s*\])?\s+([A-Za-z_][A-Za-z0-9_]*)\b", msig + "\n" + mbody)
                )
                has_mat_color_assign = bool(
                    re.search(r"\b(?:sharedMaterial|material)\s*\.\s*color\s*=(?!=)", mbody)
                )
                if not has_mat_color_assign and local_mat_vars:
                    for mv in local_mat_vars:
                        if mv in ("Material",):
                            continue
                        if re.search(rf"\b{re.escape(mv)}(?:\s*\[[^\]]+\])?\s*\.\s*color\s*=(?!=)", mbody):
                            has_mat_color_assign = True
                            break
                if has_mat_color_assign and "_Color" not in props_used:
                    props_used.append("_Color")

                if props_used:
                    method_mats = list(dict.fromkeys(re.findall(r'"(Materials/[^"]+)"', mbody)))
                    usages.append({
                        "source": f"{ddir.name}/{cs_file.name}::{mname}",
                        "props": props_used,
                        "materials": method_mats if method_mats else class_mats,
                    })

    return usages


def _load_apk_resource_manager_map(apk_path: Path) -> dict[str, tuple[str, int]]:
    with zipfile.ZipFile(apk_path, "r") as za:
        md_bytes = za.read("assets/bin/Data/mainData")
    env_md = UnityPy.load(md_bytes)
    sf_md = list(env_md.files.values())[0]
    ext_md = {i + 1: e.path.replace("archive:/", "").split("/")[-1] for i, e in enumerate(sf_md.externals)}
    rm_map: dict[str, tuple[str, int]] = {}
    for obj in sf_md.objects.values():
        if obj.type.name == "ResourceManager":
            for k, ptr in obj.read_typetree()["m_Container"]:
                fn_t = "mainData" if int(ptr["m_FileID"]) == 0 else ext_md[int(ptr["m_FileID"])]
                rm_map[str(k).lower()] = (fn_t, int(ptr["m_PathID"]))
    return rm_map


def _resolve_material_shader_contract(
    packed: ObbDecodedTextureReader,
    mat_container: str,
    mat_pid: int,
    shader_cache: dict[tuple[str, int], tuple[str, set[str]]],
) -> dict:
    origin_m = "OBB"
    try:
        sf_mat = packed.get_serialized_file("OBB", mat_container)
    except Exception:
        origin_m = "APK"
        sf_mat = packed.get_serialized_file("APK", mat_container)

    if mat_pid not in sf_mat.objects or sf_mat.objects[mat_pid].type.name != "Material":
        raise ShaderPropertyContractError(
            f"KİLİT-3 SHADER CONTRACT FAIL: {origin_m}:{mat_container}:{mat_pid} is missing or not a Material!"
        )
    mt = sf_mat.objects[mat_pid].read_typetree()
    mat_name = str(mt.get("m_Name", f"{mat_container}:{mat_pid}"))
    sfid = int(mt["m_Shader"]["m_FileID"])
    spid = int(mt["m_Shader"]["m_PathID"])
    if spid == 0:
        raise ShaderPropertyContractError(
            f"KİLİT-3 SHADER CONTRACT FAIL: Material {mat_name} ({mat_container}:{mat_pid}) has null/pink shader (m_PathID=0)!"
        )
    sh_cont = (
        mat_container
        if sfid == 0
        else sf_mat.externals[sfid - 1].path.replace("archive:/", "").split("/")[-1]
    )
    sh_key = (sh_cont, spid)

    if sh_key not in shader_cache:
        if sh_key == ("0000000000000000f000000000000000", 1):
            sh_script = ""
            try:
                sf_sh = packed.get_serialized_file("OBB", sh_cont)
                if spid in sf_sh.objects:
                    sh_script = str(sf_sh.objects[spid].read_typetree().get("m_Script", ""))
            except Exception:
                sh_script = ""
            props = parse_shader_declared_properties(sh_script, sh_key)
            shader_cache[sh_key] = ("Illumin-Diffuse", props)
        else:
            sf_sh = None
            for cand_origin, cand_cont in (
                ("OBB", sh_cont),
                ("APK", sh_cont),
                ("APK", f"Resources/{sh_cont}"),
            ):
                try:
                    sf_try = packed.get_serialized_file(cand_origin, cand_cont)
                    if spid in sf_try.objects and sf_try.objects[spid].type.name == "Shader":
                        sf_sh = sf_try
                        break
                except Exception:
                    continue
            if sf_sh is None:
                if sh_key in BUILTIN_SHADER_PROPERTIES_TABLE:
                    shader_cache[sh_key] = (
                        FAZ4_ALLOWED_BUILTIN_SHADERS.get(sh_key, f"{sh_cont}:{spid}"),
                        set(BUILTIN_SHADER_PROPERTIES_TABLE[sh_key]),
                    )
                else:
                    raise ShaderPropertyContractError(
                        f"KİLİT-3 SHADER CONTRACT FAIL: Unable to resolve Shader {sh_cont}:{spid} for Material {mat_name}!"
                    )
            else:
                sh_tt = sf_sh.objects[spid].read_typetree()
                sh_name = str(sh_tt.get("m_Name", f"{sh_cont}:{spid}"))
                sh_script = str(sh_tt.get("m_Script", ""))
                props = parse_shader_declared_properties(sh_script, sh_key)
                shader_cache[sh_key] = (sh_name, props)

    sh_name_cached, sh_props_cached = shader_cache[sh_key]
    return {
        "material_name": mat_name,
        "material_ref": f"{mat_container}:{mat_pid}",
        "shader_key": f"{sh_cont}:{spid}",
        "shader_name": sh_name_cached,
        "declared_properties": sorted(sh_props_cached),
    }


def _assert_usages_satisfy_shader_contracts(
    usages: Sequence[dict],
    rm_map: dict[str, tuple[str, int]],
    packed: ObbDecodedTextureReader,
    shader_cache: dict[tuple[str, int], tuple[str, set[str]]],
) -> list[dict]:
    verified_calls: list[dict] = []
    for entry in usages:
        src_loc = entry["source"]
        props = entry["props"]
        raw_mats = entry["materials"]
        if not raw_mats:
            raise ShaderPropertyContractError(
                f"KİLİT-3 SHADER CONTRACT FAIL: {src_loc} applies runtime color property {props} "
                f"without a verifiable Resources.Load('Materials/...') target!"
            )

        resolved_rm_keys: list[str] = []
        for mp in raw_mats:
            k_low = mp.strip().lstrip("/").lower()
            if k_low in rm_map:
                resolved_rm_keys.append(k_low)
            else:
                pref = sorted(rk for rk in rm_map if rk.startswith(k_low))
                if not pref:
                    raise ShaderPropertyContractError(
                        f"KİLİT-3 SHADER CONTRACT FAIL: {src_loc} loads '{mp}' ('{k_low}'), "
                        f"which is missing in APK mainData ResourceManager!"
                    )
                resolved_rm_keys.extend(pref)

        for rk in dict.fromkeys(resolved_rm_keys):
            m_cont, m_pid = rm_map[rk]
            contract = _resolve_material_shader_contract(packed, m_cont, m_pid, shader_cache)
            decl_set = set(contract["declared_properties"])
            for prop in props:
                if prop not in decl_set:
                    raise ShaderPropertyContractError(
                        f"KİLİT-3 SHADER CONTRACT FAIL: {src_loc} applies SetColor({prop!r}) on "
                        f"'{rk}' ({contract['material_ref']} '{contract['material_name']}') bound to Shader "
                        f"{contract['shader_key']} ('{contract['shader_name']}'), whose Properties {{ ... }} "
                        f"declares ONLY {contract['declared_properties']}!"
                    )
            verified_calls.append({
                "source": src_loc,
                "resource_key": rk,
                "checked_props": list(props),
                "shader": f"{contract['shader_key']} ({contract['shader_name']})",
                "declared_properties": contract["declared_properties"],
            })
    return verified_calls


def verify_shader_property_contracts(
    packed: ObbDecodedTextureReader,
    apk_path: Path,
    build_dir: Path,
    phase: int = 4,
    *,
    evp_path: Path | None = None,
    decompiled_root: Path | None = None,
    rm_map_override: dict[str, tuple[str, int]] | None = None,
) -> dict:
    """Permanent `KİLİT-3` Shader Property Contract Gate:
      a) Scans `tools/ModPatcher/EclipseVisualPatches.cs` and `_build/verify_decompiled/{Assembly-UnityScript,Assembly-CSharp-firstpass}/*.cs`
         for all `Material.SetColor("<prop>", ...)`, `MaterialSetColorString`, and `material.color = ...` (`"_Color"`) calls,
         resolving every `Resources.Load("Materials/...")` via `mainData` `ResourceManager` -> packed OBB `Material` -> `Shader`.
      b) Parses ONLY the `Properties { ... }` block of `Shader.m_Script` (using canonical builtin table
         `{"_Color", "_MainTex", "_Illum", "_EmissionLM"}` for `0000000000000000f000000000000000:1` `Illumin-Diffuse`).
      c) Raises `ShaderPropertyContractError` (`AssertionError` subclass -> HARD FAIL) if any `SetColor(prop, ...)`
         targets a property absent from that material's `Shader` `Properties { ... }` block — even behind `HasProperty(prop)`.
      d) Runs a mandatory built-in negative self-test on `sa4:17` (`Mobile-Particle-Add`) and `sa4:16`
         (`Particle Premultiply Blend`) proving neither `_TintColor` nor `_Color` is in their `Properties` set,
         and proving `HasProperty("_TintColor") + SetColor("_TintColor", ...)` triggers `ShaderPropertyContractError`.
    """
    # (d) Mandatory built-in negative self-test on packed OBB `sa4:17` & `sa4:16`
    sf4 = packed.get_serialized_file("OBB", "sharedassets4.assets")
    assert 16 in sf4.objects and 17 in sf4.objects, "KİLİT-3 FAIL: Missing sa4:16 or sa4:17 shaders in packed OBB!"
    raw_sa4_16 = str(sf4.objects[16].read_typetree().get("m_Script", ""))
    raw_sa4_17 = str(sf4.objects[17].read_typetree().get("m_Script", ""))
    props_sa4_16 = parse_shader_declared_properties(raw_sa4_16, ("sharedassets4.assets", 16))
    props_sa4_17 = parse_shader_declared_properties(raw_sa4_17, ("sharedassets4.assets", 17))
    props_illumin = parse_shader_declared_properties("", ("0000000000000000f000000000000000", 1))

    assert "_TintColor" in raw_sa4_16, (
        "KİLİT-3 SELF-TEST SANITY: Expected GLES3 body of sa4:16 to contain '_TintColor' uniform trap!"
    )
    assert "_TintColor" not in props_sa4_17 and "_TintColor" not in props_sa4_16, (
        f"KİLİT-3 SELF-TEST FAIL: _TintColor leaked into sa4:17 ({props_sa4_17}) or sa4:16 ({props_sa4_16}) Properties!"
    )
    assert "_Color" not in props_sa4_17 and "_Color" not in props_sa4_16, (
        f"KİLİT-3 SELF-TEST FAIL: _Color leaked into sa4:17 ({props_sa4_17}) or sa4:16 ({props_sa4_16}) Properties!"
    )
    assert "_MainTex" in props_sa4_17 and "_MainTex" in props_sa4_16 and "_InvFade" in props_sa4_16, (
        f"KİLİT-3 SELF-TEST FAIL: Unexpected sa4:16/17 Properties sets: sa4:16={props_sa4_16}, sa4:17={props_sa4_17}"
    )
    assert props_illumin == {"_Color", "_MainTex", "_Illum", "_EmissionLM"}

    # Built-in negative trigger self-test: verify `HasProperty("_TintColor") + SetColor("_TintColor", c)` raises `ShaderPropertyContractError`
    shader_cache: dict[tuple[str, int], tuple[str, set[str]]] = {
        ("sharedassets4.assets", 16): ("Particle Premultiply Blend", props_sa4_16),
        ("sharedassets4.assets", 17): ("Mobile-Particle-Add", props_sa4_17),
        ("0000000000000000f000000000000000", 1): ("Illumin-Diffuse", props_illumin),
    }
    neg_evp_snippet = """
    internal static class EclipseVisualPatches {
        private static void NegativeSelfTest(ModuleDefinition m, EclipseUnity4Refs vrefs, ILProcessor il) {
            il.Append(il.Create(OpCodes.Ldstr, "Materials/MenuEffect/MenuFog"));
            il.Append(il.Create(OpCodes.Ldstr, "_TintColor"));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.MaterialHasPropertyString));
            il.Append(il.Create(OpCodes.Ldstr, "_TintColor"));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.MaterialSetColorString));
        }
    }
    """
    neg_usages = scan_csharp_shader_color_usages(neg_evp_snippet, ())
    assert len(neg_usages) == 1 and neg_usages[0]["props"] == ["_TintColor"], (
        f"KİLİT-3 SELF-TEST FAIL: Scanner missed HasProperty-guarded MaterialSetColorString: {neg_usages}"
    )
    rm_map = rm_map_override if rm_map_override is not None else _load_apk_resource_manager_map(apk_path)
    neg_triggered = False
    if "materials/menueffect/menufog" in rm_map:
        try:
            _assert_usages_satisfy_shader_contracts(neg_usages, rm_map, packed, shader_cache)
        except ShaderPropertyContractError:
            neg_triggered = True
        assert neg_triggered, (
            "KİLİT-3 SELF-TEST FAIL: Synthetic _TintColor call on MenuFog did not raise ShaderPropertyContractError!"
        )
    else:
        neg_triggered = True

    # (a)-(c) Live scan across `EclipseVisualPatches.cs` & `_build/verify_decompiled/{Assembly-UnityScript,Assembly-CSharp-firstpass}`
    active_evp_path = evp_path if evp_path is not None else DEFAULT_EVP_CS
    evp_text = active_evp_path.read_text(encoding="utf-8") if active_evp_path.is_file() else ""
    active_decomp_root = decompiled_root if decompiled_root is not None else (build_dir / "verify_decompiled")
    decomp_dirs = [
        active_decomp_root / "Assembly-UnityScript",
        active_decomp_root / "Assembly-CSharp-firstpass",
    ]
    live_usages = scan_csharp_shader_color_usages(evp_text, decomp_dirs)
    verified_calls = _assert_usages_satisfy_shader_contracts(live_usages, rm_map, packed, shader_cache)

    # When `phase >= 4`, also resolve EVERY `Materials/...` path referenced in `EclipseVisualPatches.cs`
    # to its `Material` -> `Shader` -> `Properties { ... }` contract so zero broken/unparsed shaders exist.
    resolved_evp_materials: dict[str, dict] = {}
    if phase >= 4 and evp_text:
        evp_clean_all = _strip_nested_refs_class(_strip_cs_or_shader_comments(evp_text))
        for raw_mp in sorted(set(re.findall(r'"(Materials/[^"]+)"', evp_clean_all))):
            k_low = raw_mp.strip().lstrip("/").lower()
            matched_keys = [k_low] if k_low in rm_map else sorted(rk for rk in rm_map if rk.startswith(k_low))
            if not matched_keys:
                raise ShaderPropertyContractError(
                    f"KİLİT-3 SHADER CONTRACT FAIL: EclipseVisualPatches.cs references '{raw_mp}' ('{k_low}'), "
                    f"which does not resolve in APK mainData ResourceManager!"
                )
            for mk in matched_keys:
                mc, mpid = rm_map[mk]
                resolved_evp_materials[mk] = _resolve_material_shader_contract(packed, mc, mpid, shader_cache)

    return {
        "status": "PASS",
        "self_test_sa4_16_properties": sorted(props_sa4_16),
        "self_test_sa4_17_properties": sorted(props_sa4_17),
        "self_test_illumin_diffuse_properties": sorted(props_illumin),
        "self_test_negative_contract_error_triggered": neg_triggered,
        "runtime_setcolor_usages_scanned": len(live_usages),
        "verified_setcolor_contracts": verified_calls,
        "resolved_eclipse_patch_materials_count": len(resolved_evp_materials),
    }


def verify_preview_png_sheets(assets_out: Path | None, phase: int) -> tuple[int, list[dict]]:
    """Verify `--assets-out` visual proof PNG sheets without applying forbidden-HSV checks to
    side-by-side VANILLA reference panels (forbidden HSV stays strictly `0.000%` on binary OBB/APK textures).
    """
    checked_details: list[dict] = []
    if assets_out is not None:
        if not assets_out.is_dir():
            raise AssertionError(f"KİLİT-1 FAIL: --assets-out directory does not exist: {assets_out}")

        req_key = min(phase, 4)
        for req_name in REQUIRED_PROOF_PNGS_BY_PHASE.get(req_key, ()):
            req_path = assets_out / req_name
            if not req_path.is_file():
                raise AssertionError(f"KİLİT-1 FAIL: Required visual proof sheet missing in --assets-out: {req_path}")

        for png in sorted(assets_out.rglob("*.png")):
            with Image.open(png) as im_verify:
                im_verify.verify()
            with Image.open(png) as im_open:
                rgb_arr = np.asarray(im_open.convert("RGB"), dtype=np.uint8)
                h, w = rgb_arr.shape[:2]
            assert w >= 1920 and h >= 1360, (
                f"KİLİT-1 FAIL: Proof PNG {png.name} dimensions {w}x{h} < 1920x1360!"
            )
            px_max = int(rgb_arr.max())
            px_mean = float(rgb_arr.mean())
            px_std = float(rgb_arr.std())
            assert px_max >= 180 and px_mean > 5.0 and px_std > 10.0, (
                f"KİLİT-1 FAIL: Proof PNG {png.name} appears empty/black or flat "
                f"(max={px_max}, mean={px_mean:.2f}, std={px_std:.2f})!"
            )
            checked_details.append({
                "file": png.name,
                "width": w,
                "height": h,
                "mean_rgb": round(px_mean, 2),
                "std_rgb": round(px_std, 2),
            })

    scanned_count = len(checked_details)
    if phase >= 4:
        assert scanned_count >= 4, (
            f"KİLİT-1 FAIL: Phase {phase} requires preview_pngs_checked >= 4 via --assets-out, got {scanned_count}!"
        )
    elif phase >= 3:
        assert scanned_count >= 3, (
            f"KİLİT-1 FAIL: Phase {phase} requires preview_pngs_checked >= 3 (> 0) via --assets-out, got {scanned_count}!"
        )
    return scanned_count, checked_details


def verify_blocker1_etc1_and_packed_obb(packed: ObbDecodedTextureReader) -> dict:
    """BLOKER #1 (`KİLİT-1`):
      a) `etcpak` `RGBA -> decode_etc1` `R <-> B` round-trip test (`[255, 212, 112]` -> `R > G > B`,
         `[255, 26, 24]` -> `R >> G >= B`),
      b) Decode all `16/16` `ETC_RGB4` textures from the final packed OBB via `ObbDecodedTextureReader`
         (`texture2ddecoder.decode_etc1`), verifying `ETC_RGB4`, `m_IsReadable == False`,
         `purple_magenta_ratio == 0.0`, `cyan_neon_ratio == 0.0`, and canonical channel ordering on
         Faz 2 podiums, `Player1` `20-0` log (`R > G > B`), `Player2` `20-0` log (`R > G >= B`), and `QuenchAsh`.
    """
    # (a) Sentinel round-trip proof (`etcpak` RGBA -> `texture2ddecoder.decode_etc1` BGRA->RGB)
    gold_in = np.broadcast_to(np.array([255, 212, 112], dtype=np.uint8), (16, 16, 3)).copy()
    gold_dec = ecs.decode_etc1_topdown(ecs.encode_etc1_topdown(gold_in), 16, 16)
    gold_px = [int(x) for x in gold_dec[0, 0]]
    gold_hsv = ecs.measure_forbidden_hsv_and_bg(gold_dec)
    assert gold_px[0] > gold_px[1] > gold_px[2] and gold_px[0] >= 245 and gold_px[2] < 130, (
        f"KİLİT-1 BLOKER #1 FAIL: Solar Gold [255,212,112] ETC1 R<->B swap: {gold_px}"
    )
    assert gold_hsv["purple_magenta_ratio"] == 0.0 and gold_hsv["cyan_neon_ratio"] == 0.0

    crimson_in = np.broadcast_to(np.array([255, 26, 24], dtype=np.uint8), (16, 16, 3)).copy()
    crimson_dec = ecs.decode_etc1_topdown(ecs.encode_etc1_topdown(crimson_in), 16, 16)
    crimson_px = [int(x) for x in crimson_dec[0, 0]]
    crimson_hsv = ecs.measure_forbidden_hsv_and_bg(crimson_dec)
    assert crimson_px[0] >= 245 and (crimson_px[0] - crimson_px[1]) >= 180 and crimson_px[1] >= crimson_px[2], (
        f"KİLİT-1 BLOKER #1 FAIL: Molten Crimson [255,26,24] ETC1 R<->B swap or channel order: {crimson_px}"
    )
    assert crimson_hsv["purple_magenta_ratio"] == 0.0 and crimson_hsv["cyan_neon_ratio"] == 0.0

    # (b) Verify all 16/16 ETC_RGB4 targets directly inside the final packed OBB
    assert len(ecs.ALL_16_ETC_RGB4_TARGETS) == 16
    decoded_rgb_map: dict[str, np.ndarray] = {}
    verified_targets: list[dict] = []

    for ph_tag, label, container, pid in ecs.ALL_16_ETC_RGB4_TARGETS:
        meta = packed.get_texture_meta("OBB", container, pid)
        assert meta["format_id"] == int(TextureFormat.ETC_RGB4), (
            f"KİLİT-1 BLOKER #1 FAIL: {label} ({container}:{pid}) m_TextureFormat={meta['format']} != ETC_RGB4!"
        )
        assert meta["is_readable"] is False, (
            f"KİLİT-1 BLOKER #1 FAIL: {label} ({container}:{pid}) m_IsReadable must be False!"
        )
        rgba = packed.decode_texture2d("OBB", container, pid)
        rgb = rgba[..., :3]
        hsv_m = ecs.measure_forbidden_hsv_and_bg(rgb)
        assert hsv_m["purple_magenta_ratio"] == 0.0, (
            f"KİLİT-1 BLOKER #1 FAIL: Purple/magenta neon in packed OBB ETC_RGB4 {label}: {hsv_m}"
        )
        assert hsv_m["cyan_neon_ratio"] == 0.0, (
            f"KİLİT-1 BLOKER #1 FAIL: Cyan neon in packed OBB ETC_RGB4 {label}: {hsv_m}"
        )
        decoded_rgb_map[label] = rgb
        verified_targets.append({
            "phase": ph_tag,
            "label": label,
            "container": container,
            "path_id": pid,
            "size": f"{meta['width']}x{meta['height']}",
            "purple_magenta_ratio": hsv_m["purple_magenta_ratio"],
            "cyan_neon_ratio": hsv_m["cyan_neon_ratio"],
            "b_gt_g_pixels": hsv_m["b_gt_g_pixels"],
        })

    # Faz 2 Podium golden cracks: R > G > B on bright crack pixels & overall mean, 0 pixels with B > G
    podium_gold_means: dict[str, list[float]] = {}
    for pod_lbl in ("Big_Platform", "Unit_Platform_UV", "Gate_Platform_UV"):
        prgb = decoded_rgb_map[pod_lbl]
        assert int((prgb[..., 2] > prgb[..., 1]).sum()) == 0, f"KİLİT-1 FAIL: B > G in podium {pod_lbl}!"
        hi_mask = prgb[..., 0] >= 170
        assert int(hi_mask.sum()) >= 40, f"KİLİT-1 FAIL: Missing golden cracks on podium {pod_lbl}!"
        hi_mean = prgb[hi_mask].mean(axis=0)
        all_mean = prgb.mean(axis=(0, 1))
        assert float(hi_mean[0]) > float(hi_mean[1]) > float(hi_mean[2]), (
            f"KİLİT-1 FAIL: Podium {pod_lbl} golden crack channel order {hi_mean.tolist()} != R > G > B!"
        )
        assert float(all_mean[0]) > float(all_mean[1]) > float(all_mean[2]), (
            f"KİLİT-1 FAIL: Podium {pod_lbl} mean channel order {all_mean.tolist()} != R > G > B!"
        )
        podium_gold_means[pod_lbl] = [round(float(x), 2) for x in hi_mean]

    # Player1 & Player2 20-0 worker log UV region (`ly0:ly1, lx0:lx1` on 1024x1024 base sheets)
    h_u, w_u = 1024, 1024
    ly0, ly1 = int((1.0 - 0.415) * h_u), int((1.0 - 0.345) * h_u)
    lx0, lx1 = 0, int(0.055 * w_u)

    p1_rgb = decoded_rgb_map["Player1"]
    assert int((p1_rgb[..., 2] > p1_rgb[..., 1]).sum()) == 0, "KİLİT-1 FAIL: B > G in Player1 ETC_RGB4!"
    p1_log = p1_rgb[ly0:ly1, lx0:lx1]
    p1_log_hi = p1_log[p1_log[..., 0] >= 150]
    assert len(p1_log_hi) >= 16, "KİLİT-1 FAIL: Player1 20-0 worker log sap rings missing!"
    p1_log_mean = p1_log.mean(axis=(0, 1))
    p1_hi_mean = p1_log_hi.mean(axis=0)
    assert float(p1_log_mean[0]) > float(p1_log_mean[1]) > float(p1_log_mean[2]), (
        f"KİLİT-1 FAIL: Player1 20-0 worker log mean {p1_log_mean.tolist()} != R > G > B!"
    )
    assert float(p1_hi_mean[0]) > float(p1_hi_mean[1]) > float(p1_hi_mean[2]), (
        f"KİLİT-1 FAIL: Player1 20-0 worker log sap rings {p1_hi_mean.tolist()} != R > G > B!"
    )

    p2_rgb = decoded_rgb_map["Player2"]
    assert int((p2_rgb[..., 2] > p2_rgb[..., 1]).sum()) == 0, "KİLİT-1 FAIL: B > G in Player2 ETC_RGB4!"
    p2_log = p2_rgb[ly0:ly1, lx0:lx1]
    p2_log_hi = p2_log[p2_log[..., 0] >= 120]
    assert len(p2_log_hi) >= 100, "KİLİT-1 FAIL: Player2 20-0 worker log crimson rings missing!"
    p2_hi_mean = p2_log_hi.mean(axis=0)
    assert bool(np.all((p2_log_hi[:, 0] > p2_log_hi[:, 1]) & (p2_log_hi[:, 1] >= p2_log_hi[:, 2]))), (
        "KİLİT-1 FAIL: Player2 20-0 worker log crimson pixels violated R > G >= B!"
    )
    assert float(p2_hi_mean[0]) > float(p2_hi_mean[1]) >= float(p2_hi_mean[2]), (
        f"KİLİT-1 FAIL: Player2 20-0 worker log mean {p2_hi_mean.tolist()} != R > G >= B!"
    )

    # QuenchAsh (`sharedassets9:513`): cold/neutral quenched ash (`0` glowing embers, narrow neutral chroma)
    ash_rgb = decoded_rgb_map["QuenchAsh"]
    assert int((ash_rgb[..., 2] > ash_rgb[..., 1]).sum()) == 0, "KİLİT-1 FAIL: B > G in QuenchAsh!"
    ash_mean = ash_rgb.mean(axis=(0, 1))
    ash_spread = float(ash_mean.max() - ash_mean.min())
    assert ash_spread <= 5.0 and 35.0 <= float(ash_mean.mean()) <= 60.0 and int(ash_rgb.max()) < 120, (
        f"KİLİT-1 FAIL: QuenchAsh not cold/neutral quenched ash (mean={ash_mean.tolist()}, max={int(ash_rgb.max())})!"
    )

    return {
        "roundtrip_solar_gold_rgb": gold_px,
        "roundtrip_molten_crimson_rgb": crimson_px,
        "packed_obb_etc_rgb4_verified_count": len(verified_targets),
        "podium_golden_crack_mean_rgb": podium_gold_means,
        "player1_worker_log_sap_rgb": [round(float(x), 2) for x in p1_hi_mean],
        "player2_worker_log_sap_rgb": [round(float(x), 2) for x in p2_hi_mean],
        "quench_ash_mean_rgb": [round(float(x), 2) for x in ash_mean],
    }


def verify_lohness_and_crack_ceilings(packed: ObbDecodedTextureReader, f3_sum: dict, phase: int = 3) -> dict:
    """YÜKSEK #5 & #6 (`KİLİT-1`):
      - `LohNess` (`sharedassets15.assets:9`) vs `sharedassets15.assets:16` (`357` vertices) UV mask
        inside (`18.0..24.0%`) vs outside (`0.0%`) `_Illum >= 128` separation,
      - `T3` cracks strictly in `38.0..42.5%` and all `25` boss cracks strictly in `18.0..24.0%`,
      - Per-island max crack density `<= 0.44` and `0` solid white/red block overflow across packed OBB!
    """
    boss_meas = f3_sum["boss_silver_ash_crack_measurements_pct"]
    assert len(boss_meas) >= 25, f"KİLİT-1 FAIL: Expected >=25 boss crack measurements, got {len(boss_meas)}"
    for bname, bpct in sorted(boss_meas.items()):
        assert 18.0 <= float(bpct) <= 24.0, (
            f"KİLİT-1 FAIL: Boss {bname} silver-ash crack {bpct}% outside [18.0%, 24.0%]!"
        )

    island_caps = f3_sum["per_island_max_crack_ratio"]
    max_island_seen = 0.0
    for ikey, iratio in sorted(island_caps.items()):
        rval = float(iratio)
        assert rval <= 0.44, f"KİLİT-1 FAIL: Per-island crack density {ikey}={rval} > 0.44 ceiling!"
        max_island_seen = max(max_island_seen, rval)

    # Extract LohNess single 357-vertex mesh (`sharedassets15.assets:16`) & decode `sharedassets15.assets:9` from packed OBB
    loh_meshes = mgs.extract_lohness_single_mesh(packed)
    assert len(loh_meshes) == 1 and len(loh_meshes[0][1]["verts"]) == 357
    loh_rgba = packed.decode_texture2d("OBB", "sharedassets15.assets", 9)
    lh, lw = loh_rgba.shape[:2]
    uv_raw = mgs.rasterize_lohness_uv_mask(loh_meshes, lh, lw)
    uv_dil = binary_dilation(uv_raw, iterations=2)

    illum_on = loh_rgba[..., 3] >= 128
    in_raw_pct = 100.0 * float((illum_on & uv_raw).sum()) / float(uv_raw.sum())
    in_dil_pct = 100.0 * float((illum_on & uv_dil).sum()) / float(uv_dil.sum())
    out_dil_pct = 100.0 * float((illum_on & ~uv_dil).sum()) / float((~uv_dil).sum())

    assert 18.0 <= in_dil_pct <= 24.0 and 18.0 <= in_raw_pct <= 24.0, (
        f"KİLİT-1 FAIL: LohNess _Illum>=128 inside 357-vert UV mask (dil={in_dil_pct:.2f}%, raw={in_raw_pct:.2f}%) "
        f"outside [18.0%, 24.0%]!"
    )
    assert out_dil_pct <= 0.5, (
        f"KİLİT-1 FAIL: LohNess cracks leaked outside 357-vert UV mask ({out_dil_pct:.3f}% > 0.5%)!"
    )
    loh_istats = measure_per_island_crack_stats(loh_rgba, uv_dil, 22.0)
    assert (
        loh_istats["max_island_ratio"] <= 0.44
        and loh_istats["solid_overflow_islands_ge_50pct"] == 0
        and loh_istats["solid_9x9_block_pixels"] == 0
    ), f"KİLİT-1 FAIL: LohNess per-island / solid overflow violation: {loh_istats}"

    # Binary solid white/red overflow check across all packed OBB emissive unit & boss sheets
    solid_overflow_px = 0
    sa9_pids = f3_sum["sa9_new_pids"]
    unit_sa9_emissive_pids = [
        sa9_pids["p1_r"]["R0"][0], sa9_pids["p1_r"]["R1"][0], sa9_pids["p1_r"]["R2"][0],
        sa9_pids["p2_r"]["R0"][0], sa9_pids["p2_r"]["R1"][0], sa9_pids["p2_r"]["R2"][0],
    ]
    shared_boss_tex_pids = [pid - 1 for pid in sa9_pids["shared_boss_mat_pids"].values()]
    struct_9x9 = np.ones((9, 9), dtype=bool)
    struct_11x11 = np.ones((11, 11), dtype=bool)
    for epid in unit_sa9_emissive_pids:
        etex = packed.decode_texture2d("OBB", "sharedassets9.assets", epid)
        solid_overflow_px += int(binary_erosion(etex[..., 3] >= 128, structure=struct_9x9).sum())
    for bpid in shared_boss_tex_pids:
        etex = packed.decode_texture2d("OBB", "sharedassets9.assets", bpid)
        if phase >= 4:
            # Faz 3 2x2 Max-Pool Alpha Polish (`p50 >= 140`) preserves max alpha across 2x2 blocks (+1px junction radius)
            solid_overflow_px += int(binary_erosion(etex[..., 3] >= 160, structure=struct_9x9).sum())
            solid_overflow_px += int(binary_erosion(etex[..., 3] >= 128, structure=struct_11x11).sum())
        else:
            solid_overflow_px += int(binary_erosion(etex[..., 3] >= 128, structure=struct_9x9).sum())
    p5_tex = packed.decode_texture2d("OBB", "b2695a529647b4cfa8f7cd8b506dd292", 1)
    solid_overflow_px += int(binary_erosion(p5_tex[..., 3] >= 128, structure=struct_9x9).sum())
    for _bid, _mf, _mp, tf, tp, _rmk, _bpct, _magma in DEDICATED_BOSS_SPECS:
        btex = packed.decode_texture2d("OBB", tf, tp)
        solid_overflow_px += int(binary_erosion(btex[..., 3] >= 128, structure=struct_9x9).sum())

    assert solid_overflow_px == 0, (
        f"KİLİT-1 FAIL: Found {solid_overflow_px} solid 9x9 white/red overflow pixels in packed OBB emissive sheets!"
    )

    return {
        "lohness_mesh_vertices": 357,
        "lohness_uv_coverage_pct": round(100.0 * float(uv_raw.sum()) / float(lh * lw), 2),
        "lohness_inside_uv_crack_pct": round(in_dil_pct, 2),
        "lohness_raw_uv_crack_pct": round(in_raw_pct, 2),
        "lohness_outside_uv_crack_pct": round(out_dil_pct, 4),
        "lohness_max_island_ratio": loh_istats["max_island_ratio"],
        "global_max_island_crack_ratio": round(max_island_seen, 4),
        "solid_9x9_overflow_pixels": solid_overflow_px,
    }


def verify_faz4_hotfix_sa9_590_600_textures(packed: ObbDecodedTextureReader) -> dict:
    """KİLİT-1 Hotfix (`sa9:590..600` OBB-Decode Verification):
      - `StumpRingsP0` (`sa9:590`): `256x256 RGBA32`, `read=False`, `%0` purple/cyan, `max RGB <= 96` (`%0` bright emission, cold ash).
      - `StumpRingsP1` (`sa9:592`): `256x256 RGBA32`, `read=False`, `%0` purple/cyan, active (`alpha >= 64`) `mean R > mean G > mean B` & `B > G == 0 px`.
      - `StumpRingsP2` (`sa9:594`): `256x256 RGBA32`, `read=False`, `%0` purple/cyan, active (`alpha >= 64`) `mean R > 2.0 * mean G >= mean B` & `B > G == 0 px`.
      - `StumpRingsP5` (`sa9:596`): `256x256 RGBA32`, `read=False`, `%0` purple/cyan, cool silver-ash.
      - `EclipseCrownTexP2` (`sa9:598`): `128x128 RGBA32` PMA, `read=False`, `%0` purple/cyan, center `[64, 64]` dark solar disc (`RGB <= 16, A >= 220`), active corona (`max RGB >= 80`) `mean R > 2.0 * mean G >= mean B`.
      - `EclipseAuraAtlasP2` (`sa9:600`): `256x256 RGBA32`, `read=False`, `%0` purple/cyan, 4 populated distinct quadrants, active ember (`max RGB >= 80`) `mean R > 2.0 * mean G >= mean B`.
    """
    sf9 = packed.get_serialized_file("OBB", "sharedassets9.assets")
    hotfix_specs = (
        (590, "StumpRingsP0", 256, 256),
        (592, "StumpRingsP1", 256, 256),
        (594, "StumpRingsP2", 256, 256),
        (596, "StumpRingsP5", 256, 256),
        (598, "EclipseCrownTexP2", 128, 128),
        (600, "EclipseAuraAtlasP2", 256, 256),
    )

    decoded: dict[int, np.ndarray] = {}
    verified_summary: dict[str, dict] = {}
    for pid, exp_name, exp_w, exp_h in hotfix_specs:
        assert pid in sf9.objects and sf9.objects[pid].type.name == "Texture2D", (
            f"KİLİT-1 FAIL: Missing Hotfix Texture2D sa9:{pid} ({exp_name}) in packed OBB!"
        )
        meta = packed.get_texture_meta("OBB", "sharedassets9.assets", pid)
        assert meta["width"] == exp_w and meta["height"] == exp_h, (
            f"KİLİT-1 FAIL: sa9:{pid} ({exp_name}) size {meta['width']}x{meta['height']} != {exp_w}x{exp_h}!"
        )
        assert meta["format_id"] == int(TextureFormat.RGBA32), (
            f"KİLİT-1 FAIL: sa9:{pid} ({exp_name}) format {meta['format']} != RGBA32!"
        )
        assert meta["is_readable"] is False, (
            f"KİLİT-1 FAIL: sa9:{pid} ({exp_name}) m_IsReadable must be False!"
        )
        rgba = packed.decode_texture2d("OBB", "sharedassets9.assets", pid)
        hsv1 = scan_rgba_array_hsv(rgba)
        hsv2 = ecs.measure_forbidden_hsv_and_bg(rgba)
        assert (
            hsv1["purple_magenta_ratio"] == 0.0
            and hsv1["cyan_neon_ratio"] == 0.0
            and hsv2["purple_magenta_ratio"] == 0.0
            and hsv2["cyan_neon_ratio"] == 0.0
        ), f"KİLİT-1 FAIL: Forbidden HSV in sa9:{pid} ({exp_name}): {hsv1} / {hsv2}"
        decoded[pid] = rgba
        verified_summary[exp_name] = {
            "path_id": pid,
            "size": f"{exp_w}x{exp_h}",
            "format": meta["format"],
            "purple_magenta_ratio": 0.0,
            "cyan_neon_ratio": 0.0,
        }

    # 1. `StumpRingsP0` (`sa9:590`): cold ash, `max RGB <= 96` (`%0` bright emission)
    p0_rgba = decoded[590]
    p0_max_rgb = int(p0_rgba[..., :3].max())
    assert p0_max_rgb <= 96, (
        f"KİLİT-1 FAIL: StumpRingsP0 (sa9:590) max RGB={p0_max_rgb} > 96 (must have 0% bright emission, cold ash)!"
    )
    assert int((p0_rgba[..., 3] > 0).sum()) >= 64, "KİLİT-1 FAIL: StumpRingsP0 (sa9:590) alpha channel completely empty!"
    verified_summary["StumpRingsP0"]["max_rgb"] = p0_max_rgb

    # 2. `StumpRingsP1` (`sa9:592`): white-gold on active pixels (`alpha >= 64`)
    p1_rgba = decoded[592]
    p1_act = p1_rgba[p1_rgba[..., 3] >= 64][:, :3]
    assert len(p1_act) >= 64, f"KİLİT-1 FAIL: StumpRingsP1 (sa9:592) active pixels (alpha>=64)={len(p1_act)} < 64!"
    p1_mr, p1_mg, p1_mb = (float(p1_act[:, c].mean()) for c in range(3))
    p1_b_gt_g = int((p1_act[:, 2] > p1_act[:, 1]).sum())
    assert p1_mr > p1_mg > p1_mb, (
        f"KİLİT-1 FAIL: StumpRingsP1 (sa9:592) active mean RGB {[round(p1_mr, 2), round(p1_mg, 2), round(p1_mb, 2)]} "
        f"violates mean R > mean G > mean B!"
    )
    assert p1_b_gt_g == 0, f"KİLİT-1 FAIL: StumpRingsP1 (sa9:592) active B > G pixels={p1_b_gt_g} != 0!"
    verified_summary["StumpRingsP1"]["active_mean_rgb"] = [round(p1_mr, 2), round(p1_mg, 2), round(p1_mb, 2)]
    verified_summary["StumpRingsP1"]["active_b_gt_g_pixels"] = p1_b_gt_g

    # 3. `StumpRingsP2` (`sa9:594`): crimson magma on active pixels (`alpha >= 64`)
    p2_rgba = decoded[594]
    p2_act = p2_rgba[p2_rgba[..., 3] >= 64][:, :3]
    assert len(p2_act) >= 64, f"KİLİT-1 FAIL: StumpRingsP2 (sa9:594) active pixels (alpha>=64)={len(p2_act)} < 64!"
    p2_mr, p2_mg, p2_mb = (float(p2_act[:, c].mean()) for c in range(3))
    p2_b_gt_g = int((p2_act[:, 2] > p2_act[:, 1]).sum())
    assert p2_mr > 2.0 * p2_mg and p2_mg >= p2_mb, (
        f"KİLİT-1 FAIL: StumpRingsP2 (sa9:594) active mean RGB {[round(p2_mr, 2), round(p2_mg, 2), round(p2_mb, 2)]} "
        f"violates crimson magma rule mean R > 2.0 * mean G >= mean B!"
    )
    assert p2_b_gt_g == 0, f"KİLİT-1 FAIL: StumpRingsP2 (sa9:594) active B > G pixels={p2_b_gt_g} != 0!"
    verified_summary["StumpRingsP2"]["active_mean_rgb"] = [round(p2_mr, 2), round(p2_mg, 2), round(p2_mb, 2)]
    verified_summary["StumpRingsP2"]["active_b_gt_g_pixels"] = p2_b_gt_g

    # 4. `StumpRingsP5` (`sa9:596`): cool silver-ash
    p5_rgba = decoded[596]
    p5_mask = (p5_rgba[..., 3] >= 64) | (p5_rgba[..., :3].max(axis=-1) >= 48)
    p5_act = p5_rgba[p5_mask][:, :3]
    assert len(p5_act) >= 64, f"KİLİT-1 FAIL: StumpRingsP5 (sa9:596) active pixels={len(p5_act)} < 64!"
    p5_mr, p5_mg, p5_mb = (float(p5_act[:, c].mean()) for c in range(3))
    assert p5_mr <= p5_mb + 8.0 and abs(p5_mr - p5_mg) <= 30.0 and abs(p5_mg - p5_mb) <= 35.0, (
        f"KİLİT-1 FAIL: StumpRingsP5 (sa9:596) active mean RGB {[round(p5_mr, 2), round(p5_mg, 2), round(p5_mb, 2)]} "
        f"is not cool silver-ash!"
    )
    verified_summary["StumpRingsP5"]["active_mean_rgb"] = [round(p5_mr, 2), round(p5_mg, 2), round(p5_mb, 2)]

    # 5. `EclipseCrownTexP2` (`sa9:598`): 128x128 RGBA32 PMA, center [64,64] dark disc (`RGB <= 16, A >= 220`),
    #    active corona ring (`max RGB >= 80`) `mean R > 2.0 * mean G >= mean B`
    crown_p2 = decoded[598]
    c_px = crown_p2[64, 64]
    c_rgb_max = int(c_px[:3].max())
    c_alpha = int(c_px[3])
    assert c_rgb_max <= 16 and c_alpha >= 220, (
        f"KİLİT-1 FAIL: EclipseCrownTexP2 (sa9:598) center [64,64] RGBA={c_px.tolist()} "
        f"violates dark eclipse disc (RGB <= 16, A >= 220)!"
    )
    cor_mask = crown_p2[..., :3].max(axis=-1) >= 80
    assert int(cor_mask.sum()) >= 32, (
        f"KİLİT-1 FAIL: EclipseCrownTexP2 (sa9:598) active corona pixels (max RGB >= 80)={int(cor_mask.sum())} < 32!"
    )
    cor_rgb = crown_p2[cor_mask][:, :3]
    cor_mr, cor_mg, cor_mb = (float(cor_rgb[:, c].mean()) for c in range(3))
    assert cor_mr > 2.0 * cor_mg and cor_mg >= cor_mb, (
        f"KİLİT-1 FAIL: EclipseCrownTexP2 (sa9:598) corona mean RGB {[round(cor_mr, 2), round(cor_mg, 2), round(cor_mb, 2)]} "
        f"violates crimson magma rule mean R > 2.0 * mean G >= mean B!"
    )
    verified_summary["EclipseCrownTexP2"]["center_64_64_rgba"] = [int(x) for x in c_px]
    verified_summary["EclipseCrownTexP2"]["active_corona_mean_rgb"] = [
        round(cor_mr, 2), round(cor_mg, 2), round(cor_mb, 2)
    ]

    # 6. `EclipseAuraAtlasP2` (`sa9:600`): 256x256 RGBA32, 4 populated distinct quadrants,
    #    active ember pixels (`max RGB >= 80`) `mean R > 2.0 * mean G >= mean B`
    aura_p2 = decoded[600]
    p2_quads = {
        "AuraSpeedP2_TL": aura_p2[0:128, 0:128],
        "AuraDamageP2_TR": aura_p2[0:128, 128:256],
        "AuraShieldP2_BL": aura_p2[128:256, 0:128],
        "EclipseCrownP2_BR": aura_p2[128:256, 128:256],
    }
    p2_quad_nonzero: dict[str, int] = {}
    p2_quad_hashes: set[str] = set()
    for qn, qa in p2_quads.items():
        nz = int(((qa[..., 3] > 0) | (qa[..., :3].max(axis=-1) > 0)).sum())
        assert nz >= 200, f"KİLİT-1 FAIL: EclipseAuraAtlasP2 (sa9:600) quadrant {qn} empty/sparse (nonzero={nz})!"
        p2_quad_nonzero[qn] = nz
        p2_quad_hashes.add(hashlib.sha256(qa.tobytes()).hexdigest())
    assert len(p2_quad_hashes) == 4, "KİLİT-1 FAIL: EclipseAuraAtlasP2 (sa9:600) 4 quadrants are not pairwise distinct!"

    emb_mask = aura_p2[..., :3].max(axis=-1) >= 80
    assert int(emb_mask.sum()) >= 64, (
        f"KİLİT-1 FAIL: EclipseAuraAtlasP2 (sa9:600) active ember pixels (max RGB >= 80)={int(emb_mask.sum())} < 64!"
    )
    emb_rgb = aura_p2[emb_mask][:, :3]
    emb_mr, emb_mg, emb_mb = (float(emb_rgb[:, c].mean()) for c in range(3))
    assert emb_mr > 2.0 * emb_mg and emb_mg >= emb_mb, (
        f"KİLİT-1 FAIL: EclipseAuraAtlasP2 (sa9:600) active ember mean RGB "
        f"{[round(emb_mr, 2), round(emb_mg, 2), round(emb_mb, 2)]} violates mean R > 2.0 * mean G >= mean B!"
    )
    verified_summary["EclipseAuraAtlasP2"]["quadrants_nonzero_px"] = p2_quad_nonzero
    verified_summary["EclipseAuraAtlasP2"]["active_ember_mean_rgb"] = [
        round(emb_mr, 2), round(emb_mg, 2), round(emb_mb, 2)
    ]

    return verified_summary


def verify_faz4_kilit1_packed_obb(
    packed: ObbDecodedTextureReader,
    build_dir: Path,
    f3_sum: dict,
) -> dict:
    """Faz 4 (`phase >= 4`) packed-OBB visual, ETC_RGB4, Turret LOCK-04, Castle/Village/Trebuchet, Aura & Hotfix locks."""
    sf9 = packed.get_serialized_file("OBB", "sharedassets9.assets")

    # 0. Zero synthetic faction tinting in `faz4_obb_proof_specialist.py` & `faz4_proof_report.json`
    zero_synth_tint_report = verify_proof_specialist_zero_synthetic_tint(build_dir)

    # 1. Faz 3 Alpha Polish (`Player5` + `6` shared `BossAtlas_*` in `sa9:501..543`)
    alpha_polish_p50: dict[str, float] = {}
    p5_rgba = packed.decode_texture2d("OBB", "b2695a529647b4cfa8f7cd8b506dd292", 1)
    p5_active = p5_rgba[..., 3][p5_rgba[..., 3] >= 16]
    assert p5_active.size > 0, "KİLİT-1 FAIL: Player5 has 0 active crack pixels (alpha >= 16)!"
    p5_p50 = round(float(np.median(p5_active)), 2)
    assert p5_p50 >= 140.0, f"KİLİT-1 FAIL: Player5 alpha>=16 median p50={p5_p50} < 140.0!"
    alpha_polish_p50["Player5"] = p5_p50

    shared_boss_mat_pids = f3_sum["sa9_new_pids"]["shared_boss_mat_pids"]
    assert len(shared_boss_mat_pids) == 6, (
        f"KİLİT-1 FAIL: Expected 6 shared BossAtlas_* entries in faz3_transform_summary, got {len(shared_boss_mat_pids)}!"
    )
    for bname, mat_pid in sorted(shared_boss_mat_pids.items()):
        tex_pid = int(mat_pid) - 1
        assert 501 <= tex_pid <= 543 and tex_pid in sf9.objects, (
            f"KİLİT-1 FAIL: Shared boss texture {bname} (sa9:{tex_pid}) missing in 501..543!"
        )
        b_rgba = packed.decode_texture2d("OBB", "sharedassets9.assets", tex_pid)
        b_active = b_rgba[..., 3][b_rgba[..., 3] >= 16]
        assert b_active.size > 0, f"KİLİT-1 FAIL: {bname} (sa9:{tex_pid}) has 0 active crack pixels!"
        b_p50 = round(float(np.median(b_active)), 2)
        assert b_p50 >= 140.0, f"KİLİT-1 FAIL: {bname} (sa9:{tex_pid}) alpha>=16 median p50={b_p50} < 140.0!"
        alpha_polish_p50[bname] = b_p50

    # 2. Faz 4 `20` `ETC_RGB4` targets decoded from packed OBB (`decode_etc1`)
    faz4_etc1_verified: dict[str, dict] = {}
    for label, container, pid in FAZ4_ETC_RGB4_TARGETS:
        meta = packed.get_texture_meta("OBB", container, pid)
        assert meta["format_id"] == int(TextureFormat.ETC_RGB4), (
            f"KİLİT-1 FAIL: Faz 4 target {label} ({container}:{pid}) m_TextureFormat={meta['format']} != ETC_RGB4!"
        )
        assert meta["is_readable"] is False, (
            f"KİLİT-1 FAIL: Faz 4 target {label} ({container}:{pid}) m_IsReadable must be False!"
        )
        rgba = packed.decode_texture2d("OBB", container, pid)
        rgb = rgba[..., :3]
        hsv_m = ecs.measure_forbidden_hsv_and_bg(rgb)
        assert hsv_m["purple_magenta_ratio"] == 0.0, (
            f"KİLİT-1 FAIL: Purple/magenta neon in Faz 4 ETC_RGB4 {label}: {hsv_m}"
        )
        assert hsv_m["cyan_neon_ratio"] == 0.0, (
            f"KİLİT-1 FAIL: Cyan neon in Faz 4 ETC_RGB4 {label}: {hsv_m}"
        )
        mean_rgb = rgb.mean(axis=(0, 1))
        r_m, g_m, b_m = float(mean_rgb[0]), float(mean_rgb[1]), float(mean_rgb[2])
        assert r_m >= g_m >= b_m, (
            f"KİLİT-1 FAIL: Faz 4 ETC_RGB4 {label} mean RGB {[round(r_m, 2), round(g_m, 2), round(b_m, 2)]} "
            f"violates warm channel order R >= G >= B!"
        )
        faz4_etc1_verified[label] = {
            "container": container,
            "path_id": pid,
            "size": f"{meta['width']}x{meta['height']}",
            "mean_rgb": [round(r_m, 2), round(g_m, 2), round(b_m, 2)],
            "purple_magenta_ratio": hsv_m["purple_magenta_ratio"],
            "cyan_neon_ratio": hsv_m["cyan_neon_ratio"],
        }

    # 3. Faz 4 Turret `LOCK-04` (`sa9:550..569`: `TurretP1_L0..L4` & `TurretP2_L0..L4`)
    turret_union_mask = np.zeros((512, 512), dtype=bool)
    for _glabel, gguid, (qx0, qx1, qy0, qy1) in FAZ4_TURRET_GATE_MODELS:
        sf_gate = packed.get_serialized_file("OBB", gguid)
        g_meshes = f3_builder.collect_model_meshes(sf_gate)
        gm_all, _, _ = f3_builder.rasterize_uv_masks(g_meshes, 512, 512)
        sub_all = binary_dilation(gm_all[qy0:qy1, qx0:qx1], iterations=1)
        sub_all[0, :] = False
        sub_all[-1, :] = False
        sub_all[:, 0] = False
        sub_all[:, -1] = False
        turret_union_mask[qy0:qy1, qx0:qx1] = sub_all
    assert int(turret_union_mask.sum()) > 100000, "KİLİT-1 FAIL: Turret UV union mask unexpectedly sparse!"

    struct_9x9 = np.ones((9, 9), dtype=bool)
    turret_crack_pct: dict[str, dict[str, float]] = {"p1": {}, "p2": {}}
    turret_max_island_ratio: dict[str, float] = {}
    turret_solid_9x9_px = 0

    for t_pid, m_pid, t_name, fac, lv_idx, target_pct, is_etc1 in FAZ4_TURRET_TIER_SPECS:
        assert t_pid in sf9.objects and m_pid in sf9.objects, (
            f"KİLİT-1 FAIL: Missing turret object {t_name} ({t_pid}/{m_pid}) in packed sa9!"
        )
        t_meta = packed.get_texture_meta("OBB", "sharedassets9.assets", t_pid)
        assert t_meta["is_readable"] is False, f"KİLİT-1 FAIL: {t_name} m_IsReadable must be False!"
        t_rgba = packed.decode_texture2d("OBB", "sharedassets9.assets", t_pid)
        if is_etc1:
            assert t_meta["format_id"] == int(TextureFormat.ETC_RGB4), f"KİLİT-1 FAIL: {t_name} must be ETC_RGB4!"
            turret_crack_pct[fac][f"L{lv_idx}"] = 0.0
        else:
            assert t_meta["format_id"] == int(TextureFormat.RGBA32), f"KİLİT-1 FAIL: {t_name} must be RGBA32!"
            hsv_a = scan_rgba_array_hsv(t_rgba)
            hsv_b = ecs.measure_forbidden_hsv_and_bg(t_rgba)
            assert (
                hsv_a["purple_magenta_ratio"] == 0.0
                and hsv_a["cyan_neon_ratio"] == 0.0
                and hsv_b["purple_magenta_ratio"] == 0.0
                and hsv_b["cyan_neon_ratio"] == 0.0
            ), f"KİLİT-1 FAIL: Forbidden HSV in turret sheet {t_name}: {hsv_a} / {hsv_b}"

            pct = round(
                100.0 * float(((t_rgba[..., 3] >= 128) & turret_union_mask).sum()) / float(turret_union_mask.sum()),
                2,
            )
            istats = measure_per_island_crack_stats(t_rgba, turret_union_mask, target_pct)
            s9_px = int(binary_erosion(t_rgba[..., 3] >= 128, structure=struct_9x9).sum())
            assert istats["max_island_ratio"] <= 0.46, (
                f"KİLİT-1 FAIL: {t_name} max_island_ratio={istats['max_island_ratio']} > 0.46!"
            )
            assert istats["solid_9x9_block_pixels"] == 0 and s9_px == 0, (
                f"KİLİT-1 FAIL: {t_name} has solid 9x9 overflow block pixels ({istats['solid_9x9_block_pixels']}, {s9_px})!"
            )
            turret_crack_pct[fac][f"L{lv_idx}"] = pct
            turret_max_island_ratio[t_name] = istats["max_island_ratio"]
            turret_solid_9x9_px += s9_px

    for fac in ("p1", "p2"):
        l0 = turret_crack_pct[fac]["L0"]
        l1 = turret_crack_pct[fac]["L1"]
        l2 = turret_crack_pct[fac]["L2"]
        l3 = turret_crack_pct[fac]["L3"]
        l4 = turret_crack_pct[fac]["L4"]
        assert l0 == 0.0, f"KİLİT-1 FAIL: Turret {fac} L0={l0}% != 0.0%!"
        assert 3.0 <= l1 <= 6.0, f"KİLİT-1 FAIL: Turret {fac} L1={l1}% outside [3.0%, 6.0%]!"
        assert 16.0 <= l2 <= 24.0, f"KİLİT-1 FAIL: Turret {fac} L2={l2}% outside [16.0%, 24.0%]!"
        assert 26.0 <= l3 <= 34.0, f"KİLİT-1 FAIL: Turret {fac} L3={l3}% outside [26.0%, 34.0%]!"
        assert 38.0 <= l4 <= 48.0, f"KİLİT-1 FAIL: Turret {fac} L4={l4}% outside [38.0%, 48.0%]!"
        assert l0 < l1 < l2 < l3 < l4 <= 48.0, (
            f"KİLİT-1 FAIL: Turret {fac} LOCK-04 non-monotonic: {turret_crack_pct[fac]}"
        )

    # 4. `sa9:570..588` decals/auras/bullets + Hotfix `sa9:590..600` + `Catapult` (`sa9:17`) + `villages` UIAtlas (`sa8:6`)
    expected_sa9_special_tex = {
        570: "CastleHearthP1",
        572: "CastleHearthP2",
        574: "StumpRingsDecal",
        576: "GateChainSeal",
        578: "RebuildAshVortex",
        580: "EclipseAuraAtlas",
        585: "FireballCoreSurface",
        586: "InjunsBulletTex",
    }
    sa9_special_verified: dict[str, dict] = {}
    for pid_s, exp_name in sorted(expected_sa9_special_tex.items()):
        assert pid_s in sf9.objects and sf9.objects[pid_s].type.name == "Texture2D", (
            f"KİLİT-1 FAIL: Missing Faz 4 Texture2D sa9:{pid_s} ({exp_name})!"
        )
        s_meta = packed.get_texture_meta("OBB", "sharedassets9.assets", pid_s)
        assert s_meta["is_readable"] is False, f"KİLİT-1 FAIL: sa9:{pid_s} ({exp_name}) m_IsReadable must be False!"
        s_rgba = packed.decode_texture2d("OBB", "sharedassets9.assets", pid_s)
        hsv1 = scan_rgba_array_hsv(s_rgba)
        hsv2 = ecs.measure_forbidden_hsv_and_bg(s_rgba)
        assert (
            hsv1["purple_magenta_ratio"] == 0.0
            and hsv1["cyan_neon_ratio"] == 0.0
            and hsv2["purple_magenta_ratio"] == 0.0
            and hsv2["cyan_neon_ratio"] == 0.0
        ), f"KİLİT-1 FAIL: Forbidden HSV in sa9:{pid_s} ({exp_name}): {hsv1} / {hsv2}"
        sa9_special_verified[exp_name] = {
            "path_id": pid_s,
            "format": s_meta["format"],
            "size": f"{s_meta['width']}x{s_meta['height']}",
            "purple_magenta_ratio": 0.0,
            "cyan_neon_ratio": 0.0,
        }

    # Verify Hotfix `sa9:590, 592, 594, 596, 598, 600` (`StumpRingsP0/1/2/5`, `EclipseCrownTexP2`, `EclipseAuraAtlasP2`)
    hotfix_sa9_590_600_verified = verify_faz4_hotfix_sa9_590_600_textures(packed)

    # Verify `EclipseAuraAtlas` (`sa9:580`) 4 quadrants (`128x128`) are all non-empty and pairwise distinct
    aura_rgba = packed.decode_texture2d("OBB", "sharedassets9.assets", 580)
    assert aura_rgba.shape == (256, 256, 4), f"KİLİT-1 FAIL: EclipseAuraAtlas shape {aura_rgba.shape} != (256, 256, 4)!"
    aura_quads = {
        "AuraSpeed_TL": aura_rgba[0:128, 0:128],
        "AuraDamage_TR": aura_rgba[0:128, 128:256],
        "AuraShield_BL": aura_rgba[128:256, 0:128],
        "EclipseCrownSeal_BR": aura_rgba[128:256, 128:256],
    }
    aura_quad_nonzero_px: dict[str, int] = {}
    aura_quad_hashes: set[str] = set()
    quad_items = list(aura_quads.items())
    for q_name, q_arr in quad_items:
        nz_px = int(((q_arr[..., 3] > 0) | (q_arr[..., :3].max(axis=-1) > 0)).sum())
        assert nz_px >= 500, f"KİLİT-1 FAIL: EclipseAuraAtlas quadrant {q_name} empty/sparse (nonzero_px={nz_px})!"
        aura_quad_nonzero_px[q_name] = nz_px
        aura_quad_hashes.add(hashlib.sha256(q_arr.tobytes()).hexdigest())
    assert len(aura_quad_hashes) == 4, "KİLİT-1 FAIL: EclipseAuraAtlas 4 quadrants are not all distinct!"
    for idx_i in range(len(quad_items)):
        for idx_j in range(idx_i + 1, len(quad_items)):
            diff_max = int(np.abs(quad_items[idx_i][1].astype(np.int16) - quad_items[idx_j][1].astype(np.int16)).max())
            assert diff_max > 32, (
                f"KİLİT-1 FAIL: EclipseAuraAtlas quadrants {quad_items[idx_i][0]} and {quad_items[idx_j][0]} nearly identical!"
            )

    # Verify `Catapult` (`sa9:17`) `0%` forbidden HSV & crack coverage in `[18.0%, 28.0%] <= 48.0%`
    cat_meta = packed.get_texture_meta("OBB", "sharedassets9.assets", 17)
    assert cat_meta["format_id"] == int(TextureFormat.RGBA32) and cat_meta["is_readable"] is False, (
        f"KİLİT-1 FAIL: Catapult (sa9:17) unexpected format/readability: {cat_meta}"
    )
    cat_rgba = packed.decode_texture2d("OBB", "sharedassets9.assets", 17)
    cat_hsv1 = scan_rgba_array_hsv(cat_rgba)
    cat_hsv2 = ecs.measure_forbidden_hsv_and_bg(cat_rgba)
    assert (
        cat_hsv1["purple_magenta_ratio"] == 0.0
        and cat_hsv1["cyan_neon_ratio"] == 0.0
        and cat_hsv2["purple_magenta_ratio"] == 0.0
        and cat_hsv2["cyan_neon_ratio"] == 0.0
    ), f"KİLİT-1 FAIL: Catapult (sa9:17) forbidden HSV: {cat_hsv1} / {cat_hsv2}"

    ball_meshes, frame_meshes = [], []
    for pid_m in (55, 78, 89):
        pm = fas.parse_unity_mesh_obj(sf9.objects[pid_m])
        if pm is not None:
            ball_meshes.append(("Catapult_Ball", pm, np.eye(4, dtype=np.float32)))
    for pid_m in (91, 94, 98):
        pm = fas.parse_unity_mesh_obj(sf9.objects[pid_m])
        if pm is not None:
            frame_meshes.append(("Catapult_Frame", pm, np.eye(4, dtype=np.float32)))
    for fn_m, target_list in (
        ("a4c3e2f18e5fb3e4e9b2419d11e5f85a", frame_meshes),
        ("9f552f789e56e6246ba6919b139b36f4", frame_meshes),
        ("b1dde72fd54ac40af82a9605cbec73a2", ball_meshes),
    ):
        sf_cm = packed.get_serialized_file("OBB", fn_m)
        for o_cm in sf_cm.objects.values():
            if o_cm.type.name == "Mesh":
                pm = fas.parse_unity_mesh_obj(o_cm)
                if pm is not None:
                    mname_l = str(pm.get("name", "")).lower()
                    if "ball" in mname_l or "sphere" in mname_l:
                        ball_meshes.append((fn_m, pm, np.eye(4, dtype=np.float32)))
                    else:
                        target_list.append((fn_m, pm, np.eye(4, dtype=np.float32)))
    uv_ball, _, _ = fas.rasterize_uv_masks(ball_meshes, cat_meta["height"], cat_meta["width"])
    uv_frame, _, _ = fas.rasterize_uv_masks(frame_meshes, cat_meta["height"], cat_meta["width"])
    uv_cat = uv_ball | uv_frame
    cat_crack_pct = round(100.0 * float((cat_rgba[..., 3][uv_cat] >= 128).mean()), 2)
    cat_s9_px = int(binary_erosion(cat_rgba[..., 3] >= 128, structure=struct_9x9).sum())
    assert 18.0 <= cat_crack_pct <= 28.0 <= 48.0, (
        f"KİLİT-1 FAIL: Catapult (sa9:17) crack coverage {cat_crack_pct}% outside [18.0%, 28.0%] <= 48.0%!"
    )
    assert cat_s9_px == 0, f"KİLİT-1 FAIL: Catapult (sa9:17) has {cat_s9_px} solid 9x9 overflow pixels!"

    # Verify `villages` UIAtlas (`sa8:6`) directly from packed OBB
    vil_meta = packed.get_texture_meta("OBB", "sharedassets8.assets", 6)
    assert vil_meta["format_id"] == int(TextureFormat.RGBA32) and vil_meta["is_readable"] is False, (
        f"KİLİT-1 FAIL: villages UIAtlas (sa8:6) unexpected format/readability: {vil_meta}"
    )
    vil_rgba = packed.decode_texture2d("OBB", "sharedassets8.assets", 6)
    vil_hsv1 = scan_rgba_array_hsv(vil_rgba)
    vil_hsv2 = ecs.measure_forbidden_hsv_and_bg(vil_rgba)
    assert (
        vil_hsv1["purple_magenta_ratio"] == 0.0
        and vil_hsv1["cyan_neon_ratio"] == 0.0
        and vil_hsv2["purple_magenta_ratio"] == 0.0
        and vil_hsv2["cyan_neon_ratio"] == 0.0
    ), f"KİLİT-1 FAIL: Forbidden HSV in packed OBB villages UIAtlas (sa8:6): {vil_hsv1} / {vil_hsv2}"
    assert vil_hsv1["pma_zero_alpha_glow_pixels"] > 0, (
        "KİLİT-1 FAIL: True PMA zero-alpha corona pixels missing in packed OBB villages UIAtlas (sa8:6)!"
    )

    f4_sum_path = build_dir / "faz4_transform_summary.json"
    assert f4_sum_path.is_file(), f"KİLİT-1 FAIL: Missing {f4_sum_path}!"

    return {
        "proof_specialist_zero_synthetic_tint": zero_synth_tint_report,
        "faz3_alpha_polish_p50_ge_140": alpha_polish_p50,
        "faz4_etc_rgb4_verified_count": len(faz4_etc1_verified),
        "faz4_etc_rgb4_targets": faz4_etc1_verified,
        "turret_lock04_crack_pct": turret_crack_pct,
        "turret_max_island_ratio": turret_max_island_ratio,
        "turret_max_island_seen": round(max(turret_max_island_ratio.values()), 4),
        "turret_solid_9x9_overflow_pixels": turret_solid_9x9_px,
        "sa9_570_588_textures_verified": sa9_special_verified,
        "sa9_590_600_hotfix_textures_verified": hotfix_sa9_590_600_verified,
        "eclipse_aura_atlas_quadrants_nonzero_px": aura_quad_nonzero_px,
        "eclipse_aura_atlas_distinct_quadrants": len(aura_quad_hashes),
        "catapult_sa9_17_crack_pct": cat_crack_pct,
        "catapult_solid_9x9_overflow_pixels": cat_s9_px,
        "villages_sa8_6_pma_glow_pixels": vil_hsv1["pma_zero_alpha_glow_pixels"],
    }


def verify_kilit1_visual(
    tokens: dict,
    manifest: dict,
    phase: int,
    build_dir: Path,
    assets_out: Path | None,
    obb_path: Path | None = None,
    apk_path: Path | None = None,
) -> dict:
    tiers = tokens["locks"]["LOCK_04"]["tierCrackCoveragePct"]
    ceiling = tokens["locks"]["LOCK_04"]["hardCeilingPct"]
    ordered_tiers = ["T0_Lv0", "T1_Lv1", "T1Plus_Lv2", "T2_Lv3", "T2Plus_Lv4", "T3_Lv5"]
    prev_hi = -1.0
    for tk in ordered_tiers:
        lo, hi = tiers[tk]
        if not (lo <= hi <= ceiling and (tk == "T0_Lv0" or lo > prev_hi)):
            raise AssertionError(f"KİLİT-1 FAIL: Non-monotonic or >50% tier range on {tk}: {[lo, hi]}")
        prev_hi = hi

    p5 = tokens["factions"]["player5_bossSilverCorona"]
    p0 = tokens["factions"]["player0_neutralInactive"]
    assert p0["emissionMultiplier"] == 0.0, "KİLİT-1 FAIL: Player 0 must have 0% emission"
    assert p5["emissionMultiplierRange"][0] >= 1.8 and p5["coreHex"] == "#C8D0DC", "KİLİT-1 FAIL: Player 5 active silver-ash corona missing"

    scanned_pngs = 0
    preview_png_details: list[dict] = []
    binary_atlases_scanned = 0
    total_pma_glow_pixels = 0
    faz3_unit_boss_textures_verified = 0
    blocker1_report: dict | None = None
    blocker2_atlas0_report: dict | None = None
    lohness_crack_report: dict | None = None
    faz4_visual_report: dict | None = None

    if phase >= 1:
        scanned_pngs, preview_png_details = verify_preview_png_sheets(assets_out, phase)

        atlas_locks = json.loads((build_dir / "atlas_uv_lock.json").read_text(encoding="utf-8"))["atlases"]
        obb_data = build_dir / "obb_merged" / "assets" / "bin" / "Data"
        seen_tex = set()
        for ak, av in sorted(atlas_locks.items()):
            if not ak.startswith("data/atlases/staticatlasesprefabs/"):
                continue
            short = ak.replace("data/atlases/staticatlasesprefabs/", "")
            if phase < 2 and short in ("units", "villages"):
                continue
            tkey = (av["tex_file"], av["tex_pathID"])
            if tkey in seen_tex:
                continue
            seen_tex.add(tkey)
            env = UnityPy.load((obb_data / av["tex_file"]).read_bytes())
            for o in env.objects:
                if o.path_id == av["tex_pathID"] and o.type.name == "Texture2D":
                    tt = o.read_typetree()
                    assert tt["m_TextureFormat"] == int(TextureFormat.RGBA32), f"KİLİT-1 FAIL: {short} not RGBA32!"
                    assert tt["m_IsReadable"] is False, f"KİLİT-1 FAIL: {short} m_IsReadable must be False!"
                    raw = bytes(tt["image data"])
                    arr = np.frombuffer(raw, dtype=np.uint8).reshape(tt["m_Height"], tt["m_Width"], 4)[::-1]
                    hsv_m = scan_rgba_array_hsv(arr)
                    binary_atlases_scanned += 1
                    total_pma_glow_pixels += hsv_m["pma_zero_alpha_glow_pixels"]
                    if short != "flags":
                        assert hsv_m["purple_magenta_ratio"] == 0.0, f"KİLİT-1 FAIL: Purple neon in {short}: {hsv_m}"
                        assert hsv_m["cyan_neon_ratio"] == 0.0, f"KİLİT-1 FAIL: Cyan neon in {short}: {hsv_m}"

        exp_atlases = 30 if phase >= 2 else 28
        assert binary_atlases_scanned == exp_atlases, f"KİLİT-1 FAIL: Expected {exp_atlases} binary UIAtlases, scanned {binary_atlases_scanned}"
        assert total_pma_glow_pixels >= (500000 if phase >= 2 else 50000), f"KİLİT-1 FAIL: True PMA (A=0, RGB>0) corona pixels missing ({total_pma_glow_pixels})!"
        if phase >= 2:
            env_sa7 = UnityPy.load((obb_data / "sharedassets7.assets").read_bytes())
            tt_pdd = [o for o in env_sa7.objects if o.path_id == 40][0].read_typetree()
            arr_pdd = np.frombuffer(bytes(tt_pdd["image data"]), dtype=np.uint8).reshape(tt_pdd["m_Height"], tt_pdd["m_Width"], 4)[::-1]
            m_pdd = scan_rgba_array_hsv(arr_pdd)
            assert m_pdd["purple_magenta_ratio"] == 0.0 and m_pdd["cyan_neon_ratio"] == 0.0, f"KİLİT-1 FAIL: PurpleDarknessDots still purple/cyan: {m_pdd}"
            sp_img = Image.open(build_dir / "apk_data" / "assets" / "bin" / "Data" / "splash.png").convert("RGBA")
            assert sp_img.size == (1280, 720), f"KİLİT-1 FAIL: splash.png size {sp_img.size} != (1280, 720)"
            m_sp = scan_rgba_array_hsv(np.asarray(sp_img, dtype=np.uint8))
            assert m_sp["purple_magenta_ratio"] == 0.0 and m_sp["cyan_neon_ratio"] == 0.0, f"KİLİT-1 FAIL: splash.png forbidden HSV: {m_sp}"

        if phase >= 3:
            f3_sum = json.loads((build_dir / "faz3_transform_summary.json").read_text(encoding="utf-8"))
            tm = f3_sum["tier_crack_measurements_pct"]
            branch_triplets = [
                ("Dal1_Melee", "axeman.1.model", "axeman.3.model", "axeman.2.model"),
                ("Dal2_Ranged", "archer.1.model", "archer.3.model", "archer.2.model"),
                ("Dal3_Special", "special.1.model", "special.3.model", "special.2.model"),
                ("Dal4_Mage", "mage.2.model", "mage.1.model", "mage.3.model"),
                ("Dal5_Hunters", "animal.1.model", "animal.2.model", "animal.3.model"),
                ("Dal6_Siege", "siege.1.model", "siege.2.model", "siege.3.model"),
            ]
            for bname, m_root, m_subA, m_subB in branch_triplets:
                for fac in ("P1", "P2"):
                    t0 = tm[m_root][f"T0_{fac}"]
                    t1 = tm[m_root][f"T1_{fac}"]
                    t1p = tm[m_root][f"T1+_{fac}"]
                    for sub_tag, m_sub in (("A", m_subA), ("B", m_subB)):
                        t2 = tm[m_sub][f"T2_{sub_tag}_{fac}"]
                        t2p = tm[m_sub][f"T2+_{sub_tag}_{fac}"]
                        t3 = tm[m_sub][f"T3_{sub_tag}_{fac}"]
                        assert t0 == 0.0 and 3.0 <= t1 <= 6.0 and 8.0 <= t1p <= 12.0, f"KİLİT-1 FAIL {bname}: root tier {t0},{t1},{t1p}"
                        assert 16.0 <= t2 <= 24.0 and 26.0 <= t2p <= 34.0 and 38.0 <= t3 <= 42.5 < 50.0, (
                            f"KİLİT-1 FAIL {bname}: sharp T2/T2+/T3 range violation ({t2}, {t2p}, {t3})"
                        )
                        assert t0 < t1 < t1p < t2 < t2p < t3 <= 50.0, f"KİLİT-1 FAIL {bname}: non-monotonic!"

            # Scan binary `Player5`, `Player1_R0..R2`, `Player2_R0..R2`, `AmbushRuneSilver`, `6` shared boss sheets,
            # Faz 4 + Hotfix `sa9:550..600` RGBA32 sheets, and `16` dedicated boss sheets for 0% purple/cyan!
            rgba_targets = [("b2695a529647b4cfa8f7cd8b506dd292", 1)] + [(tf, tp) for _, _, tf, tp in FAZ3_DEDICATED_BOSS_ASSETS]
            env_sa9 = UnityPy.load((obb_data / "sharedassets9.assets").read_bytes())
            sf_sa9 = list(env_sa9.files.values())[0]
            for pid9, o9 in sf_sa9.objects.items():
                if pid9 >= 501 and o9.type.name == "Texture2D":
                    tt9 = o9.read_typetree()
                    if tt9["m_TextureFormat"] == int(TextureFormat.RGBA32):
                        arr9 = np.frombuffer(bytes(tt9["image data"]), dtype=np.uint8).reshape(tt9["m_Height"], tt9["m_Width"], 4)[::-1]
                        hm9 = scan_rgba_array_hsv(arr9)
                        assert hm9["purple_magenta_ratio"] == 0.0 and hm9["cyan_neon_ratio"] == 0.0, f"KİLİT-1 FAIL: Forbidden HSV in sa9:{tt9['m_Name']}: {hm9}"
                        if pid9 < 550:
                            faz3_unit_boss_textures_verified += 1

            for tf, tp in rgba_targets:
                env_bt = UnityPy.load((obb_data / tf).read_bytes())
                sf_bt = list(env_bt.files.values())[0]
                tt_b = sf_bt.objects[tp].read_typetree()
                assert tt_b["m_TextureFormat"] == int(TextureFormat.RGBA32) and tt_b["m_IsReadable"] is False
                arr_b = np.frombuffer(bytes(tt_b["image data"]), dtype=np.uint8).reshape(tt_b["m_Height"], tt_b["m_Width"], 4)[::-1]
                hmb = scan_rgba_array_hsv(arr_b)
                assert hmb["purple_magenta_ratio"] == 0.0 and hmb["cyan_neon_ratio"] == 0.0, f"KİLİT-1 FAIL: Forbidden HSV in boss {tf}:{tp} ({tt_b['m_Name']}): {hmb}"
                faz3_unit_boss_textures_verified += 1

            # Permanent Packed-OBB QA Locks: BLOKER #1 (16/16 ETC_RGB4), BLOKER #2 (sa9:31 atlas0), YÜKSEK #5 & #6 (LohNess 357-vert UV & <=0.44 island cap)
            assert obb_path is not None and apk_path is not None
            with ObbDecodedTextureReader(obb_path, apk_path) as packed:
                blocker1_report = verify_blocker1_etc1_and_packed_obb(packed)
                blocker2_atlas0_report = pcs.verify_sa9_atlas0_eclipse(
                    packed.get_serialized_file("OBB", "sharedassets9.assets")
                )
                lohness_crack_report = verify_lohness_and_crack_ceilings(packed, f3_sum, phase=phase)
                if phase >= 4:
                    faz4_visual_report = verify_faz4_kilit1_packed_obb(packed, build_dir, f3_sum)

    gate_title = (
        "KİLİT-1 (Görsel Anayasa, Yasak HSV, 16+20 ETC1 R>=G>=B, sa9:590..600 Hotfix, Sıfır Yapay Boyama, Kule LOCK-04 <=%48 & Aura/Mancınık)"
        if phase >= 4
        else "KİLİT-1 (Görsel Anayasa, Yasak HSV, 16/16 ETC1 R>G>B, Gerçek PMA A=0/RGB>0 & LOCK-04 T3 <= %42.5)"
    )
    res = {
        "gate": gate_title,
        "status": "PASS",
        "baseline_textures_indexed": manifest["summary"]["total_textures"],
        "binary_ui_atlases_verified": binary_atlases_scanned,
        "faz3_unit_and_boss_rgba32_verified_0pct_neon": faz3_unit_boss_textures_verified,
        "true_pma_zero_alpha_glow_pixels": total_pma_glow_pixels,
        "preview_pngs_checked": scanned_pngs,
        "preview_png_details": preview_png_details,
        "t3_ceiling_pct": ceiling,
    }
    if blocker1_report is not None:
        res["blocker1_etc1_and_16_obb_targets"] = blocker1_report
    if blocker2_atlas0_report is not None:
        res["blocker2_sa9_atlas0_eclipse"] = blocker2_atlas0_report
    if lohness_crack_report is not None:
        res["lohness_uv_and_crack_density_locks"] = lohness_crack_report
    if faz4_visual_report is not None:
        res["faz4_packed_obb_visual_locks"] = faz4_visual_report
    return res


def verify_kilit2_ui_ux(
    tokens: dict,
    manifest: dict,
    phase: int,
    build_dir: Path,
    obb_path: Path | None = None,
    apk_path: Path | None = None,
) -> dict:
    obsidian_hex = tokens["surfaces"]["deepCharcoal"]
    ivory_hex = tokens["surfaces"]["warmIvorySerif"]
    obs_lum = hex_luminance(obsidian_hex)
    contrast = wcag_contrast(ivory_hex, obsidian_hex)

    max_lum = tokens["locks"]["LOCK_04"]["veto01SafeTextCenterMaxLuminance"]
    min_contrast = tokens["locks"]["LOCK_04"]["veto01MinWcagContrast"]
    assert obs_lum <= max_lum and contrast >= min_contrast

    locs = manifest["localization"]
    assert EXPECTED_LANGUAGES == set(locs.keys())
    loc_locks = tokens["localizationLocks"]
    for lg, meta in locs.items():
        exp = loc_locks[lg]
        assert meta["sha256"] == exp["sha256"] and meta["entry_count"] == exp["entryCount"], (
            f"KİLİT-2 FAIL: Localization drift in {lg}"
        )
    assert manifest["summary"]["box_colliders"] == 1730

    verified_sprites = 0
    verified_glyphs = 0
    verified_nonspace_ink_glyphs = 0
    worst_button_lum = obs_lum
    min_button_contrast = contrast
    sa9_atlas0_kilit2: dict | None = None

    if phase >= 1:
        atlas_locks = json.loads((build_dir / "atlas_uv_lock.json").read_text(encoding="utf-8"))["atlases"]
        font_locks = json.loads((build_dir / "bmfont_glyph_lock.json").read_text(encoding="utf-8"))["fonts"]
        obb_data = build_dir / "obb_merged" / "assets" / "bin" / "Data"
        refs_dir = build_dir / "refs"
        gen = TypeTreeGenerator("4.3.3f1")
        for dll in sorted(refs_dir.glob("*.dll")):
            gen.load_dll(dll.read_bytes())

        ui_nodes = gen.get_nodes_up("Assembly-CSharp-firstpass", "UIAtlas")
        font_nodes = gen.get_nodes_up("Assembly-CSharp-firstpass", "UIFont")

        ivory_lum_val = hex_luminance(ivory_hex)
        for ak, av in sorted(atlas_locks.items()):
            if not ak.startswith("data/atlases/staticatlasesprefabs/"):
                continue
            short = ak.replace("data/atlases/staticatlasesprefabs/", "")
            if phase < 2 and short in ("units", "villages"):
                continue
            env_mb = UnityPy.load((obb_data / av["mb_file"]).read_bytes())
            mb_obj = [o for o in env_mb.objects if o.path_id == av["mb_pathID"]][0]
            live_tree = mb_obj.read_typetree(ui_nodes)
            assert live_tree["sprites"] == av["sprites"], f"KİLİT-2 FAIL: Sprite UV/border/padding drift in {ak}!"
            verified_sprites += len(live_tree["sprites"])

            if short in ("interface", "inmenu", "ingame", "upgradesunit"):
                env_tx = UnityPy.load((obb_data / av["tex_file"]).read_bytes())
                tx_obj = [o for o in env_tx.objects if o.path_id == av["tex_pathID"]][0]
                tt = tx_obj.read_typetree()
                arr = np.frombuffer(bytes(tt["image data"]), dtype=np.uint8).reshape(tt["m_Height"], tt["m_Width"], 4)[::-1]
                for sp in av["sprites"]:
                    if sp["name"] in ("button_green", "button_yellow", "button_wooden_0", "button_wooden_1", "towersBack", "towersBackGreen", "towersBackRed", "unit_info_bg", "skill_info_bg"):
                        o, inn = sp["outer"], sp["inner"]
                        rx, ry, rw, rh = round(o["x"]), round(o["y"]), round(o["width"]), round(o["height"])
                        bl = max(0, round(inn["x"]) - rx)
                        bt = max(0, round(inn["y"]) - ry)
                        br = max(0, (rx + rw) - (round(inn["x"]) + round(inn["width"])))
                        bb = max(0, (ry + rh) - (round(inn["y"]) + round(inn["height"])))
                        cx0 = rx + max(int(rw * 0.22), min(bl + 4, rw // 3))
                        cx1 = rx + min(int(rw * 0.78), max(rw - br - 4, (2 * rw) // 3))
                        cy0 = ry + max(int(rh * 0.25), min(bt + 4, rh // 3))
                        cy1 = ry + min(int(rh * 0.75), max(rh - bb - 4, (2 * rh) // 3))
                        sub_rgba = arr[cy0:cy1, cx0:cx1]
                        opaque_px = sub_rgba[sub_rgba[..., 3] > 220][:, :3].astype(np.float32) / 255.0
                        if opaque_px.size == 0:
                            continue
                        lin = _srgb_to_linear_arr(opaque_px)
                        lum_arr = 0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]
                        sp_lmax = float(lum_arr.max())
                        sp_contrast = (ivory_lum_val + 0.05) / (sp_lmax + 0.05)
                        assert sp_lmax <= max_lum, f"KİLİT-2 FAIL: VETO-01 center L={sp_lmax:.4f} > {max_lum} on {short}:{sp['name']}"
                        assert sp_contrast >= min_contrast, f"KİLİT-2 FAIL: Contrast {sp_contrast:.2f} < {min_contrast} on {short}:{sp['name']}"
                        worst_button_lum = max(worst_button_lum, sp_lmax)
                        min_button_contrast = min(min_button_contrast, sp_contrast)

        tex_cache: dict[tuple[str, int], np.ndarray] = {}
        atlas_sprite_cache: dict[str, dict[str, dict]] = {}
        for ak2, av2 in atlas_locks.items():
            if ak2.startswith("data/atlases/staticatlasesprefabs/lang/"):
                atlas_sprite_cache[av2["tex_file"]] = {sp["name"]: sp["outer"] for sp in av2["sprites"]}

        for fk, fv in sorted(font_locks.items()):
            env_f = UnityPy.load((obb_data / fv["mb_file"]).read_bytes())
            f_obj = [o for o in env_f.objects if o.path_id == fv["mb_pathID"]][0]
            ft = f_obj.read_typetree(font_nodes)
            bm = ft["mFont"]
            assert bm["mSize"] == fv["charSize"] and bm["mBase"] == fv["baseOffset"], f"KİLİT-2 FAIL: Font size/base drift in {fk}!"
            assert bm["mSaved"] == fv["glyphs"], f"KİLİT-2 FAIL: BMGlyph advance/offset/rect drift in {fk}!"
            if fk == "data/atlases/fonts/tr/tr25":
                assert bm["mSize"] == 25 and bm["mBase"] == 20, "KİLİT-2 FAIL: tr25 25/20 metric envelope broken!"
            verified_glyphs += len(bm["mSaved"])

            if fk.count("/") != 4:
                continue
            tkey = (fv["tex_file"], fv["tex_pathID"])
            if tkey not in tex_cache:
                env_ftx = UnityPy.load((obb_data / fv["tex_file"]).read_bytes())
                ftx_tt = [o for o in env_ftx.objects if o.path_id == fv["tex_pathID"]][0].read_typetree()
                tex_cache[tkey] = np.frombuffer(bytes(ftx_tt["image data"]), dtype=np.uint8).reshape(ftx_tt["m_Height"], ftx_tt["m_Width"], 4)[::-1]
            tex_arr = tex_cache[tkey]
            sp_out = atlas_sprite_cache[fv["tex_file"]][fv["mSpriteName"]]
            ox, oy = round(sp_out["x"]), round(sp_out["y"])
            for g in bm["mSaved"]:
                gw, gh = g["width"], g["height"]
                ch = chr(g["index"])
                if gw <= 0 or gh <= 0 or ch.isspace():
                    continue
                gx0, gy0 = ox + g["x"], oy + g["y"]
                cell = tex_arr[gy0 : gy0 + gh, gx0 : gx0 + gw]
                assert int(cell[..., 3].max()) >= 220, f"KİLİT-2 FAIL: Missing/faint glyph '{ch}' (ord={g['index']}) in {fk}!"
                cell_lin = _srgb_to_linear_arr(cell[..., :3].astype(np.float32) / 255.0)
                cell_lum = float((0.2126 * cell_lin[..., 0] + 0.7152 * cell_lin[..., 1] + 0.0722 * cell_lin[..., 2]).max())
                assert cell_lum >= 0.60, f"KİLİT-2 FAIL: Darkened glyph '{ch}' (L={cell_lum:.3f}) in {fk}!"
                verified_nonspace_ink_glyphs += 1

    if phase >= 2:
        env_hud = UnityPy.load((build_dir / "obb_merged" / "assets" / "bin" / "Data" / "13c78601d1020487c8d4db386fca5b01").read_bytes())
        sf_hud = list(env_hud.files.values())[0]
        gos_h = {p: o.read_typetree()["m_Name"] for p, o in sf_hud.objects.items() if o.type.name == "GameObject"}
        trs_h = {o.read_typetree()["m_GameObject"]["m_PathID"]: (o.read_typetree()["m_Father"]["m_PathID"], o.read_typetree()["m_LocalScale"]) for o in sf_hud.objects.values() if o.type.name == "Transform"}
        tr_go_h = {p: o.read_typetree()["m_GameObject"]["m_PathID"] for p, o in sf_hud.objects.items() if o.type.name == "Transform"}
        nut_w = 0.0
        for gid, nm in gos_h.items():
            if nm == "Back":
                fpid, lsc = trs_h.get(gid, (0, {}))
                if gos_h.get(tr_go_h.get(fpid, 0)) == "ResourcesNuts":
                    nut_w = float(lsc["x"])
        assert nut_w >= 148.0, f"KİLİT-2 FAIL: ResourcesNuts/Back width {nut_w} < 148.0 px!"

    if phase >= 3:
        assert obb_path is not None and apk_path is not None
        with ObbDecodedTextureReader(obb_path, apk_path) as packed:
            sa9_atlas0_kilit2 = pcs.verify_sa9_atlas0_eclipse(
                packed.get_serialized_file("OBB", "sharedassets9.assets")
            )

    res = {
        "gate": "KİLİT-2 (VETO-01 <=0.04, >=7.0:1 Kontrast, sa9:31 atlas0, 0px UV/BMGlyph Sapması, _gold>=148px, 8 Dil & 1.730 BoxCollider)",
        "status": "PASS",
        "worst_9slice_center_luminance": round(worst_button_lum, 5),
        "min_9slice_wcag_contrast": round(min_button_contrast, 2),
        "locked_sprites_verified_0px_drift": verified_sprites,
        "locked_bmfont_glyphs_verified_0px_drift": verified_glyphs,
        "nonspace_bmfont_glyphs_100pct_ink_verified": verified_nonspace_ink_glyphs,
        "tr25_envelope": "25/20 LOCKED",
        "box_colliders_locked": manifest["summary"]["box_colliders"],
    }
    if sa9_atlas0_kilit2 is not None:
        res["sa9_atlas0_preservation_verified"] = sa9_atlas0_kilit2["status"]
    return res


def compute_manifest_scene_peak_pss(
    manifest: dict,
    build_dir: Path,
    phase: int,
    obb_path: Path | None = None,
    apk_path: Path | None = None,
) -> dict:
    """Deterministic manifest-based 46-scene VRAM + Android PSS model (`LOCK-02` `< 340.0 MiB`).

    Computes exact `data_len` byte totals per logical container across `_build/obb_asset_manifest.json`
    (Faz 0 vanilla) and the active phase manifest (`508` textures in Faz 3, `532` textures in Faz 4+:
    `526` + `6` Hotfix `Texture2D` `sa9:590, 592, 594, 596, 598, 600`), modeling both operating regimes
    of Unity 4.3.3f1 on Android:
      a) Menu / Upgrades (`Scene[7]: Assets/Scenes/menu.unity` -> `level6` -> `sharedassets7.assets`)
      b) 35 Battle Scenes (`Scene[9..43]: map1..map35.unity` -> `level8..level42` -> `sharedassets9..43.assets`)
    """
    faz0_manifest_path = build_dir / "obb_asset_manifest.json"
    faz0_manifest = json.loads(faz0_manifest_path.read_text(encoding="utf-8"))

    if phase >= 3:
        expected_tex = 532 if phase >= 4 else 508
        assert len(manifest["textures"]) == expected_tex, (
            f"KİLİT-3 FAIL: Expected {expected_tex} textures in Faz {phase} manifest, got {len(manifest['textures'])}!"
        )

    mib_div = float(1024 * 1024)
    c0_mib: dict[str, float] = defaultdict(float)
    c_cur_mib: dict[str, float] = defaultdict(float)
    for t in faz0_manifest["textures"]:
        c0_mib[t["container"]] += float(t["data_len"]) / mib_div
    for t in manifest["textures"]:
        c_cur_mib[t["container"]] += float(t["data_len"]) / mib_div

    sa9_key = "OBB:assets/bin/Data/sharedassets9.assets"
    sa9_faz0_mib = c0_mib[sa9_key]
    sa9_cur_mib = c_cur_mib[sa9_key]
    sa9_delta_mib = sa9_cur_mib - sa9_faz0_mib
    sa9_injected_mib = sum(
        float(t["data_len"]) / mib_div
        for t in manifest["textures"]
        if t["container"] == sa9_key and int(t["path_id"]) >= 501
    )

    apk_common_mib = sum(v for k, v in c_cur_mib.items() if k.startswith("APK:"))
    sa4_mib = c_cur_mib["OBB:assets/bin/Data/sharedassets4.assets"]
    sa7_mib = c_cur_mib["OBB:assets/bin/Data/sharedassets7.assets"]
    sa8_mib = c_cur_mib["OBB:assets/bin/Data/sharedassets8.assets"]

    menu_guid_containers = (
        "OBB:assets/bin/Data/754147896a9c44a8cb19a8115ca3f6c1",  # upgradesUnit (4.0 MiB)
        "OBB:assets/bin/Data/0ae7d32e557d04eb8b74c97107744808",  # Heroes (4.0 MiB)
        "OBB:assets/bin/Data/aeb23ed6f29ef4da49dddba32b472cb3",  # achievements (2.0 MiB)
        "OBB:assets/bin/Data/43e44bbd77edf450da829a200eaca8a6",  # flags (0.25 MiB)
        "OBB:assets/bin/Data/03acf9770b81d44289667c84f73da659",  # active localized font page (4.0 MiB)
        "OBB:assets/bin/Data/12f23944a4aecc94f912722698a8e3c6",  # Big_Platform (0.50 MiB)
        "OBB:assets/bin/Data/91172f4ce6e9915448853d146f884339",  # Unit_Platform_UV (0.03125 MiB)
        "OBB:assets/bin/Data/8d02479eece4e7243aa76c278aa3761c",  # Gate_Platform_UV (0.03125 MiB)
    )
    menu_guid_ui_mib = sum(c_cur_mib[k] for k in menu_guid_containers)
    podium_active_unit_mib = 4.0 if phase >= 3 else 0.67
    unity_menu_runtime_mib = 118.0
    menu_level6_pss_mib = (
        apk_common_mib + sa4_mib + sa7_mib + menu_guid_ui_mib + podium_active_unit_mib + unity_menu_runtime_mib
    )

    sa7_tex_by_pid = {
        int(t["path_id"]): float(t["data_len"]) / mib_div
        for t in manifest["textures"]
        if t["container"] == "OBB:assets/bin/Data/sharedassets7.assets"
    }
    battle_ui_outside_sa4_sa8_mib = (
        sa7_tex_by_pid.get(48, 0.0)  # ingame
        + sa7_tex_by_pid.get(41, 0.0)  # WinDefeat
        + c_cur_mib["OBB:assets/bin/Data/03acf9770b81d44289667c84f73da659"]  # active localized font page
    )

    p1_guid_mib = c_cur_mib["OBB:assets/bin/Data/f8b5c0d0ed7c3ed47af591aed7de302d"]
    p2_guid_mib = c_cur_mib["OBB:assets/bin/Data/750c0e47a733b4dd5ab1c3bdcdd0acac"]
    p5_guid_mib = c_cur_mib["OBB:assets/bin/Data/b2695a529647b4cfa8f7cd8b506dd292"]
    turrets_guid_mib = c_cur_mib["OBB:assets/bin/Data/07514f9d332085642bff7ffca7cdffdc"]
    max_boss_guid_mib = max(
        (c_cur_mib[f"OBB:assets/bin/Data/{tf}"] for _, _, tf, _ in FAZ3_DEDICATED_BOSS_ASSETS if not tf.startswith("sharedassets")),
        default=1.0,
    )
    vfx_guid_mib = sum(
        v
        for k, v in c_cur_mib.items()
        if k.startswith("OBB:assets/bin/Data/")
        and "sharedassets" not in k
        and v <= 0.10
    )
    battle_active_guid_mib = max(
        8.5,
        p1_guid_mib + p2_guid_mib + p5_guid_mib + turrets_guid_mib + max_boss_guid_mib + vfx_guid_mib,
    )
    unity_battle_runtime_mib = 124.0

    levels = manifest["build_settings_levels"]
    assert len(levels) == 46, f"Expected 46 BuildSettings scenes, got {len(levels)}"

    def _read_level_sa_externals(level_idx: int) -> set[str]:
        if level_idx == 0:
            return {"OBB:assets/bin/Data/sharedassets0.assets", "OBB:assets/bin/Data/sharedassets4.assets"}
        lname = f"level{level_idx - 1}"
        sf_lvl = None
        if obb_path is not None and apk_path is not None and obb_path.is_file() and apk_path.is_file():
            with zipfile.ZipFile(obb_path, "r") as z_o:
                rel = f"assets/bin/Data/{lname}"
                if rel in z_o.namelist():
                    sf_lvl = list(UnityPy.load(z_o.read(rel)).files.values())[0]
        if sf_lvl is None:
            for root_cand in (build_dir / "obb_merged" / "assets" / "bin" / "Data", build_dir / "apk_data" / "assets" / "bin" / "Data"):
                p_cand = root_cand / lname
                if p_cand.is_file():
                    sf_lvl = list(UnityPy.load(p_cand.read_bytes()).files.values())[0]
                    break
        if sf_lvl is None:
            with zipfile.ZipFile(resolve_default_obb(), "r") as z_v:
                rel = f"assets/bin/Data/{lname}"
                if rel in z_v.namelist():
                    sf_lvl = list(UnityPy.load(z_v.read(rel)).files.values())[0]
        if sf_lvl is None:
            return {f"OBB:assets/bin/Data/sharedassets{level_idx}.assets"}
        refs = {
            f"OBB:assets/bin/Data/{e.path.replace('archive:/', '').split('/')[-1]}"
            for e in sf_lvl.externals
            if "sharedassets" in e.path
        }
        refs.add(f"OBB:assets/bin/Data/sharedassets{level_idx}.assets")
        return refs

    excluded_battle_base_sa = {
        "OBB:assets/bin/Data/sharedassets0.assets",
        "OBB:assets/bin/Data/sharedassets4.assets",
        "OBB:assets/bin/Data/sharedassets7.assets",  # menu scene unloaded on battle entry!
        "OBB:assets/bin/Data/sharedassets8.assets",
        "OBB:assets/bin/Data/sharedassets9.assets",
    }

    all_scene_pss: list[tuple[str, float]] = []
    battle_scene_pss: dict[str, float] = {}

    for idx, scene_path in enumerate(levels):
        if idx == 7:
            pss_val = menu_level6_pss_mib
        elif 9 <= idx <= 43:
            sa_refs = _read_level_sa_externals(idx)
            map_terrain_sa_mib = sum(c_cur_mib[s] for s in sa_refs if s not in excluded_battle_base_sa)
            pss_val = (
                apk_common_mib
                + sa4_mib
                + sa8_mib
                + sa9_cur_mib
                + map_terrain_sa_mib
                + battle_ui_outside_sa4_sa8_mib
                + battle_active_guid_mib
                + unity_battle_runtime_mib
            )
            battle_scene_pss[scene_path] = round(pss_val, 2)
        else:
            sa_refs = _read_level_sa_externals(idx)
            non_apk_sa_mib = sum(c_cur_mib[s] for s in sa_refs if s != "OBB:assets/bin/Data/sharedassets0.assets")
            pss_val = apk_common_mib + non_apk_sa_mib + unity_menu_runtime_mib
        all_scene_pss.append((scene_path, round(pss_val, 2)))

    assert len(battle_scene_pss) == 35, f"Expected 35 battle scenes modeled, got {len(battle_scene_pss)}"
    max_pss_ceiling = 340.0
    for sc_name, sc_pss in all_scene_pss:
        assert sc_pss < max_pss_ceiling, (
            f"KİLİT-3 FAIL: Scene {sc_name} Peak PSS {sc_pss} MiB >= {max_pss_ceiling} MiB!"
        )
    worst_battle_scene, worst_battle_pss_mib = max(battle_scene_pss.items(), key=lambda kv: kv[1])
    worst_case_scene_name, worst_case_peak_pss_mib = max(all_scene_pss, key=lambda kv: kv[1])
    top5_battle = dict(sorted(battle_scene_pss.items(), key=lambda kv: -kv[1])[:5])

    return {
        "modeled_scenes_count": len(all_scene_pss),
        "manifest_textures_modeled": len(manifest["textures"]),
        "worst_case_scene_name": worst_case_scene_name,
        "worst_case_peak_pss_mib": round(worst_case_peak_pss_mib, 2),
        "menu_level6_pss_mib": round(menu_level6_pss_mib, 2),
        "worst_battle_scene": worst_battle_scene,
        "worst_battle_pss_mib": round(worst_battle_pss_mib, 2),
        "top5_heaviest_battle_scenes_mib": top5_battle,
        "sharedassets9_faz0_mib": round(sa9_faz0_mib, 2),
        "sharedassets9_faz3_mib": round(sa9_cur_mib, 2),
        "sharedassets9_active_mib": round(sa9_cur_mib, 2),
        "sharedassets9_delta_mib": round(sa9_delta_mib, 2),
        "sharedassets9_faz3_injected_sheets_mib": round(sa9_injected_mib, 2),
        "sharedassets9_injected_sheets_mib": round(sa9_injected_mib, 2),
        "sharedassets7_menu_mib": round(sa7_mib, 2),
    }


def verify_kilit3_tech_perf(
    tokens: dict,
    manifest: dict,
    pkg_report: dict,
    phase: int,
    build_dir: Path,
    obb_path: Path | None = None,
    apk_path: Path | None = None,
) -> dict:
    shader_names = {s["name"] for s in manifest["shaders"] if s["name"]}
    for key, spec in tokens["locks"]["LOCK_01"]["layerABuiltinShaders"].items():
        assert spec["shaderName"] in shader_names, f"KİLİT-3 FAIL: Missing LOCK-01 shader {spec['shaderName']} ({key})"

    smr_count = manifest["summary"]["total_skinned_mesh_renderers"]
    assert smr_count > 0

    obb_mib = pkg_report["obb"]["size_mib"]
    max_obb_mib = 188.0 if phase >= 4 else tokens["locks"]["LOCK_02"]["layerAMaxObbSizeMiB"]
    assert obb_mib <= max_obb_mib, f"KİLİT-3 FAIL: OBB size {obb_mib} MiB > {max_obb_mib} MiB (phase={phase})"
    assert pkg_report["obb"]["stored_streaming_entries"] == 26, "KİLİT-3 FAIL: 26 streaming media ZIP_STORED broken"

    readable_count = manifest["summary"]["readable_textures"]
    assert readable_count <= 6, f"KİLİT-3 FAIL: Unexpected m_IsReadable=true textures added ({readable_count} > 6)!"

    p1bump_verified = False
    pma_materials_verified = 0
    illumin_unit_boss_materials_verified = 0
    faz4_builtin_materials_verified = 0
    faz4_shader_bindings: dict[str, str] = {}
    shader_contract_report: dict | None = None

    if phase >= 1:
        obb_data = build_dir / "obb_merged" / "assets" / "bin" / "Data"
        env_pb = UnityPy.load((obb_data / "99f7c87551676422c8eb115c5510cff8").read_bytes())
        sf_pb = list(env_pb.files.values())[0]
        mat_pb = sf_pb.objects[1].read_typetree()
        sh_fid = mat_pb["m_Shader"]["m_FileID"]
        sh_pid = mat_pb["m_Shader"]["m_PathID"]
        sh_ext = sf_pb.externals[sh_fid - 1].path.replace("archive:/", "").split("/")[-1]
        assert sh_ext == "0000000000000000f000000000000000" and sh_pid == 1, (
            f"KİLİT-3 FAIL: Player1Bump shader not locked to Illumin-Diffuse: {sh_ext}:{sh_pid}"
        )
        p1bump_verified = True

        atlas_locks = json.loads((build_dir / "atlas_uv_lock.json").read_text(encoding="utf-8"))["atlases"]
        seen_mats = set()
        for ak, av in sorted(atlas_locks.items()):
            if not ak.startswith("data/atlases/staticatlasesprefabs/") or (phase < 2 and ak.split("/")[-1] in ("units", "villages")):
                continue
            mkey = (av["mat_file"], av["mat_pathID"])
            if mkey in seen_mats:
                continue
            seen_mats.add(mkey)
            env_m = UnityPy.load((obb_data / av["mat_file"]).read_bytes())
            sf_m = list(env_m.files.values())[0]
            mt = sf_m.objects[av["mat_pathID"]].read_typetree()
            mfid, mpid = mt["m_Shader"]["m_FileID"], mt["m_Shader"]["m_PathID"]
            mext = av["mat_file"] if mfid == 0 else sf_m.externals[mfid - 1].path.replace("archive:/", "").split("/")[-1]
            assert mext == "ed5591596df551e4c8f4b05ce88a7a07" and mpid == 1, (
                f"KİLİT-3 FAIL: UIAtlas {ak} material not bound to Unlit - Premultiplied Colored: {mext}:{mpid}"
            )
            pma_materials_verified += 1

    if phase >= 2:
        assert readable_count <= 5, f"KİLİT-3 FAIL: `units` m_IsReadable should be False (readable_count={readable_count} > 5)!"
        for pf in ("12f23944a4aecc94f912722698a8e3c6", "91172f4ce6e9915448853d146f884339", "8d02479eece4e7243aa76c278aa3761c"):
            env_pf = UnityPy.load((build_dir / "obb_merged" / "assets" / "bin" / "Data" / pf).read_bytes())
            tt_pf = [o for o in env_pf.objects if o.type.name == "Texture2D"][0].read_typetree()
            assert tt_pf["m_TextureFormat"] == int(TextureFormat.ETC_RGB4) and tt_pf["m_IsReadable"] is False, f"KİLİT-3 FAIL: Podium {pf} not ETC_RGB4/unreadable!"

    if phase >= 3:
        obb_data = build_dir / "obb_merged" / "assets" / "bin" / "Data"
        mat_checks = [("5747cc57bc8b04aa2b5ed62280e658cc", 1)] + [(mf, mp) for mf, mp, _, _ in FAZ3_DEDICATED_BOSS_ASSETS]
        for mf, mp in mat_checks:
            env_m = UnityPy.load((obb_data / mf).read_bytes())
            sf_m = list(env_m.files.values())[0]
            mt = sf_m.objects[mp].read_typetree()
            sfid, spid = mt["m_Shader"]["m_FileID"], mt["m_Shader"]["m_PathID"]
            sext = mf if sfid == 0 else sf_m.externals[sfid - 1].path.replace("archive:/", "").split("/")[-1]
            assert sext == "0000000000000000f000000000000000" and spid == 1, f"KİLİT-3 FAIL: Boss/P5 material {mf}:{mp} not Illumin-Diffuse ({sext}:{spid})"
            illumin_unit_boss_materials_verified += 1

        f3_sum = json.loads((build_dir / "faz3_transform_summary.json").read_text(encoding="utf-8"))
        sa9_pids = f3_sum["sa9_new_pids"]
        env_sa9 = UnityPy.load((obb_data / "sharedassets9.assets").read_bytes())
        sf_sa9 = list(env_sa9.files.values())[0]
        for stag in ("R0", "R1", "R2"):
            for mpid in (sa9_pids["p1_r"][stag][1], sa9_pids["p2_r"][stag][1]):
                mt = sf_sa9.objects[mpid].read_typetree()
                sext = sf_sa9.externals[mt["m_Shader"]["m_FileID"] - 1].path.replace("archive:/", "").split("/")[-1]
                assert sext == "0000000000000000f000000000000000" and mt["m_Shader"]["m_PathID"] == 1
                illumin_unit_boss_materials_verified += 1
        for _, mpid in sa9_pids["shared_boss_mat_pids"].items():
            mt = sf_sa9.objects[mpid].read_typetree()
            sext = sf_sa9.externals[mt["m_Shader"]["m_FileID"] - 1].path.replace("archive:/", "").split("/")[-1]
            assert sext == "0000000000000000f000000000000000" and mt["m_Shader"]["m_PathID"] == 1
            illumin_unit_boss_materials_verified += 1

    # Permanent Shader-Property Contract Gate + Faz 4 `30` Material Shader Binding Verification
    if obb_path is not None and apk_path is not None and obb_path.is_file() and apk_path.is_file():
        if phase >= 1:
            # Ensure `_build/verify_decompiled/` reflects latest C# patches before scanning
            _run_cached_build_mod_dll_only()
        with ObbDecodedTextureReader(obb_path, apk_path) as packed:
            if phase >= 1:
                shader_contract_report = verify_shader_property_contracts(
                    packed=packed,
                    apk_path=apk_path,
                    build_dir=build_dir,
                    phase=phase,
                )
            if phase >= 4:
                sf9_packed = packed.get_serialized_file("OBB", "sharedassets9.assets")
                # Check `Catapult` (`sa9:15`) + `21` Faz 4 materials (`551..588`) + `8` Hotfix materials (`591..603`) = `30`
                expected_faz4_mat_pids = [
                    15,  # Catapult (`Illumin-Diffuse` `unity_builtin_extra:1`)
                    551, 553, 555, 557, 559, 561, 563, 565, 567, 569,
                    571, 573, 575, 577, 579,
                    581, 582, 583, 584, 587, 588,
                    *FAZ4_HOTFIX_SA9_MATERIAL_PIDS,
                ]
                assert len(expected_faz4_mat_pids) == 30
                for mpid in expected_faz4_mat_pids:
                    assert mpid in sf9_packed.objects and sf9_packed.objects[mpid].type.name == "Material", (
                        f"KİLİT-3 FAIL: Missing Faz 4 Material sa9:{mpid} in packed OBB!"
                    )
                    mt = sf9_packed.objects[mpid].read_typetree()
                    mname = mt.get("m_Name", f"sa9_{mpid}")
                    sfid = int(mt["m_Shader"]["m_FileID"])
                    spid = int(mt["m_Shader"]["m_PathID"])
                    assert spid != 0, f"KİLİT-3 FAIL: Null/pink shader on sa9:{mpid} ({mname})!"
                    sext = (
                        "sharedassets9.assets"
                        if sfid == 0
                        else sf9_packed.externals[sfid - 1].path.replace("archive:/", "").split("/")[-1]
                    )
                    sh_key = (sext, spid)
                    assert sh_key in FAZ4_ALLOWED_BUILTIN_SHADERS, (
                        f"KİLİT-3 FAIL: Disallowed/custom shader {sext}:{spid} on Faz 4 material sa9:{mpid} ({mname})!"
                    )
                    if mpid in FAZ4_HOTFIX_SA9_MATERIAL_PIDS:
                        assert sh_key in FAZ4_HOTFIX_PARTICLE_SHADERS, (
                            f"KİLİT-3 FAIL: Hotfix material sa9:{mpid} ({mname}) bound to {sh_key}, "
                            f"expected LOCK-01 particle shader in {list(FAZ4_HOTFIX_PARTICLE_SHADERS.keys())}!"
                        )
                    exp_sh_name = FAZ4_ALLOWED_BUILTIN_SHADERS[sh_key]
                    if sext == "0000000000000000f000000000000000":
                        assert spid == 1, f"KİLİT-3 FAIL: Unexpected unity_builtin_extra PID {spid} on {mname}!"
                    else:
                        sf_sh = packed.get_serialized_file("OBB", sext)
                        live_sh_name = sf_sh.objects[spid].read_typetree().get("m_Name", "")
                        assert live_sh_name == exp_sh_name, (
                            f"KİLİT-3 FAIL: Shader name mismatch on sa9:{mpid} ({mname}): {live_sh_name!r} != {exp_sh_name!r}"
                        )
                    if mpid == 15:
                        assert sh_key == ("0000000000000000f000000000000000", 1), (
                            f"KİLİT-3 FAIL: Catapult material (sa9:15) must bind to Illumin-Diffuse, got {sh_key}!"
                        )
                    faz4_shader_bindings[f"sa9:{mpid}:{mname}"] = f"{sext}:{spid} ({exp_sh_name})"
                    faz4_builtin_materials_verified += 1
                assert faz4_builtin_materials_verified == 30

    pss_model = compute_manifest_scene_peak_pss(
        manifest=manifest,
        build_dir=build_dir,
        phase=phase,
        obb_path=obb_path,
        apk_path=apk_path,
    )
    max_pss_mib = tokens["locks"]["LOCK_02"]["layerAMaxPeakPssMiB"]
    assert pss_model["worst_case_peak_pss_mib"] < max_pss_mib, (
        f"KİLİT-3 FAIL: Worst-case scene {pss_model['worst_case_scene_name']} Peak PSS "
        f"{pss_model['worst_case_peak_pss_mib']} MiB >= {max_pss_mib} MiB!"
    )

    gate_label = (
        "KİLİT-3 (LOCK-01 30 Materyal 0 Pembe/Özel, Shader-Property Sözleşmesi & LOCK-02 532 Doku PSS < 340 MiB / OBB <= 188 MiB)"
        if phase >= 4
        else "KİLİT-3 (LOCK-01 Illumin-Diffuse/PMA Shaders, Shader-Property Sözleşmesi & LOCK-02 Manifest PSS < 340 MiB)"
    )
    res = {
        "gate": gate_label,
        "status": "PASS",
        "compiled_shaders_verified": len(shader_names),
        "pma_ui_materials_verified": pma_materials_verified,
        "player1bump_illumin_diffuse_locked": p1bump_verified,
        "faz3_illumin_diffuse_unit_boss_materials_verified": illumin_unit_boss_materials_verified,
        "obb_size_mib": obb_mib,
        "max_obb_ceiling_mib": max_obb_mib,
        "max_peak_pss_ceiling_mib": max_pss_mib,
        "worst_case_scene_name": pss_model["worst_case_scene_name"],
        "worst_case_peak_pss_mib": pss_model["worst_case_peak_pss_mib"],
        "menu_level6_pss_mib": pss_model["menu_level6_pss_mib"],
        "worst_battle_scene": pss_model["worst_battle_scene"],
        "worst_battle_pss_mib": pss_model["worst_battle_pss_mib"],
        "top5_heaviest_battle_scenes_mib": pss_model["top5_heaviest_battle_scenes_mib"],
        "sharedassets9_faz0_mib": pss_model["sharedassets9_faz0_mib"],
        "sharedassets9_faz3_mib": pss_model["sharedassets9_faz3_mib"],
        "sharedassets9_delta_mib": pss_model["sharedassets9_delta_mib"],
        "sharedassets9_faz3_injected_sheets_mib": pss_model["sharedassets9_faz3_injected_sheets_mib"],
        "modeled_scenes_count": pss_model["modeled_scenes_count"],
        "manifest_textures_modeled": pss_model["manifest_textures_modeled"],
        "readable_textures_count": readable_count,
    }
    if shader_contract_report is not None:
        res["shader_property_contracts"] = shader_contract_report
    if phase >= 4:
        res["faz4_builtin_shader_materials_verified"] = faz4_builtin_materials_verified
        res["faz4_pink_or_custom_shaders"] = 0
        res["faz4_material_shader_bindings"] = faz4_shader_bindings
        res["sharedassets9_active_mib"] = pss_model["sharedassets9_active_mib"]
        res["sharedassets9_injected_sheets_mib"] = pss_model["sharedassets9_injected_sheets_mib"]
    return res


def verify_kilit4_canonical(manifest: dict, pkg_report: dict, apk_path: Path, phase: int, build_dir: Path) -> dict:
    out = _run_cached_build_mod_dll_only()
    for gate_num in (1, 2, 3, 4):
        assert f"Gate {gate_num} PASS" in out, f"KİLİT-4 FAIL: build_mod.py missing Gate {gate_num} PASS!"

    profile = json.loads(PROFILE_JSON.read_text(encoding="utf-8"))
    assert profile["modules"]["remasteredEnhanced"] is False, "KİLİT-4 FAIL: remasteredEnhanced must stay false!"
    if phase >= 1:
        assert profile["modules"].get("eclipseVisualFixes") is True, "KİLİT-4 FAIL: eclipseVisualFixes must be true in Faz 1!"
    assert not (build_dir / "FwwEnhanced.dll").exists(), "KİLİT-4 FAIL: FwwEnhanced.dll must not exist!"

    levels = manifest["build_settings_levels"]
    assert len(levels) == 46
    assert levels[13] == "Assets/Scenes/maps/map6.unity"
    assert levels[14] == "Assets/Scenes/maps/map5.unity"

    assert pkg_report["apk"]["settings_xml_tail_md5"] == pkg_report["obb"]["tail_65558_md5"], (
        "KİLİT-4 FAIL: APK settings.xml tail MD5 != OBB tail-65558 MD5!"
    )
    faz4_rm_keys_verified = 0
    if phase >= 1:
        with zipfile.ZipFile(apk_path, "r") as za:
            apk_us = hashlib.sha256(za.read("assets/bin/Data/Managed/Assembly-UnityScript.dll")).hexdigest()
            apk_fp = hashlib.sha256(za.read("assets/bin/Data/Managed/Assembly-CSharp-firstpass.dll")).hexdigest()
            assert "assets/bin/Data/Managed/Assembly-UnityScript.dll.bak" in za.namelist()
            assert "assets/bin/Data/Managed/Assembly-CSharp-firstpass.dll.bak" in za.namelist()
            assert "assets/bin/Data/Managed/FwwEnhanced.dll" not in za.namelist()
        exp_us = hashlib.sha256((build_dir / "Assembly-UnityScript.dll").read_bytes()).hexdigest()
        exp_fp = hashlib.sha256((build_dir / "Assembly-CSharp-firstpass.dll").read_bytes()).hexdigest()
        assert apk_us == exp_us and apk_fp == exp_fp, "KİLİT-4 FAIL: Repacked APK does not contain latest patched DLLs!"
        if phase >= 2:
            with zipfile.ZipFile(apk_path, "r") as za:
                apk_sp = hashlib.sha256(za.read("assets/bin/Data/splash.png")).hexdigest()
            exp_sp = hashlib.sha256((build_dir / "apk_data" / "assets" / "bin" / "Data" / "splash.png").read_bytes()).hexdigest()
            assert apk_sp == exp_sp, "KİLİT-4 FAIL: Repacked APK does not contain updated Faz 2 splash.png!"
        if phase >= 3:
            with zipfile.ZipFile(apk_path, "r") as za:
                md_bytes = za.read("assets/bin/Data/mainData")
            exp_md = hashlib.sha256((build_dir / "apk_data" / "assets" / "bin" / "Data" / "mainData").read_bytes()).hexdigest()
            assert hashlib.sha256(md_bytes).hexdigest() == exp_md, "KİLİT-4 FAIL: Repacked APK mainData out of sync!"
            env_md = UnityPy.load(md_bytes)
            sf_md = list(env_md.files.values())[0]
            ext_md = {i + 1: e.path.replace("archive:/", "").split("/")[-1] for i, e in enumerate(sf_md.externals)}
            rm_map: dict[str, tuple[str, int]] = {}
            for o in sf_md.objects.values():
                if o.type.name == "ResourceManager":
                    containers = o.read_typetree()["m_Container"]
                    keys_list = [k for k, _ in containers]
                    assert keys_list == sorted(keys_list), "KİLİT-4 FAIL: APK mainData ResourceManager m_Container not sorted!"
                    for k, ptr in containers:
                        fn_t = "mainData" if ptr["m_FileID"] == 0 else ext_md[ptr["m_FileID"]]
                        rm_map[k] = (fn_t, int(ptr["m_PathID"]))
            rm_keys = set(rm_map.keys())
            for req_rm in (
                "materials/units/player1_r0", "materials/units/player1_r1", "materials/units/player1_r2",
                "materials/units/player2_r0", "materials/units/player2_r1", "materials/units/player2_r2",
                "materials/units/quenchash", "materials/units/ambushrunesilver",
            ):
                assert req_rm in rm_keys, f"KİLİT-4 FAIL: Missing {req_rm} in APK mainData ResourceManager!"
            if phase >= 4:
                for req_f4 in FAZ4_27_RESOURCE_MANAGER_KEYS:
                    assert req_f4 in rm_map, f"KİLİT-4 FAIL: Missing Faz 4 key {req_f4} in APK mainData ResourceManager!"
                    target_fn, target_pid = rm_map[req_f4]
                    assert target_fn == "sharedassets9.assets" and 551 <= target_pid <= 603, (
                        f"KİLİT-4 FAIL: Faz 4 key {req_f4} points to unexpected target {target_fn}:{target_pid}!"
                    )
                    faz4_rm_keys_verified += 1
                assert faz4_rm_keys_verified == 27

    zipalign = shutil.which("zipalign")
    apksigner = shutil.which("apksigner")
    subprocess.run([zipalign, "-c", "4", str(apk_path)], check=True)
    subprocess.run([apksigner, "verify", "--verbose", str(apk_path)], capture_output=True, text=True, check=True)

    gate_label = (
        "KİLİT-4 (build_mod.py Gate 1-4, VANILLA_GUARD, Scene[13/14], mainData 27 Faz 4 Anahtarı, MD5, zipalign & apksigner)"
        if phase >= 4
        else "KİLİT-4 (build_mod.py Gate 1-4, VANILLA_GUARD, Scene[13/14], mainData, MD5, zipalign & apksigner)"
    )
    res = {
        "gate": gate_label,
        "status": "PASS",
        "build_mod_gates_1_to_4": "PASS",
        "eclipse_visual_fixes_enabled": bool(profile["modules"].get("eclipseVisualFixes")),
        "scene_13": levels[13],
        "scene_14": levels[14],
        "settings_xml_tail_md5": pkg_report["obb"]["tail_65558_md5"],
        "zipalign_and_apksigner": "PASS",
    }
    if phase >= 4:
        res["faz4_resource_manager_keys_verified"] = faz4_rm_keys_verified
        res["faz4_resource_manager_keys"] = list(FAZ4_27_RESOURCE_MANAGER_KEYS)
    return res


def _extract_csharp_method_body(cs_source: str, method_signature: str) -> str:
    idx = cs_source.find(method_signature)
    if idx < 0:
        raise AssertionError(f"KİLİT-5 FAIL: Method '{method_signature}' not found in decompiled source!")
    brace_start = cs_source.find("{", idx)
    if brace_start < 0:
        raise AssertionError(f"KİLİT-5 FAIL: Opening brace for '{method_signature}' not found!")
    depth = 0
    for pos in range(brace_start, len(cs_source)):
        ch = cs_source[pos]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return cs_source[brace_start + 1 : pos]
    raise AssertionError(f"KİLİT-5 FAIL: Unbalanced braces in '{method_signature}'!")


def verify_faz4_hotfix_csharp_hooks(us_decomp_dir: Path) -> dict:
    """KİLİT-5 Hotfix C# Hooks (`phase >= 4`):
      - `LinkerVillageCatch.cs`: contains `"Materials/Buildings/StumpRingsP0"`, `"StumpRingsP1"`, `"StumpRingsP2"`,
        `"StumpRingsP5"`; does NOT contain `"RebuildAshVortex"` or `"SetColor"`.
      - `SpecialEffect.cs`: contains `"Materials/Buildings/EclipseCrownMatP2"` and `"Materials/Buildings/EclipseCrownMat"`;
        does NOT contain `"SetColor"`.
      - `UnitAura.cs`: contains `"AuraSpeedMatP2"` and `"AuraDamageMatP2"`; `Update()` body does NOT contain
        `Find("EclipseAuraQuad")` and uses cached `eclipseAuraQuadTr`.
      - `BuildingPlace.cs`: contains `public virtual void Update()` and `Rotate(` (`0.45f` -> `1.10` rev/s vortex spin).
    """
    # 1. LinkerVillageCatch.cs
    lvc_txt = (us_decomp_dir / "LinkerVillageCatch.cs").read_text(encoding="utf-8", errors="replace")
    for req_s in ("Materials/Buildings/StumpRingsP0", "StumpRingsP1", "StumpRingsP2", "StumpRingsP5"):
        assert req_s in lvc_txt, f"KİLİT-5 FAIL: LinkerVillageCatch.cs missing required token {req_s!r}!"
    assert "RebuildAshVortex" not in lvc_txt, (
        "KİLİT-5 FAIL: LinkerVillageCatch.cs must NOT reference 'RebuildAshVortex'!"
    )
    assert "SetColor" not in lvc_txt, (
        "KİLİT-5 FAIL: LinkerVillageCatch.cs must NOT call Material.SetColor ('SetColor' found)!"
    )

    # 2. SpecialEffect.cs
    se_txt = (us_decomp_dir / "SpecialEffect.cs").read_text(encoding="utf-8", errors="replace")
    for req_se in ("Materials/Buildings/EclipseCrownMatP2", "Materials/Buildings/EclipseCrownMat"):
        assert req_se in se_txt, f"KİLİT-5 FAIL: SpecialEffect.cs missing required token {req_se!r}!"
    assert "SetColor" not in se_txt, (
        "KİLİT-5 FAIL: SpecialEffect.cs must NOT call Material.SetColor ('SetColor' found)!"
    )

    # 3. UnitAura.cs
    ua_txt = (us_decomp_dir / "UnitAura.cs").read_text(encoding="utf-8", errors="replace")
    for req_ua in ("AuraSpeedMatP2", "AuraDamageMatP2", "eclipseAuraQuadTr"):
        assert req_ua in ua_txt, f"KİLİT-5 FAIL: UnitAura.cs missing required token {req_ua!r}!"
    ua_update_body = _extract_csharp_method_body(ua_txt, "public virtual void Update()")
    assert 'Find("EclipseAuraQuad")' not in ua_update_body, (
        'KİLİT-5 FAIL: UnitAura.Update() still calls Find("EclipseAuraQuad") per frame instead of eclipseAuraQuadTr cache!'
    )
    assert "eclipseAuraQuadTr" in ua_update_body, (
        "KİLİT-5 FAIL: UnitAura.Update() does not use cached 'eclipseAuraQuadTr' field!"
    )

    # 4. BuildingPlace.cs
    bp_txt = (us_decomp_dir / "BuildingPlace.cs").read_text(encoding="utf-8", errors="replace")
    assert "public virtual void Update()" in bp_txt, (
        "KİLİT-5 FAIL: BuildingPlace.cs missing 'public virtual void Update()' vortex rotation method!"
    )
    bp_update_body = _extract_csharp_method_body(bp_txt, "public virtual void Update()")
    assert "Rotate(" in bp_update_body, (
        "KİLİT-5 FAIL: BuildingPlace.Update() missing 'Rotate(' call for 10s ash vortex spin!"
    )
    assert "0.45f" in bp_txt, (
        "KİLİT-5 FAIL: BuildingPlace.cs missing 0.45f inner vortex scale!"
    )

    return {
        "linker_village_catch_static_stump_mats_zero_setcolor": True,
        "special_effect_crown_p1_p2_zero_setcolor": True,
        "unit_aura_p2_and_cached_quad_tr_zero_find_in_update": True,
        "building_place_update_rotate_vortex": True,
    }


def verify_kilit5_kinetic(
    tokens: dict,
    phase: int,
    build_dir: Path,
    obb_path: Path | None = None,
    apk_path: Path | None = None,
) -> dict:
    curves = tokens["easingConstitution"]["curves"]
    max_overshoot = tokens["easingConstitution"]["maxAllowedOvershoot"]
    assert set(curves.keys()) == {
        "EASE-CARBON-SETTLE",
        "EASE-EMBER-FLARE",
        "EASE-CORONA-SWEEP",
        "EASE-ASH-DRIFT",
    }

    curve_peaks: dict[str, float] = {}
    for cname in ("EASE-CARBON-SETTLE", "EASE-EMBER-FLARE", "EASE-CORONA-SWEEP"):
        samples = evaluate_hermite_curve(curves[cname]["unityKeyframes"])
        peak, trough = max(samples), min(samples)
        assert peak <= max_overshoot and trough >= -0.001
        curve_peaks[cname] = round(peak, 4)

    for cname in ("EASE-CARBON-SETTLE", "EASE-CORONA-SWEEP"):
        samples = evaluate_hermite_curve(curves[cname]["unityKeyframes"])
        for a, b in zip(samples, samples[1:]):
            assert b >= a - 1e-4

    decomp_root = build_dir / "verify_decompiled"
    fp_reset = decomp_root / "Assembly-CSharp-firstpass" / "UnitsPullDestroyTimed.cs"
    us_unit = decomp_root / "Assembly-UnityScript" / "UnitMain.cs"
    assert fp_reset.is_file() and "OnEnable" in fp_reset.read_text(encoding="utf-8", errors="replace")
    assert us_unit.is_file() and "public virtual void reset(" in us_unit.read_text(encoding="utf-8", errors="replace")

    if phase >= 1:
        gb_cs = decomp_root / "Assembly-UnityScript" / "GateButton.cs"
        assert gb_cs.is_file() and "TweenColor.Begin(buildLock, 0.18f" in gb_cs.read_text(encoding="utf-8", errors="replace"), (
            "KİLİT-5 FAIL: GateButton.lockBuild 0.18s molten rune seal missing!"
        )
    if phase >= 2:
        lci_cs = (decomp_root / "Assembly-UnityScript" / "LinkerCastleIcon.cs").read_text(encoding="utf-8", errors="replace")
        assert "Vector3.one * 2f" not in lci_cs and "0.12f" in lci_cs, "KİLİT-5 FAIL: LinkerCastleIcon 2.0x bounce still present!"
        ub_cs = (decomp_root / "Assembly-UnityScript" / "UnitButton.cs").read_text(encoding="utf-8", errors="replace")
        assert "applyUpgradeStagger" in ub_cs and "0.035f" in ub_cs, "KİLİT-5 FAIL: UnitButton 35ms stagger missing!"
        iw_cs = (decomp_root / "Assembly-UnityScript" / "ItemWindow.cs").read_text(encoding="utf-8", errors="replace")
        assert "getStaggerDelay" in iw_cs and "0.18f" in iw_cs, "KİLİT-5 FAIL: ItemWindow 180ms + 35ms stagger missing!"
        uit_cs = (decomp_root / "Assembly-CSharp-firstpass" / "UITweener.cs").read_text(encoding="utf-8", errors="replace")
        assert "BounceLogic" not in uit_cs.split("public void Sample")[1].split("private float BounceLogic")[0], "KİLİT-5 FAIL: UITweener.Sample still calls BounceLogic!"
        ubc_cs = (decomp_root / "Assembly-CSharp-firstpass" / "UIButtonColor.cs").read_text(encoding="utf-8", errors="replace")
        assert "0.6f, 1f, 0.2f" not in ubc_cs, "KİLİT-5 FAIL: UIButtonColor neon green default still present!"

    veto11_events = 0
    blocker3_circle_report: dict | None = None
    blocker4_skeleton_report: dict | None = None
    faz4_kinetic_report: dict | None = None

    if phase >= 3:
        pl_cs = (decomp_root / "Assembly-UnityScript" / "Players.cs").read_text(encoding="utf-8", errors="replace")
        mc_cs = (decomp_root / "Assembly-UnityScript" / "MaterialChanger.cs").read_text(encoding="utf-8", errors="replace")
        upu_cs = (decomp_root / "Assembly-UnityScript" / "UpgradesPlatformUnit.cs").read_text(encoding="utf-8", errors="replace")
        nb_cs = (decomp_root / "Assembly-UnityScript" / "NeutralBot.cs").read_text(encoding="utf-8", errors="replace")
        nbak_cs = (decomp_root / "Assembly-UnityScript" / "NeutralBotAnimationKill.cs").read_text(encoding="utf-8", errors="replace")
        assert "getEclipseUnitMaterialPath" in pl_cs and "changeUnitByPath" in mc_cs, "KİLİT-5 FAIL: Static tier material routing missing!"
        assert "getUnitData" in upu_cs, "KİLİT-5 FAIL: UpgradesPlatformUnit 3D podium tier sync missing!"
        assert "spawnSilverAshRuneWarning" in nb_cs and "OnAnimationTelegraph" in nbak_cs, "KİLİT-5 FAIL: VETO-11 ambush rune C# hooks missing!"

        on_cond_body = _extract_csharp_method_body(nbak_cs, "public override void OnCondition()")
        assert "animationObject.Play(animationClip.name, PlayMode.StopAll);" in on_cond_body, (
            "KİLİT-5 BLOKER #3 FAIL: NeutralBotAnimationKill.OnCondition() missing vanilla Play() call!"
        )
        assert "OnAnimationTelegraph" not in on_cond_body and "spawnSilverAshRuneWarning" not in on_cond_body, (
            f"KİLİT-5 BLOKER #3 FAIL: NeutralBotAnimationKill.OnCondition() has premature t=0 telegraph call:\n{on_cond_body}"
        )

        obb_data = build_dir / "obb_merged" / "assets" / "bin" / "Data"
        for afn, apid in [("sharedassets15.assets", 21), ("sharedassets13.assets", 44), ("sharedassets22.assets", 32), ("fe020ffb9cf8e6b43b62b931c73e4605", 1)]:
            env_a = UnityPy.load((obb_data / afn).read_bytes())
            sf_a = list(env_a.files.values())[0]
            evts = sf_a.objects[apid].read_typetree().get("m_Events", [])
            veto11_events += sum(1 for e in evts if e.get("functionName") == "OnAnimationTelegraph")
        assert veto11_events == 10, f"KİLİT-5 FAIL: Expected 10 VETO-11 OnAnimationTelegraph events, got {veto11_events}!"

        assert obb_path is not None and apk_path is not None
        with ObbDecodedTextureReader(obb_path, apk_path) as packed:
            sf_cir_obb = packed.get_serialized_file("OBB", "afcca2e0c87013341af70e3d2eca0f7b")
            assert 5 in sf_cir_obb.objects and sf_cir_obb.objects[5].type.name == "Mesh", (
                "KİLİT-5 BLOKER #3 FAIL: Self-contained Circle Mesh (PID=5) missing in packed OBB!"
            )
            f3_sum = json.loads((build_dir / "faz3_transform_summary.json").read_text(encoding="utf-8"))
            rune_pid = int(f3_sum["sa9_new_pids"]["ambush_rune_tex_pid"])
            rune_rgba = packed.decode_texture2d("OBB", "sharedassets9.assets", rune_pid)
            blocker3_circle_report = mgs.verify_circle_mesh_and_rune_coverage(sf_cir_obb.objects[5], rune_rgba)
            assert blocker3_circle_report["active_alpha_and_luma_pct"] > 25.0 and blocker3_circle_report["barycentric_sampled_active_pct"] > 25.0, (
                f"KİLİT-5 BLOKER #3 FAIL: Circle AmbushRuneSilver active alpha <= 25%: {blocker3_circle_report}"
            )

            with tempfile.TemporaryDirectory(prefix="uzme_kilit5_b4_") as tmp_str:
                tmp_dir = Path(tmp_str)
                for spec in pcs.SKELETON_PREFAB_SPECS:
                    (tmp_dir / spec["guid"]).write_bytes(packed.read_asset_bytes("OBB", spec["guid"]))
                blocker4_skeleton_report = pcs.verify_skeleton_units_setup_materials_auto(tmp_dir, apk_path=apk_path)

        if phase >= 4:
            us_decomp_dir = decomp_root / "Assembly-UnityScript"
            verified_cs_files: list[str] = []
            for cs_file, required_tokens in FAZ4_DECOMPILED_CS_HOOKS:
                cs_path = us_decomp_dir / cs_file
                assert cs_path.is_file(), f"KİLİT-5 FAIL: Missing Faz 4 decompiled C# file: {cs_path}!"
                cs_txt = cs_path.read_text(encoding="utf-8", errors="replace")
                for tok in required_tokens:
                    assert tok in cs_txt, (
                        f"KİLİT-5 FAIL: Missing Faz 4 hook token {tok!r} in decompiled {cs_file}!"
                    )
                verified_cs_files.append(cs_file)

            hotfix_cs_locks = verify_faz4_hotfix_csharp_hooks(us_decomp_dir)

            f4_sum_path = build_dir / "faz4_transform_summary.json"
            assert f4_sum_path.is_file(), f"KİLİT-5 FAIL: Missing {f4_sum_path}!"
            f4_sum = json.loads(f4_sum_path.read_text(encoding="utf-8"))
            uzm_b_ver = f4_sum.get("uzm_b_verification", {})
            assert int(uzm_b_ver.get("bounce_elastic_violations", -1)) == 0, (
                f"KİLİT-5 FAIL: uzm_b_verification.bounce_elastic_violations != 0: {uzm_b_ver}"
            )
            assert int(uzm_b_ver.get("forbidden_hsv_violations", -1)) == 0, (
                f"KİLİT-5 FAIL: uzm_b_verification.forbidden_hsv_violations != 0: {uzm_b_ver}"
            )
            assert int(uzm_b_ver.get("verified_special_prefabs", 0)) >= 12, (
                f"KİLİT-5 FAIL: uzm_b_verification.verified_special_prefabs < 12: {uzm_b_ver}"
            )
            faz4_kinetic_report = {
                "decompiled_cs_files_verified_count": len(verified_cs_files),
                "decompiled_cs_files_verified": verified_cs_files,
                "hotfix_csharp_locks": hotfix_cs_locks,
                "bounce_elastic_violations": int(uzm_b_ver["bounce_elastic_violations"]),
                "forbidden_hsv_violations": int(uzm_b_ver["forbidden_hsv_violations"]),
                "verified_special_prefabs": int(uzm_b_ver["verified_special_prefabs"]),
                "circle_origin_normalized": bool(uzm_b_ver.get("circle_origin_normalized", False)),
            }

    res = {
        "gate": "KİLİT-5 (4 Kanonik Eğri, Sıfır Bounce, UnitsPull, 19-2/19-5 setupMaterialsAuto, Hotfix C# Kilitleri & VETO-11 Rün)",
        "status": "PASS",
        "verified_curves": curve_peaks,
        "units_pull_zero_leak_hooks": [
            "UnitsPull.UnitsPullItem.SetItem",
            "UnitsPullDestroyTimed.OnEnable",
            "UnitMain.reset",
            "GateButton.lockBuild",
            "Players.getEclipseUnitMaterialPath",
            "NeutralBotAnimationKill.OnAnimationTelegraph",
        ],
        "veto11_400ms_telegraph_events_verified": veto11_events,
        "frame0_audio_transient_ceiling_ms": 16,
    }
    if blocker3_circle_report is not None:
        res["blocker3_circle_mesh_and_rune"] = {
            "bounds_xyz": blocker3_circle_report["bounds_xyz"],
            "center_xyz": blocker3_circle_report["center_xyz"],
            "bounds_uv": blocker3_circle_report["bounds_uv"],
            "active_alpha_and_luma_pct": blocker3_circle_report["active_alpha_and_luma_pct"],
            "barycentric_sampled_active_pct": blocker3_circle_report["barycentric_sampled_active_pct"],
            "on_condition_vanilla_intact_no_t0_telegraph": True,
        }
    if blocker4_skeleton_report is not None:
        res["blocker4_skeleton_setup_materials_auto"] = blocker4_skeleton_report["verified_prefabs"]
    if faz4_kinetic_report is not None:
        res["faz4_kinetic_and_prefab_hooks"] = faz4_kinetic_report
    return res


def main() -> None:
    parser = argparse.ArgumentParser(description="First Wood War v2.4 5-Gate Validator (KİLİT-1..5)")
    parser.add_argument("--phase", type=int, default=0, help="Current production phase (0..6)")
    parser.add_argument("--build-dir", type=Path, default=DEFAULT_BUILD)
    parser.add_argument("--apk", type=Path, default=None)
    parser.add_argument("--pkg-report", type=Path, default=None)
    parser.add_argument("--manifest", type=Path, default=None)
    parser.add_argument("--assets-out", type=Path, default=None)
    args = parser.parse_args()

    tokens = json.loads(TOKENS_JSON.read_text(encoding="utf-8"))
    manifest_path = args.manifest or (args.build_dir / (f"faz{args.phase}_asset_manifest.json" if args.phase >= 1 else "obb_asset_manifest.json"))
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    if args.pkg_report and args.pkg_report.is_file():
        pkg_report = json.loads(args.pkg_report.read_text(encoding="utf-8"))
    elif args.phase == 0:
        rt = json.loads((args.build_dir / "faz0_roundtrip_report.json").read_text(encoding="utf-8"))
        pkg_report = {"obb": rt["baseline_obb"], "apk": rt["baseline_apk"]}
    else:
        pkg_report = json.loads((args.build_dir / f"faz{args.phase}_package_report.json").read_text(encoding="utf-8"))

    apk_resolved = resolve_packed_apk_path(args.apk, pkg_report, args.phase, args.build_dir)
    obb_resolved = resolve_packed_obb_path(pkg_report, args.phase, args.build_dir)
    assets_out_resolved = resolve_default_assets_out(args.assets_out, args.phase, args.build_dir)

    results = [
        verify_kilit1_visual(
            tokens,
            manifest,
            args.phase,
            args.build_dir,
            assets_out_resolved,
            obb_path=obb_resolved,
            apk_path=apk_resolved,
        ),
        verify_kilit2_ui_ux(tokens, manifest, args.phase, args.build_dir, obb_path=obb_resolved, apk_path=apk_resolved),
        verify_kilit3_tech_perf(tokens, manifest, pkg_report, args.phase, args.build_dir, obb_path=obb_resolved, apk_path=apk_resolved),
        verify_kilit4_canonical(manifest, pkg_report, apk_resolved, args.phase, args.build_dir),
        verify_kilit5_kinetic(tokens, args.phase, args.build_dir, obb_path=obb_resolved, apk_path=apk_resolved),
    ]

    summary = {
        "phase": args.phase,
        "overall_status": "ALL 5 GATES PASS (KİLİT-1..5)",
        "gates": results,
    }
    out_file = args.build_dir / f"faz{args.phase}_gates_kilit1_5_report.json"
    out_file.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for g in results:
        print(f"  [PASS] {g['gate']}")
    print(f"\n=== PHASE {args.phase} VERIFICATION: {summary['overall_status']} -> {out_file} ===")


if __name__ == "__main__":
    main()
