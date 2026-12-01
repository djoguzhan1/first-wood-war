#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — Faz 4 UZM-A Specialist Module:
Castles, 21 Towers (`LOCK-04`), `BuildingPlace`, `Players` Common Faction Materials,
38 Villages/Shrines (Static `StumpRingsP0/P1/P2/P5` Pre-Baked Growth Rings) & `ETC_RGB4` (`RGBA` Byte-Order) Scene Atlas Engineer.

Strict Wave-1 Isolation & Zero-Regression Contract:
  - Single owned file: `tools/pipeline/faz4_castles_towers_villages_specialist.py`.
  - Primary entrypoint called by `LİDER-0` in Wave 2:
      `apply_castles_towers_villages(obb_data: Path, apk_data: Path, vanilla: VanillaArchiveReader) -> dict`
  - ALWAYS loads live containers via `(obb_data / fn).read_bytes()` and `(apk_data / "mainData").read_bytes()`
    so Faz 1–3 outputs (`sa9:26`, `sa9:31`, `sa9:501..543`, `sa8:4/6`, Boss UV islands, BMFonts, UIAtlases)
    and UZM-C allocations (`sa9:580..588`, `sa9:598..603`) are NEVER overwritten!
  - Uses ONLY allocated `sharedassets9.assets` PathIDs `550..579` + `590..597` (38 objects: 19 Texture2D + 19 Material)
    and registers all 19 lowercase `ResourceManager` keys in `mainData`.
"""
from __future__ import annotations

import argparse
import collections
import copy
import json
import math
import shutil
import sys
import zipfile
from pathlib import Path
from typing import Any, Final

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_dilation, distance_transform_edt, gaussian_filter
import texture2ddecoder
import UnityPy
from UnityPy.enums import TextureFormat
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

REPO_ROOT: Final[Path] = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.pipeline import etc1_codec_specialist as ecs
from tools.pipeline import faz1_ui_font_builder as f1
from tools.pipeline import fissure_art_specialist as fas
from tools.pipeline import prefab_clr_specialist as pcs
from tools.pipeline.faz2_hud_windows_builder import VanillaArchiveReader
from tools.pipeline.faz3_units_bosses_builder import (
    C_CARBON_DEEP,
    C_CARBON_HIGHLIGHT,
    C_CARBON_MID,
    C_IRON_DARK,
    C_IRON_HIGHLIGHT,
    C_IRON_MID,
    ILLUMIN_DIFFUSE_GUID,
    ILLUMIN_DIFFUSE_PID,
    P1_CORE,
    P1_HALO,
    P1_LIP,
    P2_CORE,
    P2_HALO,
    P2_LIP,
    P2_MID,
    P5_CORE,
    P5_LIP,
    P5_MIST,
    P5_PEAK,
    clone_object_in_sf,
    collect_model_meshes,
    make_illumin_mat_tt,
    parse_unity_mesh_obj,
    rasterize_uv_masks,
    remap_vanilla_to_carbon_wood,
    sanitize_rgb_for_etc1_zero_neon,
    write_tex2d_typetree,
)

# =============================================================================
# 1. Canonical UZM-A PathID, Turret, Atlas & Sprite Tables
# =============================================================================

PLAYER_TURRETS1_GUID: Final[str] = "07514f9d332085642bff7ffca7cdffdc"
PLAYER_TURRETS1_PID: Final[int] = 1

TURRET_GATE_MODELS: Final[tuple[tuple[str, str, tuple[int, int, int, int], str], ...]] = (
    # (label, guid, (x0, x1, y0, y1) in top-down 512x512, branch_style)
    ("gate_1", "d79649347da2b644ea568fcce6e33742", (0, 256, 0, 256), "A"),
    ("gate_2", "364996089ff7fb84eadc4211b47d1a5c", (256, 512, 0, 256), "A"),
    ("gate_3", "7d560ea5c0c6cca47a82d8c4cdc17767", (0, 256, 256, 512), "B"),
    ("gate_4", "f612f51707514a84babb8047c52cfaeb", (256, 512, 256, 512), "B"),
)

# Allocated `sharedassets9.assets` PathIDs `550..569` — 21 Towers Tier Materials (`LOCK-04`):
# (tex_pid, mat_pid, name, rm_key_lower, faction, level_idx, target_crack_pct, is_etc1)
TURRET_TIER_SPECS: Final[tuple[tuple[int, int, str, str, str, int, float, bool], ...]] = (
    (550, 551, "TurretP1_L0", "materials/buildings/turretp1_l0", "p1", 0, 0.0, True),
    (552, 553, "TurretP2_L0", "materials/buildings/turretp2_l0", "p2", 0, 0.0, True),
    (554, 555, "TurretP1_L1", "materials/buildings/turretp1_l1", "p1", 1, 4.8, False),
    (556, 557, "TurretP2_L1", "materials/buildings/turretp2_l1", "p2", 1, 4.8, False),
    (558, 559, "TurretP1_L2", "materials/buildings/turretp1_l2", "p1", 2, 20.0, False),
    (560, 561, "TurretP2_L2", "materials/buildings/turretp2_l2", "p2", 2, 20.0, False),
    (562, 563, "TurretP1_L3", "materials/buildings/turretp1_l3", "p1", 3, 30.0, False),
    (564, 565, "TurretP2_L3", "materials/buildings/turretp2_l3", "p2", 3, 30.0, False),
    (566, 567, "TurretP1_L4", "materials/buildings/turretp1_l4", "p1", 4, 41.5, False),
    (568, 569, "TurretP2_L4", "materials/buildings/turretp2_l4", "p2", 4, 41.5, False),
)

# Allocated `sharedassets9.assets` PathIDs `570..579` — Castle Hearths, Stump Rings, Gate Seal & Ash Vortex:
# (tex_pid, mat_pid, name, rm_key_lower, size, shader_mode)
DECAL_VFX_SPECS: Final[tuple[tuple[int, int, str, str, int, str], ...]] = (
    (570, 571, "CastleHearthP1", "materials/buildings/castlehearthp1", 256, "particle_add"),
    (572, 573, "CastleHearthP2", "materials/buildings/castlehearthp2", 256, "particle_add"),
    (574, 575, "StumpRingsDecal", "materials/buildings/stumpringsdecal", 256, "particle_add"),
    (576, 577, "GateChainSeal", "materials/buildings/gatechainseal", 256, "particle_add"),
    (578, 579, "RebuildAshVortex", "materials/buildings/rebuildashvortex", 128, "particle_alpha"),
)

# Allocated `sharedassets9.assets` PathIDs `590..597` — Pre-Baked Faction Village Stump Growth Rings
# (CRITICAL BLOCKER #1 Resolution: `Mobile-Particle-Add` `sa4:17` has no `_TintColor`/`_Color` property):
# (tex_pid, mat_pid, name, rm_key_lower, size, shader_mode, faction)
STUMP_RINGS_FACTION_SPECS: Final[tuple[tuple[int, int, str, str, int, str, str], ...]] = (
    (590, 591, "StumpRingsP0", "materials/buildings/stumpringsp0", 256, "particle_alpha", "p0"),
    (592, 593, "StumpRingsP1", "materials/buildings/stumpringsp1", 256, "particle_add", "p1"),
    (594, 595, "StumpRingsP2", "materials/buildings/stumpringsp2", 256, "particle_add", "p2"),
    (596, 597, "StumpRingsP5", "materials/buildings/stumpringsp5", 256, "particle_add", "p5"),
)

DEDICATED_BUILDING_ETC1_ATLASES: Final[tuple[tuple[str, str, int], ...]] = (
    ("Pack1MainAtlas", "sharedassets9.assets", 18),
    ("Pack1Nature2Atlas", "sharedassets9.assets", 19),
    ("Pack1Map12Atlas", "sharedassets20.assets", 6),
    ("Pack1Map13Atlas", "sharedassets21.assets", 11),
    ("Atlas26", "edd843ca667ba554d848c9f09586fe1c", 1),
    ("Map1Diffuse", "sharedassets17.assets", 10),
    ("WallWood2", "1d3fa1b016f904c4caaa50407b1aec6f", 1),
    ("TaddyBear", "sharedassets22.assets", 9),
)

SHARED_LATE_CAMPAIGN_ETC1_ATLASES: Final[tuple[tuple[str, str, int], ...]] = (
    ("SandMainAtlas", "sharedassets21.assets", 12),
    ("26_27_1024", "sharedassets34.assets", 7),
    ("28_29_1024", "sharedassets36.assets", 10),
    ("30_31_1024", "sharedassets38.assets", 15),
    ("32_1024", "sharedassets40.assets", 9),
    ("33_1024", "sharedassets41.assets", 7),
    ("34_1024", "sharedassets42.assets", 9),
    ("35_1024", "sharedassets43.assets", 6),
)

RUNES_TEX_GUID: Final[str] = "0a58504112519e94e8ed73fb055b6941"
RUNES_MAT_GUID: Final[str] = "ac102765b07fd4a3e83dd4d8f19bc9c1"
COMMON_PLAYER2_MAT_GUID: Final[str] = "7c665bbbe55644e4abdd01d4a243f74a"

VILLAGES_38_SPRITES: Final[frozenset[str]] = frozenset({
    # 12 VI-*
    "VI-SawmillVillage", "VI-AltarPower", "VI-Dreamcatcher", "VI-Gong",
    "VI-DeadTrader", "VI-Totem", "VI-PowerCorn", "VI-AltarLife",
    "VI-AltarLife2", "VI-LifeCola", "VI-Bear", "VI-BigBen",
    # 12 NEW-*
    "NEW-Clock", "NEW-Cell", "NEW-Well", "NEW-Flowers",
    "NEW-Book", "NEW-Wigwam", "NEW-Windmill", "NEW-Lever",
    "NEW-Ivories", "NEW-SawmillVillage", "NEW-Apple", "NEW-Barrel",
    # 14 2NEW-*
    "2NEW-Idol2", "2NEW-Wheel", "2NEW-Cross", "2NEW-Pie",
    "2NEW-organ", "2NEW-Balls", "2NEW-Column", "2NEW-shell",
    "2NEW-Devices", "2NEW-Statue", "2NEW-Idol", "2NEW-lifesmap29",
    "2NEW-Mine", "2NEW-Chest",
})

ATLAS0_TARGET_SPRITES: Final[frozenset[str]] = frozenset({
    "build1",
    "build2",
    "towersLightSelect",
})


# =============================================================================
# 2. ETC1 (`RGBA` Byte-Order) & Zero-Neon Sanitizer Wrappers
# =============================================================================

def _resolve_data_dir(base_or_data: Path) -> Path:
    p = Path(base_or_data)
    nested = p / "assets" / "bin" / "Data"
    return nested if nested.is_dir() else p


def compress_rgba_to_etc1_bytes(rgb_or_rgba_td: np.ndarray) -> bytes:
    """Compress top-down `(H, W, 3|4)` array to Unity `ETC_RGB4` using `etcpak.compress_to_etc1`
    with strict **RGBA** input byte ordering (`ecs.encode_etc1_topdown`, NEVER BGRA!).
    """
    fn = getattr(ecs, "compress_rgba_to_etc1_bytes", None)
    if callable(fn):
        return fn(rgb_or_rgba_td)
    return ecs.encode_etc1_topdown(rgb_or_rgba_td[..., :3])


def sanitize_etc1_blocks_zero_neon(rgb_td: np.ndarray, strict_b_le_g: bool = True) -> bytes:
    """Clamp warm charcoal channels (`B <= G`), eliminate any purple (`250..325°`), cyan (`166..204°`),
    or toxic green (`G > R + 12 & G > B + 12`) pixels, compress via **RGBA** `etcpak.compress_to_etc1`,
    and back-decode with `texture2ddecoder.decode_etc1` to verify `0.000000` neon in every 4x4 block!
    """
    work = np.asarray(rgb_td[..., :3], dtype=np.uint8).copy()
    if strict_b_le_g:
        work = ecs.clamp_charcoal_warm_rgb(work)

    # Eliminate any residual green/blue/pink chroma before delegating to 4x4 block ETC1 sanitizer
    f_rgb = work.astype(np.float32) / 255.0
    r, g, b = f_rgb[..., 0], f_rgb[..., 1], f_rgb[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    toxic_green = (g > r + 0.035) & (g > b + 0.035)
    if np.any(toxic_green):
        work[..., 0] = np.where(toxic_green, np.clip(np.round(lum * 255.0), 0, 255), work[..., 0]).astype(np.uint8)
        work[..., 1] = np.where(toxic_green, np.clip(np.round(lum * 248.0), 0, 255), work[..., 1]).astype(np.uint8)
        work[..., 2] = np.where(toxic_green, np.clip(np.round(lum * 236.0), 0, 255), work[..., 2]).astype(np.uint8)

    if strict_b_le_g:
        work = ecs.clamp_charcoal_warm_rgb(work)

    etc_fn = getattr(ecs, "sanitize_etc1_blocks_zero_neon", None)
    if callable(etc_fn):
        etc_bytes = etc_fn(work)
    else:
        etc_bytes = sanitize_rgb_for_etc1_zero_neon(work, strict_b_le_g=strict_b_le_g)

    # Final post-decode 4x4 block check against purple, cyan, AND neon green!
    h, w = work.shape[:2]
    dec = ecs.decode_etc1_topdown(etc_bytes, w, h)
    neon_green_dec = (dec[..., 1] > 150) & (dec[..., 0] < 145) & (dec[..., 2] < 80) & (dec[..., 1] > dec[..., 0] + 16)
    if np.any(neon_green_dec):
        ys_g, xs_g = np.where(neon_green_dec)
        for yb, xb in zip((ys_g // 4) * 4, (xs_g // 4) * 4):
            blk = work[yb : yb + 4, xb : xb + 4].astype(np.float32)
            blum = 0.299 * blk[..., 0] + 0.587 * blk[..., 1] + 0.114 * blk[..., 2]
            work[yb : yb + 4, xb : xb + 4, 0] = np.clip(np.round(blum), 0, 255).astype(np.uint8)
            work[yb : yb + 4, xb : xb + 4, 1] = np.clip(np.round(blum * 0.96), 0, 255).astype(np.uint8)
            work[yb : yb + 4, xb : xb + 4, 2] = np.clip(np.round(blum * 0.90), 0, 255).astype(np.uint8)
        etc_bytes = sanitize_rgb_for_etc1_zero_neon(work, strict_b_le_g=strict_b_le_g)

    return etc_bytes


def write_etc1_tex2d_verified(obj, rgb_td: np.ndarray, name: str | None = None, strict_b_le_g: bool = True) -> dict[str, Any]:
    """Write an `ETC_RGB4` `Texture2D` via TypeTree and immediately back-decode via `texture2ddecoder.decode_etc1`
    to assert `0.000000` purple/cyan/green and `mean(R) >= mean(B)`.
    """
    th, tw = rgb_td.shape[:2]
    etc_raw = sanitize_etc1_blocks_zero_neon(rgb_td[..., :3], strict_b_le_g=strict_b_le_g)

    tt = obj.read_typetree()
    if name is not None:
        tt["m_Name"] = name
    tt["m_Width"] = tw
    tt["m_Height"] = th
    tt["m_TextureFormat"] = int(TextureFormat.ETC_RGB4)
    tt["m_MipMap"] = False
    if "m_MipCount" in tt:
        tt["m_MipCount"] = 1
    tt["m_IsReadable"] = False
    tt["image data"] = etc_raw
    tt["m_CompleteImageSize"] = len(etc_raw)
    if "m_StreamData" in tt:
        tt["m_StreamData"] = {"offset": 0, "size": 0, "path": ""}
    obj.save_typetree(tt)

    # Back-decode directly with `texture2ddecoder.decode_etc1` (BGRA bottom-up -> RGB top-down)
    dec_bgra = np.frombuffer(texture2ddecoder.decode_etc1(etc_raw, tw, th), dtype=np.uint8).reshape(th, tw, 4)
    dec_rgb = np.ascontiguousarray(dec_bgra[::-1, :, [2, 1, 0]])
    hsv = ecs.measure_forbidden_hsv_and_bg(dec_rgb)
    green_px = int(((dec_rgb[..., 1] > 165) & (dec_rgb[..., 0] < 140) & (dec_rgb[..., 2] < 60)).sum())
    mean_rgb = dec_rgb.mean(axis=(0, 1))

    assert hsv["purple_magenta_ratio"] == 0.0, f"ETC1 purple leak in {tt['m_Name']}: {hsv}"
    assert hsv["cyan_neon_ratio"] == 0.0, f"ETC1 cyan leak in {tt['m_Name']}: {hsv}"
    assert green_px == 0, f"ETC1 neon green leak ({green_px} px) in {tt['m_Name']}!"
    assert float(mean_rgb[0]) + 0.25 >= float(mean_rgb[2]), (
        f"ETC1 R<B cool drift in {tt['m_Name']}: mean_rgb={mean_rgb.tolist()}"
    )

    return {
        "name": tt["m_Name"],
        "size": f"{tw}x{th}",
        "format": "ETC_RGB4",
        "purple_magenta_ratio": hsv["purple_magenta_ratio"],
        "cyan_neon_ratio": hsv["cyan_neon_ratio"],
        "neon_green_pixels": green_px,
        "b_gt_g_pixels": hsv["b_gt_g_pixels"],
        "mean_rgb": [round(float(x), 2) for x in mean_rgb],
    }


# =============================================================================
# 3. Procedural Shou Sugi Ban Scene Atlas & Decal Synthesizers
# =============================================================================

def remap_building_atlas_to_shou_sugi_ban(src_rgba: np.ndarray, seed_key: str) -> np.ndarray:
    """Transform building/castle/sawmill/shrine/biome diffuse atlas into tactile *Shou Sugi Ban*
    charred black oak (`#141518..#2B2725`), smoky basalt, forged iron (`#202328..#4A5059`),
    and subtle warm amber-ember soot in deep plank/stone crevices (`R >= G >= B`, `0%` neon).
    """
    h, w = src_rgba.shape[:2]
    base_f = remap_vanilla_to_carbon_wood(src_rgba, faction_tone="p1", seed_key=f"f4_{seed_key}")

    rgb = src_rgba[..., :3].astype(np.float32) / 255.0
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]

    # Narrow high-pass mortar/plank/carving groove detector -> warm amber-soot trace in deep crevices
    blur_fine = gaussian_filter(lum, sigma=1.35)
    crevice = np.clip((blur_fine - lum) * 4.4, 0.0, 1.0)
    crevice = np.clip(crevice - 0.50 * gaussian_filter(crevice, sigma=2.8), 0.0, 1.0)

    # Detect originally bright warm/emissive trim (torches, windows, gold inlays, lava) without catching pink/green/blue
    warm_orig = np.clip((rgb[..., 0] - np.maximum(rgb[..., 1], rgb[..., 2]) * 0.72) * 1.6, 0.0, 1.0) * np.clip((lum - 0.35) * 1.8, 0.0, 1.0)

    amber_soot = np.array([186, 124, 44], dtype=np.float32) / 255.0   # warm amber-soot (R > G > B)
    hearth_glow = np.array([232, 174, 78], dtype=np.float32) / 255.0  # warm eclipse gold (R > G > B)

    out_f = np.clip(
        base_f * 0.94
        + amber_soot * (0.28 * np.power(crevice, 1.45)[..., None])
        + hearth_glow * (0.34 * np.power(warm_orig, 1.35)[..., None]),
        0.0,
        1.0,
    )
    out_u8 = np.round(out_f * 255.0).astype(np.uint8)
    return ecs.clamp_charcoal_warm_rgb(out_u8)


def synthesize_castle_hearth_rgba(size: int, faction: str) -> np.ndarray:
    """Synthesize `256x256 RGBA32` `CastleHearthP1` (`#FFFCE8 -> #FFD470 -> #D99226`) or
    `CastleHearthP2` (`#FF5848 -> #FF1A24 -> #9E0B14`, strictly `B <= G`, `0%` purple/blue!)
    radial *Shou Sugi Ban* furnace core + branching crack network with `alpha = 0` outer rim.
    """
    ss = 2
    S = size * ss
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    cy, cx = (size - 1) * 0.5, (size - 1) * 0.5
    rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (size * 0.5)

    # Radial branching crack network (2x supersampled)
    vein_img = Image.new("L", (S, S), 0)
    d_vein = ImageDraw.Draw(vein_img)
    rng = f1.seeded_rng(f"castle_hearth_{faction}_v4")
    c_hi = (S - 1) * 0.5
    r_max_hi = S * 0.44
    n_rays = 18
    for i in range(n_rays):
        ang = (2.0 * math.pi * i / n_rays) + rng.uniform(-0.14, 0.14)
        r0 = r_max_hi * rng.uniform(0.06, 0.18)
        r1 = r_max_hi * rng.uniform(0.68, 0.95)
        fas._draw_sharp_branch_bolt(
            d_vein,
            rng,
            c_hi + math.cos(ang) * r0,
            c_hi + math.sin(ang) * r0,
            c_hi + math.cos(ang + rng.uniform(-0.18, 0.18)) * r1,
            c_hi + math.sin(ang + rng.uniform(-0.18, 0.18)) * r1,
            core_w=3 if i % 2 == 0 else 2,
            val_start=255,
            val_end=150,
            max_depth=2,
        )
    veins = np.array(vein_img.resize((size, size), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
    vein_halo = gaussian_filter(veins, sigma=1.15)

    hfield, _ = f1.generate_tactile_wood_relief(size, size, f"hearth_bark_{faction}", radial=True)

    # Smooth zero-border radial envelope (`alpha == 0` for `rr >= 0.94`)
    edge_fade = np.clip((0.94 - rr) / 0.20, 0.0, 1.0) ** 1.6
    core_furnace = np.exp(-np.square(rr / 0.34)) * (0.82 + 0.18 * hfield)
    mid_furnace = np.exp(-np.square(rr / 0.62)) * (0.55 + 0.45 * hfield)

    intensity = np.clip((0.88 * core_furnace + 0.42 * mid_furnace + 0.85 * veins + 0.36 * vein_halo) * edge_fade, 0.0, 1.0)
    # Guarantee exact 0 on outermost 2px border
    intensity[:2, :] = 0.0
    intensity[-2:, :] = 0.0
    intensity[:, :2] = 0.0
    intensity[:, -2:] = 0.0

    if faction == "p1":
        c_outer = np.array([217, 146, 38], dtype=np.float32) / 255.0   # #D99226
        c_mid = np.array([255, 212, 112], dtype=np.float32) / 255.0    # #FFD470
        c_peak = np.array([255, 252, 232], dtype=np.float32) / 255.0   # #FFFCE8
    else:
        # Strict `G >= B` crimson magma (`0%` blue/magenta!)
        c_outer = np.array([158, 12, 10], dtype=np.float32) / 255.0    # warm #9E0C0A
        c_mid = np.array([255, 28, 22], dtype=np.float32) / 255.0      # warm #FF1C16
        c_peak = np.array([255, 88, 68], dtype=np.float32) / 255.0     # warm #FF5844

    rgb_f = (
        c_outer * np.clip(intensity * 1.35, 0.0, 1.0)[..., None] * (1.0 - np.power(intensity, 1.4)[..., None])
        + c_mid * np.power(intensity, 1.15)[..., None]
        + c_peak * (0.85 * np.power(intensity, 2.5)[..., None])
    )
    rgb_u8 = ecs.clamp_charcoal_warm_rgb(np.round(np.clip(rgb_f, 0.0, 1.0) * 255.0).astype(np.uint8))
    alpha_u8 = np.round(np.clip(intensity * 1.08, 0.0, 1.0) * 255.0).astype(np.uint8)
    out = np.dstack([rgb_u8, alpha_u8])
    return fas.sanitize_forbidden_hsv_rgba(out, faction=faction)


def synthesize_stump_rings_decal_rgba(size: int = 256) -> np.ndarray:
    """Synthesize `256x256 RGBA32` `StumpRingsDecal`: 5 concentric organic tree-stump growth rings
    + radial capillary drying splits in neutral warm ivory `#FFFCE8` (`R >= G >= B`) so runtime
    vertex/tint color cleanly maps to `Player 0` cold ash, `Player 1` `#FFD470`, or `Player 2` `#FF1A24`.
    """
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    cy, cx = (size - 1) * 0.5, (size - 1) * 0.5
    rng = f1.seeded_rng("stump_rings_decal_v4")

    # Organic trunk wobble so the 5 growth rings feel carved in real timber rather than geometric CAD circles
    theta = np.arctan2(yy - cy, xx - cx)
    wobble = (
        0.022 * np.sin(theta * 3.0 + 0.5)
        + 0.015 * np.cos(theta * 5.0 - 1.1)
        + 0.009 * np.sin(theta * 9.0 + 2.0)
    )
    noise_fine = gaussian_filter(rng.standard_normal((size, size)).astype(np.float32), sigma=1.4)
    noise_fine /= max(1e-5, float(np.std(noise_fine)))
    rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (size * 0.5) + wobble + 0.006 * noise_fine

    # 5 distinct concentric growth rings at normalized radii `(0.17, 0.32, 0.48, 0.65, 0.82)`
    ring_radii = (0.17, 0.32, 0.48, 0.65, 0.82)
    ring_field = np.zeros((size, size), dtype=np.float32)
    for idx_r, r_c in enumerate(ring_radii):
        width_r = 0.024 if idx_r in (0, 4) else 0.020
        band = np.exp(-np.square((rr - r_c) / width_r))
        # Crisp inner heartwood lip
        fine_core = np.exp(-np.square((rr - r_c) / (width_r * 0.45)))
        ring_field = np.maximum(ring_field, 0.58 * band + 0.48 * fine_core)

    # Radial heartwood capillary fissures bridging the 5 rings
    ss = 2
    S = size * ss
    cap_img = Image.new("L", (S, S), 0)
    d_cap = ImageDraw.Draw(cap_img)
    c_hi = (S - 1) * 0.5
    for k in range(24):
        ang = (2.0 * math.pi * k / 24.0) + rng.uniform(-0.10, 0.10)
        r_in = S * 0.5 * rng.uniform(0.12, 0.34)
        r_out = S * 0.5 * rng.uniform(0.55, 0.86)
        fas._draw_sharp_branch_bolt(
            d_cap,
            rng,
            c_hi + math.cos(ang) * r_in,
            c_hi + math.sin(ang) * r_in,
            c_hi + math.cos(ang + rng.uniform(-0.08, 0.08)) * r_out,
            c_hi + math.sin(ang + rng.uniform(-0.08, 0.08)) * r_out,
            core_w=2 if k % 3 == 0 else 1,
            val_start=230,
            val_end=155,
            max_depth=1,
        )
    capillaries = np.array(cap_img.resize((size, size), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0

    edge_fade = np.clip((0.94 - rr) / 0.10, 0.0, 1.0)
    val = np.clip((ring_field + 0.62 * capillaries) * edge_fade, 0.0, 1.0)
    val[:2, :] = 0.0
    val[-2:, :] = 0.0
    val[:, :2] = 0.0
    val[:, -2:] = 0.0

    # Neutral warm ivory `#FFFCE8` (`[255, 252, 232]`) peak -> warm parchment rim `#E8DEC8`
    c_ivory_peak = np.array([255, 252, 232], dtype=np.float32) / 255.0
    c_ivory_soft = np.array([232, 222, 200], dtype=np.float32) / 255.0
    rgb_f = c_ivory_soft * (val * (1.0 - val))[..., None] + c_ivory_peak * np.power(val, 0.85)[..., None]
    rgb_u8 = ecs.clamp_charcoal_warm_rgb(np.round(np.clip(rgb_f, 0.0, 1.0) * 255.0).astype(np.uint8))
    alpha_u8 = np.round(val * 255.0).astype(np.uint8)
    return fas.sanitize_forbidden_hsv_rgba(np.dstack([rgb_u8, alpha_u8]), faction="p1")


def _build_concentric_stump_rings_field(size: int = 256, seed_tag: str = "stump_rings_static_v4") -> tuple[np.ndarray, np.ndarray]:
    """Build strictly concentric 5-ring tree-stump growth ring + 24 radial heartwood capillary field
    (`0%` spiral/vortex twist!) with outermost 2px border locked to `0.0`.
    """
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    cy, cx = (size - 1) * 0.5, (size - 1) * 0.5
    rng = f1.seeded_rng(seed_tag)

    theta = np.arctan2(yy - cy, xx - cx)
    wobble = (
        0.022 * np.sin(theta * 3.0 + 0.5)
        + 0.015 * np.cos(theta * 5.0 - 1.1)
        + 0.009 * np.sin(theta * 9.0 + 2.0)
    )
    noise_fine = gaussian_filter(rng.standard_normal((size, size)).astype(np.float32), sigma=1.4)
    noise_fine /= max(1e-5, float(np.std(noise_fine)))
    rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (size * 0.5) + wobble + 0.006 * noise_fine

    # 5 closed concentric growth rings (`0.17, 0.32, 0.48, 0.65, 0.82`) — strictly radial, zero spiral phase
    ring_radii = (0.17, 0.32, 0.48, 0.65, 0.82)
    ring_field = np.zeros((size, size), dtype=np.float32)
    for idx_r, r_c in enumerate(ring_radii):
        width_r = 0.024 if idx_r in (0, 4) else 0.020
        band = np.exp(-np.square((rr - r_c) / width_r))
        fine_core = np.exp(-np.square((rr - r_c) / (width_r * 0.45)))
        ring_field = np.maximum(ring_field, 0.58 * band + 0.48 * fine_core)

    ss = 2
    S = size * ss
    cap_img = Image.new("L", (S, S), 0)
    d_cap = ImageDraw.Draw(cap_img)
    c_hi = (S - 1) * 0.5
    for k in range(24):
        ang = (2.0 * math.pi * k / 24.0) + rng.uniform(-0.10, 0.10)
        r_in = S * 0.5 * rng.uniform(0.12, 0.34)
        r_out = S * 0.5 * rng.uniform(0.55, 0.86)
        fas._draw_sharp_branch_bolt(
            d_cap,
            rng,
            c_hi + math.cos(ang) * r_in,
            c_hi + math.sin(ang) * r_in,
            c_hi + math.cos(ang + rng.uniform(-0.08, 0.08)) * r_out,
            c_hi + math.sin(ang + rng.uniform(-0.08, 0.08)) * r_out,
            core_w=2 if k % 3 == 0 else 1,
            val_start=230,
            val_end=155,
            max_depth=1,
        )
    capillaries = np.array(cap_img.resize((size, size), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0

    hfield, _ = f1.generate_tactile_wood_relief(size, size, f"{seed_tag}_grain", radial=True)
    edge_fade = np.clip((0.94 - rr) / 0.10, 0.0, 1.0)
    val = np.clip((ring_field + 0.62 * capillaries) * (0.90 + 0.10 * hfield) * edge_fade, 0.0, 1.0)
    val[:2, :] = 0.0
    val[-2:, :] = 0.0
    val[:, :2] = 0.0
    val[:, -2:] = 0.0
    return val, hfield


def synthesize_stump_rings_faction_rgba(size: int = 256, faction: str = "p0") -> np.ndarray:
    """Synthesize pre-baked `256x256 RGBA32` static village stump growth rings (`StumpRingsP0/P1/P2/P5`)
    since `Mobile-Particle-Add` (`sa4:17`) has no `_TintColor`/`_Color` property:
      - `p0` (`StumpRingsP0`, `Mobile-Particle-Alpha` `sa7:54`): quenched cold ash concentric growth rings
        + radial capillary splits (`#181617 / #202328 / #4A5059`, `max RGB <= 96`, `%0` bright emission).
      - `p1` (`StumpRingsP1`, `Mobile-Particle-Add` `sa4:17`): solar white-gold concentric growth rings
        (`#FFFCE8` core -> `#FFD470` corona -> `#D99226` lip, active `R > G > B`, `B > G == 0 px`).
      - `p2` (`StumpRingsP2`, `Mobile-Particle-Add` `sa4:17`): crimson magma concentric growth rings
        (`#FF1A24` core -> `#9E0B14` deep ember warm-clamped, active `R >> G >= B`, `B > G == 0 px`, `mean R > 2.2 * mean G`).
      - `p5` (`StumpRingsP5`, `Mobile-Particle-Add` `sa4:17`): cold silver-ash corona concentric growth rings
        (`#C8D0DC` core -> `#6F7682` halo, `%0.000` purple/cyan).
    All 4 textures strictly enforce `alpha == 0` on the outermost 2px frame.
    """
    val, hfield = _build_concentric_stump_rings_field(size, seed_tag="stump_rings_decal_v4")
    active = val >= (4.0 / 255.0)
    t = np.clip(val * (0.94 + 0.06 * hfield), 0.0, 1.0)

    if faction == "p0":
        # Cold quenched ash (`#181617` -> `#202328` -> `#4A5059`, `max RGB <= 92 <= 96`, `%0` bright glow)
        c_soot = np.array([24.0, 22.0, 23.0], dtype=np.float32)    # #181617
        c_basalt = np.array([32.0, 35.0, 40.0], dtype=np.float32)  # #202328
        c_ash = np.array([74.0, 80.0, 89.0], dtype=np.float32)     # #4A5059
        u0 = np.clip(t / 0.45, 0.0, 1.0)[..., None]
        u1 = np.power(np.clip((t - 0.45) / 0.55, 0.0, 1.0), 1.15)[..., None]
        rgb_low = c_soot * (1.0 - u0) + c_basalt * u0
        rgb_high = c_basalt * (1.0 - u1) + c_ash * u1
        rgb_255 = np.where((t <= 0.45)[..., None], rgb_low, rgb_high)
        rgb_u8 = np.where(active[..., None], np.clip(np.round(rgb_255), 0, 92).astype(np.uint8), 0)
        alpha_u8 = np.where(active, np.round(np.clip(val * 0.92, 0.02, 0.92) * 255.0), 0.0).astype(np.uint8)
        out = fas.sanitize_forbidden_hsv_rgba(np.dstack([rgb_u8, alpha_u8]), faction="p5")
        out[..., :3] = np.where(active[..., None], np.minimum(out[..., :3], 92), 0)
        out[..., 3] = np.where(active, out[..., 3], 0)
    elif faction == "p1":
        # Solar white-gold (`#D99226` lip -> `#FFD470` corona -> `#FFFCE8` core, strictly `R > G > B`, `B > G == 0 px`)
        c_lip = np.array([217.0, 146.0, 38.0], dtype=np.float32)     # #D99226
        c_corona = np.array([255.0, 212.0, 112.0], dtype=np.float32)  # #FFD470
        c_core = np.array([255.0, 252.0, 232.0], dtype=np.float32)    # #FFFCE8
        u0 = np.clip(t / 0.55, 0.0, 1.0)[..., None]
        u1 = np.power(np.clip((t - 0.55) / 0.45, 0.0, 1.0), 1.30)[..., None]
        rgb_low = (c_lip * (1.0 - u0) + c_corona * u0) * (0.82 + 0.18 * u0)
        rgb_high = c_corona * (1.0 - u1) + c_core * u1
        rgb_255 = np.where((t <= 0.55)[..., None], rgb_low, rgb_high)
        rgb_u8 = np.where(active[..., None], np.clip(np.round(rgb_255), 0, 255).astype(np.uint8), 0)
        alpha_u8 = np.where(active, np.round(np.clip(val * 1.04, 0.02, 1.0) * 255.0), 0.0).astype(np.uint8)
        out = fas.sanitize_forbidden_hsv_rgba(np.dstack([rgb_u8, alpha_u8]), faction="p1")
        r = np.maximum(out[..., 0].astype(np.int32), 16)
        g = np.clip(np.minimum(out[..., 1].astype(np.int32), r - 2), 8, 253)
        b = np.clip(np.minimum(out[..., 2].astype(np.int32), g - 4), 0, 248)
        out[..., 0] = np.where(active, r, 0).astype(np.uint8)
        out[..., 1] = np.where(active, g, 0).astype(np.uint8)
        out[..., 2] = np.where(active, b, 0).astype(np.uint8)
        out[..., 3] = np.where(active, out[..., 3], 0)
    elif faction == "p2":
        # Crimson magma (`#9E0B14` deep ember -> `#FF1A24` core warm-clamped `G >= B`, `R >> G >= B`, `mean R > 2.2 * mean G`)
        c_ember = np.array([158.0, 14.0, 11.0], dtype=np.float32)    # warm #9E0E0B
        c_magma = np.array([255.0, 28.0, 20.0], dtype=np.float32)    # warm #FF1C14
        c_spark = np.array([255.0, 56.0, 34.0], dtype=np.float32)    # hot inner magma crest
        u0 = np.clip(t / 0.72, 0.0, 1.0)[..., None]
        u1 = np.power(np.clip((t - 0.72) / 0.28, 0.0, 1.0), 1.40)[..., None]
        rgb_low = (c_ember * (1.0 - u0) + c_magma * u0) * (0.85 + 0.15 * u0)
        rgb_high = c_magma * (1.0 - u1) + c_spark * u1
        rgb_255 = np.where((t <= 0.72)[..., None], rgb_low, rgb_high)
        rgb_u8 = np.where(active[..., None], np.clip(np.round(rgb_255), 0, 255).astype(np.uint8), 0)
        alpha_u8 = np.where(active, np.round(np.clip(val * 1.04, 0.02, 1.0) * 255.0), 0.0).astype(np.uint8)
        out = fas.sanitize_forbidden_hsv_rgba(np.dstack([rgb_u8, alpha_u8]), faction="p2")
        r = np.maximum(out[..., 0].astype(np.int32), 128)
        g = np.clip(np.minimum(out[..., 1].astype(np.int32), r // 3), 8, 72)
        b = np.clip(np.minimum(out[..., 2].astype(np.int32), g), 0, 72)
        out[..., 0] = np.where(active, r, 0).astype(np.uint8)
        out[..., 1] = np.where(active, g, 0).astype(np.uint8)
        out[..., 2] = np.where(active, b, 0).astype(np.uint8)
        out[..., 3] = np.where(active, out[..., 3], 0)
    elif faction == "p5":
        # Cold silver-ash corona (`#6F7682` halo -> `#C8D0DC` core, `%0.000` purple/cyan)
        c_lip = np.array([92.0, 98.0, 108.0], dtype=np.float32)
        c_halo = np.array([111.0, 118.0, 130.0], dtype=np.float32)   # #6F7682
        c_core = np.array([200.0, 208.0, 220.0], dtype=np.float32)   # #C8D0DC
        c_crest = np.array([222.0, 229.0, 239.0], dtype=np.float32)
        u0 = np.clip(t / 0.45, 0.0, 1.0)[..., None]
        u1 = np.clip((t - 0.45) / 0.40, 0.0, 1.0)[..., None]
        u2 = np.clip((t - 0.85) / 0.15, 0.0, 1.0)[..., None]
        rgb_low = c_lip * (1.0 - u0) + c_halo * u0
        rgb_mid = c_halo * (1.0 - u1) + c_core * u1
        rgb_high = c_core * (1.0 - u2) + c_crest * u2
        rgb_255 = np.where((t <= 0.45)[..., None], rgb_low, np.where((t <= 0.85)[..., None], rgb_mid, rgb_high))
        rgb_u8 = np.where(active[..., None], np.clip(np.round(rgb_255), 0, 255).astype(np.uint8), 0)
        alpha_u8 = np.where(active, np.round(np.clip(val * 0.98, 0.02, 0.98) * 255.0), 0.0).astype(np.uint8)
        out = fas.sanitize_forbidden_hsv_rgba(np.dstack([rgb_u8, alpha_u8]), faction="p5")
        out[..., :3] = np.where(active[..., None], out[..., :3], 0)
        out[..., 3] = np.where(active, out[..., 3], 0)
    else:
        raise ValueError(f"Unsupported stump rings faction: {faction}")

    # Hard-lock outermost 2px frame to exact `[0, 0, 0, 0]` (`alpha == 0`)
    out[:2, :] = 0
    out[-2:, :] = 0
    out[:, :2] = 0
    out[:, -2:] = 0
    return out


def synthesize_gate_chain_seal_rgba(size: int = 256) -> np.ndarray:
    """Synthesize `256x256 RGBA32` `GateChainSeal`: High-contrast Diagonal (`X`) Ember-Chains
    + Central Eclipse Lock Rune (`#FFFCE8` neutral warm-ivory peak contrast, outer `alpha=0`).
    """
    ss = 2
    S = size * ss
    img = Image.new("L", (S, S), 0)
    draw = ImageDraw.Draw(img)
    c = (S - 1) * 0.5

    # 1. Draw interlocking forged chain links along BOTH main diagonals (`X`)
    diag_dirs = ((1.0, 1.0), (1.0, -1.0))
    half_span = S * 0.40
    link_step = 26.0
    n_steps = int((2.0 * half_span) / link_step)

    for dx, dy in diag_dirs:
        inv_l = 1.0 / math.hypot(dx, dy)
        ux, uy = dx * inv_l, dy * inv_l
        nx, ny = -uy, ux
        for idx in range(-n_steps // 2, n_steps // 2 + 1):
            t_pos = idx * link_step
            # Leave clean central socket for the Eclipse Lock Medallion
            if abs(t_pos) < S * 0.105:
                continue
            lx = c + ux * t_pos
            ly = c + uy * t_pos
            if idx % 2 == 0:
                # Open oval chain link
                a_len, b_wid = 15.0, 8.5
                pts_outer = []
                pts_inner = []
                for k in range(24):
                    ang = 2.0 * math.pi * k / 24.0
                    ca, sa = math.cos(ang), math.sin(ang)
                    pts_outer.append((lx + ux * (a_len * ca) + nx * (b_wid * sa), ly + uy * (a_len * ca) + ny * (b_wid * sa)))
                    pts_inner.append((lx + ux * ((a_len - 4.8) * ca) + nx * ((b_wid - 4.4) * sa), ly + uy * ((a_len - 4.8) * ca) + ny * ((b_wid - 4.4) * sa)))
                draw.polygon(pts_outer, fill=242)
                draw.polygon(pts_inner, fill=35)
            else:
                # Edge-on connecting chain bar (bright core)
                p0 = (lx - ux * 12.5, ly - uy * 12.5)
                p1 = (lx + ux * 12.5, ly + uy * 12.5)
                draw.line([p0, p1], fill=255, width=7)

    # 2. Central Eclipse Lock Medallion: double rune ring + 8 cardinal rune notches + dark eclipse void + keyhole rune
    r_outer = S * 0.185
    r_inner = S * 0.132
    r_void = S * 0.108
    draw.ellipse([c - r_outer, c - r_outer, c + r_outer, c + r_outer], outline=255, width=6)
    draw.ellipse([c - r_inner, c - r_inner, c + r_inner, c + r_inner], fill=22, outline=245, width=4)
    draw.ellipse([c - r_void, c - r_void, c + r_void, c + r_void], fill=0)

    for k in range(12):
        ang = 2.0 * math.pi * k / 12.0
        r_a = r_inner + 2.0
        r_b = r_outer + (10.0 if k % 3 == 0 else 4.0)
        draw.line(
            [(c + math.cos(ang) * r_a, c + math.sin(ang) * r_a), (c + math.cos(ang) * r_b, c + math.sin(ang) * r_b)],
            fill=255,
            width=5 if k % 3 == 0 else 3,
        )

    # Crisp glowing padlock/keyhole rune in center of Eclipse void
    kh_r = S * 0.036
    draw.ellipse([c - kh_r, c - kh_r * 1.35, c + kh_r, c + kh_r * 0.65], outline=255, width=5)
    draw.polygon(
        [(c - kh_r * 0.55, c + kh_r * 0.35), (c + kh_r * 0.55, c + kh_r * 0.35), (c + kh_r * 0.85, c + kh_r * 1.95), (c - kh_r * 0.85, c + kh_r * 1.95)],
        outline=255,
        fill=235,
    )

    hi_mask = np.array(img.resize((size, size), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
    halo = gaussian_filter(hi_mask, sigma=1.25)

    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    rr = np.sqrt((xx - (size - 1) * 0.5) ** 2 + (yy - (size - 1) * 0.5) ** 2) / (size * 0.5)
    edge_fade = np.clip((0.95 - rr) / 0.12, 0.0, 1.0)

    val = np.clip((0.86 * hi_mask + 0.34 * halo) * edge_fade, 0.0, 1.0)
    val[:2, :] = 0.0
    val[-2:, :] = 0.0
    val[:, :2] = 0.0
    val[:, -2:] = 0.0

    c_ivory = np.array([255, 252, 232], dtype=np.float32) / 255.0   # #FFFCE8 peak
    c_warm_rim = np.array([235, 220, 190], dtype=np.float32) / 255.0
    rgb_f = c_warm_rim * (val * (1.0 - val))[..., None] + c_ivory * np.power(val, 0.78)[..., None]
    rgb_u8 = ecs.clamp_charcoal_warm_rgb(np.round(np.clip(rgb_f, 0.0, 1.0) * 255.0).astype(np.uint8))
    alpha_u8 = np.round(val * 255.0).astype(np.uint8)
    return fas.sanitize_forbidden_hsv_rgba(np.dstack([rgb_u8, alpha_u8]), faction="p1")


def synthesize_rebuild_ash_vortex_rgba(size: int = 128) -> np.ndarray:
    """Synthesize `128x128 RGBA32` `RebuildAshVortex` (`Mobile-Particle-Alpha` `sa7:54`):
    Inward-spiraling cold basalt/charcoal ash vortex (`#181617 / #202328 / #4A5059`),
    strictly `%0` bright emission (`max RGB <= 92`), outer `alpha = 0`!
    """
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    cy, cx = (size - 1) * 0.5, (size - 1) * 0.5
    dy, dx = yy - cy, xx - cx
    rr = np.sqrt(dx * dx + dy * dy) / (size * 0.5)
    theta = np.arctan2(dy, dx)

    rng = f1.seeded_rng("rebuild_ash_vortex_10s_v4")
    turb = gaussian_filter(rng.standard_normal((size, size)).astype(np.float32), sigma=1.6)
    turb /= max(1e-5, float(np.std(turb)))
    grit = gaussian_filter(rng.random((size, size)).astype(np.float32), sigma=0.75)

    # Logarithmic 4-arm inward ash spiral
    r_safe = np.clip(rr, 0.04, 1.2)
    spiral_phase = 4.0 * theta + 9.5 * np.log(r_safe + 0.14) + 0.45 * turb
    arms = 0.5 + 0.5 * np.cos(spiral_phase)
    arms_sharp = np.power(arms, 2.2)

    ring_env = np.clip((rr - 0.05) / 0.12, 0.0, 1.0) * (np.clip((0.94 - rr) / 0.22, 0.0, 1.0) ** 1.4)
    alpha_f = np.clip((0.35 + 0.65 * arms_sharp) * (0.72 + 0.28 * grit) * ring_env, 0.0, 0.92)
    alpha_f[:2, :] = 0.0
    alpha_f[-2:, :] = 0.0
    alpha_f[:, :2] = 0.0
    alpha_f[:, -2:] = 0.0

    # Strictly cold charcoal/basalt ash `#181617` -> `#202328` -> `#4A5059` (`%0` bright glow!)
    c_soot = np.array([24, 22, 23], dtype=np.float32)      # #181617
    c_basalt = np.array([32, 35, 40], dtype=np.float32)    # #202328
    c_ash = np.array([74, 80, 89], dtype=np.float32)       # #4A5059

    ridge_t = np.clip(arms_sharp * 0.78 + grit * 0.22, 0.0, 1.0)[..., None]
    rgb_255 = c_soot * (1.0 - ridge_t) + c_basalt * (0.55 * ridge_t) + c_ash * (0.45 * np.power(ridge_t, 1.6))
    rgb_u8 = np.clip(np.round(rgb_255), 0, 92).astype(np.uint8)
    alpha_u8 = np.round(alpha_f * 255.0).astype(np.uint8)
    return fas.sanitize_forbidden_hsv_rgba(np.dstack([rgb_u8, alpha_u8]), faction="p5")


def synthesize_dark_chimney_smoke_rgba(size: int = 64) -> np.ndarray:
    """Synthesize `64x64 RGBA32` dark charcoal-ash smoke puff (`#242120 / #4A5059`, `0%` green) for `sa9:23` (`skull`)."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    cy, cx = (size - 1) * 0.5, (size - 1) * 0.5
    rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (size * 0.5)

    rng = f1.seeded_rng("sawmill_chimney_smoke_v4")
    cloud = gaussian_filter(rng.standard_normal((size, size)).astype(np.float32), sigma=3.2)
    cloud /= max(1e-5, float(np.std(cloud)))
    wisp = 0.5 + 0.5 * np.tanh(cloud * 0.9)

    env = (np.clip((0.92 - rr) / 0.42, 0.0, 1.0) ** 1.6) * (0.68 + 0.32 * wisp)
    env[:2, :] = 0.0
    env[-2:, :] = 0.0
    env[:, :2] = 0.0
    env[:, -2:] = 0.0

    c_dark = np.array([36, 33, 32], dtype=np.float32)   # #242120
    c_rim = np.array([74, 78, 84], dtype=np.float32)    # neutral #4A4E54 (`0%` green/purple/cyan!)
    rgb_255 = c_dark * (1.0 - 0.55 * wisp[..., None]) + c_rim * (0.55 * wisp[..., None])
    rgb_u8 = np.clip(np.round(rgb_255), 0, 96).astype(np.uint8)
    alpha_u8 = np.round(np.clip(env * 0.88, 0.0, 1.0) * 255.0).astype(np.uint8)
    return fas.sanitize_forbidden_hsv_rgba(np.dstack([rgb_u8, alpha_u8]), faction="p5")


def synthesize_common_players_sheet_rgba(v_players_rgba: np.ndarray, size: int = 256) -> np.ndarray:
    """Synthesize `256x256 RGBA32` `Players` (`sa9:27`) respecting exact `Common/Player*` UV offsets:
      - `[0.000 .. 0.330]` (`x = 0..84`): `Common/Player2` (`off=(0.0, 0.0)`) -> Crimson Magma (`#FF1A24 -> #9E0B14`),
        charred *Shou Sugi Ban* base + sharp ember veins (`alpha = 180..235` on veins, `0` on dark bark).
      - `[0.330 .. 0.665]` (`x = 85..170`): `Common/Player1` (`off=(0.33, 0.0)`) -> Solar White-Gold (`#FFFCE8 -> #FFD470`),
        charred *Shou Sugi Ban* base + sharp ember veins (`alpha = 180..235` on veins, `0` on dark bark).
      - `[0.665 .. 1.000]` (`x = 170..256`): `Common/Player3` (`Player 0` neutral) & `Common/Player5` (`off=(0.665, 0.0)`) ->
        Cold Basalt-Ash (`#202328 / #4A5059`), **strictly `alpha = 0` (`0%` emission!)**.
    """
    v_up = np.array(
        Image.fromarray(v_players_rgba, "RGBA").resize((size, size), Image.Resampling.BILINEAR),
        dtype=np.uint8,
    )
    out = np.zeros((size, size, 4), dtype=np.uint8)

    # Exact pixel column boundaries with 2-px dark charred seam guards so bilinear filtering never bleeds across strips
    x_p2_end = int(math.floor(0.330 * size))      # 84
    x_p1_start = int(math.ceil(0.330 * size))     # 85
    x_p1_end = int(math.floor(0.665 * size))      # 170
    x_p3_start = int(math.ceil(0.665 * size))     # 171

    for fac, x0, x1 in (("p2", 0, x_p2_end), ("p1", x_p1_start, x_p1_end)):
        sw = x1 - x0
        sub_v = v_up[:, x0:x1]
        base_rgb = remap_vanilla_to_carbon_wood(sub_v, faction_tone=fac, seed_key=f"common_players_{fac}")
        base_rgb = ecs.clamp_charcoal_warm_rgb(np.round(base_rgb * 255.0).astype(np.uint8)).astype(np.float32) / 255.0

        m_strip = np.ones((size, sw), dtype=bool)
        # 2px seam guard on strip left/right edges so adjacent offset sampling never leaks
        m_strip[:, :2] = False
        m_strip[:, -2:] = False

        field = fas.synthesize_sharp_fissure_field(
            size, sw, m_strip, m_strip, np.zeros_like(m_strip), sub_v, seed_key=f"common_strip_{fac}", branch_style="A"
        )
        strip_rgba, _ = fas.bake_sharp_calibrated_fissures(
            base_rgb, field, m_strip, target_pct=22.0, faction=fac
        )
        # Enforce vein alpha strictly inside `[180..235]` on active fissures (`>= 128`) and `0` on dark charred wood
        vein_on = (strip_rgba[..., 3] >= 128) & m_strip
        raw_a = strip_rgba[..., 3].astype(np.float32)
        scaled_vein_a = np.round(180.0 + ((np.clip(raw_a, 128.0, 255.0) - 128.0) / 127.0) * 55.0).astype(np.uint8)
        strip_rgba[..., 3] = np.where(vein_on, scaled_vein_a, 0)
        strip_rgba = fas.sanitize_forbidden_hsv_rgba(strip_rgba, faction=fac)
        out[:, x0:x1] = strip_rgba

    # Strip 3 (`[0.665 .. 1.000]`): Cold Basalt-Ash `#202328 / #4A5059`, `alpha = 0` (`%0` emission!)
    sw3 = size - x_p3_start
    sub_v3 = v_up[:, x_p3_start:size]
    v3_lum = (0.299 * sub_v3[..., 0] + 0.587 * sub_v3[..., 1] + 0.114 * sub_v3[..., 2]).astype(np.float32) / 255.0
    grain3, _ = f1.generate_tactile_wood_relief(size, sw3, "common_players_p0_basalt", radial=False)
    t3 = np.clip(0.55 * v3_lum + 0.45 * grain3, 0.0, 1.0)[..., None]
    c_basalt_lo = np.array([32, 35, 40], dtype=np.float32)   # #202328
    c_basalt_hi = np.array([74, 80, 89], dtype=np.float32)   # #4A5059
    rgb3 = np.round(c_basalt_lo * (1.0 - t3) + c_basalt_hi * t3).astype(np.uint8)
    strip3 = np.dstack([rgb3, np.zeros((size, sw3), dtype=np.uint8)])
    out[:, x_p3_start:size] = fas.sanitize_forbidden_hsv_rgba(strip3, faction="p5")

    # Fill 1px boundary columns (`x_p2_end..x_p1_start`, `x_p1_end..x_p3_start`) with dark `#181617`, `alpha = 0`
    for xb in range(x_p2_end, x_p1_start):
        out[:, xb] = [24, 22, 23, 0]
    for xb in range(x_p1_end, x_p3_start):
        out[:, xb] = [24, 22, 23, 0]

    return out


def synthesize_runes_emissive_rgba(v_runes_rgba: np.ndarray, size: int = 256) -> np.ndarray:
    """Transform `runes` (`0a58504112519e94e8ed73fb055b6941:1`) into `256x256 RGBA32` (`Illumin-Diffuse`):
    carved *Shou Sugi Ban* / basalt tablet (`#181617 / #202328`) with warm Eclipse Solar-Amber rune grooves.
    """
    v_up = np.array(
        Image.fromarray(v_runes_rgba, "RGBA").resize((size, size), Image.Resampling.BILINEAR),
        dtype=np.uint8,
    )
    rgb = v_up[..., :3].astype(np.float32) / 255.0
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]

    # Detect carved bright/colored rune strokes vs dark stone background
    local_bg = gaussian_filter(lum, sigma=5.0)
    hi_stroke = np.clip((lum - local_bg) * 3.8, 0.0, 1.0)
    abs_stroke = np.clip((lum - float(np.percentile(lum, 72))) / max(0.08, float(np.percentile(lum, 98) - np.percentile(lum, 72))), 0.0, 1.0)
    rune_score = np.maximum(hi_stroke, abs_stroke * 0.85)

    # Cap active `_Illum >= 128` rune coverage cleanly around `~22%` (`<= 48%` LOCK-04!)
    thresh = float(np.quantile(rune_score, 0.78))
    rune_bin = rune_score > max(0.12, thresh)
    rune_t = np.where(
        rune_bin,
        np.clip((rune_score - thresh) / max(1e-4, float(rune_score.max()) - thresh), 0.0, 1.0),
        0.0,
    )
    lip = gaussian_filter(rune_bin.astype(np.float32), sigma=0.75) * (~rune_bin).astype(np.float32)

    stone_base = remap_vanilla_to_carbon_wood(v_up, faction_tone="p1", seed_key="shrine_runes_tablet")
    vein_col = (
        P1_LIP * (0.55 * (1.0 - rune_t))[..., None]
        + P1_HALO * (0.45 + 0.55 * np.power(rune_t, 0.8))[..., None]
        + P1_CORE * (0.72 * np.power(rune_t, 2.0))[..., None]
    )
    rgb_out = np.where(
        rune_bin[..., None],
        np.clip(stone_base * 0.18 + vein_col * 0.90, 0.0, 1.0),
        np.clip(stone_base * (1.0 - 0.35 * lip[..., None]) + P1_LIP * (0.38 * lip[..., None]), 0.0, 1.0),
    )
    rgb_u8 = ecs.clamp_charcoal_warm_rgb(np.round(rgb_out * 255.0).astype(np.uint8))
    illum_u8 = np.where(
        rune_bin,
        np.round((0.58 + 0.36 * rune_t) * 255.0),
        np.round(np.clip(lip * 0.25, 0.0, 0.30) * 255.0),
    ).astype(np.uint8)
    return fas.sanitize_forbidden_hsv_rgba(np.dstack([rgb_u8, illum_u8]), faction="p1")


# =============================================================================
# 4. `villages` UIAtlas (`sa8:6`) & `atlas0` `BuildingPlace` (`sa9:31`) Refiners
# =============================================================================

def _extract_rect_xywh(rect_dict: dict[str, Any], tw: int, th: int, coords_mode: int) -> tuple[int, int, int, int]:
    r_x = float(rect_dict.get("x", rect_dict.get("m_XMin", 0.0)))
    r_y = float(rect_dict.get("y", rect_dict.get("m_YMin", 0.0)))
    r_w = float(rect_dict.get("width", rect_dict.get("m_Width", 0.0)))
    r_h = float(rect_dict.get("height", rect_dict.get("m_Height", 0.0)))
    if coords_mode == 1:
        x0 = round(r_x * tw)
        x1 = round((r_x + r_w) * tw)
        y0 = round((1.0 - (r_y + r_h)) * th)
        y1 = round((1.0 - r_y) * th)
        if x1 == x0 and r_w > 0.0:
            x0 = math.floor(r_x * tw)
            x1 = math.ceil((r_x + r_w) * tw)
        if y1 == y0 and r_h > 0.0:
            y0 = math.floor((1.0 - (r_y + r_h)) * th)
            y1 = math.ceil((1.0 - r_y) * th)
        rx, ry, rw, rh = x0, y0, x1 - x0, y1 - y0
    else:
        rx = round(r_x)
        ry = round(r_y)
        rw = round(r_w)
        rh = round(r_h)
    return rx, ry, rw, rh


def _load_uiatlas_and_tk2d_typetree_gen(apk_path: Path) -> TypeTreeGenerator:
    gen = TypeTreeGenerator("4.3.3f1")
    refs_dir = REPO_ROOT / "_build" / "refs"
    if refs_dir.is_dir() and any(refs_dir.glob("*.dll")):
        for dll in sorted(refs_dir.glob("*.dll")):
            if not dll.name.endswith("FwwEnhanced.dll"):
                gen.load_dll(dll.read_bytes())
    else:
        with zipfile.ZipFile(apk_path, "r") as za:
            names = sorted(za.namelist())
            names_set = set(names)
            for nm in names:
                if nm.startswith("assets/bin/Data/Managed/") and nm.endswith(".dll") and not nm.endswith("FwwEnhanced.dll"):
                    bak = nm + ".bak"
                    gen.load_dll(za.read(bak if bak in names_set else nm))
    return gen


def _sanitize_pma_village_patch_eclipse(patch_pma: np.ndarray) -> tuple[np.ndarray, int]:
    """Refine a PMA `RGBA32` village/shrine icon patch so any residual purple, cyan, blue, pink,
    or raw green pixel is cleanly pulled into the canonical Eclipse palette while strictly
    preserving PMA (`RGB <= A` where `A > 0`, and preserving `A == 0, RGB > 0` solar corona!).
    """
    out = patch_pma.copy()
    rgb = out[..., :3].astype(np.float32)
    a = out[..., 3].astype(np.float32)

    maxc = rgb.max(axis=-1)
    minc = rgb.min(axis=-1)
    diff = maxc - minc
    sat = np.where(maxc > 1.0, diff / np.maximum(maxc, 1.0), 0.0)

    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hue = np.zeros_like(maxc)
    m = diff > 1e-4
    rm = m & (maxc == r)
    gm = m & (maxc == g) & ~rm
    bm = m & ~rm & ~gm
    hue[rm] = ((g[rm] - b[rm]) / diff[rm]) % 6.0
    hue[gm] = ((b[gm] - r[gm]) / diff[gm]) + 2.0
    hue[bm] = ((r[bm] - g[bm]) / diff[bm]) + 4.0
    hdeg = hue * 60.0

    bad_purp = (hdeg >= 250.0) & (hdeg <= 330.0) & (sat > 0.14) & (maxc > 18.0)
    bad_cyan = (hdeg >= 165.0) & (hdeg <= 205.0) & (sat > 0.20) & (maxc > 20.0)
    bad_green = (g > r + 10.0) & (g > b + 10.0) & (maxc > 24.0)
    bad_blue = (b > r + 16.0) & (b > g + 8.0) & (maxc > 28.0)
    bad_pink = (r > 110.0) & (b > g + 14.0) & (sat > 0.18)
    bad = bad_purp | bad_cyan | bad_green | bad_blue | bad_pink

    refined_px = int(bad.sum())
    if refined_px > 0:
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        # Map cool/toxic hues to neutral wrought slate or warm charcoal-amber within PMA cap
        cap = np.where(a > 0.0, a, maxc)
        nr = np.minimum(cap, lum * 1.04)
        ng = np.minimum(cap, lum * 0.98)
        nb = np.minimum(cap, lum * 0.90)
        out[..., 0] = np.where(bad, np.round(nr), r).astype(np.uint8)
        out[..., 1] = np.where(bad, np.round(ng), g).astype(np.uint8)
        out[..., 2] = np.where(bad, np.round(nb), b).astype(np.uint8)

    # Enforce PMA ceiling (`RGB <= A` whenever `A > 0`) without disturbing `A == 0` corona glow pixels
    pos_a = out[..., 3] > 0
    for c_i in range(3):
        out[..., c_i] = np.where(pos_a, np.minimum(out[..., c_i], out[..., 3]), out[..., c_i])

    return out, refined_px


def render_basalt_rune_ground_slot_rgba(van_patch: np.ndarray, sprite_name: str) -> np.ndarray:
    """Render `atlas0` (`sa9:31`) `build1`, `build2`, or `towersLightSelect` as a recessed
    cold basalt-ash rune circle/slot (`#202328 / #4A5059` + crisp Eclipse rune notches, `0 px` green!),
    strictly preserving the original `tk2d` silhouette & smooth straight-alpha boundary.
    """
    h, w = van_patch.shape[:2]
    v_rgb = van_patch[..., :3].astype(np.float32) / 255.0
    v_a = van_patch[..., 3].astype(np.float32) / 255.0
    v_lum = 0.299 * v_rgb[..., 0] + 0.587 * v_rgb[..., 1] + 0.114 * v_rgb[..., 2]

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cy, cx = (h - 1) * 0.5, (w - 1) * 0.5
    ny = (yy - cy) / max(1.0, h * 0.5)
    nx = (xx - cx) / max(1.0, w * 0.5)
    rr = np.sqrt(nx * nx + ny * ny)
    theta = np.arctan2(ny, nx)

    hfield, _ = f1.generate_tactile_wood_relief(h, w, f"atlas0_basalt_{sprite_name}", radial=True)

    # Sharpen original ring/slot relief so carved bevels read clearly against dark battle terrain
    local_detail = np.clip((v_lum - gaussian_filter(v_lum, sigma=2.0)) * 2.4, -0.25, 0.35)
    dist_in = distance_transform_edt(v_a > 0.20).astype(np.float32)
    rim_bevel = np.exp(-np.square((dist_in - 2.2) / 1.4)) * (v_a > 0.08)

    # Subtle radial Eclipse rune notches (`16` cardinal/intercardinal ticks) + concentric carved ring groove
    n_ticks = 16 if sprite_name != "build2" else 12
    ang_mod = np.abs(np.sin(theta * (n_ticks * 0.5)))
    rune_ticks = np.power(np.clip(1.0 - ang_mod / 0.14, 0.0, 1.0), 1.8) * np.exp(-np.square((rr - 0.72) / 0.16))
    ring_etch = np.exp(-np.square((rr - 0.78) / 0.045)) + 0.65 * np.exp(-np.square((rr - 0.54) / 0.040))

    c_deep = np.array([24, 26, 30], dtype=np.float32) / 255.0      # recessed basalt groove
    c_basalt = np.array([32, 35, 40], dtype=np.float32) / 255.0    # #202328 cold basalt body
    c_slate = np.array([74, 80, 89], dtype=np.float32) / 255.0     # #4A5059 wrought slate
    c_notch = (
        np.array([138, 146, 158], dtype=np.float32) / 255.0
        if sprite_name == "towersLightSelect"
        else np.array([108, 115, 126], dtype=np.float32) / 255.0
    )

    relief_t = np.clip(0.42 * v_lum + 0.34 * hfield + 0.24 + local_detail * 0.55, 0.0, 1.0)
    etch_t = np.clip(0.55 * rim_bevel + 0.52 * rune_ticks + 0.38 * ring_etch * (v_a > 0.15), 0.0, 1.0)

    rgb_f = (
        c_deep * (1.0 - relief_t)[..., None]
        + c_basalt * (0.65 * relief_t * (1.0 - 0.5 * etch_t))[..., None]
        + c_slate * (0.55 * np.power(relief_t, 1.35) + 0.48 * etch_t)[..., None]
        + c_notch * (0.46 * np.power(etch_t, 1.55))[..., None]
    )
    rgb_f = np.clip(rgb_f, 0.0, 1.0)

    # Guarantee 0 green excess (`G <= max(R, B)` / cool basalt-slate `R <= G <= B` with narrow low saturation!)
    rgb_u8 = np.round(rgb_f * 255.0).astype(np.uint8)
    # Zero out RGB on completely transparent pixels (`A == 0`) since `tk2d` `atlas0` has `premultipliedAlpha = 0`
    trans = van_patch[..., 3] == 0
    rgb_u8[trans] = 0

    out = np.dstack([rgb_u8, van_patch[..., 3].copy()])
    return fas.sanitize_forbidden_hsv_rgba(out, faction="p5")


# =============================================================================
# 5. Protection Mask Builder for Faz 3 Shared Late-Campaign Atlases
# =============================================================================

def _align_mask_to_etc1_4x4_blocks(mask_bool: np.ndarray) -> np.ndarray:
    """Expand boolean mask to full `4x4` ETC1 block boundaries so re-encoding never perturbs
    protected Faz 3 Boss or WorkerTree 4x4 ETC1 blocks!
    """
    h, w = mask_bool.shape
    bh, bw = h // 4, w // 4
    blocks = mask_bool[: bh * 4, : bw * 4].reshape(bh, 4, bw, 4)
    block_any = blocks.any(axis=(1, 3))
    expanded = np.repeat(np.repeat(block_any, 4, axis=0), 4, axis=1)
    out = mask_bool.copy()
    out[: bh * 4, : bw * 4] = expanded
    return out


def _build_shared_atlas_protection_masks(vanilla: VanillaArchiveReader) -> dict[tuple[str, int], np.ndarray]:
    """Build `4x4`-block-aligned protection masks covering ALL Faz 3 `SHARED_ATLAS_BOSS_GROUPS`
    and `WorkerTree` UV islands on shared campaign atlases!
    """
    rm_multi_map = fas.build_rm_multi_map(vanilla.read_asset_bytes("APK", "mainData"))
    mesh_cache: dict[str, list[tuple[str, dict, np.ndarray]]] = {}
    prot_masks: dict[tuple[str, int], np.ndarray] = {}

    # 1. Shared-atlas Boss UV masks (`26_27`, `28_29`, `30_31`, `32`, plus `19_20`, `21`)
    for _gname, stex_file, stex_pid, entries in fas.SHARED_ATLAS_BOSS_GROUPS:
        union_m = np.zeros((1024, 1024), dtype=bool)
        for _blabel, _pref_key, m_rm_key, _c_pct in entries:
            b_meshes = fas.get_multi_vanilla_model_meshes(vanilla, m_rm_key, rm_multi_map=rm_multi_map, cache=mesh_cache)
            m_all_s, _, _ = rasterize_uv_masks(b_meshes, 1024, 1024)
            union_m |= binary_dilation(m_all_s, iterations=4)
        prot_masks[(stex_file, stex_pid)] = _align_mask_to_etc1_4x4_blocks(union_m)

    # 2. `WorkerTree` UV mask for `SandMainAtlas` (`sharedassets21.assets:12`)
    tree_rm_keys = [
        k for k in rm_multi_map
        if k.startswith("data/models/modelsanimations/nature/") and any(t in k for t in ("tree", "rowan", "britch", "fallenlog", "pen"))
    ] + ["data/models/modelsanimations/fillings/darktree", "data/models/map29/deserttrees1", "data/models/map30,31/palm"]
    all_tree_meshes = []
    for tk in tree_rm_keys:
        if tk in rm_multi_map:
            all_tree_meshes.extend(fas.get_multi_vanilla_model_meshes(vanilla, tk, rm_multi_map=rm_multi_map, cache=mesh_cache))
    for s_tree_fn in ("sharedassets9.assets", "sharedassets10.assets", "sharedassets11.assets"):
        env_st = UnityPy.load(vanilla.read_asset_bytes("OBB", s_tree_fn))
        sf_st = list(env_st.files.values())[0]
        for o_st in sf_st.objects.values():
            if o_st.type.name == "Mesh":
                mn = o_st.read_typetree()["m_Name"].lower()
                if any(w in mn for w in ("tree", "firtree", "rowan", "britch", "apple", "pen", "trunk", "krona")):
                    pm = parse_unity_mesh_obj(o_st)
                    if len(pm["verts"]) > 0:
                        all_tree_meshes.append((mn, pm, np.eye(4, dtype=np.float32)))

    m_tree_1024, _, _ = rasterize_uv_masks(all_tree_meshes, 1024, 1024)
    m_tree_4x4 = _align_mask_to_etc1_4x4_blocks(binary_dilation(m_tree_1024, iterations=3))
    prot_masks[("sharedassets21.assets", 12)] = m_tree_4x4

    # Also protect desert/palm `WorkerTree` UVs on `28_29_1024` & `30_31_1024` if used there
    desert_palm_meshes = []
    for tk in ("data/models/map29/deserttrees1", "data/models/map30,31/palm"):
        if tk in rm_multi_map:
            desert_palm_meshes.extend(fas.get_multi_vanilla_model_meshes(vanilla, tk, rm_multi_map=rm_multi_map, cache=mesh_cache))
    if desert_palm_meshes:
        m_dp, _, _ = rasterize_uv_masks(desert_palm_meshes, 1024, 1024)
        if np.any(m_dp):
            m_dp_4x4 = _align_mask_to_etc1_4x4_blocks(binary_dilation(m_dp, iterations=2))
            for key_dp in (("sharedassets36.assets", 10), ("sharedassets38.assets", 15)):
                if key_dp in prot_masks:
                    prot_masks[key_dp] = prot_masks[key_dp] | m_dp_4x4

    return prot_masks


# =============================================================================
# 6. Primary Wave-2 Integration Entrypoint (`apply_castles_towers_villages`)
# =============================================================================

def apply_castles_towers_villages(
    obb_data: Path,
    apk_data: Path,
    vanilla: VanillaArchiveReader | None = None,
) -> dict[str, Any]:
    """Apply all Faz 4 UZM-A Castle, 21-Tower (`LOCK-04`), `BuildingPlace`, Common Faction Material,
    Static `StumpRingsP0/P1/P2/P5` Village Growth Rings (`sa9:590..597`), 38-Village UIAtlas,
    and `ETC_RGB4` (`RGBA` byte-order) Scene Atlas transformations.

    Zero-Regression Guarantee:
      - Reads every target serialized container from `(obb_data / fn).read_bytes()` and `(apk_data / "mainData").read_bytes()`.
      - Allocates ONLY `PID 550..579` + `PID 590..597` in `sharedassets9.assets` (leaving `501..543`, `580..588`, and `598..603` untouched).
      - Preserves `sa9:26`, Faz 3 Boss UV islands on shared atlases, and non-target `atlas0` sprites.
    """
    obb_dir = _resolve_data_dir(obb_data)
    apk_dir = _resolve_data_dir(apk_data)
    if vanilla is None:
        vanilla = VanillaArchiveReader()

    etc1_reports: dict[str, dict[str, Any]] = {}
    rgba_hsv_reports: dict[str, dict[str, Any]] = {}

    # -------------------------------------------------------------------------
    # A. Load LIVE `mainData` (`ResourceManager`) & LIVE `sharedassets9.assets`
    # -------------------------------------------------------------------------
    env_md = UnityPy.load((apk_dir / "mainData").read_bytes())
    sf_md = list(env_md.files.values())[0]
    rm_obj = None
    for o_md in sf_md.objects.values():
        if o_md.type.name == "ResourceManager":
            rm_obj = o_md
            break
    assert rm_obj is not None, "ResourceManager not found in mainData!"

    fid_sa9_in_md = f1.ensure_external_file_id(sf_md, "sharedassets9.assets")
    fid_sa4_in_md = f1.ensure_external_file_id(sf_md, "sharedassets4.assets")
    fid_sa7_in_md = f1.ensure_external_file_id(sf_md, "sharedassets7.assets")
    fid_bi_in_md = f1.ensure_external_file_id(sf_md, ILLUMIN_DIFFUSE_GUID)

    env_sa9 = UnityPy.load((obb_dir / "sharedassets9.assets").read_bytes())
    sf_sa9 = list(env_sa9.files.values())[0]

    # Verify Faz 3 PIDs (`501..543`) & UZM-C PIDs (`580..588`, `598..603`) are untouched;
    # remove ONLY UZM-A owned `550..579` and `590..597` if re-running idempotently!
    faz3_pids_before = sorted(p for p in sf_sa9.objects.keys() if 501 <= p < 550)
    non_uzma_high_pids_before = sorted(
        p for p in sf_sa9.objects.keys()
        if p >= 500 and not ((550 <= p <= 579) or (590 <= p <= 597))
    )
    for old_pid in [p for p in list(sf_sa9.objects.keys()) if (550 <= p <= 579) or (590 <= p <= 597)]:
        del sf_sa9.objects[old_pid]

    mat_tmpl = [o for p, o in sf_sa9.objects.items() if p < 500 and o.type.name == "Material"][0]
    tex_tmpl = [o for p, o in sf_sa9.objects.items() if p < 500 and o.type.name == "Texture2D"][0]
    mat_tmpl_tt = mat_tmpl.read_typetree()
    tex_tmpl_tt = tex_tmpl.read_typetree()

    fid_sa4_in_sa9 = f1.ensure_external_file_id(sf_sa9, "sharedassets4.assets")
    fid_sa7_in_sa9 = f1.ensure_external_file_id(sf_sa9, "sharedassets7.assets")
    fid_bi_in_sa9 = f1.ensure_external_file_id(sf_sa9, ILLUMIN_DIFFUSE_GUID)

    new_rm_entries: dict[str, tuple[int, list[tuple[int, int]]]] = {}

    # -------------------------------------------------------------------------
    # B. 21 Turret Tier Materials (`PID 550..569`, `LOCK-04` Strict Monotonicity)
    #    + In-Place `PlayerTurrets1` (`07514f9d332085642bff7ffca7cdffdc:1` -> `ETC_RGB4`)
    # -------------------------------------------------------------------------
    v_turrets = vanilla.load_vanilla_texture_rgba("OBB", PLAYER_TURRETS1_GUID, PLAYER_TURRETS1_PID)
    assert v_turrets.shape[:2] == (512, 512), f"Expected 512x512 PlayerTurrets1, got {v_turrets.shape}"

    base_t_p1_u8 = ecs.clamp_charcoal_warm_rgb(
        np.round(remap_vanilla_to_carbon_wood(v_turrets, faction_tone="p1", seed_key="turrets_p1_base") * 255.0).astype(np.uint8)
    )
    base_t_p2_u8 = ecs.clamp_charcoal_warm_rgb(
        np.round(remap_vanilla_to_carbon_wood(v_turrets, faction_tone="p2", seed_key="turrets_p2_base") * 255.0).astype(np.uint8)
    )
    base_t_p1_f = base_t_p1_u8.astype(np.float32) / 255.0
    base_t_p2_f = base_t_p2_u8.astype(np.float32) / 255.0

    # Union `gate_1..4` mesh UV masks & synthesize sharp branching fissure fields per 256x256 gate quadrant
    turret_union_mask = np.zeros((512, 512), dtype=bool)
    turret_full_field = np.zeros((512, 512), dtype=np.float32)
    gate_quad_masks: dict[str, np.ndarray] = {}

    for glabel, gguid, (qx0, qx1, qy0, qy1), bstyle in TURRET_GATE_MODELS:
        sf_gate = list(UnityPy.load(vanilla.read_asset_bytes("OBB", gguid)).files.values())[0]
        g_meshes = collect_model_meshes(sf_gate)
        gm_all, gm_body, gm_weap = rasterize_uv_masks(g_meshes, 512, 512)

        sub_all = binary_dilation(gm_all[qy0:qy1, qx0:qx1], iterations=1)
        # Keep 1px border inside quadrant so neighboring gates never merge islands
        sub_all[0, :] = False
        sub_all[-1, :] = False
        sub_all[:, 0] = False
        sub_all[:, -1] = False

        sub_body = gm_body[qy0:qy1, qx0:qx1]
        sub_weap = gm_weap[qy0:qy1, qx0:qx1]
        sub_field = fas.synthesize_sharp_fissure_field(
            qy1 - qy0,
            qx1 - qx0,
            sub_all,
            sub_body,
            sub_weap,
            v_turrets[qy0:qy1, qx0:qx1],
            seed_key=f"turret_{glabel}",
            branch_style=bstyle,
        )
        turret_union_mask[qy0:qy1, qx0:qx1] = sub_all
        turret_full_field[qy0:qy1, qx0:qx1] = sub_field

        full_g_mask = np.zeros((512, 512), dtype=bool)
        full_g_mask[qy0:qy1, qx0:qx1] = sub_all
        gate_quad_masks[glabel] = full_g_mask

    assert int(turret_union_mask.sum()) > 100000, "Turret union UV mask unexpectedly sparse!"

    # Write in-place `PlayerTurrets1` (`07514f9d332085642bff7ffca7cdffdc:1`) as `512x512 ETC_RGB4` charred oak
    env_pt = UnityPy.load((obb_dir / PLAYER_TURRETS1_GUID).read_bytes())
    sf_pt = list(env_pt.files.values())[0]
    etc1_reports["PlayerTurrets1"] = write_etc1_tex2d_verified(
        sf_pt.objects[PLAYER_TURRETS1_PID], base_t_p1_u8, name="PlayerTurrets1", strict_b_le_g=True
    )
    (obb_dir / PLAYER_TURRETS1_GUID).write_bytes(sf_pt.save())

    turret_crack_pct: dict[str, dict[int, float]] = {"p1": {}, "p2": {}}
    turret_gate_crack_pct: dict[str, dict[str, list[float]]] = {"p1": collections.defaultdict(list), "p2": collections.defaultdict(list)}
    turret_island_stats: dict[str, dict[str, Any]] = {}

    for t_pid, m_pid, t_name, rm_key, fac, lv_idx, target_pct, is_etc1 in TURRET_TIER_SPECS:
        assert 550 <= t_pid <= 569 and m_pid == t_pid + 1
        t_obj = clone_object_in_sf(sf_sa9, tex_tmpl, t_pid, copy.deepcopy(tex_tmpl_tt))

        if is_etc1:
            rgb_base = base_t_p1_u8 if fac == "p1" else base_t_p2_u8
            etc1_reports[t_name] = write_etc1_tex2d_verified(t_obj, rgb_base, name=t_name, strict_b_le_g=True)
            turret_crack_pct[fac][lv_idx] = 0.0
            for glabel in gate_quad_masks:
                turret_gate_crack_pct[fac][glabel].append(0.0)

            mt = make_illumin_mat_tt(mat_tmpl_tt, t_name, 0, 113, 0, t_pid, include_illum=False)
            clone_object_in_sf(sf_sa9, mat_tmpl, m_pid, mt)
            new_rm_entries[rm_key] = (m_pid, [(fid_sa9_in_md, 113), (fid_sa9_in_md, t_pid)])
        else:
            base_f = base_t_p1_f if fac == "p1" else base_t_p2_f
            tier_rgba, meas_pct = fas.bake_sharp_calibrated_fissures(
                base_f, turret_full_field, turret_union_mask, target_pct, faction=fac
            )
            write_tex2d_typetree(t_obj, tier_rgba, TextureFormat.RGBA32, name=t_name)

            istats = fas.measure_per_island_crack_stats(tier_rgba, turret_union_mask, target_pct)
            assert istats["max_island_ratio"] <= 0.46, (
                f"LOCK-04 island overflow on {t_name}: max_island_ratio={istats['max_island_ratio']} > 0.46!"
            )
            assert istats["cap_violations"] == 0 and istats["solid_overflow_islands_ge_50pct"] == 0, (
                f"LOCK-04 island cap violation on {t_name}: {istats}"
            )
            assert istats["solid_9x9_block_pixels"] == 0, f"Solid 9x9 blob on {t_name}: {istats}"
            turret_island_stats[t_name] = istats
            turret_crack_pct[fac][lv_idx] = meas_pct

            for glabel, gmask in gate_quad_masks.items():
                gpct = round(100.0 * float(((tier_rgba[..., 3] >= 128) & gmask).sum()) / float(gmask.sum()), 2)
                turret_gate_crack_pct[fac][glabel].append(gpct)

            hsv_t = ecs.measure_forbidden_hsv_and_bg(tier_rgba)
            assert hsv_t["purple_magenta_ratio"] == 0.0 and hsv_t["cyan_neon_ratio"] == 0.0, (
                f"Forbidden HSV in {t_name}: {hsv_t}"
            )
            rgba_hsv_reports[t_name] = hsv_t

            mt = make_illumin_mat_tt(mat_tmpl_tt, t_name, fid_bi_in_sa9, ILLUMIN_DIFFUSE_PID, 0, t_pid, include_illum=True)
            clone_object_in_sf(sf_sa9, mat_tmpl, m_pid, mt)
            new_rm_entries[rm_key] = (m_pid, [(fid_bi_in_md, ILLUMIN_DIFFUSE_PID), (fid_sa9_in_md, t_pid)])

    # Assert strict `LOCK-04` monotonicity (`T0=0% < T1=3..6% < T2=16..24% < T2+=26..34% < T3=38..46% <= 48%`)
    for fac in ("p1", "p2"):
        p_l0 = turret_crack_pct[fac][0]
        p_l1 = turret_crack_pct[fac][1]
        p_l2 = turret_crack_pct[fac][2]
        p_l3 = turret_crack_pct[fac][3]
        p_l4 = turret_crack_pct[fac][4]
        assert p_l0 == 0.0, f"Turret {fac} L0 must be 0.0%, got {p_l0}"
        assert 3.0 <= p_l1 <= 6.0, f"Turret {fac} L1 {p_l1}% outside [3..6%]"
        assert 16.0 <= p_l2 <= 24.0, f"Turret {fac} L2 {p_l2}% outside [16..24%]"
        assert 26.0 <= p_l3 <= 34.0, f"Turret {fac} L3 {p_l3}% outside [26..34%]"
        assert 38.0 <= p_l4 <= 46.0 <= 48.0, f"Turret {fac} L4 {p_l4}% outside [38..46%] <= 48%!"
        assert p_l0 < p_l1 < p_l2 < p_l3 < p_l4 <= 48.0, f"Turret {fac} non-monotonic: {turret_crack_pct[fac]}"
        for glabel, glv_list in turret_gate_crack_pct[fac].items():
            assert len(glv_list) == 5 and glv_list[0] == 0.0
            assert glv_list[0] < glv_list[1] < glv_list[2] < glv_list[3] < glv_list[4] <= 46.0, (
                f"Per-gate monotonicity failed on {fac}:{glabel}: {glv_list}"
            )

    # -------------------------------------------------------------------------
    # C. Castle Hearths, Stump Rings, Gate Chain-Rune Seal & 10s Ash Vortex (`PID 570..579`)
    # -------------------------------------------------------------------------
    decal_arrays: dict[str, np.ndarray] = {
        "CastleHearthP1": synthesize_castle_hearth_rgba(256, faction="p1"),
        "CastleHearthP2": synthesize_castle_hearth_rgba(256, faction="p2"),
        "StumpRingsDecal": synthesize_stump_rings_decal_rgba(256),
        "GateChainSeal": synthesize_gate_chain_seal_rgba(256),
        "RebuildAshVortex": synthesize_rebuild_ash_vortex_rgba(128),
    }

    for t_pid, m_pid, d_name, rm_key, exp_sz, sh_mode in DECAL_VFX_SPECS:
        assert 570 <= t_pid <= 579 and m_pid == t_pid + 1
        d_arr = decal_arrays[d_name]
        assert d_arr.shape == (exp_sz, exp_sz, 4), f"Unexpected shape for {d_name}: {d_arr.shape}"
        # Outer 2px border must have alpha == 0 (zero hard-edge quad clipping)
        assert int(d_arr[:2, :, 3].max()) == 0 and int(d_arr[-2:, :, 3].max()) == 0
        assert int(d_arr[:, :2, 3].max()) == 0 and int(d_arr[:, -2:, 3].max()) == 0

        hsv_d = ecs.measure_forbidden_hsv_and_bg(d_arr)
        assert hsv_d["purple_magenta_ratio"] == 0.0 and hsv_d["cyan_neon_ratio"] == 0.0, (
            f"Forbidden HSV on decal {d_name}: {hsv_d}"
        )
        if d_name == "CastleHearthP2":
            assert hsv_d["b_gt_g_pixels"] == 0, f"CastleHearthP2 has B > G pixels ({hsv_d['b_gt_g_pixels']})!"
        elif d_name == "RebuildAshVortex":
            assert int(d_arr[..., :3].max()) <= 96, "RebuildAshVortex must have 0% bright emission!"
        rgba_hsv_reports[d_name] = hsv_d

        t_obj = clone_object_in_sf(sf_sa9, tex_tmpl, t_pid, copy.deepcopy(tex_tmpl_tt))
        write_tex2d_typetree(t_obj, d_arr, TextureFormat.RGBA32, name=d_name)

        if sh_mode == "particle_add":
            sh_fid_sa9, sh_pid_sa9 = fid_sa4_in_sa9, 17
            sh_fid_md, sh_pid_md = fid_sa4_in_md, 17
            tint = {"r": 0.95, "g": 0.94, "b": 0.92, "a": 0.95}
        else:
            sh_fid_sa9, sh_pid_sa9 = fid_sa7_in_sa9, 54
            sh_fid_md, sh_pid_md = fid_sa7_in_md, 54
            tint = {"r": 0.50, "g": 0.52, "b": 0.56, "a": 0.85}

        mt = make_illumin_mat_tt(mat_tmpl_tt, d_name, sh_fid_sa9, sh_pid_sa9, 0, t_pid, include_illum=False)
        mt["m_SavedProperties"]["m_Colors"] = [
            ({"name": "_Color"}, {"r": 1.0, "g": 1.0, "b": 1.0, "a": 1.0}),
            ({"name": "_TintColor"}, tint),
        ]
        clone_object_in_sf(sf_sa9, mat_tmpl, m_pid, mt)
        new_rm_entries[rm_key] = (m_pid, [(sh_fid_md, sh_pid_md), (fid_sa9_in_md, t_pid)])

    # -------------------------------------------------------------------------
    # C2. Static Pre-Baked Faction Village Stump Growth Rings (`PID 590..597` — BLOKER #1 Fix)
    # -------------------------------------------------------------------------
    stump_rings_summary: dict[str, dict[str, Any]] = {}
    for t_pid, m_pid, sr_name, rm_key, exp_sz, sh_mode, fac in STUMP_RINGS_FACTION_SPECS:
        assert 590 <= t_pid <= 597 and m_pid == t_pid + 1
        sr_arr = synthesize_stump_rings_faction_rgba(exp_sz, faction=fac)
        assert sr_arr.shape == (exp_sz, exp_sz, 4), f"Unexpected shape for {sr_name}: {sr_arr.shape}"
        # Outermost 2px border strictly `alpha == 0`
        assert int(sr_arr[:2, :, 3].max()) == 0 and int(sr_arr[-2:, :, 3].max()) == 0
        assert int(sr_arr[:, :2, 3].max()) == 0 and int(sr_arr[:, -2:, 3].max()) == 0

        hsv_sr = ecs.measure_forbidden_hsv_and_bg(sr_arr)
        assert hsv_sr["purple_magenta_ratio"] == 0.0 and hsv_sr["cyan_neon_ratio"] == 0.0, (
            f"Forbidden HSV on {sr_name}: {hsv_sr}"
        )

        act = sr_arr[..., 3] >= 32
        assert int(act.sum()) > 2000, f"Active concentric ring mask too sparse on {sr_name}!"
        act_rgb = sr_arr[act, :3].astype(np.float32)
        act_mean = act_rgb.mean(axis=0)
        all_mean = sr_arr[..., :3].astype(np.float32).mean(axis=(0, 1))

        if fac == "p0":
            assert int(sr_arr[..., :3].max()) <= 96, f"{sr_name} max RGB ({int(sr_arr[..., :3].max())}) > 96!"
        elif fac == "p1":
            assert hsv_sr["b_gt_g_pixels"] == 0, f"{sr_name} has B > G pixels ({hsv_sr['b_gt_g_pixels']})!"
            assert bool(np.all((act_rgb[:, 0] > act_rgb[:, 1]) & (act_rgb[:, 1] > act_rgb[:, 2]))), (
                f"{sr_name} active ring pixels must strictly satisfy R > G > B!"
            )
        elif fac == "p2":
            assert hsv_sr["b_gt_g_pixels"] == 0, f"{sr_name} has B > G pixels ({hsv_sr['b_gt_g_pixels']})!"
            assert bool(np.all((act_rgb[:, 0] > act_rgb[:, 1]) & (act_rgb[:, 1] >= act_rgb[:, 2]))), (
                f"{sr_name} active ring pixels must satisfy R >> G >= B!"
            )
            assert float(act_mean[0]) > 2.2 * float(act_mean[1]) and float(all_mean[0]) > 2.2 * float(all_mean[1]), (
                f"{sr_name} failed mean R > 2.2 * mean G: act_mean={act_mean.tolist()}, all_mean={all_mean.tolist()}"
            )
        elif fac == "p5":
            assert float(act_mean[2]) >= float(act_mean[1]) >= float(act_mean[0]) >= 120.0, (
                f"{sr_name} unexpected cold silver-ash active mean RGB: {act_mean.tolist()}"
            )

        rgba_hsv_reports[sr_name] = hsv_sr
        stump_rings_summary[sr_name] = {
            "tex_pid": t_pid,
            "mat_pid": m_pid,
            "rm_key": rm_key,
            "shader": "Mobile-Particle-Alpha (sa7:54)" if sh_mode == "particle_alpha" else "Mobile-Particle-Add (sa4:17)",
            "active_mean_rgb": [round(float(x), 2) for x in act_mean],
            "max_rgb": int(sr_arr[..., :3].max()),
            "b_gt_g_pixels": hsv_sr["b_gt_g_pixels"],
        }

        t_obj = clone_object_in_sf(sf_sa9, tex_tmpl, t_pid, copy.deepcopy(tex_tmpl_tt))
        write_tex2d_typetree(t_obj, sr_arr, TextureFormat.RGBA32, name=sr_name)
        t_chk_tt = t_obj.read_typetree()
        assert t_chk_tt["m_IsReadable"] is False and t_chk_tt["m_MipMap"] is False

        if sh_mode == "particle_add":
            sh_fid_sa9, sh_pid_sa9 = fid_sa4_in_sa9, 17
            sh_fid_md, sh_pid_md = fid_sa4_in_md, 17
            tint = {"r": 0.95, "g": 0.94, "b": 0.92, "a": 0.95}
        else:
            sh_fid_sa9, sh_pid_sa9 = fid_sa7_in_sa9, 54
            sh_fid_md, sh_pid_md = fid_sa7_in_md, 54
            tint = {"r": 0.50, "g": 0.52, "b": 0.56, "a": 0.85}

        mt = make_illumin_mat_tt(mat_tmpl_tt, sr_name, sh_fid_sa9, sh_pid_sa9, 0, t_pid, include_illum=False)
        mt["m_SavedProperties"]["m_Colors"] = [
            ({"name": "_Color"}, {"r": 1.0, "g": 1.0, "b": 1.0, "a": 1.0}),
            ({"name": "_TintColor"}, tint),
        ]
        clone_object_in_sf(sf_sa9, mat_tmpl, m_pid, mt)
        new_rm_entries[rm_key] = (m_pid, [(sh_fid_md, sh_pid_md), (fid_sa9_in_md, t_pid)])

    # -------------------------------------------------------------------------
    # D. Common Faction Materials (`Players` `sa9:27` `256x256 RGBA32` & `Common/Player1..5`)
    # -------------------------------------------------------------------------
    v_players = vanilla.load_vanilla_texture_rgba("OBB", "sharedassets9.assets", 27)
    players_256 = synthesize_common_players_sheet_rgba(v_players, size=256)
    hsv_pl = ecs.measure_forbidden_hsv_and_bg(players_256)
    assert hsv_pl["purple_magenta_ratio"] == 0.0 and hsv_pl["cyan_neon_ratio"] == 0.0, f"Forbidden HSV in Players: {hsv_pl}"
    assert int(players_256[:, 171:, 3].max()) == 0, "Players [0.665..1.0] (Player 0) must have alpha == 0 (%0 emission)!"
    rgba_hsv_reports["Players_sa9_27"] = hsv_pl
    write_tex2d_typetree(sf_sa9.objects[27], players_256, TextureFormat.RGBA32, name="Players")

    # Keep `Common/Player3` (`sa9:12` = Player 0 neutral) & `Common/Player5` (`sa9:13`) on `sa9:113` (`%0` emission!)
    for pid_cp, nm_cp in ((12, "Player3"), (13, "Player5")):
        mt_cp = sf_sa9.objects[pid_cp].read_typetree()
        mt_cp["m_Name"] = nm_cp
        mt_cp["m_Shader"] = {"m_FileID": 0, "m_PathID": 113}
        mt_cp["m_SavedProperties"]["m_TexEnvs"] = [
            (
                {"name": "_MainTex"},
                {
                    "m_Texture": {"m_FileID": 0, "m_PathID": 27},
                    "m_Scale": {"x": 1.0, "y": 1.0},
                    "m_Offset": {"x": 0.6650000214576721, "y": 0.0},
                },
            )
        ]
        mt_cp["m_SavedProperties"]["m_Colors"] = [
            ({"name": "_Color"}, {"r": 1.0, "g": 1.0, "b": 1.0, "a": 1.0})
        ]
        sf_sa9.objects[pid_cp].save_typetree(mt_cp)

    # Upgrade `Common/Player1` (`sharedassets24.assets:2`, off=0.33) & `Common/Player2` (`7c665bbbe55644e4abdd01d4a243f74a:1`, off=0.0)
    # to `Illumin-Diffuse`, strictly preserving `m_Offset` on BOTH `_MainTex` and `_Illum`!
    for fn_cm, pid_cm, nm_cm, u_off in (
        ("sharedassets24.assets", 2, "Player1", 0.33000001311302185),
        (COMMON_PLAYER2_MAT_GUID, 1, "Player2", 0.0),
    ):
        env_cm = UnityPy.load((obb_dir / fn_cm).read_bytes())
        sf_cm = list(env_cm.files.values())[0]
        fid_bi_cm = f1.ensure_external_file_id(sf_cm, ILLUMIN_DIFFUSE_GUID)
        fid_sa9_cm = f1.ensure_external_file_id(sf_cm, "sharedassets9.assets")
        mt_cm = sf_cm.objects[pid_cm].read_typetree()
        mt_cm["m_Name"] = nm_cm
        mt_cm["m_Shader"] = {"m_FileID": fid_bi_cm, "m_PathID": ILLUMIN_DIFFUSE_PID}
        mt_cm["m_ShaderKeywords"] = []
        tex_entry = {
            "m_Texture": {"m_FileID": fid_sa9_cm, "m_PathID": 27},
            "m_Scale": {"x": 1.0, "y": 1.0},
            "m_Offset": {"x": u_off, "y": 0.0},
        }
        mt_cm["m_SavedProperties"]["m_TexEnvs"] = [
            ({"name": "_MainTex"}, copy.deepcopy(tex_entry)),
            ({"name": "_Illum"}, copy.deepcopy(tex_entry)),
        ]
        mt_cm["m_SavedProperties"]["m_Colors"] = [
            ({"name": "_Color"}, {"r": 1.0, "g": 1.0, "b": 1.0, "a": 1.0})
        ]
        sf_cm.objects[pid_cm].save_typetree(mt_cm)
        (obb_dir / fn_cm).write_bytes(sf_cm.save())

    # -------------------------------------------------------------------------
    # E. `sa9:5` (`Green` `TrebuchetPlace`), `sa9:6` (`SmokePoison2`) + `sa9:23` (`skull`),
    #    and `sa9:18` (`Pack1MainAtlas`) + `sa9:19` (`Pack1Nature2Atlas`) + `sa9:31` (`atlas0`)
    # -------------------------------------------------------------------------
    # 1. `sa9:5` (`Green` `TrebuchetPlace`): `#202328`, `alpha = 0.18` (`0%` green!)
    mt_green = sf_sa9.objects[5].read_typetree()
    basalt_col = {"r": 32.0 / 255.0, "g": 35.0 / 255.0, "b": 40.0 / 255.0, "a": 0.18}
    mt_green["m_SavedProperties"]["m_Colors"] = [
        ({"name": "_Color"}, copy.deepcopy(basalt_col)),
        ({"name": "_SpecColor"}, {"r": 0.18, "g": 0.19, "b": 0.21, "a": 0.18}),
        ({"name": "_TintColor"}, copy.deepcopy(basalt_col)),
        ({"name": "_Emission"}, {"r": 0.0, "g": 0.0, "b": 0.0, "a": 0.0}),
    ]
    sf_sa9.objects[5].save_typetree(mt_green)

    # 2. `sa9:23` (`skull`) + `sa9:6` (`SmokePoison2` sawmill chimney): dark charcoal-ash smoke (`#242120 / #4A5059`)
    smoke_rgba = synthesize_dark_chimney_smoke_rgba(64)
    rgba_hsv_reports["skull_sa9_23"] = ecs.measure_forbidden_hsv_and_bg(smoke_rgba)
    write_tex2d_typetree(sf_sa9.objects[23], smoke_rgba, TextureFormat.RGBA32, name="skull")

    mt_smoke = sf_sa9.objects[6].read_typetree()
    mt_smoke["m_Shader"] = {"m_FileID": fid_sa7_in_sa9, "m_PathID": 54}  # `Mobile-Particle-Alpha`
    mt_smoke["m_SavedProperties"]["m_Colors"] = [
        ({"name": "_Color"}, {"r": 36.0 / 255.0, "g": 33.0 / 255.0, "b": 32.0 / 255.0, "a": 1.0}),
        ({"name": "_TintColor"}, {"r": 74.0 / 255.0, "g": 80.0 / 255.0, "b": 89.0 / 255.0, "a": 0.45}),
    ]
    sf_sa9.objects[6].save_typetree(mt_smoke)

    # 3. `sa9:18` (`Pack1MainAtlas`) & `sa9:19` (`Pack1Nature2Atlas`) -> `ETC_RGB4` (`RGBA` byte order)
    for t_lbl, _fn9, pid9 in DEDICATED_BUILDING_ETC1_ATLASES[:2]:
        v_at9 = vanilla.load_vanilla_texture_rgba("OBB", "sharedassets9.assets", pid9)
        rem_at9 = remap_building_atlas_to_shou_sugi_ban(v_at9, seed_key=t_lbl)
        etc1_reports[t_lbl] = write_etc1_tex2d_verified(sf_sa9.objects[pid9], rem_at9, name=t_lbl, strict_b_le_g=True)

    # 4. `sa9:31` (`atlas0` `512x512 RGBA32`, `sa9:120` `tk2dSpriteCollectionData`):
    #    Transform ONLY `build1`, `build2`, `towersLightSelect` into recessed cold basalt-ash rune circles!
    tt_gen = _load_uiatlas_and_tk2d_typetree_gen(REPO_ROOT / "FirstWoodWar_2.4_phone.apk")
    tk2d_nodes = tt_gen.get_nodes_up("Assembly-CSharp-firstpass", "tk2dSpriteCollectionData")
    tk2d_tt = sf_sa9.objects[120].read_typetree(tk2d_nodes)

    live_atlas0 = ecs.decode_unity_tex2d_rgba_topdown(sf_sa9.objects[31].read_typetree())
    van_atlas0 = vanilla.load_vanilla_texture_rgba("OBB", "sharedassets9.assets", 31)
    ah0, aw0 = live_atlas0.shape[:2]
    atlas0_out = live_atlas0.copy()
    atlas0_patched_rects: dict[str, list[int]] = {}

    for sdef in tk2d_tt["spriteDefinitions"]:
        sname = sdef.get("name", "")
        if sname not in ATLAS0_TARGET_SPRITES:
            continue
        uvs = sdef.get("uvs", [])
        if not uvs:
            continue
        us = [float(u["x"]) for u in uvs]
        vs = [float(u["y"]) for u in uvs]
        x0 = max(0, int(math.floor(min(us) * aw0)))
        x1 = min(aw0, int(math.ceil(max(us) * aw0)))
        y0 = max(0, int(math.floor((1.0 - max(vs)) * ah0)))
        y1 = min(ah0, int(math.ceil((1.0 - min(vs)) * ah0)))
        if x1 <= x0 or y1 <= y0:
            continue
        atlas0_out[y0:y1, x0:x1] = render_basalt_rune_ground_slot_rgba(van_atlas0[y0:y1, x0:x1], sname)
        # Verify 0 green pixels in transformed `build1` / `build2` / `towersLightSelect`
        sub_chk = atlas0_out[y0:y1, x0:x1]
        g_excess = int(((sub_chk[..., 3] > 20) & (sub_chk[..., 1].astype(np.int32) > sub_chk[..., 0].astype(np.int32) + 12) & (sub_chk[..., 1].astype(np.int32) > sub_chk[..., 2].astype(np.int32) + 8)).sum())
        assert g_excess == 0, f"Green pixels remained in atlas0:{sname} ({g_excess} px)!"
        atlas0_patched_rects[sname] = [x0, y0, x1 - x0, y1 - y0]

    assert set(atlas0_patched_rects.keys()) == ATLAS0_TARGET_SPRITES, (
        f"Missing atlas0 target sprites: {atlas0_patched_rects.keys()}"
    )
    # Verify non-target `whiteDot` at `(2..7, 36..41)` is 100% byte-identical to `live_atlas0`
    assert np.array_equal(atlas0_out[35:42, 2:8], live_atlas0[35:42, 2:8]), "Non-target atlas0 sprite whiteDot was modified!"

    write_tex2d_typetree(sf_sa9.objects[31], atlas0_out, TextureFormat.RGBA32, name="atlas0")

    # Verify PIDs in `sf_sa9` before saving:
    # Faz 3 (`501..543`) & UZM-C (`580..588`, `598..603`) 100% preserved, and ONLY `550..579` + `590..597` allocated!
    faz3_pids_after = sorted(p for p in sf_sa9.objects.keys() if 501 <= p < 550)
    non_uzma_high_pids_after = sorted(
        p for p in sf_sa9.objects.keys()
        if p >= 500 and not ((550 <= p <= 579) or (590 <= p <= 597))
    )
    uzma_pids_after = sorted(p for p in sf_sa9.objects.keys() if (550 <= p <= 579) or (590 <= p <= 597))
    expected_uzma_pids = list(range(550, 580)) + list(range(590, 598))
    assert faz3_pids_after == faz3_pids_before, f"Faz 3 PIDs altered! {faz3_pids_before} -> {faz3_pids_after}"
    assert non_uzma_high_pids_after == non_uzma_high_pids_before, (
        f"Non-UZM-A PIDs (e.g. UZM-C 580..588 / 598..603) altered! {non_uzma_high_pids_before} -> {non_uzma_high_pids_after}"
    )
    assert uzma_pids_after == expected_uzma_pids, f"UZM-A PIDs mismatch: {uzma_pids_after}"

    sa9_bytes = sf_sa9.save()
    (obb_dir / "sharedassets9.assets").write_bytes(sa9_bytes)
    atlas0_gate_check = pcs.verify_sa9_atlas0_eclipse(sa9_bytes)
    assert atlas0_gate_check["status"] == "PASS", f"atlas0 check failed: {atlas0_gate_check}"

    # Save `mainData` `ResourceManager` (`19` lowercase keys, sorted cleanly)
    assert len(new_rm_entries) == 19, f"Expected 19 RM entries, got {len(new_rm_entries)}"
    rm_tt = rm_obj.read_typetree()
    rm_tt["m_Container"] = [(k, v) for k, v in rm_tt["m_Container"] if k not in new_rm_entries]
    owned_mat_ptrs = {(fid_sa9_in_md, mpid) for mpid, _ in new_rm_entries.values()}
    rm_tt["m_DependentAssets"] = [
        d for d in rm_tt["m_DependentAssets"]
        if (d["m_Object"]["m_FileID"], d["m_Object"]["m_PathID"]) not in owned_mat_ptrs
    ]
    for rk, (mpid, deps) in sorted(new_rm_entries.items()):
        assert rk == rk.lower(), f"RM key must be lowercase: {rk}"
        obj_ptr = {"m_FileID": fid_sa9_in_md, "m_PathID": mpid}
        rm_tt["m_Container"].append((rk, obj_ptr))
        rm_tt["m_DependentAssets"].append({
            "m_Object": obj_ptr,
            "m_Dependencies": [{"m_FileID": df, "m_PathID": dp} for df, dp in deps],
        })
    rm_tt["m_Container"].sort(key=lambda item: item[0])
    rm_obj.save_typetree(rm_tt)
    (apk_dir / "mainData").write_bytes(sf_md.save())

    # -------------------------------------------------------------------------
    # F. Remaining Dedicated Building Atlases (`ETC_RGB4`), Shared Late-Campaign Atlases (`ETC_RGB4`
    #    with Faz 3 Boss + WorkerTree Protection), and `runes` (`RGBA32` + `Illumin-Diffuse`)
    # -------------------------------------------------------------------------
    for t_lbl, fn_b, pid_b in DEDICATED_BUILDING_ETC1_ATLASES[2:]:
        v_at = vanilla.load_vanilla_texture_rgba("OBB", fn_b, pid_b)
        rem_at = remap_building_atlas_to_shou_sugi_ban(v_at, seed_key=t_lbl)
        env_b = UnityPy.load((obb_dir / fn_b).read_bytes())
        sf_b = list(env_b.files.values())[0]
        etc1_reports[t_lbl] = write_etc1_tex2d_verified(sf_b.objects[pid_b], rem_at, name=t_lbl, strict_b_le_g=True)
        (obb_dir / fn_b).write_bytes(sf_b.save())

    prot_masks = _build_shared_atlas_protection_masks(vanilla)
    shared_protected_blocks_pct: dict[str, float] = {}

    for s_lbl, fn_s, pid_s in SHARED_LATE_CAMPAIGN_ETC1_ATLASES:
        # ZERO REGRESSION: Decode Faz 3 output directly from `(obb_dir / fn_s)` first!
        env_s = UnityPy.load((obb_dir / fn_s).read_bytes())
        sf_s = list(env_s.files.values())[0]
        live_s_rgba = ecs.decode_unity_tex2d_rgba_topdown(sf_s.objects[pid_s].read_typetree())
        live_s_rgb = live_s_rgba[..., :3]

        rem_s_rgb = remap_building_atlas_to_shou_sugi_ban(live_s_rgba, seed_key=f"shared_{s_lbl}")
        pmask = prot_masks.get((fn_s, pid_s))
        if pmask is not None and np.any(pmask):
            # Keep protected Faz 3 Boss & WorkerTree 4x4 blocks untouched!
            merged_s_rgb = np.where(pmask[..., None], live_s_rgb, rem_s_rgb)
            shared_protected_blocks_pct[s_lbl] = round(100.0 * float(pmask.mean()), 2)
        else:
            merged_s_rgb = rem_s_rgb
            shared_protected_blocks_pct[s_lbl] = 0.0

        # Use `strict_b_le_g=False` when preserving cool-neutral ash Boss UV islands (`B == G`), `True` otherwise
        has_prot = pmask is not None and bool(np.any(pmask))
        etc1_reports[s_lbl] = write_etc1_tex2d_verified(
            sf_s.objects[pid_s], merged_s_rgb, name=s_lbl, strict_b_le_g=not has_prot
        )
        (obb_dir / fn_s).write_bytes(sf_s.save())

    # `runes` (`0a58504112519e94e8ed73fb055b6941:1` `256x256 RGBA32` + Mat `ac102765b07fd4a3e83dd4d8f19bc9c1:1` `Illumin-Diffuse`)
    v_runes = vanilla.load_vanilla_texture_rgba("OBB", RUNES_TEX_GUID, 1)
    runes_rgba = synthesize_runes_emissive_rgba(v_runes, size=256)
    hsv_rn = ecs.measure_forbidden_hsv_and_bg(runes_rgba)
    assert hsv_rn["purple_magenta_ratio"] == 0.0 and hsv_rn["cyan_neon_ratio"] == 0.0
    rgba_hsv_reports["runes"] = hsv_rn

    env_rt = UnityPy.load((obb_dir / RUNES_TEX_GUID).read_bytes())
    sf_rt = list(env_rt.files.values())[0]
    write_tex2d_typetree(sf_rt.objects[1], runes_rgba, TextureFormat.RGBA32, name="runes")
    (obb_dir / RUNES_TEX_GUID).write_bytes(sf_rt.save())

    env_rmat = UnityPy.load((obb_dir / RUNES_MAT_GUID).read_bytes())
    sf_rmat = list(env_rmat.files.values())[0]
    fid_bi_rm = f1.ensure_external_file_id(sf_rmat, ILLUMIN_DIFFUSE_GUID)
    fid_tx_rm = f1.ensure_external_file_id(sf_rmat, RUNES_TEX_GUID)
    mt_rn = sf_rmat.objects[1].read_typetree()
    orig_scale = {"x": 1.0, "y": 1.0}
    orig_offset = {"x": 0.0, "y": -1.0}
    if mt_rn["m_SavedProperties"]["m_TexEnvs"]:
        orig_scale = copy.deepcopy(mt_rn["m_SavedProperties"]["m_TexEnvs"][0][1]["m_Scale"])
        orig_offset = copy.deepcopy(mt_rn["m_SavedProperties"]["m_TexEnvs"][0][1]["m_Offset"])
    mt_rn["m_Shader"] = {"m_FileID": fid_bi_rm, "m_PathID": ILLUMIN_DIFFUSE_PID}
    mt_rn["m_ShaderKeywords"] = []
    rn_tex_env = {
        "m_Texture": {"m_FileID": fid_tx_rm, "m_PathID": 1},
        "m_Scale": orig_scale,
        "m_Offset": orig_offset,
    }
    mt_rn["m_SavedProperties"]["m_TexEnvs"] = [
        ({"name": "_MainTex"}, copy.deepcopy(rn_tex_env)),
        ({"name": "_Illum"}, copy.deepcopy(rn_tex_env)),
    ]
    mt_rn["m_SavedProperties"]["m_Colors"] = [
        ({"name": "_Color"}, {"r": 1.0, "g": 1.0, "b": 1.0, "a": 1.0})
    ]
    sf_rmat.objects[1].save_typetree(mt_rn)
    (obb_dir / RUNES_MAT_GUID).write_bytes(sf_rmat.save())

    # -------------------------------------------------------------------------
    # G. `villages` UIAtlas (`sharedassets8.assets:6` `1024x1024 RGBA32`, `sa8:19` `UIAtlas`):
    #    Differentiate `shield_blue` (Solar Gold), `shield_red` (Crimson Magma), `shield_gray` (Cold Ash)
    #    & Audit/Refine all 38 `VI-*`/`NEW-*`/`2NEW-*` Village/Shrine Sprites (PMA & 0 px UV Drift!)
    # -------------------------------------------------------------------------
    ui_nodes = tt_gen.get_nodes_up("Assembly-CSharp-firstpass", "UIAtlas")
    env_sa8 = UnityPy.load((obb_dir / "sharedassets8.assets").read_bytes())
    sf_sa8 = list(env_sa8.files.values())[0]
    villages_atlas_tt = sf_sa8.objects[19].read_typetree(ui_nodes)
    villages_tex_tt = sf_sa8.objects[6].read_typetree()

    vw = int(villages_tex_tt["m_Width"])
    vh = int(villages_tex_tt["m_Height"])
    vcoords = int(villages_atlas_tt["mCoordinates"])
    villages_rgba = ecs.decode_unity_tex2d_rgba_topdown(villages_tex_tt)

    audited_38_villages: list[str] = []
    shields_updated: dict[str, list[float]] = {}
    villages_refined_pixels = 0

    for sp in villages_atlas_tt["sprites"]:
        sname = sp["name"]
        nl = sname.lower()
        rx, ry, rw, rh = _extract_rect_xywh(sp["outer"], vw, vh, vcoords)
        rx0, ry0 = max(0, rx), max(0, ry)
        rx1, ry1 = min(vw, rx + rw), min(vh, ry + rh)
        sw, sh = rx1 - rx0, ry1 - ry0
        if sw <= 0 or sh <= 0:
            continue

        if nl == "shield_blue":
            # Player 1 Solar White-Gold (`#FFFCE8 -> #FFD470`)
            sh_pma = f1.render_sculpted_shield_pma(sh, sw, faction="solar")
            sh_pma, _ = _sanitize_pma_village_patch_eclipse(sh_pma)
            villages_rgba[ry0:ry1, rx0:rx1] = sh_pma
            vis = sh_pma[..., 3] > 64
            shields_updated[sname] = [round(float(x), 1) for x in sh_pma[vis, :3].mean(axis=0)]
        elif nl == "shield_red":
            # Player 2 Crimson Magma (`#FF1A24 -> #9E0B14`)
            sh_pma = f1.render_sculpted_shield_pma(sh, sw, faction="magma")
            # Clamp `B <= G` on magma shield so 0% magenta!
            sh_pma[..., 2] = np.minimum(sh_pma[..., 2], sh_pma[..., 1])
            sh_pma = fas.sanitize_forbidden_hsv_rgba(sh_pma, faction="p2")
            villages_rgba[ry0:ry1, rx0:rx1] = sh_pma
            vis = sh_pma[..., 3] > 64
            shields_updated[sname] = [round(float(x), 1) for x in sh_pma[vis, :3].mean(axis=0)]
        elif nl in ("shield_gray", "shield_border"):
            # Player 0 Neutral Cold Ash (`#4A5059`, 0% warm emission)
            sh_pma = f1.render_sculpted_shield_pma(sh, sw, faction="locked")
            sh_pma = fas.sanitize_forbidden_hsv_rgba(sh_pma, faction="p5")
            villages_rgba[ry0:ry1, rx0:rx1] = sh_pma
            vis = sh_pma[..., 3] > 64
            shields_updated[sname] = [round(float(x), 1) for x in sh_pma[vis, :3].mean(axis=0)]
        else:
            patch = villages_rgba[ry0:ry1, rx0:rx1]
            clean_patch, n_ref = _sanitize_pma_village_patch_eclipse(patch)
            villages_rgba[ry0:ry1, rx0:rx1] = clean_patch
            villages_refined_pixels += n_ref
            if sname in VILLAGES_38_SPRITES:
                audited_38_villages.append(sname)

    assert len(audited_38_villages) == 38, (
        f"Expected 38 village/shrine sprites in sa8:19, found {len(audited_38_villages)}: {sorted(VILLAGES_38_SPRITES - set(audited_38_villages))}"
    )
    assert {"shield_blue", "shield_red", "shield_gray"}.issubset(shields_updated.keys())
    # Verify shield differentiation: `shield_blue` (Solar Gold: G > 100), `shield_red` (Crimson Magma: R >> G), `shield_gray` (Cold Ash: low R-B spread)
    assert shields_updated["shield_blue"][0] > shields_updated["shield_blue"][1] > shields_updated["shield_blue"][2]
    assert shields_updated["shield_red"][0] > shields_updated["shield_red"][1] * 2.0
    assert abs(shields_updated["shield_gray"][0] - shields_updated["shield_gray"][2]) < 20.0

    hsv_sa8 = ecs.measure_forbidden_hsv_and_bg(villages_rgba)
    assert hsv_sa8["purple_magenta_ratio"] == 0.0 and hsv_sa8["cyan_neon_ratio"] == 0.0, (
        f"Forbidden HSV in villages UIAtlas (sa8:6): {hsv_sa8}"
    )
    pma_glow_sa8 = int(((villages_rgba[..., 3] == 0) & (villages_rgba[..., :3].max(axis=-1) > 0)).sum())
    assert pma_glow_sa8 > 0, "PMA corona pixels lost in villages UIAtlas (sa8:6)!"
    rgba_hsv_reports["villages_sa8_6"] = {**hsv_sa8, "pma_zero_alpha_glow_pixels": pma_glow_sa8}

    # Write ONLY `sa8:6` (`Texture2D`), leaving `sa8:19` (`UIAtlas` UV/border/padding) & `sa8:4` (`units`) 100% untouched!
    write_tex2d_typetree(sf_sa8.objects[6], villages_rgba, TextureFormat.RGBA32, name="villages")
    (obb_dir / "sharedassets8.assets").write_bytes(sf_sa8.save())

    return {
        "specialist": "UZM-A",
        "module": "tools/pipeline/faz4_castles_towers_villages_specialist.py",
        "status": "PASS",
        "sa9_allocated_pids": [[550, 579], [590, 597]],
        "sa9_faz3_pids_preserved_count": len(faz3_pids_after),
        "sa9_non_uzma_high_pids_preserved": non_uzma_high_pids_after,
        "new_resource_manager_keys_count": len(new_rm_entries),
        "new_resource_manager_keys": sorted(new_rm_entries.keys()),
        "stump_rings_faction_summary": stump_rings_summary,
        "turret_lock04_crack_pct": turret_crack_pct,
        "turret_per_gate_crack_pct": {f: dict(d) for f, d in turret_gate_crack_pct.items()},
        "turret_max_island_ratio": {k: v["max_island_ratio"] for k, v in turret_island_stats.items()},
        "etc1_targets_verified_count": len(etc1_reports),
        "etc1_targets": etc1_reports,
        "shared_atlas_protected_blocks_pct": shared_protected_blocks_pct,
        "villages_38_sprites_audited": len(audited_38_villages),
        "villages_shields_mean_rgb": shields_updated,
        "villages_refined_pixels": villages_refined_pixels,
        "atlas0_patched_sprites": atlas0_patched_rects,
        "atlas0_preservation_gate": atlas0_gate_check["status"],
        "rgba_hsv_reports": rgba_hsv_reports,
    }


# =============================================================================
# 7. Isolated `/tmp/uzm_a_hotfix_*` Verification Harness (Zero `_build` Mutation!)
# =============================================================================

def verify_uzma_outputs(obb_data: Path, apk_data: Path) -> dict[str, Any]:
    """Independently back-decode ALL UZM-A `ETC_RGB4` (`19` textures) via `texture2ddecoder.decode_etc1`
    and `RGBA32` (`22` textures, including `StumpRingsP0/P1/P2/P5` `sa9:590..597`) from disk to prove
    `0.000000` purple/cyan/green, `R >= B` warmth, `LOCK-04` turret monotonicity, static village stump ring
    color/shader separation, `mainData` `ResourceManager` sorted 19-key integrity, and Faz 1–3 / UZM-C preservation.
    """
    obb_dir = _resolve_data_dir(obb_data)
    apk_dir = _resolve_data_dir(apk_data)

    # 1. Verify all 19 UZM-A `ETC_RGB4` textures via `texture2ddecoder.decode_etc1`
    etc1_targets = [
        ("PlayerTurrets1", PLAYER_TURRETS1_GUID, 1, True),
        ("TurretP1_L0", "sharedassets9.assets", 550, True),
        ("TurretP2_L0", "sharedassets9.assets", 552, True),
        *[(lbl, fn, pid, True) for lbl, fn, pid in DEDICATED_BUILDING_ETC1_ATLASES],
        *[(lbl, fn, pid, False) for lbl, fn, pid in SHARED_LATE_CAMPAIGN_ETC1_ATLASES],
    ]
    sf_cache: dict[str, Any] = {}

    def _get_sf(fn: str):
        if fn not in sf_cache:
            sf_cache[fn] = list(UnityPy.load((obb_dir / fn).read_bytes()).files.values())[0]
        return sf_cache[fn]

    decoded_etc1_summary: dict[str, dict[str, Any]] = {}
    for lbl, fn, pid, strict_warm in etc1_targets:
        sf = _get_sf(fn)
        tt = sf.objects[pid].read_typetree()
        assert int(tt["m_TextureFormat"]) == int(TextureFormat.ETC_RGB4), f"{lbl} not ETC_RGB4!"
        assert tt["m_IsReadable"] is False and tt["m_MipMap"] is False, f"{lbl} flags must lock m_IsReadable=False, m_MipMap=False!"
        w, h = int(tt["m_Width"]), int(tt["m_Height"])
        raw = bytes(tt["image data"])
        need = ((w + 3) // 4) * ((h + 3) // 4) * 8
        bgra_bu = np.frombuffer(texture2ddecoder.decode_etc1(raw[:need], w, h), dtype=np.uint8).reshape(h, w, 4)
        rgb_td = np.ascontiguousarray(bgra_bu[::-1, :, [2, 1, 0]])

        hsv = ecs.measure_forbidden_hsv_and_bg(rgb_td)
        green_px = int(((rgb_td[..., 1] > 165) & (rgb_td[..., 0] < 140) & (rgb_td[..., 2] < 60)).sum())
        mean_rgb = rgb_td.mean(axis=(0, 1))
        assert hsv["purple_magenta_ratio"] == 0.0, f"Verify FAIL purple on {lbl}: {hsv}"
        assert hsv["cyan_neon_ratio"] == 0.0, f"Verify FAIL cyan on {lbl}: {hsv}"
        assert green_px == 0, f"Verify FAIL green ({green_px} px) on {lbl}!"
        assert float(mean_rgb[0]) >= float(mean_rgb[2]), f"Verify FAIL R < B on {lbl}: {mean_rgb.tolist()}"
        if strict_warm:
            assert hsv["b_gt_g_pixels"] == 0, f"Verify FAIL B > G ({hsv['b_gt_g_pixels']} px) on warm {lbl}!"

        decoded_etc1_summary[lbl] = {
            "size": f"{w}x{h}",
            "mean_rgb": [round(float(x), 2) for x in mean_rgb],
            "purple": hsv["purple_magenta_ratio"],
            "cyan": hsv["cyan_neon_ratio"],
            "green_px": green_px,
            "b_gt_g_px": hsv["b_gt_g_pixels"],
        }

    # 2. Verify `sharedassets9.assets` Faz 3 preservation (`sa9:26`, `sa9:501..543`),
    #    `sa9:550..579` + `sa9:590..597` completeness, `m_IsReadable=False` & `m_MipMap=False`, and `sa9:31` `atlas0`
    sf9 = _get_sf("sharedassets9.assets")
    assert 26 in sf9.objects and int(sf9.objects[26].read_typetree()["m_TextureFormat"]) == int(TextureFormat.ETC_RGB4)
    assert all(p in sf9.objects for p in range(501, 544)), "Faz 3 sa9:501..543 objects missing!"
    assert all(p in sf9.objects for p in range(550, 580)), "UZM-A sa9:550..579 objects missing!"
    assert all(p in sf9.objects for p in range(590, 598)), "UZM-A sa9:590..597 objects missing!"

    for t_pid_all in [*range(550, 580, 2), *range(590, 598, 2)]:
        tt_tx = sf9.objects[t_pid_all].read_typetree()
        assert tt_tx["m_IsReadable"] is False, f"sa9:{t_pid_all} ({tt_tx['m_Name']}) m_IsReadable must be False!"
        assert tt_tx["m_MipMap"] is False, f"sa9:{t_pid_all} ({tt_tx['m_Name']}) m_MipMap must be False!"

    ext_sa9 = {i + 1: e.path.replace("archive:/", "").split("/")[-1] for i, e in enumerate(sf9.externals)}

    # 2b. Verify `StumpRingsP0/P1/P2/P5` (`sa9:590..597`) pixel/color separation, shaders & concentric geometry
    stump_rings_verified: dict[str, dict[str, Any]] = {}
    stump_active_means: dict[str, np.ndarray] = {}
    yy_s, xx_s = np.mgrid[0:256, 0:256].astype(np.float32)
    rr_s = np.sqrt((xx_s - 127.5) ** 2 + (yy_s - 127.5) ** 2) / 128.0

    for t_pid, m_pid, sr_name, rm_key, exp_sz, sh_mode, fac in STUMP_RINGS_FACTION_SPECS:
        tt_sr = sf9.objects[t_pid].read_typetree()
        mt_sr = sf9.objects[m_pid].read_typetree()
        assert tt_sr["m_Name"] == sr_name and mt_sr["m_Name"] == sr_name
        assert int(tt_sr["m_Width"]) == exp_sz and int(tt_sr["m_Height"]) == exp_sz
        assert int(tt_sr["m_TextureFormat"]) == int(TextureFormat.RGBA32)
        assert tt_sr["m_IsReadable"] is False and tt_sr["m_MipMap"] is False

        sh_ptr = mt_sr["m_Shader"]
        sh_ext = ext_sa9.get(int(sh_ptr["m_FileID"]), "")
        if sh_mode == "particle_alpha":
            assert sh_ext == "sharedassets7.assets" and int(sh_ptr["m_PathID"]) == 54, (
                f"{sr_name} material must bind sharedassets7.assets:54 (Mobile-Particle-Alpha), got {sh_ext}:{sh_ptr['m_PathID']}"
            )
        else:
            assert sh_ext == "sharedassets4.assets" and int(sh_ptr["m_PathID"]) == 17, (
                f"{sr_name} material must bind sharedassets4.assets:17 (Mobile-Particle-Add), got {sh_ext}:{sh_ptr['m_PathID']}"
            )

        tex_envs = dict((k["name"], v) for k, v in mt_sr["m_SavedProperties"]["m_TexEnvs"])
        assert "_MainTex" in tex_envs
        assert int(tex_envs["_MainTex"]["m_Texture"]["m_FileID"]) == 0
        assert int(tex_envs["_MainTex"]["m_Texture"]["m_PathID"]) == t_pid

        arr_sr = ecs.decode_unity_tex2d_rgba_topdown(tt_sr)
        # Outer 2px border must be strictly alpha == 0
        assert int(arr_sr[:2, :, 3].max()) == 0 and int(arr_sr[-2:, :, 3].max()) == 0
        assert int(arr_sr[:, :2, 3].max()) == 0 and int(arr_sr[:, -2:, 3].max()) == 0

        # Concentric ring check: mean alpha on the 5 ring radii `(0.17, 0.32, 0.48, 0.65, 0.82)`
        # must significantly exceed mean alpha in the inter-ring troughs `(0.08, 0.245, 0.40, 0.565, 0.735)`
        on_ring_mask = np.zeros((256, 256), dtype=bool)
        between_ring_mask = np.zeros((256, 256), dtype=bool)
        for rc in (0.17, 0.32, 0.48, 0.65, 0.82):
            on_ring_mask |= np.abs(rr_s - rc) <= 0.018
        for rt in (0.07, 0.245, 0.40, 0.565, 0.735):
            between_ring_mask |= np.abs(rr_s - rt) <= 0.018
        ring_a_mean = float(arr_sr[on_ring_mask, 3].mean())
        trough_a_mean = float(arr_sr[between_ring_mask, 3].mean())
        assert ring_a_mean > trough_a_mean * 2.5 and ring_a_mean > 90.0, (
            f"{sr_name} failed concentric growth-ring radial contrast check: ring={ring_a_mean:.1f}, trough={trough_a_mean:.1f}"
        )

        hsv_sr = ecs.measure_forbidden_hsv_and_bg(arr_sr)
        assert hsv_sr["purple_magenta_ratio"] == 0.0 and hsv_sr["cyan_neon_ratio"] == 0.0

        act_mask = arr_sr[..., 3] >= 32
        act_rgb = arr_sr[act_mask, :3].astype(np.float32)
        act_mean = act_rgb.mean(axis=0)
        all_mean = arr_sr[..., :3].astype(np.float32).mean(axis=(0, 1))
        stump_active_means[sr_name] = act_mean

        if fac == "p0":
            assert int(arr_sr[..., :3].max()) <= 96, f"{sr_name} max RGB > 96!"
        elif fac == "p1":
            assert hsv_sr["b_gt_g_pixels"] == 0, f"{sr_name} B > G != 0!"
            assert bool(np.all((act_rgb[:, 0] > act_rgb[:, 1]) & (act_rgb[:, 1] > act_rgb[:, 2]))), (
                f"{sr_name} active pixels failed R > G > B!"
            )
        elif fac == "p2":
            assert hsv_sr["b_gt_g_pixels"] == 0, f"{sr_name} B > G != 0!"
            assert bool(np.all((act_rgb[:, 0] > act_rgb[:, 1]) & (act_rgb[:, 1] >= act_rgb[:, 2]))), (
                f"{sr_name} active pixels failed R >> G >= B!"
            )
            assert float(act_mean[0]) > 2.2 * float(act_mean[1]) and float(all_mean[0]) > 2.2 * float(all_mean[1]), (
                f"{sr_name} failed mean R > 2.2 * mean G!"
            )
        elif fac == "p5":
            assert float(act_mean[2]) >= float(act_mean[1]) >= float(act_mean[0]) >= 120.0, (
                f"{sr_name} failed cold silver-ash mean RGB check: {act_mean.tolist()}"
            )

        stump_rings_verified[sr_name] = {
            "pids": [t_pid, m_pid],
            "rm_key": rm_key,
            "shader": f"{sh_ext}:{sh_ptr['m_PathID']}",
            "active_mean_rgb": [round(float(x), 2) for x in act_mean],
            "overall_mean_rgb": [round(float(x), 2) for x in all_mean],
            "max_rgb": int(arr_sr[..., :3].max()),
            "ring_vs_trough_alpha": [round(ring_a_mean, 1), round(trough_a_mean, 1)],
            "purple": hsv_sr["purple_magenta_ratio"],
            "cyan": hsv_sr["cyan_neon_ratio"],
            "b_gt_g_px": hsv_sr["b_gt_g_pixels"],
        }

    # Pairwise 4-way faction RGB separation assertion (`P0`, `P1`, `P2`, `P5`)
    sr_names = list(stump_active_means.keys())
    min_pairwise_l2 = min(
        float(np.linalg.norm(stump_active_means[sr_names[i]] - stump_active_means[sr_names[j]]))
        for i in range(len(sr_names))
        for j in range(i + 1, len(sr_names))
    )
    assert min_pairwise_l2 >= 60.0, f"StumpRingsP0/P1/P2/P5 insufficient RGB separation: min_l2={min_pairwise_l2:.2f}"

    atlas0_rep = pcs.verify_sa9_atlas0_eclipse(sf9)
    assert atlas0_rep["status"] == "PASS"

    # 3. Verify `mainData` `ResourceManager` contains all 19 lowercase UZM-A keys in sorted order AND preserves Faz 3 keys
    sf_md = list(UnityPy.load((apk_dir / "mainData").read_bytes()).files.values())[0]
    ext_md = {i + 1: e.path.replace("archive:/", "").split("/")[-1] for i, e in enumerate(sf_md.externals)}
    rm_dict: dict[str, tuple[str, int]] = {}
    rm_dep_pids_sa9: set[int] = set()
    for o in sf_md.objects.values():
        if o.type.name == "ResourceManager":
            rm_tt_v = o.read_typetree()
            containers = rm_tt_v["m_Container"]
            keys_list = [k for k, _ in containers]
            assert keys_list == sorted(keys_list), "ResourceManager m_Container is not sorted!"
            for k, ptr in containers:
                fn = "mainData" if ptr["m_FileID"] == 0 else ext_md[ptr["m_FileID"]]
                rm_dict[k] = (fn, int(ptr["m_PathID"]))
            for dep_entry in rm_tt_v["m_DependentAssets"]:
                optr = dep_entry["m_Object"]
                ofn = "mainData" if optr["m_FileID"] == 0 else ext_md[optr["m_FileID"]]
                if ofn == "sharedassets9.assets":
                    rm_dep_pids_sa9.add(int(optr["m_PathID"]))

    expected_19_specs = [
        *[(s[3], s[1]) for s in TURRET_TIER_SPECS],
        *[(s[3], s[1]) for s in DECAL_VFX_SPECS],
        *[(s[3], s[1]) for s in STUMP_RINGS_FACTION_SPECS],
    ]
    assert len(expected_19_specs) == 19
    for rk, exp_mpid in expected_19_specs:
        assert rk in rm_dict and rm_dict[rk] == ("sharedassets9.assets", exp_mpid), (
            f"Missing or mismatched RM key {rk}: got {rm_dict.get(rk)}, expected ('sharedassets9.assets', {exp_mpid})"
        )
        assert exp_mpid in rm_dep_pids_sa9, f"Missing m_DependentAssets entry for {rk} (sa9:{exp_mpid})!"
    assert "materials/units/player1_r0" in rm_dict and "materials/units/ambushrunesilver" in rm_dict, (
        "Faz 3 RM keys missing from mainData!"
    )

    return {
        "verified_etc1_count": len(decoded_etc1_summary),
        "etc1_all_zero_purple_cyan_green": True,
        "etc1_all_r_ge_b_warm": True,
        "sa9_faz3_501_543_preserved": True,
        "sa9_uzma_allocated_pids": [[550, 579], [590, 597]],
        "sa9_uzma_550_579_and_590_597_verified": True,
        "stump_rings_p0_p1_p2_p5_min_l2_separation": round(min_pairwise_l2, 2),
        "stump_rings_p0_p1_p2_p5_verified": stump_rings_verified,
        "rm_19_lowercase_keys_sorted_and_verified": True,
        "atlas0_eclipse_status": atlas0_rep["status"],
        "decoded_etc1_summary": decoded_etc1_summary,
    }


def run_isolated_tmp_test(tmp_root: Path = Path("/tmp/uzm_a_hotfix_test"), cleanup: bool = True) -> dict[str, Any]:
    """Copy ONLY the touched containers from `_build/obb_merged` & `_build/apk_data` into `/tmp/uzm_a_hotfix_test/`,
    execute `apply_castles_towers_villages` + `verify_uzma_outputs`, and clean up `/tmp/uzm_a_hotfix_test/`!
    """
    src_obb_dir = REPO_ROOT / "_build" / "obb_merged" / "assets" / "bin" / "Data"
    src_apk_dir = REPO_ROOT / "_build" / "apk_data" / "assets" / "bin" / "Data"

    if tmp_root.exists():
        shutil.rmtree(tmp_root)
    tmp_obb = tmp_root / "obb_merged" / "assets" / "bin" / "Data"
    tmp_apk = tmp_root / "apk_data" / "assets" / "bin" / "Data"
    tmp_obb.mkdir(parents=True, exist_ok=True)
    tmp_apk.mkdir(parents=True, exist_ok=True)

    needed_obb_files = {
        "sharedassets4.assets",
        "sharedassets7.assets",
        "sharedassets8.assets",
        "sharedassets9.assets",
        "sharedassets24.assets",
        PLAYER_TURRETS1_GUID,
        COMMON_PLAYER2_MAT_GUID,
        RUNES_TEX_GUID,
        RUNES_MAT_GUID,
        *(fn for _, fn, _ in DEDICATED_BUILDING_ETC1_ATLASES),
        *(fn for _, fn, _ in SHARED_LATE_CAMPAIGN_ETC1_ATLASES),
    }

    try:
        for fn in sorted(needed_obb_files):
            shutil.copy2(src_obb_dir / fn, tmp_obb / fn)
        shutil.copy2(src_apk_dir / "mainData", tmp_apk / "mainData")

        vanilla = VanillaArchiveReader()
        apply_rep = apply_castles_towers_villages(tmp_obb, tmp_apk, vanilla)
        verify_rep = verify_uzma_outputs(tmp_obb, tmp_apk)

        # Idempotency check: re-running a second time on `/tmp/uzm_a_hotfix_test/` must also pass cleanly!
        apply_rep_2 = apply_castles_towers_villages(tmp_obb, tmp_apk, vanilla)
        verify_rep_2 = verify_uzma_outputs(tmp_obb, tmp_apk)
        assert apply_rep_2["turret_lock04_crack_pct"] == apply_rep["turret_lock04_crack_pct"]
        assert apply_rep_2["stump_rings_faction_summary"] == apply_rep["stump_rings_faction_summary"]
        assert verify_rep_2["rm_19_lowercase_keys_sorted_and_verified"] is True
    finally:
        if cleanup and tmp_root.exists():
            shutil.rmtree(tmp_root)

    return {
        "apply": apply_rep,
        "verify": verify_rep,
        "tmp_cleaned": not tmp_root.exists(),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Faz 4 UZM-A Castles, 21 Towers, BuildingPlace & 38 Villages Specialist")
    ap.add_argument("--self-test", action="store_true", help="Run full isolated verification in /tmp/uzm_a_hotfix_test/ and clean up")
    ap.add_argument("--keep-tmp", action="store_true", help="Keep /tmp/uzm_a_hotfix_test/ after --self-test")
    ap.add_argument("--obb-data", type=Path, default=None, help="Target OBB Data directory (Wave 2 LİDER-0 only)")
    ap.add_argument("--apk-data", type=Path, default=None, help="Target APK Data directory (Wave 2 LİDER-0 only)")
    args = ap.parse_args(argv)

    if args.obb_data is not None and args.apk_data is not None:
        res = apply_castles_towers_villages(args.obb_data, args.apk_data, VanillaArchiveReader())
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    report = run_isolated_tmp_test(cleanup=not args.keep_tmp)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
