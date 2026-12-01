#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — Faz 5 Dalga 1 UZM-C Specialist Module:
Exotic Battle Biomes (`Map 26–35`), `120` Custom Scene Models + `sa43:21` `metaballstone` UV Engine,
`Map 34` Moon-Steel Zero-Neon `ETC_RGB4` Solver, `Map 35` Final Arena & DoubleLDR `Lightmap*` Engineer.

Strict Wave-1 Isolation & Zero-Collision Contract:
  - Single owned code file: `tools/pipeline/faz5_exotic_biomes_specialist.py`.
  - Owned OBB containers ONLY:
      * `sharedassets34.assets` .. `sharedassets43.assets` (10 scene containers)
      * `edd843ca667ba554d848c9f09586fe1c` (`Atlas26`, `512x512 ETC_RGB4`)
  - NEVER writes to `sharedassets7..33.assets` or `mainData` (reads `mainData` & model meshes read-only).
  - Preserves Faz 3 Boss UV islands (`faz4_castles_towers_villages_specialist._build_shared_atlas_protection_masks`)
    at 100% bit-exact `4x4` `ETC_RGB4` (`8-byte`) block granularity from live `(obb_dir / fn)` containers.
  - Leaves all `20` terrain splat control masks (`map_level26..35` & `map_level26_1..35_1`), `sa38:21` `smallWavesMap`,
    scene triggers (`LastMapTrigger`, `linkPathPoints`), and `sa43:21` `MetaballStone` mesh geometry 100% untouched.
"""
from __future__ import annotations

import argparse
import functools
import hashlib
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
import UnityPy
from UnityPy.enums import TextureFormat

REPO_ROOT: Final[Path] = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.pipeline import etc1_codec_specialist as ecs
from tools.pipeline import faz1_ui_font_builder as f1
from tools.pipeline import fissure_art_specialist as fas
from tools.pipeline import faz4_castles_towers_villages_specialist as uzma
from tools.pipeline import obb_pipeline as obbp
from tools.pipeline import verify_gates as vg
from tools.pipeline.faz2_hud_windows_builder import VanillaArchiveReader
from tools.pipeline.faz3_units_bosses_builder import (
    parse_unity_mesh_obj,
    rasterize_uv_masks,
    write_tex2d_typetree,
)

# =============================================================================
# 1. Ownership Locks, Splat Control Masks & Canonical Asset Tables
# =============================================================================

ATLAS26_GUID: Final[str] = "edd843ca667ba554d848c9f09586fe1c"
ATLAS26_PID: Final[int] = 1

OWNED_CONTAINERS: Final[frozenset[str]] = frozenset(
    {f"sharedassets{i}.assets" for i in range(34, 44)} | {ATLAS26_GUID}
)

EXOTIC_MODEL_PREFIXES: Final[tuple[str, ...]] = (
    "data/models/map26/",
    "data/models/map27/",
    "data/models/map28/",
    "data/models/map29/",
    "data/models/map30,31/",
    "data/models/map32/",
    "data/models/map33/",
    "data/models/map34/",
    "data/models/map35/",
)
METABALLSTONE_RM_KEY: Final[str] = "data/models/modelsanimations/units/metaballstone"

# 20 Terrain Splat Weight Masks (`_Control` / `_Control2`) — MUST remain 100% MD5-identical to vanilla!
SPLAT_CONTROL_MASKS: Final[tuple[tuple[str, int, str], ...]] = (
    ("sharedassets34.assets", 8, "map_level26"),
    ("sharedassets34.assets", 12, "map_level26_1"),
    ("sharedassets35.assets", 7, "map_level27"),
    ("sharedassets35.assets", 6, "map_level27_1"),
    ("sharedassets36.assets", 8, "map_level28"),
    ("sharedassets36.assets", 9, "map_level28_1"),
    ("sharedassets37.assets", 6, "map_level29"),
    ("sharedassets37.assets", 4, "map_level29_1"),
    ("sharedassets38.assets", 14, "map_level30"),
    ("sharedassets38.assets", 19, "map_level30_1"),
    ("sharedassets39.assets", 8, "map_level31"),
    ("sharedassets39.assets", 6, "map_level31_1"),
    ("sharedassets40.assets", 5, "map_level32"),
    ("sharedassets40.assets", 6, "map_level32_1"),
    ("sharedassets41.assets", 4, "map_level33"),
    ("sharedassets41.assets", 6, "map_level33_1"),
    ("sharedassets42.assets", 7, "map_level34"),
    ("sharedassets42.assets", 8, "map_level34_1"),
    ("sharedassets43.assets", 8, "map_level35"),
    ("sharedassets43.assets", 7, "map_level35_1"),
)

# Normal map & mesh geometry that MUST remain 100% byte-identical to vanilla
UNTOUCHED_EXTRA_OBJECTS: Final[tuple[tuple[str, int, str], ...]] = (
    ("sharedassets38.assets", 21, "smallWavesMap"),
    ("sharedassets43.assets", 21, "MetaballStone_Mesh"),
)

# All Lightmap* Texture2Ds in `sharedassets34..43.assets` (128x128 -> ETC_RGB4 8,192 B)
EXOTIC_LIGHTMAPS: Final[tuple[tuple[int, str, int, str], ...]] = (
    (26, "sharedassets34.assets", 10, "LightmapFar-0"),
    (27, "sharedassets35.assets", 5, "LightmapFar-0"),
    (28, "sharedassets36.assets", 7, "LightmapFar-0"),
    (29, "sharedassets37.assets", 5, "LightmapFar-0"),
    (30, "sharedassets38.assets", 12, "LightmapFar-0"),
    (31, "sharedassets39.assets", 5, "LightmapFar-0"),
    (32, "sharedassets40.assets", 8, "LightmapFar-0"),
    (33, "sharedassets41.assets", 5, "LightmapFar-0"),
    (34, "sharedassets42.assets", 5, "LightmapFar-0"),
    (35, "sharedassets43.assets", 5, "LightmapBarel"),
    (35, "sharedassets43.assets", 9, "LightmapFar-1"),
)


def _resolve_data_dir(base_or_data: Path) -> Path:
    p = Path(base_or_data)
    nested = p / "assets" / "bin" / "Data"
    return nested if nested.is_dir() else p


def _assert_owned_container(fn: str) -> None:
    if fn not in OWNED_CONTAINERS:
        raise PermissionError(f"UZM-C Isolation Lock Violation: attempted write to unowned container {fn!r}!")


def _hex_rgb(hex_code: str) -> np.ndarray:
    s = hex_code.lstrip("#")
    return np.array([int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)], dtype=np.float32)


def _lerp_rgb(c0: np.ndarray, c1: np.ndarray, t: np.ndarray) -> np.ndarray:
    tc = np.clip(t, 0.0, 1.0)[..., None]
    return c0 * (1.0 - tc) + c1 * tc


def _lerp3_rgb(c0: np.ndarray, c1: np.ndarray, c2: np.ndarray, t: np.ndarray) -> np.ndarray:
    tc = np.clip(t, 0.0, 1.0)
    low = _lerp_rgb(c0, c1, np.clip(tc * 2.0, 0.0, 1.0))
    high = _lerp_rgb(c1, c2, np.clip((tc - 0.5) * 2.0, 0.0, 1.0))
    return np.where((tc < 0.5)[..., None], low, high)


def _align_mask_4x4(mask_bool: np.ndarray, mode: str = "any") -> np.ndarray:
    """Align boolean mask to `4x4` ETC1 block boundaries (`any` expands, `all` shrinks)."""
    h, w = mask_bool.shape[:2]
    bh, bw = h // 4, w // 4
    reshaped = mask_bool[: bh * 4, : bw * 4].reshape(bh, 4, bw, 4)
    blk = reshaped.all(axis=(1, 3)) if mode == "all" else reshaped.any(axis=(1, 3))
    out = np.zeros_like(mask_bool, dtype=bool)
    out[: bh * 4, : bw * 4] = np.repeat(np.repeat(blk, 4, axis=0), 4, axis=1)
    return out


def _compute_hsv_arrays(rgb_u8: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Compute `(hue_deg [0..360), sat [0..1], val [0..1])` matching `verify_gates.scan_rgba_array_hsv`."""
    rgb = rgb_u8[..., :3].astype(np.float32) / 255.0
    maxc = rgb.max(axis=-1)
    minc = rgb.min(axis=-1)
    diff = maxc - minc
    sat = np.where(maxc > 1e-5, diff / np.maximum(maxc, 1e-5), 0.0)
    hue = np.zeros_like(maxc)
    m = diff > 1e-5
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    rm = m & (maxc == r)
    gm = m & (maxc == g) & ~rm
    bm = m & ~rm & ~gm
    hue[rm] = ((g[rm] - b[rm]) / diff[rm]) % 6.0
    hue[gm] = ((b[gm] - r[gm]) / diff[gm]) + 2.0
    hue[bm] = ((r[bm] - g[bm]) / diff[bm]) + 4.0
    return hue * 60.0, sat, maxc


def _wcag_contrast_vs_solar_ivory(rgb_u8: np.ndarray) -> float:
    """Compute minimum WCAG contrast of `rgb_u8` against `#FFFCE8` (`255, 252, 232`) `PathSwitcher` arrow."""
    def _srgb_to_lin(c: np.ndarray) -> np.ndarray:
        x = c.astype(np.float32) / 255.0
        return np.where(x <= 0.04045, x / 12.92, np.power((x + 0.055) / 1.055, 2.4))

    lin = _srgb_to_lin(rgb_u8[..., :3])
    lum_bg = 0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]
    arrow_lin = _srgb_to_lin(np.array([255.0, 252.0, 232.0], dtype=np.float32))
    lum_fg = float(0.2126 * arrow_lin[0] + 0.7152 * arrow_lin[1] + 0.0722 * arrow_lin[2])
    max_bg = float(lum_bg.max())
    return (lum_fg + 0.05) / (max_bg + 0.05)


# =============================================================================
# 2. `120` Exotic Scene Models + `sa43:21` `metaballstone` UV Extraction Engine
# =============================================================================

def _rasterize_full_uv_mask(meshes: list[tuple[str, dict, np.ndarray]], tex_h: int, tex_w: int) -> np.ndarray:
    """Fallback UV rasterizer including wide `[0..1]` faces (for standalone `256x256`/`512x512` props)."""
    img = Image.new("L", (tex_w, tex_h), 0)
    draw = ImageDraw.Draw(img)
    for _mname, pm, _ in meshes:
        uvs = pm["uvs"]
        if len(uvs) == 0:
            continue
        for (_v0, t0, _n0), (_v1, t1, _n1), (_v2, t2, _n2) in pm["faces"]:
            if t0 >= len(uvs) or t1 >= len(uvs) or t2 >= len(uvs):
                continue
            u0, v0 = float(np.clip(uvs[t0, 0], 0.0, 1.0)), float(np.clip(uvs[t0, 1], 0.0, 1.0))
            u1, v1 = float(np.clip(uvs[t1, 0], 0.0, 1.0)), float(np.clip(uvs[t1, 1], 0.0, 1.0))
            u2, v2 = float(np.clip(uvs[t2, 0], 0.0, 1.0)), float(np.clip(uvs[t2, 1], 0.0, 1.0))
            pts = [
                (u0 * (tex_w - 1), (1.0 - v0) * (tex_h - 1)),
                (u1 * (tex_w - 1), (1.0 - v1) * (tex_h - 1)),
                (u2 * (tex_w - 1), (1.0 - v2) * (tex_h - 1)),
            ]
            draw.polygon(pts, fill=255, outline=255)
    return np.array(img, dtype=np.uint8) > 0


def extract_exotic_model_uv_database(
    obb_dir: Path,
    apk_dir: Path,
    vanilla: VanillaArchiveReader,
) -> dict[str, Any]:
    """Extract all `120` `data/models/map26..35/*` models + `metaballstone` (`sa43:21`) from live
    `apk_dir / "mainData"` `ResourceManager` using `parse_unity_mesh_obj` & `rasterize_uv_masks`.
    """
    md_bytes = (apk_dir / "mainData").read_bytes()
    rm_multi = fas.build_rm_multi_map(md_bytes)

    exotic_120_keys = sorted(k for k in rm_multi if k.startswith(EXOTIC_MODEL_PREFIXES))
    assert len(exotic_120_keys) == 120, (
        f"Expected exactly 120 exotic model keys in mainData ResourceManager, found {len(exotic_120_keys)}!"
    )
    assert METABALLSTONE_RM_KEY in rm_multi, f"Missing {METABALLSTONE_RM_KEY} in ResourceManager!"

    mesh_cache: dict[str, list[tuple[str, dict, np.ndarray]]] = {}
    uv_1024: dict[str, np.ndarray] = {}
    uv_512: dict[str, np.ndarray] = {}
    model_mesh_counts: dict[str, int] = {}

    all_keys = exotic_120_keys + [METABALLSTONE_RM_KEY]
    for rk in all_keys:
        meshes = fas.get_multi_vanilla_model_meshes(vanilla, rk, rm_multi_map=rm_multi, cache=mesh_cache)
        m1024, _, _ = rasterize_uv_masks(meshes, 1024, 1024)
        if not np.any(m1024) and meshes:
            m1024 = _rasterize_full_uv_mask(meshes, 1024, 1024)
        uv_1024[rk] = m1024

        if rk.startswith(("data/models/map26/", "data/models/map27/")) or rk.endswith("pyramid_fbx"):
            m512, _, _ = rasterize_uv_masks(meshes, 512, 512)
            if not np.any(m512) and meshes:
                m512 = _rasterize_full_uv_mask(meshes, 512, 512)
            uv_512[rk] = m512

        model_mesh_counts[rk] = len(meshes)

    env_sa43 = UnityPy.load((obb_dir / "sharedassets43.assets").read_bytes())
    sf_sa43 = list(env_sa43.files.values())[0]
    assert 21 in sf_sa43.objects and sf_sa43.objects[21].type.name == "Mesh", "Missing sa43:21 MetaballStone Mesh!"
    pm_mbs = parse_unity_mesh_obj(sf_sa43.objects[21])
    m_mbs_1024, _, _ = rasterize_uv_masks([("MetaballStone", pm_mbs, np.eye(4, dtype=np.float32))], 1024, 1024)
    uv_1024[METABALLSTONE_RM_KEY] = uv_1024[METABALLSTONE_RM_KEY] | m_mbs_1024

    return {
        "rm_multi": rm_multi,
        "exotic_120_keys": exotic_120_keys,
        "all_121_keys": all_keys,
        "mesh_cache": mesh_cache,
        "uv_1024": uv_1024,
        "uv_512": uv_512,
        "model_mesh_counts": model_mesh_counts,
    }


def _union_uv_by_names(
    uv_map: dict[str, np.ndarray],
    prefix_or_prefixes: str | tuple[str, ...],
    basenames: set[str] | tuple[str, ...],
    shape: tuple[int, int] = (1024, 1024),
    dilate_px: int = 2,
) -> np.ndarray:
    """Union UV masks matching stripped model basenames under `prefix_or_prefixes`."""
    target_names = {b.strip().lower() for b in basenames}
    out = np.zeros(shape, dtype=bool)
    for rk, m in uv_map.items():
        if not rk.startswith(prefix_or_prefixes):
            continue
        bname = rk.strip().split("/")[-1].strip().lower()
        if bname in target_names:
            out |= m
    if dilate_px > 0 and np.any(out):
        out = binary_dilation(out, iterations=dilate_px)
    return out


# =============================================================================
# 3. Canonical `ETC_RGB4` (`RGBA` Byte-Order) Encoders & Post-Decode Validators
# =============================================================================

def encode_warm_or_neutral_etc1_with_protection(
    rgb_u8: np.ndarray,
    live_etc_bytes: bytes | None = None,
    prot_mask_4x4: np.ndarray | None = None,
    enforce_mean_r_ge_g_ge_b: bool = True,
) -> tuple[bytes, np.ndarray, dict[str, Any]]:
    """Encode `(H, W, 3)` `uint8` RGB into `ETC_RGB4` (`ecs.encode_etc1_topdown`, RGBA byte order),
    eliminate any post-decode purple (`260..315°`) / cyan (`175..195°`) / neon-green blocks,
    and bit-identically splice protected Faz 3 Boss `4x4` (`8-byte`) blocks from `live_etc_bytes`.
    """
    h, w = rgb_u8.shape[:2]
    work = np.asarray(rgb_u8[..., :3], dtype=np.uint8).copy()

    has_prot = (
        live_etc_bytes is not None
        and prot_mask_4x4 is not None
        and prot_mask_4x4.shape == (h, w)
        and bool(np.any(prot_mask_4x4))
    )
    live_rgb = ecs.decode_etc1_topdown(live_etc_bytes, w, h) if has_prot else None

    f_rgb = work.astype(np.float32) / 255.0
    r, g, b = f_rgb[..., 0], f_rgb[..., 1], f_rgb[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    toxic_green = (g > r + 0.030) & (g > b + 0.030)
    if has_prot:
        toxic_green &= ~prot_mask_4x4
    if np.any(toxic_green):
        work[..., 0] = np.where(toxic_green, np.clip(np.round(lum * 255.0), 0, 255), work[..., 0]).astype(np.uint8)
        work[..., 1] = np.where(toxic_green, np.clip(np.round(lum * 248.0), 0, 255), work[..., 1]).astype(np.uint8)
        work[..., 2] = np.where(toxic_green, np.clip(np.round(lum * 236.0), 0, 255), work[..., 2]).astype(np.uint8)

    if has_prot and live_rgb is not None:
        work = np.where(prot_mask_4x4[..., None], live_rgb, work)

    if enforce_mean_r_ge_g_ge_b:
        edit_mask = ~prot_mask_4x4 if has_prot else np.ones((h, w), dtype=bool)
        for _ in range(3):
            m_rgb = work.astype(np.float32).mean(axis=(0, 1))
            if m_rgb[0] >= m_rgb[1] + 0.35 and m_rgb[1] >= m_rgb[2] + 0.35:
                break
            if m_rgb[2] >= m_rgb[1] - 0.35:
                b_new = np.minimum(work[..., 2].astype(np.int32), np.maximum(0, work[..., 1].astype(np.int32) - 2))
                work[..., 2] = np.where(edit_mask, b_new, work[..., 2]).astype(np.uint8)
            m_rgb = work.astype(np.float32).mean(axis=(0, 1))
            if m_rgb[1] >= m_rgb[0] - 0.35:
                r_new = np.clip(np.maximum(work[..., 0].astype(np.int32), work[..., 1].astype(np.int32) + 2), 0, 255)
                work[..., 0] = np.where(edit_mask, r_new, work[..., 0]).astype(np.uint8)

    etc_bytes = uzma.sanitize_etc1_blocks_zero_neon(work, strict_b_le_g=not has_prot)

    if has_prot and live_etc_bytes is not None:
        bh, bw = h // 4, w // 4
        need = bh * bw * 8
        live_blocks = np.frombuffer(live_etc_bytes[:need], dtype=np.uint64).reshape(bh, bw)
        new_blocks = np.frombuffer(etc_bytes[:need], dtype=np.uint64).reshape(bh, bw).copy()
        pmask_blk_td = prot_mask_4x4.reshape(bh, 4, bw, 4).any(axis=(1, 3))
        pmask_blk_bu = pmask_blk_td[::-1, :]
        new_blocks[pmask_blk_bu] = live_blocks[pmask_blk_bu]
        etc_bytes = new_blocks.tobytes()

    dec_rgb = ecs.decode_etc1_topdown(etc_bytes, w, h)
    dec_rgba = np.dstack([dec_rgb, np.full((h, w), 255, dtype=np.uint8)])
    hsv_rep = vg.scan_rgba_array_hsv(dec_rgba)
    assert hsv_rep["purple_magenta_ratio"] == 0.0 and hsv_rep["cyan_neon_ratio"] == 0.0, (
        f"Post-ETC1 forbidden HSV detected: {hsv_rep}"
    )

    if has_prot and live_rgb is not None:
        prot_max_diff = int(np.abs(dec_rgb[prot_mask_4x4].astype(np.int32) - live_rgb[prot_mask_4x4].astype(np.int32)).max())
        assert prot_max_diff == 0, f"Protected Faz 3 Boss 4x4 block modified (max_diff={prot_max_diff})!"
    else:
        prot_max_diff = 0

    mean_rgb = [round(float(x), 2) for x in dec_rgb.mean(axis=(0, 1))]
    if enforce_mean_r_ge_g_ge_b:
        assert mean_rgb[0] >= mean_rgb[1] >= mean_rgb[2], (
            f"Decoded ETC_RGB4 mean RGB {mean_rgb} violated R >= G >= B!"
        )

    return etc_bytes, dec_rgb, {
        "size": f"{w}x{h}",
        "bytes": len(etc_bytes),
        "mean_rgb": mean_rgb,
        "purple_magenta_ratio": hsv_rep["purple_magenta_ratio"],
        "cyan_neon_ratio": hsv_rep["cyan_neon_ratio"],
        "protected_pixels": int(prot_mask_4x4.sum()) if has_prot and prot_mask_4x4 is not None else 0,
        "protected_max_abs_diff": prot_max_diff,
    }


@functools.lru_cache(maxsize=4)
def _build_verified_moon_steel_etc1_lattice(
    hue_min: float = 208.2,
    hue_max: float = 221.8,
    sat_max: float = 0.278,
) -> np.ndarray:
    """Precompute exact 5-bit `(R, G, B)` lattice triplets verified through `etcpak` + `decode_etc1`
    to decode with `R < G < B`, `hue in [208.2° .. 221.8°]`, and `sat <= 0.278` (for `val > 0.15`).
    """
    candidates: dict[int, tuple[float, tuple[int, int, int]]] = {}
    for kb in range(3, 32):
        b8 = (kb << 3) | (kb >> 2)
        for kr in range(0, kb - 1):
            r8 = (kr << 3) | (kr >> 2)
            for kg in range(kr + 1, kb):
                g8 = (kg << 3) | (kg >> 2)
                blk = np.broadcast_to(np.array([r8, g8, b8], dtype=np.uint8), (4, 4, 3)).copy()
                dec = ecs.decode_etc1_topdown(ecs.encode_etc1_topdown(blk), 4, 4)
                hd, ds, dv = _compute_hsv_arrays(dec)
                rlt = (dec[..., 0] < dec[..., 1]) & (dec[..., 1] < dec[..., 2])
                if bool(np.all(rlt & (hd >= hue_min) & (hd <= hue_max) & ((dv <= 0.15) | (ds <= sat_max)))):
                    h0, s0, b_dec = float(hd[0, 0]), float(ds[0, 0]), int(dec[0, 0, 2])
                    # Prefer central moon-steel hue `~214°` and crisp moderate saturation `~0.21`
                    score = abs(h0 - 214.0) + abs(s0 - 0.21) * 28.0
                    if b_dec not in candidates or score < candidates[b_dec][0]:
                        candidates[b_dec] = (score, (r8, g8, b8))
    ordered = [candidates[k][1] for k in sorted(candidates)]
    return np.array(ordered, dtype=np.uint8)


def encode_moon_steel_etc1_verified(
    rgb_u8: np.ndarray,
    hue_min: float = 208.0,
    hue_max: float = 222.0,
    sat_max: float = 0.28,
) -> tuple[bytes, np.ndarray, dict[str, Any]]:
    """Dedicated `Map 34` (`34_1024`) `R < G < B` Cold Moon-Steel & Icy Eclipse Corona `ETC_RGB4` solver.

    NEVER calls `clamp_charcoal_warm_rgb`. Preserves full intra-block pixel relief on compliant `4x4`
    blocks (~83%+ of atlas) and snaps any out-of-bounds quantized `4x4` block onto the exact 5-bit
    ETC1-verified Moon-Steel lattice (`100%` of pixels `R < G < B`, `hue in [208..222°]`, `sat <= 0.28`).
    """
    h, w = rgb_u8.shape[:2]
    work = np.asarray(rgb_u8[..., :3], dtype=np.uint8).copy()
    lattice = _build_verified_moon_steel_etc1_lattice()
    lat_b = lattice[:, 2].astype(np.float32)

    # Pre-map input outside the 5-bit `(39..57)` quantization dead-zone while keeping continuous relief
    b_in = np.maximum(work[..., 2].astype(np.float32), work.max(axis=-1).astype(np.float32))
    b_mapped = np.where(
        b_in < 48.0,
        np.clip(22.0 + (b_in / 48.0) * 13.0, 22.0, 35.0),
        np.clip(59.0 + (b_in - 48.0) * 0.94, 59.0, 248.0),
    )
    sat_t = np.where(b_mapped <= 36.0, 0.48, np.where(b_mapped > 160.0, 0.185, 0.225))
    r_m = b_mapped * (1.0 - sat_t)
    g_m = r_m + 0.455 * (b_mapped - r_m)
    work = np.clip(np.round(np.stack([r_m, g_m, b_mapped], axis=-1)), 0, 255).astype(np.uint8)

    bh, bw = h // 4, w // 4
    for attempt in range(4):
        etc_bytes = ecs.encode_etc1_topdown(work)
        dec_rgb = ecs.decode_etc1_topdown(etc_bytes, w, h)
        hdeg, dsat, dval = _compute_hsv_arrays(dec_rgb)
        vis = dval > 0.15
        r_lt_g_lt_b = (dec_rgb[..., 0] < dec_rgb[..., 1]) & (dec_rgb[..., 1] < dec_rgb[..., 2])
        bad = (~r_lt_g_lt_b) | (hdeg < hue_min) | (hdeg > hue_max) | (vis & (dsat > sat_max))
        if not np.any(bad):
            break

        bad_blk = bad.reshape(bh, 4, bw, 4).any(axis=(1, 3))
        bys, bxs = np.where(bad_blk)
        if attempt == 0:
            # First try gentle contrast damping toward nearest lattice stop (keeps micro-detail where possible)
            for by, bx in zip(bys, bxs):
                y0, x0 = int(by) * 4, int(bx) * 4
                mb = float(work[y0 : y0 + 4, x0 : x0 + 4, 2].mean())
                idx = int(np.argmin(np.abs(lat_b - mb)))
                base_trip = lattice[idx].astype(np.float32)
                work[y0 : y0 + 4, x0 : x0 + 4] = np.clip(
                    np.round(0.75 * base_trip + 0.25 * work[y0 : y0 + 4, x0 : x0 + 4].astype(np.float32)),
                    0,
                    255,
                ).astype(np.uint8)
        else:
            # Exact lattice lock on any stubborn boundary block -> 100% deterministic convergence!
            for by, bx in zip(bys, bxs):
                y0, x0 = int(by) * 4, int(bx) * 4
                mb = float(work[y0 : y0 + 4, x0 : x0 + 4, 2].mean())
                idx = int(np.argmin(np.abs(lat_b - mb)))
                work[y0 : y0 + 4, x0 : x0 + 4] = lattice[idx]

    etc_bytes = ecs.encode_etc1_topdown(work)
    dec_rgb = ecs.decode_etc1_topdown(etc_bytes, w, h)
    dec_rgba = np.dstack([dec_rgb, np.full((h, w), 255, dtype=np.uint8)])
    hsv_rep = vg.scan_rgba_array_hsv(dec_rgba)
    hdeg, dsat, dval = _compute_hsv_arrays(dec_rgb)
    vis = dval > 0.15
    all_r_lt_g_lt_b = bool(np.all((dec_rgb[..., 0] < dec_rgb[..., 1]) & (dec_rgb[..., 1] < dec_rgb[..., 2])))
    vis_hue_min = float(hdeg[vis].min()) if np.any(vis) else 214.0
    vis_hue_max = float(hdeg[vis].max()) if np.any(vis) else 214.0
    vis_sat_max = float(dsat[vis].max()) if np.any(vis) else 0.20

    assert hsv_rep["purple_magenta_ratio"] == 0.0, f"34_1024 purple_magenta_ratio != 0: {hsv_rep}"
    assert hsv_rep["cyan_neon_ratio"] == 0.0, f"34_1024 cyan_neon_ratio != 0: {hsv_rep}"
    assert all_r_lt_g_lt_b, "34_1024 pixels violated R < G < B after ETC1 decode!"
    assert vis_hue_min >= hue_min - 1e-3 and vis_hue_max <= hue_max + 1e-3, (
        f"34_1024 decoded visible hue [{vis_hue_min:.2f}, {vis_hue_max:.2f}] outside [{hue_min}, {hue_max}]!"
    )
    assert vis_sat_max <= sat_max + 1e-4, f"34_1024 decoded visible max sat {vis_sat_max:.4f} > {sat_max}!"

    mean_rgb = [round(float(x), 2) for x in dec_rgb.mean(axis=(0, 1))]
    assert mean_rgb[0] < mean_rgb[1] < mean_rgb[2], f"34_1024 mean RGB {mean_rgb} must satisfy R < G < B!"

    return etc_bytes, dec_rgb, {
        "size": f"{w}x{h}",
        "bytes": len(etc_bytes),
        "mean_rgb": mean_rgb,
        "purple_magenta_ratio": hsv_rep["purple_magenta_ratio"],
        "cyan_neon_ratio": hsv_rep["cyan_neon_ratio"],
        "all_pixels_r_lt_g_lt_b": all_r_lt_g_lt_b,
        "decoded_visible_hue_range_deg": [round(vis_hue_min, 2), round(vis_hue_max, 2)],
        "decoded_visible_max_sat": round(vis_sat_max, 4),
    }


def _save_raw_etc1_to_obj(obj, etc_bytes: bytes, w: int, h: int, name: str) -> None:
    tt = obj.read_typetree()
    tt["m_Name"] = name
    tt["m_Width"] = w
    tt["m_Height"] = h
    tt["m_TextureFormat"] = int(TextureFormat.ETC_RGB4)
    tt["m_MipMap"] = False
    if "m_MipCount" in tt:
        tt["m_MipCount"] = 1
    tt["m_IsReadable"] = False
    tt["image data"] = etc_bytes
    tt["m_CompleteImageSize"] = len(etc_bytes)
    if "m_StreamData" in tt:
        tt["m_StreamData"] = {"offset": 0, "size": 0, "path": ""}
    obj.save_typetree(tt)


# =============================================================================
# 4. Tactile Surface Relief & Biome Material Synthesizers (Clusters 1–6)
# =============================================================================

def _extract_vanilla_relief(van_rgba: np.ndarray, seed_key: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return `(lum [0..1], detail [-0.28..+0.28], grain [0..1])` from vanilla texture."""
    h, w = van_rgba.shape[:2]
    rgb = van_rgba[..., :3].astype(np.float32) / 255.0
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    detail = np.clip((lum - gaussian_filter(lum, sigma=2.2)) * 2.3, -0.28, 0.28)
    grain, _ = f1.generate_tactile_wood_relief(h, w, f"faz5_{seed_key}", radial=False)
    return lum, detail, grain


def _edge_distance_factor(mask: np.ndarray, falloff_px: float = 12.0) -> np.ndarray:
    """Normalized `0.0` at UV island perimeter -> `1.0` inside UV island interior."""
    if not np.any(mask):
        return np.zeros(mask.shape, dtype=np.float32)
    dist = distance_transform_edt(mask).astype(np.float32)
    return np.clip(dist / max(1.0, falloff_px), 0.0, 1.0)


def synthesize_cluster1_26_27_atlas(
    van_rgba: np.ndarray,
    uv_db: dict[str, Any],
    is_atlas26_512: bool = False,
) -> np.ndarray:
    """Cluster 1 (`Map 26–27`: *Milk Rivers & Dreams*) — `26_27_1024` (`sa34:7`) & `Atlas26` (`512x512`)."""
    h, w = van_rgba.shape[:2]
    uv_src = uv_db["uv_512"] if is_atlas26_512 else uv_db["uv_1024"]
    lum, detail, grain = _extract_vanilla_relief(van_rgba, "c1_at26" if is_atlas26_512 else "c1_26_27")
    v_rgb = van_rgba[..., :3].astype(np.float32) / 255.0

    t_base = np.clip(0.55 * lum + 0.28 * grain + 0.45 * detail, 0.0, 1.0)
    out = _lerp3_rgb(_hex_rgb("#141314"), _hex_rgb("#242120"), _hex_rgb("#3C3836"), t_base)

    p26_27 = ("data/models/map26/", "data/models/map27/")
    m_waves = _union_uv_by_names(uv_src, p26_27, {"wavesall1", "wavesall2"}, (h, w), dilate_px=2)
    m_marm = _union_uv_by_names(uv_src, p26_27, {"limemarmelad1", "limemarmelad2"}, (h, w), dilate_px=2)
    m_obsidian = _union_uv_by_names(
        uv_src, p26_27, {"toffee", "cakepoint1", "cakepoint2", "candy1", "candy2", "candy2_1", "candy3"}, (h, w), dilate_px=2
    )
    m_metal = _union_uv_by_names(uv_src, p26_27, {"helic1", "knifepoint1"}, (h, w), dilate_px=2)
    m_zefir = _union_uv_by_names(uv_src, p26_27, {"zefir1", "zefir2", "zefir3"}, (h, w), dilate_px=2)
    m_bfly = _union_uv_by_names(uv_src, p26_27, {"butterfliesall1", "butterfliesall2"}, (h, w), dilate_px=2)
    m_umbr = _union_uv_by_names(uv_src, p26_27, {"umbrella1", "umbrella2", "umbrella3"}, (h, w), dilate_px=2)
    m_roots = _union_uv_by_names(uv_src, p26_27, {"parsnip", "parsnip 1", "parsnip 2"}, (h, w), dilate_px=2)
    m_stones = _union_uv_by_names(uv_src, p26_27, {"circle26", "roundstone26"}, (h, w), dilate_px=2)

    if is_atlas26_512:
        yy, xx = np.mgrid[0:h, 0:w]
        cream_zone = (yy >= 256) & (xx < 256) & (lum > 0.62)
        m_waves = m_waves | cream_zone
        m_obsidian = m_obsidian | ((~m_waves) & (~m_marm) & (~m_stones))

    # 1. `wavesall1/2`: Smoky silver-ivory Ash Milk (`#C9C5BC` center -> `#3A3E47` -> warm-neutral soot shore)
    edge_w = _edge_distance_factor(m_waves, falloff_px=14.0 if not is_atlas26_512 else 8.0)
    t_milk = np.clip(0.62 * np.clip((lum - 0.35) / 0.55, 0.0, 1.0) + 0.38 * edge_w + 0.18 * detail, 0.0, 1.0)
    c_soot_shore = np.array([64.0, 62.0, 58.0], dtype=np.float32)
    c_mid_smoke = np.array([138.0, 136.0, 130.0], dtype=np.float32)
    c_ash_milk = _hex_rgb("#C9C5BC")
    rgb_waves = _lerp3_rgb(c_soot_shore, c_mid_smoke, c_ash_milk, t_milk)
    out = np.where(m_waves[..., None], rgb_waves, out)

    # 2. `limemarmelad1/2`: Warm honey-amber glowing tree resin (`#E89A2E -> #7A3E0C`, black soot rim, 0% green!)
    edge_m = _edge_distance_factor(m_marm, falloff_px=9.0)
    t_marm = np.clip(edge_m * (0.45 + 0.55 * lum) + 0.22 * detail, 0.0, 1.0)
    rgb_marm = _lerp3_rgb(_hex_rgb("#181412"), _hex_rgb("#7A3E0C"), _hex_rgb("#E89A2E"), t_marm)
    core_m = m_marm & (edge_m > 0.55) & (lum > 0.72)
    rgb_marm = np.where(core_m[..., None], _lerp_rgb(rgb_marm, _hex_rgb("#F2A93B"), np.full((h, w), 0.55, dtype=np.float32)), rgb_marm)
    out = np.where(m_marm[..., None], rgb_marm, out)

    # 3. `toffee`, `cakepoint1/2`, `candy1..3`: Caramelized black obsidian (`#161416`) + micro-amber veins (`#C8822B`)
    vein_sig = np.clip(np.abs(detail) * 3.8 + (1.0 - grain) * 0.35 - 0.52, 0.0, 1.0)
    t_obs = np.clip(0.45 * lum + 0.25 * grain + 0.30 * (detail + 0.15), 0.0, 1.0)
    rgb_obs = _lerp3_rgb(_hex_rgb("#121112"), _hex_rgb("#1E1B1A"), _hex_rgb("#3E3A36"), t_obs)
    rgb_obs = _lerp_rgb(rgb_obs, _hex_rgb("#C8822B"), np.power(vein_sig, 1.8) * 0.85)
    out = np.where(m_obsidian[..., None], rgb_obs, out)

    # 4. `helic1`, `knifepoint1`: Soot-darkened wrought steel + charred wood hilt
    t_met = np.clip(0.65 * lum + 0.20 * grain + 0.35 * detail, 0.0, 1.0)
    rgb_met = _lerp3_rgb(_hex_rgb("#1B1918"), _hex_rgb("#383634"), _hex_rgb("#9E9A92"), t_met)
    out = np.where(m_metal[..., None], rgb_met, out)

    # 5. `zefir1..3`: Cracked soot-dusted volcanic pumice-ash domes
    t_zef = np.clip(0.68 * lum + 0.22 * grain + 0.35 * detail, 0.0, 1.0)
    rgb_zef = _lerp3_rgb(
        np.array([30.0, 29.0, 28.0], dtype=np.float32),
        np.array([62.0, 60.0, 57.0], dtype=np.float32),
        np.array([94.0, 91.0, 86.0], dtype=np.float32),
        t_zef,
    )
    out = np.where(m_zefir[..., None], rgb_zef, out)

    # 6. `butterfliesall1/2`: Solar gold (`#FFD470`) & molten crimson (`#FF3B2F`) spark-butterflies (0% pink/purple!)
    wing_warm = np.clip((v_rgb[..., 0] - v_rgb[..., 2]) * 1.6 + 0.5, 0.0, 1.0)
    rgb_wing_hi = _lerp_rgb(_hex_rgb("#FF3B2F"), _hex_rgb("#FFD470"), wing_warm)
    t_wing = np.clip((lum - 0.18) / 0.68 + 0.18 * detail, 0.0, 1.0)
    rgb_bfly = _lerp3_rgb(_hex_rgb("#1A1615"), _hex_rgb("#9E3818"), rgb_wing_hi, t_wing)
    rgb_bfly[..., 2] = np.minimum(rgb_bfly[..., 2], rgb_bfly[..., 1] * 0.85)
    out = np.where(m_bfly[..., None], rgb_bfly, out)

    # 7. `umbrella1..3`: Charred carbon cap (`#191718`) + warm amber gill glow (`#C97A24`)
    gill_glow = np.clip((lum - 0.12) / 0.32 + 0.25 * detail, 0.0, 1.0)
    rgb_umbr = _lerp3_rgb(_hex_rgb("#171515"), _hex_rgb("#2E2622"), _hex_rgb("#C97A24"), np.power(gill_glow, 1.35))
    out = np.where(m_umbr[..., None], rgb_umbr, out)

    # 8. `parsnip*`, `circle26`, `roundstone26`
    t_root = np.clip(0.55 * lum + 0.30 * grain + 0.35 * detail, 0.0, 1.0)
    rgb_root = _lerp3_rgb(_hex_rgb("#161414"), _hex_rgb("#2C2420"), _hex_rgb("#B56C1B"), np.power(t_root, 1.4))
    out = np.where(m_roots[..., None], rgb_root, out)

    t_st = np.clip(0.60 * lum + 0.25 * grain + 0.35 * detail, 0.0, 1.0)
    rgb_st = _lerp3_rgb(_hex_rgb("#151514"), _hex_rgb("#2C2B29"), _hex_rgb("#5A5752"), t_st)
    out = np.where(m_stones[..., None], rgb_st, out)

    return ecs.clamp_charcoal_warm_rgb(np.clip(np.round(out), 0, 255).astype(np.uint8))


def synthesize_moving_platform26_rgb(van_rgba: np.ndarray) -> np.ndarray:
    """`MovingPlatform26` (`sa34:13` -> `256x256 ETC_RGB4`): Wrought-iron banded charred oak raft (`#242224`)
    + pale antique gold rune perimeter strip (`#D9B86C`).
    """
    h, w = van_rgba.shape[:2]
    lum, detail, grain = _extract_vanilla_relief(van_rgba, "moving_platform26")
    t_oak = np.clip(0.48 * lum + 0.36 * grain + 0.42 * detail, 0.0, 1.0)
    out = _lerp3_rgb(_hex_rgb("#181616"), _hex_rgb("#262322"), _hex_rgb("#423D3A"), t_oak)

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    border_d = np.minimum(np.minimum(xx, (w - 1) - xx), np.minimum(yy, (h - 1) - yy))

    iron_band = border_d < 14.0
    rivet = ((np.mod(xx, 32.0) - 16.0) ** 2 + (np.mod(yy, 32.0) - 16.0) ** 2) < 9.0
    rgb_iron = _lerp_rgb(_hex_rgb("#2B2A28"), _hex_rgb("#5E5B56"), np.clip(lum + 0.25 * detail, 0.0, 1.0))
    rgb_iron = np.where((iron_band & rivet)[..., None], _hex_rgb("#78736C"), rgb_iron)
    out = np.where(iron_band[..., None], rgb_iron, out)

    rune_band = (border_d >= 15.0) & (border_d <= 24.0)
    glyph_mod = (np.sin(xx * 0.36) * np.cos(yy * 0.36) > -0.25)
    rune_mask = rune_band & glyph_mod
    t_rune = np.clip(1.0 - np.abs(border_d - 19.5) / 5.0, 0.0, 1.0)
    rgb_rune = _lerp_rgb(_hex_rgb("#6E582E"), _hex_rgb("#D9B86C"), t_rune)
    out = np.where(rune_mask[..., None], rgb_rune, out)

    return ecs.clamp_charcoal_warm_rgb(np.clip(np.round(out), 0, 255).astype(np.uint8))


def synthesize_skulleye_rgba(size: int = 64) -> np.ndarray:
    """`SkullEye` (`sa34:11` -> `64x64 RGBA32`): Warm ember eye glow (`0%` purple/green/cyan)."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    cx = (size - 1) * 0.5
    r = np.sqrt((xx - cx) ** 2 + (yy - cx) ** 2) / (size * 0.46)
    falloff = np.clip(1.0 - r, 0.0, 1.0)
    alpha_f = np.power(falloff, 1.65)
    alpha_f[:2, :] = 0.0
    alpha_f[-2:, :] = 0.0
    alpha_f[:, :2] = 0.0
    alpha_f[:, -2:] = 0.0

    rgb = _lerp3_rgb(_hex_rgb("#8F1D10"), _hex_rgb("#FFA834"), _hex_rgb("#FFFCE8"), np.power(falloff, 1.25))
    rgb = ecs.clamp_charcoal_warm_rgb(np.clip(np.round(rgb), 0, 255).astype(np.uint8))
    alpha_u8 = np.clip(np.round(alpha_f * 255.0), 0, 255).astype(np.uint8)
    rgb[alpha_u8 == 0] = 0
    return np.dstack([rgb, alpha_u8])


def synthesize_gradient_32x4_rgba(
    c_left_hex: str,
    c_mid_hex: str,
    c_right_hex: str,
    alpha_left: int = 190,
    alpha_right: int = 96,
) -> np.ndarray:
    """Synthesize `32x4 RGBA32` water Fresnel/reflective gradient (`0` zero-alpha glow pixels, `0%` neon)."""
    w, h = 32, 4
    t = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :].repeat(h, axis=0)
    rgb_f = _lerp3_rgb(_hex_rgb(c_left_hex), _hex_rgb(c_mid_hex), _hex_rgb(c_right_hex), t)
    rgb_u8 = np.clip(np.round(rgb_f), 0, 255).astype(np.uint8)
    alpha_f = alpha_left * (1.0 - t) + alpha_right * t
    alpha_u8 = np.clip(np.round(alpha_f), 24, 255).astype(np.uint8)
    return np.dstack([rgb_u8, alpha_u8])


def synthesize_cluster2_28_29_atlas(van_rgba: np.ndarray, uv_db: dict[str, Any]) -> np.ndarray:
    """Cluster 2 (`Map 28–29`: *Sunken Ships & Underwater*) — `28_29_1024` (`sa36:10`, `ETC_RGB4`)."""
    h, w = van_rgba.shape[:2]
    uv_src = uv_db["uv_1024"]
    lum, detail, grain = _extract_vanilla_relief(van_rgba, "c2_28_29")
    v_rgb = van_rgba[..., :3].astype(np.float32) / 255.0

    t_base = np.clip(0.52 * lum + 0.26 * grain + 0.35 * detail, 0.0, 1.0)
    out = _lerp3_rgb(_hex_rgb("#161515"), _hex_rgb("#262524"), _hex_rgb("#3C3A38"), t_base)

    p28_29 = ("data/models/map28/", "data/models/map29/")
    m_ships = _union_uv_by_names(uv_src, p28_29, {"ship1", "underwatership1", "underwatership2", "helm1"}, (h, w), dilate_px=2)
    m_chest = _union_uv_by_names(uv_src, p28_29, {"chestgoldall1"}, (h, w), dilate_px=2)
    m_alga = _union_uv_by_names(uv_src, p28_29, {"alga1"}, (h, w), dilate_px=2)
    m_magma = _union_uv_by_names(uv_src, p28_29, {"minawater", "minawater 1", "submarine1", "kraken2"}, (h, w), dilate_px=2)
    m_props = _union_uv_by_names(
        uv_src,
        p28_29,
        {
            "seastar1", "seastar2", "shellsall1", "spherebone28",
            "deserttrees1", "detail", "seastar29", "seastar291",
            "seastar292", "seastar29_1", "shellsall29", "spherebone",
        },
        (h, w),
        dilate_px=2,
    )
    m_cosmo_raw = _union_uv_by_names(uv_src, p28_29, {"switch_cosmo29"}, (h, w), dilate_px=0)
    claimed = m_ships | m_chest | m_alga | m_magma | m_props
    m_cosmo = m_cosmo_raw & (~claimed)

    t_ship = np.clip(0.56 * lum + 0.30 * grain + 0.42 * detail, 0.0, 1.0)
    rgb_ship = _lerp3_rgb(_hex_rgb("#161615"), _hex_rgb("#2B2A28"), _hex_rgb("#827F78"), np.power(t_ship, 1.25))
    out = np.where(m_ships[..., None], rgb_ship, out)

    is_coins = m_chest & ((v_rgb[..., 0] > v_rgb[..., 2] + 0.14) & (lum > 0.44))
    rgb_chest = _lerp3_rgb(_hex_rgb("#181716"), _hex_rgb("#302D2A"), _hex_rgb("#5C564E"), t_ship)
    rgb_coins = _lerp_rgb(_hex_rgb("#78663E"), _hex_rgb("#C8B278"), np.clip((lum - 0.38) / 0.48, 0.0, 1.0))
    rgb_chest = np.where(is_coins[..., None], rgb_coins, rgb_chest)
    out = np.where(m_chest[..., None], rgb_chest, out)

    t_alga = np.clip(0.65 * lum + 0.25 * grain + 0.30 * detail, 0.0, 1.0)
    rgb_alga = _lerp_rgb(np.array([23.0, 23.0, 22.0], dtype=np.float32), np.array([68.0, 67.0, 64.0], dtype=np.float32), t_alga)
    out = np.where(m_alga[..., None], rgb_alga, out)

    iron_t = np.clip(0.52 * lum + 0.24 * grain + 0.35 * detail, 0.0, 1.0)
    rgb_iron = _lerp3_rgb(_hex_rgb("#161616"), _hex_rgb("#262525"), _hex_rgb("#484644"), iron_t)
    magma_seam = np.clip((np.abs(detail) * 3.4 + np.clip(lum - 0.56, 0.0, 0.44) * 2.2) - 0.32, 0.0, 1.0)
    rgb_glow = _lerp_rgb(_hex_rgb("#8F0B12"), _hex_rgb("#FF241E"), np.power(magma_seam, 0.85))
    rgb_glow[..., 2] = np.minimum(rgb_glow[..., 2], rgb_glow[..., 1])
    rgb_magma = _lerp_rgb(rgb_iron, rgb_glow, np.clip(magma_seam * 1.15, 0.0, 1.0))
    out = np.where(m_magma[..., None], rgb_magma, out)

    t_prop = np.clip(0.58 * lum + 0.22 * grain + 0.35 * detail, 0.0, 1.0)
    rgb_prop = _lerp3_rgb(
        np.array([26.0, 25.0, 24.0], dtype=np.float32),
        np.array([42.0, 41.0, 39.0], dtype=np.float32),
        np.array([61.0, 59.0, 56.0], dtype=np.float32),
        t_prop,
    )
    out = np.where(m_props[..., None], rgb_prop, out)

    if np.any(m_cosmo):
        ring_hi = np.clip((lum - 0.62) / 0.32, 0.0, 1.0)
        rgb_cos = _lerp_rgb(_hex_rgb("#1E1E1D"), _hex_rgb("#3C3A38"), np.clip(lum, 0.0, 1.0))
        rgb_ring = _lerp_rgb(_hex_rgb("#E0A838"), _hex_rgb("#FFFCE8"), ring_hi)
        rgb_cos = _lerp_rgb(rgb_cos, rgb_ring, np.power(ring_hi, 1.3) * 0.85)
        out = np.where(m_cosmo[..., None], rgb_cos, out)

    return ecs.clamp_charcoal_warm_rgb(np.clip(np.round(out), 0, 255).astype(np.uint8))


def synthesize_soapbubble_rgba(size: int = 32) -> np.ndarray:
    """`soapbubble` (`sa36:6` -> `32x32 RGBA32`): Thin silver-ash hydrothermal bubble (`#6C7A89 -> #C8D0DC`, `0%` cyan/purple)."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    cx = (size - 1) * 0.5
    dx = (xx - cx) / (size * 0.42)
    dy = (yy - cx) / (size * 0.42)
    r = np.sqrt(dx * dx + dy * dy)

    rim = np.exp(-((r - 0.82) ** 2) / (2.0 * (0.11 ** 2)))
    spec = np.exp(-(((dx + 0.36) ** 2 + (dy + 0.36) ** 2) / (2.0 * (0.14 ** 2))))
    interior = np.clip(1.0 - r, 0.0, 1.0) * 0.16

    alpha_f = np.clip(rim * 0.78 + spec * 0.85 + interior, 0.0, 1.0) * (r <= 1.02).astype(np.float32)
    alpha_f[:2, :] = 0.0
    alpha_f[-2:, :] = 0.0
    alpha_f[:, :2] = 0.0
    alpha_f[:, -2:] = 0.0

    t_hi = np.clip(0.55 * rim + 0.75 * spec, 0.0, 1.0)
    rgb_f = _lerp_rgb(_hex_rgb("#6C7A89"), _hex_rgb("#C8D0DC"), t_hi)
    rgb_u8 = np.clip(np.round(rgb_f), 0, 255).astype(np.uint8)
    alpha_u8 = np.clip(np.round(alpha_f * 255.0), 0, 255).astype(np.uint8)
    rgb_u8[alpha_u8 == 0] = 0
    return np.dstack([rgb_u8, alpha_u8])


def synthesize_cluster3_30_31_atlas(van_rgba: np.ndarray, uv_db: dict[str, Any]) -> np.ndarray:
    """Cluster 3 (`Map 30–31`: *Volcanic Basalt Pyramids*) — `30_31_1024` (`sa38:15`, `ETC_RGB4`)."""
    h, w = van_rgba.shape[:2]
    uv_src = uv_db["uv_1024"]
    lum, detail, grain = _extract_vanilla_relief(van_rgba, "c3_30_31")

    t_base = np.clip(0.50 * lum + 0.25 * grain + 0.38 * detail, 0.0, 1.0)
    out = _lerp3_rgb(_hex_rgb("#181717"), _hex_rgb("#2B2A29"), _hex_rgb("#54524E"), t_base)

    p30 = "data/models/map30,31/"
    m_hiero = _union_uv_by_names(
        uv_src, p30, {"egyptpoint1", "egyptpoint2", "egyptpoint3", "egyptpoint4", "arabicarc1", "dome", "carpet30"}, (h, w), dilate_px=2
    )
    m_palms = _union_uv_by_names(uv_src, p30, {"palm", "palm 1", "palmy", "palmy 1", "flowerbed"}, (h, w), dilate_px=2)
    m_lamp = _union_uv_by_names(uv_src, p30, {"lamp"}, (h, w), dilate_px=2)
    m_bldg = _union_uv_by_names(uv_src, p30, {"arabianhouse", "camel", "camel 1", "megacity", "stonesdesertall30"}, (h, w), dilate_px=1)

    t_bldg = np.clip(0.54 * lum + 0.24 * grain + 0.40 * detail, 0.0, 1.0)
    rgb_bldg = _lerp3_rgb(_hex_rgb("#1A1918"), _hex_rgb("#2F2E2C"), _hex_rgb("#5C5A56"), t_bldg)
    out = np.where(m_bldg[..., None], rgb_bldg, out)

    glyph_t = np.clip(0.58 * lum + 0.55 * np.clip(detail + 0.08, 0.0, 0.40), 0.0, 1.0)
    rgb_hiero = _lerp3_rgb(
        np.array([22.0, 21.0, 20.0], dtype=np.float32),
        np.array([42.0, 37.0, 28.0], dtype=np.float32),
        np.array([64.0, 55.0, 38.0], dtype=np.float32),
        glyph_t,
    )
    out = np.where(m_hiero[..., None], rgb_hiero, out)

    t_palm = np.clip(0.52 * lum + 0.30 * grain + 0.35 * detail, 0.0, 1.0)
    rgb_palm = _lerp3_rgb(_hex_rgb("#161515"), _hex_rgb("#2A2928"), _hex_rgb("#484744"), t_palm)
    out = np.where(m_palms[..., None], rgb_palm, out)

    flame_tip = np.clip((lum - 0.58) / 0.35, 0.0, 1.0)
    rgb_lamp = _lerp_rgb(_hex_rgb("#1E1D1C"), _hex_rgb("#48423A"), np.clip(lum, 0.0, 1.0))
    rgb_lamp = _lerp_rgb(rgb_lamp, _hex_rgb("#FFA834"), np.power(flame_tip, 1.2) * 0.90)
    out = np.where(m_lamp[..., None], rgb_lamp, out)

    return ecs.clamp_charcoal_warm_rgb(np.clip(np.round(out), 0, 255).astype(np.uint8))


def synthesize_cluster3_32_atlas(van_rgba: np.ndarray, uv_db: dict[str, Any]) -> tuple[np.ndarray, np.ndarray]:
    """Cluster 3 (`Map 32`: *22-Junction Pyramid Labyrinth*) — `32_1024` (`sa40:9`, `ETC_RGB4`).

    Enforces `max(R, G, B) <= 66` (`<= 0.26 <= 0.28`) across ALL `walls`, `egyptcolumnsall1`,
    `egyptstatue12`, `stonegate1`, `ram1`, `stoneladder1/2` so 22 `#FFFCE8` `PathSwitcher` arrows
    maintain `>= 10.4 : 1` WCAG contrast even after `ETC_RGB4` quantization!
    """
    h, w = van_rgba.shape[:2]
    uv_src = uv_db["uv_1024"]
    lum, detail, grain = _extract_vanilla_relief(van_rgba, "c3_32_labyrinth")

    p32 = "data/models/map32/"
    m_walls = _union_uv_by_names(uv_src, p32, {"walls"}, (h, w), dilate_px=2)
    m_monuments = _union_uv_by_names(uv_src, p32, {"egyptcolumnsall1", "egyptstatue12", "stonegate1", "ram1"}, (h, w), dilate_px=2)
    m_ladders = _union_uv_by_names(uv_src, p32, {"stoneladder1", "stoneladder2"}, (h, w), dilate_px=2)
    m_hiero_all = _align_mask_4x4(m_walls | m_monuments | m_ladders, mode="any")

    t_base = np.clip(0.50 * lum + 0.25 * grain + 0.38 * detail, 0.0, 1.0)
    out = _lerp3_rgb(
        np.array([20.0, 20.0, 19.0], dtype=np.float32),
        np.array([34.0, 33.0, 31.0], dtype=np.float32),
        np.array([54.0, 52.0, 48.0], dtype=np.float32),
        t_base,
    )

    glyph_sig = np.clip(0.55 * lum + 0.65 * np.clip(detail + 0.06, 0.0, 0.35), 0.0, 1.0)
    rgb_hiero = _lerp3_rgb(
        np.array([22.0, 22.0, 21.0], dtype=np.float32),
        np.array([42.0, 37.0, 27.0], dtype=np.float32),
        np.array([63.0, 55.0, 37.0], dtype=np.float32),
        glyph_sig,
    )
    out = np.where((m_walls | m_monuments)[..., None], rgb_hiero, out)

    t_step = np.clip(0.56 * lum + 0.22 * grain + 0.36 * detail, 0.0, 1.0)
    rgb_step = _lerp3_rgb(
        np.array([24.0, 24.0, 23.0], dtype=np.float32),
        np.array([38.0, 38.0, 36.0], dtype=np.float32),
        np.array([58.0, 57.0, 54.0], dtype=np.float32),
        t_step,
    )
    out = np.where(m_ladders[..., None], rgb_step, out)

    u8 = ecs.clamp_charcoal_warm_rgb(np.clip(np.round(out), 0, 255).astype(np.uint8))
    u8[m_hiero_all] = np.minimum(u8[m_hiero_all], 64)
    return u8, (m_walls | m_monuments)


def synthesize_desert_standalone_etc1_rgb(van_rgba: np.ndarray, kind: str) -> np.ndarray:
    """Synthesize Cluster 3 standalone `ETC_RGB4` props (`Camel`, `ArabianHouse`, `scorpion`, `EgyptPoint4`, `Pyramid_texture`)."""
    h, w = van_rgba.shape[:2]
    lum, detail, grain = _extract_vanilla_relief(van_rgba, f"desert_{kind}")

    if kind == "Camel":
        t = np.clip(0.55 * lum + 0.28 * grain + 0.38 * detail, 0.0, 1.0)
        out = _lerp3_rgb(_hex_rgb("#171515"), _hex_rgb("#282524"), _hex_rgb("#4E4A46"), t)
    elif kind == "ArabianHouse":
        t = np.clip(0.52 * lum + 0.26 * grain + 0.40 * detail, 0.0, 1.0)
        out = _lerp3_rgb(_hex_rgb("#1A1918"), _hex_rgb("#2E2C2A"), _hex_rgb("#585550"), t)
        slit = (lum < 0.24) & (detail < -0.06)
        out = np.where(slit[..., None], _lerp_rgb(out, _hex_rgb("#B86B22"), np.full((h, w), 0.62, dtype=np.float32)), out)
    elif kind == "scorpion":
        t = np.clip(0.50 * lum + 0.22 * grain + 0.42 * detail, 0.0, 1.0)
        out = _lerp3_rgb(_hex_rgb("#131213"), _hex_rgb("#242122"), _hex_rgb("#423D3E"), t)
        crevice = np.clip(np.abs(detail) * 3.6 - 0.38, 0.0, 1.0)
        ember = _lerp_rgb(_hex_rgb("#7A0E10"), _hex_rgb("#E8201E"), crevice)
        out = _lerp_rgb(out, ember, crevice * 0.90)
    elif kind == "EgyptPoint4":
        t = np.clip(0.56 * lum + 0.55 * np.clip(detail + 0.06, 0.0, 0.35), 0.0, 1.0)
        out = _lerp3_rgb(
            np.array([22.0, 21.0, 20.0], dtype=np.float32),
            np.array([44.0, 38.0, 28.0], dtype=np.float32),
            np.array([66.0, 57.0, 39.0], dtype=np.float32),
            t,
        )
    elif kind == "Pyramid_texture":
        yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
        tier_bands = 0.5 + 0.5 * np.sin(yy * math.pi * 28.0)
        t = np.clip(0.48 * lum + 0.22 * grain + 0.32 * detail + 0.14 * tier_bands, 0.0, 1.0)
        out = _lerp3_rgb(_hex_rgb("#141313"), _hex_rgb("#262524"), _hex_rgb("#5A5854"), t)
    else:
        raise ValueError(f"Unknown desert standalone kind: {kind}")

    return ecs.clamp_charcoal_warm_rgb(np.clip(np.round(out), 0, 255).astype(np.uint8))


def synthesize_flame_e_rgba(size: int = 32) -> np.ndarray:
    """`flameE` (`sa38:11` -> `32x32 RGBA32`): Warm amber-ember oil-lamp flame (`#FFFCE8 -> #FFA834`, `0%` neon)."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    nx = (xx - (size - 1) * 0.5) / (size * 0.34)
    ny = (yy - (size - 1) * 0.56) / (size * 0.42)
    width_scale = np.clip(1.0 + 0.45 * ny, 0.38, 1.35)
    r = np.sqrt((nx / width_scale) ** 2 + ny ** 2)
    falloff = np.clip(1.0 - r, 0.0, 1.0)
    alpha_f = np.power(falloff, 1.45)
    alpha_f[:2, :] = 0.0
    alpha_f[-2:, :] = 0.0
    alpha_f[:, :2] = 0.0
    alpha_f[:, -2:] = 0.0

    rgb_f = _lerp3_rgb(_hex_rgb("#B84212"), _hex_rgb("#FFA834"), _hex_rgb("#FFFCE8"), np.power(falloff, 1.15))
    rgb_u8 = ecs.clamp_charcoal_warm_rgb(np.clip(np.round(rgb_f), 0, 255).astype(np.uint8))
    alpha_u8 = np.clip(np.round(alpha_f * 255.0), 0, 255).astype(np.uint8)
    rgb_u8[alpha_u8 == 0] = 0
    return np.dstack([rgb_u8, alpha_u8])


def synthesize_simple_foam_rgb(van_rgba: np.ndarray) -> np.ndarray:
    """`SimpleFoam` (`sa38:13` -> `32x32 ETC_RGB4`): Muted dark tar-obsidian ripple foam."""
    lum, detail, grain = _extract_vanilla_relief(van_rgba, "simple_foam_30")
    t = np.clip(0.55 * lum + 0.25 * grain + 0.30 * detail, 0.0, 1.0)
    out = _lerp3_rgb(_hex_rgb("#181817"), _hex_rgb("#2C2B2A"), _hex_rgb("#4C4A47"), t)
    return ecs.clamp_charcoal_warm_rgb(np.clip(np.round(out), 0, 255).astype(np.uint8))


def synthesize_cluster4_33_atlas(van_rgba: np.ndarray, uv_db: dict[str, Any]) -> tuple[np.ndarray, np.ndarray]:
    """Cluster 4 (`Map 33`: *Hall of Gloom*) — `33_1024` (`sa41:7`, `ETC_RGB4`)."""
    h, w = van_rgba.shape[:2]
    uv_src = uv_db["uv_1024"]
    lum, detail, grain = _extract_vanilla_relief(van_rgba, "c4_33_gloom")

    p33 = "data/models/map33/"
    m_check_raw = _union_uv_by_names(uv_src, p33, {"chekerboard"}, (h, w), dilate_px=0)
    m_check = _union_uv_by_names(uv_src, p33, {"chekerboard"}, (h, w), dilate_px=2)
    m_organ = _union_uv_by_names(uv_src, p33, {"organ1"}, (h, w), dilate_px=2)
    m_roses = _union_uv_by_names(uv_src, p33, {"rose", "rose 1", "rose 2"}, (h, w), dilate_px=2)
    m_candle = _union_uv_by_names(uv_src, p33, {"candelabrum3"}, (h, w), dilate_px=2)
    m_moth = _union_uv_by_names(uv_src, p33, {"moth"}, (h, w), dilate_px=2)
    m_gothic = _union_uv_by_names(
        uv_src, p33, {"balls", "blackthorn", "blackthorn 1", "gothiccolumn1", "gothiccolumn2", "stonesreal"}, (h, w), dilate_px=2
    )

    t_base = np.clip(0.54 * lum + 0.24 * grain + 0.38 * detail, 0.0, 1.0)
    out = _lerp3_rgb(_hex_rgb("#141414"), _hex_rgb("#262524"), _hex_rgb("#4E4C49"), t_base)

    t_goth = np.clip(0.56 * lum + 0.24 * grain + 0.40 * detail, 0.0, 1.0)
    rgb_goth = _lerp3_rgb(_hex_rgb("#151515"), _hex_rgb("#2C2B2A"), _hex_rgb("#5E5C58"), t_goth)
    out = np.where(m_gothic[..., None], rgb_goth, out)

    pipe_ember = np.clip(np.abs(detail) * 3.4 + np.clip(lum - 0.34, 0.0, 0.5) * 1.4 - 0.36, 0.0, 1.0)
    rgb_org = _lerp3_rgb(_hex_rgb("#1B1B1A"), _hex_rgb("#302F2E"), _hex_rgb("#5A5854"), np.clip(lum + 0.25 * detail, 0.0, 1.0))
    rgb_org_glow = _lerp_rgb(_hex_rgb("#8E1410"), _hex_rgb("#FF3828"), pipe_ember)
    rgb_org = _lerp_rgb(rgb_org, rgb_org_glow, np.power(pipe_ember, 1.1) * 0.88)
    out = np.where(m_organ[..., None], rgb_org, out)

    edge_r = _edge_distance_factor(m_roses, falloff_px=8.0)
    t_rose = np.clip(0.55 * edge_r + 0.45 * np.clip(lum * 3.2, 0.0, 1.0) + 0.20 * detail, 0.0, 1.0)
    rgb_rose = _lerp3_rgb(_hex_rgb("#1A1312"), _hex_rgb("#8C0D12"), _hex_rgb("#FF2420"), t_rose)
    rgb_rose[..., 2] = np.minimum(rgb_rose[..., 2], rgb_rose[..., 1])
    out = np.where(m_roses[..., None], rgb_rose, out)

    flame_c = np.clip((lum - 0.54) / 0.38, 0.0, 1.0)
    rgb_cand = _lerp3_rgb(_hex_rgb("#1E1D1B"), _hex_rgb("#8A764A"), _hex_rgb("#D9C48E"), np.clip(lum, 0.0, 1.0))
    rgb_cand = _lerp_rgb(rgb_cand, _hex_rgb("#FFFCE8"), np.power(flame_c, 1.3) * 0.85)
    out = np.where(m_candle[..., None], rgb_cand, out)

    t_moth = np.clip(0.60 * lum + 0.30 * detail, 0.0, 1.0)
    rgb_moth = _lerp3_rgb(_hex_rgb("#242220"), _hex_rgb("#8E887E"), _hex_rgb("#E8B45A"), t_moth)
    out = np.where(m_moth[..., None], rgb_moth, out)

    m_check_4x4 = _align_mask_4x4(m_check, mode="any")
    check_med = float(np.median(lum[m_check_raw])) if np.any(m_check_raw) else 0.20
    is_light_sq = lum >= check_med
    t_sq = np.clip(0.5 + detail * 0.45 + (grain - 0.5) * 0.20, 0.0, 1.0)
    rgb_sq_dark = _lerp_rgb(np.array([20.0, 20.0, 19.0], dtype=np.float32), np.array([24.0, 24.0, 23.0], dtype=np.float32), t_sq)
    rgb_sq_light = _lerp_rgb(np.array([35.0, 35.0, 33.0], dtype=np.float32), np.array([40.0, 39.0, 37.0], dtype=np.float32), t_sq)
    rgb_check = np.where(is_light_sq[..., None], rgb_sq_light, rgb_sq_dark)
    out = np.where(m_check_4x4[..., None], rgb_check, out)

    u8 = ecs.clamp_charcoal_warm_rgb(np.clip(np.round(out), 0, 255).astype(np.uint8))
    u8[m_check_4x4] = np.clip(u8[m_check_4x4], 20, 40)
    return u8, m_check_raw


def synthesize_cluster5_34_moon_steel_atlas(van_rgba: np.ndarray, uv_db: dict[str, Any]) -> np.ndarray:
    """Cluster 5 (`Map 34`: *Blue Kingdom — ZERO PURPLE NEON!*) — `34_1024` (`sa42:9`, `ETC_RGB4`)."""
    h, w = van_rgba.shape[:2]
    uv_src = uv_db["uv_1024"]
    lum, detail, grain = _extract_vanilla_relief(van_rgba, "c5_34_moon_steel")
    v_rgb = van_rgba[..., :3].astype(np.float32) / 255.0

    p34 = "data/models/map34/"
    m_mush = _union_uv_by_names(uv_src, p34, {"mushroomneon", "mushroomneon 1", "mushroomneon 2"}, (h, w), dilate_px=2)
    m_fern = _union_uv_by_names(uv_src, p34, {"fern34m", "fern34m 1", "fern34m 2"}, (h, w), dilate_px=2)
    m_stones = _union_uv_by_names(uv_src, p34, {"stonesreal 1", "stonesreal 2"}, (h, w), dilate_px=2)
    m_sota = _union_uv_by_names(uv_src, p34, {"sota", "sota 1"}, (h, w), dilate_px=0) & (~(m_mush | m_fern | m_stones))

    def _moon_rgb(b_val: np.ndarray, sat_val: np.ndarray) -> np.ndarray:
        bv = np.clip(b_val, 30.0, 232.0)
        sv = np.clip(sat_val, 0.15, 0.235)
        rv = bv * (1.0 - sv)
        gv = rv + 0.44 * (bv - rv)
        return np.stack([rv, gv, bv], axis=-1)

    b_base = 34.0 + 54.0 * np.clip(0.55 * lum + 0.25 * grain + 0.30 * detail, 0.0, 1.0)
    out = _moon_rgb(b_base, np.full((h, w), 0.21, dtype=np.float32))

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    hex_edge = np.clip(np.maximum(np.abs(np.sin(xx * 0.098)), np.abs(np.sin((xx * 0.5 + yy * 0.866) * 0.098))) - 0.88, 0.0, 0.12) / 0.12
    b_sota = 34.0 + 52.0 * lum + 82.0 * hex_edge
    s_sota = 0.215 + 0.02 * hex_edge
    out = np.where(m_sota[..., None], _moon_rgb(b_sota, s_sota), out)

    gill_sig = np.clip((np.maximum(v_rgb[..., 1], v_rgb[..., 2]) - v_rgb[..., 0]) * 1.45 + (lum - 0.24) * 1.15, 0.0, 1.0)
    b_mush = 32.0 + 26.0 * grain + 196.0 * np.power(gill_sig, 0.92)
    s_mush = 0.23 - 0.065 * np.power(gill_sig, 1.2)
    out = np.where(m_mush[..., None], _moon_rgb(b_mush, s_mush), out)

    vein_f = np.clip((lum - 0.24) / 0.26 + 0.35 * detail, 0.0, 1.0)
    b_fern = 34.0 + 166.0 * np.power(vein_f, 1.35)
    s_fern = 0.22 - 0.04 * vein_f
    out = np.where(m_fern[..., None], _moon_rgb(b_fern, s_fern), out)

    ridge_s = np.clip(0.58 * lum + 0.22 * grain + 0.45 * detail, 0.0, 1.0)
    b_stone = 33.0 + 134.0 * np.power(ridge_s, 1.30)
    s_stone = 0.225 - 0.025 * ridge_s
    out = np.where(m_stones[..., None], _moon_rgb(b_stone, s_stone), out)

    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def synthesize_sota_hex_basalt_rgba(size: int = 64) -> np.ndarray:
    """`AcidSplatDarker` (`sa42:6` -> `64x64 RGBA32`, used by `sa42:2` `AcidSplatDarkerNoTransparent` on `Sota x148`):
    Giant's Causeway hexagonal black basalt (`#141922` / `#1B2027`) + `#748BA3` cold moon-steel rim (`R < G < B`, `0%` neon).
    """
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    cx = (size - 1) * 0.5
    dx = (xx - cx) / (size * 0.46)
    dy = (yy - cx) / (size * 0.46)
    ax, ay = np.abs(dx), np.abs(dy)
    hex_d = np.maximum(ax, 0.5 * ax + 0.8660254 * ay)
    rim = np.exp(-((hex_d - 0.86) ** 2) / (2.0 * (0.075 ** 2)))
    grain, _ = f1.generate_tactile_wood_relief(size, size, "sota_hex_64", radial=False)

    b_val = np.clip(32.0 + 14.0 * grain + 126.0 * rim, 30.0, 163.0)
    sat_val = 0.225 + 0.030 * rim
    r_val = b_val * (1.0 - sat_val)
    g_val = r_val + 0.44 * (b_val - r_val)
    rgb = np.stack([np.round(r_val), np.round(g_val), np.round(b_val)], axis=-1).astype(np.int32)
    rgb[..., 1] = np.maximum(rgb[..., 1], rgb[..., 0] + 2)
    rgb[..., 2] = np.maximum(rgb[..., 2], rgb[..., 1] + 3)
    rgb_u8 = np.clip(rgb, 0, 255).astype(np.uint8)
    alpha_u8 = np.full((size, size), 255, dtype=np.uint8)
    return np.dstack([rgb_u8, alpha_u8])


def synthesize_cluster6_35_final_arena_atlas(van_rgba: np.ndarray, uv_db: dict[str, Any]) -> tuple[np.ndarray, np.ndarray]:
    """Cluster 6 (`Map 35`: *Final Battle*) — `35_1024` (`sa43:6`, `ETC_RGB4`)."""
    h, w = van_rgba.shape[:2]
    uv_src = uv_db["uv_1024"]
    lum, detail, grain = _extract_vanilla_relief(van_rgba, "c6_35_final_arena")
    v_rgb = van_rgba[..., :3].astype(np.float32) / 255.0

    p35 = "data/models/map35/"
    m_path = _union_uv_by_names(uv_src, p35, {"path", "path 1", "path 2"}, (h, w), dilate_px=2)
    m_boiler = _union_uv_by_names(uv_src, p35, {"boiler", "boiler 1", "boiler 2"}, (h, w), dilate_px=2)
    m_cracks = _union_uv_by_names(uv_src, p35, {"cracks 2"}, (h, w), dilate_px=2)
    m_freska = _union_uv_by_names(uv_src, p35, {"freska"}, (h, w), dilate_px=2)
    m_roses = _union_uv_by_names(uv_src, p35, {"rose_35", "rose_35_1", "rose_35_2"}, (h, w), dilate_px=2)
    m_tron = _union_uv_by_names(uv_src, p35, {"tron"}, (h, w), dilate_px=2)
    m_mbs = binary_dilation(uv_src[METABALLSTONE_RM_KEY], iterations=2)
    m_fab_stones = _union_uv_by_names(uv_src, p35, {"fabrichall", "stonesreal 3", "stonesreal 4"}, (h, w), dilate_px=2)

    t_base = np.clip(0.50 * lum + 0.25 * grain + 0.35 * detail, 0.0, 1.0)
    out = _lerp3_rgb(_hex_rgb("#151314"), _hex_rgb("#242021"), _hex_rgb("#3C3636"), t_base)

    t_fab = np.clip(0.54 * lum + 0.24 * grain + 0.38 * detail, 0.0, 1.0)
    rgb_fab = _lerp3_rgb(_hex_rgb("#161415"), _hex_rgb("#2A2627"), _hex_rgb("#4C4646"), t_fab)
    ember_base = np.clip((v_rgb[..., 0] - v_rgb[..., 2]) * 1.8 - 0.12, 0.0, 1.0) * np.clip(0.5 - lum, 0.0, 0.5) * 2.0
    rgb_fab = _lerp_rgb(rgb_fab, _hex_rgb("#7A1816"), ember_base * 0.55)
    out = np.where(m_fab_stones[..., None], rgb_fab, out)

    ys_f, xs_f = np.where(m_freska)
    if len(ys_f) > 0:
        fx0, fx1 = float(xs_f.min()), float(xs_f.max())
        fy0, fy1 = float(ys_f.min()), float(ys_f.max())
        fcx = 0.5 * (fx0 + fx1)
        fcy = fy0 + 0.42 * (fy1 - fy0)
        frad = max(24.0, 0.24 * min(fx1 - fx0, fy1 - fy0))
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        rn = np.sqrt((xx - fcx) ** 2 + (yy - fcy) ** 2) / frad
        ang = np.arctan2(yy - fcy, xx - fcx)

        rgb_fr = _lerp_rgb(_hex_rgb("#161416"), _hex_rgb("#2C282A"), np.clip(lum + 0.28 * detail, 0.0, 1.0))
        root_rays = np.exp(-((rn - 1.55) ** 2) / 0.45) * np.clip(np.sin(ang * 7.0 + grain * 3.0) - 0.35, 0.0, 0.65) * (yy > fcy)
        rgb_fr = _lerp_rgb(rgb_fr, _hex_rgb("#C8221A"), np.clip(root_rays * 1.5, 0.0, 0.85))
        corona = np.exp(-((rn - 1.0) ** 2) / (2.0 * (0.11 ** 2))) * (0.75 + 0.25 * np.cos(ang * 12.0))
        rgb_fr = _lerp_rgb(rgb_fr, _hex_rgb("#E8D296"), np.clip(corona, 0.0, 1.0))
        disc = np.clip((0.90 - rn) / 0.08, 0.0, 1.0)
        rgb_fr = _lerp_rgb(rgb_fr, _hex_rgb("#0E0E0E"), disc)
        out = np.where(m_freska[..., None], rgb_fr, out)

    grate_lava = np.clip((v_rgb[..., 0] - v_rgb[..., 2]) * 2.2 + np.abs(detail) * 2.8 + (lum - 0.26) * 1.4, 0.0, 1.0)
    rgb_boil_iron = _lerp3_rgb(_hex_rgb("#161415"), _hex_rgb("#282526"), _hex_rgb("#484444"), np.clip(lum + 0.25 * grain, 0.0, 1.0))
    rgb_boil_lava = _lerp_rgb(_hex_rgb("#990D10"), _hex_rgb("#FF2E1E"), np.power(grate_lava, 0.85))
    rgb_boil = _lerp_rgb(rgb_boil_iron, rgb_boil_lava, np.clip((grate_lava - 0.22) * 1.35, 0.0, 1.0))
    out = np.where(m_boiler[..., None], rgb_boil, out)

    edge_c = _edge_distance_factor(m_cracks, falloff_px=4.5)
    t_crk = np.clip(0.55 * edge_c + 0.45 * np.clip(lum * 3.0, 0.0, 1.0), 0.0, 1.0)
    rgb_crk = _lerp3_rgb(_hex_rgb("#1A1313"), _hex_rgb("#6E0D10"), _hex_rgb("#FF281C"), t_crk)
    out = np.where(m_cracks[..., None], rgb_crk, out)

    edge_r35 = _edge_distance_factor(m_roses, falloff_px=7.5)
    t_r35 = np.clip(0.55 * edge_r35 + 0.45 * np.clip(lum * 2.8, 0.0, 1.0), 0.0, 1.0)
    rgb_r35 = _lerp3_rgb(_hex_rgb("#1A1414"), _hex_rgb("#8C0E12"), _hex_rgb("#FF241E"), t_r35)
    out = np.where(m_roses[..., None], rgb_r35, out)

    m_throne_stone = m_tron | m_mbs
    lava_vein = np.clip(np.abs(detail) * 4.2 + (1.0 - grain) * 0.42 - 0.44, 0.0, 1.0)
    yy_m, xx_m = np.mgrid[0:h, 0:w].astype(np.float32)
    mbs_cracks = np.exp(-((np.sin(xx_m * 0.085 + grain * 2.6) * np.cos(yy_m * 0.075 - grain * 2.2)) ** 2) / 0.025)
    lava_total = np.where(m_mbs, np.maximum(lava_vein, mbs_cracks * 0.92), lava_vein)
    rgb_ts_body = _lerp_rgb(_hex_rgb("#151213"), _hex_rgb("#2A2324"), np.clip(lum + 0.25 * grain, 0.0, 1.0))
    rgb_ts_lava = _lerp_rgb(_hex_rgb("#8F1012"), _hex_rgb("#FF2A1E"), lava_total)
    rgb_ts = _lerp_rgb(rgb_ts_body, rgb_ts_lava, np.clip(lava_total * 1.15, 0.0, 1.0))
    out = np.where(m_throne_stone[..., None], rgb_ts, out)

    m_path_raw = _union_uv_by_names(uv_src, p35, {"path", "path 1", "path 2"}, (h, w), dilate_px=0)
    m_path_4x4 = _align_mask_4x4(m_path, mode="any")
    t_path = np.clip(0.50 * np.clip(lum * 2.6, 0.0, 1.0) + 0.30 * grain + 0.20 * (detail + 0.15), 0.0, 1.0)
    rgb_path = _lerp3_rgb(
        np.array([33.0, 31.0, 30.0], dtype=np.float32),
        np.array([38.0, 35.0, 34.0], dtype=np.float32),
        np.array([44.0, 41.0, 39.0], dtype=np.float32),
        t_path,
    )
    out = np.where(m_path_4x4[..., None], rgb_path, out)

    u8 = ecs.clamp_charcoal_warm_rgb(np.clip(np.round(out), 0, 255).astype(np.uint8))
    u8[m_path_4x4] = np.clip(u8[m_path_4x4], 32, 45)
    return u8, m_path_raw


def synthesize_exotic_lightmap_etc1(van_lm_rgba: np.ndarray, map_no: int) -> tuple[bytes, dict[str, Any]]:
    """Transform `128x128` exotic scene `Lightmap*` to Unity 4 `2.0 * lm.rgb` DoubleLDR neutral eclipse AO
    (`~0.42–0.52` mean, slight cool silver-slate on `Map 34`, slight warm smoky basalt on `Map 35`,
    `0.000000` forbidden HSV) and compress to `ETC_RGB4` (`RGBA` byte order, exact `8,192 B`).
    """
    h, w = van_lm_rgba.shape[:2]
    assert (w, h) == (128, 128), f"Expected 128x128 Lightmap, got {w}x{h}"
    rgb_f = van_lm_rgba[..., :3].astype(np.float32) / 255.0
    lum = 0.299 * rgb_f[..., 0] + 0.587 * rgb_f[..., 1] + 0.114 * rgb_f[..., 2]

    l_mean = float(lum.mean())
    l_std = max(0.04, float(lum.std()))
    norm_ao = np.clip((lum - l_mean) / (2.6 * l_std), -1.0, 1.0)
    ao_base = np.clip(0.465 + 0.068 * norm_ao, 0.37, 0.54)

    if map_no == 34:
        b_v = np.clip(ao_base * 1.045 * 255.0, 96.0, 144.0)
        r_v = b_v * 0.89
        g_v = r_v + 0.44 * (b_v - r_v)
        lm_u8 = np.stack([np.round(r_v), np.round(g_v), np.round(b_v)], axis=-1).astype(np.uint8)
        etc_bytes = ecs.encode_etc1_topdown(lm_u8)
        dec_rgb = ecs.decode_etc1_topdown(etc_bytes, w, h)
    elif map_no == 35:
        r_v = ao_base * 1.030 * 255.0
        g_v = ao_base * 0.985 * 255.0
        b_v = ao_base * 0.945 * 255.0
        lm_u8 = ecs.clamp_charcoal_warm_rgb(np.clip(np.round(np.stack([r_v, g_v, b_v], axis=-1)), 0, 255).astype(np.uint8))
        etc_bytes, dec_rgb, _ = encode_warm_or_neutral_etc1_with_protection(lm_u8, enforce_mean_r_ge_g_ge_b=True)
    else:
        r_v = ao_base * 1.012 * 255.0
        g_v = ao_base * 0.996 * 255.0
        b_v = ao_base * 0.972 * 255.0
        lm_u8 = ecs.clamp_charcoal_warm_rgb(np.clip(np.round(np.stack([r_v, g_v, b_v], axis=-1)), 0, 255).astype(np.uint8))
        etc_bytes, dec_rgb, _ = encode_warm_or_neutral_etc1_with_protection(lm_u8, enforce_mean_r_ge_g_ge_b=True)

    assert len(etc_bytes) == 8192, f"Lightmap ETC_RGB4 size must be 8,192 B, got {len(etc_bytes)} B!"
    dec_rgba = np.dstack([dec_rgb, np.full((h, w), 255, dtype=np.uint8)])
    hsv_lm = vg.scan_rgba_array_hsv(dec_rgba)
    assert hsv_lm["purple_magenta_ratio"] == 0.0 and hsv_lm["cyan_neon_ratio"] == 0.0, (
        f"Forbidden HSV in Map {map_no} Lightmap: {hsv_lm}"
    )
    mean_norm = [round(float(x) / 255.0, 4) for x in dec_rgb.mean(axis=(0, 1))]
    mean_lum = round(0.299 * mean_norm[0] + 0.587 * mean_norm[1] + 0.114 * mean_norm[2], 4)
    assert 0.42 <= mean_lum <= 0.52, f"Map {map_no} Lightmap mean AO {mean_lum} outside [0.42..0.52]!"

    return etc_bytes, {
        "map": map_no,
        "bytes": len(etc_bytes),
        "mean_rgb_01": mean_norm,
        "mean_ao_01": mean_lum,
        "purple_magenta_ratio": hsv_lm["purple_magenta_ratio"],
        "cyan_neon_ratio": hsv_lm["cyan_neon_ratio"],
    }


def _set_material_color_prop(mat_tt: dict, prop_name: str, rgba_01: tuple[float, float, float, float]) -> None:
    col_dict = {"r": float(rgba_01[0]), "g": float(rgba_01[1]), "b": float(rgba_01[2]), "a": float(rgba_01[3])}
    colors = mat_tt["m_SavedProperties"]["m_Colors"]
    for idx, (k, _v) in enumerate(colors):
        if k.get("name") == prop_name:
            colors[idx] = (k, col_dict)
            return
    colors.append(({"name": prop_name}, col_dict))


# =============================================================================
# 5. Primary Wave-1/Wave-2 Entrypoint (`apply_exotic_biomes_26_35`)
# =============================================================================

def apply_exotic_biomes_26_35(
    obb_dir: Path,
    apk_dir: Path,
    vanilla: VanillaArchiveReader | None = None,
) -> dict[str, Any]:
    """Apply all Faz 5 UZM-C Exotic Battle Biome transformations across `Map 26–35`
    (`sharedassets34.assets` .. `sharedassets43.assets` + `edd843ca667ba554d848c9f09586fe1c`).
    """
    obb_data = _resolve_data_dir(obb_dir)
    apk_data = _resolve_data_dir(apk_dir)
    if vanilla is None:
        vanilla = VanillaArchiveReader()

    uv_db = extract_exotic_model_uv_database(obb_data, apk_data, vanilla)
    prot_masks = uzma._build_shared_atlas_protection_masks(vanilla)

    live_envs: dict[str, Any] = {}
    live_sfs: dict[str, Any] = {}
    for fn in sorted(OWNED_CONTAINERS):
        raw_bytes = (obb_data / fn).read_bytes()
        env = UnityPy.load(raw_bytes)
        live_envs[fn] = env
        live_sfs[fn] = list(env.files.values())[0]

    etc1_reports: dict[str, dict[str, Any]] = {}
    rgba_reports: dict[str, dict[str, Any]] = {}
    material_reports: dict[str, dict[str, Any]] = {}
    lightmap_reports: dict[str, dict[str, Any]] = {}
    tactical_metrics: dict[str, Any] = {}

    def _write_rgba_verified(fn: str, pid: int, arr_rgba: np.ndarray, name: str) -> None:
        _assert_owned_container(fn)
        hsv = vg.scan_rgba_array_hsv(arr_rgba)
        assert hsv["purple_magenta_ratio"] == 0.0 and hsv["cyan_neon_ratio"] == 0.0, (
            f"Forbidden HSV in RGBA32 {name} ({fn}:{pid}): {hsv}"
        )
        assert hsv["pma_zero_alpha_glow_pixels"] == 0, (
            f"Non-zero RGB on alpha==0 pixels in {name}: {hsv}"
        )
        write_tex2d_typetree(live_sfs[fn].objects[pid], arr_rgba, TextureFormat.RGBA32, name=name)
        rgba_reports[f"{fn}:{pid}:{name}"] = {
            "size": f"{arr_rgba.shape[1]}x{arr_rgba.shape[0]}",
            **hsv,
        }

    # -------------------------------------------------------------------------
    # Cluster 1 — `Map 26–27` (`sa34`, `sa35`, `Atlas26`)
    # -------------------------------------------------------------------------
    van_26_27 = vanilla.load_vanilla_texture_rgba("OBB", "sharedassets34.assets", 7)
    live_etc_26_27 = bytes(live_sfs["sharedassets34.assets"].objects[7].read_typetree()["image data"])
    rgb_26_27 = synthesize_cluster1_26_27_atlas(van_26_27, uv_db, is_atlas26_512=False)
    etc_26_27, _, rep_26_27 = encode_warm_or_neutral_etc1_with_protection(
        rgb_26_27,
        live_etc_bytes=live_etc_26_27,
        prot_mask_4x4=prot_masks[("sharedassets34.assets", 7)],
        enforce_mean_r_ge_g_ge_b=True,
    )
    _save_raw_etc1_to_obj(live_sfs["sharedassets34.assets"].objects[7], etc_26_27, 1024, 1024, "26_27_1024")
    etc1_reports["26_27_1024"] = rep_26_27

    van_at26 = vanilla.load_vanilla_texture_rgba("OBB", ATLAS26_GUID, ATLAS26_PID)
    rgb_at26 = synthesize_cluster1_26_27_atlas(van_at26, uv_db, is_atlas26_512=True)
    etc_at26, _, rep_at26 = encode_warm_or_neutral_etc1_with_protection(rgb_at26, enforce_mean_r_ge_g_ge_b=True)
    _save_raw_etc1_to_obj(live_sfs[ATLAS26_GUID].objects[ATLAS26_PID], etc_at26, 512, 512, "Atlas26")
    etc1_reports["Atlas26"] = rep_at26

    van_mp26 = vanilla.load_vanilla_texture_rgba("OBB", "sharedassets34.assets", 13)
    rgb_mp26 = synthesize_moving_platform26_rgb(van_mp26)
    etc_mp26, _, rep_mp26 = encode_warm_or_neutral_etc1_with_protection(rgb_mp26, enforce_mean_r_ge_g_ge_b=True)
    _save_raw_etc1_to_obj(live_sfs["sharedassets34.assets"].objects[13], etc_mp26, 256, 256, "MovingPlatform26")
    etc1_reports["MovingPlatform26"] = rep_mp26

    _write_rgba_verified("sharedassets34.assets", 11, synthesize_skulleye_rgba(64), "SkullEye")
    mt_skull = live_sfs["sharedassets34.assets"].objects[2].read_typetree()
    _set_material_color_prop(mt_skull, "_Color", (1.0, 0.92, 0.78, 1.0))
    _set_material_color_prop(mt_skull, "_TintColor", (0.96, 0.58, 0.20, 0.75))
    live_sfs["sharedassets34.assets"].objects[2].save_typetree(mt_skull)
    material_reports["SkullEye_sa34_2"] = {"_TintColor": "#F59433"}

    mt_w26 = live_sfs["sharedassets34.assets"].objects[4].read_typetree()
    _set_material_color_prop(mt_w26, "_RefrColor", (88.0 / 255.0, 93.0 / 255.0, 104.0 / 255.0, 1.0))
    _set_material_color_prop(mt_w26, "_HorizonColor", (58.0 / 255.0, 62.0 / 255.0, 71.0 / 255.0, 1.0))
    live_sfs["sharedassets34.assets"].objects[4].save_typetree(mt_w26)
    material_reports["Daylight_Water26_sa34_4"] = {"_RefrColor": "#585D68", "_HorizonColor": "#3A3E47"}
    _write_rgba_verified(
        "sharedassets34.assets",
        9,
        synthesize_gradient_32x4_rgba("#3A3E47", "#8A93A0", "#C9C5BC", alpha_left=210, alpha_right=128),
        "oceangradient4",
    )

    # -------------------------------------------------------------------------
    # Cluster 2 — `Map 28–29` (`sa36`, `sa37`)
    # -------------------------------------------------------------------------
    van_28_29 = vanilla.load_vanilla_texture_rgba("OBB", "sharedassets36.assets", 10)
    live_etc_28_29 = bytes(live_sfs["sharedassets36.assets"].objects[10].read_typetree()["image data"])
    rgb_28_29 = synthesize_cluster2_28_29_atlas(van_28_29, uv_db)
    etc_28_29, _, rep_28_29 = encode_warm_or_neutral_etc1_with_protection(
        rgb_28_29,
        live_etc_bytes=live_etc_28_29,
        prot_mask_4x4=prot_masks[("sharedassets36.assets", 10)],
        enforce_mean_r_ge_g_ge_b=True,
    )
    _save_raw_etc1_to_obj(live_sfs["sharedassets36.assets"].objects[10], etc_28_29, 1024, 1024, "28_29_1024")
    etc1_reports["28_29_1024"] = rep_28_29

    _write_rgba_verified("sharedassets36.assets", 6, synthesize_soapbubble_rgba(32), "soapbubble")
    mt_sb = live_sfs["sharedassets36.assets"].objects[4].read_typetree()
    _set_material_color_prop(mt_sb, "_Color", (0.86, 0.89, 0.93, 0.78))
    live_sfs["sharedassets36.assets"].objects[4].save_typetree(mt_sb)
    material_reports["SoapBubble_sa36_4"] = {"_Color": "#DCE3ED"}

    # -------------------------------------------------------------------------
    # Cluster 3 — `Map 30–32` (`sa38`, `sa39`, `sa40`)
    # -------------------------------------------------------------------------
    van_30_31 = vanilla.load_vanilla_texture_rgba("OBB", "sharedassets38.assets", 15)
    live_etc_30_31 = bytes(live_sfs["sharedassets38.assets"].objects[15].read_typetree()["image data"])
    rgb_30_31 = synthesize_cluster3_30_31_atlas(van_30_31, uv_db)
    etc_30_31, _, rep_30_31 = encode_warm_or_neutral_etc1_with_protection(
        rgb_30_31,
        live_etc_bytes=live_etc_30_31,
        prot_mask_4x4=prot_masks[("sharedassets38.assets", 15)],
        enforce_mean_r_ge_g_ge_b=True,
    )
    _save_raw_etc1_to_obj(live_sfs["sharedassets38.assets"].objects[15], etc_30_31, 1024, 1024, "30_31_1024")
    etc1_reports["30_31_1024"] = rep_30_31

    van_32 = vanilla.load_vanilla_texture_rgba("OBB", "sharedassets40.assets", 9)
    live_etc_32 = bytes(live_sfs["sharedassets40.assets"].objects[9].read_typetree()["image data"])
    rgb_32, m_32_hiero = synthesize_cluster3_32_atlas(van_32, uv_db)
    etc_32, dec_32, rep_32 = encode_warm_or_neutral_etc1_with_protection(
        rgb_32,
        live_etc_bytes=live_etc_32,
        prot_mask_4x4=prot_masks[("sharedassets40.assets", 9)],
        enforce_mean_r_ge_g_ge_b=True,
    )
    hiero_eval_mask = m_32_hiero & (~prot_masks[("sharedassets40.assets", 9)])
    max_hiero_u8 = int(dec_32[hiero_eval_mask].max())
    min_wcag_32 = _wcag_contrast_vs_solar_ivory(dec_32[hiero_eval_mask])
    assert max_hiero_u8 <= 72, f"Map 32 hieroglyph luminance cap exceeded after ETC1: {max_hiero_u8}/255 > 72!"
    assert min_wcag_32 >= 10.0, f"Map 32 PathSwitcher contrast {min_wcag_32:.2f}:1 < 10.0:1!"
    tactical_metrics["map32_hieroglyph_max_u8"] = max_hiero_u8
    tactical_metrics["map32_hieroglyph_max_01"] = round(max_hiero_u8 / 255.0, 4)
    tactical_metrics["map32_pathswitcher_min_wcag_contrast"] = round(min_wcag_32, 2)
    _save_raw_etc1_to_obj(live_sfs["sharedassets40.assets"].objects[9], etc_32, 1024, 1024, "32_1024")
    etc1_reports["32_1024"] = rep_32

    for d_fn, d_pid, d_name, exp_wh in (
        ("sharedassets38.assets", 10, "Camel", (256, 256)),
        ("sharedassets38.assets", 17, "ArabianHouse", (256, 256)),
        ("sharedassets38.assets", 18, "scorpion", (256, 256)),
        ("sharedassets39.assets", 7, "EgyptPoint4", (256, 256)),
        ("sharedassets39.assets", 9, "Pyramid_texture", (512, 512)),
    ):
        van_d = vanilla.load_vanilla_texture_rgba("OBB", d_fn, d_pid)
        assert (van_d.shape[1], van_d.shape[0]) == exp_wh
        rgb_d = synthesize_desert_standalone_etc1_rgb(van_d, d_name)
        etc_d, _, rep_d = encode_warm_or_neutral_etc1_with_protection(rgb_d, enforce_mean_r_ge_g_ge_b=True)
        _save_raw_etc1_to_obj(live_sfs[d_fn].objects[d_pid], etc_d, exp_wh[0], exp_wh[1], d_name)
        etc1_reports[d_name] = rep_d

    _write_rgba_verified("sharedassets38.assets", 11, synthesize_flame_e_rgba(32), "flameE")
    mt_fl = live_sfs["sharedassets38.assets"].objects[3].read_typetree()
    _set_material_color_prop(mt_fl, "_Color", (1.0, 0.96, 0.88, 1.0))
    _set_material_color_prop(mt_fl, "_TintColor", (0.65, 0.50, 0.32, 0.65))
    live_sfs["sharedassets38.assets"].objects[3].save_typetree(mt_fl)
    material_reports["FlameE_sa38_3"] = {"_TintColor": "#A68052"}

    mt_w30 = live_sfs["sharedassets38.assets"].objects[5].read_typetree()
    _set_material_color_prop(mt_w30, "_RefrColor", (20.0 / 255.0, 22.0 / 255.0, 25.0 / 255.0, 1.0))
    _set_material_color_prop(mt_w30, "_HorizonColor", (42.0 / 255.0, 46.0 / 255.0, 52.0 / 255.0, 1.0))
    live_sfs["sharedassets38.assets"].objects[5].save_typetree(mt_w30)
    material_reports["Daylight_Water30_sa38_5"] = {"_RefrColor": "#141619", "_HorizonColor": "#2A2E34"}

    van_foam = vanilla.load_vanilla_texture_rgba("OBB", "sharedassets38.assets", 13)
    etc_foam, _, rep_foam = encode_warm_or_neutral_etc1_with_protection(synthesize_simple_foam_rgb(van_foam), enforce_mean_r_ge_g_ge_b=True)
    _save_raw_etc1_to_obj(live_sfs["sharedassets38.assets"].objects[13], etc_foam, 32, 32, "SimpleFoam")
    etc1_reports["SimpleFoam"] = rep_foam

    _write_rgba_verified(
        "sharedassets38.assets",
        20,
        synthesize_gradient_32x4_rgba("#141619", "#1F2227", "#2A2E34", alpha_left=220, alpha_right=148),
        "oceangradient2",
    )

    mt_w32 = live_sfs["sharedassets40.assets"].objects[3].read_typetree()
    _set_material_color_prop(mt_w32, "_RefrColor", (20.0 / 255.0, 22.0 / 255.0, 25.0 / 255.0, 1.0))
    _set_material_color_prop(mt_w32, "_HorizonColor", (42.0 / 255.0, 46.0 / 255.0, 52.0 / 255.0, 1.0))
    live_sfs["sharedassets40.assets"].objects[3].save_typetree(mt_w32)
    material_reports["Daylight_Water32_sa40_3"] = {"_RefrColor": "#141619", "_HorizonColor": "#2A2E34"}

    _write_rgba_verified(
        "sharedassets40.assets",
        7,
        synthesize_gradient_32x4_rgba("#141619", "#1F2227", "#2A2E34", alpha_left=224, alpha_right=156),
        "nightgradient",
    )

    # -------------------------------------------------------------------------
    # Cluster 4 — `Map 33` (`sa41`)
    # -------------------------------------------------------------------------
    van_33 = vanilla.load_vanilla_texture_rgba("OBB", "sharedassets41.assets", 7)
    rgb_33, m_check_33 = synthesize_cluster4_33_atlas(van_33, uv_db)
    etc_33, dec_33, rep_33 = encode_warm_or_neutral_etc1_with_protection(rgb_33, enforce_mean_r_ge_g_ge_b=True)
    chk_v = dec_33[m_check_33].max(axis=-1)
    chk_min_pct = round(100.0 * float(chk_v.min()) / 255.0, 2)
    chk_max_pct = round(100.0 * float(chk_v.max()) / 255.0, 2)
    assert 6.0 <= chk_min_pct and chk_max_pct <= 19.0, (
        f"Map 33 chekerboard V% [{chk_min_pct}%, {chk_max_pct}%] outside [6%..19% V]!"
    )
    tactical_metrics["map33_checkerboard_v_pct_range"] = [chk_min_pct, chk_max_pct]
    _save_raw_etc1_to_obj(live_sfs["sharedassets41.assets"].objects[7], etc_33, 1024, 1024, "33_1024")
    etc1_reports["33_1024"] = rep_33

    # -------------------------------------------------------------------------
    # Cluster 5 — `Map 34` (`sa42` — ZERO PURPLE NEON Moon-Steel `R < G < B`!)
    # -------------------------------------------------------------------------
    van_34 = vanilla.load_vanilla_texture_rgba("OBB", "sharedassets42.assets", 9)
    rgb_34 = synthesize_cluster5_34_moon_steel_atlas(van_34, uv_db)
    etc_34, _, rep_34 = encode_moon_steel_etc1_verified(rgb_34, hue_min=208.0, hue_max=222.0, sat_max=0.28)
    _save_raw_etc1_to_obj(live_sfs["sharedassets42.assets"].objects[9], etc_34, 1024, 1024, "34_1024")
    etc1_reports["34_1024"] = rep_34
    tactical_metrics["map34_moon_steel"] = rep_34

    _write_rgba_verified("sharedassets42.assets", 6, synthesize_sota_hex_basalt_rgba(64), "AcidSplatDarker")

    # -------------------------------------------------------------------------
    # Cluster 6 — `Map 35` (`sa43` — Final Battle + `sa43:21` `metaballstone` UV + `IceBlockWhite`)
    # -------------------------------------------------------------------------
    van_35 = vanilla.load_vanilla_texture_rgba("OBB", "sharedassets43.assets", 6)
    rgb_35, m_path_35 = synthesize_cluster6_35_final_arena_atlas(van_35, uv_db)
    etc_35, dec_35, rep_35 = encode_warm_or_neutral_etc1_with_protection(rgb_35, enforce_mean_r_ge_g_ge_b=True)
    path_v = dec_35[m_path_35].max(axis=-1)
    path_min_pct = round(100.0 * float(path_v.min()) / 255.0, 2)
    path_max_pct = round(100.0 * float(path_v.max()) / 255.0, 2)
    assert 11.0 <= path_min_pct and path_max_pct <= 20.0, (
        f"Map 35 path bridge V% [{path_min_pct}%, {path_max_pct}%] outside [11%..20% V]!"
    )
    tactical_metrics["map35_path_v_pct_range"] = [path_min_pct, path_max_pct]
    tactical_metrics["map35_path_wcag_vs_solar_ivory"] = round(_wcag_contrast_vs_solar_ivory(dec_35[m_path_35]), 2)
    _save_raw_etc1_to_obj(live_sfs["sharedassets43.assets"].objects[6], etc_35, 1024, 1024, "35_1024")
    etc1_reports["35_1024"] = rep_35

    mt_ibw = live_sfs["sharedassets43.assets"].objects[3].read_typetree()
    _set_material_color_prop(mt_ibw, "_Color", (0.80, 0.84, 0.88, 0.62))
    _set_material_color_prop(mt_ibw, "_TintColor", (0.435, 0.463, 0.505, 0.30))
    live_sfs["sharedassets43.assets"].objects[3].save_typetree(mt_ibw)
    material_reports["IceBlockWhite_sa43_3"] = {
        "_Color": [0.80, 0.84, 0.88, 0.62],
        "_TintColor": [0.435, 0.463, 0.505, 0.30],
    }

    # -------------------------------------------------------------------------
    # Section 3 — Exotic Scenes `Lightmap*` (`sa34..43`, `128x128 ETC_RGB4` `8,192 B` DoubleLDR)
    # -------------------------------------------------------------------------
    for map_no, lm_fn, lm_pid, lm_name in EXOTIC_LIGHTMAPS:
        van_lm = vanilla.load_vanilla_texture_rgba("OBB", lm_fn, lm_pid)
        etc_lm, rep_lm = synthesize_exotic_lightmap_etc1(van_lm, map_no=map_no)
        _save_raw_etc1_to_obj(live_sfs[lm_fn].objects[lm_pid], etc_lm, 128, 128, lm_name)
        lightmap_reports[f"{lm_fn}:{lm_pid}:{lm_name}"] = rep_lm

    # -------------------------------------------------------------------------
    # Save ONLY Owned Containers (`sharedassets34..43.assets` + `Atlas26`)
    # -------------------------------------------------------------------------
    written_containers: list[str] = []
    for fn in sorted(OWNED_CONTAINERS):
        _assert_owned_container(fn)
        (obb_data / fn).write_bytes(live_sfs[fn].save())
        written_containers.append(fn)

    return {
        "specialist": "UZM-C",
        "exotic_models_mapped": len(uv_db["exotic_120_keys"]),
        "metaballstone_sa43_21_mapped": True,
        "written_containers": written_containers,
        "etc1_textures": etc1_reports,
        "rgba32_textures": rgba_reports,
        "materials": material_reports,
        "lightmaps": lightmap_reports,
        "tactical_metrics": tactical_metrics,
    }


# =============================================================================
# 6. Comprehensive Gate Verifier (`verify_exotic_biomes_26_35`) & `/tmp/uzm_c_test/` Runner
# =============================================================================

def verify_exotic_biomes_26_35(
    obb_dir: Path,
    apk_dir: Path,
    vanilla: VanillaArchiveReader | None = None,
    pre_faz5_boss_snapshots: dict[tuple[str, int], np.ndarray] | None = None,
) -> dict[str, Any]:
    """Back-decode EVERY `ETC_RGB4` and `RGBA32` texture in `sharedassets34..43.assets` + `Atlas26`
    via `texture2ddecoder` / `ecs.decode_unity_tex2d_rgba_topdown` and assert:
      1. `verify_gates.scan_rgba_array_hsv` == `0.000000` purple & `0.000000` cyan on ALL modified/exotic textures (`34_1024` included!).
      2. `34_1024` pixels strictly satisfy `R < G < B`, `hue in [208..222°]`, and visible `sat <= 0.28`.
      3. Faz 3 Boss protection masks (`_build_shared_atlas_protection_masks`) 100% bit-identical (`0` diff px).
      4. All `20` `map_level26..35` / `map_level26_1..35_1` splat control masks + `sa38:21` `smallWavesMap` +
         `sa43:21` `MetaballStone` mesh raw bytes are 100% MD5-identical to vanilla!
    """
    obb_data = _resolve_data_dir(obb_dir)
    _ = _resolve_data_dir(apk_dir)
    if vanilla is None:
        vanilla = VanillaArchiveReader()

    splat_set = {(fn, pid) for fn, pid, _ in SPLAT_CONTROL_MASKS}
    untouched_set = splat_set | {(fn, pid) for fn, pid, _ in UNTOUCHED_EXTRA_OBJECTS}

    splat_md5_verified = 0
    for fn, pid, label in SPLAT_CONTROL_MASKS + UNTOUCHED_EXTRA_OBJECTS:
        v_sf = list(UnityPy.load(vanilla.read_asset_bytes("OBB", fn)).files.values())[0]
        l_sf = list(UnityPy.load((obb_data / fn).read_bytes()).files.values())[0]
        v_md5 = hashlib.md5(v_sf.objects[pid].get_raw_data()).hexdigest()
        l_md5 = hashlib.md5(l_sf.objects[pid].get_raw_data()).hexdigest()
        assert v_md5 == l_md5, f"LOCK VIOLATION: {label} ({fn}:{pid}) modified! {v_md5} != {l_md5}"
        if (fn, pid) in splat_set:
            splat_md5_verified += 1

    hsv_checked = 0
    max_purple = 0.0
    max_cyan = 0.0
    lightmap_checked = 0

    for fn in sorted(OWNED_CONTAINERS):
        sf = list(UnityPy.load((obb_data / fn).read_bytes()).files.values())[0]
        for pid, obj in sorted(sf.objects.items()):
            if obj.type.name != "Texture2D" or (fn, pid) in untouched_set:
                continue
            tt = obj.read_typetree()
            nm = tt["m_Name"]
            rgba = ecs.decode_unity_tex2d_rgba_topdown(tt)
            hsv = vg.scan_rgba_array_hsv(rgba)
            assert hsv["purple_magenta_ratio"] == 0.0, f"Purple neon in {fn}:{pid} ({nm}): {hsv}"
            assert hsv["cyan_neon_ratio"] == 0.0, f"Cyan neon in {fn}:{pid} ({nm}): {hsv}"
            max_purple = max(max_purple, hsv["purple_magenta_ratio"])
            max_cyan = max(max_cyan, hsv["cyan_neon_ratio"])
            hsv_checked += 1

            if nm.lower().startswith("lightmap"):
                assert int(tt["m_TextureFormat"]) == int(TextureFormat.ETC_RGB4), f"{fn}:{pid} {nm} not ETC_RGB4!"
                assert int(tt["m_CompleteImageSize"]) == 8192 and len(bytes(tt["image data"])) == 8192, (
                    f"{fn}:{pid} {nm} size != 8192 B!"
                )
                assert tt["m_MipMap"] is False and tt["m_IsReadable"] is False
                lightmap_checked += 1

    sf42 = list(UnityPy.load((obb_data / "sharedassets42.assets").read_bytes()).files.values())[0]
    rgba_34 = ecs.decode_unity_tex2d_rgba_topdown(sf42.objects[9].read_typetree())
    hdeg_34, sat_34, val_34 = _compute_hsv_arrays(rgba_34)
    vis_34 = val_34 > 0.15
    assert bool(np.all((rgba_34[..., 0] < rgba_34[..., 1]) & (rgba_34[..., 1] < rgba_34[..., 2])))
    assert float(hdeg_34[vis_34].min()) >= 208.0 - 1e-3 and float(hdeg_34[vis_34].max()) <= 222.0 + 1e-3
    assert float(sat_34[vis_34].max()) <= 0.28 + 1e-4

    prot_masks = uzma._build_shared_atlas_protection_masks(vanilla)
    boss_prot_verified: dict[str, int] = {}
    if pre_faz5_boss_snapshots is not None:
        for (fn, pid), pmask in sorted(prot_masks.items()):
            if fn in OWNED_CONTAINERS:
                sf_p = list(UnityPy.load((obb_data / fn).read_bytes()).files.values())[0]
                post_rgba = ecs.decode_unity_tex2d_rgba_topdown(sf_p.objects[pid].read_typetree())
                pre_rgb = pre_faz5_boss_snapshots[(fn, pid)]
                diff_px = int((post_rgba[pmask, :3] != pre_rgb[pmask]).any(axis=-1).sum())
                assert diff_px == 0, f"Faz 3 Boss mask corrupted on {fn}:{pid} ({diff_px} changed pixels)!"
                boss_prot_verified[f"{fn}:{pid}"] = int(pmask.sum())

    return {
        "status": "PASS",
        "textures_hsv_verified": hsv_checked,
        "max_purple_magenta_ratio": max_purple,
        "max_cyan_neon_ratio": max_cyan,
        "lightmaps_etc1_8192b_verified": lightmap_checked,
        "splat_control_masks_md5_identical": splat_md5_verified,
        "boss_protected_pixels_zero_diff": boss_prot_verified,
    }


def _run_isolated_tmp_self_test() -> dict[str, Any]:
    """Extract `_build/faz4_release` into `/tmp/uzm_c_test/`, run `apply_exotic_biomes_26_35` +
    `verify_exotic_biomes_26_35` (plus idempotency second pass), and cleanly remove `/tmp/uzm_c_test/`!
    """
    tmp_root = Path("/tmp/uzm_c_test")
    if tmp_root.exists():
        shutil.rmtree(tmp_root)

    rel_dir = REPO_ROOT / "_build" / "faz4_release"
    faz4_obb = rel_dir / "main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb"
    faz4_apk = rel_dir / "FirstWoodWar_2.4_eclipse_faz4.apk"
    assert faz4_obb.is_file() and faz4_apk.is_file(), f"Missing Faz 4 release archive in {rel_dir}!"

    try:
        tmp_obb_merged = tmp_root / "obb_merged"
        tmp_apk_data = tmp_root / "apk_data" / "assets" / "bin" / "Data"
        tmp_apk_data.mkdir(parents=True, exist_ok=True)
        obbp.extract_and_merge_obb(faz4_obb, tmp_obb_merged, tmp_root / "layout.json")
        with zipfile.ZipFile(faz4_apk, "r") as za:
            (tmp_apk_data / "mainData").write_bytes(za.read("assets/bin/Data/mainData"))

        tmp_obb_data = tmp_obb_merged / "assets" / "bin" / "Data"
        vanilla = VanillaArchiveReader()

        unowned_before: dict[str, str] = {}
        for p in sorted(tmp_obb_data.iterdir()):
            if p.is_file() and p.name not in OWNED_CONTAINERS:
                unowned_before[p.name] = hashlib.md5(p.read_bytes()).hexdigest()
        md_md5_before = hashlib.md5((tmp_apk_data / "mainData").read_bytes()).hexdigest()

        prot_masks = uzma._build_shared_atlas_protection_masks(vanilla)
        boss_snaps: dict[tuple[str, int], np.ndarray] = {}
        for (fn, pid) in prot_masks:
            if fn in OWNED_CONTAINERS:
                sf_pre = list(UnityPy.load((tmp_obb_data / fn).read_bytes()).files.values())[0]
                boss_snaps[(fn, pid)] = ecs.decode_unity_tex2d_rgba_topdown(sf_pre.objects[pid].read_typetree())[..., :3].copy()

        apply_rep = apply_exotic_biomes_26_35(tmp_obb_data, tmp_apk_data, vanilla)
        ver_rep = verify_exotic_biomes_26_35(tmp_obb_data, tmp_apk_data, vanilla, pre_faz5_boss_snapshots=boss_snaps)

        apply_exotic_biomes_26_35(tmp_obb_data, tmp_apk_data, vanilla)
        ver_rep_2 = verify_exotic_biomes_26_35(tmp_obb_data, tmp_apk_data, vanilla, pre_faz5_boss_snapshots=boss_snaps)

        for fn_u, h_before in unowned_before.items():
            h_after = hashlib.md5((tmp_obb_data / fn_u).read_bytes()).hexdigest()
            assert h_before == h_after, f"Unowned container {fn_u} modified during UZM-C test!"
        assert hashlib.md5((tmp_apk_data / "mainData").read_bytes()).hexdigest() == md_md5_before, "mainData modified!"

        return {
            "apply_summary": apply_rep,
            "verification": ver_rep,
            "idempotent_pass_2": ver_rep_2["status"],
        }
    finally:
        if tmp_root.exists():
            shutil.rmtree(tmp_root)


def main() -> None:
    ap = argparse.ArgumentParser(description="Faz 5 UZM-C Exotic Battle Biomes (`Map 26–35`) Specialist")
    ap.add_argument("--self-test", action="store_true", help="Run full isolated verification on `/tmp/uzm_c_test/`")
    ap.add_argument("--obb-dir", type=Path, help="Target OBB Data directory")
    ap.add_argument("--apk-dir", type=Path, help="Target APK Data directory")
    args = ap.parse_args()

    if args.self_test:
        rep = _run_isolated_tmp_self_test()
        print(json.dumps(rep, indent=2, ensure_ascii=False))
    elif args.obb_dir and args.apk_dir:
        rep = apply_exotic_biomes_26_35(args.obb_dir, args.apk_dir, VanillaArchiveReader())
        print(json.dumps(rep, indent=2, ensure_ascii=False))
    else:
        ap.error("Specify `--self-test` or both `--obb-dir` and `--apk-dir`.")


if __name__ == "__main__":
    main()
