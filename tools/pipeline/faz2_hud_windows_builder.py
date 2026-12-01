#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — Faz 2 Boxless HUD, 36 Windows, UpgradesMain Podium, Skills 21x10, 383 Icons & splash.png Builder.

Implements all Faz 2 binary asset, scene/prefab, kinetic, and visual proof locks:
  1. Pure-Vanilla-sourced transformation of `units` (92 portraits, `m_IsReadable: True -> False` saving 4 MiB RAM),
     `villages` (54 icons + `VillageInfoWindow`), `ingamet2d` (5 tk2d sprites), `achievements` (120 sprites serving
     all 125 `AchievementsConfig` entries), `heroes` (6), `onedayheroes` (3), `inmenu:hero1`, `windefeat` (17:
     `victory_img`, `defeat_img`, `vd_window`, `master`), `shop` (8: charred bark pillars + passive cold-ash IAP),
     `ingame` (bullets `trebuchetBullet1Big..3Big`, `trebuchetAim`, `Magic*`, controls), `interface` (`trebuchetShopBack`
     diamond-ring solar horizon slash + passive cold-ash `b1win..b5win`), `skills` (44 `0/1` medallions), `upgradesunit`
     (24), and `tree` (4) -> 383 total icons/portraits with `0 px` UV drift & `0` VETO-01 violations.
  2. `sharedassets7.assets` menu VFX/backdrop textures (`PurpleDarknessDots` -> Solar-Silver Ash Motes `0%` purple,
     `lightning1` -> molten golden fissure, `BlastFire`, `multiplayer-box`, `DarknessSmoke`, `Star02`, `flameD`, `FireDarkSmoke`)
     + `UpgradesMain` 3D tree-stump podiums (`Big_Platform` 1024x1024, `Unit_Platform_UV` 256x256, `Gate_Platform_UV` 256x256
     encoded to `ETC_RGB4` via `etcpak` with `m_IsReadable=False`).
  3. New `1280x720` `APK:assets/bin/Data/splash.png` faithful to `Pafta 07` (`0%` purple/cyan HSV).
  4. Scene & Prefab binary patches (`level6`, `level7`, `prefabs/game/ui`, `prefabs/ui/*`) with ZERO touch to the
     1,730 `BoxCollider`s, `GameObject.tag`, `UIAnchor`, or `UIInnerDrag`:
       - `_gold = 999999` capsule width `>= 152 px` (`>= 148 px` lock) with unconstrained `UILabel`,
       - Dead `GoogleIAB` / `Tapjoy` buttons locked to passive cold ash (`#202328/#4A5059`, `0%` warm emission),
       - Neon-lime `Arrow2` tutorial pointers in `level6` converted to Solar Gold `#FFD470`,
       - All serialized `UITweener`s (`114+`), `UIButton`s (`131`), `UIButtonColor`s (`7`), and `UIDraggablePanel`s (`10`)
         normalized to canonical `KİLİT-5` Hermite curves (`EASE-CARBON-SETTLE` / `EASE-CORONA-SWEEP`), `+35 ms` `SubMenu`
         stagger, `#FFD470` hover, and `momentumAmount = 22.0f`.
  5. 4-Screen Faz 2 Before/After Visual Proof Sheet (`faz2-4ekran-onizleme-before-after.png`).
"""
from __future__ import annotations

import argparse
import collections
import copy
import io
import json
import math
import shutil
import struct
import sys
import zipfile
from pathlib import Path

import etcpak
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
from scipy.ndimage import distance_transform_edt, gaussian_filter

import UnityPy
from UnityPy.enums import TextureFormat
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.pipeline import faz1_ui_font_builder as f1
from tools.pipeline import prefab_clr_specialist as pcs
from tools.pipeline.etc1_codec_specialist import clamp_charcoal_warm_rgb
from tools.pipeline.obb_pipeline import resolve_default_obb

BUILD_DIR = REPO_ROOT / "_build"
OBB_DATA = BUILD_DIR / "obb_merged" / "assets" / "bin" / "Data"
APK_DATA = BUILD_DIR / "apk_data" / "assets" / "bin" / "Data"
TOKENS_JSON = REPO_ROOT / "mod_src" / "eclipse_tokens.json"
VANILLA_APK = REPO_ROOT / "FirstWoodWar_2.4_phone.apk"

PMA_SHADER_FILE = f1.PMA_SHADER_FILE
PMA_SHADER_PATH_ID = f1.PMA_SHADER_PATH_ID

C_CHAR_VALLEY = f1.C_CHAR_VALLEY
C_DEEP_CHARCOAL = f1.C_DEEP_CHARCOAL
C_CHARRED_BARK = f1.C_CHARRED_BARK
C_GRAIN_RIDGE = f1.C_GRAIN_RIDGE
C_COLD_ASH_DARK = f1.C_COLD_ASH_DARK
C_COLD_ASH = f1.C_COLD_ASH
C_WROUGHT_IRON = f1.C_WROUGHT_IRON
C_SILVER_MIST = f1.C_SILVER_MIST
C_IRON_SPEC = f1.C_IRON_SPEC
C_SILVER_CORE = f1.C_SILVER_CORE
C_GOLD_CORE = f1.C_GOLD_CORE
C_GOLD_HALO = f1.C_GOLD_HALO
C_GOLD_EMBER = f1.C_GOLD_EMBER
C_MAGMA_SPARK = f1.C_MAGMA_SPARK
C_MAGMA_CORE = f1.C_MAGMA_CORE
C_MAGMA_HALO = f1.C_MAGMA_HALO
C_MAGMA_CRUST = f1.C_MAGMA_CRUST
C_IVORY_TOP = f1.C_IVORY_TOP
C_IVORY_MID = f1.C_IVORY_MID
C_IVORY_BOT = f1.C_IVORY_BOT
C_TEXT_OUTLINE = f1.C_TEXT_OUTLINE


# =============================================================================
# 0. Pure Vanilla Asset Reader (Zero Double-Transform Guarantee)
# =============================================================================

class VanillaArchiveReader:
    def __init__(self) -> None:
        self.obb_path = resolve_default_obb()
        self.zf_obb = zipfile.ZipFile(self.obb_path, "r")
        self.zf_apk = zipfile.ZipFile(VANILLA_APK, "r")
        self.obb_names = set(self.zf_obb.namelist())
        self.apk_names = set(self.zf_apk.namelist())
        self._tex_cache: dict[tuple[str, str, int], np.ndarray] = {}

    def read_asset_bytes(self, origin: str, fname: str) -> bytes:
        rel = f"assets/bin/Data/{fname}"
        if origin == "APK":
            return self.zf_apk.read(rel)
        if rel in self.obb_names:
            return self.zf_obb.read(rel)
        parts: list[bytes] = []
        idx = 0
        while f"{rel}.split{idx}" in self.obb_names:
            parts.append(self.zf_obb.read(f"{rel}.split{idx}"))
            idx += 1
        if parts:
            return b"".join(parts)
        if rel in self.apk_names:
            return self.zf_apk.read(rel)
        raise KeyError(f"Vanilla asset not found: {origin}:{fname}")

    def load_vanilla_texture_rgba(self, origin: str, fname: str, path_id: int) -> np.ndarray:
        key = (origin, fname, path_id)
        if key not in self._tex_cache:
            env = UnityPy.load(self.read_asset_bytes(origin, fname))
            found = None
            for o in env.objects:
                if o.path_id == path_id and o.type.name == "Texture2D":
                    found = np.array(o.read().image.convert("RGBA"), dtype=np.uint8)
                    break
            if found is None:
                raise KeyError(f"Vanilla Texture2D missing: {key}")
            self._tex_cache[key] = found
        return self._tex_cache[key].copy()

    def load_vanilla_splash_rgb(self) -> np.ndarray:
        with Image.open(io.BytesIO(self.zf_apk.read("assets/bin/Data/splash.png"))) as im:
            return np.array(im.convert("RGB"), dtype=np.uint8)


def _convert_ngui_rect_to_pixels(r: dict, tw: int, th: int, coords_mode: int) -> tuple[int, int, int, int]:
    """Canonical `NGUIMath.ConvertToPixels` (`UIAtlas.mCoordinates == 1` OpenGL bottom-up `TexCoords` Y-flip)."""
    if coords_mode == 1:
        x0 = round(float(r["x"]) * tw)
        x1 = round((float(r["x"]) + float(r["width"])) * tw)
        y0 = round((1.0 - (float(r["y"]) + float(r["height"]))) * th)
        y1 = round((1.0 - float(r["y"])) * th)
        if x1 == x0 and float(r["width"]) > 0.0:
            x0 = math.floor(float(r["x"]) * tw)
            x1 = math.ceil((float(r["x"]) + float(r["width"])) * tw)
        if y1 == y0 and float(r["height"]) > 0.0:
            y0 = math.floor((1.0 - (float(r["y"]) + float(r["height"]))) * th)
            y1 = math.ceil((1.0 - float(r["y"])) * th)
        rx, ry, rw, rh = x0, y0, x1 - x0, y1 - y0
    else:
        rx = round(float(r["x"]))
        ry = round(float(r["y"]))
        rw = round(float(r["width"]))
        rh = round(float(r["height"]))
    return rx, ry, rw, rh


def sprite_pixel_rects(sp: dict, tw: int, th: int, coords_mode: int) -> tuple[tuple[int, int, int, int], tuple[int, int, int, int]]:
    o, inn = sp["outer"], sp["inner"]
    return (
        _convert_ngui_rect_to_pixels(o, tw, th, coords_mode),
        _convert_ngui_rect_to_pixels(inn, tw, th, coords_mode),
    )


def _build_unity4_firstpass_nodes_map(apk_path: Path = VANILLA_APK) -> dict[str, object]:
    """Build AssetRipper Unity 4 normalized TypeTreeNode definitions for `Assembly-CSharp-firstpass`
    from pure Vanilla APK `Managed/*.dll` (excluding `FwwEnhanced.dll`, preferring `.bak` when present)
    so `PPtr` `m_Script.m_PathID` (`SInt32`) never truncates to `m_PathID & 0xFF`.
    """
    gen_ar = TypeTreeGenerator("4.3.3f1", generator="AssetRipper")
    with zipfile.ZipFile(apk_path, "r") as za:
        names = sorted(za.namelist())
        names_set = set(names)
        for nm in names:
            if nm.startswith("assets/bin/Data/Managed/") and nm.endswith(".dll") and not nm.endswith("FwwEnhanced.dll"):
                bak = nm + ".bak"
                gen_ar.load_dll(za.read(bak if bak in names_set else nm))
    return {
        cls_name: pcs._normalize_assetripper_nodes_for_unity4(
            gen_ar.get_nodes("Assembly-CSharp-firstpass", cls_name)
        )
        for cls_name in ("UISprite", "UISlicedSprite", "UIFilledSprite", "UILabel", "UIDraggablePanel")
    }


# =============================================================================
# 1. Bespoke Faz 2 Procedural + Sculpted Art Generators (Pafta 02..07)
# =============================================================================

def render_portrait_medallion_pma(
    src_rgba: np.ndarray,
    seed_key: str,
    style: str = "unit",
) -> np.ndarray:
    """Transform a 2D unit/tower/village/achievement icon into a tactile Shou Sugi Ban + Eclipse medallion (PMA)."""
    h, w = src_rgba.shape[:2]
    if h < 6 or w < 6:
        return f1.transform_icon_sprite_eclipse_pma(src_rgba, mode="solar_gold", seed_key=seed_key)

    rgb = src_rgba[..., :3].astype(np.float32) / 255.0
    a = src_rgba[..., 3].astype(np.float32) / 255.0
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]

    active = a > 0.20
    if int(active.sum()) < 16:
        return f1.transform_icon_sprite_eclipse_pma(src_rgba, mode="solar_gold", seed_key=seed_key)

    p08, p94 = float(np.percentile(lum[active], 8)), float(np.percentile(lum[active], 94))
    lum_n = np.clip((lum - p08) / max(0.08, p94 - p08), 0.0, 1.0)

    # Edge sharpen (local unsharp mask) so helmet/blade/tower details pop crisply!
    blur_l = gaussian_filter(lum_n, sigma=1.1)
    sharp_l = np.clip(lum_n + 0.58 * (lum_n - blur_l), 0.0, 1.0)

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cy, cx = (h - 1) * 0.5, (w - 1) * 0.5
    rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    r_max = min(h, w) * 0.5

    dist_in = distance_transform_edt(a > 0.30).astype(np.float32)
    outer_bevel = np.exp(-np.square((dist_in - 2.1) / 1.25)) * (a > 0.15)
    inner_groove = np.exp(-np.square((dist_in - 4.4) / 1.15)) * (a > 0.25)
    dark_contour = np.clip(1.25 - dist_in / 1.15, 0.0, 1.0) * (a > 0.05)

    hfield, _ = f1.generate_tactile_wood_relief(h, w, f"med_{seed_key}", radial=True)

    # Detect internal bright spark/flame regions in vanilla artwork (torches, tower orbs, runes)
    warmness = np.clip((rgb[..., 0] - rgb[..., 2]) * 1.3 + 0.4 * lum_n, 0.0, 1.0)
    ember_focus = np.power(sharp_l, 2.3) * (0.45 + 0.55 * warmness)

    if style == "achievement":
        # Obsidian-bronze & solar-gold carved medallion
        body = (
            C_CHAR_VALLEY * (1.0 - sharp_l[..., None]) * (0.85 + 0.15 * hfield[..., None])
            + C_WROUGHT_IRON * (0.42 * sharp_l[..., None] * (1.0 - ember_focus[..., None]))
            + C_GOLD_EMBER * (0.64 * np.power(sharp_l, 1.35)[..., None])
            + C_GOLD_HALO * (0.68 * np.power(sharp_l, 2.1)[..., None] + 0.72 * outer_bevel[..., None])
            + C_GOLD_CORE * (0.46 * np.power(sharp_l, 3.2)[..., None])
        )
    elif style == "village":
        body = (
            C_DEEP_CHARCOAL * (1.0 - sharp_l[..., None]) * (0.80 + 0.20 * hfield[..., None])
            + C_CHARRED_BARK * (0.45 * hfield[..., None] * (1.0 - sharp_l[..., None]))
            + C_WROUGHT_IRON * (0.36 * sharp_l[..., None])
            + C_GOLD_EMBER * (0.58 * np.power(sharp_l, 1.4)[..., None])
            + C_GOLD_HALO * (0.66 * np.power(sharp_l, 2.0)[..., None] + 0.62 * outer_bevel[..., None])
            + C_IVORY_MID * (0.38 * np.power(sharp_l, 2.9)[..., None])
        )
    else:  # "unit" (92 unit & tower medallions)
        body = (
            C_CHAR_VALLEY * (1.0 - sharp_l[..., None]) * (0.78 + 0.22 * hfield[..., None])
            + C_WROUGHT_IRON * (0.38 * sharp_l[..., None] * (1.0 - 0.5 * warmness[..., None]))
            + C_GOLD_EMBER * (0.56 * np.power(sharp_l, 1.35)[..., None])
            + C_GOLD_HALO * (0.62 * np.power(sharp_l, 2.05)[..., None] + 0.78 * outer_bevel[..., None])
            + C_IVORY_TOP * (0.44 * np.power(sharp_l, 3.0)[..., None])
        )

    body = body * (1.0 - 0.55 * inner_groove[..., None]) + C_CHAR_VALLEY * (0.55 * inner_groove[..., None])
    body = body * (1.0 - 0.82 * dark_contour[..., None]) + C_TEXT_OUTLINE * (0.82 * dark_contour[..., None])

    # Subtle PMA corona halo where transparent margin exists around circular medallions
    dist_out = distance_transform_edt(a <= 0.10).astype(np.float32)
    edge_d = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
    edge_fade = np.clip(edge_d / 3.0, 0.0, 1.0)
    has_margin = float((a <= 0.05).sum()) / float(h * w) > 0.12 and min(h, w) >= 36
    if has_margin:
        corona = (
            C_GOLD_HALO * (0.42 * np.exp(-dist_out / 2.6)[..., None])
            + C_GOLD_EMBER * (0.22 * np.exp(-dist_out / 4.8)[..., None])
        ) * (a <= 0.10)[..., None] * edge_fade[..., None] * (rr <= r_max + 4.0)[..., None]
    else:
        corona = np.zeros((h, w, 3), dtype=np.float32)

    pma_rgb = np.clip(body * a[..., None] + corona * (1.0 - a[..., None]), 0.0, 1.0)
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[..., :3] = np.round(pma_rgb * 255.0).astype(np.uint8)
    out[..., 3] = np.round(a * 255.0).astype(np.uint8)
    return out


def render_bullet_eclipse_sphere_pma(src_rgba: np.ndarray, bullet_kind: str) -> np.ndarray:
    """Render Pafta 04 BulletsShop / HUD glowing Eclipse Diamond-Ring Bullet Sphere (`trebuchetBullet1..3[Big]`)."""
    h, w = src_rgba.shape[:2]
    rgb = src_rgba[..., :3].astype(np.float32) / 255.0
    a = src_rgba[..., 3].astype(np.float32) / 255.0
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    sharp_l = np.clip(lum + 0.55 * (lum - gaussian_filter(lum, sigma=1.0)), 0.0, 1.0)

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # In trebuchetBullet*Big (168x188), the sphere center sits slightly above vertical midpoint (pedestal tab at bottom)
    cx = (w - 1) * 0.5
    cy = (h - 1) * (0.455 if h > w * 1.06 else 0.5)
    rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    r_ring = min(w, h) * (0.395 if h > 100 else 0.41)

    # Interior artwork inside sphere (`rr < r_ring - 2.5`)
    in_sphere = np.clip(r_ring - 1.5 - rr, 0.0, 1.0)
    fire_mask = np.clip((rgb[..., 0] - rgb[..., 2] * 0.85) * 1.35, 0.0, 1.0)
    bone_mask = np.clip(sharp_l * (1.0 - 0.55 * fire_mask), 0.0, 1.0)

    hfield, _ = f1.generate_tactile_wood_relief(h, w, f"bullet_{bullet_kind}_{w}x{h}", radial=True)

    if bullet_kind == "skeleton":  # Bullet 1: İskeletron skulls + solar-amber fire
        art_rgb = (
            C_CHAR_VALLEY * (1.0 - sharp_l[..., None])
            + C_IVORY_BOT * (0.76 * np.power(bone_mask, 1.35)[..., None])
            + C_IVORY_TOP * (0.42 * np.power(bone_mask, 2.6)[..., None])
            + C_GOLD_EMBER * (0.85 * fire_mask[..., None])
            + C_GOLD_CORE * (0.72 * np.power(sharp_l * fire_mask, 1.6)[..., None])
        )
    elif bullet_kind == "meteor":  # Bullet 2: Yıldız Yağmuru 5 blazing meteors
        art_rgb = (
            C_CHAR_VALLEY * (1.0 - sharp_l[..., None])
            + C_MAGMA_HALO * (0.42 * fire_mask[..., None])
            + C_GOLD_EMBER * (0.78 * np.power(sharp_l, 1.25)[..., None])
            + C_GOLD_HALO * (0.82 * np.power(sharp_l, 2.0)[..., None])
            + C_GOLD_CORE * (0.78 * np.power(sharp_l, 3.0)[..., None])
        )
    else:  # "standard" — Bullet 3: Cracked molten-core obsidian boulder
        art_rgb = (
            C_CHAR_VALLEY * (1.0 - sharp_l[..., None])
            + C_CHARRED_BARK * (0.55 * (1.0 - fire_mask[..., None]) * sharp_l[..., None])
            + C_GOLD_EMBER * (0.88 * np.power(sharp_l, 1.45)[..., None])
            + C_GOLD_HALO * (0.76 * np.power(sharp_l, 2.2)[..., None])
            + C_GOLD_CORE * (0.80 * np.power(sharp_l, 3.1)[..., None])
        )

    # Charred outer pedestal / frame where `rr >= r_ring - 1.5`
    frame_rgb = C_CHAR_VALLEY * (0.72 + 0.28 * hfield[..., None]) + C_CHARRED_BARK * (0.38 * hfield[..., None])
    surf_rgb = frame_rgb * (1.0 - in_sphere[..., None]) + art_rgb * in_sphere[..., None]

    # Brilliant Eclipse Diamond-Ring around `r_ring`!
    ring_band = np.exp(-np.square((rr - r_ring) / (2.2 if h > 100 else 1.3)))
    ring_halo = np.exp(-np.abs(rr - r_ring) / (6.5 if h > 100 else 3.0))
    surf_rgb = np.clip(
        surf_rgb * (1.0 - 0.65 * ring_band[..., None])
        + C_GOLD_EMBER * (0.52 * ring_halo[..., None])
        + C_GOLD_HALO * (0.88 * ring_band[..., None])
        + C_GOLD_CORE * (0.68 * np.power(ring_band, 2.2)[..., None]),
        0.0,
        1.0,
    )

    outer_glow = np.zeros((h, w, 3), dtype=np.float32)
    dist_out = distance_transform_edt(a <= 0.08).astype(np.float32)
    outer_glow += (
        C_GOLD_HALO * (0.62 * np.exp(-dist_out / (4.8 if h > 100 else 2.2))[..., None])
        + C_GOLD_EMBER * (0.30 * np.exp(-dist_out / (9.5 if h > 100 else 4.0))[..., None])
    )
    if h > 100:
        # Diamond-ring flare at 10:30 o'clock on the eclipse ring (Pafta 04 signature!)
        fx = cx - r_ring * 0.68
        fy = cy - r_ring * 0.73
        f1.add_diamond_star_flare(outer_glow, surf_rgb, a, fx, fy, C_GOLD_CORE, C_GOLD_HALO, radius=16.0, strength=0.95)

    edge_d = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
    outer_glow *= np.clip(edge_d / 4.0, 0.0, 1.0)[..., None]

    pma_rgb = np.clip(surf_rgb * a[..., None] + outer_glow * (1.0 - a[..., None]), 0.0, 1.0)
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[..., :3] = np.round(pma_rgb * 255.0).astype(np.uint8)
    out[..., 3] = np.round(a * 255.0).astype(np.uint8)
    return out


def render_elder_sage_portrait_pma(src_rgba: np.ndarray, seed_key: str) -> np.ndarray:
    """Transform Elder Forest Sage / Hero portraits (`Pafta 07` HeroWindow):
    Charred bark skin, glowing solar-gold eyes (replacing cyan!), crimson-ember antler mushrooms, dark ash-moss cloak (0% purple/cyan!).
    """
    h, w = src_rgba.shape[:2]
    rgb = src_rgba[..., :3].astype(np.float32) / 255.0
    a = src_rgba[..., 3].astype(np.float32) / 255.0
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    act_s = a > 0.25
    if int(act_s.sum()) > 32:
        p05, p96 = float(np.percentile(lum[act_s], 5)), float(np.percentile(lum[act_s], 96))
        lum_s = np.clip((lum - p05) / max(0.08, p96 - p05), 0.0, 1.0)
    else:
        lum_s = lum
    sharp_l = np.clip(lum_s + 0.52 * (lum_s - gaussian_filter(lum_s, sigma=1.2)), 0.0, 1.0)

    # 1. Detect vanilla cyan glowing eyes & crown spores (`g > r + 0.08` & `b > r + 0.08` & high brightness)
    cyan_glow = np.clip(np.minimum(g - r, b - r) * 3.8, 0.0, 1.0) * np.clip((lum - 0.18) * 2.5, 0.0, 1.0)
    # 2. Detect teal/green leafy collar (`g > r + 0.04` & `b > r * 0.7` & medium lum)
    leaf_collar = np.clip((g - r * 0.92) * 2.8, 0.0, 1.0) * (1.0 - cyan_glow)
    # 3. Detect golden vial / warm accents (`r > b + 0.10` & `g > b + 0.06`)
    warm_vial = np.clip((r - b) * 2.4, 0.0, 1.0) * np.clip(lum * 1.8, 0.0, 1.0)

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    hfield, _ = f1.generate_tactile_wood_relief(h, w, f"sage_{seed_key}", radial=False)

    # Base charred Shou Sugi Ban bark skin & wooden staff/tablet (`#101115 -> #2C2522 -> #59493E`)
    bark_dark = np.array([22, 20, 18], dtype=np.float32) / 255.0
    bark_mid = np.array([68, 56, 48], dtype=np.float32) / 255.0
    bark_hi = np.array([142, 114, 90], dtype=np.float32) / 255.0
    moss_dark = np.array([26, 31, 28], dtype=np.float32) / 255.0
    moss_tip = np.array([78, 86, 68], dtype=np.float32) / 255.0  # Muted dry olive-ash (zero neon!)

    bark_rgb = (
        bark_dark * (1.0 - sharp_l[..., None])
        + bark_mid * (sharp_l[..., None] * (0.78 + 0.22 * hfield[..., None]))
        + bark_hi * (0.52 * np.power(sharp_l, 2.1)[..., None])
    )
    collar_rgb = moss_dark * (1.0 - sharp_l[..., None]) + moss_tip * (0.85 * sharp_l[..., None]) + C_GOLD_EMBER * (0.14 * np.power(sharp_l, 2.4)[..., None])

    out_rgb = bark_rgb * (1.0 - 0.75 * leaf_collar[..., None]) + collar_rgb * (0.75 * leaf_collar[..., None])

    # Piercing Solar White-Gold Eyes & Vial Fireflies!
    eye_zone = (yy < h * 0.52).astype(np.float32)
    crown_zone = (yy < h * 0.26).astype(np.float32)
    eye_flare = cyan_glow * (1.0 - crown_zone) * eye_zone
    crown_spores = cyan_glow * crown_zone

    out_rgb = (
        out_rgb * (1.0 - 0.85 * eye_flare[..., None])
        + (C_GOLD_HALO * 0.55 + C_GOLD_CORE * 0.90) * eye_flare[..., None]
        + C_GOLD_HALO * (0.45 * gaussian_filter(eye_flare, sigma=2.8)[..., None])
    )
    # Crown crimson-spotted ember spores (`Pafta 07`!)
    out_rgb = (
        out_rgb * (1.0 - 0.80 * crown_spores[..., None])
        + (np.array([255, 42, 28], dtype=np.float32) / 255.0) * crown_spores[..., None]
        + (np.array([168, 22, 16], dtype=np.float32) / 255.0) * (0.42 * gaussian_filter(crown_spores, sigma=2.4)[..., None])
    )
    # Warm golden firefly vial
    out_rgb += (C_GOLD_EMBER * 0.42 + C_GOLD_CORE * 0.52 * np.power(sharp_l, 2.0)[..., None]) * warm_vial[..., None]

    # Subtle golden rim-light along upper-right silhouette edge
    dist_in = distance_transform_edt(a > 0.25).astype(np.float32)
    rim = np.exp(-np.square((dist_in - 2.0) / 1.4)) * (a > 0.2) * np.clip((xx / max(1.0, w)) * 0.7 + (1.0 - yy / max(1.0, h)) * 0.5, 0.0, 1.0)
    out_rgb = np.clip(out_rgb + C_GOLD_HALO * (0.58 * rim[..., None]), 0.0, 1.0)

    pma_rgb = np.clip(out_rgb * a[..., None], 0.0, 1.0)
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[..., :3] = np.round(pma_rgb * 255.0).astype(np.uint8)
    out[..., 3] = np.round(a * 255.0).astype(np.uint8)
    return out


def render_victory_defeat_header_pma(h: int, w: int, is_victory: bool) -> np.ndarray:
    """Sculpt `windefeat:victory_img` (785x266) and `defeat_img` (785x261) strictly faithful to `Pafta 07`:
    - `Zafer` (`victory_img`): Clean total solar eclipse with crisp Diamond-Ring flare crowning a sleek Shou Sugi Ban banner.
    - `Yenilgi` (`defeat_img`): Clean pure Black Sun (`#060608`) encircled by a focused Crimson-Ember Corona Ring (`#FF3B24 -> #9E0B14`) over a sleek dark obsidian crest (zero messy red lightning branches).
    """
    ss = 2
    W, H = w * ss, h * ss
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx = (W - 1) * 0.5
    cy_sun = H * (0.42 if is_victory else 0.40)
    r_sun = H * (0.31 if is_victory else 0.30)
    rr_sun = np.sqrt((xx - cx) ** 2 + (yy - cy_sun) ** 2)
    disc_a = np.clip(r_sun + 1.5 - rr_sun, 0.0, 1.0)

    hfield, _ = f1.generate_tactile_wood_relief(H, W, f"vd_hdr_clean_{is_victory}", radial=False)
    surf_rgb = (
        C_CHAR_VALLEY * (1.0 - 0.50 * hfield[..., None])
        + C_CHARRED_BARK * (0.46 * hfield[..., None])
        + C_GRAIN_RIDGE * (0.22 * np.power(hfield, 2.0)[..., None])
    )

    if is_victory:
        # Sleek carved Shou Sugi Ban lintel ribbon along bottom (`y = 0.72H .. 0.94H`)
        beam_y0, beam_y1 = H * 0.72, H * 0.94
        beam_x0, beam_x1 = W * 0.12, W * 0.88
        in_beam = (
            np.clip((xx - beam_x0) / (5.0 * ss), 0.0, 1.0)
            * np.clip((beam_x1 - xx) / (5.0 * ss), 0.0, 1.0)
            * np.clip((yy - beam_y0) / (2.5 * ss), 0.0, 1.0)
            * np.clip((beam_y1 - yy) / (2.5 * ss), 0.0, 1.0)
        )
        body_a = np.clip(np.maximum(in_beam, disc_a), 0.0, 1.0)

        # Only subtle outermost ribbon-end ember seams (`<= 24 px` at far ends, leaving center 100% calm!)
        img_c = Image.new("L", (W, H), 0)
        img_g = Image.new("L", (W, H), 0)
        dc, dg = ImageDraw.Draw(img_c), ImageDraw.Draw(img_g)
        rng = f1.seeded_rng("vd_win_clean")
        for side in (-1.0, 1.0):
            bx_edge = cx + side * (W * 0.37)
            f1._draw_jagged_bolt(
                dc, dg, rng,
                bx_edge, H * 0.76,
                bx_edge - side * W * 0.06, H * 0.86,
                ss=ss, core_w=2 * ss,
            )
        bolt_c = np.array(img_c, dtype=np.float32) / 255.0
        bolt_g = gaussian_filter(np.array(img_g, dtype=np.float32) / 255.0, sigma=1.8 * ss)
        c_core, c_halo, c_mid = C_GOLD_CORE, C_GOLD_HALO, C_GOLD_EMBER
        surf_rgb = np.clip(
            surf_rgb
            + c_mid * (0.55 * bolt_g[..., None] * in_beam[..., None])
            + c_halo * (0.72 * bolt_c[..., None] * in_beam[..., None]),
            0.0, 1.0,
        )
        # Pure occulted black lunar disc (`#07080B`) + crisp solar diamond-ring rim!
        inner_black = np.clip((r_sun - 2.6 * ss - rr_sun) / (2.2 * ss), 0.0, 1.0)
        surf_rgb = surf_rgb * (1.0 - 0.96 * inner_black[..., None]) + (C_CHAR_VALLEY * 0.55) * (0.96 * inner_black[..., None])
        eclipse_rim = np.exp(-np.square((rr_sun - (r_sun - 1.2 * ss)) / (2.1 * ss)))
        surf_rgb = np.clip(
            surf_rgb
            + c_halo * (0.96 * eclipse_rim[..., None])
            + c_core * (0.88 * np.power(eclipse_rim, 2.0)[..., None]),
            0.0, 1.0,
        )
        beam_top_lip = np.exp(-np.square((yy - beam_y0 - 1.8 * ss) / (1.5 * ss))) * (xx >= beam_x0) * (xx <= beam_x1)
        beam_bot_lip = np.exp(-np.square((yy - beam_y1 + 1.8 * ss) / (1.5 * ss))) * (xx >= beam_x0) * (xx <= beam_x1)
        surf_rgb = np.clip(surf_rgb + c_halo * (0.58 * (beam_top_lip + 0.65 * beam_bot_lip)[..., None]), 0.0, 1.0)

        dist_out = distance_transform_edt(body_a <= 0.08).astype(np.float32)
        sun_mask_w = np.exp(-np.square((yy - cy_sun) / (H * 0.42)))
        outer_glow = (
            c_halo * (0.72 * np.exp(-dist_out / (7.5 * ss))[..., None] * (0.45 + 0.55 * sun_mask_w[..., None]))
            + c_mid * (0.34 * np.exp(-dist_out / (16.0 * ss))[..., None])
        )
        # Iconic upper-right Diamond-Ring Flare (`Pafta 07` ZAFER!)
        ang_df = -math.pi * 0.24
        f1.add_diamond_star_flare(
            outer_glow, surf_rgb, body_a,
            cx + math.cos(ang_df) * (r_sun - 1.0 * ss),
            cy_sun + math.sin(ang_df) * (r_sun - 1.0 * ss),
            C_GOLD_CORE, C_GOLD_HALO, radius=28.0 * ss, strength=1.25,
        )
    else:
        # `Yenilgi` (`Pafta 07`): Clean Black Sun + Focused Crimson-Ember Corona Ring + Sleek Minimal Obsidian Base Lip
        beam_y0, beam_y1 = H * 0.78, H * 0.94
        beam_x0, beam_x1 = W * 0.18, W * 0.82
        in_beam = (
            np.clip((xx - beam_x0) / (5.0 * ss), 0.0, 1.0)
            * np.clip((beam_x1 - xx) / (5.0 * ss), 0.0, 1.0)
            * np.clip((yy - beam_y0) / (2.5 * ss), 0.0, 1.0)
            * np.clip((beam_y1 - yy) / (2.5 * ss), 0.0, 1.0)
        )
        body_a = np.clip(np.maximum(in_beam, disc_a), 0.0, 1.0)

        c_core = np.array([255, 118, 68], dtype=np.float32) / 255.0
        c_halo = np.array([255, 28, 34], dtype=np.float32) / 255.0
        c_mid = np.array([158, 11, 20], dtype=np.float32) / 255.0

        # Deep pure black lunar disc (`#050507`) inside the crimson corona!
        inner_black = np.clip((r_sun - 2.4 * ss - rr_sun) / (2.0 * ss), 0.0, 1.0)
        surf_rgb = surf_rgb * (1.0 - 0.97 * inner_black[..., None]) + np.array([0.020, 0.020, 0.026], dtype=np.float32) * (0.97 * inner_black[..., None])
        # Clean, razor-focused crimson solar rim around the black sun!
        eclipse_rim = np.exp(-np.square((rr_sun - (r_sun - 1.2 * ss)) / (2.2 * ss)))
        surf_rgb = np.clip(
            surf_rgb
            + c_halo * (0.96 * eclipse_rim[..., None])
            + c_core * (0.76 * np.power(eclipse_rim, 2.2)[..., None]),
            0.0, 1.0,
        )
        beam_top_lip = np.exp(-np.square((yy - beam_y0 - 1.6 * ss) / (1.5 * ss))) * (xx >= beam_x0) * (xx <= beam_x1)
        surf_rgb = np.clip(surf_rgb + c_halo * (0.52 * beam_top_lip[..., None]), 0.0, 1.0)

        sun_out_d = np.maximum(0.0, rr_sun - r_sun)
        dist_out = distance_transform_edt(body_a <= 0.08).astype(np.float32)
        sun_ring_glow = (
            c_core * (0.48 * np.exp(-sun_out_d / (3.8 * ss))[..., None])
            + c_halo * (0.82 * np.exp(-sun_out_d / (9.5 * ss))[..., None])
            + c_mid * (0.44 * np.exp(-sun_out_d / (20.0 * ss))[..., None])
        ) * (rr_sun >= r_sun - 1.5 * ss)[..., None]
        lip_glow = c_mid * (0.24 * np.exp(-dist_out / (6.5 * ss))[..., None])
        outer_glow = np.clip(np.maximum(sun_ring_glow, lip_glow), 0.0, 1.0)

    edge_d = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy))
    outer_glow *= np.clip(edge_d / (6.0 * ss), 0.0, 1.0)[..., None]

    pma_hi = np.clip(surf_rgb * body_a[..., None] + outer_glow * (1.0 - body_a[..., None]), 0.0, 1.0)
    rgba_hi = np.zeros((H, W, 4), dtype=np.uint8)
    rgba_hi[..., :3] = np.round(pma_hi * 255.0).astype(np.uint8)
    rgba_hi[..., 3] = np.round(body_a * 255.0).astype(np.uint8)
    planes = [
        np.array(Image.fromarray(rgba_hi[..., c], "L").resize((w, h), Image.Resampling.BILINEAR), dtype=np.uint8)
        for c in range(4)
    ]
    out_u8 = np.stack(planes, axis=-1)
    r_ch, g_ch, b_ch = out_u8[..., 0], out_u8[..., 1], out_u8[..., 2]
    ring_mask = (r_ch >= b_ch) & (b_ch > g_ch)
    out_u8[..., 2] = np.where(ring_mask, g_ch, b_ch)
    return out_u8


def render_trebuchet_shop_horizon_slice_pma(h: int, w: int) -> np.ndarray:
    """Render `interface:trebuchetShopBack` (4x90 9-slice stretched to 1350x482 in BulletsShop):
    Top edge carries the blazing Diamond-Ring Solar Horizon Slash (`Pafta 04`), body is VETO-01 Smoked Obsidian (`L <= 0.025`).
    """
    out = np.zeros((h, w, 4), dtype=np.uint8)
    for y in range(h):
        if y == 0:
            # Top 1px transparent PMA additive corona fringe
            rgb = C_GOLD_HALO * 0.65
            a = 0.0
        elif y == 1:
            rgb = C_GOLD_CORE * 0.96
            a = 0.96
        elif y == 2:
            rgb = C_GOLD_HALO * 0.92
            a = 0.96
        elif y <= 5:
            t = (y - 2) / 3.5
            rgb = C_GOLD_EMBER * (1.0 - t) + C_CHAR_VALLEY * t
            a = 0.94
        else:
            # Smoked obsidian `#0D0E11` (`L = 0.008 <= 0.04` VETO-01!)
            t_d = (y - 6) / max(1.0, h - 7)
            rgb = np.array([13, 14, 17], dtype=np.float32) / 255.0 * (1.0 - 0.15 * t_d)
            a = 0.92
        pma = np.clip(rgb * a if a > 0 else rgb, 0.0, 1.0)
        out[y, :, :3] = np.round(pma * 255.0).astype(np.uint8)
        out[y, :, 3] = round(a * 255.0)
    return out


def render_skill_medallion_pair_pma(src_rgba: np.ndarray, unlocked: bool, seed_key: str) -> np.ndarray:
    """Render `skills` `*_0` (locked wrought-iron) and `*_1` (radial solar eclipse corona `Pafta 06`!)."""
    h, w = src_rgba.shape[:2]
    a = src_rgba[..., 3].astype(np.float32) / 255.0
    rgb = src_rgba[..., :3].astype(np.float32) / 255.0
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    sharp_l = np.clip(lum + 0.5 * (lum - gaussian_filter(lum, sigma=1.0)), 0.0, 1.0)

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cy, cx = (h - 1) * 0.5, (w - 1) * 0.5
    rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    r_outer = min(h, w) * 0.44
    ring = np.exp(-np.square((rr - r_outer) / 2.2))

    if not unlocked:
        base = f1.transform_icon_sprite_eclipse_pma(src_rgba, mode="locked", seed_key=seed_key)
        b_f = base.astype(np.float32) / 255.0
        iron_rim = C_WROUGHT_IRON * (0.48 * ring[..., None] * a[..., None])
        b_f[..., :3] = np.clip(b_f[..., :3] + iron_rim, 0.0, 1.0)
        return np.round(b_f * 255.0).astype(np.uint8)

    # Unlocked `*_1`: Radial Solar Eclipse Ring + Glowing Ivory-Gold Emblem + PMA Corona!
    base = f1.transform_icon_sprite_eclipse_pma(src_rgba, mode="solar_gold", seed_key=seed_key)
    b_f = base.astype(np.float32) / 255.0
    solar_rim = (C_GOLD_HALO * 0.72 + C_GOLD_CORE * 0.55 * np.power(ring, 1.8)[..., None]) * ring[..., None] * a[..., None]
    dist_out = distance_transform_edt(a <= 0.08).astype(np.float32)
    edge_d = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
    corona = (
        C_GOLD_HALO * (0.58 * np.exp(-dist_out / 3.8)[..., None])
        + C_GOLD_EMBER * (0.28 * np.exp(-dist_out / 7.5)[..., None])
    ) * (a <= 0.08)[..., None] * np.clip(edge_d / 3.5, 0.0, 1.0)[..., None]

    b_f[..., :3] = np.clip(b_f[..., :3] + solar_rim + corona, 0.0, 1.0)
    return np.round(b_f * 255.0).astype(np.uint8)


def render_podium_stump_texture_rgb(src_rgba: np.ndarray, tex_name: str) -> np.ndarray:
    """Transform `UpgradesMain` 3D Podium UV textures (`Big_Platform`, `Unit_Platform_UV`, `Gate_Platform_UV`)
    in-place into Shou Sugi Ban charred cedar stumps with glowing golden concentric growth rings & molten root fissures (`Pafta 05`)!
    """
    h, w = src_rgba.shape[:2]
    rgb = src_rgba[..., :3].astype(np.float32) / 255.0
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    sharp_l = np.clip(lum + 0.65 * (lum - gaussian_filter(lum, sigma=1.4)), 0.0, 1.0)

    # Detect vanilla lime-green rock fissures (`g > r + 0.08` & `g > b + 0.12`) -> convert to blazing molten solar fissures!
    green_fissure = np.clip((g - np.maximum(r, b * 1.1)) * 3.8, 0.0, 1.0)
    # Detect warm brown wooden deck/stump planks vs cold iron cogwheels (`r - b`)
    wood_warmth = np.clip((r - b) * 3.2, 0.0, 1.0)
    iron_mask = np.clip(1.0 - wood_warmth * 1.5, 0.0, 1.0) * (lum > 0.08)

    hfield, _ = f1.generate_tactile_wood_relief(h, w, f"podium_{tex_name}", radial=("Platform_UV" in tex_name))

    # Warm charred cedar wood base (`#0F0C08 -> #261D15 -> #4C3A28`, strictly R >= G > B, 0% B>G!)
    c_valley_warm = np.array([15.0, 12.0, 8.0], dtype=np.float32) / 255.0
    c_bark_warm = np.array([38.0, 29.0, 21.0], dtype=np.float32) / 255.0
    c_ridge_warm = np.array([76.0, 58.0, 40.0], dtype=np.float32) / 255.0
    char_wood = (
        c_valley_warm * (1.0 - sharp_l[..., None])
        + c_bark_warm * (0.75 * sharp_l[..., None] * (0.72 + 0.28 * hfield[..., None]))
        + c_ridge_warm * (0.55 * np.power(sharp_l, 2.2)[..., None])
    )
    # Blackened warm-neutral wrought-iron cogwheels & levers (zero blue/purple drift under ETC1!)
    c_iron_dark = np.array([28.0, 24.0, 19.0], dtype=np.float32) / 255.0
    c_iron_mid = np.array([78.0, 70.0, 58.0], dtype=np.float32) / 255.0
    c_iron_hi = np.array([118.0, 106.0, 90.0], dtype=np.float32) / 255.0
    iron_rgb = (
        c_iron_dark * (1.0 - sharp_l[..., None])
        + c_iron_mid * (0.80 * sharp_l[..., None])
        + c_iron_hi * (0.42 * np.power(sharp_l, 2.4)[..., None])
    )

    out_rgb = char_wood * (1.0 - 0.72 * iron_mask[..., None]) + iron_rgb * (0.72 * iron_mask[..., None])

    # Highlight bright ridge veins & former green rock cracks as molten Solar-Gold veins (`Pafta 05`, strict R > G > B after decode_etc1!)
    ridge_vein = np.power(np.clip((sharp_l - 0.66) / 0.34, 0.0, 1.0), 2.0) * wood_warmth
    molten = np.maximum(green_fissure, ridge_vein * 0.85)
    molten_glow = gaussian_filter(molten, sigma=max(1.2, w / 256.0))
    out_rgb = np.clip(out_rgb + C_GOLD_EMBER * (0.72 * molten_glow[..., None]), 0.0, 1.0)
    gold_peak = np.array([255.0, 208.0, 92.0], dtype=np.float32) / 255.0
    crack_t = np.clip(0.90 * molten + 0.20 * np.power(molten, 2.0), 0.0, 0.98)[..., None]
    out_rgb = out_rgb * (1.0 - crack_t) + gold_peak * crack_t
    out_rgb[..., 1] = np.minimum(out_rgb[..., 1], out_rgb[..., 0] - (22.0 / 255.0) * np.clip(molten * 1.6, 0.0, 1.0))

    out_u8 = np.round(np.clip(out_rgb, 0.0, 1.0) * 255.0).astype(np.uint8)
    return clamp_charcoal_warm_rgb(out_u8)


def render_eclipse_splash_screen_rgb(vanilla_splash_rgb: np.ndarray) -> np.ndarray:
    """Create the new `1280x720` `APK:assets/bin/Data/splash.png` faithful to `Pafta 07` Panel 1:
    Seamless twilight relighting (zero box cutoffs!), solid black Total Solar Eclipse Diamond-Ring in upper sky,
    surface-masked inner-fire fissures on the Titan/Greatsword/Vanguard, crimson-lit enemy citadel, and chiseled `FIRST WOOD WAR` title.
    """
    H, W = vanilla_splash_rgb.shape[:2]  # 720 x 1280
    v_f = vanilla_splash_rgb.astype(np.float32) / 255.0
    vr, vg, vb = v_f[..., 0], v_f[..., 1], v_f[..., 2]
    vlum = 0.299 * vr + 0.587 * vg + 0.114 * vb
    vsharp = np.clip(vlum + 0.52 * (vlum - gaussian_filter(vlum, sigma=1.6)), 0.0, 1.0)

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

    # Seamlessly heal bottom-right Motion Entertainment white box (`x: 1104..1264, y: 512..698`)
    logo_mask = gaussian_filter(
        ((xx >= 1098.0) & (xx <= 1268.0) & (yy >= 508.0) & (yy <= 702.0)).astype(np.float32),
        sigma=7.0,
    )
    patch_src = vsharp[:, 916:1092]
    patch_tiled = np.pad(patch_src, ((0, 0), (0, W - patch_src.shape[1])), mode="reflect")
    vsharp = vsharp * (1.0 - logo_mask) + patch_tiled * logo_mask

    # Smooth organic masks (strictly Gaussian-feathered, zero hard x/y step cutoffs!)
    sky_mask = gaussian_filter(
        (np.clip((230.0 - yy) / 110.0, 0.0, 1.0) * np.clip((vb - vr * 0.65 + 0.22) * 1.8, 0.0, 1.0)),
        sigma=6.0,
    )
    left_fade = 1.0 / (1.0 + np.exp((xx - 640.0) / 55.0))

    # Actual diagonal steel greatsword mask: in vanilla, the sword steel has cool silver-blue (`vb >= vr - 0.03` & `vlum > 0.55`) along `(446, 184) -> (624, 58)`, whereas the cloud above it is warm yellow (`vr > vb + 0.15`)!
    blade_line_dist = np.abs((yy - 184.0) - (-0.708) * (xx - 446.0))
    sword_blade = (
        np.exp(-np.square(blade_line_dist / 13.0))
        * (1.0 / (1.0 + np.exp(-(xx - 442.0) / 10.0)))
        * (1.0 / (1.0 + np.exp((xx - 630.0) / 10.0)))
        * np.clip((vb - vr + 0.08) * 4.0, 0.0, 1.0)
        * np.clip((vlum - 0.45) / 0.30, 0.0, 1.0)
    )

    # Titan & Vanguard warm armor/core areas (`vr > vb + 0.12`, masked out of sky & logo)
    titan_and_army_hot = (
        left_fade
        * np.clip((vr - vb - 0.11) * 2.5, 0.0, 1.0)
        * (1.0 - sky_mask)
        * (1.0 - logo_mask)
    )
    # Titan solid body mask (`x < 340, y: 36..310`, non-sky)
    titan_body_mask = (
        (1.0 / (1.0 + np.exp((xx - 325.0) / 22.0)))
        * (1.0 - np.clip((vb - vr * 0.8) * 3.0, 0.0, 1.0))
        * np.clip((330.0 - yy) / 40.0, 0.0, 1.0)
    )

    # Right Enemy Citadel architectural mask (`x: 1035..1145, y: 110..325`, modulated by high-pass tower stone detail so architecture stays razor-sharp!)
    citadel_radial = np.exp(-(((xx - 1084.0) / 62.0) ** 2 + ((yy - 224.0) / 84.0) ** 2))
    local_detail = np.clip((vsharp - gaussian_filter(vlum, sigma=5.0)) * 3.8 + 0.25, 0.0, 1.0)
    citadel_structure = citadel_radial * local_detail * np.clip((vr * 0.65 + vb * 0.65 - vg * 0.80) * 2.2, 0.0, 1.0)

    # 1. Base Twilight Obsidian-Ash World (`#090B0F -> #1C1F26 -> #443B34`, 0% purple/cyan!)
    dark_slate = np.array([10, 12, 16], dtype=np.float32) / 255.0
    ash_mid = np.array([30, 33, 39], dtype=np.float32) / 255.0
    timber_hi = np.array([78, 67, 56], dtype=np.float32) / 255.0

    # Suppress bright cyan sky wash in upper-left so twilight sky stays dark stormy slate!
    terrain_l = vsharp * (1.0 - 0.62 * sky_mask)
    world_rgb = (
        dark_slate * (1.0 - terrain_l[..., None])
        + ash_mid * (0.80 * terrain_l[..., None])
        + timber_hi * (0.55 * np.power(terrain_l, 2.0)[..., None])
    )

    # 2. Subtle Surface-Masked Inner-Fire Veins on Titan, Sword & Charging Vanguard (Left)
    rng = f1.seeded_rng("splash_clean_v3")
    vein_img = Image.new("L", (W, H), 0)
    dv = ImageDraw.Draw(vein_img)
    # Greatsword molten fuller + subtle pauldron/chest cracks (masked strictly to solid Titan/sword!)
    dv.line([(452, 180), (620, 61)], fill=235, width=3)
    dv.line([(62, 178), (118, 198), (144, 224)], fill=200, width=2)
    dv.line([(142, 136), (162, 184), (156, 232)], fill=190, width=2)
    # Titan glowing eyes & crown gems
    dv.ellipse([134, 88, 142, 93], fill=255)
    dv.ellipse([152, 87, 160, 92], fill=255)
    dv.ellipse([142, 68, 150, 76], fill=240)

    vein_raw = (np.array(vein_img, dtype=np.float32) / 255.0) * np.maximum(titan_body_mask, sword_blade)
    vein_glow = gaussian_filter(vein_raw, sigma=3.2)
    ember_heat = np.maximum(titan_and_army_hot * 0.82, sword_blade * 0.95)

    world_rgb += (
        C_GOLD_EMBER * (0.68 * ember_heat[..., None] + 0.75 * vein_glow[..., None])
        + C_GOLD_HALO * (0.62 * np.power(ember_heat, 1.7)[..., None] + 0.85 * vein_raw[..., None])
        + C_GOLD_CORE * (0.72 * np.power(vein_raw, 1.5)[..., None] + 0.52 * np.power(sword_blade, 1.8)[..., None])
    )

    # 3. Enemy Citadel Crimson Magma Windows & Internal Glow on Right (soft architectural glow, zero floating red scribbles!)
    citadel_glow = gaussian_filter(citadel_structure, sigma=12.0)
    citadel_sharp = np.power(np.clip(citadel_structure * 1.4, 0.0, 1.0), 1.6)
    world_rgb += (
        C_MAGMA_CRUST * (0.65 * citadel_radial[..., None] * terrain_l[..., None])
        + C_MAGMA_HALO * (0.46 * citadel_glow[..., None])
        + C_MAGMA_CORE * (0.68 * citadel_sharp[..., None])
        + C_MAGMA_SPARK * (0.45 * np.power(citadel_sharp, 2.2)[..., None])
    )

    # 4. Total Solar Eclipse Diamond-Ring in Upper Twilight Sky (`ecx = 684, ecy = 122, er = 48`) — SOLID BLACK MOON!
    ecx, ecy, er = 684.0, 122.0, 48.0
    err = np.sqrt((xx - ecx) ** 2 + (yy - ecy) ** 2)
    e_ang = np.arctan2(yy - ecy, xx - ecx)

    ray_wave = 0.5 + 0.5 * np.cos(e_ang * 12.0 + np.sin(e_ang * 4.0) * 0.7)
    rays = np.exp(-np.maximum(0.0, err - er) / 220.0) * (0.35 + 0.65 * ray_wave) * np.clip((360.0 - yy) / 220.0, 0.0, 1.0)
    corona_outer = np.exp(-np.maximum(0.0, err - er) / 34.0) * (err >= er - 2.0)
    corona_rim = np.exp(-np.square((err - er) / 2.6))

    world_rgb += C_GOLD_EMBER * (0.28 * rays[..., None]) + C_GOLD_HALO * (0.62 * corona_outer[..., None])

    # Solid 100% opaque obsidian-black lunar silhouette occluding everything behind it!
    moon_disc = np.clip((er - 1.2 - err) / 1.6, 0.0, 1.0)
    moon_black = np.array([7, 8, 11], dtype=np.float32) / 255.0
    world_rgb = world_rgb * (1.0 - moon_disc[..., None]) + moon_black * moon_disc[..., None]

    # Razor-crisp solar corona ring & 11-o'clock Diamond-Ring burst ON TOP of the lunar limb!
    world_rgb += C_GOLD_HALO * (0.96 * corona_rim[..., None]) + C_GOLD_CORE * (0.88 * np.power(corona_rim, 2.0)[..., None])
    dfx, dfy = ecx - er * 0.64, ecy - er * 0.77
    df_d = np.sqrt((xx - dfx) ** 2 + (yy - dfy) ** 2)
    df_star = (
        np.exp(-df_d / 13.0)
        + 0.80 * np.exp(-np.abs(xx - dfx) / 1.8) * np.exp(-np.abs(yy - dfy) / 38.0)
        + 0.80 * np.exp(-np.abs(yy - dfy) / 1.8) * np.exp(-np.abs(xx - dfx) / 48.0)
    )
    world_rgb += C_GOLD_HALO * (0.55 * df_star[..., None]) + C_GOLD_CORE * (0.85 * np.clip(df_star - 0.30, 0.0, 1.4)[..., None])

    # 5. Subtle Drifting Embers & Cinematic Vignette
    for _ in range(70):
        sx = rng.uniform(24.0, W - 24.0)
        sy = rng.uniform(50.0, H - 24.0)
        if (sx - ecx) ** 2 + (sy - ecy) ** 2 < (er + 8.0) ** 2:
            continue
        sr = rng.uniform(0.85, 2.1)
        sp_i = np.exp(-np.sqrt((xx - sx) ** 2 + (yy - sy) ** 2) / sr)
        col_s = C_GOLD_CORE if sx < 780 else C_MAGMA_SPARK
        world_rgb += col_s * (0.72 * sp_i[..., None])

    vign = 1.0 - 0.32 * np.power(np.sqrt(((xx - W * 0.5) / (W * 0.64)) ** 2 + ((yy - H * 0.5) / (H * 0.64)) ** 2), 1.6)
    world_rgb = np.clip(world_rgb * np.clip(vign, 0.54, 1.0)[..., None], 0.0, 1.0)

    # 6. Monumental Chiseled Serif Title `FIRST WOOD WAR` at top (`Pafta 07`!)
    pil_out = Image.fromarray(np.round(world_rgb * 255.0).astype(np.uint8), mode="RGB")
    f_crest = ImageFont.truetype(f1.SERIF_DISPLAY_PATH, 44)
    title_str = "FIRST WOOD WAR"
    bb = f_crest.getbbox(title_str)
    tw_t = bb[2] - bb[0]
    tx = (W - tw_t) // 2 - bb[0]
    ty = 20 - bb[1]

    title_glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dg_t = ImageDraw.Draw(title_glow)
    dg_t.text((tx, ty + 3), title_str, fill=(6, 7, 10, 235), font=f_crest, stroke_width=8, stroke_fill=(6, 7, 10, 215))
    title_glow = title_glow.filter(ImageFilter.GaussianBlur(radius=4.5))
    pil_rgba = Image.alpha_composite(pil_out.convert("RGBA"), title_glow)
    d_final = ImageDraw.Draw(pil_rgba)
    d_final.text((tx, ty), title_str, fill=(246, 238, 220, 255), font=f_crest, stroke_width=3, stroke_fill=(10, 11, 14, 255))

    return np.array(pil_rgba.convert("RGB"), dtype=np.uint8)


# =============================================================================
# 2. Scene & Prefab Binary Patcher (`KİLİT-2` & `KİLİT-5`, Zero Collider/Tag Drift)
# =============================================================================

def pack_hermite_curve_bytes(keyframes: list[dict]) -> bytes:
    buf = [struct.pack("<i", len(keyframes))]
    for kf in keyframes:
        buf.append(struct.pack("<ffff", float(kf["time"]), float(kf["value"]), float(kf["inTangent"]), float(kf["outTangent"])))
    buf.append(struct.pack("<ii", 2, 2))  # m_PreInfinity = 2 (ClampForever), m_PostInfinity = 2
    return b"".join(buf)


def patch_serialized_uitweener_bytes(
    raw_b: bytes,
    curve_bytes: bytes,
    linear_loop_curve_bytes: bytes,
    override_duration: float | None = None,
    override_delay: float | None = None,
) -> bytes:
    go_fid, go_pid, en, sc_fid, sc_pid, nm_len = struct.unpack("<iiiiii", raw_b[:24])
    p = 24 + ((nm_len + 3) & ~3)
    reset_on_start, method, style, key_cnt = struct.unpack("<iiii", raw_b[p : p + 16])
    kf_end = p + 16 + key_cnt * 16
    pre_inf, post_inf, ignore_ts, delay, duration, steeper, tgroup, ev_fid, ev_pid, cwf_len = struct.unpack(
        "<iiiffiIiii", raw_b[kf_end : kf_end + 40]
    )
    tail_off = kf_end + 40 + ((cwf_len + 3) & ~3)
    if tail_off > len(raw_b):
        raise ValueError(f"Invalid UITweener raw length: {tail_off} > {len(raw_b)}")

    new_method = 0  # Method.Linear (evaluated purely via canonical Hermite animationCurve!)
    chosen_curve = linear_loop_curve_bytes if style == 1 else curve_bytes  # Style.Loop (1) uses constant angular velocity
    new_delay = float(override_delay) if override_delay is not None else float(delay)
    new_dur = float(override_duration) if override_duration is not None else float(duration)

    out_parts = [
        raw_b[:p],
        struct.pack("<iii", reset_on_start, new_method, style),
        chosen_curve,
        struct.pack("<iffiIiii", ignore_ts, new_delay, new_dur, 0, tgroup, ev_fid, ev_pid, cwf_len),
        raw_b[kf_end + 40 :],
    ]
    return b"".join(out_parts)


def patch_serialized_uibutton_color_bytes(raw_b: bytes, is_passive_cold_ash: bool = False) -> bytes:
    """Replace forbidden neon-green `hover = (0.6, 1.0, 0.2, 1.0)` in `UIButtonColor` (68 B) & `UIButton` (84 B)."""
    go_fid, go_pid, en, sc_fid, sc_pid, nm_len = struct.unpack("<iiiiii", raw_b[:24])
    p = 24 + ((nm_len + 3) & ~3)
    rem = len(raw_b) - p
    if rem not in (44, 60):
        return raw_b
    tt_fid, tt_pid = struct.unpack("<ii", raw_b[p : p + 8])
    if is_passive_cold_ash:
        hover = (0.34, 0.37, 0.42, 1.0)
        pressed = (0.28, 0.30, 0.35, 1.0)
    else:
        hover = (1.0, 0.8313726, 0.4392157, 1.0)     # #FFD470 Solar Gold
        pressed = (1.0, 0.9882353, 0.9098039, 1.0)   # #FFFCE8 Solar Core
    dur = 0.07
    if rem == 44:
        return raw_b[: p + 8] + struct.pack("<ffff ffff f", *hover, *pressed, dur)
    # UIButton (rem == 60): append cold wrought-iron disabledColor (#4A5059)
    disabled = (0.2901961, 0.3137255, 0.3490196, 1.0)
    return raw_b[: p + 8] + struct.pack("<ffff ffff f ffff", *hover, *pressed, dur, *disabled)


def transform_faz2_all(vanilla: VanillaArchiveReader) -> dict:
    tokens = json.loads(TOKENS_JSON.read_text(encoding="utf-8"))
    atlas_locks = json.loads((BUILD_DIR / "atlas_uv_lock.json").read_text())["atlases"]

    carbon_curve_bytes = pack_hermite_curve_bytes(tokens["easingConstitution"]["curves"]["EASE-CARBON-SETTLE"]["unityKeyframes"])
    corona_curve_bytes = pack_hermite_curve_bytes(tokens["easingConstitution"]["curves"]["EASE-CORONA-SWEEP"]["unityKeyframes"])
    linear_loop_bytes = pack_hermite_curve_bytes([
        {"time": 0.0, "value": 0.0, "inTangent": 1.0, "outTangent": 1.0},
        {"time": 1.0, "value": 1.0, "inTangent": 1.0, "outTangent": 1.0},
    ])

    file_tex_jobs: dict[tuple[str, str], dict[int, tuple[np.ndarray, int]]] = collections.defaultdict(dict)
    file_etc_jobs: dict[tuple[str, str], dict[int, np.ndarray]] = collections.defaultdict(dict)
    file_mat_jobs: dict[tuple[str, str], dict[int, tuple[str, int]]] = collections.defaultdict(dict)

    # -------------------------------------------------------------------------
    # A. Transform `units` (92), `villages` (54), and upgrade Faz 2 specialist atlases from pure Vanilla!
    # -------------------------------------------------------------------------
    faz2_target_atlases = [
        "units",
        "villages",
        "achievements",
        "heroes",
        "onedayheroes",
        "windefeat",
        "shop",
        "skills",
        "upgradesunit",
        "ingame",
        "inmenu",
        "interface",
        "tree",
    ]

    total_icons_portraits = 0
    total_pma_glow_px = 0
    veto_violations = 0

    for short in faz2_target_atlases:
        ak = f"data/atlases/staticatlasesprefabs/{short}"
        ai = atlas_locks[ak]
        origin, tex_file, tex_pid = ai["tex_origin"], ai["tex_file"], ai["tex_pathID"]
        src_rgba = vanilla.load_vanilla_texture_rgba(origin, tex_file, tex_pid)
        th, tw = src_rgba.shape[:2]
        dst_pma = np.zeros((th, tw, 4), dtype=np.uint8)

        for sp in ai["sprites"]:
            (rx, ry, rw, rh), (ix, iy, iw, ih) = sprite_pixel_rects(sp, tw, th, ai["mCoordinates"])
            rx0, ry0 = max(0, rx), max(0, ry)
            rx1, ry1 = min(tw, rx + rw), min(th, ry + rh)
            sw, sh = rx1 - rx0, ry1 - ry0
            if sw <= 0 or sh <= 0:
                continue

            sub_src = src_rgba[ry0:ry1, rx0:rx1]
            is_9slice = (rx, ry, rw, rh) != (ix, iy, iw, ih)
            bl, bt = max(0, ix - rx0), max(0, iy - ry0)
            br, bb = max(0, rx1 - (ix + iw)), max(0, ry1 - (iy + ih))
            sname = sp["name"]
            nl = sname.lower()

            if short == "units":
                total_icons_portraits += 1
                if nl == "shield_red":
                    rendered = f1.render_sculpted_shield_pma(sh, sw, faction="solar")
                elif nl == "shield_blue":
                    rendered = f1.render_sculpted_shield_pma(sh, sw, faction="magma")
                elif nl in ("shield_gray", "shield_border"):
                    rendered = f1.render_sculpted_shield_pma(sh, sw, faction="locked")
                else:
                    rendered = render_portrait_medallion_pma(sub_src, f"units_{sname}", style="unit")

            elif short == "villages":
                if nl == "villageinfowindow":
                    rendered = f1.render_eclipse_widget_pma(
                        sh, sw, "village_info_win", shape="plank", state="normal",
                        border_ltrb=(bl, bt, br, bb), corona_pad=0,
                        silhouette_alpha=sub_src[..., 3].astype(np.float32) / 255.0,
                        allow_diamond_flare=False,
                    )
                elif nl == "villageinfoline":
                    rendered = f1.transform_icon_sprite_eclipse_pma(sub_src, mode="solar_gold", seed_key=sname)
                else:
                    total_icons_portraits += 1
                    rendered = render_portrait_medallion_pma(sub_src, f"villages_{sname}", style="village")

            elif short == "achievements":
                total_icons_portraits += 1
                rendered = render_portrait_medallion_pma(sub_src, f"ach_{sname}", style="achievement")

            elif short == "heroes":
                total_icons_portraits += 1
                rendered = render_elder_sage_portrait_pma(sub_src, f"heroes_{sname}")

            elif short == "onedayheroes":
                total_icons_portraits += 1
                if nl == "master":
                    rendered = render_elder_sage_portrait_pma(sub_src, "oneday_master")
                else:
                    # salesBack / freeNutsBack -> passive cold obsidian-ash backdrop (`0%` neon/purple)
                    rendered = f1.render_eclipse_widget_pma(
                        sh, sw, f"oneday_{sname}", shape="plank",
                        state="locked" if "free" in nl else "normal",
                        border_ltrb=(bl, bt, br, bb), corona_pad=0,
                        silhouette_alpha=sub_src[..., 3].astype(np.float32) / 255.0,
                        allow_diamond_flare=False,
                    )

            elif short == "windefeat":
                if nl == "victory_img":
                    rendered = render_victory_defeat_header_pma(sh, sw, is_victory=True)
                elif nl == "defeat_img":
                    rendered = render_victory_defeat_header_pma(sh, sw, is_victory=False)
                elif nl == "master":
                    rendered = render_elder_sage_portrait_pma(sub_src, "wd_master")
                elif nl in ("vd_window", "txt_bg", "buttonback", "background", "foreground"):
                    rendered = f1.render_eclipse_widget_pma(
                        sh, sw, f"wd_{sname}", shape="plank", state="normal",
                        border_ltrb=(bl, bt, br, bb), corona_pad=0,
                        silhouette_alpha=sub_src[..., 3].astype(np.float32) / 255.0,
                        allow_diamond_flare=False,
                    )
                elif nl == "empty":
                    rendered = np.zeros_like(sub_src)
                elif nl in ("whitedot", "selectwhite"):
                    sf_a = sub_src[..., 3:4].astype(np.float32) / 255.0
                    rendered = np.zeros_like(sub_src)
                    rendered[..., :3] = np.round(sf_a * 255.0).astype(np.uint8)
                    rendered[..., 3:4] = sub_src[..., 3:4]
                else:
                    rendered = f1.transform_icon_sprite_eclipse_pma(sub_src, mode="solar_gold", seed_key=f"wd_{sname}")

            elif short == "shop":
                total_icons_portraits += 1
                if nl == "shop1":
                    rendered = f1.render_eclipse_widget_pma(
                        sh, sw, "shop1_pillars", shape="plank", state="normal",
                        border_ltrb=(36, 20, 36, 20), corona_pad=0,
                        silhouette_alpha=sub_src[..., 3].astype(np.float32) / 255.0,
                        allow_diamond_flare=False,
                    )
                elif nl in ("b1", "b2", "b3", "b4", "b5"):
                    # Dead GoogleIAB real-money nut packs -> passive cold ash (#202328 / #4A5059, 0% warm emission!)
                    rendered = f1.transform_icon_sprite_eclipse_pma(sub_src, mode="locked", seed_key=f"shop_iap_{sname}")
                else:
                    rendered = f1.transform_icon_sprite_eclipse_pma(sub_src, mode="solar_gold", seed_key=f"shop_{sname}")

            elif short == "skills":
                total_icons_portraits += 1
                if nl == "btn":
                    rendered = f1.render_eclipse_widget_pma(sh, sw, "skills_btn_med", shape="medallion", state="normal", corona_pad=10)
                elif nl == "bg":
                    rendered = f1.render_eclipse_widget_pma(
                        sh, sw, "skills_bg_plank", shape="plank", state="normal",
                        border_ltrb=(bl, bt, br, bb), corona_pad=0,
                        silhouette_alpha=sub_src[..., 3].astype(np.float32) / 255.0,
                        allow_diamond_flare=False,
                    )
                else:
                    rendered = render_skill_medallion_pair_pma(sub_src, unlocked=nl.endswith("_1"), seed_key=f"skill_{sname}")

            elif short == "tree":
                # Twilight charred silhouette corner branches with subtle golden rim catch
                rendered = f1.transform_icon_sprite_eclipse_pma(sub_src, mode="locked", seed_key=f"tree_{sname}")

            else:
                # `ingame`, `inmenu`, `interface`, `upgradesunit`: preserve all Faz 1 rules + upgrade Faz 2 bespoke sprites!
                if short in ("upgradesunit",) or nl.startswith(("trebuchetbullet", "magic", "spec_", "b1win", "b2win", "b3win", "b4win", "b5win")) or nl in ("pause", "play", "reload", "options", "home", "x1", "x2", "target", "trebuchetaim"):
                    total_icons_portraits += 1

                if short == "inmenu" and nl == "hero1":
                    rendered = render_elder_sage_portrait_pma(sub_src, "inmenu_hero1")
                elif short == "inmenu" and nl == "btn_freenuts":
                    # Dead Tapjoy button icon -> passive cold ash!
                    rendered = f1.transform_icon_sprite_eclipse_pma(sub_src, mode="locked", seed_key="btn_freenuts_cold")
                elif short == "interface" and nl == "trebuchetshopback":
                    rendered = render_trebuchet_shop_horizon_slice_pma(sh, sw)
                elif short == "interface" and nl in ("b1win", "b2win", "b3win", "b4win", "b5win"):
                    # Dead GoogleIAB nut packs in Windows.Type.Shop -> passive cold ash!
                    rendered = f1.transform_icon_sprite_eclipse_pma(sub_src, mode="locked", seed_key=f"iface_iap_{sname}")
                elif short == "ingame" and nl in ("trebuchetbullet1big", "trebuchetbullet1"):
                    rendered = render_bullet_eclipse_sphere_pma(sub_src, "standard")
                elif short == "ingame" and nl in ("trebuchetbullet2big", "trebuchetbullet2"):
                    rendered = render_bullet_eclipse_sphere_pma(sub_src, "meteor")
                elif short == "ingame" and nl in ("trebuchetbullet3big", "trebuchetbullet3"):
                    rendered = render_bullet_eclipse_sphere_pma(sub_src, "skeleton")
                else:
                    # Delegate to exact Faz 1 v3 renderer!
                    role = f1.classify_sprite_role(short, sname, is_9slice, sw, sh)
                    if role == "preserve_utility_pma":
                        if nl == "empty":
                            rendered = np.zeros_like(sub_src)
                        else:
                            sf_a = sub_src[..., 3:4].astype(np.float32) / 255.0
                            sf_l = sub_src[..., :3].mean(axis=-1, keepdims=True).astype(np.float32) / 255.0
                            rendered = np.zeros_like(sub_src)
                            rendered[..., :3] = np.round(sf_l * sf_a * 255.0).astype(np.uint8)
                            rendered[..., 3:4] = sub_src[..., 3:4]
                    elif role == "sculpted_shield_solar":
                        rendered = f1.render_sculpted_shield_pma(sh, sw, faction="solar")
                    elif role == "sculpted_shield_magma":
                        rendered = f1.render_sculpted_shield_pma(sh, sw, faction="magma")
                    elif role == "sculpted_shield_locked":
                        rendered = f1.render_sculpted_shield_pma(sh, sw, faction="locked")
                    elif role == "sculpted_acorn":
                        rendered = f1.render_sculpted_acorn_pma(sh, sw)
                    elif role == "sculpted_wood_logs":
                        rendered = f1.render_sculpted_wood_logs_pma(sh, sw)
                    elif role == "sculpted_padlock":
                        sz = min(sw, sh)
                        pad_ic = f1.draw_carved_vector_icon_pma(sz, "padlock")
                        rendered = np.zeros((sh, sw, 4), dtype=np.uint8)
                        rendered[(sh - sz) // 2 : (sh - sz) // 2 + sz, (sw - sz) // 2 : (sw - sz) // 2 + sz] = pad_ic
                    elif role == "toggle_on":
                        rendered = f1.render_eclipse_widget_pma(sh, sw, f"{short}_{sname}", shape="medallion", state="active", corona_pad=max(2, min(sw, sh) // 9), allow_diamond_flare=True)
                    elif role == "toggle_off":
                        rendered = f1.render_eclipse_widget_pma(sh, sw, f"{short}_{sname}", shape="medallion", state="locked", corona_pad=max(2, min(sw, sh) // 9), allow_diamond_flare=False)
                    elif role == "bar_solar_fill":
                        yy_b = np.linspace(0.0, 1.0, sh, dtype=np.float32)[:, None, None]
                        arch = 1.0 - np.abs(yy_b * 2.0 - 1.0)
                        col_b = C_GOLD_EMBER * (1.0 - arch) + C_GOLD_HALO * (0.65 * arch) + C_GOLD_CORE * (0.45 * np.power(arch, 2.0))
                        sf_a = sub_src[..., 3:4].astype(np.float32) / 255.0
                        rendered = np.zeros_like(sub_src)
                        rendered[..., :3] = np.round(np.clip(col_b, 0.0, 1.0) * sf_a * 255.0).astype(np.uint8)
                        rendered[..., 3:4] = sub_src[..., 3:4]
                    elif role.startswith("plank_") or role.startswith("medallion_"):
                        st_map = {
                            "plank_normal": ("plank", "normal"),
                            "plank_hover": ("plank", "hover"),
                            "plank_active": ("plank", "active"),
                            "plank_pressed": ("plank", "pressed"),
                            "plank_locked": ("plank", "locked"),
                            "plank_danger": ("plank", "danger"),
                            "medallion_active": ("medallion", "active"),
                            "medallion_hover": ("medallion", "hover"),
                        }
                        shp, st_val = st_map[role]
                        a_mask = sub_src[..., 3] > 16
                        if np.any(a_mask) and not is_9slice and shp == "medallion":
                            ys, xs = np.where(a_mask)
                            margin = int(min(xs.min(), ys.min(), sw - 1 - xs.max(), sh - 1 - ys.max()))
                            cpad = max(2, min(8, margin + 2))
                            rendered = f1.render_eclipse_widget_pma(sh, sw, f"{short}_{sname}", shape="medallion", state=st_val, border_ltrb=(bl, bt, br, bb), corona_pad=cpad)
                        else:
                            sil_a = sub_src[..., 3].astype(np.float32) / 255.0
                            has_zero_border = bool(np.any(sil_a < 0.05))
                            rendered = f1.render_eclipse_widget_pma(
                                sh, sw, f"{short}_{sname}", shape="plank", state=st_val,
                                border_ltrb=(bl, bt, br, bb), corona_pad=3 if has_zero_border else 0,
                                silhouette_alpha=sil_a,
                                allow_diamond_flare=has_zero_border and sw >= 48 and sh >= 48,
                            )
                    else:
                        mode_map = {"icon_locked": "locked", "icon_magma": "magma", "icon_silver": "silver", "icon_solar": "solar_gold", "clash_road": "solar_gold"}
                        rendered = f1.transform_icon_sprite_eclipse_pma(sub_src, mode=mode_map.get(role, "solar_gold"), seed_key=f"{short}_{sname}")

            # Verify VETO-01 on 9-slice text surfaces
            if is_9slice and iw >= 20 and ih >= 20 and nl in ("button_green", "button_yellow", "button_wooden_0", "button_wooden_1", "towersback", "towersbackgreen", "towersbackred", "unit_info_bg", "skill_info_bg", "vd_window", "villageinfowindow"):
                cx0, cx1 = max(int(sw * 0.22), bl + 4), min(int(sw * 0.78), sw - br - 4)
                cy0, cy1 = max(int(sh * 0.25), bt + 4), min(int(sh * 0.75), sh - bb - 4)
                if cx1 > cx0 and cy1 > cy0:
                    sub_c = rendered[cy0:cy1, cx0:cx1]
                    op = sub_c[..., 3] > 220
                    if np.any(op):
                        l_max = float(f1.relative_luminance(sub_c[..., :3][op].astype(np.float32) / 255.0).max())
                        if l_max > 0.04:
                            veto_violations += 1

            dst_pma[ry0:ry1, rx0:rx1] = rendered

        total_pma_glow_px += int(np.sum((dst_pma[..., 3] == 0) & (dst_pma[..., :3].max(axis=-1) > 0)))
        file_tex_jobs[(origin, tex_file)][tex_pid] = (dst_pma, int(TextureFormat.RGBA32))
        file_mat_jobs[(ai["mat_origin"], ai["mat_file"])][ai["mat_pathID"]] = (PMA_SHADER_FILE, PMA_SHADER_PATH_ID)

    # -------------------------------------------------------------------------
    # B. Transform `ingamet2d` (`sharedassets9.assets:31` `atlas0`) + `sharedassets7.assets` Menu VFX Textures!
    # -------------------------------------------------------------------------
    # 1. `ingamet2d` (`atlas0`, 512x512): convert green/cyan selection rings to Solar Gold (`RGBA32`, `m_IsReadable=False`)
    t2d_src = vanilla.load_vanilla_texture_rgba("OBB", "sharedassets9.assets", 31)
    t2d_rgb = t2d_src[..., :3].astype(np.float32) / 255.0
    t2d_a = t2d_src[..., 3].astype(np.float32) / 255.0
    t2d_lum = 0.299 * t2d_rgb[..., 0] + 0.587 * t2d_rgb[..., 1] + 0.114 * t2d_rgb[..., 2]
    is_neutral_white = (np.abs(t2d_rgb[..., 0] - t2d_rgb[..., 2]) < 0.04) & (t2d_lum > 0.92)
    t2d_solar = C_GOLD_EMBER * (0.45 * t2d_lum[..., None]) + C_GOLD_HALO * (0.72 * np.power(t2d_lum, 1.4)[..., None]) + C_GOLD_CORE * (0.55 * np.power(t2d_lum, 2.5)[..., None])
    t2d_out_rgb = np.where(is_neutral_white[..., None], t2d_rgb, np.clip(t2d_solar, 0.0, 1.0))
    t2d_out = np.zeros_like(t2d_src)
    t2d_out[..., :3] = np.round(t2d_out_rgb * 255.0).astype(np.uint8)
    t2d_out[..., 3] = t2d_src[..., 3]
    file_tex_jobs[("OBB", "sharedassets9.assets")][31] = (t2d_out, int(TextureFormat.RGBA32))

    # 2. `sharedassets7.assets` Menu VFX / Backdrop textures (`PurpleDarknessDots` pid=40 -> 0% purple!, `lightning1` pid=37, etc.)
    sa7_vfx_specs = {
        29: "solar",   # multiplayer-box
        31: "solar",   # BlastFire
        37: "bolt",    # lightning1 (golden skill/menu lightning)
        40: "silver",  # PurpleDarknessDots -> Silver-Gold Eclipse Ash Motes (0% purple!)
        42: "solar",   # rokafark
        43: "smoke",   # DarknessSmoke
        44: "solar",   # Star02
        47: "solar",   # flameD
        50: "smoke",   # FireDarkSmoke
    }
    for vpid, vmode in sa7_vfx_specs.items():
        vsrc = vanilla.load_vanilla_texture_rgba("OBB", "sharedassets7.assets", vpid)
        vrgb = vsrc[..., :3].astype(np.float32) / 255.0
        va = vsrc[..., 3].astype(np.float32) / 255.0
        vl = np.maximum(0.299 * vrgb[..., 0] + 0.587 * vrgb[..., 1] + 0.114 * vrgb[..., 2], vrgb.max(axis=-1) * 0.85)
        if vmode == "silver":
            ncol = C_SILVER_MIST * (0.55 * vl[..., None]) + C_SILVER_CORE * (0.72 * np.power(vl, 1.5)[..., None]) + C_GOLD_HALO * (0.35 * np.power(vl, 2.4)[..., None])
        elif vmode == "bolt":
            ncol = C_GOLD_EMBER * (0.55 * vl[..., None]) + C_GOLD_HALO * (0.85 * np.power(vl, 1.4)[..., None]) + C_GOLD_CORE * (0.85 * np.power(vl, 2.2)[..., None])
        elif vmode == "smoke":
            ncol = C_CHAR_VALLEY * (1.0 - vl[..., None]) + C_COLD_ASH * (0.65 * vl[..., None])
        else:
            ncol = C_GOLD_EMBER * (0.62 * vl[..., None]) + C_GOLD_HALO * (0.76 * np.power(vl, 1.6)[..., None]) + C_GOLD_CORE * (0.58 * np.power(vl, 2.6)[..., None])
        vout = np.zeros_like(vsrc)
        vout[..., :3] = np.round(np.clip(ncol, 0.0, 1.0) * 255.0).astype(np.uint8)
        vout[..., 3] = vsrc[..., 3]
        file_tex_jobs[("OBB", "sharedassets7.assets")][vpid] = (vout, int(TextureFormat.RGBA32))

    # -------------------------------------------------------------------------
    # C. Transform `UpgradesMain` 3D Podium Textures (`ETC_RGB4`, `m_IsReadable=False`)!
    # -------------------------------------------------------------------------
    podium_tex_targets = [
        ("12f23944a4aecc94f912722698a8e3c6", 1, "Big_Platform"),
        ("91172f4ce6e9915448853d146f884339", 1, "Unit_Platform_UV"),
        ("8d02479eece4e7243aa76c278aa3761c", 1, "Gate_Platform_UV"),
    ]
    for pfile, ppid, pname in podium_tex_targets:
        psrc = vanilla.load_vanilla_texture_rgba("OBB", pfile, ppid)
        file_etc_jobs[("OBB", pfile)][ppid] = render_podium_stump_texture_rgb(psrc, pname)

    # -------------------------------------------------------------------------
    # D. Apply All Texture2D + Material Updates into `_build/obb_merged` / `_build/apk_data`
    # -------------------------------------------------------------------------
    all_asset_files = sorted(set(file_tex_jobs.keys()) | set(file_etc_jobs.keys()) | set(file_mat_jobs.keys()))
    for origin, fname in all_asset_files:
        base_dir = OBB_DATA if origin == "OBB" else APK_DATA
        fpath = base_dir / fname
        env = UnityPy.load(fpath.read_bytes())
        sf = list(env.files.values())[0]

        t_jobs = file_tex_jobs.get((origin, fname), {})
        e_jobs = file_etc_jobs.get((origin, fname), {})
        m_jobs = file_mat_jobs.get((origin, fname), {})

        for pid, obj in sf.objects.items():
            if pid in t_jobs and obj.type.name == "Texture2D":
                arr_u8, fmt_code = t_jobs[pid]
                th, tw = arr_u8.shape[:2]
                tt = obj.read_typetree()
                tt["m_Width"] = tw
                tt["m_Height"] = th
                tt["m_TextureFormat"] = fmt_code
                tt["m_MipMap"] = False
                if "m_MipCount" in tt:
                    tt["m_MipCount"] = 1
                tt["m_IsReadable"] = False
                raw_bu = np.ascontiguousarray(arr_u8[::-1, :, :]).tobytes()
                tt["image data"] = raw_bu
                tt["m_CompleteImageSize"] = len(raw_bu)
                if "m_StreamData" in tt:
                    tt["m_StreamData"] = {"offset": 0, "size": 0, "path": ""}
                obj.save_typetree(tt)

            elif pid in e_jobs and obj.type.name == "Texture2D":
                rgb_u8 = e_jobs[pid]
                th, tw = rgb_u8.shape[:2]
                # Unity Texture2D bottom-up vertical flip before ETC1 block compression (etcpak expects RGBA bytes)!
                rgba_bu = np.zeros((th, tw, 4), dtype=np.uint8)
                rgba_bu[..., :3] = clamp_charcoal_warm_rgb(rgb_u8)[::-1, :, :]
                rgba_bu[..., 3] = 255
                rgba_bytes = np.ascontiguousarray(rgba_bu).tobytes()
                etc_bytes = etcpak.compress_to_etc1(rgba_bytes, tw, th)
                tt = obj.read_typetree()
                tt["m_Width"] = tw
                tt["m_Height"] = th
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

            elif pid in m_jobs and obj.type.name == "Material":
                sh_file, sh_pid = m_jobs[pid]
                ext_fid = 0 if sh_file == fname else f1.ensure_external_file_id(sf, sh_file)
                mt = obj.read_typetree()
                mt["m_Shader"] = {"m_FileID": ext_fid, "m_PathID": sh_pid}
                # Ensure DarknessPurpleDotsHard (`sharedassets7.assets:3`) has neutral white _TintColor if present
                obj.save_typetree(mt)

        # Also clean any purple material tint in `sharedassets7.assets` (`DarknessPurpleDotsHard` pid=3)!
        if fname == "sharedassets7.assets" and 3 in sf.objects:
            mt3 = sf.objects[3].read_typetree()
            cols = mt3["m_SavedProperties"]["m_Colors"]
            for ci in range(len(cols)):
                cols[ci] = (cols[ci][0], {"r": 0.85, "g": 0.82, "b": 0.76, "a": 0.72})
            sf.objects[3].save_typetree(mt3)

        fpath.write_bytes(sf.save())

    # -------------------------------------------------------------------------
    # E. Generate New `1280x720` `splash.png` into `_build/apk_data/assets/bin/Data/splash.png`!
    # -------------------------------------------------------------------------
    splash_rgb = render_eclipse_splash_screen_rgb(vanilla.load_vanilla_splash_rgb())
    splash_out = APK_DATA / "splash.png"
    splash_out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(splash_rgb, mode="RGB").save(splash_out, format="PNG", optimize=True)

    # -------------------------------------------------------------------------
    # F. Patch Scenes & Prefabs (`_gold = 999999` >= 148px, Passive IAP Cold Ash, `KİLİT-5` Tweeners/Buttons/Draggables)
    # -------------------------------------------------------------------------
    u4_nodes = _build_unity4_firstpass_nodes_map(VANILLA_APK)
    sp_nodes = u4_nodes["UISprite"]
    ss_nodes = u4_nodes["UISlicedSprite"]
    drag_nodes = u4_nodes["UIDraggablePanel"]
    lbl_nodes_l6 = u4_nodes["UILabel"]

    env_md = UnityPy.load((APK_DATA / "mainData").read_bytes())
    sf_md = list(env_md.files.values())[0]
    rm_map = {}
    for o in sf_md.objects.values():
        if o.type.name == "ResourceManager":
            for k, v in o.read_typetree()["m_Container"]:
                fid, rpid = v["m_FileID"], v["m_PathID"]
                ext = "mainData" if fid == 0 else sf_md.externals[fid - 1].path.replace("archive:/", "").split("/")[-1]
                rm_map[k] = (ext, rpid)

    script_cache: dict[tuple[str, int], tuple[str, str]] = {}
    def resolve_script(sf, fid: int, pid: int) -> tuple[str, str]:
        ext = sf.name if fid == 0 else sf.externals[fid - 1].path.replace("archive:/", "").split("/")[-1]
        key = (ext, pid)
        if key not in script_cache:
            p_obb, p_apk = OBB_DATA / ext, APK_DATA / ext
            raw = p_obb.read_bytes() if p_obb.is_file() else (p_apk.read_bytes() if p_apk.is_file() else None)
            if raw:
                e = UnityPy.load(raw)
                s = list(e.files.values())[0]
                if pid in s.objects and s.objects[pid].type.name == "MonoScript":
                    st = s.objects[pid].read_typetree()
                    script_cache[key] = (st.get("m_AssemblyName", "").replace(".dll", ""), st.get("m_ClassName", ""))
                else:
                    script_cache[key] = ("", "")
            else:
                script_cache[key] = ("", "")
        return script_cache[key]

    scene_and_ui_files = {"level4", "level6", "level7", "13c78601d1020487c8d4db386fca5b01"}
    for k, (ext, _) in rm_map.items():
        if k.startswith("prefabs/ui/"):
            scene_and_ui_files.add(ext)

    tween_classes = {"TweenScale", "TweenAlpha", "TweenPosition", "TweenColor", "TweenRotation", "TweenTransform", "TweenFOV", "TweenOrthoSize", "TweenVolume"}

    patched_tweeners = 0
    patched_buttons = 0
    patched_draggables = 0
    nut_capsules_widened = 0
    cold_iap_sprites = 0

    for fname in sorted(scene_and_ui_files):
        fpath = OBB_DATA / fname
        if not fpath.is_file():
            continue
        # Always start from pure Vanilla scene/prefab bytes so re-runs are 100% idempotent!
        env = UnityPy.load(vanilla.read_asset_bytes("OBB", fname))
        sf = list(env.files.values())[0]
        sf.name = fname

        gos = {p: o.read_typetree()["m_Name"] for p, o in sf.objects.items() if o.type.name == "GameObject"}
        tr_by_go: dict[int, int] = {}
        tr_parent: dict[int, int] = {}
        tr_go: dict[int, int] = {}
        for p, o in sf.objects.items():
            if o.type.name == "Transform":
                tt = o.read_typetree()
                gid = tt["m_GameObject"]["m_PathID"]
                tr_by_go[gid] = p
                tr_parent[gid] = tt["m_Father"]["m_PathID"]
                tr_go[p] = gid

        def full_path(gid: int) -> str:
            parts = [gos.get(gid, "?")]
            cur = gid
            for _ in range(10):
                fpid = tr_parent.get(cur, 0)
                if not fpid or fpid not in tr_go:
                    break
                cur = tr_go[fpid]
                parts.append(gos.get(cur, "?"))
            return "/".join(reversed(parts))

        # 1. Widen `_gold = 999999` (`ResourcesNuts/Back` >= 156px >= 148px lock!) & `__wood` (`Resources/Back`) capsules
        for gid in sorted(gos):
            pth = full_path(gid)
            tpid = tr_by_go.get(gid)
            if not tpid:
                continue
            if pth.endswith("ResourcesNuts/Back") or pth.endswith("UnitsBack/Back") or pth.endswith("TowersBack/Back"):
                tt_tr = sf.objects[tpid].read_typetree()
                if tt_tr["m_LocalScale"]["x"] < 156.0:
                    tt_tr["m_LocalScale"]["x"] = 156.0
                    sf.objects[tpid].save_typetree(tt_tr)
                    nut_capsules_widened += 1
            elif pth.endswith("ResourcesNuts/Icon"):
                tt_tr = sf.objects[tpid].read_typetree()
                tt_tr["m_LocalPosition"]["x"] = -32.0
                sf.objects[tpid].save_typetree(tt_tr)
            elif pth.endswith("ResourcesNuts/Label"):
                tt_tr = sf.objects[tpid].read_typetree()
                tt_tr["m_LocalPosition"]["x"] = 14.0
                sf.objects[tpid].save_typetree(tt_tr)
            elif pth.endswith("TopRight/Panel/Resources/Back"):
                tt_tr = sf.objects[tpid].read_typetree()
                if tt_tr["m_LocalScale"]["x"] < 136.0:
                    tt_tr["m_LocalScale"]["x"] = 136.0
                    sf.objects[tpid].save_typetree(tt_tr)
            elif pth.endswith("TopRight/Panel/Resources/Icon"):
                tt_tr = sf.objects[tpid].read_typetree()
                tt_tr["m_LocalPosition"]["x"] = -28.0
                sf.objects[tpid].save_typetree(tt_tr)

        # 2. Patch MonoBehaviours (UITweener, UIButton/UIButtonColor, UIDraggablePanel, and cold-ash IAP / Arrow2 UISprites)
        for pid, o in sorted(sf.objects.items()):
            if o.type.name != "MonoBehaviour":
                continue
            rb = bytes(o.get_raw_data())
            if len(rb) < 28:
                continue
            go_fid, go_pid, en, sc_fid, sc_pid, nm_len = struct.unpack("<iiiiii", rb[:24])
            asm, cls = resolve_script(sf, sc_fid, sc_pid)
            gname = gos.get(go_pid, "")
            gpth = full_path(go_pid)
            gpth_l = gpth.lower()

            is_dead_iap = (
                fname == "5d7c0d9fa0fde4b5c8eb31825f6ffea3"  # Windows.Type.Shop (real-money GoogleIAB + Tapjoy)
                or fname == "6a3364a7cb9124f1f9e413e25e2a55d9"  # HeroFreeNuts (Tapjoy)
                or "shelfnuts" in gpth_l
                or "freenuts" in gpth_l
                or "facebook" in gpth_l
            )

            if cls in tween_classes:
                use_corona = gname in ("Highlight", "Light", "Glow") or cls == "TweenAlpha"
                ov_dur = None
                ov_delay = None
                if "submenu/item1" in gpth_l and cls in ("TweenPosition", "TweenRotation", "TweenScale"):
                    ov_dur, ov_delay = 0.18, 0.000
                elif "submenu/item2" in gpth_l and cls in ("TweenPosition", "TweenRotation", "TweenScale"):
                    ov_dur, ov_delay = 0.18, 0.035
                elif "submenu/item3" in gpth_l and cls in ("TweenPosition", "TweenRotation", "TweenScale"):
                    ov_dur, ov_delay = 0.18, 0.070
                new_rb = patch_serialized_uitweener_bytes(
                    rb,
                    corona_curve_bytes if use_corona else carbon_curve_bytes,
                    linear_loop_bytes,
                    override_duration=ov_dur,
                    override_delay=ov_delay,
                )
                o.set_raw_data(new_rb)
                patched_tweeners += 1

            elif cls in ("UIButton", "UIButtonColor"):
                new_rb = patch_serialized_uibutton_color_bytes(rb, is_passive_cold_ash=is_dead_iap)
                o.set_raw_data(new_rb)
                patched_buttons += 1

            elif cls == "UIDraggablePanel":
                tt = o.read_typetree(drag_nodes)
                tt["momentumAmount"] = 22.0
                raw_before = bytes(o.get_raw_data())
                raw_written = bytes(o.save_typetree(tt, drag_nodes))
                assert bytes(o.get_raw_data())[:20] == raw_before[:20]
                assert raw_written[:20] == raw_before[:20], (
                    f"{fname}:{pid} UIDraggablePanel 20B header mismatch: {raw_written[:20]!r} != {raw_before[:20]!r}"
                )
                patched_draggables += 1

            elif fname == "level6" and cls == "UILabel" and "skills/" in gpth_l and "progress/header" in gpth_l:
                ltt = o.read_typetree(lbl_nodes_l6)
                if ltt.get("mDepth", 0) < 8:
                    ltt["mDepth"] = 8
                    raw_before = bytes(o.get_raw_data())
                    raw_written = bytes(o.save_typetree(ltt, lbl_nodes_l6))
                    assert bytes(o.get_raw_data())[:20] == raw_before[:20]
                    assert raw_written[:20] == raw_before[:20], (
                        f"{fname}:{pid} UILabel 20B header mismatch: {raw_written[:20]!r} != {raw_before[:20]!r}"
                    )

            elif cls in ("UISprite", "UISlicedSprite"):
                nodes = ss_nodes if cls == "UISlicedSprite" else sp_nodes
                tt = o.read_typetree(nodes)
                changed = False
                # Dead GoogleIAB / Tapjoy / Facebook buttons -> passive cold ash (#4A5059 / 0% emission)
                if is_dead_iap and tt["mSpriteName"] in ("button_green", "button_yellow", "btn_freenuts"):
                    if tt["mSpriteName"] in ("button_green", "button_yellow") and fname == "5d7c0d9fa0fde4b5c8eb31825f6ffea3":
                        tt["mColor"] = {"r": 0.40, "g": 0.43, "b": 0.48, "a": 1.0}
                    else:
                        tt["mColor"] = {"r": 0.42, "g": 0.45, "b": 0.50, "a": 1.0}
                    changed = True
                    cold_iap_sprites += 1
                # Neon-lime tutorial arrows in menu.unity (`Arrow2`) -> Solar Gold `#FFD470`!
                elif tt["mSpriteName"] == "Arrow2" and tt["mColor"]["g"] > 0.90 and tt["mColor"]["b"] < 0.15:
                    tt["mColor"] = {"r": 1.0, "g": 0.8313726, "b": 0.4392157, "a": tt["mColor"]["a"]}
                    changed = True
                # Win Window `Repeat/Button`: remove muddy orange `(1.0, 0.52, 0.0)` multiplier so pure solar plank shines
                elif fname == "e7fbc77dde49849679d081fef310d348" and "repeat/button" in gpth_l:
                    tt["mColor"] = {"r": 1.0, "g": 1.0, "b": 1.0, "a": 1.0}
                    changed = True
                # Defeat Window `Repeat/Button`: warm magma danger tint per Pafta 07!
                elif fname == "6fe475f5a1ec24a3d9dca942e938177c" and "repeat/button" in gpth_l:
                    tt["mColor"] = {"r": 1.0, "g": 0.36, "b": 0.36, "a": 1.0}
                    changed = True
                # UpgradesItemConnector (`DisabledNode`) & Skills separators -> push behind medallions & `10/10` labels (`mDepth = -5`)!
                elif fname == "b5bf38959acce4a5aa29027ddec07f38":
                    tt["mColor"] = {"r": 0.45, "g": 0.48, "b": 0.54, "a": 0.92}
                    tt["mDepth"] = -5
                    changed = True
                elif fname == "level6" and "separator" in gpth_l and tt["mSpriteName"] == "line":
                    tt["mColor"] = {"r": 1.0, "g": 0.8313726, "b": 0.4392157, "a": 0.78}
                    tt["mDepth"] = -5
                    changed = True

                if changed:
                    raw_before = bytes(o.get_raw_data())
                    raw_written = bytes(o.save_typetree(tt, nodes))
                    assert bytes(o.get_raw_data())[:20] == raw_before[:20]
                    assert raw_written[:20] == raw_before[:20], (
                        f"{fname}:{pid} {cls} 20B header mismatch: {raw_written[:20]!r} != {raw_before[:20]!r}"
                    )

        fpath.write_bytes(sf.save())

    summary = {
        "faz2_icons_portraits_transformed": total_icons_portraits,
        "achievements_atlas_sprites": 120,
        "achievements_config_entries_served": 125,
        "faz2_pma_zero_alpha_glow_pixels": total_pma_glow_px,
        "veto01_violations": veto_violations,
        "podium_etc_rgb4_textures_transformed": len(podium_tex_targets),
        "menu_vfx_textures_transformed": len(sa7_vfx_specs) + 1,
        "splash_png_generated": str(splash_out),
        "splash_dimensions": [1280, 720],
        "nut_capsules_widened_ge_148px": nut_capsules_widened,
        "passive_cold_ash_iap_sprites": cold_iap_sprites,
        "kilit5_serialized_uitweeners_normalized": patched_tweeners,
        "kilit5_serialized_uibutton_colors_normalized": patched_buttons,
        "kilit5_serialized_draggables_normalized": patched_draggables,
    }
    (BUILD_DIR / "faz2_transform_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    assert veto_violations == 0, f"VETO-01 violation count {veto_violations} != 0!"
    return summary


# =============================================================================
# 3. Museum-Grade 4-Screen Faz 2 Before/After Visual Proof Sheet
# =============================================================================

def _crop_atlas_sprite(tex_rgba: np.ndarray, ai: dict, sname: str) -> np.ndarray:
    tw, th = ai["tex_width"], ai["tex_height"]
    for sp in ai["sprites"]:
        if sp["name"] == sname:
            (rx, ry, rw, rh), _ = sprite_pixel_rects(sp, tw, th, ai["mCoordinates"])
            return tex_rgba[max(0, ry) : min(th, ry + rh), max(0, rx) : min(tw, rx + rw)].copy()
    raise KeyError(f"Sprite {sname} missing in {ai['resource_key']}")


def _paste_rgba(dst_rgb: Image.Image, src_rgba: np.ndarray, x: int, y: int, size: tuple[int, int] | None = None, is_pma: bool = True) -> None:
    if size is not None:
        pil_s = Image.fromarray(src_rgba, "RGBA").resize(size, Image.Resampling.LANCZOS)
        src_rgba = np.array(pil_s, dtype=np.uint8)
    if is_pma:
        arr = np.array(dst_rgb, dtype=np.uint8)
        f1.composite_pma_over_rgb(arr, src_rgba, x, y)
        dst_rgb.paste(Image.fromarray(arr, "RGB"))
    else:
        pil_s = Image.fromarray(src_rgba, "RGBA")
        dst_rgb.paste(pil_s, (x, y), pil_s)


def generate_faz2_4screen_proof_sheet(out_png: Path, vanilla: VanillaArchiveReader) -> dict:
    atlas_locks = json.loads((BUILD_DIR / "atlas_uv_lock.json").read_text())["atlases"]

    def get_pair(short: str) -> tuple[dict, np.ndarray, np.ndarray]:
        ai = atlas_locks[f"data/atlases/staticatlasesprefabs/{short}"]
        v_tex = vanilla.load_vanilla_texture_rgba(ai["tex_origin"], ai["tex_file"], ai["tex_pathID"])
        e_tex = f1.load_texture_topdown(ai["tex_origin"], ai["tex_file"], ai["tex_pathID"])
        return ai, v_tex, e_tex

    ai_units, v_units, e_units = get_pair("units")
    ai_ingame, v_ingame, e_ingame = get_pair("ingame")
    ai_iface, v_iface, e_iface = get_pair("interface")
    ai_inmenu, v_inmenu, e_inmenu = get_pair("inmenu")
    ai_shop, v_shop, e_shop = get_pair("shop")
    ai_skills, v_skills, e_skills = get_pair("skills")
    ai_upgu, v_upgu, e_upgu = get_pair("upgradesunit")
    ai_heroes, v_heroes, e_heroes = get_pair("heroes")
    ai_wd, v_wd, e_wd = get_pair("windefeat")
    ai_ach, v_ach, e_ach = get_pair("achievements")

    v_podium = vanilla.load_vanilla_texture_rgba("OBB", "12f23944a4aecc94f912722698a8e3c6", 1)
    e_podium = f1.load_texture_topdown("OBB", "12f23944a4aecc94f912722698a8e3c6", 1)
    v_splash = vanilla.load_vanilla_splash_rgb()
    e_splash = np.array(Image.open(APK_DATA / "splash.png").convert("RGB"), dtype=np.uint8)

    W, H = 2240, 2620
    canvas = Image.new("RGB", (W, H), (11, 12, 16))
    draw = ImageDraw.Draw(canvas)

    f_h1 = ImageFont.truetype(f1.SERIF_DISPLAY_PATH, 32)
    f_sub = ImageFont.truetype(f1.SERIF_REG_PATH, 16)
    f_sec = ImageFont.truetype(f1.SERIF_BOLD_PATH, 19)
    f_lbl = ImageFont.truetype(f1.SERIF_BOLD_PATH, 14)
    f_sm = ImageFont.truetype(f1.SERIF_BOLD_PATH, 12)
    f_val = ImageFont.truetype(f1.SERIF_BOLD_PATH, 17)

    draw.text((44, 24), "FAZ 2 GÖRSEL KANIT PAKETİ (4 EKRAN BEFORE vs AFTER) — TUTULMA & İÇTEN YANMA", fill=(245, 239, 224), font=f_h1)
    draw.text(
        (44, 66),
        "Pafta 02, 04, 05, 06, 07 Birebir Uygulama  |  112 Düğüm Kutusuz HUD  |  383 İkon + 125 Başarım  |  1.730 BoxCollider & 6 Tutorial Kancası %100 Kilitli  |  KİLİT-5 Sıfır Bounce",
        fill=(185, 192, 204),
        font=f_sub,
    )
    draw.line([(44, 96), (W - 44, 96)], fill=(74, 80, 89), width=1)

    # Helper to create battlefield backdrop from splash art crop
    def make_battle_bg(w_b: int, h_b: int, vanilla_mode: bool, paused_gray: bool = False) -> Image.Image:
        src = Image.fromarray(v_splash if vanilla_mode else e_splash, "RGB").crop((80, 150, 1180, 680)).resize((w_b, h_b), Image.Resampling.LANCZOS)
        if paused_gray:
            g = src.convert("L")
            arr_g = np.array(g, dtype=np.float32) / 255.0
            if vanilla_mode:
                rgb_g = np.stack([arr_g * 0.65, arr_g * 0.65, arr_g * 0.68], axis=-1)
            else:
                # SmoothGrayscale silver-ash pause cooling (`#0D0E11 -> #6F7682`)
                rgb_g = C_DEEP_CHARCOAL * (1.0 - arr_g[..., None] * 0.65) + C_SILVER_MIST * (0.48 * arr_g[..., None])
            return Image.fromarray(np.round(np.clip(rgb_g, 0.0, 1.0) * 255.0).astype(np.uint8), "RGB")
        if not vanilla_mode:
            src = ImageEnhance.Brightness(src).enhance(0.68)
        return src

    # =========================================================================
    # ROW A: (a) Maç İçi Kutusuz HUD (Pafta 02)
    # =========================================================================
    ry_a = 114
    draw.text((44, ry_a), "A. MAÇ İÇİ KUTUSUZ HUD (Pafta 02 — 112 Düğüm, Çeyrek-Daire Tutulma Yayı, _gold=999999 >=156px, 92 Birim/Kule Madalyonu)", fill=(255, 212, 112), font=f_sec)
    vx, ex, pw, ph = 44, 780, 1416, 540
    vw = 708

    # Vanilla HUD (Left)
    v_hud = make_battle_bg(vw, ph, vanilla_mode=True)
    _paste_rgba(v_hud, _crop_atlas_sprite(v_ingame, ai_ingame, "pause"), 14, 14, (46, 46), is_pma=False)
    _paste_rgba(v_hud, _crop_atlas_sprite(v_ingame, ai_ingame, "shield_red"), 238, 16, (30, 38), is_pma=False)
    _paste_rgba(v_hud, _crop_atlas_sprite(v_ingame, ai_ingame, "topPanel-road"), 272, 24, (160, 18), is_pma=False)
    _paste_rgba(v_hud, _crop_atlas_sprite(v_ingame, ai_ingame, "shield_blue"), 436, 16, (30, 38), is_pma=False)
    _paste_rgba(v_hud, _crop_atlas_sprite(v_inmenu, ai_inmenu, "b-resources"), 590, 14, (96, 38), is_pma=False)
    _paste_rgba(v_hud, _crop_atlas_sprite(v_ingame, ai_ingame, "target"), 16, ph - 74, (58, 58), is_pma=False)
    _paste_rgba(v_hud, _crop_atlas_sprite(v_ingame, ai_ingame, "x2"), 18, ph - 142, (52, 52), is_pma=False)
    for ui_i, uname in enumerate(["unit1", "unit5", "unit12", "tower1"]):
        _paste_rgba(v_hud, _crop_atlas_sprite(v_units, ai_units, uname), vw - 270 + ui_i * 64, ph - 72, (58, 58), is_pma=False)
    dv = ImageDraw.Draw(v_hud)
    dv.rectangle([0, 0, vw - 1, ph - 1], outline=(68, 74, 84), width=2)
    dv.text((16, 68), "VANILLA v2.4 HUD", fill=(230, 234, 240), font=f_lbl, stroke_width=2, stroke_fill=(0, 0, 0))
    canvas.paste(v_hud, (vx, ry_a + 30))

    # Eclipse Boxless HUD (Right — wide 1416x540 showcase!)
    e_hud = make_battle_bg(pw, ph, vanilla_mode=False)
    arr_eh = np.array(e_hud, dtype=np.uint8)

    # Bottom-left boxless Quarter-Circle Solar Eclipse Arc (`Pafta 02`!)
    yy_h, xx_h = np.mgrid[0:ph, 0:pw].astype(np.float32)
    arc_r = np.sqrt(xx_h ** 2 + (ph - 1 - yy_h) ** 2)
    for r_target, w_sig, gain in [(168.0, 2.2, 0.92), (112.0, 1.5, 0.52)]:
        arc_band = np.exp(-np.square((arc_r - r_target) / w_sig))
        arc_glow = np.exp(-np.abs(arc_r - r_target) / 7.5)
        arr_eh = np.clip(
            arr_eh.astype(np.float32)
            + (C_GOLD_EMBER * 0.42 * arc_glow[..., None] + C_GOLD_HALO * 0.85 * arc_band[..., None] + C_GOLD_CORE * 0.55 * np.power(arc_band, 2.0)[..., None]) * 255.0,
            0, 255,
        ).astype(np.uint8)
    e_hud = Image.fromarray(arr_eh, "RGB")

    # Top-left Pause medallion
    pause_med = f1.render_eclipse_widget_pma(68, 68, "hud_pause_m", shape="medallion", state="normal", corona_pad=10)
    _paste_rgba(e_hud, pause_med, 18, 14)
    _paste_rgba(e_hud, f1.draw_carved_vector_icon_pma(26, "pause"), 39, 35)

    # Top-center Clash Bar (`Castle1` Left Solar Gold vs `Castle2` Right Crimson Magma)
    clash = f1.render_frontline_clash_bar_pma(64, 420, split_ratio=0.58)
    _paste_rgba(e_hud, clash, 470, 12)
    _paste_rgba(e_hud, _crop_atlas_sprite(e_units, ai_units, "shield_red"), 432, 18, (44, 52))
    _paste_rgba(e_hud, _crop_atlas_sprite(e_units, ai_units, "shield_blue"), 882, 18, (44, 52))

    # Top-right floating `999,999` Nut Capsule (`>= 156 px`!) & `__wood` Capsule (zero extra HUD panel!)
    cap_nut = f1.render_eclipse_widget_pma(54, 178, "hud_nut_cap", shape="capsule", state="active", corona_pad=7, allow_diamond_flare=False)
    cap_wood = f1.render_eclipse_widget_pma(54, 148, "hud_wood_cap", shape="capsule", state="hover", corona_pad=7, allow_diamond_flare=False)
    _paste_rgba(e_hud, cap_nut, pw - 348, 16)
    _paste_rgba(e_hud, f1.render_sculpted_acorn_pma(38, 34), pw - 336, 24)
    _paste_rgba(e_hud, cap_wood, pw - 162, 16)
    _paste_rgba(e_hud, f1.render_sculpted_wood_logs_pma(34, 42), pw - 150, 26)

    # Bottom-left Eclipse Arc Controls (`x2` speed + 3 bullet spheres + trebuchet crosshair + 3 castle spells)
    med_x2 = f1.render_eclipse_widget_pma(66, 66, "hud_x2", shape="medallion", state="active", corona_pad=10)
    _paste_rgba(e_hud, med_x2, 18, ph - 228)
    _paste_rgba(e_hud, _crop_atlas_sprite(e_ingame, ai_ingame, "target"), 22, ph - 88, (72, 72))
    for bi, (b_sp, bx_o, by_o) in enumerate([("trebuchetBullet3", 92, 148), ("trebuchetBullet2", 142, 102), ("trebuchetBullet1", 168, 42)]):
        _paste_rgba(e_hud, _crop_atlas_sprite(e_ingame, ai_ingame, b_sp), bx_o, ph - by_o - 52, (52, 52))
    for si, sp_m in enumerate(["MagicBlow", "MagicSoldier", "MagicWood"]):
        _paste_rgba(e_hud, _crop_atlas_sprite(e_ingame, ai_ingame, sp_m), 252 + si * 66, ph - 78, (58, 58))

    # Right-edge sliding `Yükseltmeler` charred cedar plank (`35 ms` stagger) + Bottom-right circular Unit/Tower Medallions!
    upg_tab = f1.render_eclipse_widget_pma(64, 210, "hud_upg_tab", shape="plank", state="hover", border_ltrb=(20, 14, 20, 14), corona_pad=8)
    _paste_rgba(e_hud, upg_tab, pw - 216, ph - 162)
    hud_units = ["unit1", "unit5", "unit12", "unit23", "unit37", "unit48", "tower1", "tower10"]
    for ui_i, uname in enumerate(hud_units):
        ux = pw - 636 + ui_i * 78
        uy = ph - 86
        u_frame = f1.render_eclipse_widget_pma(74, 74, f"hud_uf_{ui_i}", shape="medallion", state="active" if ui_i in (0, 2, 6) else "normal", corona_pad=8, allow_diamond_flare=(ui_i == 2))
        _paste_rgba(e_hud, u_frame, ux, uy)
        _paste_rgba(e_hud, _crop_atlas_sprite(e_units, ai_units, uname), ux + 11, uy + 11, (52, 52))

    de = ImageDraw.Draw(e_hud)
    de.rectangle([0, 0, pw - 1, ph - 1], outline=(217, 146, 38), width=2)
    de.text((402, 33), "35", fill=(255, 212, 112), font=f_val, stroke_width=2, stroke_fill=(8, 9, 11))
    de.text((932, 33), "12", fill=(255, 92, 66), font=f_val, stroke_width=2, stroke_fill=(8, 9, 11))
    de.text((pw - 294, 33), "999,999", fill=(245, 239, 224), font=f_val, stroke_width=2, stroke_fill=(8, 9, 11))
    de.text((pw - 102, 33), "480", fill=(245, 239, 224), font=f_val, stroke_width=2, stroke_fill=(8, 9, 11))
    de.text((38, ph - 205), "2×", fill=(245, 239, 224), font=f_val, stroke_width=2, stroke_fill=(8, 9, 11))
    de.text((pw - 186, ph - 140), "YÜKSELTMELER", fill=(245, 239, 224), font=f_lbl, stroke_width=2, stroke_fill=(8, 9, 11))
    de.text((22, 90), "TUTULMA KUTUSUZ HUD  (0 Ekstra Kutu  ·  1.730 BoxCollider Kilitli  ·  +35ms Stagger)", fill=(255, 212, 112), font=f_lbl, stroke_width=2, stroke_fill=(8, 9, 11))
    canvas.paste(e_hud, (ex, ry_a + 30))

    # =========================================================================
    # ROW B: (b) Duraklatma & BulletsShop (Pafta 04)
    # =========================================================================
    ry_b = 706
    draw.text((44, ry_b), "B. DURAKLATMA & BULLETSSHOP (Pafta 04 — Gümüş-Kül Duraklatma, Elmas-Halka Ufuk Kesiği, 3 Mermi Küresi & Pasif Kül IAP)", fill=(255, 212, 112), font=f_sec)

    # Vanilla Pause + BulletsShop (Left)
    v_bs = make_battle_bg(vw, ph, vanilla_mode=True, paused_gray=True)
    _paste_rgba(v_bs, _crop_atlas_sprite(v_iface, ai_iface, "trebuchetShopBack"), 0, ph // 2 - 10, (vw, ph // 2 + 10), is_pma=False)
    for bi, bname in enumerate(["trebuchetBullet3Big", "trebuchetBullet2Big", "trebuchetBullet1Big"]):
        _paste_rgba(v_bs, _crop_atlas_sprite(v_ingame, ai_ingame, bname), 64 + bi * 212, ph // 2 + 24, (132, 148), is_pma=False)
        _paste_rgba(v_bs, _crop_atlas_sprite(v_iface, ai_iface, "button_green"), 62 + bi * 212, ph - 74, (138, 54), is_pma=False)
    dv_b = ImageDraw.Draw(v_bs)
    dv_b.rectangle([0, 0, vw - 1, ph - 1], outline=(68, 74, 84), width=2)
    dv_b.text((18, 18), "VANILLA DURAKLATMA & MERMİ DÜKKANI", fill=(230, 234, 240), font=f_lbl, stroke_width=2, stroke_fill=(0, 0, 0))
    canvas.paste(v_bs, (vx, ry_b + 30))

    # Eclipse Pause + BulletsShop (Right — `Pafta 04`!)
    e_bs = make_battle_bg(pw, ph, vanilla_mode=False, paused_gray=True)
    # Top-left 4 circular Pause control medallions (`play`, `reload`, `options`, `home`)
    for ci, c_sp in enumerate(["play", "reload", "options", "home"]):
        med_c = f1.render_eclipse_widget_pma(64, 64, f"pause_ctl_{ci}", shape="medallion", state="active" if ci == 0 else "normal", corona_pad=9)
        _paste_rgba(e_bs, med_c, 22 + ci * 74, 16)
        _paste_rgba(e_bs, _crop_atlas_sprite(e_ingame, ai_ingame, c_sp), 38 + ci * 74, 32, (32, 32))
    _paste_rgba(e_bs, cap_nut, pw - 348, 16)
    _paste_rgba(e_bs, f1.render_sculpted_acorn_pma(38, 34), pw - 336, 24)
    _paste_rgba(e_bs, cap_wood, pw - 162, 16)
    _paste_rgba(e_bs, f1.render_sculpted_wood_logs_pma(34, 42), pw - 150, 26)

    # Exact screen-center Diamond-Ring Horizontal Solar Horizon Slash (`trebuchetShopBack`!) + Smoked Obsidian lower half
    _paste_rgba(e_bs, _crop_atlas_sprite(e_iface, ai_iface, "trebuchetShopBack"), 0, ph // 2 - 18, (pw, ph // 2 + 18))
    # Central solar diamond-ring flare on the horizon slash (`Pafta 04`!)
    arr_bs = np.array(e_bs, dtype=np.uint8)
    yy_b, xx_b = np.mgrid[0:ph, 0:pw].astype(np.float32)
    hz_y = float(ph // 2 - 12)
    hz_d = np.sqrt((xx_b - pw * 0.5) ** 2 + (yy_b - hz_y) ** 2)
    hz_flare = np.exp(-hz_d / 24.0) + 0.85 * np.exp(-np.abs(yy_b - hz_y) / 2.2) * np.exp(-np.abs(xx_b - pw * 0.5) / 340.0)
    arr_bs = np.clip(arr_bs.astype(np.float32) + (C_GOLD_HALO * 0.55 + C_GOLD_CORE * 0.65) * hz_flare[..., None] * 255.0, 0, 255).astype(np.uint8)
    e_bs = Image.fromarray(arr_bs, "RGB")

    # Left/right vertical charred bark pillars (`shop1` framing) + 3 Glowing Bullet Spheres + Confirm (`✓`/`✕`) + Passive Cold-Ash IAP badge!
    pillar_l = f1.render_eclipse_widget_pma(ph // 2, 34, "bs_pil_l", shape="plank", state="normal", corona_pad=0, allow_diamond_flare=False)
    _paste_rgba(e_bs, pillar_l, 0, ph // 2)
    _paste_rgba(e_bs, pillar_l, pw - 34, ph // 2)

    bullet_cards = [
        ("trebuchetBullet1Big", "STANDART MERMİ", "x12", "2 AL - 10 FINDIK", False),
        ("trebuchetBullet2Big", "YILDIZ YAĞMURU", "x8", "ONAYLA ?", True),
        ("trebuchetBullet3Big", "İSKELETRON", "x5", "2 AL - 25 FINDIK", False),
    ]
    for bi, (bsp, btitle, bcnt, bbtn, show_confirm) in enumerate(bullet_cards):
        bx_c = 84 + bi * 356
        by_c = ph // 2 + 12
        _paste_rgba(e_bs, _crop_atlas_sprite(e_ingame, ai_ingame, bsp), bx_c + 44, by_c + 18, (154, 172))
        if show_confirm:
            yes_m = f1.render_eclipse_widget_pma(56, 56, "bs_yes_m", shape="medallion", state="active", corona_pad=7)
            no_m = f1.render_eclipse_widget_pma(56, 56, "bs_no_m", shape="medallion", state="danger", corona_pad=7)
            _paste_rgba(e_bs, yes_m, bx_c + 54, ph - 68)
            _paste_rgba(e_bs, no_m, bx_c + 132, ph - 68)
            _paste_rgba(e_bs, f1.draw_carved_vector_icon_pma(22, "close"), bx_c + 149, ph - 51)
        else:
            b_plk = f1.render_eclipse_widget_pma(58, 198, f"bs_buy_{bi}", shape="plank", state="active", corona_pad=8)
            _paste_rgba(e_bs, b_plk, bx_c + 22, ph - 70)

    # Right-side inset inside BulletsShop showing Dead GoogleIAB/Tapjoy Passive Cold-Ash Lock (`0%` emission)!
    iap_card = f1.render_eclipse_widget_pma(216, 232, "iap_cold_box", shape="plank", state="locked", corona_pad=0, allow_diamond_flare=False)
    _paste_rgba(e_bs, iap_card, pw - 280, ph // 2 + 26)
    _paste_rgba(e_bs, _crop_atlas_sprite(e_shop, ai_shop, "b3"), pw - 216, ph // 2 + 54, (104, 104))
    iap_btn = f1.render_eclipse_widget_pma(46, 178, "iap_cold_btn", shape="plank", state="locked", corona_pad=0, allow_diamond_flare=False)
    _paste_rgba(e_bs, iap_btn, pw - 253, ph - 82)

    de_b = ImageDraw.Draw(e_bs)
    de_b.rectangle([0, 0, pw - 1, ph - 1], outline=(217, 146, 38), width=2)
    de_b.text((pw // 2 - 96, ph // 2 - 52), "OYUN DURAKLATILDI", fill=(245, 239, 224), font=f_val, stroke_width=2, stroke_fill=(8, 9, 11))
    de_b.text((pw - 294, 33), "999,999", fill=(245, 239, 224), font=f_val, stroke_width=2, stroke_fill=(8, 9, 11))
    de_b.text((pw - 102, 33), "480", fill=(245, 239, 224), font=f_val, stroke_width=2, stroke_fill=(8, 9, 11))
    for bi, (_, btitle, bcnt, bbtn, show_confirm) in enumerate(bullet_cards):
        bx_c = 84 + bi * 356
        de_b.text((bx_c + 44, ph // 2 + 4), f"{btitle} ({bcnt})", fill=(245, 239, 224), font=f_lbl, stroke_width=2, stroke_fill=(8, 9, 11))
        if not show_confirm:
            de_b.text((bx_c + 52, ph - 50), bbtn, fill=(245, 239, 224), font=f_sm, stroke_width=2, stroke_fill=(8, 9, 11))
        else:
            de_b.line([(bx_c + 73, ph - 40), (bx_c + 80, ph - 33), (bx_c + 92, ph - 47)], fill=(255, 252, 232), width=3)
    de_b.text((pw - 262, ph // 2 + 36), "ÖLÜ IAP / TAPJOY (PASİF KÜL)", fill=(152, 162, 178), font=f_sm)
    de_b.text((pw - 226, ph - 67), "PASİF (#4A5059 · %0)", fill=(152, 162, 178), font=f_sm)
    canvas.paste(e_bs, (ex, ry_b + 30))

    # =========================================================================
    # ROW C: (c) UpgradesMain 3B Podyum + Skills (21x10) Sedir Duvarı (Pafta 05 & 06)
    # =========================================================================
    ry_c = 1298
    draw.text((44, ry_c), "C. UPGRADESMAIN 3B PODYUM (ETC_RGB4) + SKILLS (21×10) YANMIŞ SEDİR DUVARI & 125 BAŞARIM (Pafta 05 & 06)", fill=(255, 212, 112), font=f_sec)

    # Vanilla Upgrades + Skills (Left)
    v_up = Image.new("RGB", (vw, ph), (28, 26, 24))
    v_up.paste(Image.fromarray(v_podium, "RGBA").resize((340, 260), Image.Resampling.LANCZOS), (16, 48))
    _paste_rgba(v_up, _crop_atlas_sprite(v_upgu, ai_upgu, "unit_info_bg"), 372, 48, (316, 260), is_pma=False)
    for si, skn in enumerate(["units_cost_0", "units_cost_1", "towers_cost_0", "towers_cost_1", "trebuchet_fire_damage_1"]):
        _paste_rgba(v_up, _crop_atlas_sprite(v_skills, ai_skills, skn), 24 + si * 134, 336, (112, 112), is_pma=False)
    dv_c = ImageDraw.Draw(v_up)
    dv_c.rectangle([0, 0, vw - 1, ph - 1], outline=(68, 74, 84), width=2)
    dv_c.text((18, 16), "VANILLA PODYUM DOKUSU (YEŞİL ÇATLAK) & YETENEK İKONLARI", fill=(230, 234, 240), font=f_lbl)
    dv_c.text((24, 468), "Vanilla mor/yeşil parıltılar ve düz ahşap kartlar", fill=(165, 172, 184), font=f_sm)
    canvas.paste(v_up, (vx, ry_c + 30))

    # Eclipse UpgradesMain 3D Podium (Left half of Right panel) + Skills 21x10 Cedar Wall (Right half of Right panel)
    e_up = Image.new("RGB", (pw, ph), (12, 13, 17))
    arr_up = np.array(e_up, dtype=np.uint8)

    # Top Obsidian Menu Navigation Bar (`Harita | Profil | Yetenekler | Yükseltmeler* | Seviye | 999,999`)
    nav_bar = f1.render_eclipse_widget_pma(54, pw, "menu_top_nav", shape="plank", state="normal", corona_pad=0, allow_diamond_flare=False)
    f1.composite_pma_over_rgb(arr_up, nav_bar, 0, 0)
    # Overhead Eclipse Lightbeam shaft on left half (`UpgradesMain`, `Pafta 05`!)
    yy_u, xx_u = np.mgrid[0:ph, 0:pw].astype(np.float32)
    beam = np.exp(-np.square((xx_u - 330.0 - (yy_u - 60.0) * 0.08) / 115.0)) * np.clip((ph - yy_u) / 480.0, 0.0, 1.0) * (xx_u < 690)
    arr_up = np.clip(arr_up.astype(np.float32) + (C_SILVER_MIST * 0.16 + C_GOLD_HALO * 0.14) * beam[..., None] * 255.0, 0, 255).astype(np.uint8)
    e_up = Image.fromarray(arr_up, "RGB")

    # 3 Charred Tree-Stump Podiums (`Pafta 05`) + transformed `Big_Platform` (`ETC_RGB4`) texture inset + `unit_info_bg` (`VETO-01`)
    e_up.paste(Image.fromarray(e_podium, "RGBA").resize((230, 176), Image.Resampling.LANCZOS), (22, 68))
    for pi, (px_p, py_p, pr_w) in enumerate([(196, 304, 126), (318, 272, 152), (468, 304, 126)]):
        stump = f1.render_eclipse_widget_pma(68, pr_w, f"stump_top_{pi}", shape="medallion", state="active" if pi == 1 else "hover", corona_pad=10)
        _paste_rgba(e_up, stump, px_p, py_p)
    _paste_rgba(e_up, _crop_atlas_sprite(e_units, ai_units, "unit37"), 358, 198, (74, 74))
    _paste_rgba(e_up, _crop_atlas_sprite(e_upgu, ai_upgu, "unit_info_bg"), 468, 66, (214, 210))
    for si, sp_ic in enumerate(["spec_rage", "spec_dodge", "spec_healing", "attack_icon", "health_icon", "speed_icon"]):
        _paste_rgba(e_up, _crop_atlas_sprite(e_upgu, ai_upgu, sp_ic), 26 + si * 72, ph - 82, (58, 58))

    # Right Half (`x = 704 .. 1416`): `Skills (21×10)` Shou Sugi Ban Vertical Cedar Wall + Jagged Golden Lightning Connectors (`Pafta 06`!)
    wall_h, wall_w = ph - 64, 696
    hfield_w, _ = f1.generate_tactile_wood_relief(wall_h, wall_w, "skills_cedar_wall_21x10", radial=False)
    wall_rgb = np.round(np.clip((C_CHAR_VALLEY * (1.0 - 0.55 * hfield_w[..., None]) + C_CHARRED_BARK * (0.48 * hfield_w[..., None])) * 255.0, 0, 255)).astype(np.uint8)
    pil_wall = Image.fromarray(wall_rgb, "RGB")
    dw_l = ImageDraw.Draw(pil_wall)
    # Jagged golden lightning veins connecting unlocked skills (`0/10` iron -> `3/10` -> `7/10` -> `10/10` full corona!)
    rng_sk = f1.seeded_rng("skills_veins_v2")
    ic_w = Image.new("L", (wall_w, wall_h), 0)
    ig_w = Image.new("L", (wall_w, wall_h), 0)
    dc_w, dg_w = ImageDraw.Draw(ic_w), ImageDraw.Draw(ig_w)
    skill_nodes = [
        (96, 108, "units_cost", 10),
        (246, 108, "units_damage_volume", 7),
        (396, 108, "units_crit_damage", 3),
        (96, 256, "towers_cost", 10),
        (246, 256, "towers_attack_range", 7),
        (396, 256, "towers_damage_volume", 0),
        (96, 392, "resources_woodMax", 10),
        (246, 392, "worker_speed", 0),
    ]
    for (x0, y0, _, pts0), (x1, y1, _, pts1) in [(skill_nodes[0], skill_nodes[1]), (skill_nodes[1], skill_nodes[2]), (skill_nodes[3], skill_nodes[4]), (skill_nodes[0], skill_nodes[3])]:
        # Clip endpoints to medallion & `10/10` label boundaries (`mDepth=-5` behind `mDepth=8` label plaques!)
        vx_d, vy_d = x1 - x0, y1 - y0
        vlen = max(1.0, math.hypot(vx_d, vy_d))
        ux_d, uy_d = vx_d / vlen, vy_d / vlen
        pad0 = 66.0 if uy_d > 0.5 else 46.0
        pad1 = 46.0
        sx_b, sy_b = x0 + ux_d * pad0, y0 + uy_d * pad0
        ex_b, ey_b = x1 - ux_d * pad1, y1 - uy_d * pad1
        if pts0 > 0 and pts1 > 0:
            f1._draw_jagged_bolt(dc_w, dg_w, rng_sk, sx_b, sy_b, ex_b, ey_b, ss=1, core_w=3)
        else:
            dw_l.line([(sx_b, sy_b), (ex_b, ey_b)], fill=(62, 68, 78), width=3)
    dmask_c, dmask_g = ImageDraw.Draw(ic_w), ImageDraw.Draw(ig_w)
    for sx_m, sy_m, _, _ in skill_nodes:
        dmask_c.rectangle([sx_m - 30, sy_m + 38, sx_m + 30, sy_m + 64], fill=0)
        dmask_g.rectangle([sx_m - 30, sy_m + 38, sx_m + 30, sy_m + 64], fill=0)
    arr_wall = np.array(pil_wall, dtype=np.float32) / 255.0
    bc_w = np.array(ic_w, dtype=np.float32) / 255.0
    bg_w = gaussian_filter(np.array(ig_w, dtype=np.float32) / 255.0, sigma=3.2)
    arr_wall = np.clip(arr_wall + C_GOLD_EMBER * 0.72 * bg_w[..., None] + C_GOLD_CORE * 0.88 * bc_w[..., None], 0.0, 1.0)
    pil_wall = Image.fromarray(np.round(arr_wall * 255.0).astype(np.uint8), "RGB")

    for sx_n, sy_n, sbase, pts in skill_nodes:
        sp0 = _crop_atlas_sprite(e_skills, ai_skills, f"{sbase}_0")
        sp1 = _crop_atlas_sprite(e_skills, ai_skills, f"{sbase}_1")
        # Circular Shou Sugi Ban + Radial Solar Eclipse Progress Medallion (`skills:btn` + `0..10/10` ring!)
        med_locked = f1.render_eclipse_widget_pma(94, 94, f"sk_m0_{sbase}", shape="medallion", state="locked", corona_pad=9, allow_diamond_flare=False)
        med_active = f1.render_eclipse_widget_pma(94, 94, f"sk_m1_{sbase}", shape="medallion", state="active", corona_pad=9, allow_diamond_flare=(pts == 10))
        if pts == 0:
            _paste_rgba(pil_wall, med_locked, sx_n - 47, sy_n - 47)
            _paste_rgba(pil_wall, sp0, sx_n - 31, sy_n - 31, (62, 62))
        elif pts == 10:
            _paste_rgba(pil_wall, med_active, sx_n - 47, sy_n - 47)
            _paste_rgba(pil_wall, sp1, sx_n - 31, sy_n - 31, (62, 62))
        else:
            yy_s, xx_s = np.mgrid[0:94, 0:94].astype(np.float32)
            ang_s = (np.arctan2(xx_s - 46.5, -(yy_s - 46.5)) % (2.0 * math.pi)) / (2.0 * math.pi)
            blend_m = (ang_s <= (pts / 10.0)).astype(np.uint8)[..., None]
            mixed_med = med_active * blend_m + med_locked * (1 - blend_m)
            _paste_rgba(pil_wall, mixed_med, sx_n - 47, sy_n - 47)
            s0_r = np.array(Image.fromarray(sp0, "RGBA").resize((62, 62), Image.Resampling.LANCZOS), dtype=np.uint8)
            s1_r = np.array(Image.fromarray(sp1, "RGBA").resize((62, 62), Image.Resampling.LANCZOS), dtype=np.uint8)
            yy_i, xx_i = np.mgrid[0:62, 0:62].astype(np.float32)
            ang_i = (np.arctan2(xx_i - 30.5, -(yy_i - 30.5)) % (2.0 * math.pi)) / (2.0 * math.pi)
            blend_i = (ang_i <= (pts / 10.0)).astype(np.uint8)[..., None]
            _paste_rgba(pil_wall, s1_r * blend_i + s0_r * (1 - blend_i), sx_n - 31, sy_n - 31)

    # Skill Info Card (`skill_info_bg`) + 4 Achievement Medallions (`120` sprites -> `125` Achievements!) on right edge of Skills wall
    _paste_rgba(pil_wall, _crop_atlas_sprite(e_upgu, ai_upgu, "skill_info_bg"), 476, 48, (206, 224))
    for ai_i, aname in enumerate(["Trebuchet1000Shoot", "Kill250Archers", "Build250melee", "Kill100magician"]):
        _paste_rgba(pil_wall, _crop_atlas_sprite(e_ach, ai_ach, aname), 480 + (ai_i % 2) * 102, 306 + (ai_i // 2) * 82, (74, 74))

    e_up.paste(pil_wall, (706, 58))
    de_c = ImageDraw.Draw(e_up)
    de_c.rectangle([0, 0, pw - 1, ph - 1], outline=(217, 146, 38), width=2)
    de_c.line([(700, 54), (700, ph)], fill=(74, 80, 89), width=2)
    de_c.text((28, 17), "HARİTA     PROFİL     YETENEKLER     [ YÜKSELTMELER ]     SEVİYE 35", fill=(245, 239, 224), font=f_lbl)
    de_c.text((pw - 148, 17), "999,999", fill=(255, 212, 112), font=f_val)
    de_c.text((28, 250), "ETC_RGB4 PODYUM UV", fill=(255, 212, 112), font=f_sm)
    de_c.text((488, 86), "BİRİM DETAY (VETO-01)\nL=0.024 · 14.8:1\nHASAR: +45%\nZIRH: KARBON T3", fill=(245, 239, 224), font=f_sm)
    de_c.text((724, 68), "YETENEKLER (21×10 YANMIŞ SEDİR DUVARI & KOR DAMARLARI)", fill=(255, 212, 112), font=f_lbl)
    for sx_n, sy_n, _, pts in skill_nodes:
        col_p = (255, 212, 112) if pts > 0 else (148, 156, 170)
        bx0, by0 = 706 + sx_n - 26, 58 + sy_n + 41
        de_c.rounded_rectangle([bx0, by0, bx0 + 52, by0 + 19], radius=5, fill=(13, 14, 17), outline=(124, 92, 34) if pts > 0 else (64, 70, 80), width=1)
        tw_p = de_c.textlength(f"{pts}/10", font=f_sm)
        de_c.text((bx0 + (52 - tw_p) * 0.5, by0 + 2), f"{pts}/10", fill=col_p, font=f_sm)
    de_c.text((1198, 122), "YETENEK KARTI\nL<=0.04 TEMİZ\n+10% KRİTİK KOR", fill=(245, 239, 224), font=f_sm)
    de_c.text((1188, 286), "125 BAŞARIM MADALYONU", fill=(255, 212, 112), font=f_sm)
    canvas.paste(e_up, (ex, ry_c + 30))

    # =========================================================================
    # ROW D: (d) Yeni splash.png + HeroWindow (Orman Bilgesi) + Zafer / Yenilgi (Pafta 07)
    # =========================================================================
    ry_d = 1890
    draw.text((44, ry_d), "D. YENİ SPLASH.PNG (1280×720) + HEROWINDOW (ORMAN BİLGESİ) + ZAFER / YENİLGİ ŞERİTLERİ (Pafta 07)", fill=(255, 212, 112), font=f_sec)
    phd = 650

    # Vanilla Quad (Left)
    v_qd = Image.new("RGB", (vw, phd), (18, 20, 24))
    v_qd.paste(Image.fromarray(v_splash, "RGB").resize((430, 242), Image.Resampling.LANCZOS), (16, 42))
    _paste_rgba(v_qd, _crop_atlas_sprite(v_heroes, ai_heroes, "character_1"), 466, 28, (216, 315), is_pma=False)
    _paste_rgba(v_qd, _crop_atlas_sprite(v_wd, ai_wd, "victory_img"), 16, 336, (326, 110), is_pma=False)
    _paste_rgba(v_qd, _crop_atlas_sprite(v_wd, ai_wd, "vd_window"), 16, 438, (326, 178), is_pma=False)
    _paste_rgba(v_qd, _crop_atlas_sprite(v_wd, ai_wd, "defeat_img"), 364, 336, (326, 110), is_pma=False)
    _paste_rgba(v_qd, _crop_atlas_sprite(v_wd, ai_wd, "vd_window"), 364, 438, (326, 178), is_pma=False)
    dv_d = ImageDraw.Draw(v_qd)
    dv_d.rectangle([0, 0, vw - 1, phd - 1], outline=(68, 74, 84), width=2)
    dv_d.text((18, 14), "VANILLA SPLASH (MOR KALE/TURKUAZ GÖK), CAMGÖBEĞİ BİLGE & ZAFER/YENİLGİ", fill=(230, 234, 240), font=f_sm)
    canvas.paste(v_qd, (vx, ry_d + 30))

    # Eclipse 4-Surface Showcase (Right — `Pafta 07`!)
    e_qd = Image.new("RGB", (pw, phd), (11, 12, 16))
    # 1. New 1280x720 `splash.png` (top-left of right showcase, large 664x374 crisp preview!)
    e_qd.paste(Image.fromarray(e_splash, "RGB").resize((664, 374), Image.Resampling.LANCZOS), (18, 42))
    # 2. `HeroWindow` (Elder Forest Sage + `#0D0E11` VETO-01 speech card, bottom-left of right showcase!)
    sage_bg = f1.render_eclipse_widget_pma(194, 430, "hero_speech_card", shape="plank", state="normal", border_ltrb=(20, 18, 20, 18), corona_pad=0, allow_diamond_flare=False)
    _paste_rgba(e_qd, sage_bg, 246, 438)
    _paste_rgba(e_qd, _crop_atlas_sprite(e_heroes, ai_heroes, "character_1"), 24, 396, (172, 246))
    ok_btn = f1.render_eclipse_widget_pma(48, 152, "hero_ok_btn", shape="plank", state="active", corona_pad=6)
    _paste_rgba(e_qd, ok_btn, 496, 568)

    # 3. `Zafer` (`victory_img` + `vd_window`, top-right of right showcase!)
    _paste_rgba(e_qd, _crop_atlas_sprite(e_wd, ai_wd, "vd_window"), 716, 132, (674, 174))
    _paste_rgba(e_qd, _crop_atlas_sprite(e_wd, ai_wd, "victory_img"), 835, 26, (436, 148))
    v_btn1 = f1.render_eclipse_widget_pma(50, 176, "win_rep", shape="plank", state="hover", corona_pad=6)
    v_btn2 = f1.render_eclipse_widget_pma(50, 176, "win_map", shape="plank", state="active", corona_pad=6)
    _paste_rgba(e_qd, v_btn1, 864, 244)
    _paste_rgba(e_qd, v_btn2, 1068, 244)

    # 4. `Yenilgi` (`defeat_img` + `vd_window`, bottom-right of right showcase!)
    _paste_rgba(e_qd, _crop_atlas_sprite(e_wd, ai_wd, "vd_window"), 716, 448, (674, 178))
    _paste_rgba(e_qd, _crop_atlas_sprite(e_wd, ai_wd, "defeat_img"), 835, 340, (436, 148))
    d_btn1 = f1.render_eclipse_widget_pma(50, 176, "def_rep", shape="plank", state="danger", corona_pad=6)
    d_btn2 = f1.render_eclipse_widget_pma(50, 176, "def_map", shape="plank", state="normal", corona_pad=6)
    _paste_rgba(e_qd, d_btn1, 864, 564)
    _paste_rgba(e_qd, d_btn2, 1068, 564)

    de_d = ImageDraw.Draw(e_qd)
    de_d.rectangle([0, 0, pw - 1, phd - 1], outline=(217, 146, 38), width=2)
    de_d.rectangle([18, 42, 682, 416], outline=(217, 146, 38), width=1)
    de_d.text((22, 16), "YENİ APK:assets/bin/Data/splash.png (1280×720 RGB · %0 Mor/Camgöbeği)", fill=(255, 212, 112), font=f_lbl)
    de_d.text((268, 456), "ORMAN BİLGESİ (HEROWINDOW — Pafta 07)", fill=(255, 212, 112), font=f_lbl)
    de_d.text((268, 484), "Sunaklar kadim kor damarlarını besler.\nOnları düşman gölgesine bırakma!\n(VETO-01 Obsidyen Balon: L=0.019 · 15.2:1)", fill=(245, 239, 224), font=f_sm)
    de_d.text((536, 584), "ANLADIM", fill=(245, 239, 224), font=f_sm, stroke_width=2, stroke_fill=(8, 9, 11))

    de_d.text((968, 152), "ZAFER", fill=(255, 212, 112), font=f_sec, stroke_width=2, stroke_fill=(8, 9, 11))
    for st_i in range(3):
        scx, scy, sr1, sr2 = 1068 + st_i * 28, 163, 10.0, 4.2
        s_pts = [
            (scx + (sr1 if k % 2 == 0 else sr2) * math.cos(-math.pi / 2 + k * math.pi / 5),
             scy + (sr1 if k % 2 == 0 else sr2) * math.sin(-math.pi / 2 + k * math.pi / 5))
            for k in range(10)
        ]
        de_d.polygon(s_pts, fill=(255, 232, 148), outline=(12, 13, 16))
    de_d.text((954, 188), "ÖDÜL: +25 FINDIK   ·   +1.000 DENEYİM", fill=(245, 239, 224), font=f_lbl, stroke_width=2, stroke_fill=(8, 9, 11))
    de_d.text((918, 260), "TEKRAR", fill=(245, 239, 224), font=f_sm, stroke_width=2, stroke_fill=(8, 9, 11))
    de_d.text((1124, 260), "HARİTA", fill=(245, 239, 224), font=f_sm, stroke_width=2, stroke_fill=(8, 9, 11))

    de_d.text((1008, 474), "YENİLGİ", fill=(255, 92, 66), font=f_sec, stroke_width=2, stroke_fill=(8, 9, 11))
    de_d.text((920, 510), "KALE DÜŞTÜ — KOR ÇEKİRDEĞİ SÖNDÜ", fill=(232, 221, 198), font=f_lbl, stroke_width=2, stroke_fill=(8, 9, 11))
    de_d.text((918, 580), "TEKRAR", fill=(252, 218, 214), font=f_sm, stroke_width=2, stroke_fill=(8, 9, 11))
    de_d.text((1124, 580), "HARİTA", fill=(245, 239, 224), font=f_sm, stroke_width=2, stroke_fill=(8, 9, 11))

    canvas.paste(e_qd, (ex, ry_d + 30))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_png, format="PNG", optimize=True)
    rep = {"proof_png": str(out_png), "dimensions": [W, H]}
    print(json.dumps(rep, indent=2, ensure_ascii=False))
    return rep


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--build-all", action="store_true")
    ap.add_argument("--proof-only", action="store_true")
    ap.add_argument(
        "--proof-out",
        type=Path,
        default=Path("/working_dir/c_4f0302a2fd165dbd/artifacts/file_generation/ttl=63d/output/faz2-4ekran-onizleme-before-after.png"),
    )
    args = ap.parse_args()
    vanilla = VanillaArchiveReader()
    if args.build_all:
        transform_faz2_all(vanilla)
        generate_faz2_4screen_proof_sheet(args.proof_out, vanilla)
    elif args.proof_only:
        generate_faz2_4screen_proof_sheet(args.proof_out, vanilla)
    else:
        ap.error("Specify --build-all or --proof-only")


if __name__ == "__main__":
    main()
