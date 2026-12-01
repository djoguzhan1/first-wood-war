#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — Faz 5 Wave 1 UZM-A Specialist Module:
Campaign World Map (`menu.unity` / `sharedassets7.assets`, `Pafta 01` Pond Diamond-Ring Eclipse Reflection,
`MenuMapIcons`, `tree`, `PurpleDarknessDots`), Classic Maps `Map 1–25` (`25` `T4M` Splats in `%10–25 V`,
`25` `LightmapFar-0` in `sharedassets9..33`), `3 + 10` Classic Shared Atlases + `31` Scene Props + `6` Particle/LUTs,
Classic `FX-Water` System (`3` Textures + `7` `Daylight Water*` Materials), and `35` Campaign Map Preview Cards (`data/interface/mapsimages/1..35`, `RGB24`).

Strict Wave-1 Isolation & Zero-Collision Contract:
  - Single owned file: `tools/pipeline/faz5_worldmap_classic_specialist.py`.
  - Primary entrypoint called by `LİDER-0` in Wave 2:
      `apply_worldmap_and_classic_maps(obb_dir: Path, apk_dir: Path, vanilla: VanillaArchiveReader) -> dict`
  - ALWAYS reads live containers from `(obb_data / fn).read_bytes()` so Faz 1–4 outputs (`sa9:501..603`,
    `sa9:17`, `sa9:27`, `sa9:31`, `sa15:9` `LohNess`, `sa8:4/6`, Boss & `WorkerTree` UV islands) remain 100% intact.
  - ZERO touch to `sharedassets34.assets` .. `sharedassets43.assets` (owned by `UZM-C`), `_Control` / `_Control2`
    `ATC_RGBA8` splat weight masks, or `Waterbump` / `waterBump` normal maps (`sa13:10`, `sa14:12`, `sa33:7`).
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import shutil
import sys
import zipfile
from pathlib import Path
from typing import Any, Final

import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, distance_transform_edt, gaussian_filter
import UnityPy
from UnityPy.enums import TextureFormat

REPO_ROOT: Final[Path] = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.pipeline import etc1_codec_specialist as ecs
from tools.pipeline import faz1_ui_font_builder as f1
from tools.pipeline import faz4_castles_towers_villages_specialist as uzma4
from tools.pipeline import obb_pipeline as obbp
from tools.pipeline import verify_gates as vgates
from tools.pipeline.faz2_hud_windows_builder import VanillaArchiveReader
from tools.pipeline.faz3_units_bosses_builder import (
    parse_unity_mesh_obj,
    rasterize_uv_masks,
    write_tex2d_typetree,
)


# =============================================================================
# 1. Canonical Faz 5 UZM-A Asset Registries & Boundary Locks
# =============================================================================

WORLDMAP_SLICE_SPECS: Final[tuple[tuple[str, int, int], ...]] = (
    # (name, tex_pid in sharedassets7.assets, mat_pid in sharedassets7.assets)
    ("map1", 33, 17),
    ("map2", 30, 18),
    ("map3", 38, 19),
    ("map4", 32, 20),
    ("map5", 39, 21),
    ("map6", 46, 22),
)

MENUMAPICONS_TEX_PID: Final[int] = 45
MENUMAPICONS_GO_PID: Final[int] = 56
TREE_TEX_PID: Final[int] = 28
TREE_GO_PID: Final[int] = 69
PURPLE_DOTS_TEX_PID: Final[int] = 40
PURPLE_DOTS_MAT_PID: Final[int] = 3

# Exact 25 T4M terrain/road splat textures across Map 1–25 (`128x128` -> `ETC_RGB4`, `%10–25 V` law)
# Schema: (container, path_id, expected_name, kind: "road" | "ground")
T4M_25_SPLAT_SPECS: Final[tuple[tuple[str, int, str, str], ...]] = (
    # sharedassets9.assets (5)
    ("sharedassets9.assets", 32, "road 4", "road"),
    ("sharedassets9.assets", 30, "Ground_254", "ground"),
    ("sharedassets9.assets", 22, "Ground_154", "ground"),
    ("sharedassets9.assets", 24, "Ground_454", "ground"),
    ("sharedassets9.assets", 21, "Ground_354", "ground"),
    # sharedassets16.assets (5)
    ("sharedassets16.assets", 11, "road 4d", "road"),
    ("sharedassets16.assets", 19, "Ground254d", "ground"),
    ("sharedassets16.assets", 14, "Ground154d", "ground"),
    ("sharedassets16.assets", 17, "Ground454d", "ground"),
    ("sharedassets16.assets", 15, "Ground354d", "ground"),
    # sharedassets19.assets (5)
    ("sharedassets19.assets", 10, "road 4o", "road"),
    ("sharedassets19.assets", 11, "Ground254o", "ground"),
    ("sharedassets19.assets", 8, "Ground154o", "ground"),
    ("sharedassets19.assets", 7, "Ground454o", "ground"),
    ("sharedassets19.assets", 13, "Ground354o", "ground"),
    # sharedassets24.assets (5)
    ("sharedassets24.assets", 7, "road 4S", "road"),
    ("sharedassets24.assets", 5, "Ground_14s", "ground"),
    ("sharedassets24.assets", 13, "sand1", "ground"),
    ("sharedassets24.assets", 9, "sand", "ground"),
    ("sharedassets24.assets", 8, "send5", "ground"),
    # sharedassets27.assets (5)
    ("sharedassets27.assets", 8, "road 4c", "road"),
    ("sharedassets27.assets", 11, "Ground_14c", "ground"),
    ("sharedassets27.assets", 10, "sand1c", "ground"),
    ("sharedassets27.assets", 5, "sandc", "ground"),
    ("sharedassets27.assets", 6, "send5c", "ground"),
)

# Classic Lightmap containers strictly bounded to `sharedassets9.assets` .. `sharedassets33.assets`
# (`sharedassets34.assets` .. `sharedassets43.assets` belong to UZM-C and MUST NEVER BE TOUCHED!)
CLASSIC_LIGHTMAP_CONTAINERS: Final[tuple[str, ...]] = tuple(
    f"sharedassets{idx}.assets" for idx in range(9, 34)
)
FORBIDDEN_UZMC_CONTAINERS: Final[tuple[str, ...]] = tuple(
    f"sharedassets{idx}.assets" for idx in range(34, 44)
)

# 3 Classic Shared SandAtlases converted to `ETC_RGB4` (`RGBA` byte order)
CLASSIC_NEW_SAND_ATLASES: Final[tuple[tuple[str, str, int], ...]] = (
    ("SandAtlas_16_17_18", "sharedassets24.assets", 10),
    ("SandAtlas_23_24", "sharedassets31.assets", 8),
    ("SandAtlas_25", "sharedassets33.assets", 10),
)

# 10 Faz 3/4 Classic Shared Environment Atlases audited & clamped outside Boss/WorkerTree 4x4 masks
CLASSIC_AUDITED_SHARED_ATLASES: Final[tuple[tuple[str, str, int, str], ...]] = (
    ("Pack1Nature1Atlas", "sharedassets9.assets", 26, "audit_clamp"),
    ("Pack1Nature1AtlasO", "sharedassets19.assets", 14, "audit_clamp"),
    ("Pack1Nature2Atlas", "sharedassets9.assets", 19, "audit_clamp"),
    ("Pack1MainAtlas", "sharedassets9.assets", 18, "audit_clamp"),
    ("Pack1Map12Atlas", "sharedassets20.assets", 6, "audit_clamp"),
    ("Pack1Map13Atlas", "sharedassets21.assets", 11, "audit_clamp"),
    ("SandMainAtlas", "sharedassets21.assets", 12, "audit_clamp"),
    # Faz 3 only transformed Boss UV islands on these 3 classic canyon/Olympus/totem atlases:
    ("SandAtlas_19_20", "sharedassets27.assets", 7, "remap_unprotected"),
    ("SandAtlas_21", "sharedassets29.assets", 6, "remap_unprotected"),
    ("SandAtlas_22_23", "sharedassets30.assets", 7, "remap_unprotected"),
)

# 31 Classic Single Prop Textures (`sharedassets11..33` + `Bird2`) -> `ETC_RGB4` (`m_MipMap=False`, `m_IsReadable=False`)
CLASSIC_SINGLE_PROP_SPECS: Final[tuple[tuple[str, int, str, str], ...]] = (
    ("sharedassets11.assets", 8, "Pointfloor", "basalt_rune_gold"),
    ("sharedassets11.assets", 9, "Lifes2_2", "charred_shrine_gold"),
    ("sharedassets12.assets", 6, "ufo", "obsidian_ufo_corona"),
    ("sharedassets13.assets", 12, "Mill5", "charred_mill_ember"),
    ("sharedassets13.assets", 13, "HandMolot2", "ebony_hammer_magma"),
    ("sharedassets14.assets", 9, "MireBridge1", "charred_wood"),
    ("sharedassets14.assets", 13, "TowerDisc1", "basalt_rune_gold"),
    ("sharedassets14.assets", 14, "dreamcatcher2", "dreamcatcher_ash_ember"),
    ("sharedassets15.assets", 11, "TowerLens1", "obsidian_lens_solar"),
    ("sharedassets15.assets", 12, "TP12", "eclipse_rift_portal"),
    ("sharedassets16.assets", 12, "DeadSeller1", "ebony_puppet_crimson"),
    ("sharedassets16.assets", 13, "Graves2", "basalt_stone"),
    ("sharedassets16.assets", 16, "Cemetery1", "basalt_stone"),
    ("sharedassets16.assets", 20, "DeadHandAllGrey1", "ashen_corpse"),
    ("sharedassets16.assets", 22, "pantogram", "basalt_crimson_pentagram"),
    ("sharedassets16.assets", 24, "Cathedral1", "gothic_cathedral_ember"),
    ("sharedassets16.assets", 25, "GravesHoleGreen", "leaden_ash_mist"),
    ("sharedassets17.assets", 6, "Rib", "soot_ivory_bone"),
    ("sharedassets17.assets", 8, "Tumbler1", "soot_doll_crimson"),
    ("sharedassets18.assets", 9, "altar3", "basalt_rune_gold"),
    ("sharedassets19.assets", 9, "Gong", "bronze_gong_corona"),
    ("sharedassets20.assets", 7, "GravesHoleOrange", "leaden_ash_mist_ember"),
    ("sharedassets21.assets", 8, "Pointer1", "charred_wood"),
    ("sharedassets22.assets", 6, "baby", "soot_doll_crimson"),
    ("sharedassets23.assets", 5, "TP1", "eclipse_rift_portal"),
    ("sharedassets23.assets", 9, "Runes0", "basalt_rune_gold"),
    ("sharedassets25.assets", 7, "lumin", "eclipse_corona_disc"),
    ("sharedassets26.assets", 9, "MagicBook2", "grimoire_solar"),
    ("sharedassets31.assets", 5, "Lokomotiv", "iron_locomotive_ember"),
    ("sharedassets33.assets", 6, "DaliElephant", "dali_elephant_eclipse"),
    ("f65eccf4601ea8d4aa8dff22bb3040ee", 1, "Bird2", "raven_silver_tip"),
)

# 6 Small Classic Particle & Color-Correction Ramp Textures (`RGBA32` / `RGB24` in-place, `m_MipMap=False`)
CLASSIC_PARTICLE_AND_RAMP_SPECS: Final[tuple[tuple[str, int, str, str], ...]] = (
    ("sharedassets21.assets", 13, "LargeStar", "solar_star_rgba"),
    ("sharedassets26.assets", 8, "AcidFlash", "solar_silver_flash_rgba"),
    ("sharedassets30.assets", 11, "lightning2", "solar_bolt_rgba"),
    ("sharedassets32.assets", 8, "spark", "solar_spark_rgba"),
    ("f43ad981d47003648b0222b2409951fb", 1, "WhiteDots", "silver_gold_motes_rgba"),
    ("d440902fad11e807d00044888d76c639", 1, "color correction ramp", "eclipse_lut_rgb24"),
)

# Classic FX-Water Textures (`sa13:14`, `sa13:8`, `sa13:9`) & Untouched Normal Maps (`sa13:10`, `sa14:12`, `sa33:7`)
FX_WATER_NORMAL_LOCKS: Final[tuple[tuple[str, int, str], ...]] = (
    ("sharedassets13.assets", 10, "Waterbump"),
    ("sharedassets14.assets", 12, "waterBump"),
    ("sharedassets33.assets", 7, "Waterbump"),
)

FX_WATER_MATERIAL_SPECS: Final[tuple[tuple[str, int, str], ...]] = (
    ("sharedassets13.assets", 3, "Daylight Water6"),
    ("sharedassets14.assets", 3, "Daylight Water5"),
    ("sharedassets16.assets", 2, "Daylight Water8"),
    ("sharedassets18.assets", 2, "Daylight Water10"),
    ("sharedassets18.assets", 3, "Daylight Water7"),
    ("sharedassets19.assets", 3, "Daylight Water11"),
    ("sharedassets33.assets", 2, "Daylight Water25"),
)


# =============================================================================
# 2. Core Byte-Order, NGUI UV, RGB24/RGBA32/ETC1 & Sanitization Helpers
# =============================================================================

def _resolve_data_dir(base_or_data: Path) -> Path:
    p = Path(base_or_data)
    nested = p / "assets" / "bin" / "Data"
    return nested if nested.is_dir() else p


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def _ngui_outer_to_topdown_xyxy(
    rect_dict: dict[str, Any],
    tw: int,
    th: int,
    coords_mode: int,
) -> tuple[int, int, int, int]:
    """Exact `NGUIMath.ConvertToPixels` implementation:
      - `coords_mode == 0` (`Coordinates.Pixels`): `x, y` are already top-down pixel coordinates.
      - `coords_mode == 1` (`Coordinates.TexCoords`): `x, y` are OpenGL UV coordinates (`y=0` at bottom),
        so `yMin_px = round((1.0 - (y + height)) * th)`, `yMax_px = round((1.0 - y) * th)`.
    """
    rx = float(rect_dict.get("x", rect_dict.get("m_XMin", 0.0)))
    ry = float(rect_dict.get("y", rect_dict.get("m_YMin", 0.0)))
    rw = float(rect_dict.get("width", rect_dict.get("m_Width", 0.0)))
    rh = float(rect_dict.get("height", rect_dict.get("m_Height", 0.0)))
    if coords_mode == 1:
        x0 = round(rx * tw)
        x1 = round((rx + rw) * tw)
        y0 = round((1.0 - (ry + rh)) * th)
        y1 = round((1.0 - ry) * th)
    else:
        x0 = round(rx)
        x1 = round(rx + rw)
        y0 = round(ry)
        y1 = round(ry + rh)
    return max(0, x0), max(0, y0), min(tw, x1), min(th, y1)


def _find_go_uiatlas_monobehaviour(sf, go_pid: int, ui_nodes: list[dict]):
    go_tt = sf.objects[go_pid].read_typetree()
    for comp in go_tt["m_Component"]:
        cpid = comp[1]["m_PathID"] if isinstance(comp, (list, tuple)) else comp["component"]["m_PathID"]
        cobj = sf.objects[cpid]
        if cobj.type.name == "MonoBehaviour":
            return cpid, cobj.read_typetree(ui_nodes)
    raise KeyError(f"UIAtlas MonoBehaviour not found on GameObject pid={go_pid}")


def _sanitize_rgb_zero_forbidden_hsv(rgb_u8: np.ndarray, allow_cool_moon_steel: bool = False) -> np.ndarray:
    """Guarantee `0.000000` purple (`260..315°`, `S>0.20, V>0.15`) and `0.000000` cyan (`175..195°`, `S>0.35, V>0.25`)
    on any RGB `uint8` array without destroying intended cool moon-steel (`hue ~ 211°`, `S <= 0.28`) or warm solar/magma.
    """
    out = np.asarray(rgb_u8[..., :3], dtype=np.uint8).copy()
    for _ in range(3):
        f = out.astype(np.float32) / 255.0
        r, g, b = f[..., 0], f[..., 1], f[..., 2]
        maxc = f.max(axis=-1)
        minc = f.min(axis=-1)
        diff = maxc - minc
        sat = np.where(maxc > 1e-5, diff / np.maximum(maxc, 1e-5), 0.0)

        hue = np.zeros_like(maxc)
        m = diff > 1e-5
        rm = m & (maxc == r)
        gm = m & (maxc == g) & ~rm
        bm = m & ~rm & ~gm
        hue[rm] = ((g[rm] - b[rm]) / diff[rm]) % 6.0
        hue[gm] = ((b[gm] - r[gm]) / diff[gm]) + 2.0
        hue[bm] = ((r[bm] - g[bm]) / diff[bm]) + 4.0
        hdeg = hue * 60.0

        bad_purple = (hdeg >= 252.0) & (hdeg <= 324.0) & (sat > 0.16) & (maxc > 0.12)
        bad_cyan = (hdeg >= 168.0) & (hdeg <= 202.0) & (sat > (0.26 if allow_cool_moon_steel else 0.22)) & (maxc > 0.18)
        bad_green = (g > r + 0.05) & (g > b + 0.04) & (maxc > 0.12)
        bad = bad_purple | bad_cyan | bad_green
        if not np.any(bad):
            break

        lum = 0.299 * r + 0.587 * g + 0.114 * b
        if allow_cool_moon_steel:
            nr = np.clip(lum * 0.90, 0.0, 1.0)
            ng = np.clip(lum * 0.98, 0.0, 1.0)
            nb = np.clip(lum * 1.07, 0.0, 1.0)
        else:
            nr = np.clip(lum * 1.02, 0.0, 1.0)
            ng = np.clip(lum * 0.99, 0.0, 1.0)
            nb = np.clip(lum * 0.94, 0.0, 1.0)

        out[..., 0] = np.where(bad, np.round(nr * 255.0), out[..., 0]).astype(np.uint8)
        out[..., 1] = np.where(bad, np.round(ng * 255.0), out[..., 1]).astype(np.uint8)
        out[..., 2] = np.where(bad, np.round(nb * 255.0), out[..., 2]).astype(np.uint8)

    chk = ecs.measure_forbidden_hsv_and_bg(out)
    assert chk["purple_magenta_ratio"] == 0.0 and chk["cyan_neon_ratio"] == 0.0, f"HSV sanitize failed: {chk}"
    return out


def _write_rgb24_tex2d_verified(obj, rgb_td: np.ndarray, name: str | None = None, allow_cool: bool = False) -> dict[str, Any]:
    """Write a top-down `(H, W, 3)` `uint8` image into a Unity `Texture2D` as `RGB24` (`m_TextureFormat=3`),
    `m_MipMap=False`, `m_IsReadable=False`, and verify decoded HSV == `0.0` on the exact written `tt` buffer.
    """
    clean_rgb = _sanitize_rgb_zero_forbidden_hsv(rgb_td[..., :3], allow_cool_moon_steel=allow_cool)
    th, tw = clean_rgb.shape[:2]
    raw_bytes = np.ascontiguousarray(clean_rgb[::-1, :, :3]).tobytes()

    tt = obj.read_typetree()
    if name is not None:
        tt["m_Name"] = name
    tt["m_Width"] = tw
    tt["m_Height"] = th
    tt["m_TextureFormat"] = int(TextureFormat.RGB24)
    tt["m_MipMap"] = False
    if "m_MipCount" in tt:
        tt["m_MipCount"] = 1
    tt["m_IsReadable"] = False
    tt["image data"] = raw_bytes
    tt["m_CompleteImageSize"] = len(raw_bytes)
    if "m_StreamData" in tt:
        tt["m_StreamData"] = {"offset": 0, "size": 0, "path": ""}
    obj.save_typetree(tt)

    dec = ecs.decode_unity_tex2d_rgba_topdown(tt)
    hsv = vgates.scan_rgba_array_hsv(dec)
    assert hsv["purple_magenta_ratio"] == 0.0 and hsv["cyan_neon_ratio"] == 0.0, f"RGB24 HSV leak in {tt['m_Name']}: {hsv}"
    val = dec[..., :3].max(axis=-1).astype(np.float32) / 255.0
    return {
        "name": tt["m_Name"],
        "size": f"{tw}x{th}",
        "format": "RGB24",
        "data_len": len(raw_bytes),
        "median_v": round(float(np.median(val)), 4),
        "p95_v": round(float(np.percentile(val, 95)), 4),
        "purple_magenta_ratio": hsv["purple_magenta_ratio"],
        "cyan_neon_ratio": hsv["cyan_neon_ratio"],
    }


def _write_rgba32_tex2d_verified(
    obj,
    rgba_td: np.ndarray,
    name: str | None = None,
    enforce_pma: bool = False,
    allow_cool: bool = False,
) -> dict[str, Any]:
    """Write a top-down `(H, W, 4)` `uint8` image as `RGBA32` (`m_TextureFormat=4`),
    `m_MipMap=False`, `m_IsReadable=False`, enforcing strict PMA (`RGB <= A`, `A==0 => RGB=0`) when requested.
    """
    out = np.asarray(rgba_td, dtype=np.uint8).copy()
    out[..., :3] = _sanitize_rgb_zero_forbidden_hsv(out[..., :3], allow_cool_moon_steel=allow_cool)
    if enforce_pma:
        a = out[..., 3]
        for ch in range(3):
            out[..., ch] = np.where(a > 0, np.minimum(out[..., ch], a), 0)

    write_tex2d_typetree(obj, out, TextureFormat.RGBA32, name=name)
    th, tw = out.shape[:2]
    written_tt = {
        "m_Width": tw,
        "m_Height": th,
        "m_TextureFormat": int(TextureFormat.RGBA32),
        "image data": np.ascontiguousarray(out[::-1, :, :]).tobytes(),
    }
    dec = ecs.decode_unity_tex2d_rgba_topdown(written_tt)
    hsv = vgates.scan_rgba_array_hsv(dec)
    assert hsv["purple_magenta_ratio"] == 0.0 and hsv["cyan_neon_ratio"] == 0.0, f"RGBA32 HSV leak in {name}: {hsv}"
    if enforce_pma:
        assert int(((dec[..., 3] == 0) & (dec[..., :3].max(axis=-1) > 0)).sum()) == 0, f"A==0 RGB>0 violation on {name}"
        assert int((dec[..., :3].max(axis=-1) > dec[..., 3]).sum()) == 0, f"RGB > A violation on {name}"

    val = dec[..., :3].max(axis=-1).astype(np.float32) / 255.0
    return {
        "name": name or obj.peek_name() or "",
        "size": f"{tw}x{th}",
        "format": "RGBA32",
        "data_len": int(th * tw * 4),
        "median_v": round(float(np.median(val)), 4),
        "p95_v": round(float(np.percentile(val, 95)), 4),
        "purple_magenta_ratio": hsv["purple_magenta_ratio"],
        "cyan_neon_ratio": hsv["cyan_neon_ratio"],
    }


def _encode_etc1_preserving_protected_blocks(
    rgb_td: np.ndarray,
    strict_b_le_g: bool = True,
    orig_etc_bytes: bytes | None = None,
    prot_mask_td: np.ndarray | None = None,
) -> bytes:
    """Encode `(H, W, 3)` top-down RGB to `ETC_RGB4` using `uzma4.sanitize_etc1_blocks_zero_neon`
    (which strictly calls `etcpak.compress_to_etc1` in **RGBA** byte order!) and, when `orig_etc_bytes`
    and a `4x4`-aligned `prot_mask_td` are supplied, splice the exact original 8-byte ETC1 blocks
    for all protected Boss/`WorkerTree` `4x4` cells (zero generation loss!).
    """
    etc_new = uzma4.sanitize_etc1_blocks_zero_neon(rgb_td[..., :3], strict_b_le_g=strict_b_le_g)
    if orig_etc_bytes is None or prot_mask_td is None or not np.any(prot_mask_td):
        return etc_new

    h, w = rgb_td.shape[:2]
    bw, bh = w // 4, h // 4
    exp_len = bw * bh * 8
    if len(orig_etc_bytes) < exp_len or len(etc_new) != exp_len:
        return etc_new

    block_mask_td = prot_mask_td.reshape(bh, 4, bw, 4).any(axis=(1, 3))
    block_mask_bu = block_mask_td[::-1, :]

    arr_new = np.frombuffer(etc_new, dtype=np.uint8).reshape(bh, bw, 8).copy()
    arr_orig = np.frombuffer(orig_etc_bytes[:exp_len], dtype=np.uint8).reshape(bh, bw, 8)
    arr_new[block_mask_bu] = arr_orig[block_mask_bu]
    return arr_new.tobytes()


def _write_etc1_custom_verified(
    obj,
    rgb_td: np.ndarray,
    name: str | None = None,
    strict_b_le_g: bool = True,
    allow_cool_mean: bool = False,
    orig_etc_bytes: bytes | None = None,
    prot_mask_td: np.ndarray | None = None,
) -> tuple[dict[str, Any], np.ndarray]:
    """Encode & save `ETC_RGB4` (`m_TextureFormat=34`, `m_MipMap=False`, `m_MipCount=1`, `m_IsReadable=False`),
    then back-decode via `ecs.decode_etc1_topdown` to verify `0.000000` purple/cyan/green!
    Returns `(report_dict, decoded_rgb_topdown)`.
    """
    th, tw = rgb_td.shape[:2]
    etc_raw = _encode_etc1_preserving_protected_blocks(
        rgb_td[..., :3],
        strict_b_le_g=strict_b_le_g,
        orig_etc_bytes=orig_etc_bytes,
        prot_mask_td=prot_mask_td,
    )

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

    dec_rgb = ecs.decode_etc1_topdown(etc_raw, tw, th)
    hsv = ecs.measure_forbidden_hsv_and_bg(dec_rgb)
    green_px = int(((dec_rgb[..., 1] > 165) & (dec_rgb[..., 0] < 140) & (dec_rgb[..., 2] < 60)).sum())
    assert hsv["purple_magenta_ratio"] == 0.0, f"ETC1 purple leak in {tt['m_Name']}: {hsv}"
    assert hsv["cyan_neon_ratio"] == 0.0, f"ETC1 cyan leak in {tt['m_Name']}: {hsv}"
    assert green_px == 0, f"ETC1 neon green leak ({green_px} px) in {tt['m_Name']}"
    mean_rgb = dec_rgb.mean(axis=(0, 1))
    if not allow_cool_mean:
        assert float(mean_rgb[0]) + 0.50 >= float(mean_rgb[2]), (
            f"ETC1 unexpected cool R<B drift in {tt['m_Name']}: mean_rgb={mean_rgb.tolist()}"
        )

    val = dec_rgb.max(axis=-1).astype(np.float32) / 255.0
    rep = {
        "name": tt["m_Name"],
        "size": f"{tw}x{th}",
        "format": "ETC_RGB4",
        "data_len": len(etc_raw),
        "median_v": round(float(np.median(val)), 4),
        "p95_v": round(float(np.percentile(val, 95)), 4),
        "mean_rgb": [round(float(x), 2) for x in mean_rgb],
        "purple_magenta_ratio": hsv["purple_magenta_ratio"],
        "cyan_neon_ratio": hsv["cyan_neon_ratio"],
        "b_gt_g_pixels": hsv["b_gt_g_pixels"],
    }
    return rep, dec_rgb


# =============================================================================
# 3. Subsystem 1 — Campaign World Map (`sharedassets7.assets`, `Pafta 01`)
# =============================================================================

_PANORAMIC_FOG_CACHE: dict[tuple[int, int], np.ndarray] = {}


def _get_panoramic_worldmap_fog_wisp(h: int, w: int, slice_idx: int) -> np.ndarray:
    """Return slice `slice_idx` (`0..5`) of a continuous `(h, 6*w)` bottom-edge silver-ash fog wisp field
    so `bot_ramp` (`#2A2F38`) is 100% seamless across all `map1..map6` vertical boundaries.
    """
    key = (h, w)
    if key not in _PANORAMIC_FOG_CACHE:
        band_h = min(h, 220)
        rng_fog = f1.seeded_rng("worldmap_panoramic_fog_v2")
        pano_band = rng_fog.standard_normal((band_h, 6 * w)).astype(np.float32)
        pano_wisp = gaussian_filter(pano_band, sigma=(14.0, 38.0))
        pano_wisp = 0.5 + 0.5 * np.tanh(pano_wisp / max(1e-5, float(np.std(pano_wisp))))
        _PANORAMIC_FOG_CACHE[key] = pano_wisp
    pano_wisp = _PANORAMIC_FOG_CACHE[key]
    band_h = pano_wisp.shape[0]
    wisp = np.zeros((h, w), dtype=np.float32)
    wisp[h - band_h :, :] = pano_wisp[:, slice_idx * w : (slice_idx + 1) * w]
    return wisp


def _transform_worldmap_slice_base(van_rgba: np.ndarray, slice_name: str) -> np.ndarray:
    """Transform a `1024x1024` vanilla panoramic campaign slice (`map1..map6`) into rich `%10–24 V`
    *Shou Sugi Ban* charcoal-slate, burnt pine forest, basalt cobble road, and biome-accurate Eclipse relief,
    preserving 100% pixel-exact coordinates for all landmarks and all 35 campaign stumps!
    """
    h, w = van_rgba.shape[:2]
    rgb = van_rgba[..., :3].astype(np.float32) / 255.0
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    blur_fine = gaussian_filter(lum, sigma=1.35)
    blur_med = gaussian_filter(lum, sigma=5.5)
    blur_macro = gaussian_filter(lum, sigma=22.0)

    detail_fine = np.clip((lum - blur_fine) * 2.15, -0.16, 0.18)
    detail_med = np.clip((blur_fine - blur_med) * 1.35, -0.12, 0.14)
    macro_norm = np.clip((blur_macro - 0.12) / 0.72, 0.0, 1.0)

    # Base value envelope anchored in `[0.095 .. 0.235]` (`~10%..24% V`)
    v_base = np.clip(0.102 + 0.112 * np.power(lum, 0.82) + 0.024 * macro_norm + 0.34 * detail_fine + 0.26 * detail_med, 0.065, 0.245)

    foliage_w = np.clip((g - np.maximum(r, b) * 0.90) * 4.5, 0.0, 1.0)
    warm_wood_w = np.clip((r - b - 0.06) * 2.8, 0.0, 1.0) * (1.0 - foliage_w)
    space_void_w = np.clip((0.16 - lum) * 7.5, 0.0, 1.0) * np.clip((b - g + 0.05) * 4.0, 0.0, 1.0)
    crimson_accent_w = np.clip((r - g * 1.55) * 3.2, 0.0, 1.0) * np.clip((r - b * 1.35) * 3.0, 0.0, 1.0)

    t_slate_forest = np.array([0.84, 0.93, 1.00], dtype=np.float32)
    t_charred_wood = np.array([1.00, 0.94, 0.86], dtype=np.float32)
    t_basalt_stone = np.array([0.92, 0.95, 1.00], dtype=np.float32)

    tint = (
        t_slate_forest * foliage_w[..., None]
        + t_charred_wood * warm_wood_w[..., None]
        + t_basalt_stone * np.clip(1.0 - foliage_w - warm_wood_w, 0.0, 1.0)[..., None]
    )
    out = v_base[..., None] * tint

    if slice_name in ("map2", "map3"):
        void_col = np.array([11.0, 13.0, 18.0], dtype=np.float32) / 255.0
        star_spark = np.clip((lum - blur_fine) * 5.0, 0.0, 1.0) * space_void_w
        star_col = np.array([218.0, 210.0, 188.0], dtype=np.float32) / 255.0
        out = out * (1.0 - 0.85 * space_void_w[..., None]) + void_col * (0.85 * space_void_w[..., None]) + star_col * (0.45 * star_spark[..., None])
        if slice_name == "map3":
            yy3, xx3 = np.mgrid[0:h, 0:w].astype(np.float32)
            max_rgb = np.maximum(np.maximum(r, g), b)
            min_rgb = np.minimum(np.minimum(r, g), b)
            sat = (max_rgb - min_rgb) / np.maximum(max_rgb, 1e-5)

            # Vanilla sa7:38 portal flame ring spans x=81..163 (cx=122.0), y=147..223 (cy=185.0).
            # Smoothstep annular elliptical envelope decays strictly to 0.0 at x >= 172 (well before x=195).
            cx_p, cy_p = 122.0, 185.0
            rx_p, ry_p = 50.0, 46.0
            r_ell = np.sqrt(((xx3 - cx_p) / rx_p) ** 2 + ((yy3 - cy_p) / ry_p) ** 2)
            t_outer = np.clip((1.0 - r_ell) / 0.26, 0.0, 1.0)
            t_inner = np.clip((r_ell - 0.22) / 0.25, 0.0, 1.0)
            radial_env = (
                t_outer * t_outer * (3.0 - 2.0 * t_outer)
                * t_inner * t_inner * (3.0 - 2.0 * t_inner)
            )

            flame_ramp = (
                np.clip((sat - 0.52) / 0.18, 0.0, 1.0)
                * np.clip((r - 0.68) / 0.14, 0.0, 1.0)
                * np.clip(((r - b) - 0.42) / 0.16, 0.0, 1.0)
                * np.clip(((r - g) - 0.16) / 0.12, 0.0, 1.0)
            )
            nexus_rim = np.exp(-np.square((xx3 - 118.0) / 22.0) - np.square((yy3 - 218.0) / 10.0))
            hot_nexus = (
                nexus_rim
                * np.clip((r - 0.84) / 0.12, 0.0, 1.0)
                * np.clip((g - 0.66) / 0.16, 0.0, 1.0)
                * np.clip(((r - b) - 0.24) / 0.16, 0.0, 1.0)
            )
            portal_raw = radial_env * np.clip(flame_ramp + 0.80 * hot_nexus, 0.0, 1.0)
            p_w = gaussian_filter(portal_raw, sigma=1.1) * radial_env

            c_amber = np.array([255.0, 184.0, 77.0], dtype=np.float32) / 255.0   # #FFB84D
            c_solar = np.array([255.0, 216.0, 120.0], dtype=np.float32) / 255.0  # #FFD878
            t_glow = np.clip((lum - 0.48) / 0.34, 0.0, 1.0)[..., None]
            portal_col = c_amber * (1.0 - t_glow) + c_solar * t_glow
            flame_tex = np.clip(0.72 + 0.36 * lum + 0.45 * detail_fine, 0.55, 1.08)[..., None]
            out = (
                out * (1.0 - 0.78 * p_w[..., None])
                + np.clip(portal_col * flame_tex, 0.0, 1.0) * (0.72 * p_w[..., None])
            )

    if slice_name in ("map1", "map6"):
        coal_mask = crimson_accent_w.copy()
        if slice_name == "map1":
            yy1, xx1 = np.mgrid[0:h, 0:w].astype(np.float32)
            coal_mask *= ((xx1 > 850.0) & (yy1 > 760.0)).astype(np.float32)
        elif slice_name == "map6":
            yy6, xx6 = np.mgrid[0:h, 0:w].astype(np.float32)
            coal_mask *= (yy6 > 650.0).astype(np.float32)
        coal_col = np.array([148.0, 20.0, 18.0], dtype=np.float32) / 255.0
        out = out * (1.0 - 0.65 * coal_mask[..., None]) + coal_col * (0.65 * coal_mask[..., None])

    if slice_name == "map5":
        yy5, xx5 = np.mgrid[0:h, 0:w].astype(np.float32)
        t_left_w = np.clip(xx5 / 120.0, 0.0, 1.0)
        water_left_feather = t_left_w * t_left_w * (3.0 - 2.0 * t_left_w)
        water_raw = ((yy5 > 340.0) & ((b > r + 0.05) | (g > r + 0.05))).astype(np.float32)
        water_m = np.clip(gaussian_filter(water_raw, sigma=4.5), 0.0, 1.0) * water_left_feather
        abyss_lo = np.array([16.0, 20.0, 27.0], dtype=np.float32) / 255.0
        abyss_hi = np.array([58.0, 70.0, 84.0], dtype=np.float32) / 255.0
        t_ab = np.clip(0.18 + 0.72 * np.power(lum, 0.95) + 0.45 * detail_fine, 0.0, 1.0)[..., None]
        abyss_rgb = abyss_lo * (1.0 - t_ab) + abyss_hi * t_ab
        out = out * (1.0 - water_m[..., None]) + abyss_rgb * water_m[..., None]

        # Wide left smoothstep feather from xx5=0 so candy_region == 0.0 at map4|map5 seam
        t_left = np.clip(xx5 / 165.0, 0.0, 1.0)
        left_feather = t_left * t_left * (3.0 - 2.0 * t_left)
        candy_region = (
            left_feather
            * np.clip((445.0 - yy5) / 70.0, 0.0, 1.0)
            * np.clip((600.0 - xx5) / 75.0, 0.0, 1.0)
            * (1.0 - water_m)
        )
        ash_dark = np.array([34.0, 37.0, 43.0], dtype=np.float32) / 255.0
        ash_milk = np.array([92.0, 90.0, 86.0], dtype=np.float32) / 255.0
        ash_peak = np.array([126.0, 123.0, 117.0], dtype=np.float32) / 255.0
        t_cm = np.clip(0.15 + 0.68 * lum + 0.35 * detail_fine, 0.0, 1.0)[..., None]
        candy_rgb = ash_dark * (1.0 - t_cm) + ash_milk * (t_cm * (1.0 - 0.35 * t_cm)) + ash_peak * (0.35 * np.square(t_cm))
        sweet_chroma = np.clip((np.maximum(r, g) - np.minimum(r, b) - 0.18) * 2.5, 0.0, 1.0) * candy_region
        amber_glaze = np.array([148.0, 102.0, 44.0], dtype=np.float32) / 255.0
        candy_rgb = candy_rgb * (1.0 - 0.42 * sweet_chroma[..., None]) + amber_glaze * (0.42 * sweet_chroma[..., None])
        out = out * (1.0 - 0.56 * candy_region[..., None]) + candy_rgb * (0.56 * candy_region[..., None])

        desert_region = np.clip((xx5 - 500.0) / 70.0, 0.0, 1.0) * np.clip((470.0 - yy5) / 70.0, 0.0, 1.0) * (1.0 - water_m)
        basalt_sand = (np.array([26.0, 25.0, 24.0], dtype=np.float32) / 255.0) * (0.75 + 0.85 * lum[..., None] + 0.8 * detail_fine[..., None])
        gold_statue = np.clip((r - b - 0.25) * 2.8, 0.0, 1.0) * np.clip((g - b - 0.18) * 2.8, 0.0, 1.0) * np.clip((lum - 0.48) * 3.0, 0.0, 1.0) * desert_region
        pale_gold = np.array([214.0, 185.0, 123.0], dtype=np.float32) / 255.0
        desert_rgb = np.clip(basalt_sand * (1.0 - 0.65 * gold_statue[..., None]) + pale_gold * (0.68 * gold_statue[..., None]), 0.03, 0.68)
        out = out * (1.0 - 0.82 * desert_region[..., None]) + desert_rgb * (0.82 * desert_region[..., None])

    if slice_name == "map6":
        yy6, xx6 = np.mgrid[0:h, 0:w].astype(np.float32)
        pyr_region = np.clip((390.0 - xx6) / 55.0, 0.0, 1.0) * np.clip((520.0 - yy6) / 60.0, 0.0, 1.0)
        basalt_pyr = (np.array([28.0, 26.0, 24.0], dtype=np.float32) / 255.0) * (0.72 + 0.92 * lum[..., None] + 0.9 * detail_fine[..., None])
        pyr_inlay = ((b > r + 0.05) & (g > r + 0.05) & (yy6 < 220.0) & (xx6 < 310.0)).astype(np.float32)
        pyr_inlay = gaussian_filter(pyr_inlay, sigma=0.8)
        pale_gold = np.array([214.0, 185.0, 123.0], dtype=np.float32) / 255.0
        pyr_rgb = np.clip(basalt_pyr * (1.0 - 0.65 * pyr_inlay[..., None]) + pale_gold * (0.62 * pyr_inlay[..., None]), 0.03, 0.55)
        out = out * (1.0 - 0.80 * pyr_region[..., None]) + pyr_rgb * (0.80 * pyr_region[..., None])

        mush_zone = (xx6 > 380.0) & (yy6 > 340.0) & (yy6 < 690.0)
        mush_glow = np.clip((g - np.maximum(r, b * 0.88) - 0.05) * 4.2, 0.0, 1.0) * mush_zone.astype(np.float32)
        mush_glow = np.clip(mush_glow + 0.35 * gaussian_filter(mush_glow, sigma=1.4), 0.0, 1.0) * mush_zone.astype(np.float32)
        ms_lo = np.array([110.0, 133.0, 158.0], dtype=np.float32) / 255.0
        ms_hi = np.array([194.0, 212.0, 232.0], dtype=np.float32) / 255.0
        t_ms = np.clip(lum * 1.15, 0.0, 1.0)[..., None]
        ms_rgb = ms_lo * (1.0 - t_ms) + ms_hi * t_ms
        cav_m = np.clip(gaussian_filter(mush_zone.astype(np.float32), sigma=16.0), 0.0, 1.0)
        cav_floor = (np.array([20.0, 25.0, 33.0], dtype=np.float32) / 255.0) * (0.65 + 0.85 * lum[..., None] + 0.7 * detail_fine[..., None])
        out = out * (1.0 - 0.75 * cav_m[..., None]) + cav_floor * (0.75 * cav_m[..., None])
        out = out * (1.0 - mush_glow[..., None]) + ms_rgb * mush_glow[..., None]

        pit_zone = ((xx6 > 365.0) & (yy6 < 395.0)).astype(np.float32)
        pit_fire = np.clip((r - b - 0.14) * 3.0, 0.0, 1.0) * np.clip((r - g * 0.85 - 0.06) * 2.6, 0.0, 1.0) * pit_zone
        pit_halo = gaussian_filter(pit_fire, sigma=2.2) * pit_zone
        c_deep_magma = np.array([158.0, 12.0, 11.0], dtype=np.float32) / 255.0
        c_hot_magma = np.array([255.0, 28.0, 22.0], dtype=np.float32) / 255.0
        c_spark_magma = np.array([255.0, 74.0, 48.0], dtype=np.float32) / 255.0
        magma_rgb = (
            c_deep_magma * np.clip(pit_halo * 1.4, 0.0, 1.0)[..., None] * (1.0 - pit_fire[..., None])
            + c_hot_magma * pit_fire[..., None]
            + c_spark_magma * (0.65 * np.power(pit_fire, 2.2)[..., None])
        )
        engage_m = np.clip(pit_fire + 0.55 * pit_halo, 0.0, 1.0)
        out = out * (1.0 - engage_m[..., None]) + magma_rgb * engage_m[..., None]

    if slice_name in ("map1", "map2", "map3", "map4", "map5", "map6"):
        yy_all, _ = np.mgrid[0:h, 0:w].astype(np.float32)
        s_idx = int(slice_name[-1]) - 1
        wisp = _get_panoramic_worldmap_fog_wisp(h, w, s_idx)
        bot_ramp = np.power(np.clip((yy_all - 875.0) / 149.0, 0.0, 1.0), 1.65) * (0.55 + 0.45 * wisp)
        fog_col = np.array([42.0, 47.0, 56.0], dtype=np.float32) / 255.0  # #2A2F38
        out = out * (1.0 - 0.46 * bot_ramp[..., None]) + fog_col * (0.46 * bot_ramp[..., None])

    return np.clip(out, 0.0, 1.0)


def _apply_map1_pafta01_centerpieces(map1_rgb_f: np.ndarray, van_map1_rgba: np.ndarray) -> tuple[np.ndarray, dict[str, Any]]:
    """Apply the mandatory `Pafta 01` focal elements onto `map1` (`sa7:33`):
      1. Central Pond (`x=425..632, y=220..422` below the arch bridge): extract open-water mask from vanilla
         smooth dark pond pixels, pull pond water to `#0B0D11` mirror-obsidian depth, and bake a water-rippled
         **Total Solar Eclipse Diamond-Ring Corona Reflection** (`#08090C` black solar disc + `#FFFCE8` diamond
         flash + `#FFD470 -> #6F7682` horizontally rippled crescent corona)!
      2. Arch Bridge (`x=435..605, y=178..242`): subtle `#6F7682` cool silver corona rim light!
      3. Bottom-Left Starting Tree-Castle (`x=110..308, y=685..968`): fine `#FFFCE8 -> #FFD470` internal
         combustion crack/window ember seepage (`Pafta 01`)!
    """
    out = map1_rgb_f.copy()
    h, w = out.shape[:2]
    v_rgb = van_map1_rgba[..., :3].astype(np.float32) / 255.0
    vr, vg, vb = v_rgb[..., 0], v_rgb[..., 1], v_rgb[..., 2]
    vlum = 0.299 * vr + 0.587 * vg + 0.114 * vb

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    pond_ell = ((xx - 532.0) / 98.0) ** 2 + ((yy - 322.0) / 96.0) ** 2
    in_pond_basin = (pond_ell <= 1.08) & (yy >= 224.0) & (yy <= 418.0)
    upper_marsh = (((xx - 585.0) / 82.0) ** 2 + ((yy - 102.0) / 96.0) ** 2 <= 1.0) & (vlum < 0.145) & (vg >= vr * 0.92)

    local_grad = np.abs(vlum - gaussian_filter(vlum, sigma=1.2))
    raw_open_water = in_pond_basin & (vlum < 0.165) & (vr < vg + 0.025) & (local_grad < 0.045)
    fg_obstacle = in_pond_basin & ((vlum >= 0.185) | (vr > vg + 0.035))
    fg_guard = np.clip(gaussian_filter(fg_obstacle.astype(np.float32), sigma=1.1) * 2.2, 0.0, 1.0)
    pond_water_w = np.clip(gaussian_filter(raw_open_water.astype(np.float32), sigma=2.2) * 1.25, 0.0, 1.0) * (1.0 - fg_guard)
    marsh_water_w = np.clip(gaussian_filter(upper_marsh.astype(np.float32), sigma=2.0), 0.0, 1.0)
    total_water_w = np.maximum(pond_water_w, marsh_water_w)

    obsidian_water = np.array([11.0, 13.0, 17.0], dtype=np.float32) / 255.0  # #0B0D11
    out = out * (1.0 - 0.88 * total_water_w[..., None]) + obsidian_water * (0.88 * total_water_w[..., None])

    cx_e, cy_e = 524.0, 306.0
    ripple_x = 2.6 * np.sin(yy * 0.52 + 0.4) + 1.3 * np.cos(yy * 1.15 - 0.8) + 0.8 * np.sin(xx * 0.18 + yy * 0.35)
    dx = (xx + ripple_x) - cx_e
    dy = (yy - cy_e) * 1.08
    r_px = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)

    r_disc = 20.5
    outer_corona = np.exp(-np.square((r_px - r_disc) / 18.0)) * (r_px >= r_disc * 0.82)
    crescent_bias = 0.42 + 0.58 * (0.5 + 0.5 * np.cos(ang - 0.48))
    limb_ring = np.exp(-np.square((r_px - r_disc) / 3.2)) * crescent_bias

    fx = cx_e + r_disc * math.cos(0.48)
    fy = cy_e + r_disc * math.sin(0.48)
    d_flash_rad = np.exp(-(np.square((xx - fx) / 7.5) + np.square((yy - fy) / 5.5)))
    shimmer_stripes = (0.55 + 0.45 * np.sin(yy * 1.35 + 0.7)) * np.exp(-(np.square((xx - fx) / 22.0) + np.square((yy - fy) / 11.0)))
    diamond_flash = np.clip(d_flash_rad + 0.52 * shimmer_stripes, 0.0, 1.0)

    disc_void_w = np.clip((r_disc - 1.2 - r_px) / 2.4, 0.0, 1.0) * (1.0 - 0.65 * d_flash_rad)

    c_void = np.array([8.0, 9.0, 12.0], dtype=np.float32) / 255.0
    c_silver_cor = np.array([111.0, 118.0, 130.0], dtype=np.float32) / 255.0
    c_gold_cor = np.array([255.0, 212.0, 112.0], dtype=np.float32) / 255.0
    c_diamond = np.array([255.0, 252.0, 232.0], dtype=np.float32) / 255.0

    refl_rgb = (
        obsidian_water * (1.0 - disc_void_w[..., None])
        + c_void * disc_void_w[..., None]
        + c_silver_cor * (0.62 * outer_corona[..., None])
        + c_gold_cor * (0.78 * limb_ring[..., None] + 0.35 * diamond_flash[..., None])
        + c_diamond * (0.92 * np.power(diamond_flash, 1.35)[..., None] + 0.28 * np.power(limb_ring, 2.0)[..., None])
    )
    refl_rgb = np.clip(refl_rgb, 0.0, 1.0)
    refl_engage = pond_water_w * np.clip(disc_void_w + outer_corona * 1.15 + limb_ring + diamond_flash, 0.0, 1.0)
    out = out * (1.0 - refl_engage[..., None]) + refl_rgb * refl_engage[..., None]

    bridge_zone = (xx >= 438.0) & (xx <= 602.0) & (yy >= 180.0) & (yy <= 242.0)
    bridge_edge = np.clip((vlum - gaussian_filter(vlum, sigma=1.5)) * 3.6, 0.0, 1.0) * bridge_zone.astype(np.float32) * (vr > vb + 0.05)
    out = np.clip(out + c_silver_cor * (0.28 * bridge_edge[..., None]), 0.0, 1.0)

    castle_box = (xx >= 112.0) & (xx <= 308.0) & (yy >= 688.0) & (yy <= 968.0)
    castle_warm = castle_box.astype(np.float32) * np.clip((vr - vb - 0.10) * 2.8, 0.0, 1.0)
    castle_cracks = np.clip((gaussian_filter(vlum, sigma=1.3) - vlum) * 5.2, 0.0, 1.0) * castle_warm
    castle_windows = np.clip((vlum - 0.52) * 3.0, 0.0, 1.0) * castle_warm
    castle_ember = np.clip(0.65 * castle_cracks + 0.85 * castle_windows, 0.0, 1.0)
    ember_halo = gaussian_filter(castle_ember, sigma=1.8) * castle_box.astype(np.float32)
    out = np.clip(
        out
        + c_gold_cor * (0.34 * ember_halo[..., None] + 0.45 * castle_ember[..., None])
        + c_diamond * (0.48 * np.power(castle_ember, 1.8)[..., None]),
        0.0,
        1.0,
    )

    pond_patch = np.round(out[245:375, 465:585] * 255.0).astype(np.uint8)
    pond_v = pond_patch.max(axis=-1).astype(np.float32) / 255.0
    metrics = {
        "pond_water_pixels": int((pond_water_w > 0.35).sum()),
        "pond_reflection_peak_v": round(float(pond_v.max()), 4),
        "pond_obsidian_p10_v": round(float(np.percentile(pond_v, 10)), 4),
        "castle_ember_pixels": int((castle_ember > 0.25).sum()),
    }
    assert metrics["pond_water_pixels"] >= 6000, f"Pond mask too small: {metrics}"
    assert metrics["pond_reflection_peak_v"] >= 0.78, f"Diamond-ring reflection missing peak flash: {metrics}"
    assert metrics["pond_obsidian_p10_v"] <= 0.09, f"Pond water not pulled to #0B0D11 obsidian depth: {metrics}"
    return out, metrics


def _render_menumapicons_sprite_pma(van_patch: np.ndarray, sprite_name: str) -> np.ndarray:
    """Transform an individual `MenuMapIcons` (`sa7:45`) sprite patch from vanilla (`256x256`) into
    strict PMA `RGBA32` (`RGB <= A`, `A == 0 => RGB = 0`, `0.000%` forbidden HSV!).
    """
    h, w = van_patch.shape[:2]
    rgb = van_patch[..., :3].astype(np.float32) / 255.0
    a_f = van_patch[..., 3].astype(np.float32) / 255.0
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    if sprite_name in ("whiteDot", "empty"):
        out = van_patch.copy()
        pos = out[..., 3] > 0
        for ch in range(3):
            out[..., ch] = np.where(pos, np.minimum(out[..., ch], out[..., 3]), 0)
        return out

    if sprite_name == "fire1player1":
        is_handle = (a_f > 0.72) & (lum < 0.42)
        flame_t = np.clip(lum * 1.28, 0.0, 1.0)
        c_halo = np.array([217.0, 146.0, 38.0], dtype=np.float32) / 255.0
        c_gold = np.array([255.0, 212.0, 112.0], dtype=np.float32) / 255.0
        c_core = np.array([255.0, 252.0, 232.0], dtype=np.float32) / 255.0
        st_rgb = (
            c_halo * (1.0 - flame_t)[..., None]
            + c_gold * (flame_t * (1.0 - 0.55 * flame_t))[..., None]
            + c_core * (0.75 * np.power(flame_t, 1.6))[..., None]
        )
        handle_rgb = (np.array([28.0, 25.0, 23.0], dtype=np.float32) / 255.0) * (0.65 + 0.9 * lum[..., None])
        st_rgb = np.where(is_handle[..., None], handle_rgb, np.clip(st_rgb, 0.0, 1.0))
        new_a = np.clip(a_f * 1.12, 0.0, 1.0)

    elif sprite_name == "fire1player2":
        is_handle = (a_f > 0.72) & (lum < 0.40)
        flame_t = np.clip((0.35 * r + 0.40 * g + 0.25 * b) * 1.32, 0.0, 1.0)
        c_crust = np.array([158.0, 11.0, 10.0], dtype=np.float32) / 255.0
        c_magma = np.array([255.0, 26.0, 20.0], dtype=np.float32) / 255.0
        c_spark = np.array([255.0, 62.0, 36.0], dtype=np.float32) / 255.0
        st_rgb = (
            c_crust * (1.0 - flame_t)[..., None]
            + c_magma * (flame_t * (1.0 - 0.45 * flame_t))[..., None]
            + c_spark * (0.65 * np.power(flame_t, 1.8))[..., None]
        )
        handle_rgb = (np.array([22.0, 20.0, 22.0], dtype=np.float32) / 255.0) * (0.65 + 0.85 * lum[..., None])
        st_rgb = np.where(is_handle[..., None], handle_rgb, np.clip(st_rgb, 0.0, 1.0))
        new_a = np.clip(a_f * 1.12, 0.0, 1.0)

    elif sprite_name in ("flag1player1", "flag2player1", "flag3player1"):
        tier = int(sprite_name[4])
        local_hi = np.clip((lum - gaussian_filter(lum, sigma=2.2)) * 3.2, 0.0, 1.0)
        if tier == 1:
            emblem_w = np.clip(((g - 0.28) * 3.0) * ((r - 0.50) * 2.5) + 0.55 * local_hi, 0.0, 1.0)
        elif tier == 2:
            emblem_w = np.clip((lum - 0.48) * 2.8 + 0.60 * local_hi, 0.0, 1.0)
        else:
            emblem_w = np.clip((lum - 0.50) * 2.9 + 0.65 * local_hi, 0.0, 1.0)

        cloth_dark = np.array([26.0, 23.0, 20.0], dtype=np.float32) / 255.0
        cloth_bronze = np.array([86.0 + 14.0 * tier, 66.0 + 11.0 * tier, 32.0 + 4.0 * tier], dtype=np.float32) / 255.0
        gold_mid = np.array([255.0, 212.0, 112.0], dtype=np.float32) / 255.0
        gold_peak = np.array([255.0, 252.0, 232.0], dtype=np.float32) / 255.0

        cloth_rgb = cloth_dark * (1.0 - lum[..., None]) + cloth_bronze * lum[..., None]
        crest_rgb = gold_mid * (1.0 - 0.55 * emblem_w[..., None]) + gold_peak * (0.55 * emblem_w[..., None])
        st_rgb = np.clip(cloth_rgb * (1.0 - emblem_w[..., None]) + crest_rgb * emblem_w[..., None], 0.0, 1.0)
        new_a = a_f

    elif sprite_name == "flag1player2":
        local_hi = np.clip((lum - gaussian_filter(lum, sigma=2.0)) * 3.0, 0.0, 1.0)
        axes_emblem = np.clip((g - b * 0.68) * 3.6, 0.0, 1.0) * np.clip((lum - 0.28) * 3.0, 0.0, 1.0)
        emblem_w = np.clip(axes_emblem + 0.48 * local_hi * (b < r + 0.25), 0.0, 1.0)

        obs_lo = np.array([18.0, 18.0, 21.0], dtype=np.float32) / 255.0
        obs_hi = np.array([58.0, 22.0, 22.0], dtype=np.float32) / 255.0
        magma_lo = np.array([158.0, 12.0, 11.0], dtype=np.float32) / 255.0
        magma_hi = np.array([255.0, 28.0, 20.0], dtype=np.float32) / 255.0
        magma_crest = np.array([255.0, 56.0, 32.0], dtype=np.float32) / 255.0

        cloth_rgb = obs_lo * (1.0 - lum[..., None]) + obs_hi * lum[..., None]
        crest_rgb = (
            magma_lo * (1.0 - emblem_w)[..., None]
            + magma_hi * (emblem_w * (1.0 - 0.45 * emblem_w))[..., None]
            + magma_crest * (0.50 * np.square(emblem_w))[..., None]
        )
        st_rgb = np.clip(cloth_rgb * (1.0 - emblem_w[..., None]) + crest_rgb * emblem_w[..., None], 0.0, 1.0)
        new_a = a_f

    elif sprite_name == "millwings":
        yy_m, xx_m = np.mgrid[0:h, 0:w].astype(np.float32)
        rr_m = np.sqrt((xx_m - (w - 1) * 0.5) ** 2 + (yy_m - (h - 1) * 0.5) ** 2) / (min(h, w) * 0.5)

        pane_mask = (lum > 0.58) & (a_f > 0.25)
        dist_rib = distance_transform_edt(pane_mask).astype(np.float32)
        slat_ember = np.exp(-np.square((dist_rib - 1.15) / 0.95)) * (a_f > 0.20)
        hub_ember = np.exp(-np.square(rr_m / 0.34)) * np.clip((lum - 0.45) * 2.5, 0.0, 1.0)
        ember_t = np.clip(0.82 * slat_ember + 0.55 * hub_ember, 0.0, 1.0)

        cedar_dark = np.array([24.0, 22.0, 23.0], dtype=np.float32) / 255.0
        cedar_rib = np.array([46.0, 41.0, 38.0], dtype=np.float32) / 255.0
        ember_red = np.array([255.0, 42.0, 28.0], dtype=np.float32) / 255.0
        ember_gold = np.array([255.0, 212.0, 112.0], dtype=np.float32) / 255.0

        wood_rgb = cedar_dark * (1.0 - 0.65 * lum[..., None]) + cedar_rib * (0.65 * lum[..., None])
        glow_rgb = ember_red * (1.0 - ember_t[..., None]) + ember_gold * ember_t[..., None]
        st_rgb = np.clip(wood_rgb * (1.0 - 0.85 * ember_t[..., None]) + glow_rgb * (0.88 * ember_t[..., None]), 0.0, 1.0)
        new_a = a_f
    else:
        st_rgb = rgb
        new_a = a_f

    a_u8 = np.round(np.clip(new_a, 0.0, 1.0) * 255.0).astype(np.uint8)
    pma_rgb = np.round(np.clip(st_rgb, 0.0, 1.0) * (a_u8.astype(np.float32) / 255.0)[..., None] * 255.0).astype(np.uint8)
    pma_rgb = ecs.clamp_charcoal_warm_rgb(pma_rgb)
    for ch in range(3):
        pma_rgb[..., ch] = np.where(a_u8 > 0, np.minimum(pma_rgb[..., ch], a_u8), 0)
    return np.dstack([pma_rgb, a_u8])


def _transform_worldmap_tree_pma(van_tree_rgba: np.ndarray) -> np.ndarray:
    """Transform `sa7:28` (`tree`, `256x512 RGBA32` PMA border branches):
    Shou Sugi Ban charred oak bark (`#141518 -> #2B2725`) + `#6F7682` silver-ash leaves (`0%` green/purple/cyan, strict PMA).
    """
    rgb = van_tree_rgba[..., :3].astype(np.float32) / 255.0
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    detail = np.clip((lum - gaussian_filter(lum, sigma=1.1)) * 2.2, -0.15, 0.18)

    h, w = van_tree_rgba.shape[:2]
    _, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    leaf_w = np.clip((g - r * 0.92) * 5.0, 0.0, 1.0) * (xx >= 20.0).astype(np.float32)

    bark_lo = np.array([18.0, 17.0, 19.0], dtype=np.float32) / 255.0
    bark_hi = np.array([52.0, 47.0, 44.0], dtype=np.float32) / 255.0
    t_b = np.clip(0.18 + 0.78 * lum + 0.65 * detail, 0.0, 1.0)[..., None]
    bark_rgb = bark_lo * (1.0 - t_b) + bark_hi * t_b

    leaf_lo = np.array([42.0, 47.0, 55.0], dtype=np.float32) / 255.0
    leaf_hi = np.array([111.0, 118.0, 130.0], dtype=np.float32) / 255.0
    t_l = np.clip(0.16 + 0.82 * lum + 0.75 * detail, 0.0, 1.0)[..., None]
    leaf_rgb = leaf_lo * (1.0 - t_l) + leaf_hi * t_l

    st_rgb = np.clip(bark_rgb * (1.0 - leaf_w[..., None]) + leaf_rgb * leaf_w[..., None], 0.0, 1.0)
    a_u8 = van_tree_rgba[..., 3].copy()
    pma_rgb = np.round(st_rgb * (a_u8.astype(np.float32) / 255.0)[..., None] * 255.0).astype(np.uint8)
    pma_rgb = _sanitize_rgb_zero_forbidden_hsv(pma_rgb, allow_cool_moon_steel=True)
    for ch in range(3):
        pma_rgb[..., ch] = np.where(a_u8 > 0, np.minimum(pma_rgb[..., ch], a_u8), 0)
    return np.dstack([pma_rgb, a_u8])


def _transform_purple_darkness_dots_rgba(van_dots_rgba: np.ndarray) -> np.ndarray:
    """Transform `sa7:40` (`PurpleDarknessDots`, `64x64 RGBA32`) from purple dots into
    silver-ash (`#8E96A4 -> #C8D0DC`) and muted solar-gold ember motes (`#D99226 -> #FFD470`), `0.000%` purple!
    """
    h, w = van_dots_rgba.shape[:2]
    rgb = van_dots_rgba[..., :3].astype(np.float32) / 255.0
    a_u8 = van_dots_rgba[..., 3].copy()
    lum = np.clip(rgb.max(axis=-1), 0.0, 1.0)

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ember_mix = 0.5 + 0.5 * np.sin(xx * 0.24 + yy * 0.19)
    c_silver = np.array([186.0, 194.0, 206.0], dtype=np.float32) / 255.0
    c_gold = np.array([242.0, 196.0, 98.0], dtype=np.float32) / 255.0

    mote_col = c_silver * (1.0 - ember_mix[..., None]) + c_gold * ember_mix[..., None]
    out_rgb = np.round(np.clip(mote_col * (0.45 + 0.55 * lum[..., None]), 0.0, 1.0) * 255.0).astype(np.uint8)
    out_rgb = _sanitize_rgb_zero_forbidden_hsv(out_rgb, allow_cool_moon_steel=False)
    out_rgb[a_u8 == 0] = 0
    return np.dstack([out_rgb, a_u8])


def _apply_worldmap_sa7(obb_dir: Path, vanilla: VanillaArchiveReader) -> dict[str, Any]:
    env_sa7 = UnityPy.load((obb_dir / "sharedassets7.assets").read_bytes())
    sf_sa7 = list(env_sa7.files.values())[0]

    tt_gen = uzma4._load_uiatlas_and_tk2d_typetree_gen(REPO_ROOT / "FirstWoodWar_2.4_phone.apk")
    ui_nodes = tt_gen.get_nodes_up("Assembly-CSharp-firstpass", "UIAtlas")

    van_slices: list[np.ndarray] = []
    slice_arrays_f: list[np.ndarray] = []
    map1_centerpiece_metrics: dict[str, Any] = {}
    for s_name, tex_pid, _mat_pid in WORLDMAP_SLICE_SPECS:
        v_slice = vanilla.load_vanilla_texture_rgba("OBB", "sharedassets7.assets", tex_pid)
        assert v_slice.shape == (1024, 1024, 4), f"Unexpected {s_name} shape: {v_slice.shape}"
        van_slices.append(v_slice)
        s_rgb_f = _transform_worldmap_slice_base(v_slice, s_name)
        if s_name == "map1":
            s_rgb_f, map1_centerpiece_metrics = _apply_map1_pafta01_centerpieces(s_rgb_f, v_slice)
        slice_arrays_f.append(s_rgb_f)

    # Vanilla-referenced 24 px cosine-damped seam harmonization across all 5 adjacent boundaries (map1|2 .. map5|6)
    seam_radius = 24
    k_idx = np.arange(seam_radius, dtype=np.float32)
    cos_w_macro = 0.5 * (1.0 + np.cos(np.pi * k_idx / float(seam_radius)))
    micro_radius = 6.0
    cos_w_micro = 0.5 * (1.0 + np.cos(np.pi * np.minimum(k_idx, micro_radius) / micro_radius)) * (k_idx < micro_radius)

    for idx in range(len(slice_arrays_f) - 1):
        van_left = van_slices[idx][:, -1, :3].astype(np.float32) / 255.0
        van_right = van_slices[idx + 1][:, 0, :3].astype(np.float32) / 255.0
        v_diff = van_right - van_left
        v_lum_step = (0.299 * v_diff[:, 0] + 0.587 * v_diff[:, 1] + 0.114 * v_diff[:, 2])[:, None]

        cur_left = slice_arrays_f[idx][:, -1, :]
        cur_right = slice_arrays_f[idx + 1][:, 0, :]
        cur_diff = cur_right - cur_left
        mid_tint = np.maximum(0.5 * (cur_left + cur_right), 1e-4)
        mid_tint_norm = mid_tint / np.maximum(mid_tint.mean(axis=-1, keepdims=True), 1e-4)
        target_diff = np.clip(0.22 * v_lum_step * mid_tint_norm, -0.035, 0.035)

        seam_err = cur_diff - target_diff
        err_macro = gaussian_filter(seam_err, sigma=(5.0, 0.0))
        err_micro = seam_err - err_macro
        corr = 0.5 * (
            err_macro[:, None, :] * cos_w_macro[None, :, None]
            + err_micro[:, None, :] * cos_w_micro[None, :, None]
        )
        slice_arrays_f[idx][:, -seam_radius:, :] = np.clip(
            slice_arrays_f[idx][:, -seam_radius:, :] + corr[:, ::-1, :], 0.0, 1.0
        )
        slice_arrays_f[idx + 1][:, :seam_radius, :] = np.clip(
            slice_arrays_f[idx + 1][:, :seam_radius, :] - corr, 0.0, 1.0
        )

    slice_u8_final: list[np.ndarray] = []
    slice_reports: dict[str, Any] = {}
    for idx, (s_name, tex_pid, mat_pid) in enumerate(WORLDMAP_SLICE_SPECS):
        rgb_u8 = np.round(np.clip(slice_arrays_f[idx], 0.0, 1.0) * 255.0).astype(np.uint8)
        allow_cool = s_name in ("map5", "map6")
        rgb_u8 = _sanitize_rgb_zero_forbidden_hsv(rgb_u8, allow_cool_moon_steel=allow_cool)
        if s_name == "map6":
            v_m6 = van_slices[idx]
            vr6, vg6, vb6 = v_m6[..., 0].astype(int), v_m6[..., 1].astype(int), v_m6[..., 2].astype(int)
            yy6, xx6 = np.mgrid[0:1024, 0:1024]
            mush_cap = (xx6 > 420) & (yy6 > 400) & (yy6 < 620) & (vg6 > vr6 + 55) & (vg6 > vb6 + 25)
            assert int(mush_cap.sum()) > 400, "Could not locate map6 mushroom caps for verification!"
            mush_mean = rgb_u8[mush_cap].mean(axis=0)
            assert float(mush_mean[0]) < float(mush_mean[1]) < float(mush_mean[2]), (
                f"map6 moon-steel mushrooms must satisfy R < G < B, got {mush_mean.tolist()}"
            )

        rgba_opaque = np.dstack([rgb_u8, np.full((1024, 1024), 255, dtype=np.uint8)])
        assert np.all(rgba_opaque[..., 3] == 255), f"{s_name} alpha must be 100% opaque (255)!"
        rep_s = _write_rgba32_tex2d_verified(
            sf_sa7.objects[tex_pid],
            rgba_opaque,
            name=s_name,
            enforce_pma=True,
            allow_cool=allow_cool,
        )
        tt_chk = sf_sa7.objects[tex_pid].read_typetree()
        assert int(tt_chk["m_TextureFormat"]) == int(TextureFormat.RGBA32) and tt_chk["m_IsReadable"] is False
        slice_u8_final.append(rgb_u8)
        slice_reports[s_name] = rep_s

        mt_s = sf_sa7.objects[mat_pid].read_typetree()
        mt_s["m_SavedProperties"]["m_Colors"] = [
            (k, {"r": 1.0, "g": 1.0, "b": 1.0, "a": 1.0} if k.get("name") == "_Color" else v)
            for k, v in mt_s["m_SavedProperties"]["m_Colors"]
        ]
        sf_sa7.objects[mat_pid].save_typetree(mt_s)

    mmi_mb_pid, mmi_atlas_tt = _find_go_uiatlas_monobehaviour(sf_sa7, MENUMAPICONS_GO_PID, ui_nodes)
    van_mmi = vanilla.load_vanilla_texture_rgba("OBB", "sharedassets7.assets", MENUMAPICONS_TEX_PID)
    mh, mw = van_mmi.shape[:2]
    assert (mw, mh) == (256, 256)
    mcoords = int(mmi_atlas_tt["mCoordinates"])

    out_mmi = np.zeros((mh, mw, 4), dtype=np.uint8)
    mmi_sprite_stats: dict[str, Any] = {}
    for sp in mmi_atlas_tt["sprites"]:
        sname = sp["name"]
        x0, y0, x1, y1 = _ngui_outer_to_topdown_xyxy(sp["outer"], mw, mh, mcoords)
        if x1 <= x0 or y1 <= y0:
            continue
        rendered_patch = _render_menumapicons_sprite_pma(van_mmi[y0:y1, x0:x1], sname)
        out_mmi[y0:y1, x0:x1] = rendered_patch

        vis = rendered_patch[..., 3] > 48
        mean_rgb = [round(float(x), 1) for x in rendered_patch[vis, :3].mean(axis=0)] if np.any(vis) else [0.0, 0.0, 0.0]
        mmi_sprite_stats[sname] = {
            "rect_xyxy": [x0, y0, x1, y1],
            "active_px": int(vis.sum()),
            "mean_pma_rgb": mean_rgb,
        }

    assert mmi_sprite_stats["fire1player2"]["mean_pma_rgb"][0] > 2.2 * mmi_sprite_stats["fire1player2"]["mean_pma_rgb"][1], (
        f"fire1player2 not Crimson Magma: {mmi_sprite_stats['fire1player2']}"
    )
    assert mmi_sprite_stats["flag1player2"]["mean_pma_rgb"][0] > 1.8 * mmi_sprite_stats["flag1player2"]["mean_pma_rgb"][1], (
        f"flag1player2 not Crimson Magma: {mmi_sprite_stats['flag1player2']}"
    )
    assert mmi_sprite_stats["fire1player1"]["mean_pma_rgb"][0] > mmi_sprite_stats["fire1player1"]["mean_pma_rgb"][1] > mmi_sprite_stats["fire1player1"]["mean_pma_rgb"][2]
    wd_x0, wd_y0, wd_x1, wd_y1 = mmi_sprite_stats["whiteDot"]["rect_xyxy"]
    assert np.all(out_mmi[wd_y0:wd_y1, wd_x0:wd_x1] == 255), "MenuMapIcons whiteDot was not preserved as [255,255,255,255]!"

    mmi_rep = _write_rgba32_tex2d_verified(
        sf_sa7.objects[MENUMAPICONS_TEX_PID],
        out_mmi,
        name="MenuMapIcons",
        enforce_pma=True,
        allow_cool=False,
    )

    van_tree = vanilla.load_vanilla_texture_rgba("OBB", "sharedassets7.assets", TREE_TEX_PID)
    tree_pma = _transform_worldmap_tree_pma(van_tree)
    tree_rep = _write_rgba32_tex2d_verified(
        sf_sa7.objects[TREE_TEX_PID],
        tree_pma,
        name="tree",
        enforce_pma=True,
        allow_cool=True,
    )

    van_dots = vanilla.load_vanilla_texture_rgba("OBB", "sharedassets7.assets", PURPLE_DOTS_TEX_PID)
    dots_rgba = _transform_purple_darkness_dots_rgba(van_dots)
    dots_rep = _write_rgba32_tex2d_verified(
        sf_sa7.objects[PURPLE_DOTS_TEX_PID],
        dots_rgba,
        name="PurpleDarknessDots",
        enforce_pma=False,
        allow_cool=False,
    )

    mt_dots = sf_sa7.objects[PURPLE_DOTS_MAT_PID].read_typetree()
    if mt_dots["m_SavedProperties"]["m_Colors"]:
        mt_dots["m_SavedProperties"]["m_Colors"] = [
            (k, {"r": 0.85, "g": 0.84, "b": 0.80, "a": float(v.get("a", 1.0))})
            for k, v in mt_dots["m_SavedProperties"]["m_Colors"]
        ]
        sf_sa7.objects[PURPLE_DOTS_MAT_PID].save_typetree(mt_dots)

    saved_sa7 = sf_sa7.save()
    sf_sa7_ver = list(UnityPy.load(saved_sa7).files.values())[0]
    assert sf_sa7_ver.objects[mmi_mb_pid].read_typetree(ui_nodes)["sprites"] == mmi_atlas_tt["sprites"], "MenuMapIcons UVs drifted!"
    mmi_dec_post = ecs.decode_unity_tex2d_rgba_topdown(sf_sa7_ver.objects[MENUMAPICONS_TEX_PID].read_typetree())
    assert int((mmi_dec_post[..., :3].max(axis=-1) > mmi_dec_post[..., 3]).sum()) == 0, "MenuMapIcons PMA violation after save!"
    (obb_dir / "sharedassets7.assets").write_bytes(saved_sa7)

    seam_reports: dict[str, Any] = {}
    for idx in range(len(slice_u8_final) - 1):
        l_name, l_pid, _ = WORLDMAP_SLICE_SPECS[idx]
        r_name, r_pid, _ = WORLDMAP_SLICE_SPECS[idx + 1]
        seam_key = f"{l_name}|{r_name}"
        vl = van_slices[idx][:, -1, :3].astype(np.float32)
        vr = van_slices[idx + 1][:, 0, :3].astype(np.float32)
        ml = slice_u8_final[idx][:, -1, :3].astype(np.float32)
        mr = slice_u8_final[idx + 1][:, 0, :3].astype(np.float32)

        van_full_mae = float(np.abs(vr - vl).mean())
        van_top450_mae = float(np.abs(vr[:450] - vl[:450]).mean())
        mod_full_mae = float(np.abs(mr - ml).mean())
        mod_top450_mae = float(np.abs(mr[:450] - ml[:450]).mean())

        if seam_key == "map4|map5":
            assert mod_top450_mae <= 8.0, f"map4|map5 top450_mae={mod_top450_mae:.4f} exceeds mandatory <= 8.0 ceiling!"
            assert mod_full_mae <= 9.5, f"map4|map5 full_mae={mod_full_mae:.4f} exceeds mandatory <= 9.5 ceiling!"
        assert mod_full_mae <= van_full_mae + 0.5, (
            f"Seam {seam_key} full_mae={mod_full_mae:.4f} exceeds vanilla {van_full_mae:.4f}!"
        )
        assert mod_top450_mae <= van_top450_mae + 0.5, (
            f"Seam {seam_key} top450_mae={mod_top450_mae:.4f} exceeds vanilla {van_top450_mae:.4f}!"
        )
        seam_reports[seam_key] = {
            "pair_pids": f"sa7:{l_pid}|sa7:{r_pid}",
            "vanilla_full_mae": round(van_full_mae, 4),
            "modded_full_mae": round(mod_full_mae, 4),
            "vanilla_top450_mae": round(van_top450_mae, 4),
            "modded_top450_mae": round(mod_top450_mae, 4),
        }

    return {
        "slices_6": slice_reports,
        "seam_continuity_5": seam_reports,
        "map1_pafta01_centerpieces": map1_centerpiece_metrics,
        "menu_map_icons": {"tex": mmi_rep, "uiatlas_mb_pid": mmi_mb_pid, "sprites": mmi_sprite_stats},
        "tree_border_sa7_28": tree_rep,
        "purple_darkness_dots_sa7_40": dots_rep,
    }


# =============================================================================
# 4. Subsystem 2 — `25` `T4M` Terrain & Road Splats (`%10–25 V` Luminance Law)
# =============================================================================

def _transform_t4m_splat_rgb(van_rgba: np.ndarray, splat_name: str, kind: str) -> np.ndarray:
    """Transform a `128x128` T4M splat texture (`road` or `ground`) preserving wrap-around stone/gravel/soil
    high-pass relief (`mode='wrap'`) while locking brightness strictly inside `%10–25 V`.
    """
    rgb = van_rgba[..., :3].astype(np.float32) / 255.0
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]

    low_wrap = gaussian_filter(lum, sigma=12.0, mode="wrap")
    med_wrap = gaussian_filter(lum, sigma=2.6, mode="wrap")
    fine_wrap = lum - med_wrap
    stone_wrap = med_wrap - low_wrap

    relief_raw = 0.62 * stone_wrap + 0.88 * fine_wrap
    std_r = max(1e-4, float(np.std(relief_raw)))
    z_rel = np.clip(relief_raw / (2.35 * std_r), -1.0, 1.0)

    nl = splat_name.lower()
    if kind == "road":
        v_target = np.clip(0.194 + 0.028 * z_rel, 0.155, 0.232)
        r_ch = v_target * 0.99
        g_ch = v_target * 1.00
        b_ch = np.maximum(0.0, v_target * 1.00 - (2.5 / 255.0))
    else:
        if "154" in nl or "14" in nl:
            v_mid, v_amp = 0.148, 0.025
            r_s, g_s = 0.98, 1.00
        elif "254" in nl or "sand1" in nl:
            v_mid, v_amp = 0.136, 0.024
            r_s, g_s = 1.00, 0.97
        elif "354" in nl or "send" in nl:
            v_mid, v_amp = 0.156, 0.024
            r_s, g_s = 1.00, 0.98
        else:
            v_mid, v_amp = 0.128, 0.022
            r_s, g_s = 0.99, 1.00

        v_target = np.clip(v_mid + v_amp * z_rel, 0.104, 0.192)
        r_ch = v_target * r_s
        g_ch = v_target * g_s
        b_ch = np.maximum(0.0, np.minimum(r_ch, g_ch) - (2.5 / 255.0))

    rgb_u8 = np.round(np.dstack([r_ch, g_ch, b_ch]) * 255.0).astype(np.uint8)
    return ecs.clamp_charcoal_warm_rgb(rgb_u8)


# =============================================================================
# 5. Subsystem 3 — Classic `LightmapFar-0` (`sharedassets9..33.assets`)
# =============================================================================

def _transform_classic_lightmap_rgb(van_lm_rgba: np.ndarray, container_name: str) -> np.ndarray:
    """Transform `128x128` `LightmapFar-0` in `sharedassets9..33.assets` for Unity 4 mobile `DecodeLightmap` (`2.0 * lm.rgb`)."""
    rgb = van_lm_rgba[..., :3].astype(np.float32) / 255.0
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]

    active = lum > 0.035
    if int(active.sum()) > 64:
        act_vals = lum[active]
        p10 = float(np.percentile(act_vals, 10))
        p50 = float(np.percentile(act_vals, 50))
        p95 = float(np.percentile(act_vals, 95))
        span = max(0.08, p95 - p10)
        norm_t = np.clip((lum - p50) / span, -1.0, 1.0)
        v_mapped = np.where(active, np.clip(0.482 + 0.068 * norm_t, 0.355, 0.535), 0.465)
        act_smooth = gaussian_filter(active.astype(np.float32), sigma=0.85)
        v_smooth = gaussian_filter(v_mapped, sigma=0.65)
        v_final = np.where(act_smooth > 0.05, v_mapped * 0.85 + v_smooth * 0.15, 0.465)
    else:
        v_final = np.full_like(lum, 0.48)

    val_u8 = np.clip(np.round(v_final * 255.0), 88, 138).astype(np.uint8)
    b_u8 = np.maximum(0, val_u8.astype(np.int32) - 2).astype(np.uint8)
    rgb_u8 = np.dstack([val_u8, val_u8, b_u8])
    return ecs.clamp_charcoal_warm_rgb(rgb_u8)


# =============================================================================
# 6. Subsystem 4 — Classic Shared Atlases, `31` Scene Props & `6` Small VFX/LUTs
# =============================================================================

def _build_all_classic_atlas_protection_masks(vanilla: VanillaArchiveReader) -> dict[tuple[str, int], np.ndarray]:
    prot = uzma4._build_shared_atlas_protection_masks(vanilla)
    tree_mask = prot.get(("sharedassets21.assets", 12))
    if tree_mask is not None:
        prot[("sharedassets9.assets", 26)] = tree_mask.copy()
        prot[("sharedassets19.assets", 14)] = tree_mask.copy()
    return prot


def _remap_classic_env_atlas_to_eclipse(src_rgba: np.ndarray, seed_key: str) -> np.ndarray:
    raw_ssb = uzma4.remap_building_atlas_to_shou_sugi_ban(src_rgba, seed_key=seed_key)
    f = raw_ssb.astype(np.float32) / 255.0
    v = f.max(axis=-1)

    ember_w = np.clip((f[..., 0] - f[..., 1] - 0.06) * 4.0, 0.0, 1.0) * np.clip((f[..., 0] - f[..., 2] - 0.14) * 3.0, 0.0, 1.0)
    v_env = np.where(v > 0.19, 0.19 + 0.052 * np.tanh((v - 0.19) / 0.14), v * 0.96 + 0.012)
    scale = np.where(v > 1e-4, v_env / np.maximum(v, 1e-4), 1.0)
    clamped_env = np.clip(f * scale[..., None], 0.0, 0.248)

    out_f = clamped_env * (1.0 - ember_w[..., None]) + np.clip(f * 0.85, 0.0, 0.65) * ember_w[..., None]
    return ecs.clamp_charcoal_warm_rgb(np.round(out_f * 255.0).astype(np.uint8))


def _apply_sandatlas25_white_leaf_and_apple(
    base_rgb_u8: np.ndarray,
    van_sa25_rgba: np.ndarray,
    sf_sa33,
) -> tuple[np.ndarray, dict[str, int]]:
    h, w = base_rgb_u8.shape[:2]
    leaf_meshes = []
    apple_meshes = []
    ident = np.eye(4, dtype=np.float32)

    for obj in sf_sa33.objects.values():
        if obj.type.name != "Mesh":
            continue
        mname = (obj.peek_name() or "").lower()
        if "white_leafe" in mname:
            pm = parse_unity_mesh_obj(obj)
            if len(pm["verts"]) > 0:
                leaf_meshes.append((mname, pm, ident))
        elif "apple" in mname or "aplle" in mname:
            pm = parse_unity_mesh_obj(obj)
            if len(pm["verts"]) > 0:
                apple_meshes.append((mname, pm, ident))

    out_f = base_rgb_u8.astype(np.float32) / 255.0
    v_rgb = van_sa25_rgba[..., :3].astype(np.float32) / 255.0
    vlum = 0.299 * v_rgb[..., 0] + 0.587 * v_rgb[..., 1] + 0.114 * v_rgb[..., 2]
    v_detail = np.clip((vlum - gaussian_filter(vlum, sigma=1.4)) * 2.2, -0.15, 0.18)

    leaf_px = 0
    if leaf_meshes:
        m_leaf, _, _ = rasterize_uv_masks(leaf_meshes, w, h)
        m_leaf = binary_dilation(m_leaf, iterations=2)
        leaf_px = int(m_leaf.sum())
        ash_v = np.clip(0.24 + 0.26 * vlum + 0.35 * v_detail, 0.18, 0.48)
        leaf_rgb = np.dstack([ash_v * 0.99, ash_v * 1.00, np.maximum(0.0, ash_v * 0.98 - 0.01)])
        out_f = np.where(m_leaf[..., None], leaf_rgb, out_f)

    apple_px = 0
    if apple_meshes:
        m_apple, _, _ = rasterize_uv_masks(apple_meshes, w, h)
        m_apple = binary_dilation(m_apple, iterations=2)
        apple_px = int(m_apple.sum())
        core_t = np.clip((vlum - float(np.percentile(vlum[m_apple], 55))) * 3.0 + 0.8 * np.maximum(0.0, v_detail), 0.0, 1.0)
        rind_col = np.array([34.0, 18.0, 16.0], dtype=np.float32) / 255.0
        magma_col = np.array([235.0, 38.0, 24.0], dtype=np.float32) / 255.0
        gold_col = np.array([255.0, 206.0, 104.0], dtype=np.float32) / 255.0
        app_rgb = (
            rind_col * (1.0 - core_t)[..., None]
            + magma_col * (core_t * (1.0 - 0.45 * core_t))[..., None]
            + gold_col * (0.52 * np.square(core_t))[..., None]
        )
        out_f = np.where(m_apple[..., None], np.clip(app_rgb, 0.0, 1.0), out_f)

    return ecs.clamp_charcoal_warm_rgb(np.round(out_f * 255.0).astype(np.uint8)), {
        "white_leafe_uv_pixels": leaf_px,
        "apple_uv_pixels": apple_px,
    }


def _audit_and_clamp_live_shared_atlas(
    live_rgba: np.ndarray,
    prot_mask: np.ndarray | None,
    mode: str,
    seed_key: str,
    van_rgba: np.ndarray | None = None,
) -> tuple[np.ndarray, bool]:
    h, w = live_rgba.shape[:2]
    live_rgb = live_rgba[..., :3]
    pm = prot_mask if (prot_mask is not None and prot_mask.shape == (h, w)) else np.zeros((h, w), dtype=bool)

    if mode == "remap_unprotected":
        assert van_rgba is not None
        rem_rgb = _remap_classic_env_atlas_to_eclipse(van_rgba, seed_key=seed_key)
        merged = np.where(pm[..., None], live_rgb, rem_rgb)
        return merged, True

    f = live_rgb.astype(np.float32) / 255.0
    v = f.max(axis=-1)
    is_warm_ember = (f[..., 0] > f[..., 1] + 0.09) & (f[..., 0] > f[..., 2] + 0.16)
    over_bright = (~pm) & (~is_warm_ember) & (v > 0.265)
    hsv_live = ecs.measure_forbidden_hsv_and_bg(live_rgb)
    needs_hsv_fix = hsv_live["purple_magenta_ratio"] > 0.0 or hsv_live["cyan_neon_ratio"] > 0.0

    if not np.any(over_bright) and not needs_hsv_fix:
        return live_rgb, False

    v_clamped = np.where(over_bright, 0.215 + 0.030 * np.tanh((v - 0.215) / 0.12), v)
    scale = np.where(v > 1e-4, v_clamped / np.maximum(v, 1e-4), 1.0)
    clamped_u8 = np.round(np.clip(f * scale[..., None], 0.0, 1.0) * 255.0).astype(np.uint8)
    clamped_u8 = _sanitize_rgb_zero_forbidden_hsv(clamped_u8, allow_cool_moon_steel=False)
    clamped_u8 = ecs.clamp_charcoal_warm_rgb(clamped_u8)
    merged = np.where(pm[..., None], live_rgb, clamped_u8)
    return merged, True


def _transform_classic_prop_rgb(van_rgba: np.ndarray, prop_name: str, style: str) -> np.ndarray:
    h, w = van_rgba.shape[:2]
    rgb = van_rgba[..., :3].astype(np.float32) / 255.0
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    detail = np.clip((lum - gaussian_filter(lum, sigma=1.35)) * 2.3, -0.16, 0.20)
    crevice = np.clip((gaussian_filter(lum, sigma=1.5) - lum) * 4.5, 0.0, 1.0)

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ny = (yy - (h - 1) * 0.5) / max(1.0, h * 0.5)
    nx = (xx - (w - 1) * 0.5) / max(1.0, w * 0.5)
    rr = np.sqrt(nx * nx + ny * ny)

    c_ivory = np.array([255.0, 252.0, 232.0], dtype=np.float32) / 255.0
    c_gold = np.array([255.0, 212.0, 112.0], dtype=np.float32) / 255.0
    c_crimson = np.array([255.0, 28.0, 20.0], dtype=np.float32) / 255.0
    c_deep_red = np.array([158.0, 12.0, 10.0], dtype=np.float32) / 255.0

    v_dark = np.clip(0.105 + 0.115 * lum + 0.35 * detail, 0.075, 0.235)
    base_warm = np.dstack([v_dark * 1.00, v_dark * 0.97, np.maximum(0.0, v_dark * 0.93 - 0.008)])

    if style == "leaden_ash_mist":
        v_mist = np.clip(0.095 + 0.105 * lum + 0.22 * detail, 0.07, 0.215)
        out_f = np.dstack([v_mist * 0.99, v_mist * 1.00, np.maximum(0.0, v_mist * 0.98 - 0.01)])

    elif style == "leaden_ash_mist_ember":
        v_mist = np.clip(0.095 + 0.100 * lum + 0.22 * detail, 0.07, 0.210)
        mist_f = np.dstack([v_mist * 0.99, v_mist * 1.00, np.maximum(0.0, v_mist * 0.98 - 0.01)])
        coal_t = np.clip((r - b - 0.28) * 2.4, 0.0, 1.0) * np.clip((lum - 0.45) * 2.2, 0.0, 1.0)
        out_f = mist_f * (1.0 - 0.45 * coal_t[..., None]) + (c_deep_red * 0.55) * (0.45 * coal_t[..., None])

    elif style == "soot_ivory_bone":
        v_bone = np.clip(0.145 + 0.095 * lum + 0.28 * detail, 0.11, 0.242)
        out_f = np.dstack([v_bone * 1.00, v_bone * 0.96, v_bone * 0.88])

    elif style == "obsidian_ufo_corona":
        v_obs = np.clip(0.068 + 0.075 * lum + 0.25 * detail, 0.05, 0.165)
        obs_f = np.dstack([v_obs * 0.98, v_obs * 1.00, np.maximum(0.0, v_obs * 0.98 - 0.01)])
        rim_ring = np.exp(-np.square((rr - 0.62) / 0.045)) + 0.75 * np.clip((lum - 0.72) * 3.5, 0.0, 1.0)
        rim_t = np.clip(rim_ring, 0.0, 1.0)
        cor_col = c_gold * (1.0 - 0.55 * rim_t[..., None]) + c_ivory * (0.55 * rim_t[..., None])
        out_f = obs_f * (1.0 - 0.82 * rim_t[..., None]) + cor_col * (0.82 * rim_t[..., None])

    elif style in ("charred_mill_ember", "iron_locomotive_ember"):
        ember_t = np.clip(0.65 * crevice + 0.75 * np.clip((r - b - 0.18) * 3.0, 0.0, 1.0) * (lum > 0.38), 0.0, 1.0)
        ember_col = c_crimson * (1.0 - ember_t[..., None]) + c_gold * ember_t[..., None]
        out_f = base_warm * (1.0 - 0.55 * ember_t[..., None]) + ember_col * (0.52 * np.power(ember_t, 1.35)[..., None])

    elif style in ("ebony_hammer_magma", "ebony_puppet_crimson", "basalt_crimson_pentagram", "soot_doll_crimson", "gothic_cathedral_ember"):
        hot_src = np.clip((r - g * 1.15 - 0.08) * 3.5, 0.0, 1.0) + 0.55 * np.clip((lum - 0.68) * 3.2, 0.0, 1.0)
        crack_t = np.clip(0.75 * hot_src + 0.42 * np.power(crevice, 1.4), 0.0, 1.0)
        magma_col = c_deep_red * (1.0 - crack_t[..., None]) + c_crimson * crack_t[..., None]
        out_f = base_warm * (1.0 - 0.68 * crack_t[..., None]) + magma_col * (0.68 * np.power(crack_t, 1.25)[..., None])

    elif style in ("eclipse_rift_portal", "eclipse_corona_disc", "obsidian_lens_solar"):
        glow_src = np.clip((lum - 0.34) * 2.2, 0.0, 1.0)
        void_f = base_warm * 0.72
        cor_col = c_gold * (1.0 - 0.60 * glow_src[..., None]) + c_ivory * (0.60 * np.square(glow_src)[..., None])
        out_f = void_f * (1.0 - 0.85 * glow_src[..., None]) + cor_col * (0.85 * glow_src[..., None])

    elif style in ("bronze_gong_corona", "basalt_rune_gold", "charred_shrine_gold", "grimoire_solar", "dreamcatcher_ash_ember"):
        hi_rune = np.clip((lum - gaussian_filter(lum, sigma=3.0)) * 3.4, 0.0, 1.0)
        ring_acc = np.exp(-np.square((rr - 0.58) / 0.04)) * 0.55 if style == "bronze_gong_corona" else 0.0
        rune_t = np.clip(0.80 * hi_rune + ring_acc, 0.0, 1.0)
        rune_col = c_gold * (1.0 - 0.5 * rune_t[..., None]) + c_ivory * (0.5 * rune_t[..., None])
        out_f = base_warm * (1.0 - 0.62 * rune_t[..., None]) + rune_col * (0.58 * np.power(rune_t, 1.3)[..., None])

    elif style == "dali_elephant_eclipse":
        v_el = np.clip(0.068 + 0.145 * np.power(lum, 0.9) + 0.32 * detail, 0.055, 0.245)
        out_f = np.dstack([v_el * 0.99, v_el * 1.00, np.maximum(0.0, v_el * 0.98 - 0.008)])

    elif style == "raven_silver_tip":
        edge_tip = np.clip(np.abs(lum - gaussian_filter(lum, sigma=1.5)) * 3.8, 0.0, 1.0) * (lum > 0.35)
        v_rav = np.clip(0.078 + 0.095 * lum + 0.28 * edge_tip, 0.06, 0.42)
        out_f = np.dstack([v_rav * 0.99, v_rav * 1.00, np.maximum(0.0, v_rav * 0.98 - 0.008)])

    else:
        out_f = base_warm

    out_u8 = np.round(np.clip(out_f, 0.0, 1.0) * 255.0).astype(np.uint8)
    out_u8 = _sanitize_rgb_zero_forbidden_hsv(out_u8, allow_cool_moon_steel=False)
    return ecs.clamp_charcoal_warm_rgb(out_u8)


def _transform_small_particle_or_lut(van_rgba: np.ndarray, mode: str) -> np.ndarray:
    h, w = van_rgba.shape[:2]
    rgb = van_rgba[..., :3].astype(np.float32) / 255.0
    a_u8 = van_rgba[..., 3].copy()

    if mode == "eclipse_lut_rgb24":
        t = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
        t = np.broadcast_to(t, (h, w))
        r_c = np.clip(0.024 + 0.976 * np.power(t, 1.04), 0.0, 1.0)
        g_c = np.clip(0.027 + 0.961 * np.power(t, 1.06), 0.0, 1.0)
        b_c = np.clip(0.035 + 0.875 * np.power(t, 1.12), 0.0, 1.0)
        lut_u8 = np.round(np.dstack([r_c, g_c, b_c]) * 255.0).astype(np.uint8)
        return _sanitize_rgb_zero_forbidden_hsv(lut_u8, allow_cool_moon_steel=False)

    intensity = np.maximum(rgb.max(axis=-1), a_u8.astype(np.float32) / 255.0 * 0.5)
    val = np.clip(rgb.max(axis=-1), 0.0, 1.0)
    eff_a = np.where(a_u8 < 250, a_u8, np.round(np.clip(val * 1.05, 0.0, 1.0) * 255.0).astype(np.uint8))

    c_silver = np.array([200.0, 208.0, 220.0], dtype=np.float32) / 255.0
    c_gold = np.array([255.0, 212.0, 112.0], dtype=np.float32) / 255.0
    c_ivory = np.array([255.0, 252.0, 232.0], dtype=np.float32) / 255.0

    if mode == "solar_silver_flash_rgba":
        col_f = c_silver * (1.0 - val)[..., None] + c_gold * (val * (1.0 - 0.6 * val))[..., None] + c_ivory * (0.65 * np.square(val))[..., None]
    elif mode == "silver_gold_motes_rgba":
        col_f = c_silver * (1.0 - 0.5 * val)[..., None] + c_ivory * (0.5 * val)[..., None]
    else:
        col_f = c_gold * (1.0 - 0.65 * val)[..., None] + c_ivory * (0.65 * val)[..., None]
        col_f *= np.clip(0.35 + 0.65 * intensity, 0.0, 1.0)[..., None]

    rgb_u8 = np.round(np.clip(col_f, 0.0, 1.0) * 255.0).astype(np.uint8)
    rgb_u8 = _sanitize_rgb_zero_forbidden_hsv(rgb_u8, allow_cool_moon_steel=True)
    rgb_u8[eff_a == 0] = 0
    return np.dstack([rgb_u8, eff_a])


# =============================================================================
# 7. Subsystem 5 — Classic `FX-Water` System (`sa13, sa14, sa16, sa18, sa19, sa33`)
# =============================================================================

def _synthesize_water_fallback_rgb(van_rgba: np.ndarray) -> np.ndarray:
    rgb = van_rgba[..., :3].astype(np.float32) / 255.0
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    t = np.clip((lum - float(lum.min())) / max(1e-4, float(lum.max() - lum.min())), 0.0, 1.0)[..., None]
    c_lo = np.array([11.0, 13.0, 17.0], dtype=np.float32)
    c_hi = np.array([27.0, 34.0, 40.0], dtype=np.float32)
    out_u8 = np.round(c_lo * (1.0 - t) + c_hi * t).astype(np.uint8)
    return _sanitize_rgb_zero_forbidden_hsv(out_u8, allow_cool_moon_steel=True)


def _synthesize_ocean_gradient_eclipse_rgba(van_rgba: np.ndarray) -> np.ndarray:
    h, w = van_rgba.shape[:2]
    u = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
    u = np.broadcast_to(u, (h, w))

    stops_x = np.array([0.0, 0.52, 0.84, 1.0], dtype=np.float32)
    stops_rgb = np.array(
        [
            [11.0, 13.0, 17.0],
            [27.0, 34.0, 44.0],
            [200.0, 208.0, 220.0],
            [255.0, 212.0, 112.0],
        ],
        dtype=np.float32,
    )
    rgb_u8 = np.empty((h, w, 3), dtype=np.uint8)
    for ch in range(3):
        rgb_u8[..., ch] = np.round(np.interp(u, stops_x, stops_rgb[:, ch])).astype(np.uint8)
    rgb_u8 = _sanitize_rgb_zero_forbidden_hsv(rgb_u8, allow_cool_moon_steel=True)
    a_u8 = van_rgba[..., 3].copy()
    return np.dstack([rgb_u8, a_u8])


def _synthesize_water_fresnel_rgba(van_rgba: np.ndarray) -> np.ndarray:
    h, w = van_rgba.shape[:2]
    u = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
    u = np.broadcast_to(u, (h, w))
    fres = np.power(u, 2.2)

    c_lo = np.array([11.0, 13.0, 17.0], dtype=np.float32)
    c_hi = np.array([200.0, 208.0, 220.0], dtype=np.float32)
    rgb_u8 = np.round(c_lo * (1.0 - fres[..., None]) + c_hi * fres[..., None]).astype(np.uint8)
    rgb_u8 = _sanitize_rgb_zero_forbidden_hsv(rgb_u8, allow_cool_moon_steel=True)
    a_u8 = van_rgba[..., 3].copy()
    return np.dstack([rgb_u8, a_u8])


def _calibrate_daylight_water_material_tt(mat_tt: dict[str, Any]) -> list[str]:
    target_palette: dict[str, tuple[float, float, float]] = {
        "_RefrColor": (11.0 / 255.0, 13.0 / 255.0, 17.0 / 255.0),
        "_HorizonColor": (22.0 / 255.0, 27.0 / 255.0, 34.0 / 255.0),
        "_BaseColor": (11.0 / 255.0, 13.0 / 255.0, 17.0 / 255.0),
        "_ReflectionColor": (200.0 / 255.0, 208.0 / 255.0, 220.0 / 255.0),
        "_SpecularColor": (255.0 / 255.0, 252.0 / 255.0, 232.0 / 255.0),
        "_horizonColor": (22.0 / 255.0, 27.0 / 255.0, 34.0 / 255.0),
    }
    updated_keys: list[str] = []
    new_colors = []
    for k_dict, col_val in mat_tt["m_SavedProperties"]["m_Colors"]:
        pname = k_dict.get("name", "")
        if pname in target_palette:
            tr, tg, tb = target_palette[pname]
            orig_a = float(col_val.get("a", 1.0))
            new_colors.append((k_dict, {"r": tr, "g": tg, "b": tb, "a": orig_a}))
            updated_keys.append(pname)
        else:
            new_colors.append((k_dict, col_val))
    mat_tt["m_SavedProperties"]["m_Colors"] = new_colors
    return updated_keys


# =============================================================================
# 8. Subsystem 6 — `35` Campaign Map Preview Cards (`data/interface/mapsimages/1..35`, `256×102 RGB24`, `78,336 B`)
# =============================================================================

def _transform_map_preview_card_rgb(van_rgba: np.ndarray, map_num: int) -> tuple[np.ndarray, bool]:
    h, w = van_rgba.shape[:2]
    assert (w, h) == (256, 102), f"Expected 256x102 map preview for map {map_num}, got {w}x{h}"
    rgb = van_rgba[..., :3].astype(np.float32) / 255.0
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    detail = np.clip((lum - gaussian_filter(lum, sigma=1.1)) * 2.1, -0.14, 0.16)

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ny = (yy - (h - 1) * 0.5) / (h * 0.5)
    nx = (xx - (w - 1) * 0.5) / (w * 0.5)
    vig = 1.0 - 0.18 * np.clip(nx * nx * 0.65 + ny * ny * 0.85, 0.0, 1.2)

    allow_cool = False

    if 1 <= map_num <= 25:
        v_t = np.clip((0.095 + 0.145 * np.power(lum, 0.85) + 0.34 * detail) * vig, 0.055, 0.265)
        foliage = np.clip((g - np.maximum(r, b) * 0.92) * 4.0, 0.0, 1.0)
        water = ((b > r + 0.05) | ((map_num in (5, 6, 7, 10, 25)) & (lum < 0.18) & (g >= r))).astype(np.float32)
        water = gaussian_filter(water, sigma=1.2)

        t_slate = np.array([0.86, 0.94, 1.00], dtype=np.float32)
        t_wood = np.array([1.00, 0.95, 0.88], dtype=np.float32)
        out_f = v_t[..., None] * (t_slate * foliage[..., None] + t_wood * (1.0 - foliage[..., None]))

        if map_num in (5, 6, 7, 10, 25):
            obs_w = np.array([11.0, 13.0, 17.0], dtype=np.float32) / 255.0
            glint = np.exp(-(np.square((xx - w * 0.52) / 34.0) + np.square((yy - h * 0.50) / 14.0))) * water
            cor_glint = np.array([218.0, 206.0, 172.0], dtype=np.float32) / 255.0
            out_f = out_f * (1.0 - 0.80 * water[..., None]) + obs_w * (0.80 * water[..., None]) + cor_glint * (0.35 * glint[..., None])
            allow_cool = True
        elif map_num in (8, 9, 12, 13):
            ember_pt = np.clip((r - b - 0.30) * 3.0, 0.0, 1.0) * (lum > 0.48)
            crimson = np.array([225.0, 28.0, 22.0], dtype=np.float32) / 255.0
            out_f = out_f * (1.0 - 0.55 * ember_pt[..., None]) + crimson * (0.55 * ember_pt[..., None])

    elif map_num in (26, 27):
        t_l = np.clip((0.10 + 0.29 * lum + 0.30 * detail) * vig, 0.06, 0.44)[..., None]
        c_lo = np.array([24.0, 27.0, 32.0], dtype=np.float32) / 255.0
        c_hi = np.array([86.0, 83.0, 78.0], dtype=np.float32) / 255.0
        out_f = c_lo * (1.0 - t_l) + c_hi * t_l
        amber_w = np.clip((r - b - 0.16) * 2.8, 0.0, 1.0)
        amber_c = np.array([136.0, 94.0, 40.0], dtype=np.float32) / 255.0
        out_f = out_f * (1.0 - 0.36 * amber_w[..., None]) + amber_c * (0.36 * amber_w[..., None])

    elif map_num in (28, 29):
        allow_cool = True
        t_l = np.clip((0.10 + 0.55 * lum + 0.35 * detail) * vig, 0.05, 0.65)[..., None]
        c_lo = np.array([15.0, 19.0, 26.0], dtype=np.float32) / 255.0
        c_hi = np.array([76.0, 92.0, 112.0], dtype=np.float32) / 255.0
        out_f = c_lo * (1.0 - t_l) + c_hi * t_l

    elif map_num in (30, 31, 32):
        v_b = np.clip((0.09 + 0.22 * lum + 0.35 * detail) * vig, 0.06, 0.32)[..., None]
        basalt_f = v_b * np.array([1.00, 0.96, 0.90], dtype=np.float32)
        gold_w = np.clip((lum - 0.55) * 2.5, 0.0, 1.0)
        pale_gold = np.array([214.0, 185.0, 123.0], dtype=np.float32) / 255.0
        out_f = basalt_f * (1.0 - 0.55 * gold_w[..., None]) + pale_gold * (0.55 * gold_w[..., None])

    elif map_num == 33:
        v_g = np.clip((0.085 + 0.19 * lum + 0.35 * detail) * vig, 0.055, 0.30)[..., None]
        goth_f = v_g * np.array([0.94, 0.96, 1.00], dtype=np.float32)
        rose_w = np.clip((r - g * 1.35 - 0.06) * 3.2, 0.0, 1.0)
        crimson = np.array([196.0, 22.0, 20.0], dtype=np.float32) / 255.0
        out_f = goth_f * (1.0 - 0.62 * rose_w[..., None]) + crimson * (0.62 * rose_w[..., None])

    elif map_num == 34:
        allow_cool = True
        t_m = np.clip((0.12 + 0.72 * lum + 0.38 * detail) * vig, 0.06, 0.88)[..., None]
        ms_dark = np.array([18.0, 24.0, 32.0], dtype=np.float32) / 255.0
        ms_mid = np.array([110.0, 133.0, 158.0], dtype=np.float32) / 255.0
        ms_peak = np.array([194.0, 212.0, 232.0], dtype=np.float32) / 255.0
        out_f = (
            ms_dark * (1.0 - t_m)
            + ms_mid * (t_m * (1.0 - 0.45 * t_m))
            + ms_peak * (0.45 * np.square(t_m))
        )

    else:
        v_o = np.clip((0.075 + 0.14 * lum + 0.30 * detail) * vig, 0.05, 0.22)[..., None]
        obs_f = v_o * np.array([1.00, 0.88, 0.86], dtype=np.float32)
        lava_w = np.clip((r - b - 0.12) * 3.0, 0.0, 1.0) * np.clip((lum - 0.22) * 2.4, 0.0, 1.0)
        c_deep = np.array([158.0, 12.0, 10.0], dtype=np.float32) / 255.0
        c_hot = np.array([255.0, 28.0, 20.0], dtype=np.float32) / 255.0
        lava_rgb = c_deep * (1.0 - lava_w[..., None]) + c_hot * lava_w[..., None]
        out_f = obs_f * (1.0 - 0.85 * lava_w[..., None]) + lava_rgb * (0.85 * lava_w[..., None])

    rgb_u8 = np.round(np.clip(out_f, 0.0, 1.0) * 255.0).astype(np.uint8)
    rgb_u8 = _sanitize_rgb_zero_forbidden_hsv(rgb_u8, allow_cool_moon_steel=allow_cool)
    if map_num == 34:
        r34 = rgb_u8[..., 0].astype(np.int32)
        g34 = np.maximum(rgb_u8[..., 1].astype(np.int32), r34 + 3)
        b34 = np.maximum(rgb_u8[..., 2].astype(np.int32), g34 + 4)
        rgb_u8 = np.dstack([np.clip(r34, 0, 240), np.clip(g34, 3, 246), np.clip(b34, 7, 252)]).astype(np.uint8)
        rgb_u8 = _sanitize_rgb_zero_forbidden_hsv(rgb_u8, allow_cool_moon_steel=True)
    elif map_num == 35:
        rgb_u8 = ecs.clamp_charcoal_warm_rgb(rgb_u8)

    hsv_chk = ecs.measure_forbidden_hsv_and_bg(rgb_u8)
    assert hsv_chk["purple_magenta_ratio"] == 0.0 and hsv_chk["cyan_neon_ratio"] == 0.0, (
        f"data/interface/mapsimages/{map_num} HSV leak: {hsv_chk}"
    )
    med_v = float(np.median(rgb_u8.max(axis=-1).astype(np.float32) / 255.0))
    assert 0.08 <= med_v <= 0.25, (
        f"data/interface/mapsimages/{map_num} medV={med_v:.4f} outside mandatory [0.08, 0.25] envelope!"
    )
    if map_num in (26, 27):
        assert 0.14 <= med_v <= 0.22, (
            f"data/interface/mapsimages/{map_num} medV={med_v:.4f} outside target [0.14, 0.22] smoky ash-milk range!"
        )

    return rgb_u8, allow_cool


def _resolve_35_mapsimages_targets(apk_dir: Path) -> list[tuple[int, str, str, int]]:
    env_md = UnityPy.load((apk_dir / "mainData").read_bytes())
    sf_md = list(env_md.files.values())[0]
    ext_files = [Path(e.path).name for e in sf_md.externals]

    found: dict[int, tuple[int, str, str, int]] = {}
    for obj in sf_md.objects.values():
        if obj.type.name != "ResourceManager":
            continue
        rm_tt = obj.read_typetree()
        for k, ptr in rm_tt["m_Container"]:
            kl = k.lower()
            if kl.startswith(("data/interface/mapsimages/", "data/textures/mapsimages/")):
                tail = kl.rsplit("/", 1)[-1]
                if tail.isdigit():
                    mnum = int(tail)
                    fid = int(ptr["m_FileID"])
                    pid = int(ptr["m_PathID"])
                    assert 1 <= fid <= len(ext_files), f"Invalid FileID {fid} for {k}"
                    found[mnum] = (mnum, k, ext_files[fid - 1], pid)

    assert set(found.keys()) == set(range(1, 36)), (
        f"Expected 35 mapsimages (1..35) in mainData ResourceManager, found {sorted(found.keys())}"
    )
    return [found[i] for i in range(1, 36)]


# =============================================================================
# 9. Primary Wave-2 Integration Entrypoint (`apply_worldmap_and_classic_maps`)
# =============================================================================

def apply_worldmap_and_classic_maps(
    obb_dir: Path,
    apk_dir: Path,
    vanilla: VanillaArchiveReader | None = None,
) -> dict[str, Any]:
    """Execute all 6 Faz 5 UZM-A World Map & Classic Maps (`Map 1–25`) transformations on live containers."""
    obb_data = _resolve_data_dir(obb_dir)
    apk_data = _resolve_data_dir(apk_dir)
    if vanilla is None:
        vanilla = VanillaArchiveReader()

    uzmc_sha_before = {
        fn: _sha256_bytes((obb_data / fn).read_bytes())
        for fn in FORBIDDEN_UZMC_CONTAINERS
        if (obb_data / fn).is_file()
    }

    worldmap_report = _apply_worldmap_sa7(obb_data, vanilla)
    prot_masks = _build_all_classic_atlas_protection_masks(vanilla)

    ops_by_container: dict[str, list[tuple[str, Any]]] = collections.defaultdict(list)
    for fn, pid, exp_nm, kind in T4M_25_SPLAT_SPECS:
        ops_by_container[fn].append(("t4m_splat", (pid, exp_nm, kind)))
    for fn in CLASSIC_LIGHTMAP_CONTAINERS:
        ops_by_container[fn].append(("lightmap_scan", None))
    for lbl, fn, pid in CLASSIC_NEW_SAND_ATLASES:
        ops_by_container[fn].append(("new_sand_atlas", (pid, lbl)))
    for lbl, fn, pid, mode in CLASSIC_AUDITED_SHARED_ATLASES:
        ops_by_container[fn].append(("audit_shared_atlas", (pid, lbl, mode)))
    for fn, pid, exp_nm, style in CLASSIC_SINGLE_PROP_SPECS:
        ops_by_container[fn].append(("single_prop", (pid, exp_nm, style)))
    for fn, pid, exp_nm, pmode in CLASSIC_PARTICLE_AND_RAMP_SPECS:
        ops_by_container[fn].append(("small_particle_lut", (pid, exp_nm, pmode)))
    ops_by_container["sharedassets13.assets"].append(("fx_water_textures", None))
    for fn, pid, mat_nm in FX_WATER_MATERIAL_SPECS:
        ops_by_container[fn].append(("fx_water_material", (pid, mat_nm)))

    splat_reports: dict[str, Any] = {}
    lightmap_reports: dict[str, Any] = {}
    new_sand_atlas_reports: dict[str, Any] = {}
    audited_atlas_reports: dict[str, Any] = {}
    prop_reports: dict[str, Any] = {}
    particle_lut_reports: dict[str, Any] = {}
    water_tex_reports: dict[str, Any] = {}
    water_mat_reports: dict[str, Any] = {}
    untouched_control_masks_verified = 0
    untouched_waterbumps_verified = 0

    for fn in sorted(ops_by_container.keys()):
        assert fn not in FORBIDDEN_UZMC_CONTAINERS, f"CRITICAL ISOLATION VIOLATION: attempted to touch {fn}!"
        cpath = obb_data / fn
        env = UnityPy.load(cpath.read_bytes())
        sf = list(env.files.values())[0]

        control_snaps: dict[int, bytes] = {}
        bump_snaps: dict[int, bytes] = {}
        for pid_chk, obj_chk in sf.objects.items():
            if obj_chk.type.name == "Texture2D":
                nm_chk = (obj_chk.peek_name() or "").lower()
                if nm_chk.startswith(("map_level", "maplevel")):
                    control_snaps[pid_chk] = bytes(obj_chk.read_typetree()["image data"])
                elif nm_chk == "waterbump":
                    bump_snaps[pid_chk] = bytes(obj_chk.read_typetree()["image data"])

        container_dirty = False

        for op_kind, payload in ops_by_container[fn]:
            if op_kind == "t4m_splat":
                pid, exp_nm, skind = payload
                van_sp = vanilla.load_vanilla_texture_rgba("OBB", fn, pid)
                assert van_sp.shape[:2] == (128, 128), f"Expected 128x128 splat on {fn}:{pid}, got {van_sp.shape}"
                sp_rgb = _transform_t4m_splat_rgb(van_sp, exp_nm, skind)
                rep, _ = _write_etc1_custom_verified(sf.objects[pid], sp_rgb, name=exp_nm, strict_b_le_g=True)
                assert 0.10 <= rep["median_v"] <= 0.24, f"Splat {fn}:{pid} ({exp_nm}) median_v={rep['median_v']} outside [0.10, 0.24]!"
                assert rep["p95_v"] <= 0.25, f"Splat {fn}:{pid} ({exp_nm}) p95_v={rep['p95_v']} > 0.25 ceiling!"
                splat_reports[f"{fn}:{pid}:{exp_nm}"] = {**rep, "kind": skind}
                container_dirty = True

            elif op_kind == "lightmap_scan":
                for pid_lm, obj_lm in sorted(sf.objects.items()):
                    if obj_lm.type.name != "Texture2D":
                        continue
                    lm_name = obj_lm.peek_name() or ""
                    if not lm_name.lower().startswith("lightmap"):
                        continue
                    van_lm = vanilla.load_vanilla_texture_rgba("OBB", fn, pid_lm)
                    lm_rgb = _transform_classic_lightmap_rgb(van_lm, fn)
                    rep_lm, _ = _write_etc1_custom_verified(sf.objects[pid_lm], lm_rgb, name=lm_name, strict_b_le_g=True)
                    assert rep_lm["data_len"] == 8192, f"Expected 8,192 B Lightmap ETC1 on {fn}:{pid_lm}, got {rep_lm['data_len']}"
                    mean_lm = sum(rep_lm["mean_rgb"]) / (3.0 * 255.0)
                    assert 0.44 <= mean_lm <= 0.52, f"Lightmap {fn}:{pid_lm} mean={mean_lm:.4f} outside [0.44, 0.52]!"
                    lightmap_reports[f"{fn}:{pid_lm}:{lm_name}"] = {**rep_lm, "mean_norm": round(mean_lm, 4)}
                    container_dirty = True

            elif op_kind == "new_sand_atlas":
                pid, lbl = payload
                tt_live = sf.objects[pid].read_typetree()
                live_rgba = ecs.decode_unity_tex2d_rgba_topdown(tt_live)
                orig_etc = bytes(tt_live["image data"]) if int(tt_live["m_TextureFormat"]) == int(TextureFormat.ETC_RGB4) else None
                van_sa = vanilla.load_vanilla_texture_rgba("OBB", fn, pid)
                rem_rgb = _remap_classic_env_atlas_to_eclipse(van_sa, seed_key=lbl)
                extra_meta: dict[str, Any] = {}
                if lbl == "SandAtlas_25":
                    rem_rgb, extra_meta = _apply_sandatlas25_white_leaf_and_apple(rem_rgb, van_sa, sf)

                pmask = prot_masks.get((fn, pid))
                has_prot = pmask is not None and bool(np.any(pmask))
                if has_prot:
                    rem_rgb = np.where(pmask[..., None], live_rgba[..., :3], rem_rgb)

                rep_sa, _ = _write_etc1_custom_verified(
                    sf.objects[pid],
                    rem_rgb,
                    name=lbl,
                    strict_b_le_g=not has_prot,
                    orig_etc_bytes=orig_etc,
                    prot_mask_td=pmask if has_prot else None,
                )
                new_sand_atlas_reports[lbl] = {**rep_sa, **extra_meta}
                container_dirty = True

            elif op_kind == "audit_shared_atlas":
                pid, lbl, amode = payload
                tt_live = sf.objects[pid].read_typetree()
                live_rgba = ecs.decode_unity_tex2d_rgba_topdown(tt_live)
                orig_etc = bytes(tt_live["image data"]) if int(tt_live["m_TextureFormat"]) == int(TextureFormat.ETC_RGB4) else None
                pmask = prot_masks.get((fn, pid))
                van_opt = vanilla.load_vanilla_texture_rgba("OBB", fn, pid) if amode == "remap_unprotected" else None

                upd_rgb, was_mod = _audit_and_clamp_live_shared_atlas(
                    live_rgba, pmask, mode=amode, seed_key=f"f5_{lbl}", van_rgba=van_opt
                )
                has_prot = pmask is not None and bool(np.any(pmask))
                if was_mod or int(tt_live["m_TextureFormat"]) != int(TextureFormat.ETC_RGB4):
                    rep_au, dec_chk = _write_etc1_custom_verified(
                        sf.objects[pid],
                        upd_rgb,
                        name=lbl,
                        strict_b_le_g=not has_prot,
                        orig_etc_bytes=orig_etc,
                        prot_mask_td=pmask if has_prot else None,
                    )
                    container_dirty = True
                else:
                    dec_chk = live_rgba[..., :3]
                    hsv_ok = ecs.measure_forbidden_hsv_and_bg(dec_chk)
                    assert hsv_ok["purple_magenta_ratio"] == 0.0 and hsv_ok["cyan_neon_ratio"] == 0.0
                    v_l = dec_chk.max(axis=-1).astype(np.float32) / 255.0
                    rep_au = {
                        "name": lbl,
                        "size": f"{live_rgba.shape[1]}x{live_rgba.shape[0]}",
                        "format": "ETC_RGB4",
                        "data_len": len(bytes(tt_live["image data"])),
                        "median_v": round(float(np.median(v_l)), 4),
                        "p95_v": round(float(np.percentile(v_l, 95)), 4),
                        "purple_magenta_ratio": 0.0,
                        "cyan_neon_ratio": 0.0,
                    }

                unp_mask = ~pmask if (pmask is not None and pmask.shape == dec_chk.shape[:2]) else np.ones(dec_chk.shape[:2], dtype=bool)
                unp_v = dec_chk[unp_mask].max(axis=-1).astype(np.float32) / 255.0
                audited_atlas_reports[lbl] = {
                    **rep_au,
                    "mode": amode,
                    "modified": was_mod,
                    "protected_pct": round(100.0 * float(pmask.mean()), 2) if pmask is not None else 0.0,
                    "unprotected_median_v": round(float(np.median(unp_v)), 4),
                    "unprotected_p95_v": round(float(np.percentile(unp_v, 95)), 4),
                }

            elif op_kind == "single_prop":
                pid, exp_nm, pstyle = payload
                van_pr = vanilla.load_vanilla_texture_rgba("OBB", fn, pid)
                pr_rgb = _transform_classic_prop_rgb(van_pr, exp_nm, pstyle)
                rep_pr, _ = _write_etc1_custom_verified(sf.objects[pid], pr_rgb, name=exp_nm, strict_b_le_g=True)
                prop_reports[f"{fn}:{pid}:{exp_nm}"] = {**rep_pr, "style": pstyle}
                container_dirty = True

            elif op_kind == "small_particle_lut":
                pid, exp_nm, pmode = payload
                van_pt = vanilla.load_vanilla_texture_rgba("OBB", fn, pid)
                pt_arr = _transform_small_particle_or_lut(van_pt, pmode)
                if pmode == "eclipse_lut_rgb24":
                    rep_pt = _write_rgb24_tex2d_verified(sf.objects[pid], pt_arr, name=exp_nm, allow_cool=False)
                else:
                    rep_pt = _write_rgba32_tex2d_verified(sf.objects[pid], pt_arr, name=exp_nm, enforce_pma=False, allow_cool=True)
                particle_lut_reports[f"{fn}:{pid}:{exp_nm}"] = rep_pt
                container_dirty = True

            elif op_kind == "fx_water_textures":
                van_wf = vanilla.load_vanilla_texture_rgba("OBB", fn, 14)
                wf_rgb = _synthesize_water_fallback_rgb(van_wf)
                rep_wf, _ = _write_etc1_custom_verified(
                    sf.objects[14], wf_rgb, name="Water fallback", strict_b_le_g=False, allow_cool_mean=True
                )
                water_tex_reports["Water fallback (sa13:14)"] = rep_wf

                van_og = vanilla.load_vanilla_texture_rgba("OBB", fn, 8)
                og_rgba = _synthesize_ocean_gradient_eclipse_rgba(van_og)
                water_tex_reports["oceangradient_green (sa13:8)"] = _write_rgba32_tex2d_verified(
                    sf.objects[8], og_rgba, name="oceangradient_green", enforce_pma=False, allow_cool=True
                )

                van_fr = vanilla.load_vanilla_texture_rgba("OBB", fn, 9)
                fr_rgba = _synthesize_water_fresnel_rgba(van_fr)
                water_tex_reports["Water Fresnel (sa13:9)"] = _write_rgba32_tex2d_verified(
                    sf.objects[9], fr_rgba, name="Water Fresnel", enforce_pma=False, allow_cool=True
                )
                container_dirty = True

            elif op_kind == "fx_water_material":
                pid, mat_nm = payload
                mt_w = sf.objects[pid].read_typetree()
                assert mt_w["m_Name"] == mat_nm, f"Expected water material {mat_nm} at {fn}:{pid}, got {mt_w['m_Name']}"
                upd_keys = _calibrate_daylight_water_material_tt(mt_w)
                assert len(upd_keys) >= 2, f"Expected >=2 calibrated water color keys on {mat_nm}, got {upd_keys}"
                sf.objects[pid].save_typetree(mt_w)
                water_mat_reports[f"{fn}:{pid}:{mat_nm}"] = {"updated_color_properties": upd_keys}
                container_dirty = True

        if container_dirty:
            saved_bytes = sf.save()
            sf_post = list(UnityPy.load(saved_bytes).files.values())[0]
            for pid_c, img_before in control_snaps.items():
                assert bytes(sf_post.objects[pid_c].read_typetree()["image data"]) == img_before, (
                    f"_Control mask {fn}:{pid_c} image data was mutated!"
                )
                untouched_control_masks_verified += 1
            for pid_b, img_before in bump_snaps.items():
                assert bytes(sf_post.objects[pid_b].read_typetree()["image data"]) == img_before, (
                    f"Waterbump normal map {fn}:{pid_b} image data was mutated!"
                )
                untouched_waterbumps_verified += 1
            cpath.write_bytes(saved_bytes)
        else:
            untouched_control_masks_verified += len(control_snaps)
            untouched_waterbumps_verified += len(bump_snaps)

    mapsimages_targets = _resolve_35_mapsimages_targets(apk_data)
    mapsimages_reports: dict[str, Any] = {}
    for mnum, rm_key, guid_fn, pid_mi in mapsimages_targets:
        canonical_rm_key = f"data/interface/mapsimages/{mnum}"
        assert rm_key.lower() == canonical_rm_key, f"Unexpected ResourceManager key {rm_key} != {canonical_rm_key}"
        van_mi = vanilla.load_vanilla_texture_rgba("OBB", guid_fn, pid_mi)
        mi_rgb, allow_cool_mi = _transform_map_preview_card_rgb(van_mi, mnum)
        env_mi = UnityPy.load((obb_data / guid_fn).read_bytes())
        sf_mi = list(env_mi.files.values())[0]
        rep_mi = _write_rgb24_tex2d_verified(sf_mi.objects[pid_mi], mi_rgb, name=str(mnum), allow_cool=allow_cool_mi)
        assert rep_mi["data_len"] == 78336, f"Expected exact 78,336 B on {canonical_rm_key}, got {rep_mi['data_len']}!"
        assert 0.08 <= rep_mi["median_v"] <= 0.25, (
            f"{canonical_rm_key} median_v={rep_mi['median_v']} outside mandatory [0.08, 0.25]!"
        )
        assert rep_mi["purple_magenta_ratio"] == 0.0 and rep_mi["cyan_neon_ratio"] == 0.0, (
            f"{canonical_rm_key} forbidden HSV ratio > 0: {rep_mi}"
        )
        if mnum == 34:
            m34 = mi_rgb.mean(axis=(0, 1))
            assert float(m34[0]) < float(m34[1]) < float(m34[2]), f"Map 34 preview failed R < G < B: {m34.tolist()}"
        (obb_data / guid_fn).write_bytes(sf_mi.save())
        mapsimages_reports[canonical_rm_key] = {**rep_mi, "rm_key": canonical_rm_key, "guid": guid_fn}

    assert len(splat_reports) == 25, f"Expected 25 T4M splats, got {len(splat_reports)}"
    assert len(lightmap_reports) == 25, f"Expected 25 LightmapFar-0 textures across sa9..33, got {len(lightmap_reports)}"
    assert len(new_sand_atlas_reports) == 3, f"Expected 3 classic SandAtlases, got {len(new_sand_atlas_reports)}"
    assert len(audited_atlas_reports) == 10, f"Expected 10 audited classic shared atlases, got {len(audited_atlas_reports)}"
    assert len(prop_reports) == 31, f"Expected 31 classic scene props, got {len(prop_reports)}"
    assert len(particle_lut_reports) == 6, f"Expected 6 small particle/LUT textures, got {len(particle_lut_reports)}"
    assert len(water_tex_reports) == 3 and len(water_mat_reports) == 7
    assert len(mapsimages_reports) == 35, f"Expected 35 mapsimages preview cards, got {len(mapsimages_reports)}"
    assert untouched_waterbumps_verified == 3, f"Expected 3 untouched Waterbump normal maps, got {untouched_waterbumps_verified}"

    uzmc_sha_after = {
        fn: _sha256_bytes((obb_data / fn).read_bytes())
        for fn in FORBIDDEN_UZMC_CONTAINERS
        if (obb_data / fn).is_file()
    }
    assert uzmc_sha_after == uzmc_sha_before, "CRITICAL: sharedassets34..43.assets was touched!"

    splat_medians = [v["median_v"] for v in splat_reports.values()]
    splat_p95s = [v["p95_v"] for v in splat_reports.values()]

    return {
        "specialist": "UZM-A",
        "phase": "Faz 5 — Wave 1 (World Map & Classic Maps 1–25)",
        "module": "tools/pipeline/faz5_worldmap_classic_specialist.py",
        "status": "PASS",
        "sa34_to_sa43_zero_touch_verified": True,
        "untouched_t4m_control_masks_verified": untouched_control_masks_verified,
        "untouched_waterbump_normals_verified": untouched_waterbumps_verified,
        "worldmap_sa7": worldmap_report,
        "t4m_25_splats": {
            "count": len(splat_reports),
            "median_v_range": [round(min(splat_medians), 4), round(max(splat_medians), 4)],
            "max_p95_v": round(max(splat_p95s), 4),
            "items": splat_reports,
        },
        "classic_lightmaps_sa9_to_sa33": {
            "count": len(lightmap_reports),
            "items": lightmap_reports,
        },
        "classic_3_sand_atlases": new_sand_atlas_reports,
        "classic_10_audited_atlases": audited_atlas_reports,
        "classic_31_scene_props": {
            "count": len(prop_reports),
            "items": prop_reports,
        },
        "classic_6_particles_and_lut": particle_lut_reports,
        "classic_fx_water": {
            "textures": water_tex_reports,
            "materials": water_mat_reports,
        },
        "mapsimages_35_cards": {
            "count": len(mapsimages_reports),
            "resource_path_pattern": "data/interface/mapsimages/1..35",
            "all_rgb24_78336_bytes": True,
            "median_v_range": [
                round(min(v["median_v"] for v in mapsimages_reports.values()), 4),
                round(max(v["median_v"] for v in mapsimages_reports.values()), 4),
            ],
            "items": mapsimages_reports,
        },
    }


# =============================================================================
# 10. Isolated `/tmp/uzm_a_test/` Verification Harness (Zero `_build/` Mutation!)
# =============================================================================

def _run_isolated_faz4_copy_verification(work_dir: Path, render_previews: bool = False) -> dict[str, Any]:
    faz4_rel = REPO_ROOT / "_build" / "faz4_release"
    faz4_obb = faz4_rel / "main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb"
    faz4_apk = faz4_rel / "FirstWoodWar_2.4_eclipse_faz4.apk"
    assert faz4_obb.is_file() and faz4_apk.is_file(), f"Missing Faz 4 release package in {faz4_rel}"

    if work_dir.exists():
        shutil.rmtree(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)

    merged_dir = work_dir / "obb_merged"
    apk_dir = work_dir / "apk_data"
    layout_json = work_dir / "obb_zip_layout.json"

    obbp.extract_and_merge_obb(faz4_obb, merged_dir, layout_json)
    (apk_dir / "assets" / "bin" / "Data").mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(faz4_apk, "r") as za:
        (apk_dir / "assets" / "bin" / "Data" / "mainData").write_bytes(za.read("assets/bin/Data/mainData"))

    obb_data = merged_dir / "assets" / "bin" / "Data"
    apk_data = apk_dir / "assets" / "bin" / "Data"

    sa34_43_before = {fn: _sha256_bytes((obb_data / fn).read_bytes()) for fn in FORBIDDEN_UZMC_CONTAINERS}
    sf9_before = list(UnityPy.load((obb_data / "sharedassets9.assets").read_bytes()).files.values())[0]
    sa9_high_before = {
        pid: _sha256_bytes(bytes(obj.read_typetree()["image data"]) if obj.type.name == "Texture2D" else obj.get_raw_data())
        for pid, obj in sf9_before.objects.items()
        if pid >= 501 or pid in (17, 27, 31)
    }
    sf15_before = list(UnityPy.load((obb_data / "sharedassets15.assets").read_bytes()).files.values())[0]
    lohness_before = _sha256_bytes(bytes(sf15_before.objects[9].read_typetree()["image data"]))

    size_before_bytes = sum(p.stat().st_size for p in obb_data.rglob("*") if p.is_file())

    vanilla = VanillaArchiveReader()
    summary = apply_worldmap_and_classic_maps(obb_data, apk_data, vanilla)

    size_after_bytes = sum(p.stat().st_size for p in obb_data.rglob("*") if p.is_file())

    # Independent post-save reload & HSV / format / luminance verification directly from disk!
    sa34_43_after = {fn: _sha256_bytes((obb_data / fn).read_bytes()) for fn in FORBIDDEN_UZMC_CONTAINERS}
    assert sa34_43_after == sa34_43_before, "sharedassets34..43 modified!"

    sf9_after = list(UnityPy.load((obb_data / "sharedassets9.assets").read_bytes()).files.values())[0]
    sa9_high_after = {
        pid: _sha256_bytes(bytes(obj.read_typetree()["image data"]) if obj.type.name == "Texture2D" else obj.get_raw_data())
        for pid, obj in sf9_after.objects.items()
        if pid >= 501 or pid in (17, 27, 31)
    }
    assert sa9_high_after == sa9_high_before, "Faz 3/4 sa9:501..603 / Catapult / Players / atlas0 modified!"

    sf15_after = list(UnityPy.load((obb_data / "sharedassets15.assets").read_bytes()).files.values())[0]
    assert _sha256_bytes(bytes(sf15_after.objects[9].read_typetree()["image data"])) == lohness_before, "LohNess (sa15:9) modified!"

    # Re-open every modified container from disk and verify 0.000000 purple/cyan on every target texture!
    disk_verified_textures = 0
    sf7_disk = list(UnityPy.load((obb_data / "sharedassets7.assets").read_bytes()).files.values())[0]
    for pid7 in (28, 30, 32, 33, 38, 39, 40, 45, 46):
        tt7 = sf7_disk.objects[pid7].read_typetree()
        assert tt7["m_IsReadable"] is False and tt7["m_MipMap"] is False
        dec7 = ecs.decode_unity_tex2d_rgba_topdown(tt7)
        h7 = vgates.scan_rgba_array_hsv(dec7)
        assert h7["purple_magenta_ratio"] == 0.0 and h7["cyan_neon_ratio"] == 0.0, f"Disk sa7:{pid7} HSV fail: {h7}"
        disk_verified_textures += 1

    sa_cache: dict[str, Any] = {}
    for fn, pid, _nm, _k in T4M_25_SPLAT_SPECS:
        if fn not in sa_cache:
            sa_cache[fn] = list(UnityPy.load((obb_data / fn).read_bytes()).files.values())[0]
        tts = sa_cache[fn].objects[pid].read_typetree()
        assert int(tts["m_TextureFormat"]) == int(TextureFormat.ETC_RGB4) and tts["m_MipMap"] is False and tts["m_IsReadable"] is False
        decs = ecs.decode_unity_tex2d_rgba_topdown(tts)
        hs = vgates.scan_rgba_array_hsv(decs)
        vs = decs[..., :3].max(axis=-1).astype(np.float32) / 255.0
        assert hs["purple_magenta_ratio"] == 0.0 and hs["cyan_neon_ratio"] == 0.0
        assert 0.10 <= float(np.median(vs)) <= 0.24 and float(np.percentile(vs, 95)) <= 0.25
        disk_verified_textures += 1

    if render_previews:
        prev = work_dir / "previews"
        prev.mkdir(parents=True, exist_ok=True)
        for nm, pid in (("map1", 33), ("map2", 30), ("map5", 39), ("map6", 46), ("MenuMapIcons", 45), ("tree", 28)):
            arr = ecs.decode_unity_tex2d_rgba_topdown(sf7_disk.objects[pid].read_typetree())
            Image.fromarray(arr, "RGBA").save(prev / f"mod_{nm}.png")
        sf33_mod = list(UnityPy.load((obb_data / "sharedassets33.assets").read_bytes()).files.values())[0]
        sa25_arr = ecs.decode_unity_tex2d_rgba_topdown(sf33_mod.objects[10].read_typetree())
        Image.fromarray(sa25_arr, "RGBA").save(prev / "mod_SandAtlas_25.png")

    summary["isolated_test_metrics"] = {
        "work_dir": str(work_dir),
        "merged_logical_bytes_before": size_before_bytes,
        "merged_logical_bytes_after": size_after_bytes,
        "merged_logical_bytes_delta": size_after_bytes - size_before_bytes,
        "disk_reverified_key_textures": disk_verified_textures,
        "faz3_faz4_sa9_objects_preserved": len(sa9_high_after),
        "lohness_sa15_9_preserved": True,
        "uzmc_sa34_43_containers_untouched": len(sa34_43_after),
    }
    return summary


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="UZM-A Faz 5 World Map & Classic Maps (Map 1–25) Specialist")
    ap.add_argument("--test-on-faz4-copy", type=Path, default=None, help="Run isolated verification on a copy of _build/faz4_release")
    ap.add_argument("--render-previews", action="store_true", help="Save visual inspection PNGs into <test_dir>/previews")
    args = ap.parse_args(argv)

    if args.test_on_faz4_copy is not None:
        rep = _run_isolated_faz4_copy_verification(args.test_on_faz4_copy, render_previews=args.render_previews)
        out_json = args.test_on_faz4_copy / "uzm_a_faz5_report.json"
        out_json.write_text(json.dumps(rep, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(
            json.dumps(
                {
                    "status": rep["status"],
                    "sa34_to_sa43_zero_touch_verified": rep["sa34_to_sa43_zero_touch_verified"],
                    "untouched_t4m_control_masks_verified": rep["untouched_t4m_control_masks_verified"],
                    "untouched_waterbump_normals_verified": rep["untouched_waterbump_normals_verified"],
                    "t4m_25_splats_median_v_range": rep["t4m_25_splats"]["median_v_range"],
                    "t4m_25_splats_max_p95_v": rep["t4m_25_splats"]["max_p95_v"],
                    "lightmaps_count": rep["classic_lightmaps_sa9_to_sa33"]["count"],
                    "sand_atlases_3": list(rep["classic_3_sand_atlases"].keys()),
                    "audited_atlases_10": rep["classic_10_audited_atlases"],
                    "scene_props_count": rep["classic_31_scene_props"]["count"],
                    "particles_lut_count": len(rep["classic_6_particles_and_lut"]),
                    "water_mats_count": len(rep["classic_fx_water"]["materials"]),
                    "mapsimages_count": rep["mapsimages_35_cards"]["count"],
                    "map1_pafta01_centerpieces": rep["worldmap_sa7"]["map1_pafta01_centerpieces"],
                    "menu_map_icons_sprites": rep["worldmap_sa7"]["menu_map_icons"]["sprites"],
                    "isolated_test_metrics": rep["isolated_test_metrics"],
                },
                indent=2,
                ensure_ascii=False,
            )
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
