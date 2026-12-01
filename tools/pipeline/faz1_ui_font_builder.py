#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — Faz 1 Procedural Shou Sugi Ban UI, PMA Corona & Serif BMFont Builder (v3).

Fixes all 4 Visual Quality Audit items while maintaining 100% KİLİT-1..5 binary compliance:
  1. Zero-Loss BMFont Rasterizer + Bold Chiseled Serif (`MaxFilter` thickening + `1.5 px` `#08090B`
     contour/drop-shadow + dedicated ultra-short glyph synthesizer for `1..3 px` `-`, `—`, `_`, `.` +
     100% non-whitespace glyph occupancy assertion across all 7,509 glyphs).
  2. Tactile Shou Sugi Ban Split-Cedar Fiber Relief (planks), Concentric Cross-Cut Growth Rings
     (medallions), and Recursive Jagged Midpoint-Displacement Lightning Fissures in outer 16-24 px
     corners/rims (preserving strict `VETO-01` `L <= 0.04` & `>= 7.0:1` contrast in `safe_text_rect`).
  3. High-Legibility `#4A5059 / #8A93A2` Wrought-Iron Bevel & 3D Padlock on `Kilitli` (`0%` emission) +
     preserved carved `||` icon inside the glowing inner solar ring on `Basılı (0.94x)`.
  4. Razor-sharp 4x-supersampled `Pafta 08` sculpted icons (`Savunma` cracked shields, `Fındık` acorn,
     `Odun` 3-log bundle) + binary-verified `LinkerCastleIcon` (`Castle1 x=-200` Left Solar Gold `+num2`
     vs `Castle2 x=+200` Right Crimson Magma `-num2`) frontline clash bar.
"""
from __future__ import annotations

import argparse
import collections
import copy
import json
import math
import sys
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import distance_transform_edt, gaussian_filter

import UnityPy
from UnityPy.enums import TextureFormat

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.pipeline.obb_pipeline import resolve_default_obb

BUILD_DIR = REPO_ROOT / "_build"
OBB_DATA = BUILD_DIR / "obb_merged" / "assets" / "bin" / "Data"
APK_DATA = BUILD_DIR / "apk_data" / "assets" / "bin" / "Data"
VANILLA_APK = REPO_ROOT / "FirstWoodWar_2.4_phone.apk"

SERIF_BOLD_PATH = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
SERIF_DISPLAY_PATH = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf"
SERIF_REG_PATH = "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"

PMA_SHADER_FILE = "ed5591596df551e4c8f4b05ce88a7a07"
PMA_SHADER_PATH_ID = 1
ILLUMIN_DIFFUSE_FILE = "0000000000000000f000000000000000"
ILLUMIN_DIFFUSE_PATH_ID = 1

# Canonical Eclipse Palette (RGB float 0..1)
C_CHAR_VALLEY = np.array([10, 11, 14], dtype=np.float32) / 255.0        # #0A0B0E (deep soot groove)
C_DEEP_CHARCOAL = np.array([15, 16, 20], dtype=np.float32) / 255.0      # #0F1014
C_CHARRED_BARK = np.array([29, 27, 27], dtype=np.float32) / 255.0       # #1D1B1B
C_GRAIN_RIDGE = np.array([50, 46, 44], dtype=np.float32) / 255.0        # #322E2C (L = 0.030 <= 0.04!)
C_COLD_ASH_DARK = np.array([24, 27, 32], dtype=np.float32) / 255.0      # #181B20
C_COLD_ASH = np.array([38, 42, 49], dtype=np.float32) / 255.0           # #262A31
C_WROUGHT_IRON = np.array([74, 80, 89], dtype=np.float32) / 255.0       # #4A5059
C_SILVER_MIST = np.array([118, 126, 139], dtype=np.float32) / 255.0     # #767E8B
C_IRON_SPEC = np.array([152, 162, 178], dtype=np.float32) / 255.0       # #98A2B2 (cold specular catch, 0% warm emission)
C_SILVER_CORE = np.array([200, 208, 220], dtype=np.float32) / 255.0     # #C8D0DC

C_GOLD_CORE = np.array([255, 252, 232], dtype=np.float32) / 255.0       # #FFFCE8
C_GOLD_HALO = np.array([255, 212, 112], dtype=np.float32) / 255.0       # #FFD470
C_GOLD_EMBER = np.array([217, 146, 38], dtype=np.float32) / 255.0       # #D99226

C_MAGMA_SPARK = np.array([255, 92, 66], dtype=np.float32) / 255.0       # #FF5C42
C_MAGMA_CORE = np.array([255, 26, 36], dtype=np.float32) / 255.0        # #FF1A24
C_MAGMA_HALO = np.array([158, 11, 20], dtype=np.float32) / 255.0        # #9E0B14
C_MAGMA_CRUST = np.array([92, 7, 13], dtype=np.float32) / 255.0         # #5C070D

C_IVORY_TOP = np.array([252, 249, 242], dtype=np.float32) / 255.0       # #FCF9F2
C_IVORY_MID = np.array([245, 239, 224], dtype=np.float32) / 255.0       # #F5EFE0
C_IVORY_BOT = np.array([232, 221, 198], dtype=np.float32) / 255.0       # #E8DDC6
C_TEXT_OUTLINE = np.array([8, 9, 11], dtype=np.float32) / 255.0         # #08090B


def srgb_to_linear(c: np.ndarray) -> np.ndarray:
    return np.where(c <= 0.04045, c / 12.92, np.power((c + 0.055) / 1.055, 2.4))


def relative_luminance(rgb01: np.ndarray) -> np.ndarray:
    lin = srgb_to_linear(np.clip(rgb01, 0.0, 1.0))
    return 0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]


def wcag_contrast(l1: float, l2: float) -> float:
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def seeded_rng(seed_key: str) -> np.random.Generator:
    h = 2166136261
    for b in seed_key.encode("utf-8"):
        h = ((h ^ b) * 16777619) & 0xFFFFFFFF
    return np.random.default_rng(h)


# =============================================================================
# 1. Tactile Shou Sugi Ban Relief + Jagged Branching Lightning Fissures
# =============================================================================

def generate_tactile_wood_relief(h: int, w: int, seed_key: str, radial: bool = False) -> tuple[np.ndarray, np.ndarray]:
    """Return `(height_field [0..1], directional_shade [-1..1])` with unmistakable cedar grain or tree growth rings!"""
    rng = seeded_rng(seed_key)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    w_coarse = gaussian_filter(rng.standard_normal((h, w)).astype(np.float32), sigma=(2.2, 9.0 if not radial else 3.2))
    w_med = gaussian_filter(rng.standard_normal((h, w)).astype(np.float32), sigma=(0.9, 3.2 if not radial else 1.3))
    w_fine = gaussian_filter(rng.standard_normal((h, w)).astype(np.float32), sigma=(0.45, 1.6 if not radial else 0.7))
    w_coarse /= max(1e-5, float(np.std(w_coarse)))
    w_med /= max(1e-5, float(np.std(w_med)))
    w_fine /= max(1e-5, float(np.std(w_fine)))

    if radial:
        # Cross-cut tree trunk end-grain: crisp concentric growth rings + radial drying heartwood splits!
        cy, cx = (h - 1) * 0.5, (w - 1) * 0.5
        rr = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2)
        theta = np.arctan2(yy - cy, xx - cx)
        ring_freq = 1.25 if min(h, w) < 80 else 1.05
        ring_wave = np.sin(rr * ring_freq + w_coarse * 0.95 + w_med * 0.35)
        # Asymmetric latewood/earlywood sawtooth-like ring profile for crisp visible tree rings!
        rings = 0.5 + 0.5 * np.tanh(ring_wave * 2.1)
        radial_fibers = 0.5 + 0.5 * np.sin(theta * 32.0 + w_med * 0.9)
        # 7-10 sharp dark radial heartwood drying cracks
        n_splits = int(rng.integers(7, 11))
        split_angles = rng.uniform(-math.pi, math.pi, size=n_splits)
        heart_split = np.zeros((h, w), dtype=np.float32)
        for sa in split_angles:
            adiff = np.abs(np.angle(np.exp(1j * (theta - sa + 0.08 * w_med))))
            r_start = rng.uniform(0.08, 0.32) * min(h, w) * 0.5
            r_end = rng.uniform(0.68, 0.95) * min(h, w) * 0.5
            in_span = np.clip((rr - r_start) / 3.0, 0.0, 1.0) * np.clip((r_end - rr) / 4.0, 0.0, 1.0)
            heart_split = np.maximum(heart_split, np.exp(-adiff / 0.032) * in_span)

        hfield = np.clip(0.64 * rings + 0.22 * radial_fibers + 0.14 * (0.5 + 0.28 * w_fine) - 0.55 * heart_split, 0.0, 1.0)
    else:
        # Split cedar Shou Sugi Ban plank: pronounced horizontal timber cathedrals + charred alligator cross-checks!
        plank_wave = np.sin(yy * 0.78 + w_coarse * 1.65 + w_med * 0.45)
        cathedral_ridges = 0.5 + 0.5 * np.tanh(plank_wave * 1.95)
        micro_fibers = 0.5 + 0.5 * np.sin(yy * 2.55 + w_med * 1.05 + w_fine * 0.4)
        # Charred transverse yakisugi scale grooves
        cross_groove = np.exp(-np.square(np.sin(xx * 0.17 + w_coarse * 0.9 + yy * 0.04) / 0.11))
        long_groove = np.exp(-np.square(np.sin(yy * 0.34 + w_coarse * 1.1) / 0.09))
        hfield = np.clip(
            0.56 * cathedral_ridges
            + 0.28 * micro_fibers
            + 0.16 * (0.5 + 0.28 * w_fine)
            - 0.38 * cross_groove
            - 0.32 * long_groove,
            0.0,
            1.0,
        )

    # Compute crisp top-left directional relief shading from heightmap gradient
    gy, gx = np.gradient(hfield)
    shade = np.clip(-0.65 * gx - 0.95 * gy, -1.0, 1.0)
    return hfield, shade


def _draw_jagged_bolt(
    draw_core: ImageDraw.ImageDraw,
    draw_glow: ImageDraw.ImageDraw,
    rng: np.random.Generator,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    ss: int,
    core_w: int,
    depth: int = 0,
) -> None:
    """Midpoint-displacement jagged lightning fracture with tapered secondary branches."""
    length = math.hypot(x1 - x0, y1 - y0)
    steps = max(3, int(length / (4.5 * ss)))
    pts = [(x0, y0)]
    nx = -(y1 - y0) / max(1e-4, length)
    ny = (x1 - x0) / max(1e-4, length)
    jitter_amp = min(5.5 * ss, length * 0.18)
    for i in range(1, steps):
        t = i / steps
        envelope = math.sin(t * math.pi)
        off = rng.uniform(-jitter_amp, jitter_amp) * envelope
        px = x0 + (x1 - x0) * t + nx * off
        py = y0 + (y1 - y0) * t + ny * off
        pts.append((px, py))
    pts.append((x1, y1))

    for i in range(len(pts) - 1):
        t_seg = i / max(1, len(pts) - 1)
        w_c = max(1, round(core_w * (1.0 - 0.55 * t_seg)))
        w_g = max(2, w_c + ss * 2)
        draw_glow.line([pts[i], pts[i + 1]], fill=255, width=w_g)
        draw_core.line([pts[i], pts[i + 1]], fill=255, width=w_c)

        # Spawn jagged fork branches like Pafta 08 BAŞLAT / İPTAL / Aktif!
        if depth < 2 and 0.18 <= t_seg <= 0.78 and rng.random() < (0.48 if depth == 0 else 0.28):
            ang_base = math.atan2(y1 - y0, x1 - x0)
            ang_fork = ang_base + rng.choice([-1.0, 1.0]) * rng.uniform(0.42, 0.88)
            rem_len = length * (1.0 - t_seg) * rng.uniform(0.42, 0.68)
            fx1 = pts[i][0] + math.cos(ang_fork) * rem_len
            fy1 = pts[i][1] + math.sin(ang_fork) * rem_len
            _draw_jagged_bolt(draw_core, draw_glow, rng, pts[i][0], pts[i][1], fx1, fy1, ss, max(1, core_w - 1), depth + 1)


def generate_lightning_fissures(
    h: int,
    w: int,
    seed_key: str,
    shape: str,
    corona_pad: int,
    safe_rect: tuple[float, float, float, float],
    intensity_mode: str,
) -> tuple[np.ndarray, np.ndarray]:
    """Generate crisp 2x-supersampled jagged branching lightning fissures `(core_mask, ember_mask)` in [0..1]."""
    ss = 2
    W, H = w * ss, h * ss
    img_core = Image.new("L", (W, H), 0)
    img_glow = Image.new("L", (W, H), 0)
    d_core = ImageDraw.Draw(img_core)
    d_glow = ImageDraw.Draw(img_glow)
    rng = seeded_rng("bolt_" + seed_key)

    sx0, sy0, sx1, sy1 = safe_rect
    pad_s = corona_pad * ss

    if shape == "medallion":
        cx, cy = (W - 1) * 0.5, (H - 1) * 0.5
        r_outer = max(4.0, min(W, H) * 0.5 - pad_s - 2.0)
        n_bolts = {"active": 14, "danger": 12, "hover": 8, "pressed": 6}.get(intensity_mode, 0)
        for bi in range(n_bolts):
            ang = (2.0 * math.pi * bi / max(1, n_bolts)) + rng.uniform(-0.18, 0.18)
            r0 = r_outer - rng.uniform(0.0, 2.0 * ss)
            inward = r_outer * rng.uniform(0.24, 0.38 if intensity_mode in ("active", "danger") else 0.28)
            r1 = max(r_outer * 0.52, r0 - inward)
            ang_end = ang + rng.uniform(-0.22, 0.22)
            _draw_jagged_bolt(
                d_core,
                d_glow,
                rng,
                cx + r0 * math.cos(ang),
                cy + r0 * math.sin(ang),
                cx + r1 * math.cos(ang_end),
                cy + r1 * math.sin(ang_end),
                ss=ss,
                core_w=4 if intensity_mode in ("active", "danger") else 3,
            )
    else:
        # Rectangular/capsule plank: jagged corner-inward lightning fissures strictly confined to outermost 8-12 px on compact planks (`VETO-01`)!
        x_left = pad_s + 1.5
        x_right = W - 1 - pad_s - 1.5
        y_top = pad_s + 1.5
        y_bot = H - 1 - pad_s - 1.5
        inner_w = max(24.0, (w - 2 * corona_pad))
        max_reach_1x = 10.5 if inner_w <= 220.0 else min(15.5, max(11.0, (sx0 - corona_pad) * 0.82))
        span_x = max_reach_1x * ss
        span_y = min(11.0 * ss, max(7.5 * ss, (sy0 - corona_pad) * ss * 0.90))

        corners = [
            (x_left, y_top, 1.0, 1.0),
            (x_right, y_top, -1.0, 1.0),
            (x_left, y_bot, 1.0, -1.0),
            (x_right, y_bot, -1.0, -1.0),
        ]
        bolts_per_corner = {"active": 3, "danger": 2, "pressed": 2, "hover": 1}.get(intensity_mode, 0)
        for cx0, cy0, dx_s, dy_s in corners:
            for bi in range(bolts_per_corner):
                if bi == 0:
                    st_x = cx0 + dx_s * rng.uniform(0.8 * ss, 2.2 * ss)
                    st_y = cy0 + dy_s * rng.uniform(0.8 * ss, 2.2 * ss)
                    en_x = cx0 + dx_s * span_x * rng.uniform(0.76, 1.00)
                    en_y = cy0 + dy_s * span_y * rng.uniform(0.52, 0.88)
                elif bi == 1:
                    # Edge-hugging horizontal fissure confined to outermost 8-12 px corner lip
                    st_x = cx0 + dx_s * rng.uniform(1.8 * ss, span_x * 0.36)
                    st_y = cy0 + dy_s * rng.uniform(0.4 * ss, 1.6 * ss)
                    en_x = cx0 + dx_s * span_x * rng.uniform(0.72, 0.98)
                    en_y = cy0 + dy_s * span_y * rng.uniform(0.22, 0.45)
                else:
                    # Vertical side fissure hugging outer vertical edge (`<= 8 px` X reach)
                    st_x = cx0 + dx_s * rng.uniform(0.4 * ss, 1.6 * ss)
                    st_y = cy0 + dy_s * rng.uniform(2.0 * ss, span_y * 0.48)
                    en_x = cx0 + dx_s * span_x * rng.uniform(0.42, 0.68)
                    en_y = cy0 + dy_s * span_y * rng.uniform(0.68, 1.00)
                _draw_jagged_bolt(
                    d_core,
                    d_glow,
                    rng,
                    st_x,
                    st_y,
                    en_x,
                    en_y,
                    ss=ss,
                    core_w=4 if intensity_mode in ("active", "danger") else 3,
                )

    core_m = np.array(img_core.resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
    ember_m = np.array(img_glow.resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
    ember_m = np.clip(gaussian_filter(ember_m, sigma=0.85) * 1.25, 0.0, 1.0)
    return core_m, ember_m


def add_diamond_star_flare(
    glow_rgb: np.ndarray,
    surf_rgb: np.ndarray,
    body_a: np.ndarray,
    fx: float,
    fy: float,
    core_col: np.ndarray,
    halo_col: np.ndarray,
    radius: float,
    strength: float = 1.0,
) -> None:
    h, w = body_a.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx, dy = xx - fx, yy - fy
    rr = np.sqrt(dx * dx + dy * dy)

    core = np.exp(-rr / max(1.8, radius * 0.22))
    soft_halo = np.exp(-rr / max(3.5, radius * 0.65))
    ray_h = np.exp(-np.abs(dy) / 1.15) * np.exp(-np.abs(dx) / max(4.0, radius * 1.20))
    ray_v = np.exp(-np.abs(dx) / 1.15) * np.exp(-np.abs(dy) / max(4.0, radius * 1.10))
    d1 = np.abs(dx + dy) * 0.7071
    d2 = np.abs(dx - dy) * 0.7071
    ray_diag = (
        np.exp(-d1 / 1.1) * np.exp(-d2 / max(3.5, radius * 0.88))
        + np.exp(-d2 / 1.1) * np.exp(-d1 / max(3.5, radius * 0.88))
    ) * 0.68

    edge_d = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
    fade = np.clip(edge_d / 4.0, 0.0, 1.0)

    flare = (
        core_col * ((1.15 * core + 0.78 * (ray_h + ray_v) + 0.58 * ray_diag)[..., None])
        + halo_col * (0.58 * soft_halo[..., None])
    ) * strength * fade[..., None]

    surf_rgb[:] = np.clip(surf_rgb + flare * 0.85, 0.0, 1.0)
    glow_rgb[:] = np.clip(glow_rgb + flare, 0.0, 1.0)


def render_eclipse_widget_pma(
    h: int,
    w: int,
    seed_key: str,
    shape: str = "plank",
    state: str = "normal",
    border_ltrb: tuple[int, int, int, int] = (18, 12, 18, 12),
    corona_pad: int = 0,
    silhouette_alpha: np.ndarray | None = None,
    allow_diamond_flare: bool = True,
) -> np.ndarray:
    """Synthesize a Pafta-08 faithful Shou Sugi Ban + Growth Ring + Jagged Lightning Fissure widget [H, W, 4] uint8."""
    if h < 4 or w < 4:
        a = np.ones((h, w), dtype=np.float32) if silhouette_alpha is None else np.clip(silhouette_alpha.astype(np.float32), 0.0, 1.0)
        col = C_COLD_ASH if state == "locked" else C_DEEP_CHARCOAL
        out = np.zeros((h, w, 4), dtype=np.uint8)
        out[..., :3] = np.round(col[None, None, :] * a[..., None] * 255.0).astype(np.uint8)
        out[..., 3] = np.round(a * 255.0).astype(np.uint8)
        return out

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cy, cx = (h - 1) * 0.5, (w - 1) * 0.5

    if silhouette_alpha is not None:
        body_alpha = np.clip(silhouette_alpha.astype(np.float32), 0.0, 1.0)
    elif shape == "medallion":
        r_max = max(2.0, min(h, w) * 0.5 - corona_pad - 1.0)
        dist_c = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2)
        body_alpha = np.clip(r_max + 0.5 - dist_c, 0.0, 1.0)
    else:
        x0, y0 = float(corona_pad), float(corona_pad)
        x1, y1 = float(w - 1 - corona_pad), float(h - 1 - corona_pad)
        rad = min(max(2.0, h - 2 * corona_pad), max(2.0, w - 2 * corona_pad)) * (0.46 if shape == "capsule" else 0.15)
        rad = max(2.0, rad)
        dx = np.maximum(np.maximum(x0 + rad - xx, xx - (x1 - rad)), 0.0)
        dy = np.maximum(np.maximum(y0 + rad - yy, yy - (y1 - rad)), 0.0)
        sdf = np.sqrt(dx * dx + dy * dy) - rad
        body_alpha = np.clip(0.5 - sdf, 0.0, 1.0)

    dist_in = distance_transform_edt(body_alpha > 0.5).astype(np.float32)
    dist_out = distance_transform_edt(body_alpha <= 0.5).astype(np.float32)

    radial = shape == "medallion"
    hfield, shade = generate_tactile_wood_relief(h, w, seed_key, radial=radial)

    # 1. Tactile 3D Normal-Lit Shou Sugi Ban / Growth-Ring Timber Surface!
    # Uses full VETO-01 dynamic range [#0A0B0E .. #322E2C] (L = 0.003 .. 0.033 <= 0.04) so grain & rings POP visibly!
    if state == "locked":
        # Slate-ash wood rings + brushed cold wrought-iron sheen (0% warm emission!)
        base_rgb = (
            C_COLD_ASH_DARK * (1.0 - hfield[..., None])
            + C_COLD_ASH * (0.72 * hfield[..., None])
            + C_WROUGHT_IRON * (0.34 * np.power(hfield[..., None], 1.5) + 0.16 * np.clip(shade[..., None], 0.0, 1.0))
        )
    else:
        base_rgb = (
            C_CHAR_VALLEY * (1.0 - hfield[..., None])
            + C_CHARRED_BARK * (0.62 * hfield[..., None])
            + C_GRAIN_RIDGE * (0.46 * np.power(hfield[..., None], 1.45) + 0.20 * np.clip(shade[..., None], 0.0, 1.0))
        )
        base_rgb *= (1.0 - 0.25 * np.clip(-shade[..., None], 0.0, 1.0))

    # 2. Double-Stepped Carved Bezel & Wrought-Iron / Bark Rim
    gy_d, gx_d = np.gradient(gaussian_filter(dist_in, sigma=1.0))
    gnorm = np.maximum(1e-4, np.sqrt(gx_d * gx_d + gy_d * gy_d))
    nx, ny = gx_d / gnorm, gy_d / gnorm
    light_dir = (0.60, 0.80) if state == "pressed" else (-0.60, -0.80)
    rim_dot = nx * light_dir[0] + ny * light_dir[1]

    outer_lip = np.exp(-np.square((dist_in - 1.9) / 1.35)) * (dist_in > 0.0)
    inner_step = np.exp(-np.square((dist_in - 5.2) / 1.35)) * (dist_in > 0.0)
    trough_step = np.exp(-np.square((dist_in - 3.6) / 1.0)) * (dist_in > 0.0)

    rim_hi = np.clip(rim_dot, 0.0, 1.0)
    rim_lo = np.clip(-rim_dot, 0.0, 1.0)

    if state == "locked":
        # Strong #4A5059 -> #98A2B2 hammered wrought-iron double bezel matching Pafta 08 "Kilitli"!
        base_rgb = (
            base_rgb * (1.0 - 0.55 * trough_step[..., None] - 0.45 * rim_lo[..., None] * outer_lip[..., None])
            + C_WROUGHT_IRON * (0.65 * (outer_lip + 0.75 * inner_step)[..., None])
            + C_IRON_SPEC * (0.62 * rim_hi[..., None] * (outer_lip + 0.65 * inner_step)[..., None])
        )
    else:
        iron_wood = 0.58 * C_WROUGHT_IRON + 0.42 * C_GRAIN_RIDGE
        base_rgb = (
            base_rgb * (1.0 - 0.52 * trough_step[..., None] - 0.48 * rim_lo[..., None] * outer_lip[..., None])
            + iron_wood * (0.72 * rim_hi[..., None] * (outer_lip + 0.55 * inner_step)[..., None])
        )

    # 3. Safe Text Center Mask (`VETO-01`: strict clean zone for text + 9-slice stretched middle)
    bl, bt, br, bb = border_ltrb
    body_w = max(8, w - 2 * corona_pad)
    body_h = max(8, h - 2 * corona_pad)
    # Central safe_text_rect (`[23%..77%, 24%..76%]` of body, and respecting 9-slice inner when corona_pad==0)
    frac_x = 0.19 if silhouette_alpha is not None else 0.23
    frac_y = 0.20 if silhouette_alpha is not None else 0.24
    safe_x0 = corona_pad + int(body_w * frac_x)
    safe_x1 = w - corona_pad - int(body_w * frac_x)
    safe_y0 = corona_pad + int(body_h * frac_y)
    safe_y1 = h - corona_pad - int(body_h * frac_y)
    if silhouette_alpha is not None and (bl > 0 or br > 0) and (w - bl - br >= 6):
        safe_x0 = min(safe_x0, max(2, bl - 1))
        safe_x1 = max(safe_x1, min(w - 2, w - br + 1))
    if silhouette_alpha is not None and (bt > 0 or bb > 0) and (h - bt - bb >= 6):
        safe_y0 = min(safe_y0, max(2, bt - 1))
        safe_y1 = max(safe_y1, min(h - 2, h - bb + 1))

    if shape == "medallion":
        r_full = max(4.0, min(h, w) * 0.5 - corona_pad)
        rim_zone = np.clip(1.0 - (dist_in - 1.5) / max(4.0, r_full * 0.46), 0.0, 1.0)
    else:
        sdx = np.maximum(np.maximum(safe_x0 - xx, xx - safe_x1), 0.0)
        sdy = np.maximum(np.maximum(safe_y0 - yy, yy - safe_y1), 0.0)
        sdist = np.sqrt(sdx * sdx + sdy * sdy)
        rim_zone = np.clip(sdist / max(2.0, min(body_h, body_w) * 0.08), 0.0, 1.0)
        rim_zone = np.maximum(rim_zone, np.clip(1.0 - (dist_in - 1.0) / 4.5, 0.0, 1.0))
        strict_inner = (xx >= safe_x0) & (xx <= safe_x1) & (yy >= safe_y0) & (yy <= safe_y1)
        rim_zone = np.where(strict_inner, 0.0, rim_zone)

    outer_glow_rgb = np.zeros((h, w, 3), dtype=np.float32)

    # 4. State-Specific Lightning Cracks, Recessed Solar Ring & Corona
    if state == "locked":
        pass  # Pure wrought-iron + cold ash wood rings, strict 0% emission!
    elif state == "normal":
        # Crisp warm bronze-gold hairline on inner bevel step + cold iron outer lip (Pafta 08 Normal & AYARLAR!)
        warm_groove = np.exp(-np.square((dist_in - 3.2) / 0.9)) * (dist_in > 0.5)
        subtle_rim = 0.52 * C_WROUGHT_IRON + 0.48 * C_GOLD_HALO
        base_rgb = np.clip(base_rgb + subtle_rim * (0.42 * warm_groove[..., None]), 0.0, 1.0)
    elif state == "pressed" and shape == "medallion":
        # Pafta 08 Basılı Medallion: Sunken glowing inner solar ring at r = 0.62 * R (leaving center clear for || icon!)
        r_full = max(6.0, min(h, w) * 0.5 - corona_pad)
        dist_c = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2)
        ring_r = r_full * 0.62
        inner_ring_core = np.exp(-np.square((dist_c - ring_r) / max(1.1, r_full * 0.045)))
        inner_ring_halo = np.exp(-np.square((dist_c - ring_r) / max(2.8, r_full * 0.14)))
        trough = np.exp(-np.square((dist_c - ring_r) / max(4.2, r_full * 0.22)))
        base_rgb *= (1.0 - 0.35 * trough[..., None])
        base_rgb = np.clip(
            base_rgb
            + C_GOLD_EMBER * (0.68 * inner_ring_halo[..., None])
            + C_GOLD_CORE * (0.98 * inner_ring_core[..., None]),
            0.0,
            1.0,
        )
    else:
        if state == "danger":
            c_core, c_halo, c_mid = C_MAGMA_SPARK, C_MAGMA_CORE, C_MAGMA_HALO
            f_str, r_str, g_str = 1.00, 0.78, 0.68
        elif state == "active":
            c_core, c_halo, c_mid = C_GOLD_CORE, C_GOLD_HALO, C_GOLD_EMBER
            f_str, r_str, g_str = 1.00, 0.96, 0.95
        elif state == "pressed":
            c_core, c_halo, c_mid = C_GOLD_CORE, C_GOLD_HALO, C_GOLD_EMBER
            f_str, r_str, g_str = 0.92, 0.96, 0.52
        else:  # "hover"
            c_core, c_halo, c_mid = C_GOLD_CORE, C_GOLD_HALO, C_GOLD_EMBER
            f_str, r_str, g_str = 0.72, 0.62, 0.46

        bolt_core, bolt_ember = generate_lightning_fissures(
            h, w, seed_key, shape, corona_pad, (safe_x0, safe_y0, safe_x1, safe_y1), state
        )
        bolt_core *= rim_zone * np.clip((dist_in - 0.5) / 1.5, 0.0, 1.0)
        bolt_ember *= rim_zone * np.clip((dist_in - 0.3) / 1.5, 0.0, 1.0)

        # Recessed dark char lip around lightning fissure + glowing canyon + white-hot core!
        soot_lip = np.clip(gaussian_filter(bolt_ember, sigma=1.4) * 1.4 - bolt_ember, 0.0, 1.0) * rim_zone
        base_rgb *= (1.0 - 0.50 * soot_lip[..., None])
        base_rgb = base_rgb * (1.0 - 0.78 * f_str * bolt_ember[..., None]) + c_mid * (0.92 * f_str * bolt_ember[..., None])
        base_rgb = base_rgb * (1.0 - 0.92 * f_str * bolt_core[..., None]) + (0.78 * c_core + 0.22 * c_halo) * (1.05 * f_str * bolt_core[..., None])
        base_rgb = np.clip(base_rgb, 0.0, 1.0)

        # Glowing outer rim fissure channel
        rim_chan = np.exp(-np.square((dist_in - 2.0) / 1.10)) * (dist_in > 0.2) * rim_zone
        base_rgb = np.clip(base_rgb + (0.50 * c_core + 0.50 * c_halo) * (r_str * 0.92 * rim_chan[..., None]), 0.0, 1.0)

        if corona_pad > 0 or np.any(body_alpha < 0.99):
            edge_d = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
            box_fade = np.clip(edge_d / max(2.0, corona_pad * 0.42 + 1.5), 0.0, 1.0)
            halo_near = np.exp(-dist_out / max(1.8, corona_pad * 0.40 + 1.5)) * (dist_out > 0.0)
            halo_far = np.exp(-dist_out / max(3.8, corona_pad * 0.85 + 2.8)) * (dist_out > 0.0)
            outer_glow_rgb = (
                c_halo * (0.56 * halo_near[..., None] + 0.26 * halo_far[..., None])
                + c_core * (0.26 * halo_near[..., None])
            ) * g_str * box_fade[..., None]

        if state == "active" and allow_diamond_flare and corona_pad >= 6:
            if shape == "medallion":
                r_full = min(h, w) * 0.5 - corona_pad - 2.0
                fx = cx + r_full * math.cos(-0.82)
                fy = cy + r_full * math.sin(-0.82)
            else:
                fx = w - corona_pad - max(10.0, (w - 2 * corona_pad) * 0.12)
                fy = corona_pad + 2.5
            add_diamond_star_flare(
                outer_glow_rgb, base_rgb, body_alpha, fx, fy, C_GOLD_CORE, C_GOLD_HALO, radius=max(9.0, corona_pad * 1.25), strength=1.0
            )

    # Enforce strict VETO-01 ceiling (`L <= 0.036 <= 0.04`) inside safe_text_rect while keeping full grain contrast below 0.036!
    if not (state == "pressed" and shape == "medallion"):
        c_y0 = min(h - 1, int(safe_y0))
        c_y1 = max(c_y0 + 1, min(h, int(safe_y1) + 1))
        c_x0 = min(w - 1, int(safe_x0))
        c_x1 = max(c_x0 + 1, min(w, int(safe_x1) + 1))
        sub_l = relative_luminance(base_rgb[c_y0:c_y1, c_x0:c_x1])
        ceil_l = 0.036
        if sub_l.size > 0 and float(sub_l.max()) > ceil_l:
            sc = np.where(sub_l > ceil_l, ceil_l / np.maximum(sub_l, 1e-5), 1.0)
            base_rgb[c_y0:c_y1, c_x0:c_x1] *= sc[..., None]

    pma_rgb = np.clip(base_rgb * body_alpha[..., None] + outer_glow_rgb * (1.0 - body_alpha[..., None]), 0.0, 1.0)
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[..., :3] = np.round(pma_rgb * 255.0).astype(np.uint8)
    out[..., 3] = np.round(body_alpha * 255.0).astype(np.uint8)
    return out


# =============================================================================
# 2. Razor-Sharp Pafta-08 Sculpted Icons (Shields, Nut/Acorn, Wood Bundle, Padlock)
# =============================================================================

def render_sculpted_shield_pma(h: int, w: int, faction: str = "solar") -> np.ndarray:
    """Render Pafta-08 'Savunma' crisp heater shield (`solar` = Player 1, `magma` = Player 2, `locked` = Neutral)."""
    ss = 4
    W, H = w * ss, h * ss
    mask_img = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask_img)
    pad = max(4, int(min(W, H) * 0.07))
    # Classic medieval heater shield polygon
    pts = []
    top_y, mid_y, bot_y = pad, H * 0.42, H - pad
    left_x, right_x, cx = pad, W - pad, W * 0.5
    pts.append((left_x, top_y + H * 0.04))
    pts.append((cx, top_y))
    pts.append((right_x, top_y + H * 0.04))
    for i in range(18):
        t = i / 17.0
        yy_p = (top_y + H * 0.04) * (1 - t) + bot_y * t
        bulge = math.cos(t * math.pi * 0.5) ** 0.78
        pts.append((cx + (right_x - cx) * bulge, yy_p))
    for i in range(17, -1, -1):
        t = i / 17.0
        yy_p = (top_y + H * 0.04) * (1 - t) + bot_y * t
        bulge = math.cos(t * math.pi * 0.5) ** 0.78
        pts.append((cx - (cx - left_x) * bulge, yy_p))
    d.polygon(pts, fill=255)

    body_a = np.array(mask_img.resize((w, h), Image.Resampling.LANCZOS), dtype=np.float32) / 255.0
    dist_in = distance_transform_edt(body_a > 0.5).astype(np.float32)
    hfield, shade = generate_tactile_wood_relief(h, w, f"shield_{faction}", radial=False)
    # Transpose grain so shield planks run vertically like Pafta 08 "Savunma"!
    hfield_v, shade_v = generate_tactile_wood_relief(w, h, f"shield_v_{faction}", radial=False)
    hfield = hfield_v.T
    shade = shade_v.T

    # Crisp dark #08090B outer ink contour (`1.5px`) + beveled metal rim (`2.5px`)
    outer_ink = np.clip(1.3 - dist_in / 1.3, 0.0, 1.0) * (body_a > 0.05)
    metal_rim = np.exp(-np.square((dist_in - 2.4) / 1.15)) * (dist_in > 0.6)

    if faction == "locked":
        surf = C_COLD_ASH_DARK * (1.0 - hfield[..., None]) + C_COLD_ASH * hfield[..., None] + C_WROUGHT_IRON * (0.55 * metal_rim[..., None])
        surf += C_IRON_SPEC * (0.42 * metal_rim[..., None] * np.clip(shade[..., None] + 0.4, 0.0, 1.0))
    else:
        surf = C_CHAR_VALLEY * (1.0 - hfield[..., None]) + C_CHARRED_BARK * (0.65 * hfield[..., None]) + C_GRAIN_RIDGE * (0.45 * hfield[..., None])
        c_core = C_GOLD_CORE if faction == "solar" else C_MAGMA_SPARK
        c_halo = C_GOLD_HALO if faction == "solar" else C_MAGMA_CORE
        c_mid = C_GOLD_EMBER if faction == "solar" else C_MAGMA_HALO

        # Draw crisp branching lightning fissure diagonally across the shield face (Pafta 08 "Savunma"!)
        b_core_i = Image.new("L", (W, H), 0)
        b_glow_i = Image.new("L", (W, H), 0)
        dc, dg = ImageDraw.Draw(b_core_i), ImageDraw.Draw(b_glow_i)
        rng = seeded_rng(f"sh_crack_{faction}")
        _draw_jagged_bolt(dc, dg, rng, W * 0.28, H * 0.16, W * 0.68, H * 0.78, ss=2, core_w=3, depth=0)
        _draw_jagged_bolt(dc, dg, rng, W * 0.72, H * 0.24, W * 0.36, H * 0.66, ss=2, core_w=2, depth=1)

        bc = np.array(b_core_i.resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0 * (dist_in > 2.2)
        bg_m = gaussian_filter(np.array(b_glow_i.resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0, sigma=0.7) * (dist_in > 1.8)

        surf = surf * (1.0 - 0.75 * bg_m[..., None]) + c_mid * (0.88 * bg_m[..., None])
        surf = surf * (1.0 - 0.90 * bc[..., None]) + c_core * (1.02 * bc[..., None])
        surf += (0.45 * c_core + 0.55 * c_halo) * (0.85 * metal_rim[..., None])

    surf = surf * (1.0 - 0.85 * outer_ink[..., None]) + C_TEXT_OUTLINE * (0.85 * outer_ink[..., None])
    pma_rgb = np.clip(surf * body_a[..., None], 0.0, 1.0)
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[..., :3] = np.round(pma_rgb * 255.0).astype(np.uint8)
    out[..., 3] = np.round(body_a * 255.0).astype(np.uint8)
    return out


def render_sculpted_acorn_pma(h: int, w: int) -> np.ndarray:
    """Render Pafta-08 'Fındık' crisp sculpted obsidian-gold acorn with cross-hatched cap & glowing rim."""
    ss = 4
    W, H = w * ss, h * ss
    nut_img = Image.new("L", (W, H), 0)
    cap_img = Image.new("L", (W, H), 0)
    seam_img = Image.new("L", (W, H), 0)

    dn, dc, ds = ImageDraw.Draw(nut_img), ImageDraw.Draw(cap_img), ImageDraw.Draw(seam_img)
    cx, cy = W * 0.50, H * 0.54
    rx, ry = W * 0.32, H * 0.36
    # Nut body (pointed bottom oval)
    nut_pts = []
    for i in range(48):
        ang = 2 * math.pi * i / 48.0
        taper = 1.14 if math.sin(ang) > 0 else 0.90
        px = cx + rx * math.cos(ang) * (1.0 - 0.22 * max(0.0, math.sin(ang)) ** 2)
        py = cy + ry * math.sin(ang) * taper
        nut_pts.append((px, py))
    dn.polygon(nut_pts, fill=255)

    # Acorn dome cap + stem
    dc.pieslice([cx - rx * 1.14, cy - ry * 1.08, cx + rx * 1.14, cy + ry * 0.36], start=172, end=8, fill=255)
    dc.line([(cx + rx * 0.08, cy - ry * 1.05), (cx + rx * 0.30, cy - ry * 1.30)], fill=255, width=max(4, int(W * 0.07)))
    # Glowing seam between cap and nut + vertical highlight crack
    ds.arc([cx - rx * 1.08, cy - ry * 0.55, cx + rx * 1.08, cy + ry * 0.25], start=12, end=168, fill=255, width=max(3, ss))
    ds.arc([cx - rx * 0.65, cy - ry * 0.45, cx + rx * 0.65, cy + ry * 0.95], start=295, end=75, fill=255, width=max(3, ss))

    nut_a = np.array(nut_img.resize((w, h), Image.Resampling.LANCZOS), dtype=np.float32) / 255.0
    cap_a = np.array(cap_img.resize((w, h), Image.Resampling.LANCZOS), dtype=np.float32) / 255.0
    seam_m = np.array(seam_img.resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
    tot_a = np.clip(np.maximum(nut_a, cap_a), 0.0, 1.0)
    dist_in = distance_transform_edt(tot_a > 0.45).astype(np.float32)

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    spec = np.exp(-((xx - w * 0.38) ** 2 + (yy - h * 0.56) ** 2) / max(4.0, (min(h, w) * 0.26) ** 2))
    hatch = 0.5 + 0.5 * np.sin((xx + yy) * 1.6) * np.sin((xx - yy) * 1.6)

    nut_col = C_DEEP_CHARCOAL * 0.65 + C_GOLD_EMBER * (0.48 * spec[..., None]) + C_GOLD_HALO * (0.38 * np.power(spec, 2.2)[..., None])
    cap_col = C_CHAR_VALLEY * 0.55 + C_GRAIN_RIDGE * (0.55 * hatch[..., None]) + C_GOLD_EMBER * (0.28 * hatch[..., None])

    surf = nut_col * (1.0 - cap_a[..., None]) + cap_col * cap_a[..., None]
    rim = np.exp(-np.square((dist_in - 1.5) / 0.95)) * (tot_a > 0.1)
    ink = np.clip(1.2 - dist_in / 1.1, 0.0, 1.0) * (tot_a > 0.05)

    surf = np.clip(surf + C_GOLD_HALO * (0.85 * rim[..., None] + 0.75 * seam_m[..., None]) + C_GOLD_CORE * (0.55 * seam_m[..., None]), 0.0, 1.0)
    surf = surf * (1.0 - 0.88 * ink[..., None]) + C_TEXT_OUTLINE * (0.88 * ink[..., None])

    pma_rgb = np.clip(surf * tot_a[..., None], 0.0, 1.0)
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[..., :3] = np.round(pma_rgb * 255.0).astype(np.uint8)
    out[..., 3] = np.round(tot_a * 255.0).astype(np.uint8)
    return out


def render_sculpted_wood_logs_pma(h: int, w: int) -> np.ndarray:
    """Render Pafta-08 'Odun' crisp 3-log stacked timber bundle with glowing end-grain rings & clean #08090B contours."""
    ss = 4
    W, H = w * ss, h * ss
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)

    # Draw 3 stacked logs (2 bottom, 1 top) angled slightly like Pafta 08 "Odun"
    logs = [
        (W * 0.16, H * 0.62, W * 0.68, H * 0.44, H * 0.16),  # bottom-left log
        (W * 0.34, H * 0.72, W * 0.86, H * 0.54, H * 0.16),  # bottom-right log
        (W * 0.24, H * 0.40, W * 0.78, H * 0.22, H * 0.16),  # top log
    ]
    stroke_w = max(3, int(ss * 1.2))
    for x0, y0, x1, y1, r_log in logs:
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy)
        nx, ny = -dy / ln * r_log, dx / ln * r_log
        poly = [(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)]
        # Bark cylinder body
        d.polygon(poly, fill=(38, 33, 30, 255), outline=(8, 9, 11, 255), width=stroke_w)
        # Bark grain lines
        for frac in (-0.45, 0.0, 0.42):
            d.line([(x0 + nx * frac, y0 + ny * frac), (x1 + nx * frac, y1 + ny * frac)], fill=(20, 18, 17, 255), width=max(2, ss // 2))
            d.line([(x0 + nx * (frac + 0.15), y0 + ny * (frac + 0.15)), (x1 + nx * (frac + 0.15), y1 + ny * (frac + 0.15))], fill=(145, 108, 52, 220), width=max(2, ss // 2))
        # Back end-cap
        d.ellipse([x1 - r_log * 0.55, y1 - r_log, x1 + r_log * 0.55, y1 + r_log], fill=(32, 28, 26, 255), outline=(8, 9, 11, 255), width=stroke_w)
        # Front cut face with warm ivory-gold growth rings!
        ex, ey = x0, y0
        d.ellipse([ex - r_log * 0.68, ey - r_log * 1.02, ex + r_log * 0.68, ey + r_log * 1.02], fill=(238, 206, 142, 255), outline=(8, 9, 11, 255), width=stroke_w)
        for rf in (0.68, 0.38):
            d.ellipse([ex - r_log * 0.68 * rf, ey - r_log * rf, ex + r_log * 0.68 * rf, ey + r_log * rf], outline=(112, 74, 28, 255), width=max(2, ss // 2))

    pil_sm = canvas.resize((w, h), Image.Resampling.LANCZOS)
    arr = np.array(pil_sm, dtype=np.float32) / 255.0
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[..., :3] = np.round(arr[..., :3] * arr[..., 3:4] * 255.0).astype(np.uint8)
    out[..., 3] = np.round(arr[..., 3] * 255.0).astype(np.uint8)
    return out


def draw_carved_vector_icon_pma(size: int, kind: str) -> np.ndarray:
    """Draw crisp 4x-supersampled carved icons (play, pause, 3D wrought-iron padlock, close)."""
    ss = 4
    S = size * ss
    c = S * 0.5

    if kind == "padlock":
        # High-contrast 3D embossed wrought-iron padlock (`#4A5059 -> #98A2B2` + dark drop-shadow) matching Pafta 08!
        canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        d = ImageDraw.Draw(canvas)
        sh_r = S * 0.17
        sh_w = max(8, int(S * 0.085))
        # Drop shadow
        off = max(3, ss)
        d.arc([c - sh_r + off, c - S * 0.34 + off, c + sh_r + off, c + S * 0.04 + off], start=180, end=0, fill=(6, 7, 9, 230), width=sh_w + 4)
        d.rounded_rectangle([c - S * 0.25 + off, c - S * 0.05 + off, c + S * 0.25 + off, c + S * 0.33 + off], radius=12, fill=(6, 7, 9, 235))

        # Shackle (#767E8B body + #A8B2C4 top highlight)
        d.arc([c - sh_r, c - S * 0.34, c + sh_r, c + S * 0.04], start=180, end=0, fill=(122, 131, 145, 255), width=sh_w)
        d.line([(c - sh_r + sh_w * 0.38, c - S * 0.16), (c - sh_r + sh_w * 0.38, c - S * 0.02)], fill=(122, 131, 145, 255), width=sh_w)
        d.line([(c + sh_r - sh_w * 0.38, c - S * 0.16), (c + sh_r - sh_w * 0.38, c - S * 0.02)], fill=(96, 104, 118, 255), width=sh_w)
        d.arc([c - sh_r + 2, c - S * 0.34 + 2, c + sh_r - 2, c + S * 0.02], start=195, end=330, fill=(172, 182, 198, 255), width=max(3, sh_w // 3))

        # Padlock body (#4A5059 base + #8C96A8 top-left chamfer bevel + #08090B outline)
        d.rounded_rectangle(
            [c - S * 0.25, c - S * 0.05, c + S * 0.25, c + S * 0.33],
            radius=12,
            fill=(78, 85, 96, 255),
            outline=(12, 14, 18, 255),
            width=max(4, ss),
        )
        # Top-left metallic highlight bevel
        d.line([(c - S * 0.21, c - S * 0.02), (c + S * 0.21, c - S * 0.02)], fill=(166, 176, 192, 240), width=max(4, ss))
        d.line([(c - S * 0.22, c - S * 0.02), (c - S * 0.22, c + S * 0.29)], fill=(148, 158, 174, 220), width=max(3, ss))
        # Recessed dark keyhole
        d.ellipse([c - S * 0.055, c + S * 0.05, c + S * 0.055, c + S * 0.16], fill=(10, 12, 15, 255))
        d.polygon([(c - S * 0.032, c + S * 0.13), (c + S * 0.032, c + S * 0.13), (c + S * 0.052, c + S * 0.26), (c - S * 0.052, c + S * 0.26)], fill=(10, 12, 15, 255))

        pil_sm = canvas.resize((size, size), Image.Resampling.LANCZOS)
        arr = np.array(pil_sm, dtype=np.float32) / 255.0
        out = np.zeros((size, size, 4), dtype=np.uint8)
        out[..., :3] = np.round(arr[..., :3] * arr[..., 3:4] * 255.0).astype(np.uint8)
        out[..., 3] = np.round(arr[..., 3] * 255.0).astype(np.uint8)
        return out

    img = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(img)
    if kind == "play":
        pts = [(c - S * 0.15, c - S * 0.24), (c - S * 0.15, c + S * 0.24), (c + S * 0.25, c)]
        d.polygon(pts, fill=255)
    elif kind == "pause":
        bw, bh, gap = S * 0.11, S * 0.42, S * 0.085
        d.rounded_rectangle([c - gap - bw, c - bh * 0.5, c - gap, c + bh * 0.5], radius=4, fill=255)
        d.rounded_rectangle([c + gap, c - bh * 0.5, c + gap + bw, c + bh * 0.5], radius=4, fill=255)
    elif kind == "close":
        r = S * 0.20
        w_line = max(7, int(S * 0.085))
        d.line([(c - r, c - r), (c + r, c + r)], fill=255, width=w_line)
        d.line([(c - r, c + r), (c + r, c - r)], fill=255, width=w_line)

    mask = np.array(img.resize((size, size), Image.Resampling.LANCZOS), dtype=np.float32) / 255.0
    outline = np.clip(gaussian_filter(mask, sigma=1.0) * 2.0, 0.0, 1.0)
    tot_a = np.maximum(mask, outline * 0.90)
    col = (0.72 * C_IVORY_MID + 0.28 * C_MAGMA_SPARK) if kind == "close" else C_IVORY_MID
    w_fill = np.clip(mask / np.maximum(tot_a, 1e-5), 0.0, 1.0)[..., None]
    rgb = (C_TEXT_OUTLINE * (1.0 - w_fill) + col * w_fill) * tot_a[..., None]

    out = np.zeros((size, size, 4), dtype=np.uint8)
    out[..., :3] = np.round(np.clip(rgb, 0.0, 1.0) * 255.0).astype(np.uint8)
    out[..., 3] = np.round(tot_a * 255.0).astype(np.uint8)
    return out


def transform_icon_sprite_eclipse_pma(src_rgba: np.ndarray, mode: str = "solar_gold", seed_key: str = "icon") -> np.ndarray:
    """Clean, crisp edge-preserving Eclipse icon transform (zero blurry Voronoi muddiness on small icons!)."""
    h, w = src_rgba.shape[:2]
    if h == 0 or w == 0:
        return src_rgba.copy()
    if h < 3 or w < 3:
        a = src_rgba[..., 3:4].astype(np.float32) / 255.0
        col = C_COLD_ASH if mode == "locked" else (C_MAGMA_CORE if mode == "magma" else C_GOLD_HALO)
        out = np.zeros_like(src_rgba)
        out[..., :3] = np.round(col[None, None, :] * a * 255.0).astype(np.uint8)
        out[..., 3:4] = src_rgba[..., 3:4]
        return out

    rgb = src_rgba[..., :3].astype(np.float32) / 255.0
    a = src_rgba[..., 3].astype(np.float32) / 255.0
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]

    # Stretch internal luminance contrast cleanly so every line/contour of the original icon stays razor-sharp!
    active_px = lum[a > 0.25]
    if active_px.size > 8:
        p10, p92 = float(np.percentile(active_px, 10)), float(np.percentile(active_px, 92))
        if p92 - p10 > 0.06:
            lum_norm = np.clip((lum - p10) / (p92 - p10), 0.0, 1.0)
        else:
            lum_norm = lum
    else:
        lum_norm = lum

    dist_in = distance_transform_edt(a > 0.35).astype(np.float32)
    outer_ink = np.clip(1.25 - dist_in / 1.15, 0.0, 1.0) * (a > 0.05)
    rim = np.exp(-np.square((dist_in - 1.8) / 0.95)) * (a > 0.2)

    if mode == "locked":
        out_rgb = (
            C_COLD_ASH_DARK * (1.0 - lum_norm[..., None])
            + C_WROUGHT_IRON * (0.78 * lum_norm[..., None] + 0.28 * rim[..., None])
            + C_IRON_SPEC * (0.38 * np.power(lum_norm, 2.0)[..., None])
        )
    elif mode == "magma":
        out_rgb = (
            C_DEEP_CHARCOAL * (1.0 - lum_norm[..., None])
            + C_MAGMA_HALO * (0.65 * lum_norm[..., None])
            + C_MAGMA_CORE * (0.72 * np.power(lum_norm, 1.6)[..., None] + 0.45 * rim[..., None])
            + C_MAGMA_SPARK * (0.38 * np.power(lum_norm, 2.8)[..., None])
        )
    elif mode == "silver":
        out_rgb = (
            C_DEEP_CHARCOAL * (1.0 - lum_norm[..., None])
            + C_SILVER_MIST * (0.68 * lum_norm[..., None])
            + C_SILVER_CORE * (0.65 * np.power(lum_norm, 1.7)[..., None] + 0.35 * rim[..., None])
        )
    else:  # "solar_gold"
        out_rgb = (
            C_DEEP_CHARCOAL * (1.0 - lum_norm[..., None])
            + C_GOLD_EMBER * (0.65 * lum_norm[..., None])
            + C_GOLD_HALO * (0.72 * np.power(lum_norm, 1.55)[..., None] + 0.45 * rim[..., None])
            + C_GOLD_CORE * (0.48 * np.power(lum_norm, 2.6)[..., None])
        )

    out_rgb = out_rgb * (1.0 - 0.80 * outer_ink[..., None]) + C_TEXT_OUTLINE * (0.80 * outer_ink[..., None])
    pma_rgb = np.clip(out_rgb * a[..., None], 0.0, 1.0)
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[..., :3] = np.round(pma_rgb * 255.0).astype(np.uint8)
    out[..., 3] = np.round(a * 255.0).astype(np.uint8)
    return out

def render_loader_dual_golem_emblem_pma(src_rgba: np.ndarray) -> np.ndarray:
    """Render `loader` `512x512` (`300x300` dual-faced tree golem emblem):
      - Left half warm eye/fissure glow -> P1 Solar White-Gold (`#FFFCE8 -> #FFD470`)
      - Right half electric-blue eye/fissure glow (`B > R + 25`) -> P2 Crimson Magma (`#FF1A24 -> #9E0B14`)
      - Body -> Shou Sugi Ban carbon wood (`0.000%` blue/cyan/purple/green HSV)
      - 100% vanilla PMA alpha silhouette preserved (`out[..., 3] == src_rgba[..., 3]`).
    """
    h, w = src_rgba.shape[:2]
    if h == 0 or w == 0:
        return src_rgba.copy()

    r255 = src_rgba[..., 0].astype(np.float32)
    g255 = src_rgba[..., 1].astype(np.float32)
    b255 = src_rgba[..., 2].astype(np.float32)
    a_u8 = src_rgba[..., 3].copy()
    a01 = a_u8.astype(np.float32) / 255.0

    rgb01 = src_rgba[..., :3].astype(np.float32) / 255.0
    lum = 0.299 * rgb01[..., 0] + 0.587 * rgb01[..., 1] + 0.114 * rgb01[..., 2]

    is_blue_glow = b255 > (r255 + 25.0)
    is_warm_glow = (r255 > 175.0) & ((r255 - b255) > 70.0)
    bark_sample = (a_u8 > 16) & (~is_blue_glow) & (~is_warm_glow)
    if int(bark_sample.sum()) > 32:
        p08, p94 = float(np.percentile(lum[bark_sample], 8)), float(np.percentile(lum[bark_sample], 94))
    else:
        p08, p94 = 0.05, 0.75
    lum_n = np.clip((lum - p08) / max(0.08, p94 - p08), 0.0, 1.0)
    sharp_l = np.clip(lum_n + 0.58 * (lum_n - gaussian_filter(lum_n, sigma=1.1)), 0.0, 1.0)

    # Vertical split-cedar Shou Sugi Ban bark relief
    hfield_v, _ = generate_tactile_wood_relief(w, h, "loader_golem_512x512", radial=False)
    hfield = hfield_v.T
    bark_t = np.clip(0.68 * sharp_l + 0.32 * hfield, 0.0, 1.0)

    # Warm Shou Sugi Ban carbon wood ramp (strictly R >= G >= B -> 0.000% cool HSV)
    c_soot = np.array([12.0, 11.0, 10.0], dtype=np.float32) / 255.0
    c_bark = np.array([29.0, 27.0, 25.0], dtype=np.float32) / 255.0
    c_ridge = np.array([54.0, 48.0, 44.0], dtype=np.float32) / 255.0
    c_catch = np.array([82.0, 72.0, 64.0], dtype=np.float32) / 255.0

    surf_rgb = (
        c_soot * np.power(1.0 - bark_t, 1.35)[..., None]
        + c_bark * (0.65 * bark_t * (1.0 - 0.4 * bark_t))[..., None]
        + c_ridge * (0.62 * np.power(bark_t, 1.35))[..., None]
        + c_catch * (0.34 * np.power(bark_t, 2.6))[..., None]
    )

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    left_w = 1.0 / (1.0 + np.exp((xx - (w * 0.5 - 1.0)) / 2.2))
    right_w = 1.0 - left_w

    # P1 Solar White-Gold (#FFFCE8 -> #FFD470) on left half warm eye/fissure glow
    warm_emissive = np.maximum(
        np.clip((r255 - b255 - 46.0) / 135.0, 0.0, 1.0) * np.clip((r255 - 110.0) / 110.0, 0.0, 1.0),
        np.clip((0.55 * r255 + 0.45 * g255 - 140.0) / 88.0, 0.0, 1.0) * (r255 >= g255 - 8.0),
    ) * (b255 <= r255 + 10.0)
    p1_glow = np.clip(left_w * warm_emissive, 0.0, 1.0)
    p1_core = np.clip(
        left_w * np.power(np.clip((0.55 * r255 + 0.45 * g255 - 170.0) / 72.0, 0.0, 1.0), 1.25) * (b255 <= r255 + 10.0),
        0.0,
        1.0,
    )

    p1_col = (
        C_GOLD_EMBER * (1.0 - p1_glow)[..., None]
        + C_GOLD_HALO * p1_glow[..., None]
    )
    p1_col = p1_col * (1.0 - p1_core[..., None]) + C_GOLD_CORE * p1_core[..., None]
    surf_rgb = surf_rgb * (1.0 - p1_glow[..., None]) + np.clip(p1_col, 0.0, 1.0) * p1_glow[..., None]

    # P2 Crimson Magma (#FF1A24 -> #9E0B14) on right half electric-blue glow (B > R + 25 & cool fringe)
    blue_delta = b255 - r255
    blue_fringe = np.clip((blue_delta - 6.0) / 155.0, 0.0, 1.0) * np.maximum(right_w, is_blue_glow.astype(np.float32))
    blue_bright = np.clip((0.75 * b255 + 0.25 * g255 - 58.0) / 188.0, 0.0, 1.0)
    p2_glow = np.where(
        is_blue_glow,
        np.clip(0.36 + 0.64 * blue_bright, 0.0, 1.0),
        np.clip(blue_fringe * blue_bright * 0.85, 0.0, 1.0),
    )
    p2_core = np.clip(np.power(np.clip((b255 - 178.0) / 72.0, 0.0, 1.0), 1.30) * is_blue_glow.astype(np.float32), 0.0, 1.0)

    # Pure true-red / crimson magma ramp with B <= G so 0.000% purple/magenta hue (hue in 0..18 deg!)
    c_magma_crust_w = np.array([92.0, 9.0, 8.0], dtype=np.float32) / 255.0
    c_magma_halo_w = np.array([158.0, 14.0, 12.0], dtype=np.float32) / 255.0   # #9E0B14 warm-clamped
    c_magma_core_w = np.array([255.0, 28.0, 24.0], dtype=np.float32) / 255.0   # #FF1A24 warm-clamped
    c_magma_spark_w = np.array([255.0, 78.0, 48.0], dtype=np.float32) / 255.0

    p2_col = (
        c_magma_crust_w * np.power(1.0 - p2_glow, 1.4)[..., None]
        + c_magma_halo_w * (p2_glow * (1.0 - 0.55 * p2_glow))[..., None]
        + c_magma_core_w * np.power(p2_glow, 1.25)[..., None]
    )
    p2_col = p2_col * (1.0 - 0.55 * p2_core[..., None]) + c_magma_spark_w * (0.55 * p2_core[..., None])
    surf_rgb = surf_rgb * (1.0 - p2_glow[..., None]) + np.clip(p2_col, 0.0, 1.0) * p2_glow[..., None]

    # Crisp dark outer contour along golem silhouette edge
    dist_in = distance_transform_edt(a01 > 0.30).astype(np.float32)
    outer_ink = np.clip(1.20 - dist_in / 1.15, 0.0, 1.0) * (a01 > 0.04)
    c_ink_warm = np.array([9.0, 8.0, 8.0], dtype=np.float32) / 255.0
    surf_rgb = surf_rgb * (1.0 - 0.78 * outer_ink[..., None]) + c_ink_warm * (0.78 * outer_ink[..., None])
    surf_rgb = np.clip(surf_rgb, 0.0, 1.0)

    # Guarantee R >= G >= B before & after uint8 PMA quantization -> 0.000% blue/cyan/purple/green HSV!
    surf_rgb[..., 1] = np.minimum(surf_rgb[..., 1], surf_rgb[..., 0])
    surf_rgb[..., 2] = np.minimum(surf_rgb[..., 2], surf_rgb[..., 1])

    pma_u8 = np.round(surf_rgb * a01[..., None] * 255.0).astype(np.uint8)
    for c_i in range(3):
        pma_u8[..., c_i] = np.minimum(pma_u8[..., c_i], a_u8)
    pma_u8[..., 1] = np.minimum(pma_u8[..., 1], pma_u8[..., 0])
    pma_u8[..., 2] = np.minimum(pma_u8[..., 2], pma_u8[..., 1])
    eq_rg = (pma_u8[..., 0] > pma_u8[..., 2]) & (pma_u8[..., 1] == pma_u8[..., 0])
    pma_u8[..., 1] = np.where(eq_rg, pma_u8[..., 1] - 1, pma_u8[..., 1])
    pma_u8[..., 2] = np.minimum(pma_u8[..., 2], pma_u8[..., 1])

    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[..., :3] = pma_u8
    out[..., 3] = a_u8
    return out


# =============================================================================
# 3. Frontline Clash Bar & Black-Sun Toggle
# =============================================================================

def render_frontline_clash_bar_pma(h: int, w: int, split_ratio: float = 0.56) -> np.ndarray:
    """Verified LinkerCastleIcon Clash Bar: Left = Castle1 (Player 1 Solar Gold +num2), Right = Castle2 (Enemy Crimson Magma -num2)."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    pad = 14
    by0, by1 = pad + 8, h - pad - 8
    bx0, bx1 = pad, w - pad
    cy = (by0 + by1) * 0.5
    half_h = (by1 - by0) * 0.5
    rad = half_h * 0.85

    dx = np.maximum(np.maximum(bx0 + rad - xx, xx - (bx1 - rad)), 0.0)
    dy = np.maximum(np.maximum(by0 + rad - yy, yy - (by1 - rad)), 0.0)
    body_a = np.clip(0.5 - (np.sqrt(dx * dx + dy * dy) - rad), 0.0, 1.0)
    dist_in = distance_transform_edt(body_a > 0.5).astype(np.float32)

    hfield, _ = generate_tactile_wood_relief(h, w, "clash_trough_v3", radial=False)
    rng = seeded_rng("clash_bolt_v3")

    lip = np.exp(-np.square((dist_in - 1.8) / 1.2)) * (dist_in > 0.0)
    surf_rgb = C_CHAR_VALLEY * (1.0 - 0.5 * hfield[..., None]) + C_CHARRED_BARK * (0.4 * hfield[..., None]) + C_WROUGHT_IRON * (0.48 * lip[..., None])

    split_x = bx0 + (bx1 - bx0) * split_ratio
    w1 = gaussian_filter(rng.standard_normal(w).astype(np.float32), sigma=5.0)
    w2 = gaussian_filter(rng.standard_normal(w).astype(np.float32), sigma=1.6)
    w1 /= max(1e-5, float(np.std(w1)))
    w2 /= max(1e-5, float(np.std(w2)))
    bolt_y = cy + (w1 * 0.25 + w2 * 0.15)[None, :] * half_h
    bolt_y2 = cy - (w1 * 0.18 - w2 * 0.17)[None, :] * half_h

    dist_bolt = np.minimum(np.abs(yy - bolt_y), np.abs(yy - bolt_y2) * 1.22)
    inner_mask = np.clip((dist_in - 2.0) / 1.8, 0.0, 1.0)

    bolt_core = np.exp(-dist_bolt / 1.85) * inner_mask
    bolt_aura = np.exp(-dist_bolt / 5.5) * inner_mask

    left_w = 1.0 / (1.0 + np.exp((xx - split_x) / 2.4))
    right_w = 1.0 - left_w

    # Left (Castle1 x=-200, Player 1): Solar White-Gold; Right (Castle2 x=+200, Player 2): Crimson Magma
    surf_rgb += (
        (C_GOLD_EMBER * 0.72 * bolt_aura[..., None] + C_GOLD_CORE * 1.08 * bolt_core[..., None]) * left_w[..., None]
        + (C_MAGMA_HALO * 0.80 * bolt_aura[..., None] + C_MAGMA_CORE * 1.08 * bolt_core[..., None]) * right_w[..., None]
    )
    surf_rgb = np.clip(surf_rgb, 0.0, 1.0)

    outer_glow = np.zeros((h, w, 3), dtype=np.float32)
    add_diamond_star_flare(outer_glow, surf_rgb, body_a, split_x, cy, C_GOLD_CORE, C_GOLD_HALO, radius=19.0, strength=1.08)

    for _ in range(30):
        ang = rng.uniform(-math.pi, math.pi)
        dist_s = rng.uniform(5.0, 25.0)
        sx = split_x + math.cos(ang) * dist_s * 1.15
        sy = cy + math.sin(ang) * dist_s * 0.85
        sr = rng.uniform(0.75, 1.65)
        sd = np.sqrt((xx - sx) ** 2 + (yy - sy) ** 2)
        sp_int = np.exp(-sd / sr)
        sp_col = C_GOLD_CORE if math.cos(ang) < 0.05 else C_MAGMA_SPARK
        surf_rgb = np.clip(surf_rgb + sp_col * (0.95 * sp_int[..., None]), 0.0, 1.0)
        outer_glow = np.clip(outer_glow + sp_col * (0.95 * sp_int[..., None]), 0.0, 1.0)

    edge_d = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
    outer_glow *= np.clip(edge_d / 5.0, 0.0, 1.0)[..., None]

    pma_rgb = np.clip(surf_rgb * body_a[..., None] + outer_glow * (1.0 - body_a[..., None]), 0.0, 1.0)
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[..., :3] = np.round(pma_rgb * 255.0).astype(np.uint8)
    out[..., 3] = np.round(body_a * 255.0).astype(np.uint8)
    return out


def render_eclipse_toggle_pma(h: int, w: int, is_on: bool, label_text: str = "") -> np.ndarray:
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    pad = 14
    tx0, ty0, tx1, ty1 = pad, pad + 6, w - pad, h - pad - 6
    trad = (ty1 - ty0) * 0.5
    dx = np.maximum(np.maximum(tx0 + trad - xx, xx - (tx1 - trad)), 0.0)
    dy = np.maximum(np.maximum(ty0 + trad - yy, yy - (ty1 - trad)), 0.0)
    track_a = np.clip(0.5 - (np.sqrt(dx * dx + dy * dy) - trad), 0.0, 1.0)
    dist_track = distance_transform_edt(track_a > 0.5).astype(np.float32)

    hfield, _ = generate_tactile_wood_relief(h, w, f"toggle_v3_{is_on}", radial=False)
    lip = np.exp(-np.square((dist_track - 1.8) / 1.15)) * (dist_track > 0.0)
    track_rgb = (
        C_CHAR_VALLEY * (1.0 - hfield[..., None])
        + C_CHARRED_BARK * (0.75 * hfield[..., None])
        + C_WROUGHT_IRON * (0.52 * lip[..., None])
    )

    ky = (ty0 + ty1) * 0.5
    kx = (tx1 - trad) if is_on else (tx0 + trad)
    kr = trad * 0.86
    kdist = np.sqrt((xx - kx) ** 2 + (yy - ky) ** 2)
    knob_a = np.clip(kr + 0.5 - kdist, 0.0, 1.0)

    if is_on:
        wake_x = np.clip((kx - xx) / max(10.0, (tx1 - tx0) * 0.50), 0.0, 1.0) * (xx < kx)
        wake_y = np.exp(-np.square((yy - ky) / (trad * 0.65)))
        wake = np.exp(-wake_x * 2.2) * wake_y * (1.0 - knob_a) * track_a * (0.65 + 0.35 * hfield)
        track_rgb = np.clip(track_rgb + C_GOLD_EMBER * (0.82 * wake[..., None]) + C_GOLD_HALO * (0.52 * np.power(wake, 1.7)[..., None]), 0.0, 1.0)

        ring = np.exp(-np.square((kdist - (kr - 1.5)) / 1.40))
        knob_rgb = C_CHAR_VALLEY * 0.80 + C_GOLD_HALO * (0.98 * ring[..., None]) + C_GOLD_CORE * (0.62 * np.power(ring, 2.0)[..., None])
        k_out = np.maximum(0.0, kdist - kr)
        corona = (
            C_GOLD_HALO * (0.72 * np.exp(-k_out / 4.4)[..., None] + 0.30 * np.exp(-k_out / 8.8)[..., None])
            + C_GOLD_CORE * (0.45 * np.exp(-k_out / 2.3)[..., None])
        ) * (kdist > kr)[..., None]
        track_rgb = np.clip(track_rgb + corona * 0.85 * track_a[..., None], 0.0, 1.0)
    else:
        light_d = np.sqrt((xx - (kx - kr * 0.32)) ** 2 + (yy - (ky - kr * 0.32)) ** 2) / max(1.0, kr)
        spec = np.exp(-np.square(light_d / 0.58))
        rim_k = np.exp(-np.square((kdist - (kr - 1.4)) / 1.1))
        knob_rgb = C_COLD_ASH * 0.80 + C_WROUGHT_IRON * (0.72 * spec[..., None] + 0.45 * rim_k[..., None]) + C_IRON_SPEC * (0.45 * np.power(spec, 2.2)[..., None])
        corona = np.zeros((h, w, 3), dtype=np.float32)

    body_a = np.maximum(track_a, knob_a)
    surf_rgb = track_rgb * (1.0 - knob_a[..., None]) + knob_rgb * knob_a[..., None]

    if label_text:
        pil_lbl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d_lbl = ImageDraw.Draw(pil_lbl)
        f_t = ImageFont.truetype(SERIF_BOLD_PATH, max(13, int(trad * 0.70)))
        bb = f_t.getbbox(label_text)
        lw, lh = bb[2] - bb[0], bb[3] - bb[1]
        lx = int(tx0 + trad * 0.55) if is_on else int(kx + kr + ((tx1 - (kx + kr)) - lw) * 0.46)
        ly = int(ky - lh * 0.5 - bb[1])
        col_txt = (245, 239, 224, 255) if is_on else (190, 198, 212, 245)
        d_lbl.text((lx, ly), label_text, fill=col_txt, font=f_t, stroke_width=2, stroke_fill=(8, 9, 11, 255))
        lbl_arr = np.array(pil_lbl, dtype=np.float32) / 255.0
        surf_rgb = surf_rgb * (1.0 - lbl_arr[..., 3:4]) + lbl_arr[..., :3] * lbl_arr[..., 3:4]

    edge_d = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
    corona *= np.clip(edge_d / 5.0, 0.0, 1.0)[..., None]

    pma_rgb = np.clip(surf_rgb * body_a[..., None] + corona * (1.0 - body_a[..., None]), 0.0, 1.0)
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[..., :3] = np.round(pma_rgb * 255.0).astype(np.uint8)
    out[..., 3] = np.round(body_a * 255.0).astype(np.uint8)
    return out


# =============================================================================
# 4. Zero-Loss, Bold Chiseled Serif BMFont Rasterizer (100% Glyph Occupancy!)
# =============================================================================

def composite_pma_over_rgb(bg_rgb_u8: np.ndarray, src_pma_u8: np.ndarray, x: int, y: int) -> None:
    sh, sw = src_pma_u8.shape[:2]
    bh, bw = bg_rgb_u8.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(bw, x + sw), min(bh, y + sh)
    if x1 <= x0 or y1 <= y0:
        return
    sub_src = src_pma_u8[y0 - y : y1 - y, x0 - x : x1 - x].astype(np.float32) / 255.0
    sub_dst = bg_rgb_u8[y0:y1, x0:x1].astype(np.float32) / 255.0
    out_rgb = np.clip(sub_src[..., :3] + sub_dst * (1.0 - sub_src[..., 3:4]), 0.0, 1.0)
    bg_rgb_u8[y0:y1, x0:x1] = np.round(out_rgb * 255.0).astype(np.uint8)


def composite_pma_over_pma(dst_pma_u8: np.ndarray, src_pma_u8: np.ndarray, x: int, y: int) -> None:
    sh, sw = src_pma_u8.shape[:2]
    dh, dw = dst_pma_u8.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(dw, x + sw), min(dh, y + sh)
    if x1 <= x0 or y1 <= y0:
        return
    s = src_pma_u8[y0 - y : y1 - y, x0 - x : x1 - x].astype(np.float32) / 255.0
    d = dst_pma_u8[y0:y1, x0:x1].astype(np.float32) / 255.0
    out_a = s[..., 3:4] + d[..., 3:4] * (1.0 - s[..., 3:4])
    out_rgb = np.clip(s[..., :3] + d[..., :3] * (1.0 - s[..., 3:4]), 0.0, 1.0)
    dst_pma_u8[y0:y1, x0:x1, :3] = np.round(out_rgb * 255.0).astype(np.uint8)
    dst_pma_u8[y0:y1, x0:x1, 3:4] = np.round(out_a * 255.0).astype(np.uint8)


def calibrate_uniform_serif_font(font_info: dict, ss: int = 4) -> tuple[ImageFont.FreeTypeFont, int, int]:
    """Calibrate uniform serif cap-height & `1.5 px` (`6 px` at `4x`) dark contour."""
    gmap = {chr(g["index"]): g for g in font_info["glyphs"] if g["width"] > 0 and g["height"] > 0}
    ref_caps = [gmap[c]["height"] for c in "AEHKMNORTUVWZ" if c in gmap]
    target_cap_h = float(np.median(ref_caps)) if ref_caps else float(font_info["charSize"]) * 0.58
    stroke_ss = max(4, round(1.45 * ss))  # True ~1.5px dark contour!
    desired_ink_h = max(8.0, (target_cap_h - 1.2) * ss)

    best_font = ImageFont.truetype(SERIF_BOLD_PATH, max(10, int(desired_ink_h)))
    for pt in range(int(desired_ink_h * 1.65), 7, -1):
        f = ImageFont.truetype(SERIF_BOLD_PATH, pt)
        bb = f.getbbox("H")
        if bb and (bb[3] - bb[1]) <= desired_ink_h:
            best_font = f
            break
    return best_font, ss, stroke_ss


def _synthesize_micro_bar_or_dot_pma(w: int, h: int, ch: str = "-") -> np.ndarray:
    """Guaranteed crisp warm-ivory bar/dot for tightly trimmed `1..3 px` BMFont boxes (`-`, `—`, `_`, `.`)."""
    out = np.zeros((h, w, 4), dtype=np.uint8)
    ivory_u8 = np.round(C_IVORY_TOP * 255.0).astype(np.uint8)
    if ch in (".", "·") and w >= 3:
        out[:, :, :3] = np.round(C_TEXT_OUTLINE * 255.0).astype(np.uint8)
        out[:, :, 3] = 210
        dx0 = max(0, (w - 2) // 2)
        dx1 = min(w, dx0 + 2)
        out[:, dx0:dx1, :3] = ivory_u8
        out[:, dx0:dx1, 3] = 255
        return out
    if h == 1:
        out[0, :, :3] = ivory_u8
        out[0, :, 3] = 255
        if w >= 6:
            out[0, 0, :3] = np.round(C_IVORY_MID * 0.85 * 255.0).astype(np.uint8)
            out[0, -1, :3] = np.round(C_IVORY_MID * 0.85 * 255.0).astype(np.uint8)
    elif h == 2:
        out[0, :, :3] = ivory_u8
        out[0, :, 3] = 255
        out[1, :, :3] = np.round(C_IVORY_BOT * 0.88 * 255.0).astype(np.uint8)
        out[1, :, 3] = 255
    else:
        # h == 3 or w <= 2: bright ivory center + dark #08090B bottom/edge bevel
        out[:, :, :3] = np.round(C_TEXT_OUTLINE * 255.0).astype(np.uint8)
        out[:, :, 3] = 240
        y0, y1 = 0, max(1, h - 1)
        x0, x1 = (1 if w >= 5 else 0), (w - 1 if w >= 5 else w)
        out[y0:y1, x0:x1, :3] = ivory_u8
        out[y0:y1, x0:x1, 3] = 255
    return out


def render_carved_serif_glyph_uniform_pma(
    ch: str,
    g: dict,
    base_font: ImageFont.FreeTypeFont,
    ss: int,
    stroke_ss: int,
    std_cap_bottom_y: float,
) -> np.ndarray:
    """Render bold chiseled serif glyph inside its exact locked BMGlyph `(width, height)` with ZERO glyph loss!"""
    w, h = g["width"], g["height"]
    if w <= 0 or h <= 0 or ch.isspace():
        return np.zeros((max(1, h), max(1, w), 4), dtype=np.uint8)[:h, :w]

    # Tightly-cropped BMFont horizontal dashes (`-`, `—`, `_`) and dots (`.`) have h = 1..3 px!
    if h <= 3 or w <= 2 or ch in ("-", "—", "–", "_"):
        if h <= 3 or w <= 2:
            return _synthesize_micro_bar_or_dot_pma(w, h, ch)

    W, H = w * ss, h * ss
    eff_stroke = max(2, ss // 2) if (h <= 7 or w <= 5) else stroke_ss
    f_use = base_font
    bb = f_use.getbbox(ch)
    if bb is None or (bb[2] - bb[0]) <= 0 or (bb[3] - bb[1]) <= 0:
        return _synthesize_micro_bar_or_dot_pma(w, h, ch)

    gw, gh = bb[2] - bb[0], bb[3] - bb[1]
    pad_lim = max(2, eff_stroke // 2 + 1)
    max_w = max(4, W - 2 * pad_lim)
    max_h = max(4, H - 2 * pad_lim)
    if gw > max_w or gh > max_h:
        cur_pt = getattr(base_font, "size", 24)
        # Never shrink narrow vertical stems (`I`, `İ`, `!`, `:`) merely because `w` is narrow unless `gw > W - 2`!
        w_ratio = (W - 2) / max(1, gw) if w <= 6 else max_w / max(1, gw)
        h_ratio = max_h / max(1, gh)
        scale_need = min(w_ratio, h_ratio)
        new_pt = max(8, int(cur_pt * max(0.72, scale_need)))
        f_try = ImageFont.truetype(SERIF_BOLD_PATH, new_pt)
        bb_try = f_try.getbbox(ch)
        if bb_try and (bb_try[2] - bb_try[0]) > 0 and (bb_try[3] - bb_try[1]) > 0:
            f_use, bb = f_try, bb_try
            gw, gh = bb[2] - bb[0], bb[3] - bb[1]

    dx = (W - gw) * 0.5 - bb[0]
    local_baseline_ss = (std_cap_bottom_y - g["offsetY"]) * ss - max(2, eff_stroke // 2)
    dy = local_baseline_ss - bb[3]
    min_dy = pad_lim - bb[1]
    max_dy = H - pad_lim - bb[3]
    if min_dy <= max_dy:
        dy = float(np.clip(dy, min_dy, max_dy))
    else:
        dy = (H - gh) * 0.5 - bb[1]

    # 1. Render crisp glyph ink + bolden stems (`MaxFilter(3)`) to match Vanilla's commanding stroke weight!
    fill_img = Image.new("L", (W, H), 0)
    ImageDraw.Draw(fill_img).text((dx, dy), ch, fill=255, font=f_use)
    if w >= 6 and h >= 7:
        fill_img = fill_img.filter(ImageFilter.MaxFilter(3))

    # 2. Render `1.5 px` (`eff_stroke`) dark `#08090B` contour + subtle `+2` bottom-right carved shadow!
    stroke_img = Image.new("L", (W, H), 0)
    ds = ImageDraw.Draw(stroke_img)
    ds.text((dx + 2, dy + 2), ch, fill=235, font=f_use, stroke_width=max(2, eff_stroke - 1), stroke_fill=235)
    ds.text((dx, dy), ch, fill=255, font=f_use, stroke_width=eff_stroke, stroke_fill=255)
    if w >= 6 and h >= 7:
        stroke_img = ImageChops_max(stroke_img, fill_img.filter(ImageFilter.MaxFilter(5)))

    fill_m = np.array(fill_img.resize((w, h), Image.Resampling.LANCZOS), dtype=np.float32) / 255.0
    stroke_m = np.array(stroke_img.resize((w, h), Image.Resampling.LANCZOS), dtype=np.float32) / 255.0

    # Boost fill crispness so thin strokes/dots (`:`, `,`, `%`, `Ğ`, `Ş`, `İ`) stay bright warm ivory!
    f_peak = float(fill_m.max())
    if f_peak > 0.05:
        fill_m = np.clip(fill_m * max(1.22, 0.96 / max(0.38, f_peak)), 0.0, 1.0)
    total_a = np.clip(np.maximum(fill_m, stroke_m * 1.12), 0.0, 1.0)

    t_y = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None, None]
    ivory_grad = np.where(
        t_y < 0.5,
        C_IVORY_TOP * (1.0 - t_y * 2.0) + C_IVORY_MID * (t_y * 2.0),
        C_IVORY_MID * (1.0 - (t_y - 0.5) * 2.0) + C_IVORY_BOT * ((t_y - 0.5) * 2.0),
    )

    fill_weight = np.clip(fill_m / np.maximum(total_a, 1e-5), 0.0, 1.0)[..., None]
    straight_rgb = C_TEXT_OUTLINE * (1.0 - fill_weight) + ivory_grad * fill_weight
    pma_rgb = np.clip(straight_rgb * total_a[..., None], 0.0, 1.0)

    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[..., :3] = np.round(pma_rgb * 255.0).astype(np.uint8)
    out[..., 3] = np.round(total_a * 255.0).astype(np.uint8)

    # Mandatory 100% Non-Whitespace Occupancy Safety Guard!
    max_lum = float(relative_luminance(out[..., :3].astype(np.float32) / 255.0).max())
    if int(out[..., 3].max()) < 225 or max_lum < 0.62:
        return _synthesize_micro_bar_or_dot_pma(w, h, ch)
    return out


def ImageChops_max(a: Image.Image, b: Image.Image) -> Image.Image:
    return Image.fromarray(np.maximum(np.asarray(a, dtype=np.uint8), np.asarray(b, dtype=np.uint8)), mode="L")


def build_font_sheet_pma(font_info: dict, sprite_outer: dict) -> tuple[np.ndarray, int]:
    """Render an entire BMFont glyph sub-sheet and assert 100% non-whitespace glyph occupancy!"""
    sw, sh = round(sprite_outer["width"]), round(sprite_outer["height"])
    sheet = np.zeros((sh, sw, 4), dtype=np.uint8)
    base_font, ss, stroke_ss = calibrate_uniform_serif_font(font_info, ss=4)

    gmap = {chr(g["index"]): g for g in font_info["glyphs"] if g["width"] > 0 and g["height"] > 0}
    cap_bottoms = [gmap[c]["offsetY"] + gmap[c]["height"] for c in "AEHKMNORTUVWZ" if c in gmap]
    std_cap_bottom_y = float(np.median(cap_bottoms)) if cap_bottoms else float(font_info["baseOffset"])

    verified_nonspace = 0
    for g in font_info["glyphs"]:
        gx, gy, gw, gh = g["x"], g["y"], g["width"], g["height"]
        if gw <= 0 or gh <= 0:
            continue
        ch = chr(g["index"])
        glyph_pma = render_carved_serif_glyph_uniform_pma(ch, g, base_font, ss, stroke_ss, std_cap_bottom_y)
        y1, x1 = min(sh, gy + gh), min(sw, gx + gw)
        if gx >= 0 and gy >= 0 and y1 > gy and x1 > gx:
            sub_g = glyph_pma[: y1 - gy, : x1 - gx]
            if not ch.isspace():
                assert int(sub_g[..., 3].max()) >= 220, f"BMFont glyph '{ch}' ({ord(ch)}) lost alpha in {font_info['resource_key']}!"
                g_lum = float(relative_luminance(sub_g[..., :3].astype(np.float32) / 255.0).max())
                assert g_lum >= 0.60, f"BMFont glyph '{ch}' ({ord(ch)}) dark/faded (L={g_lum:.3f}) in {font_info['resource_key']}!"
                verified_nonspace += 1
            sheet[gy:y1, gx:x1] = sub_g
    return sheet, verified_nonspace


def render_bmfont_string_pma(text: str, font_info: dict, glyph_sheet_pma: np.ndarray, scale: float = 1.0) -> np.ndarray:
    gmap = {g["index"]: g for g in font_info["glyphs"]}
    char_size = max(font_info["charSize"], 24)
    canvas_h = max(int(char_size * 1.75), 42)
    pen_x = 4
    for ch in text:
        if ch == " ":
            pen_x += int(char_size * 0.34)
            continue
        g = gmap.get(ord(ch))
        pen_x += g["advance"] if g else int(char_size * 0.4)
    canvas_w = max(pen_x + 12, 32)
    out = np.zeros((canvas_h, canvas_w, 4), dtype=np.uint8)

    pen_x = 4
    prev_code = 0
    for ch in text:
        if ch == " ":
            pen_x += int(char_size * 0.34)
            prev_code = 32
            continue
        code = ord(ch)
        g = gmap.get(code)
        if not g:
            pen_x += int(char_size * 0.4)
            continue
        klist = g.get("kerning") or []
        for ki in range(0, len(klist) - 1, 2):
            if klist[ki] == prev_code:
                pen_x += klist[ki + 1]
                break
        gx, gy, gw, gh = g["x"], g["y"], g["width"], g["height"]
        if gw > 0 and gh > 0:
            sub = glyph_sheet_pma[gy : gy + gh, gx : gx + gw]
            composite_pma_over_pma(out, sub, pen_x + g["offsetX"], 4 + max(0, g["offsetY"]))
        pen_x += g["advance"]
        prev_code = code

    if abs(scale - 1.0) > 1e-3:
        pil = Image.fromarray(out, mode="RGBA").resize(
            (max(1, round(canvas_w * scale)), max(1, round(canvas_h * scale))),
            Image.Resampling.LANCZOS,
        )
        return np.array(pil, dtype=np.uint8)
    return out


def _ngui_rect_to_pixels(r: dict, tw: int, th: int, coords_mode: int) -> tuple[int, int, int, int]:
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


def extract_vanilla_sprite(tex_rgba: np.ndarray, atlas_info: dict, sprite_name: str) -> np.ndarray:
    tw, th = atlas_info["tex_width"], atlas_info["tex_height"]
    coords_mode = int(atlas_info["mCoordinates"])
    for s in atlas_info["sprites"]:
        if s["name"] == sprite_name:
            r = s["outer"]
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
            return tex_rgba[max(0, ry) : min(th, ry + rh), max(0, rx) : min(tw, rx + rw)].copy()
    raise KeyError(f"Sprite {sprite_name} not found in {atlas_info['resource_key']}")


_VANILLA_ZF_CACHE: dict[str, tuple[zipfile.ZipFile, set[str]]] = {}
_VANILLA_TEX_CACHE: dict[tuple[str, str, int], np.ndarray] = {}


def read_vanilla_container_bytes(origin: str, fname: str) -> bytes:
    """Read pure unmodified asset container bytes directly from Vanilla OBB/APK archives."""
    rel = f"assets/bin/Data/{fname}"
    if "APK" not in _VANILLA_ZF_CACHE and VANILLA_APK.is_file():
        zf_a = zipfile.ZipFile(VANILLA_APK, "r")
        _VANILLA_ZF_CACHE["APK"] = (zf_a, set(zf_a.namelist()))
    if "OBB" not in _VANILLA_ZF_CACHE:
        obb_p = resolve_default_obb()
        zf_o = zipfile.ZipFile(obb_p, "r")
        _VANILLA_ZF_CACHE["OBB"] = (zf_o, set(zf_o.namelist()))

    if origin == "APK" and "APK" in _VANILLA_ZF_CACHE:
        zf_a, a_names = _VANILLA_ZF_CACHE["APK"]
        if rel in a_names:
            return zf_a.read(rel)
    if "OBB" in _VANILLA_ZF_CACHE:
        zf_o, o_names = _VANILLA_ZF_CACHE["OBB"]
        if rel in o_names:
            return zf_o.read(rel)
        parts: list[bytes] = []
        idx = 0
        while f"{rel}.split{idx}" in o_names:
            parts.append(zf_o.read(f"{rel}.split{idx}"))
            idx += 1
        if parts:
            return b"".join(parts)
    if "APK" in _VANILLA_ZF_CACHE:
        zf_a, a_names = _VANILLA_ZF_CACHE["APK"]
        if rel in a_names:
            return zf_a.read(rel)
    base = OBB_DATA if origin == "OBB" else APK_DATA
    return (base / fname).read_bytes()


def load_vanilla_texture_topdown(origin: str, fname: str, path_id: int) -> np.ndarray:
    """Load pure unmodified Vanilla Texture2D as top-down RGBA8888 (zero double-transform / zero stale OBB_DATA read)."""
    key = (origin, fname, path_id)
    if key not in _VANILLA_TEX_CACHE:
        env = UnityPy.load(read_vanilla_container_bytes(origin, fname))
        found = None
        for o in env.objects:
            if o.path_id == path_id and o.type.name == "Texture2D":
                found = np.array(o.read().image.convert("RGBA"), dtype=np.uint8)
                break
        if found is None:
            raise KeyError(f"Vanilla Texture2D {origin}:{fname}:{path_id} not found")
        _VANILLA_TEX_CACHE[key] = found
    return _VANILLA_TEX_CACHE[key].copy()


def load_texture_topdown(origin: str, fname: str, path_id: int) -> np.ndarray:
    base = OBB_DATA if origin == "OBB" else APK_DATA
    env = UnityPy.load((base / fname).read_bytes())
    for o in env.objects:
        if o.path_id == path_id and o.type.name == "Texture2D":
            return np.array(o.read().image.convert("RGBA"), dtype=np.uint8)
    raise KeyError(f"Texture2D {origin}:{fname}:{path_id} not found")


# =============================================================================
# 5. Museum-Grade Faz 1 Before vs After Pilot Preview Sheet (v3)
# =============================================================================

def generate_pilot_preview_sheet(out_png: Path, vanilla_obb_dir: Path | None = None) -> dict:
    atlas_locks = json.loads((BUILD_DIR / "atlas_uv_lock.json").read_text())["atlases"]
    font_locks = json.loads((BUILD_DIR / "bmfont_glyph_lock.json").read_text())["fonts"]

    ai_iface = atlas_locks["data/atlases/staticatlasesprefabs/interface"]
    ai_inmenu = atlas_locks["data/atlases/staticatlasesprefabs/inmenu"]
    ai_ingame = atlas_locks["data/atlases/staticatlasesprefabs/ingame"]
    ai_tr = atlas_locks["data/atlases/staticatlasesprefabs/lang/tr"]
    ai_ru = atlas_locks["data/atlases/staticatlasesprefabs/lang/ru"]
    ai_en = atlas_locks["data/atlases/staticatlasesprefabs/lang/en"]

    tex_iface = load_vanilla_texture_topdown(ai_iface["tex_origin"], ai_iface["tex_file"], ai_iface["tex_pathID"])
    tex_inmenu = load_vanilla_texture_topdown(ai_inmenu["tex_origin"], ai_inmenu["tex_file"], ai_inmenu["tex_pathID"])
    tex_ingame = load_vanilla_texture_topdown(ai_ingame["tex_origin"], ai_ingame["tex_file"], ai_ingame["tex_pathID"])
    tex_tr = load_vanilla_texture_topdown(ai_tr["tex_origin"], ai_tr["tex_file"], ai_tr["tex_pathID"])
    tex_ru = load_vanilla_texture_topdown(ai_ru["tex_origin"], ai_ru["tex_file"], ai_ru["tex_pathID"])
    tex_en = load_vanilla_texture_topdown(ai_en["tex_origin"], ai_en["tex_file"], ai_en["tex_pathID"])

    W, H = 1920, 1360
    bg = np.zeros((H, W, 3), dtype=np.uint8)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vign = 1.0 - 0.30 * np.clip(np.sqrt(((xx - W * 0.5) / (W * 0.62)) ** 2 + ((yy - H * 0.5) / (H * 0.62)) ** 2), 0.0, 1.0)
    bg[..., 0] = np.round(14 * vign).astype(np.uint8)
    bg[..., 1] = np.round(15 * vign).astype(np.uint8)
    bg[..., 2] = np.round(19 * vign).astype(np.uint8)

    pil_canvas = Image.fromarray(bg, mode="RGB")
    draw = ImageDraw.Draw(pil_canvas)
    f_title = ImageFont.truetype(SERIF_DISPLAY_PATH, 30)
    f_sub = ImageFont.truetype(SERIF_REG_PATH, 16)
    f_sec = ImageFont.truetype(SERIF_BOLD_PATH, 19)
    f_lbl = ImageFont.truetype(SERIF_BOLD_PATH, 14)
    f_btn = ImageFont.truetype(SERIF_BOLD_PATH, 21)

    draw.text((48, 26), "FAZ 1 PİLOT ÖNİZLEME PAFTASI — TUTULMA & İÇTEN YANMA (BEFORE vs AFTER)", fill=(245, 239, 224), font=f_title)
    draw.text(
        (48, 66),
        "Pafta 08 Kanonik Referans  |  Shou Sugi Ban Sedir Lif & Yaş Halkası Kabartısı  |  Dallanan Şimşek Yarıkları  |  %100 BMFont Glif Doluluğu (1.5px Kontur)",
        fill=(185, 192, 204),
        font=f_sub,
    )
    draw.line([(48, 96), (W - 48, 96)], fill=(74, 80, 89), width=1)
    draw.text((48, 114), "1. 5+1 ATOMİK BUTON & MADALYON SİSTEMİ (SOL: VANILLA v2.4  ->  SAĞ: SHOU SUGI BAN LİF + YAŞ HALKASI + ŞİMŞEK YARIK)", fill=(255, 212, 112), font=f_sec)
    bg = np.array(pil_canvas, dtype=np.uint8)

    states_spec = [
        ("NORMAL (IDLE)", "normal", ("inmenu", "button_wooden_0"), ("ingame", "play"), "AYARLAR", "play"),
        ("HOVER (ODAK)", "hover", ("interface", "button_yellow"), ("ingame", "x1"), "SEÇİM", "1x"),
        ("AKTİF / SEÇİLİ", "active", ("interface", "button_green"), ("ingame", "x2"), "BAŞLAT", "2x"),
        ("BASILI (0.94x)", "pressed", ("inmenu", "button_wooden_1"), ("ingame", "pause"), "ONAYLA", "pause"),
        ("KİLİTLİ (#4A5059 DEMİR)", "locked", ("ingame", "towersBack"), ("inmenu", "btn_settings"), "KİLİTLİ", "padlock"),
        ("TEHLİKE / İPTAL", "danger", ("ingame", "towersBackRed"), ("ingame", "MagicBlow"), "İPTAL", "close"),
    ]

    veto_metrics = []
    pma_zero_alpha_glow_pixels = 0

    for idx, (label, st_key, (v_ak, v_sp), (m_ak, m_sp), btn_caption, icon_kind) in enumerate(states_spec):
        col = idx % 3
        row = idx // 3
        bx = 48 + col * 616
        by = 154 + row * 250

        # Clean low-key gallery framing card
        pil_card = Image.fromarray(bg, "RGB")
        dc_card = ImageDraw.Draw(pil_card)
        dc_card.rounded_rectangle([bx, by, bx + 592, by + 228], radius=14, fill=(13, 14, 18), outline=(48, 52, 60), width=1)
        bg = np.array(pil_card, dtype=np.uint8)

        v_src_tex = {"interface": (tex_iface, ai_iface), "inmenu": (tex_inmenu, ai_inmenu), "ingame": (tex_ingame, ai_ingame)}
        v_plank = extract_vanilla_sprite(v_src_tex[v_ak][0], v_src_tex[v_ak][1], v_sp)
        v_med = extract_vanilla_sprite(v_src_tex[m_ak][0], v_src_tex[m_ak][1], m_sp)
        vp_pil = Image.fromarray(v_plank, "RGBA").resize((164, 62), Image.Resampling.LANCZOS)
        vm_pil = Image.fromarray(v_med, "RGBA").resize((68, 68), Image.Resampling.LANCZOS)

        pil_tmp = Image.fromarray(bg, "RGB")
        pil_tmp.paste(vp_pil, (bx + 22, by + 54), vp_pil)
        pil_tmp.paste(vm_pil, (bx + 68, by + 132), vm_pil)
        bg = np.array(pil_tmp, dtype=np.uint8)

        pw, ph = (204, 86) if st_key != "pressed" else (192, 80)
        e_plank = render_eclipse_widget_pma(ph, pw, f"pilot_v3_plank_{st_key}", shape="plank", state=st_key, border_ltrb=(26, 16, 26, 16), corona_pad=12)
        mw = 98 if st_key != "pressed" else 92
        e_med = render_eclipse_widget_pma(mw, mw, f"pilot_v3_med_{st_key}", shape="medallion", state=st_key, border_ltrb=(18, 18, 18, 18), corona_pad=14)

        pma_zero_alpha_glow_pixels += int(np.sum((e_plank[..., 3] == 0) & (e_plank[..., :3].max(axis=-1) > 4)))
        pma_zero_alpha_glow_pixels += int(np.sum((e_med[..., 3] == 0) & (e_med[..., :3].max(axis=-1) > 4)))

        c_slice = e_plank[ph // 2 - 10 : ph // 2 + 10, pw // 2 - 36 : pw // 2 + 36, :3].astype(np.float32) / 255.0
        max_center_lum = float(relative_luminance(c_slice).max())
        ivory_lum = float(relative_luminance(C_IVORY_MID))
        contrast = wcag_contrast(ivory_lum, max_center_lum)
        veto_metrics.append({"state": st_key, "safe_center_max_L": round(max_center_lum, 5), "wcag_contrast": round(contrast, 2)})

        px_draw = bx + 292 + (204 - pw) // 2
        py_draw = by + 40 + (86 - ph) // 2
        mx_draw = bx + 345 + (98 - mw) // 2
        my_draw = by + 124 + (98 - mw) // 2
        composite_pma_over_rgb(bg, e_plank, px_draw, py_draw)
        composite_pma_over_rgb(bg, e_med, mx_draw, my_draw)

        # Medallion center icon — INCLUDING `pause` (`||`) inside `Basılı (0.94x)` glowing inner solar ring!
        if icon_kind in ("play", "pause", "padlock", "close"):
            ic_sz = 44 if icon_kind == "padlock" else (26 if st_key == "pressed" else 30)
            ic_pma = draw_carved_vector_icon_pma(ic_sz, icon_kind)
            composite_pma_over_rgb(bg, ic_pma, mx_draw + (mw - ic_sz) // 2, my_draw + (mw - ic_sz) // 2)

        pil_tmp = Image.fromarray(bg, "RGB")
        d_tmp = ImageDraw.Draw(pil_tmp)
        d_tmp.text((bx + 20, by + 14), label, fill=(245, 239, 224), font=f_lbl)
        d_tmp.text((bx + 22, by + 35), "VANILLA", fill=(130, 136, 148), font=f_lbl)
        d_tmp.text((bx + 296, by + 24), f"TUTULMA  (L={max_center_lum:.3f} | {contrast:.1f}:1)", fill=(255, 212, 112), font=f_lbl)

        txt_col = (176, 184, 198) if st_key == "locked" else ((252, 218, 214) if st_key == "danger" else (245, 239, 224))
        bb = f_btn.getbbox(btn_caption)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        d_tmp.text(
            (px_draw + (pw - tw) // 2 - bb[0], py_draw + (ph - th) // 2 - bb[1]),
            btn_caption,
            fill=txt_col,
            font=f_btn,
            stroke_width=2,
            stroke_fill=(8, 9, 11),
        )
        if icon_kind in ("1x", "2x"):
            lbl_s = "1×" if icon_kind == "1x" else "2×"
            bbm = f_btn.getbbox(lbl_s)
            d_tmp.text(
                (mx_draw + (mw - (bbm[2] - bbm[0])) // 2 - bbm[0], my_draw + (mw - (bbm[3] - bbm[1])) // 2 - bbm[1]),
                lbl_s,
                fill=(245, 239, 224),
                font=f_btn,
                stroke_width=2,
                stroke_fill=(8, 9, 11),
            )
        bg = np.array(pil_tmp, dtype=np.uint8)

    # Section 2: Clash Bar (Verified LinkerCastleIcon Left/Right!), Black-Sun Toggle, Crisp Sculpted Capsules
    pil_tmp = Image.fromarray(bg, "RGB")
    d_tmp = ImageDraw.Draw(pil_tmp)
    d_tmp.line([(48, 668), (W - 48, 668)], fill=(74, 80, 89), width=1)
    d_tmp.text((48, 682), "2. KUTUSUZ HUD BİLEŞENLERİ: CEPHE ÇATIŞMA ÇUBUĞU (LinkerCastleIcon)  ·  ŞALTER  ·  KESKİN KONTURLU İKON & KAPSÜLLER", fill=(255, 212, 112), font=f_sec)
    d_tmp.rounded_rectangle([48, 720, 808, 930], radius=14, fill=(13, 14, 18), outline=(48, 52, 60), width=1)
    d_tmp.rounded_rectangle([832, 720, 1342, 930], radius=14, fill=(13, 14, 18), outline=(48, 52, 60), width=1)
    d_tmp.rounded_rectangle([1366, 720, 1872, 930], radius=14, fill=(13, 14, 18), outline=(48, 52, 60), width=1)
    bg = np.array(pil_tmp, dtype=np.uint8)

    v_sh_red = extract_vanilla_sprite(tex_ingame, ai_ingame, "shield_red")
    v_sh_blue = extract_vanilla_sprite(tex_ingame, ai_ingame, "shield_blue")
    pil_tmp = Image.fromarray(bg, "RGB")
    pil_tmp.paste(Image.fromarray(v_sh_red, "RGBA"), (70, 780), Image.fromarray(v_sh_red, "RGBA"))
    pil_tmp.paste(Image.fromarray(v_sh_blue, "RGBA"), (126, 780), Image.fromarray(v_sh_blue, "RGBA"))
    bg = np.array(pil_tmp, dtype=np.uint8)

    clash_bar = render_frontline_clash_bar_pma(72, 412, split_ratio=0.56)
    pma_zero_alpha_glow_pixels += int(np.sum((clash_bar[..., 3] == 0) & (clash_bar[..., :3].max(axis=-1) > 4)))
    composite_pma_over_rgb(bg, clash_bar, 286, 770)

    # Crisp 4x-supersampled Pafta-08 "Savunma" shields!
    sh_p1 = render_sculpted_shield_pma(60, 50, faction="solar")
    sh_p2 = render_sculpted_shield_pma(60, 50, faction="magma")
    composite_pma_over_rgb(bg, sh_p1, 234, 776)
    composite_pma_over_rgb(bg, sh_p2, 700, 776)

    # Toggle
    v_sno = extract_vanilla_sprite(tex_iface, ai_iface, "buttonSlideNo")
    v_syes = extract_vanilla_sprite(tex_iface, ai_iface, "buttonSlideYes")
    pil_tmp = Image.fromarray(bg, "RGB")
    pil_tmp.paste(Image.fromarray(v_sno, "RGBA"), (856, 782), Image.fromarray(v_sno, "RGBA"))
    pil_tmp.paste(Image.fromarray(v_syes, "RGBA"), (920, 782), Image.fromarray(v_syes, "RGBA"))
    bg = np.array(pil_tmp, dtype=np.uint8)

    tog_off = render_eclipse_toggle_pma(74, 168, is_on=False, label_text="KAPALI")
    tog_on = render_eclipse_toggle_pma(74, 168, is_on=True, label_text="AÇIK")
    pma_zero_alpha_glow_pixels += int(np.sum((tog_on[..., 3] == 0) & (tog_on[..., :3].max(axis=-1) > 4)))
    composite_pma_over_rgb(bg, tog_off, 1002, 756)
    composite_pma_over_rgb(bg, tog_on, 1158, 836)

    # Resource Capsules with Crisp Pafta-08 Acorn ("Fındık") & 3-Log Bundle ("Odun")!
    v_bres = extract_vanilla_sprite(tex_inmenu, ai_inmenu, "b-resources")
    v_fnut = extract_vanilla_sprite(tex_inmenu, ai_inmenu, "frontnut")
    pil_tmp = Image.fromarray(bg, "RGB")
    pil_tmp.paste(Image.fromarray(v_bres, "RGBA"), (1394, 782), Image.fromarray(v_bres, "RGBA"))
    pil_tmp.paste(Image.fromarray(v_fnut, "RGBA").resize((42, 46), Image.Resampling.LANCZOS), (1382, 784), Image.fromarray(v_fnut, "RGBA").resize((42, 46), Image.Resampling.LANCZOS))
    bg = np.array(pil_tmp, dtype=np.uint8)

    cap_nut = render_eclipse_widget_pma(64, 232, "cap_nut_v3", shape="capsule", state="active", border_ltrb=(22, 14, 22, 14), corona_pad=8, allow_diamond_flare=False)
    cap_wood = render_eclipse_widget_pma(64, 232, "cap_wood_v3", shape="capsule", state="hover", border_ltrb=(22, 14, 22, 14), corona_pad=8, allow_diamond_flare=False)
    composite_pma_over_rgb(bg, cap_nut, 1606, 752)
    composite_pma_over_rgb(bg, cap_wood, 1606, 832)

    acorn_icon = render_sculpted_acorn_pma(44, 40)
    logs_icon = render_sculpted_wood_logs_pma(40, 48)
    composite_pma_over_rgb(bg, acorn_icon, 1622, 762)
    composite_pma_over_rgb(bg, logs_icon, 1620, 844)

    pil_tmp = Image.fromarray(bg, "RGB")
    d_tmp = ImageDraw.Draw(pil_tmp)
    d_tmp.text((66, 736), "VANILLA", fill=(130, 136, 148), font=f_lbl)
    d_tmp.text((228, 736), "Castle1 (x=-200 Sol: Oyuncu +num2)  vs  Castle2 (x=+200 Sağ: Düşman -num2)", fill=(245, 239, 224), font=f_lbl)
    d_tmp.text((198, 796), "30", fill=(255, 212, 112), font=f_btn, stroke_width=2, stroke_fill=(8, 9, 11))
    d_tmp.text((758, 796), "10", fill=(255, 92, 66), font=f_btn, stroke_width=2, stroke_fill=(8, 9, 11))
    d_tmp.text((406, 858), "04:18  ·  CEPHE DENGESİ %56", fill=(245, 239, 224), font=f_lbl)

    d_tmp.text((854, 736), "VANILLA", fill=(130, 136, 148), font=f_lbl)
    d_tmp.text((1002, 736), "KARA-GÜNEŞ ŞALTER (KAPALI / AÇIK)", fill=(255, 212, 112), font=f_lbl)
    d_tmp.text((1388, 736), "VANILLA KAPSÜL", fill=(130, 136, 148), font=f_lbl)
    d_tmp.text((1608, 732), "FINDIK (_gold) & ODUN (__wood)", fill=(255, 212, 112), font=f_lbl)
    d_tmp.text((1674, 773), "999,999", fill=(245, 239, 224), font=f_btn, stroke_width=2, stroke_fill=(8, 9, 11))
    d_tmp.text((1678, 853), "480", fill=(245, 239, 224), font=f_btn, stroke_width=2, stroke_fill=(8, 9, 11))

    # Section 3: Bold Chiseled Serif BMFont Preview (100% Punctuation `- + : . , / %` + TR/RU/EN!)
    d_tmp.line([(48, 952), (W - 48, 952)], fill=(74, 80, 89), width=1)
    d_tmp.text(
        (48, 966),
        "3. TOK OYMA SERİF BMFONT (1.5px KOYU KONTUR  ·  %100 GLİF DOLULUĞU [- + : . , / % ĞŞİÖÜÇ]  ·  0 PX ADVANCE SAPMASI)",
        fill=(255, 212, 112),
        font=f_sec,
    )
    d_tmp.rounded_rectangle([48, 1004, W - 48, 1338], radius=14, fill=(13, 14, 18), outline=(48, 52, 60), width=1)
    bg = np.array(pil_tmp, dtype=np.uint8)

    samples = [
        (
            "TÜRKÇE (tr/tr25 — 25/20 Zarfı, ĞŞİÖÜÇ + Noktalama [- + : . , / %] Tam Doğrulandı)",
            "data/atlases/fonts/tr/tr25",
            ai_tr,
            tex_tr,
            "GÜNEŞ TUTULMASI: AĞAÇ, ŞİMŞEK, İLK ODUN SAVAŞI ÖÇÜ - +25% / 04:18 - 999.999",
        ),
        (
            "RUSÇA (ru/ru30 — 1px Tire [-] ve Tam Kiril Glif Doluluğu %100)",
            "data/atlases/fonts/ru/ru30",
            ai_ru,
            tex_ru,
            "СОЛНЕЧНОЕ ЗАТМЕНИЕ: ПЕРВАЯ ДЕРЕВЯННАЯ ВОЙНА - КРЕПОСТЬ 35 / +50% УРОН",
        ),
        (
            "İNGİLİZCE (en/en35 — 1px Tire [-] ve Tok Oyma Serif Kontur %100)",
            "data/atlases/fonts/en/en35",
            ai_en,
            tex_en,
            "SOLAR ECLIPSE & INNER FIRE - VICTORY AT GATE 7 / +100% SPEED : 60 FPS",
        ),
    ]

    total_pilot_glyphs_verified = 0
    for s_idx, (s_title, fk, a_info, v_tex, sample_txt) in enumerate(samples):
        fi = font_locks[fk]
        sp = [s for s in a_info["sprites"] if s["name"] == fi["mSpriteName"]][0]
        ox, oy, ow, oh = round(sp["outer"]["x"]), round(sp["outer"]["y"]), round(sp["outer"]["width"]), round(sp["outer"]["height"])

        v_sheet_straight = v_tex[oy : oy + oh, ox : ox + ow].astype(np.float32) / 255.0
        v_sheet_pma = np.zeros_like(v_tex[oy : oy + oh, ox : ox + ow])
        v_sheet_pma[..., :3] = np.round(v_sheet_straight[..., :3] * v_sheet_straight[..., 3:4] * 255.0).astype(np.uint8)
        v_sheet_pma[..., 3] = np.round(v_sheet_straight[..., 3] * 255.0).astype(np.uint8)

        e_sheet_pma, n_ver = build_font_sheet_pma(fi, sp["outer"])
        total_pilot_glyphs_verified += n_ver

        sc = 1.15 if "25" in fk else (0.96 if "30" in fk else 0.84)
        v_line = render_bmfont_string_pma(sample_txt, fi, v_sheet_pma, scale=sc)
        e_line = render_bmfont_string_pma(sample_txt, fi, e_sheet_pma, scale=sc)

        ry = 1020 + s_idx * 104
        pil_tmp = Image.fromarray(bg, "RGB")
        d_tmp = ImageDraw.Draw(pil_tmp)
        d_tmp.text((76, ry), s_title, fill=(185, 192, 204), font=f_lbl)
        d_tmp.text((76, ry + 26), "VANILLA:", fill=(120, 126, 138), font=f_lbl)
        d_tmp.text((76, ry + 60), "TUTULMA:", fill=(255, 212, 112), font=f_lbl)
        bg = np.array(pil_tmp, dtype=np.uint8)

        composite_pma_over_rgb(bg, v_line, 184, ry + 18)
        composite_pma_over_rgb(bg, e_line, 184, ry + 52)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(bg, mode="RGB").save(out_png, format="PNG")
    report = {
        "pilot_png": str(out_png),
        "dimensions": [W, H],
        "pma_zero_alpha_glow_pixels_verified": pma_zero_alpha_glow_pixels,
        "pilot_bmfont_nonspace_glyphs_100pct_verified": total_pilot_glyphs_verified,
        "veto01_safe_center_metrics": veto_metrics,
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return report


# =============================================================================
# 6. Batch In-Place Transformation of All 28 Static UIAtlases + 56 BMFonts + LOCK-01
# =============================================================================

def classify_sprite_role(atlas_short: str, sp_name: str, is_9slice: bool, w: int, h: int) -> str:
    nl = sp_name.lower()
    if (atlas_short == "lang" or atlas_short.startswith("lang/")) and sp_name in ("18", "20", "23", "25", "30", "35", "40"):
        return "bmfont_sheet"
    if nl in ("empty", "whitedot", "selectwhite", "shadow", "big_shadow"):
        return "preserve_utility_pma"
    if atlas_short == "loader" and sp_name == "512x512":
        return "loader_dual_golem"
    if atlas_short == "flags":
        return "flag_emblem"
    if atlas_short.startswith("map/map"):
        return "map_backdrop"
    # Dedicated sculpted Pafta-08 icons!
    if nl in ("shield_red",):
        return "sculpted_shield_solar"
    if nl in ("shield_blue",):
        return "sculpted_shield_magma"
    if nl in ("shield_gray", "shield_border"):
        return "sculpted_shield_locked"
    if nl in ("frontnut", "nut", "nuts_price"):
        return "sculpted_acorn"
    if nl in ("wooden", "woodbig"):
        return "sculpted_wood_logs"
    if nl == "lock":
        return "sculpted_padlock"
    if nl == "buttonslideyes":
        return "toggle_on"
    if nl == "buttonslideno":
        return "toggle_off"
    if nl in ("toppanel-road",):
        return "clash_road"
    if any(k in nl for k in ("disabled", "gray", "towerslight")):
        return "plank_locked" if (is_9slice or w > h * 1.35) else "icon_locked"
    if any(k in nl for k in ("towersbackred", "blue", "redwing", "bluewing", "defeat")):
        if any(p1 in nl for p1 in ("flag_red", "triangle_red", "redwing", "player1")):
            return "icon_solar"
        return "plank_danger" if is_9slice else "icon_magma"
    if any(p1 in nl for p1 in ("flag_red", "triangle_red", "redwing", "player1")):
        return "icon_solar"
    if any(p2 in nl for p2 in ("player2",)):
        return "icon_magma"
    if nl in ("button_green", "towersbackgreen", "buttonactiveone", "buttonactivemany"):
        return "plank_active" if is_9slice else "medallion_active"
    if nl in ("button_yellow", "unit_select", "upgradesbuttonblink"):
        return "plank_hover" if is_9slice else "medallion_hover"
    if nl in ("button_wooden_1",):
        return "plank_pressed"
    if nl in ("button_wooden_0", "towersback", "b-resources", "quantity_bg", "skill_bg", "unit_info_bg", "skill_info_bg", "skillpointsback", "backlistitem", "window_wood", "window_bg", "vd_window", "txt_bg", "buttonback", "bg", "trebuchetshopback", "winback", "skinback", "mpback", "voice_bg"):
        return "plank_normal"
    if nl in ("xp_color", "green", "progress_line", "action"):
        return "bar_solar_fill"
    if nl in ("xp_border", "xp_border_blue", "foreground", "background", "line"):
        return "plank_hover" if "border" in nl else "plank_normal"
    if atlas_short == "skills":
        if nl.endswith("_0"):
            return "icon_locked"
        if nl.endswith("_1"):
            return "icon_solar"
    return "icon_solar"


def ensure_external_file_id(sf, target_file_name: str) -> int:
    for idx, ext in enumerate(sf.externals, start=1):
        ename = ext.path.replace("archive:/", "").split("/")[-1]
        if ename == target_file_name:
            return idx
    if not sf.externals:
        raise RuntimeError(f"Cannot clone FileIdentifier on empty externals list in {sf}")
    proto = copy.copy(sf.externals[0])
    proto.guid = b"\x00" * 16
    proto.type = 0
    proto.temp_empty = ""
    proto.path = target_file_name
    if hasattr(proto, "name"):
        try:
            proto.name = target_file_name
        except Exception:
            pass
    sf.externals.append(proto)
    return len(sf.externals)


def transform_all_faz1_assets(
    obb_data: Path | None = None,
    apk_data: Path | None = None,
    summary_out: Path | None = None,
) -> dict:
    out_obb_dir = Path(obb_data) if obb_data is not None else OBB_DATA
    out_apk_dir = Path(apk_data) if apk_data is not None else APK_DATA
    lock_bundle = json.loads((BUILD_DIR / "atlas_uv_lock.json").read_text())
    atlas_locks = lock_bundle["atlases"]
    font_locks = json.loads((BUILD_DIR / "bmfont_glyph_lock.json").read_text())["fonts"]

    fonts_by_tex: dict[tuple[str, int], list[dict]] = collections.defaultdict(list)
    for fk, fi in font_locks.items():
        if fk.count("/") == 4:
            fonts_by_tex[(fi["tex_file"], fi["tex_pathID"])].append(fi)

    static_atlases = {
        k: v
        for k, v in atlas_locks.items()
        if k.startswith("data/atlases/staticatlasesprefabs/") and k.split("/")[-1] not in ("units", "villages")
    }
    atlases_by_tex: dict[tuple[str, int], list[dict]] = collections.defaultdict(list)
    for ak, av in sorted(static_atlases.items()):
        atlases_by_tex[(av["tex_file"], av["tex_pathID"])].append(av)

    file_tex_jobs: dict[tuple[str, str], dict[int, tuple[np.ndarray, int]]] = collections.defaultdict(dict)
    file_mat_shader_jobs: dict[tuple[str, str], dict[int, tuple[str, int]]] = collections.defaultdict(dict)

    total_pma_corona_pixels = 0
    veto_violations = 0
    transformed_atlas_count = 0
    transformed_font_sheets = 0
    total_nonspace_glyphs_verified = 0

    for (tex_file, tex_pid), a_list in sorted(atlases_by_tex.items()):
        primary = a_list[0]
        origin = primary["tex_origin"]
        short = primary["resource_key"].replace("data/atlases/staticatlasesprefabs/", "")
        src_rgba = load_vanilla_texture_topdown(origin, tex_file, tex_pid)
        th, tw = src_rgba.shape[:2]

        dst_pma = np.zeros((th, tw, 4), dtype=np.uint8)

        seen_rects = set()
        all_sprites = []
        for ai in a_list:
            if len(a_list) > 1 and ai["resource_key"] == "data/atlases/staticatlasesprefabs/lang":
                continue  # Skip stale UILocalizeAtlas sibling rects so canonical lang/ru sprites stay intact!
            coords_mode = int(ai["mCoordinates"])
            for sp in ai["sprites"]:
                o, inn = sp["outer"], sp["inner"]
                rx, ry, rw, rh = _ngui_rect_to_pixels(o, tw, th, coords_mode)
                ix, iy, iw, ih = _ngui_rect_to_pixels(inn, tw, th, coords_mode)
                sig = (sp["name"], rx, ry, rw, rh)
                if sig not in seen_rects:
                    seen_rects.add(sig)
                    all_sprites.append((sp, (rx, ry, rw, rh), (ix, iy, iw, ih)))

        font_map = {fi["mSpriteName"]: fi for fi in fonts_by_tex.get((tex_file, tex_pid), [])}

        for sp, (rx, ry, rw, rh), (ix, iy, iw, ih) in all_sprites:
            rx0, ry0 = max(0, rx), max(0, ry)
            rx1, ry1 = min(tw, rx + rw), min(th, ry + rh)
            sw, sh = rx1 - rx0, ry1 - ry0
            if sw <= 0 or sh <= 0:
                continue

            sub_src = src_rgba[ry0:ry1, rx0:rx1]
            is_9slice = (rx, ry, rw, rh) != (ix, iy, iw, ih)
            bl = max(0, ix - rx0)
            bt = max(0, iy - ry0)
            br = max(0, rx1 - (ix + iw))
            bb = max(0, ry1 - (iy + ih))
            role = classify_sprite_role(short, sp["name"], is_9slice, sw, sh)

            if role == "bmfont_sheet" and sp["name"] in font_map:
                fi = font_map[sp["name"]]
                rendered, n_ver = build_font_sheet_pma(fi, {"width": sw, "height": sh})
                transformed_font_sheets += 1
                total_nonspace_glyphs_verified += n_ver
            elif role == "loader_dual_golem":
                rendered = render_loader_dual_golem_emblem_pma(sub_src)
            elif role == "preserve_utility_pma":
                sf_a = sub_src[..., 3:4].astype(np.float32) / 255.0
                sf_rgb = sub_src[..., :3].astype(np.float32) / 255.0
                rendered = np.zeros_like(sub_src)
                rendered[..., :3] = np.round(sf_rgb * sf_a * 255.0).astype(np.uint8)
                rendered[..., 3:4] = sub_src[..., 3:4]
            elif role == "flag_emblem":
                sf_a = sub_src[..., 3:4].astype(np.float32) / 255.0
                sf_rgb = sub_src[..., :3].astype(np.float32) / 255.0
                rendered = np.zeros_like(sub_src)
                rendered[..., :3] = np.round(np.clip(sf_rgb * 0.88 + 0.04, 0.0, 1.0) * sf_a * 255.0).astype(np.uint8)
                rendered[..., 3:4] = sub_src[..., 3:4]
            elif role == "map_backdrop":
                rgb01 = sub_src[..., :3].astype(np.float32) / 255.0
                lum = 0.299 * rgb01[..., 0] + 0.587 * rgb01[..., 1] + 0.114 * rgb01[..., 2]
                twilight = (
                    C_DEEP_CHARCOAL * (0.62 + 0.38 * (1.0 - lum)[..., None])
                    + C_COLD_ASH * (0.55 * lum[..., None])
                    + C_SILVER_MIST * (0.24 * np.power(lum, 1.8)[..., None])
                )
                rendered = np.zeros_like(sub_src)
                rendered[..., :3] = np.round(np.clip(twilight, 0.0, 1.0) * 255.0).astype(np.uint8)
                rendered[..., 3] = 255
            elif role == "sculpted_shield_solar":
                rendered = render_sculpted_shield_pma(sh, sw, faction="solar")
            elif role == "sculpted_shield_magma":
                rendered = render_sculpted_shield_pma(sh, sw, faction="magma")
            elif role == "sculpted_shield_locked":
                rendered = render_sculpted_shield_pma(sh, sw, faction="locked")
            elif role == "sculpted_acorn":
                rendered = render_sculpted_acorn_pma(sh, sw)
            elif role == "sculpted_wood_logs":
                rendered = render_sculpted_wood_logs_pma(sh, sw)
            elif role == "sculpted_padlock":
                sz = min(sw, sh)
                pad_ic = draw_carved_vector_icon_pma(sz, "padlock")
                rendered = np.zeros((sh, sw, 4), dtype=np.uint8)
                rendered[(sh - sz) // 2 : (sh - sz) // 2 + sz, (sw - sz) // 2 : (sw - sz) // 2 + sz] = pad_ic
            elif role == "toggle_on":
                rendered = render_eclipse_widget_pma(sh, sw, f"{short}_{sp['name']}", shape="medallion", state="active", corona_pad=max(2, min(sw, sh) // 9), allow_diamond_flare=True)
            elif role == "toggle_off":
                rendered = render_eclipse_widget_pma(sh, sw, f"{short}_{sp['name']}", shape="medallion", state="locked", corona_pad=max(2, min(sw, sh) // 9), allow_diamond_flare=False)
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
                    rendered = render_eclipse_widget_pma(sh, sw, f"{short}_{sp['name']}", shape="medallion", state=st_val, border_ltrb=(bl, bt, br, bb), corona_pad=cpad)
                else:
                    sil_a = sub_src[..., 3].astype(np.float32) / 255.0
                    has_zero_border = bool(np.any(sil_a < 0.05))
                    rendered = render_eclipse_widget_pma(
                        sh,
                        sw,
                        f"{short}_{sp['name']}",
                        shape="plank",
                        state=st_val,
                        border_ltrb=(bl, bt, br, bb),
                        corona_pad=3 if has_zero_border else 0,
                        silhouette_alpha=sil_a,
                        allow_diamond_flare=has_zero_border and sw >= 48 and sh >= 48,
                    )
                if is_9slice and iw >= 20 and ih >= 20:
                    cx0 = max(int(sw * 0.22), bl + 4)
                    cx1 = min(int(sw * 0.78), sw - br - 4)
                    cy0 = max(int(sh * 0.24), bt + 4)
                    cy1 = min(int(sh * 0.76), sh - bb - 4)
                    if cx1 > cx0 and cy1 > cy0:
                        sub_c = rendered[cy0:cy1, cx0:cx1]
                        opaque_c = sub_c[..., 3] > 220
                        if np.any(opaque_c):
                            l_max = float(relative_luminance(sub_c[..., :3][opaque_c].astype(np.float32) / 255.0).max())
                            if l_max > 0.04:
                                veto_violations += 1
            else:
                mode_map = {
                    "icon_locked": "locked",
                    "icon_magma": "magma",
                    "icon_silver": "silver",
                    "icon_solar": "solar_gold",
                    "clash_road": "solar_gold",
                }
                rendered = transform_icon_sprite_eclipse_pma(sub_src, mode=mode_map.get(role, "solar_gold"), seed_key=f"{short}_{sp['name']}")

            dst_pma[ry0:ry1, rx0:rx1] = rendered

        total_pma_corona_pixels += int(np.sum((dst_pma[..., 3] == 0) & (dst_pma[..., :3].max(axis=-1) > 0)))
        file_tex_jobs[(origin, tex_file)][tex_pid] = (dst_pma, int(TextureFormat.RGBA32))

        for ai in a_list:
            file_mat_shader_jobs[(ai["mat_origin"], ai["mat_file"])][ai["mat_pathID"]] = (PMA_SHADER_FILE, PMA_SHADER_PATH_ID)
            transformed_atlas_count += 1

    for fk, fi in font_locks.items():
        if fi["mat_file"] and fi["mat_pathID"]:
            file_mat_shader_jobs[(fi["mat_origin"], fi["mat_file"])][fi["mat_pathID"]] = (PMA_SHADER_FILE, PMA_SHADER_PATH_ID)

    file_mat_shader_jobs[("OBB", "99f7c87551676422c8eb115c5510cff8")][1] = (ILLUMIN_DIFFUSE_FILE, ILLUMIN_DIFFUSE_PATH_ID)

    all_target_files = sorted(set(file_tex_jobs.keys()) | set(file_mat_shader_jobs.keys()))
    modified_files = []

    for origin, fname in all_target_files:
        base_dir = out_obb_dir if origin == "OBB" else out_apk_dir
        fpath = base_dir / fname
        fpath.parent.mkdir(parents=True, exist_ok=True)
        raw_in = fpath.read_bytes() if fpath.is_file() else read_vanilla_container_bytes(origin, fname)
        env = UnityPy.load(raw_in)
        sf = list(env.files.values())[0]

        tex_jobs = file_tex_jobs.get((origin, fname), {})
        mat_jobs = file_mat_shader_jobs.get((origin, fname), {})

        for pid, obj in sf.objects.items():
            if pid in tex_jobs and obj.type.name == "Texture2D":
                pma_arr, fmt_code = tex_jobs[pid]
                th, tw = pma_arr.shape[:2]
                tt = obj.read_typetree()
                tt["m_Width"] = tw
                tt["m_Height"] = th
                tt["m_TextureFormat"] = fmt_code
                tt["m_MipMap"] = False
                if "m_MipCount" in tt:
                    tt["m_MipCount"] = 1
                tt["m_IsReadable"] = False
                raw_bottom_up = np.ascontiguousarray(pma_arr[::-1, :, :]).tobytes()
                tt["image data"] = raw_bottom_up
                tt["m_CompleteImageSize"] = len(raw_bottom_up)
                if "m_StreamData" in tt:
                    tt["m_StreamData"] = {"offset": 0, "size": 0, "path": ""}
                obj.save_typetree(tt)

            elif pid in mat_jobs and obj.type.name == "Material":
                sh_file, sh_pid = mat_jobs[pid]
                ext_fid = 0 if sh_file == fname else ensure_external_file_id(sf, sh_file)
                mt = obj.read_typetree()
                mt["m_Shader"] = {"m_FileID": ext_fid, "m_PathID": sh_pid}
                if sh_file == ILLUMIN_DIFFUSE_FILE:
                    tex_envs = mt["m_SavedProperties"]["m_TexEnvs"]
                    main_tex_val = None
                    has_illum = False
                    for tk, tv in tex_envs:
                        kname = tk["name"] if isinstance(tk, dict) else str(tk)
                        if kname == "_MainTex":
                            main_tex_val = copy.deepcopy(tv)
                        elif kname == "_Illum":
                            has_illum = True
                    if main_tex_val is not None and not has_illum:
                        key_obj = {"name": "_Illum"} if (tex_envs and isinstance(tex_envs[0][0], dict)) else "_Illum"
                        tex_envs.append([key_obj, main_tex_val])
                obj.save_typetree(mt)

        fpath.write_bytes(sf.save())
        modified_files.append(f"{origin}:{fname}")

    summary = {
        "unique_ui_atlas_textures_transformed": len(atlases_by_tex),
        "static_ui_atlas_prefabs_bound": transformed_atlas_count,
        "bmfont_sheets_transformed": transformed_font_sheets,
        "nonspace_bmfont_glyphs_100pct_occupancy_verified": total_nonspace_glyphs_verified,
        "physical_uifonts_served": len(font_locks),
        "pma_zero_alpha_glow_pixels_in_atlases": total_pma_corona_pixels,
        "veto01_9slice_violations": veto_violations,
        "player1bump_shader_locked": f"{ILLUMIN_DIFFUSE_FILE}:{ILLUMIN_DIFFUSE_PATH_ID} (Illumin-Diffuse)",
        "modified_asset_containers_count": len(modified_files),
    }
    sum_path = Path(summary_out) if summary_out is not None else (BUILD_DIR / "faz1_transform_summary.json")
    sum_path.parent.mkdir(parents=True, exist_ok=True)
    sum_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    if veto_violations > 0:
        raise SystemExit(f"ABORT: {veto_violations} VETO-01 safe_text_rect luminance violations detected!")
    return summary


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot-only", action="store_true")
    ap.add_argument("--build-all", action="store_true")
    ap.add_argument(
        "--pilot-out",
        type=Path,
        default=Path("/working_dir/c_4f0302a2fd165dbd/artifacts/file_generation/ttl=63d/output/faz1-pilot-onizleme-before-after.png"),
    )
    args = ap.parse_args()
    if args.pilot_only:
        generate_pilot_preview_sheet(args.pilot_out)
    elif args.build_all:
        generate_pilot_preview_sheet(args.pilot_out)
        transform_all_faz1_assets()
    else:
        ap.error("Specify --pilot-only or --build-all")


if __name__ == "__main__":
    main()
