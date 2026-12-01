#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — UZM-F6-1: 4 Tutulma Sinematiği & H.264 Constrained Baseline@L3.1 Uzmanı.

SIFIR ÇAKIŞMA VE KESİN MÜLKİYET KİLİDİ:
  - Yalnızca bu modül (`tools/pipeline/faz6_cinematics_specialist.py`) ve önbellek dizini
    (`_build/faz6_cinematics_cache/`) üzerinde çalışır; vanilya OBB arşivini salt-okunur okur.
  - 4 OBB Sinematik Varlığı (Orijinal Dosya Adları Birebir Korunur):
      1. `Fww.mp4`           (`720x404 @ 24/1 fps`, `96.000 sn / 2.304 kare`)
      2. `LastMapVideo.mp4`  (`720x404 @ 24/1 fps`, `11.000 sn / 264 kare` — KİLİTLİ)
      3. `LastGameVideo.mp4` (`720x404 @ 24/1 fps`, `90.000 sn / 2.160 kare`)
      4. `demoVid.mp4`       (`320x240 @ 24/1 fps`, `2.000 sn / 48 kare`, `< 150 KB`)
  - Android 4.3 (`Handheld.PlayFullScreenMovie`) Kodek & Konteyner Kilidi:
      * Video: `H.264 Constrained Baseline Profile @ Level 3.1` (`yuv420p`, `24/1 CFR`, `bf=0`, `+faststart`)
      * Ses:   `AAC-LC Stereo 44100 Hz` (`True Peak <= -1.0 dBFS`, sıfır clipping)
      * Boyut: Toplam 4 MP4 `<= 48.0 MiB` (`~38–46 MiB` hedef bandı)
      * Renk:  Yasaklı mor/macenta (`hue 260..325, S>0.22, V>0.15`) ve camgöbeği neon
               (`hue 175..210, S>0.28, V>0.22`) piksel oranı `<= %0.05` (hedef `%0.00`).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any, Final

import numpy as np
from scipy.ndimage import binary_dilation, uniform_filter

REPO_ROOT: Final[Path] = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

DEFAULT_CACHE_DIR: Final[Path] = REPO_ROOT / "_build" / "faz6_cinematics_cache"
MANIFEST_FILENAME: Final[str] = "cinematics_manifest.json"
SAMPLE_RATE: Final[int] = 44100
FPS: Final[int] = 24
MAX_TOTAL_MIB: Final[float] = 48.0
MAX_DEMOVID_BYTES: Final[int] = 150 * 1024
MAX_FORBIDDEN_PCT: Final[float] = 0.05
MAX_TRUE_PEAK_DBFS: Final[float] = -1.0

VIDEO_SPECS: Final[dict[str, dict[str, Any]]] = {
    "Fww.mp4": {
        "obb_entry": "assets/Fww.mp4",
        "width": 720,
        "height": 404,
        "frames": 2304,
        "duration_sec": 96.0,
        "video_bitrate": "1880k",
        "video_maxrate": "2280k",
        "video_bufsize": "3600k",
        "audio_bitrate": "160k",
    },
    "LastMapVideo.mp4": {
        "obb_entry": "assets/LastMapVideo.mp4",
        "width": 720,
        "height": 404,
        "frames": 264,
        "duration_sec": 11.0,
        "video_bitrate": "2050k",
        "video_maxrate": "2500k",
        "video_bufsize": "3800k",
        "audio_bitrate": "192k",
    },
    "LastGameVideo.mp4": {
        "obb_entry": "assets/LastGameVideo.mp4",
        "width": 720,
        "height": 404,
        "frames": 2160,
        "duration_sec": 90.0,
        "video_bitrate": "1780k",
        "video_maxrate": "2250k",
        "video_bufsize": "3600k",
        "audio_bitrate": "160k",
    },
    "demoVid.mp4": {
        "obb_entry": "assets/demoVid.mp4",
        "width": 320,
        "height": 240,
        "frames": 48,
        "duration_sec": 2.0,
        "video_bitrate": "160k",
        "video_maxrate": "240k",
        "video_bufsize": "480k",
        "audio_bitrate": "96k",
    },
}

DEVELOPER_CREDITS_CANON: Final[tuple[tuple[str, str], ...]] = (
    ("Lead programmer", "Alex Feer"),
    ("Game designer", "Leo Silaev"),
    ("Art director", "Alex Volkov"),
    ("Level designer", "Ekaterina Zavyalova"),
    ("Interface designer", "Alex Ivanov"),
    ("3D modeler", "Anastasia Kolchyna"),
    ("3D animator and visualizer", "Dmitry Kopeykin"),
)

FWW_CREDIT_WINDOWS: Final[tuple[tuple[float, float, str], ...]] = (
    (1.2, 6.2, "BL"),
    (6.2, 10.7, "BR"),
    (10.7, 16.0, "BL"),
    (17.5, 22.3, "BR"),
    (22.3, 26.8, "BL"),
    (27.0, 33.2, "BR"),
    (34.0, 38.5, "BL"),
)


def resolve_vanilla_obb(vanilla_obb_path: Path | None = None) -> Path:
    if vanilla_obb_path is not None:
        p = Path(vanilla_obb_path)
        if not p.is_file():
            raise FileNotFoundError(f"Vanilla OBB bulunamadı: {p}")
        return p
    candidates = (
        REPO_ROOT.parent / "_cache_faz0" / "main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb",
        REPO_ROOT / "main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb",
    )
    for c in candidates:
        if c.is_file():
            return c
    raise FileNotFoundError("Vanilya OBB bulunamadı (_cache_faz0 veya repo kök dizini).")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fp:
        for chunk in iter(lambda: fp.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


# =============================================================================
# 1. Easing, Fast Vectorized HSV & YUV420p-Safe Zero-Forbidden-Color Guard
# =============================================================================

def _ease_corona_sweep(t: np.ndarray | float) -> np.ndarray | float:
    x = np.clip(t, 0.0, 1.0)
    return np.where(x < 0.5, 4.0 * x * x * x, 1.0 - np.power(-2.0 * x + 2.0, 3.0) * 0.5)


def _ease_carbon_settle(t: np.ndarray | float) -> np.ndarray | float:
    x = np.clip(t, 0.0, 1.0)
    return 1.0 - np.power(1.0 - x, 3.2)


def rgb_to_hsv_vec(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    r = rgb[..., 0]
    g = rgb[..., 1]
    b = rgb[..., 2]
    cmax = np.maximum(np.maximum(r, g), b)
    cmin = np.minimum(np.minimum(r, g), b)
    delta = cmax - cmin
    sat = np.where(cmax > 1e-6, delta / np.maximum(cmax, 1e-6), 0.0)
    hue = np.zeros_like(cmax)
    m = delta > 1e-6
    mr = m & (cmax == r)
    mg = m & (cmax == g) & ~mr
    mb = m & ~mr & ~mg
    hue[mr] = (60.0 * ((g[mr] - b[mr]) / delta[mr])) % 360.0
    hue[mg] = 60.0 * (((b[mg] - r[mg]) / delta[mg]) + 2.0)
    hue[mb] = 60.0 * (((r[mb] - g[mb]) / delta[mb]) + 4.0)
    return hue, sat, cmax


_HSV_SECTOR_OFFSETS: Final[np.ndarray] = np.array([5.0, 3.0, 1.0], dtype=np.float32)


def hsv_to_rgb_vec(h: np.ndarray, s: np.ndarray, v: np.ndarray) -> np.ndarray:
    k = (_HSV_SECTOR_OFFSETS + (h[..., None] / 60.0)) % 6.0
    f = np.clip(np.minimum(k, 4.0 - k), 0.0, 1.0)
    return np.clip(v[..., None] * (1.0 - s[..., None] * f), 0.0, 1.0).astype(np.float32)


def enforce_eclipse_zero_forbidden_guard(rgb: np.ndarray) -> np.ndarray:
    """Strictly eliminates forbidden purple (260..325, S>0.22, V>0.15) and cyan (175..210, S>0.28, V>0.22)
    with full YUV420p 4:2:0 subsampling margin (`R > G => B <= G * 0.92` so Cb <= 0 on all warm pixels!).
    """
    h, s, v = rgb_to_hsv_vec(rgb)

    cool_band = (h >= 155.0) & (h <= 245.0) & (v > 0.07)
    s = np.where(cool_band, np.minimum(s, 0.11), s)
    h = np.where(cool_band & (h >= 170.0) & (h <= 215.0), 220.0, h)

    purp_band = (h > 245.0) & (h < 358.0) & (v > 0.07)
    warm_crimson = purp_band & (h >= 308.0) & (s > 0.16)
    cool_indigo = purp_band & ~warm_crimson
    h = np.where(warm_crimson, 4.5, h)
    s = np.where(warm_crimson, np.minimum(s, 0.86), s)
    h = np.where(cool_indigo, 220.0, h)
    s = np.where(cool_indigo, np.minimum(s, 0.08), s)

    out = hsv_to_rgb_vec(h, s, v)
    # Universal YUV420p anti-magenta invariant: wherever R > G (every warm pixel, shadow or highlight),
    # ensure B <= G * 0.92 so 4:2:0 block averaging NEVER creates R > B > G (hue 270..359)!
    warm_px = out[..., 0] > out[..., 1]
    out[..., 2] = np.where(warm_px, np.minimum(out[..., 2], out[..., 1] * 0.92), out[..., 2])
    return np.clip(out, 0.0, 1.0)


def _precompute_eclipse_sky_layer(
    width: int,
    height: int,
    *,
    cx_norm: float,
    cy_norm: float,
    radius_norm: float,
    dawn_mode: bool = False,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    yy = np.linspace(0.0, 1.0, height, dtype=np.float32)[:, None]
    xx = np.linspace(0.0, 1.0, width, dtype=np.float32)[None, :]
    aspect = float(width) / float(height)

    if not dawn_mode:
        top = np.array([0x12, 0x14, 0x17], dtype=np.float32) / 255.0
        hor = np.array([0x29, 0x2C, 0x31], dtype=np.float32) / 255.0
    else:
        top = np.array([0x1A, 0x1C, 0x20], dtype=np.float32) / 255.0
        hor = np.array([0x38, 0x3B, 0x41], dtype=np.float32) / 255.0

    t_grad = np.clip(yy / 0.62, 0.0, 1.0) ** 0.85
    sky_grad = top[None, None, :] * (1.0 - t_grad[..., None]) + hor[None, None, :] * t_grad[..., None]

    dx = (xx - cx_norm) * aspect
    dy = yy - cy_norm
    dist = np.sqrt(dx * dx + dy * dy)

    disc_mask = np.clip((radius_norm - dist) / 0.008, 0.0, 1.0)
    ring = np.exp(-((dist - radius_norm) / 0.011) ** 2)
    outer_halo = np.exp(-np.maximum(dist - radius_norm * 0.92, 0.0) / (0.14 if dawn_mode else 0.085))

    ang = math.radians(-38.0)
    jx = cx_norm + (radius_norm * math.cos(ang)) / aspect
    jy = cy_norm + radius_norm * math.sin(ang)
    jdist = np.sqrt(((xx - jx) * aspect) ** 2 + (yy - jy) ** 2)
    diamond = np.exp(-(jdist / (0.036 if dawn_mode else 0.025)) ** 2)
    ray_h = np.exp(-(np.abs(yy - jy) / 0.009) ** 2) * np.exp(-(np.abs((xx - jx) * aspect) / 0.11) ** 2)

    gold_core = np.array([0xFF, 0xFC, 0xE8], dtype=np.float32) / 255.0
    gold_warm = np.array([0xFF, 0xD4, 0x70], dtype=np.float32) / 255.0

    corona_rgb = (
        gold_warm[None, None, :] * (outer_halo[..., None] * (0.48 if dawn_mode else 0.24))
        + gold_core[None, None, :] * ((ring * (0.85 if dawn_mode else 0.68) + diamond * 0.95 + ray_h * 0.45)[..., None])
    )
    return sky_grad.astype(np.float32), corona_rgb.astype(np.float32), disc_mask.astype(np.float32)


# =============================================================================
# 2. Per-Video 3D Frame Transformation Pipelines
# =============================================================================

class FwwFrameTransformer:
    def __init__(self, width: int = 720, height: int = 404) -> None:
        self.width = width
        self.height = height
        self.sky_grad, self.corona_rgb, self.disc_mask = _precompute_eclipse_sky_layer(
            width, height, cx_norm=0.66, cy_norm=0.19, radius_norm=0.068, dawn_mode=False
        )
        yy = np.linspace(0.0, 1.0, height, dtype=np.float32)[:, None]
        self.sky_y_weight = np.clip((0.62 - yy) / 0.22, 0.0, 1.0)
        self.obsidian_bg = np.array([0x0D, 0x0E, 0x11], dtype=np.float32) / 255.0
        self.ivory_col = np.array([0xF5, 0xEF, 0xE0], dtype=np.float32) / 255.0
        self.gold_col = np.array([0xFF, 0xD4, 0x70], dtype=np.float32) / 255.0

    def transform_frame(self, frame_u8: np.ndarray, out_idx: int) -> np.ndarray:
        t_sec = out_idx / float(FPS)
        rgb = frame_u8.astype(np.float32) / 255.0

        credit_side = None
        for t0, t1, side in FWW_CREDIT_WINDOWS:
            if t0 <= t_sec <= t1:
                credit_side = side
                break
        orig_credit_patch = None
        if credit_side == "BL":
            orig_credit_patch = rgb[316:400, 12:272].copy()
        elif credit_side == "BR":
            orig_credit_patch = rgb[316:400, 448:708].copy()

        h, s, v = rgb_to_hsv_vec(rgb)
        luma = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]

        is_sky_hue = ((h >= 165.0) & (h <= 255.0) & (v > 0.34)) | (
            (s < 0.22) & (v > 0.54) & (rgb[..., 2] >= rgb[..., 0] * 0.94)
        )
        sky_mask = uniform_filter(np.clip(is_sky_hue.astype(np.float32) * self.sky_y_weight, 0.0, 1.0), size=(5, 5))
        sky_coverage = float(sky_mask[: int(self.height * 0.45)].mean())

        green_w = np.clip(1.0 - np.abs(h - 114.0) / 52.0, 0.0, 1.0) * np.clip((s - 0.12) / 0.20, 0.0, 1.0)
        char_v = np.clip(0.085 + 0.22 * (v ** 1.15), 0.06, 0.26)
        char_rgb = np.stack([char_v * 0.95, char_v * 0.98, char_v * 1.02], axis=-1)
        rgb = rgb * (1.0 - green_w[..., None] * 0.92) + char_rgb * (green_w[..., None] * 0.92)

        h2, s2, v2 = rgb_to_hsv_vec(rgb)
        cool_armor_or_water = (h2 >= 165.0) & (h2 <= 342.0) & (s2 > 0.15) & (1.0 - sky_mask > 0.35)
        if np.any(cool_armor_or_water):
            obs_v = np.clip(0.08 + 0.36 * v2, 0.06, 0.34)
            obs_rgb = np.stack([obs_v * 0.95, obs_v * 0.97, obs_v * 1.01], axis=-1)
            w_cool = cool_armor_or_water.astype(np.float32)[..., None]
            rgb = rgb * (1.0 - w_cool) + obs_rgb * w_cool

        warm_mask = ((h <= 64.0) | (h >= 342.0)) & (s > 0.22) & (v > 0.20) & (1.0 - sky_mask > 0.5)
        if np.any(warm_mask):
            fire_core = np.clip((v - 0.58) / 0.35, 0.0, 1.0)
            ember_mid = np.clip((v - 0.22) / 0.45, 0.0, 1.0) * (1.0 - fire_core * 0.6)
            crimson = np.array([0xEA, 0x3C, 0x1E], dtype=np.float32) / 255.0
            core = np.array([0xFF, 0xFC, 0xE8], dtype=np.float32) / 255.0
            warm_target = (
                rgb * 0.48
                + crimson[None, None, :] * (ember_mid[..., None] * 0.34)
                + self.gold_col[None, None, :] * (fire_core[..., None] * 0.32)
                + core[None, None, :] * ((fire_core ** 2)[..., None] * 0.20)
            )
            wm = warm_mask.astype(np.float32)[..., None]
            rgb = np.clip(rgb * (1.0 - wm * 0.72) + warm_target * (wm * 0.72), 0.0, 1.0)

        if sky_coverage > 0.005:
            cloud_mod = np.clip(0.82 + 0.32 * (luma - 0.55), 0.72, 1.15)[..., None]
            eclipsed_sky = self.sky_grad * cloud_mod
            corona_vis = np.clip((sky_coverage - 0.03) / 0.12, 0.0, 1.0)
            if corona_vis > 0.01:
                pulse = 0.94 + 0.06 * math.sin(t_sec * 1.1)
                eclipsed_sky = eclipsed_sky * (1.0 - self.disc_mask[..., None] * corona_vis) + self.obsidian_bg[
                    None, None, :
                ] * (self.disc_mask[..., None] * corona_vis)
                eclipsed_sky = np.clip(eclipsed_sky + self.corona_rgb * (corona_vis * pulse), 0.0, 1.0)
            sm = sky_mask[..., None]
            rgb = rgb * (1.0 - sm) + eclipsed_sky * sm

        rgb = np.clip(0.025 + (rgb ** 1.08) * 0.94, 0.0, 1.0)

        if orig_credit_patch is not None:
            x0, x1 = (12, 272) if credit_side == "BL" else (448, 708)
            y0, y1 = 316, 400
            bg_patch = rgb[y0:y1, x0:x1]
            pr, pb = orig_credit_patch[..., 0], orig_credit_patch[..., 2]
            local_med = uniform_filter(pr, size=15)
            glyph_strength = np.clip((pr - local_med - 0.035) / 0.22, 0.0, 1.0) * np.clip(
                ((pr - pb) - 0.06) / 0.18, 0.0, 1.0
            )
            if float(glyph_strength.max()) > 0.08:
                halo = np.clip(uniform_filter(glyph_strength, size=9) * 2.6, 0.0, 0.78)[..., None]
                cushioned = bg_patch * (1.0 - halo) + self.obsidian_bg[None, None, :] * halo
                yy_local = np.linspace(0.0, 1.0, y1 - y0, dtype=np.float32)[:, None, None]
                line_mix = np.clip((yy_local - 0.36) / 0.18, 0.0, 1.0)
                text_col = self.gold_col[None, None, :] * (1.0 - line_mix) + self.ivory_col[None, None, :] * line_mix
                gs = np.clip(glyph_strength * 1.35, 0.0, 1.0)[..., None]
                rgb[y0:y1, x0:x1] = np.clip(cushioned * (1.0 - gs) + text_col * gs, 0.0, 1.0)

        if t_sec < 0.5:
            a = float(_ease_carbon_settle(t_sec / 0.5))
            rgb = self.obsidian_bg[None, None, :] * (1.0 - a) + rgb * a
        elif t_sec > 92.0:
            a = float(1.0 - _ease_corona_sweep((t_sec - 92.0) / 4.0))
            rgb = self.obsidian_bg[None, None, :] * (1.0 - a) + rgb * a

        rgb = enforce_eclipse_zero_forbidden_guard(rgb)
        return np.clip(np.round(rgb * 255.0), 0, 255).astype(np.uint8)


class LastMapFrameTransformer:
    def __init__(self, width: int = 720, height: int = 404) -> None:
        self.width = width
        self.height = height
        self.close_black = np.array([0x08, 0x09, 0x0B], dtype=np.float32) / 255.0
        yy = np.linspace(-1.0, 1.0, height, dtype=np.float32)[:, None]
        xx = np.linspace(-1.0, 1.0, width, dtype=np.float32)[None, :]
        self.rad = np.sqrt((xx * (width / height)) ** 2 + yy ** 2)

    def transform_frame(self, frame_u8: np.ndarray, out_idx: int) -> np.ndarray:
        t_sec = out_idx / float(FPS)
        rgb = frame_u8.astype(np.float32) / 255.0

        if out_idx >= 259:
            return np.clip(np.round(np.broadcast_to(self.close_black, rgb.shape) * 255.0), 0, 255).astype(np.uint8)

        h, s, v = rgb_to_hsv_vec(rgb)

        brick_mask = (h >= 8.0) & (h <= 34.0) & (s > 0.25)
        throne_phase = float(np.clip((t_sec - 2.2) / 3.2, 0.0, 1.0))
        basalt_v = np.clip(v * (0.52 + 0.14 * throne_phase), 0.03, 0.36)
        basalt_rgb = np.stack([basalt_v * 1.04, basalt_v * 0.97, basalt_v * 0.90], axis=-1)
        bm = brick_mask.astype(np.float32)[..., None] * 0.78
        rgb = rgb * (1.0 - bm) + basalt_rgb * bm

        armor_mask = (h >= 180.0) & (h <= 345.0) & (s > 0.12) & (v > 0.07)
        yellow_spike_mask = (h >= 35.0) & (h <= 84.0) & (s > 0.28) & (v > 0.26)

        armor_dilated = binary_dilation(armor_mask, iterations=3)
        armor_seam_mask = (armor_dilated & ~armor_mask & (v > 0.20)) | (armor_dilated & yellow_spike_mask)

        if np.any(armor_mask):
            spec = np.clip((v - 0.42) / 0.48, 0.0, 1.0) ** 1.6
            obs_base = np.array([0x17, 0x18, 0x1A], dtype=np.float32) / 255.0
            obs_hi = np.array([0x36, 0x37, 0x39], dtype=np.float32) / 255.0
            metal_rgb = obs_base[None, None, :] * (0.65 + 0.55 * v[..., None]) + obs_hi[None, None, :] * (
                spec[..., None] * 0.55
            )
            am = armor_mask.astype(np.float32)[..., None]
            rgb = rgb * (1.0 - am) + metal_rgb * am

        magma_region = yellow_spike_mask | armor_seam_mask
        if np.any(magma_region):
            pulse = 0.78 + 0.22 * math.sin(t_sec * 6.5) + 0.25 * throne_phase
            heat = np.clip(v * pulse * 1.15, 0.0, 1.25)
            deep_magma = np.array([0x9E, 0x18, 0x0B], dtype=np.float32) / 255.0
            bright_magma = np.array([0xFF, 0x28, 0x16], dtype=np.float32) / 255.0
            gold_core = np.array([0xFF, 0xD4, 0x70], dtype=np.float32) / 255.0
            t_mid = np.clip(heat / 0.72, 0.0, 1.0)[..., None]
            t_hot = np.clip((heat - 0.72) / 0.45, 0.0, 1.0)[..., None]
            magma_rgb = deep_magma[None, None, :] * (1.0 - t_mid) + bright_magma[None, None, :] * t_mid
            magma_rgb = magma_rgb * (1.0 - t_hot * 0.78) + gold_core[None, None, :] * (t_hot * 0.78)

            mm = magma_region.astype(np.float32)
            glow = uniform_filter(mm, size=7)[..., None] * (0.36 + 0.20 * throne_phase)
            rgb = np.clip(
                rgb * (1.0 - mm[..., None]) + magma_rgb * mm[..., None] + bright_magma[None, None, :] * glow,
                0.0,
                1.0,
            )

        if out_idx >= 252:
            u = (out_idx - 252) / 7.0
            sweep = float(_ease_corona_sweep(min(u, 1.0)))
            ring_r = max(0.08, 0.95 * (1.0 - sweep))
            vac_ring = np.exp(-((self.rad - ring_r) / 0.07) ** 2) * (1.0 - sweep) * 0.65
            rim_col = np.array([0xFF, 0xD4, 0x70], dtype=np.float32) / 255.0
            rgb = np.clip(
                rgb * (1.0 - sweep)
                + self.close_black[None, None, :] * sweep
                + rim_col[None, None, :] * vac_ring[..., None],
                0.0,
                1.0,
            )

        rgb = enforce_eclipse_zero_forbidden_guard(rgb)
        return np.clip(np.round(rgb * 255.0), 0, 255).astype(np.uint8)


class LastGameFrameTransformer:
    def __init__(self, width: int = 720, height: int = 404) -> None:
        self.width = width
        self.height = height
        self.sky_grad, self.corona_rgb, self.disc_mask = _precompute_eclipse_sky_layer(
            width, height, cx_norm=0.58, cy_norm=0.22, radius_norm=0.072, dawn_mode=True
        )
        yy = np.linspace(0.0, 1.0, height, dtype=np.float32)[:, None]
        self.sky_y_weight = np.clip((0.60 - yy) / 0.22, 0.0, 1.0)
        self.obsidian_bg = np.array([0x0D, 0x0E, 0x10], dtype=np.float32) / 255.0
        self.ivory_col = np.array([0xF5, 0xEF, 0xE0], dtype=np.float32) / 255.0
        self.gold_col = np.array([0xFF, 0xD4, 0x70], dtype=np.float32) / 255.0
        self.core_col = np.array([0xFF, 0xFC, 0xE8], dtype=np.float32) / 255.0

    def transform_frame(self, frame_u8: np.ndarray, out_idx: int) -> np.ndarray:
        t_sec = out_idx / float(FPS)
        rgb = frame_u8.astype(np.float32) / 255.0

        if t_sec >= 86.0:
            out = np.broadcast_to(self.obsidian_bg, rgb.shape).copy()
            return np.clip(np.round(out * 255.0), 0, 255).astype(np.uint8)

        if 42.0 <= t_sec < 47.0:
            luma = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
            glyph = np.clip((luma - 0.04) / 0.42, 0.0, 1.0)
            out = (
                self.obsidian_bg[None, None, :] * (1.0 - glyph[..., None])
                + (self.gold_col[None, None, :] * 0.65 + self.ivory_col[None, None, :] * 0.35)
                * (glyph[..., None] ** 0.85)
            )
            out = enforce_eclipse_zero_forbidden_guard(out)
            return np.clip(np.round(out * 255.0), 0, 255).astype(np.uint8)

        if 47.0 <= t_sec < 86.0:
            h, s, v = rgb_to_hsv_vec(rgb)
            is_text = (s < 0.16) & (v > 0.18)
            is_bg = v <= 0.035

            green_u = (h >= 68.0) & (h <= 168.0) & (s > 0.18) & ~is_text
            if np.any(green_u):
                cv = np.clip(0.10 + 0.34 * v, 0.06, 0.36)
                char_u = np.stack([cv * 0.98, cv * 0.96, cv * 0.90], axis=-1)
                gm = green_u.astype(np.float32)[..., None] * 0.85
                rgb = rgb * (1.0 - gm) + char_u * gm

            purp_or_cyan_u = (h >= 168.0) & (h <= 345.0) & (s > 0.14) & ~is_text
            if np.any(purp_or_cyan_u):
                hot = np.clip((v - 0.42) / 0.40, 0.0, 1.0)[..., None]
                obs = np.array([0x19, 0x18, 0x1A], dtype=np.float32) / 255.0
                ember = np.array([0xEA, 0x3C, 0x1E], dtype=np.float32) / 255.0
                recol = obs[None, None, :] * (0.6 + 0.7 * v[..., None]) * (1.0 - hot) + (
                    ember[None, None, :] * 0.65 + self.gold_col[None, None, :] * 0.35
                ) * hot
                pm = purp_or_cyan_u.astype(np.float32)[..., None]
                rgb = rgb * (1.0 - pm) + recol * pm

            if np.any(is_text):
                yy_px = np.arange(self.height, dtype=np.float32)[:, None]
                role_to_name = np.clip((yy_px - 193.0) / 10.0, 0.0, 1.0)[..., None]
                txt_col = self.gold_col[None, None, :] * (1.0 - role_to_name) + self.ivory_col[None, None, :] * role_to_name
                tv = np.clip((v - 0.08) / 0.68, 0.0, 1.0)[..., None]
                tm = is_text.astype(np.float32)[..., None]
                rgb = rgb * (1.0 - tm) + (self.obsidian_bg[None, None, :] * (1.0 - tv) + txt_col * tv) * tm

            bg_m = is_bg.astype(np.float32)[..., None]
            rgb = rgb * (1.0 - bg_m) + self.obsidian_bg[None, None, :] * bg_m

            if t_sec > 85.0:
                a = float(1.0 - _ease_carbon_settle((t_sec - 85.0) / 1.0))
                rgb = self.obsidian_bg[None, None, :] * (1.0 - a) + rgb * a

            rgb = enforce_eclipse_zero_forbidden_guard(rgb)
            return np.clip(np.round(rgb * 255.0), 0, 255).astype(np.uint8)

        h, s, v = rgb_to_hsv_vec(rgb)
        luma = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]

        if t_sec < 12.0:
            armor = (h >= 180.0) & (h <= 345.0) & (s > 0.12)
            spikes = (h >= 36.0) & (h <= 80.0) & (s > 0.30) & (v > 0.28)
            cool_factor = float(np.clip(1.0 - t_sec / 11.5, 0.15, 1.0))
            if np.any(armor):
                obs = np.stack([v * 0.24, v * 0.24, v * 0.25], axis=-1)
                am = armor.astype(np.float32)[..., None]
                rgb = rgb * (1.0 - am) + obs * am
            if np.any(spikes):
                ember = (np.array([0x9E, 0x1A, 0x0C], dtype=np.float32) / 255.0) * (0.5 + 0.5 * cool_factor) + (
                    self.gold_col * (0.35 * cool_factor)
                )
                sm = spikes.astype(np.float32)[..., None]
                rgb = rgb * (1.0 - sm) + ember[None, None, :] * sm
            if t_sec < 0.6:
                a = float(_ease_carbon_settle(t_sec / 0.6))
                rgb = self.obsidian_bg[None, None, :] * (1.0 - a) + rgb * a
            elif t_sec > 11.2:
                a = float(1.0 - _ease_carbon_settle((t_sec - 11.2) / 0.8))
                rgb = self.obsidian_bg[None, None, :] * (1.0 - a) + rgb * a
            rgb = enforce_eclipse_zero_forbidden_guard(rgb)
            return np.clip(np.round(rgb * 255.0), 0, 255).astype(np.uint8)

        is_sky = ((h >= 165.0) & (h <= 255.0) & (v > 0.42)) | (
            (s < 0.24) & (v > 0.62) & (rgb[..., 2] >= rgb[..., 0] * 0.93)
        )
        sky_mask = uniform_filter(np.clip(is_sky.astype(np.float32) * self.sky_y_weight, 0.0, 1.0), size=(5, 5))
        sky_cov = float(sky_mask[: int(self.height * 0.45)].mean())

        golem_cyan = (h >= 165.0) & (h <= 258.0) & (s > 0.18) & (v > 0.16) & (1.0 - sky_mask > 0.45)
        if np.any(golem_cyan):
            glow_t = np.clip((v - 0.25) / 0.55, 0.0, 1.0)[..., None]
            life_ember = self.gold_col[None, None, :] * (1.0 - glow_t) + self.core_col[None, None, :] * glow_t
            bronze_char = np.stack([v * 0.42, v * 0.36, v * 0.28], axis=-1)
            core_weight = np.clip((s * v - 0.10) / 0.28, 0.0, 1.0)[..., None]
            target_c = bronze_char * (1.0 - core_weight) + life_ember * core_weight
            cm = golem_cyan.astype(np.float32)[..., None]
            rgb = rgb * (1.0 - cm) + target_c * cm

        purp_flora = (h > 258.0) & (h <= 345.0) & (s > 0.14)
        if np.any(purp_flora):
            amber_bud = np.stack(
                [np.clip(v * 0.95, 0.0, 1.0), np.clip(v * 0.48, 0.0, 1.0), np.clip(v * 0.22, 0.0, 1.0)], axis=-1
            )
            pfm = purp_flora.astype(np.float32)[..., None]
            rgb = rgb * (1.0 - pfm) + amber_bud * pfm

        green_w = (
            np.clip(1.0 - np.abs(h - 108.0) / 50.0, 0.0, 1.0)
            * np.clip((s - 0.12) / 0.22, 0.0, 1.0)
            * (1.0 - sky_mask)
        )
        dawn_ash_v = np.clip(0.10 + 0.28 * (v ** 1.05), 0.07, 0.34)
        dawn_ash = np.stack([dawn_ash_v * 1.02, dawn_ash_v * 1.00, dawn_ash_v * 0.96], axis=-1)
        rgb = rgb * (1.0 - green_w[..., None] * 0.86) + dawn_ash * (green_w[..., None] * 0.86)

        if sky_cov > 0.005:
            cloud_detail = np.clip(0.80 + 0.35 * (luma - 0.65), 0.72, 1.12)[..., None]
            dawn_sky = self.sky_grad * cloud_detail
            corona_vis = np.clip((sky_cov - 0.02) / 0.10, 0.0, 1.0)
            if corona_vis > 0.01:
                dawn_progress = float(np.clip((t_sec - 12.0) / 26.0, 0.0, 1.0))
                dawn_sky = dawn_sky * (1.0 - self.disc_mask[..., None] * corona_vis * 0.88) + self.obsidian_bg[
                    None, None, :
                ] * (self.disc_mask[..., None] * corona_vis * 0.88)
                dawn_sky = np.clip(dawn_sky + self.corona_rgb * (corona_vis * (0.85 + 0.30 * dawn_progress)), 0.0, 1.0)
            sm = sky_mask[..., None]
            rgb = rgb * (1.0 - sm) + dawn_sky * sm

        rgb = np.clip(rgb * np.array([1.03, 0.99, 0.92], dtype=np.float32)[None, None, :], 0.0, 1.0)

        if 12.0 <= t_sec < 12.7:
            a = float(_ease_carbon_settle((t_sec - 12.0) / 0.7))
            rgb = self.obsidian_bg[None, None, :] * (1.0 - a) + rgb * a
        elif 41.2 <= t_sec < 42.0:
            a = float(1.0 - _ease_carbon_settle((t_sec - 41.2) / 0.8))
            rgb = self.obsidian_bg[None, None, :] * (1.0 - a) + rgb * a

        rgb = enforce_eclipse_zero_forbidden_guard(rgb)
        return np.clip(np.round(rgb * 255.0), 0, 255).astype(np.uint8)


def render_demovid_frames(width: int = 320, height: int = 240, num_frames: int = 48) -> bytes:
    yy = np.linspace(-1.0, 1.0, height, dtype=np.float32)[:, None]
    xx = np.linspace(-1.0, 1.0, width, dtype=np.float32)[None, :] * (width / float(height))
    dist = np.sqrt(xx * xx + yy * yy)

    bg = np.array([0x0D, 0x0E, 0x10], dtype=np.float32) / 255.0
    silver = np.array([0xCE, 0xD1, 0xD6], dtype=np.float32) / 255.0
    gold = np.array([0xFF, 0xD4, 0x70], dtype=np.float32) / 255.0
    core = np.array([0xFF, 0xFC, 0xE8], dtype=np.float32) / 255.0

    r0 = 0.30
    disc = np.clip((r0 - dist) / 0.016, 0.0, 1.0)
    ring = np.exp(-((dist - r0) / 0.022) ** 2)
    halo = np.exp(-np.maximum(dist - r0 * 0.90, 0.0) / 0.16)

    out_chunks: list[bytes] = []
    for i in range(num_frames):
        u = i / float(num_frames - 1)
        env_in = float(_ease_corona_sweep(min(u / 0.32, 1.0)))
        env_out = float(1.0 - _ease_corona_sweep(max((u - 0.68) / 0.32, 0.0)))
        env = env_in * env_out

        ang = math.radians(-55.0 + 30.0 * float(_ease_corona_sweep(u)))
        jx = r0 * math.cos(ang)
        jy = r0 * math.sin(ang)
        jdist = np.sqrt((xx - jx) ** 2 + (yy - jy) ** 2)
        diamond = np.exp(-(jdist / 0.065) ** 2)
        flare_h = np.exp(-(np.abs(yy - jy) / 0.018) ** 2) * np.exp(-(np.abs(xx - jx) / 0.24) ** 2)

        rgb = bg[None, None, :] + (
            silver[None, None, :] * (halo[..., None] * 0.18 * env)
            + gold[None, None, :] * ((ring * 0.68 + halo * 0.22)[..., None] * env)
            + core[None, None, :] * ((diamond * 0.92 + flare_h * 0.42)[..., None] * env)
        )
        inner_keep = disc[..., None] * (1.0 - diamond[..., None] * 0.55)
        rgb = rgb * (1.0 - inner_keep) + bg[None, None, :] * inner_keep
        rgb = enforce_eclipse_zero_forbidden_guard(np.clip(rgb, 0.0, 1.0))
        out_chunks.append(np.clip(np.round(rgb * 255.0), 0, 255).astype(np.uint8).tobytes())
    return b"".join(out_chunks)


# =============================================================================
# 3. Timeline Frame Mapping Tables (`Fww.mp4` & `LastGameVideo.mp4`)
# =============================================================================

def build_fww_source_frame_map(total_source_frames: int) -> np.ndarray:
    idx = np.zeros(2304, dtype=np.int32)
    idx[:924] = np.arange(924, dtype=np.int32)
    max_src = min(total_source_frames - 1, 2690)
    segments = (
        (924, 984, 924, 1000),
        (984, 1212, 1001, 1291),
        (1212, 1584, 1292, 1770),
        (1584, 2040, 1771, 2363),
        (2040, 2112, 2364, 2435),
        (2112, 2304, 2436, max_src),
    )
    for o0, o1, s0, s1 in segments:
        s0_c = min(s0, max_src)
        s1_c = min(max(s1, s0_c), max_src)
        idx[o0:o1] = np.round(np.linspace(s0_c, s1_c, o1 - o0, endpoint=False)).astype(np.int32)
    return idx


def build_lastgame_source_frame_map(total_source_frames: int) -> np.ndarray:
    max_src = total_source_frames - 1
    idx = np.zeros(2160, dtype=np.int32)
    segments = (
        (0, 288, 12, 380),
        (288, 528, 576, 988),
        (528, 768, 1330, 1624),
        (768, 1008, 1710, 2160),
        (1008, 1128, 2814, 2934),
        (1128, 2064, 2966, min(3978, max_src)),
        (2064, 2160, min(3979, max_src), min(3979, max_src)),
    )
    for o0, o1, s0, s1 in segments:
        s0_c = min(s0, max_src)
        s1_c = min(max(s1, s0_c), max_src)
        idx[o0:o1] = np.round(np.linspace(s0_c, s1_c, o1 - o0, endpoint=False)).astype(np.int32)
    return idx


# =============================================================================
# 4. Deterministic D-Minor Eclipse Stereo Audio Synthesis (`44100 Hz`, `2ch`)
# =============================================================================

def _one_pole_lowpass(sig: np.ndarray, cutoff_hz: float, sr: int = SAMPLE_RATE) -> np.ndarray:
    n = sig.shape[0]
    freqs = np.fft.rfftfreq(n, d=1.0 / sr)
    h = 1.0 / np.sqrt(1.0 + (freqs / max(cutoff_hz, 20.0)) ** 4)
    if sig.ndim == 1:
        return np.fft.irfft(np.fft.rfft(sig) * h, n=n).astype(np.float32)
    out = np.empty_like(sig, dtype=np.float32)
    for ch in range(sig.shape[1]):
        out[:, ch] = np.fft.irfft(np.fft.rfft(sig[:, ch]) * h, n=n).astype(np.float32)
    return out


def _bowed_string_voice(t: np.ndarray, freq: float, detune_cents: float = 4.0) -> tuple[np.ndarray, np.ndarray]:
    ratio = 2.0 ** (detune_cents / 1200.0)
    f_l = freq / ratio
    f_r = freq * ratio
    vib = 0.0022 * np.sin(2.0 * math.pi * 4.6 * t)
    sig_l = np.zeros_like(t, dtype=np.float32)
    sig_r = np.zeros_like(t, dtype=np.float32)
    for k, amp in ((1, 1.00), (2, 0.48), (3, 0.28), (4, 0.14), (5, 0.07)):
        sig_l += amp * np.sin(2.0 * math.pi * (f_l * k) * t + k * vib + 0.17 * k)
        sig_r += amp * np.sin(2.0 * math.pi * (f_r * k) * t - k * vib + 0.53 * k)
    return sig_l, sig_r


def synthesize_fww_audio() -> np.ndarray:
    n = int(round(96.0 * SAMPLE_RATE))
    t = np.arange(n, dtype=np.float32) / float(SAMPLE_RATE)
    rng = np.random.default_rng(6001)

    white_l = rng.standard_normal(n, dtype=np.float32)
    white_r = rng.standard_normal(n, dtype=np.float32)
    wind = _one_pole_lowpass(np.stack([white_l, white_r], axis=1), 520.0)
    wind_pan = 0.5 + 0.32 * np.sin(2.0 * math.pi * 0.08 * t)
    wind[:, 0] *= 0.14 * (0.65 + 0.5 * wind_pan)
    wind[:, 1] *= 0.14 * (1.15 - 0.5 * wind_pan)

    prog_freqs = (
        (73.42, 146.83, 220.00, 293.66, 349.23),
        (58.27, 116.54, 174.61, 233.08, 349.23),
        (49.00, 98.00, 196.00, 293.66, 392.00),
        (55.00, 110.00, 164.81, 220.00, 329.63),
    )
    strings_l = np.zeros(n, dtype=np.float32)
    strings_r = np.zeros(n, dtype=np.float32)

    win_sec = 8.0
    for w_idx in range(12):
        t0 = w_idx * win_sec
        t1 = min(96.0, (w_idx + 1) * win_sec + 1.2)
        i0 = int(t0 * SAMPLE_RATE)
        i1 = int(t1 * SAMPLE_RATE)
        tw = t[i0:i1]
        env = np.ones_like(tw)
        fade_n = min(int(1.2 * SAMPLE_RATE), len(tw) // 3)
        if w_idx > 0 and fade_n > 0:
            env[:fade_n] = 0.5 - 0.5 * np.cos(np.linspace(0.0, math.pi, fade_n, dtype=np.float32))
        if i1 < n and fade_n > 0:
            env[-fade_n:] = 0.5 + 0.5 * np.cos(np.linspace(0.0, math.pi, fade_n, dtype=np.float32))

        chord = prog_freqs[w_idx % len(prog_freqs)]
        intensity = 0.42 if t0 < 38.0 else (0.68 if t0 < 58.0 else 0.88)
        for v_i, f_hz in enumerate(chord):
            sl, sr_v = _bowed_string_voice(tw, f_hz, detune_cents=3.5 + v_i * 1.2)
            pan = 0.30 + 0.10 * v_i
            strings_l[i0:i1] += sl * env * intensity * (1.0 - pan * 0.45) * 0.13
            strings_r[i0:i1] += sr_v * env * intensity * (0.55 + pan * 0.45) * 0.13

    strings = _one_pole_lowpass(np.stack([strings_l, strings_r], axis=1), 2400.0)

    drums = np.zeros((n, 2), dtype=np.float32)
    cur_t = 0.8
    beat_idx = 0
    while cur_t < 91.8:
        bpm = 68.0 + 40.0 * float(np.clip((cur_t - 36.0) / 28.0, 0.0, 1.0))
        beat_dur = 60.0 / bpm
        if cur_t >= 16.0 or (beat_idx % 2 == 0):
            bi = int(cur_t * SAMPLE_RATE)
            blen = min(int(0.36 * SAMPLE_RATE), n - bi)
            if blen > 64:
                bt = np.arange(blen, dtype=np.float32) / float(SAMPLE_RATE)
                is_down = beat_idx % 4 == 0
                f_drop = (92.0 if is_down else 128.0) * np.exp(-bt * 16.0) + (46.0 if is_down else 68.0)
                thud = np.sin(2.0 * math.pi * np.cumsum(f_drop) / float(SAMPLE_RATE)) * np.exp(
                    -bt * (8.5 if is_down else 13.0)
                )
                wood_click = rng.standard_normal(blen, dtype=np.float32) * np.exp(-bt * 55.0) * 0.28
                amp = (0.36 if is_down else 0.19) * (0.48 if cur_t < 38.5 else 0.92)
                pan_d = 0.0 if is_down else (0.18 if (beat_idx % 2 == 1) else -0.18)
                hit = (thud + wood_click).astype(np.float32) * amp
                drums[bi : bi + blen, 0] += hit * (1.0 - max(0.0, pan_d))
                drums[bi : bi + blen, 1] += hit * (1.0 + min(0.0, pan_d))
        cur_t += beat_dur * (0.5 if cur_t > 64.0 else 1.0)
        beat_idx += 1

    drums = _one_pole_lowpass(drums, 1800.0)

    ember = np.zeros((n, 2), dtype=np.float32)
    for ct in rng.uniform(3.0, 91.0, size=190):
        if 23.0 < ct < 54.0:
            continue
        ci = int(ct * SAMPLE_RATE)
        clen = min(int(0.035 * SAMPLE_RATE), n - ci)
        if clen > 16:
            et = np.arange(clen, dtype=np.float32) / float(SAMPLE_RATE)
            pop = rng.standard_normal(clen, dtype=np.float32) * np.exp(-et * 140.0) * 0.09
            p_side = float(rng.uniform(0.25, 0.75))
            ember[ci : ci + clen, 0] += pop * p_side
            ember[ci : ci + clen, 1] += pop * (1.0 - p_side)

    mix = wind + strings + drums + ember
    fi_n = int(0.55 * SAMPLE_RATE)
    fo_n = int(4.0 * SAMPLE_RATE)
    mix[:fi_n] *= (0.5 - 0.5 * np.cos(np.linspace(0.0, math.pi, fi_n, dtype=np.float32)))[:, None]
    mix[-fo_n:] *= (0.5 + 0.5 * np.cos(np.linspace(0.0, math.pi, fo_n, dtype=np.float32)))[:, None]
    mix[-64:] = 0.0

    peak = float(np.max(np.abs(mix)))
    if peak > 1e-6:
        target_lin = 10.0 ** (-2.3 / 20.0)
        mix = np.tanh(mix / peak * 1.15) / math.tanh(1.15) * target_lin
        mix[-64:] = 0.0
    return mix.astype(np.float32)


def synthesize_lastmap_audio(crest_target_dbfs: float = -1.18) -> np.ndarray:
    """`LastMapVideo.mp4` (`11.000s`, `485,100` samples):
    - `0.000..10.500s`: Basalt throne shattering & deep D1/D2 boss awakening rumble.
    - `10.500..11.000s` (Frames `252..263`): D-minor (`D2-A2-D3-F3`) reverse-riser vacuum swell climbing
      from exact `-24.0 dBFS` up to `~ -1.08 dBFS` (`<= -1.0 dBFS` True Peak post-AAC!) and ending at exact zero-crossing!
    """
    n = int(round(11.0 * SAMPLE_RATE))
    riser_start = int(round(10.5 * SAMPLE_RATE))
    t = np.arange(n, dtype=np.float32) / float(SAMPLE_RATE)
    rng = np.random.default_rng(6035)

    n_a = riser_start
    ta = t[:n_a]
    sub_d1 = np.sin(2.0 * math.pi * 36.71 * ta) * 0.34 + np.sin(2.0 * math.pi * 73.42 * ta) * 0.26
    growl_l, growl_r = _bowed_string_voice(ta, 73.42, detune_cents=7.0)
    fifth_l, fifth_r = _bowed_string_voice(ta, 110.00, detune_cents=5.0)
    rumble_noise = _one_pole_lowpass(
        np.stack([rng.standard_normal(n_a, dtype=np.float32), rng.standard_normal(n_a, dtype=np.float32)], axis=1),
        380.0,
    )

    impacts = np.zeros((n_a, 2), dtype=np.float32)
    for imp_t, imp_gain in ((0.18, 0.55), (1.35, 0.48), (2.55, 0.65), (4.20, 0.52), (6.71, 0.72)):
        ii = int(imp_t * SAMPLE_RATE)
        ilen = min(int(0.55 * SAMPLE_RATE), n_a - ii)
        it = np.arange(ilen, dtype=np.float32) / float(SAMPLE_RATE)
        boom_f = 115.0 * np.exp(-it * 12.0) + 38.0
        boom = np.sin(2.0 * math.pi * np.cumsum(boom_f) / float(SAMPLE_RATE)) * np.exp(-it * 6.5)
        debris = (
            _one_pole_lowpass(rng.standard_normal((ilen, 2), dtype=np.float32), 1600.0)
            * np.exp(-it[:, None] * 11.0)
            * 0.45
        )
        impacts[ii : ii + ilen, 0] += (boom * 0.65 + debris[:, 0]) * imp_gain
        impacts[ii : ii + ilen, 1] += (boom * 0.65 + debris[:, 1]) * imp_gain

    env_a = np.clip(ta / 0.12, 0.0, 1.0) * (0.52 + 0.35 * np.clip((ta - 2.5) / 5.0, 0.0, 1.0))
    part_a = np.empty((n_a, 2), dtype=np.float32)
    part_a[:, 0] = (sub_d1 + growl_l * 0.22 + fifth_l * 0.14 + rumble_noise[:, 0] * 0.24) * env_a + impacts[:, 0]
    part_a[:, 1] = (sub_d1 + growl_r * 0.22 + fifth_r * 0.14 + rumble_noise[:, 1] * 0.24) * env_a + impacts[:, 1]

    peak_a = float(np.max(np.abs(part_a)))
    if peak_a > 1e-6:
        part_a = part_a / peak_a * (10.0 ** (-5.5 / 20.0))
    taper_n = int(0.24 * SAMPLE_RATE)
    floor_24_lin = 10.0 ** (-24.0 / 20.0)
    part_a[-taper_n:] *= np.linspace(1.0, 0.10, taper_n, dtype=np.float32)[:, None]

    # Part B: 10.500 .. 11.000s (22,050 samples = Frames 252..263)
    n_b = n - riser_start
    tb = np.arange(n_b, dtype=np.float32) / float(SAMPLE_RATE)
    u = tb / 0.500

    dm_freqs = (
        (73.42, 1.00, 0.00),
        (110.00, 0.78, 0.20),
        (146.83, 0.72, -0.20),
        (174.61, 0.64, 0.28),
        (293.66, 0.34, -0.30),
    )
    chord_l = np.zeros(n_b, dtype=np.float32)
    chord_r = np.zeros(n_b, dtype=np.float32)
    sweep_pull = 1.0 + 0.012 * (u ** 2)
    for f_hz, weight, pan in dm_freqs:
        inst_f = f_hz * sweep_pull
        phase = 2.0 * math.pi * np.cumsum(inst_f) / float(SAMPLE_RATE)
        wave_l = np.sin(phase) + 0.18 * np.sin(2.0 * phase + 0.25)
        wave_r = np.sin(phase + 0.16 * pan) + 0.18 * np.sin(2.0 * phase - 0.25)
        chord_l += wave_l.astype(np.float32) * weight * (1.0 - max(0.0, pan) * 0.4)
        chord_r += wave_r.astype(np.float32) * weight * (1.0 + min(0.0, pan) * 0.4)

    whoosh = _one_pole_lowpass(
        np.stack([rng.standard_normal(n_b, dtype=np.float32), rng.standard_normal(n_b, dtype=np.float32)], axis=1),
        1900.0,
    )
    raw_b = np.stack([chord_l, chord_r], axis=1)
    raw_b = raw_b / max(float(np.max(np.abs(raw_b))), 1e-6)
    whoosh = whoosh / max(float(np.max(np.abs(whoosh))), 1e-6)
    carrier = raw_b * 0.90 + whoosh * (0.10 * (u[:, None] ** 1.6))

    db_curve = -24.0 + (crest_target_dbfs - (-24.0)) * (u ** 1.35)
    amp_env = (10.0 ** (db_curve / 20.0)).astype(np.float32)

    zc_samples = int(0.012 * SAMPLE_RATE)
    silence_tail = int(0.0025 * SAMPLE_RATE)
    zc_taper = 0.5 + 0.5 * np.cos(np.linspace(0.0, math.pi, zc_samples, dtype=np.float32))
    amp_env[-(zc_samples + silence_tail) : -silence_tail] *= zc_taper
    amp_env[-silence_tail:] = 0.0

    part_b = carrier * amp_env[:, None]
    # Exact two-point envelope calibration: pin start 35ms peak to -24.0 dBFS and crest peak to `crest_target_dbfs`!
    cur_head_pk = max(float(np.max(np.abs(part_b[: int(0.035 * SAMPLE_RATE)]))), 1e-7)
    cur_crest_pk = max(float(np.max(np.abs(part_b[int(0.30 * SAMPLE_RATE) :]))), 1e-7)
    g0 = floor_24_lin / cur_head_pk
    g1 = (10.0 ** (crest_target_dbfs / 20.0)) / cur_crest_pk
    gain_ramp = g0 * ((g1 / g0) ** np.clip(u / 0.94, 0.0, 1.0))
    part_b = part_b * gain_ramp[:, None]
    part_b[-silence_tail:] = 0.0

    stitch = 352
    w_s = np.linspace(0.0, 1.0, stitch, dtype=np.float32)[:, None]
    part_a[-stitch:] = part_a[-stitch:] * (1.0 - w_s) + part_b[:stitch] * w_s

    mix = np.vstack([part_a, part_b]).astype(np.float32)
    mix[-silence_tail:] = 0.0
    return mix


def synthesize_lastgame_audio() -> np.ndarray:
    n = int(round(90.0 * SAMPLE_RATE))
    t = np.arange(n, dtype=np.float32) / float(SAMPLE_RATE)
    rng = np.random.default_rng(6090)

    mix_l = np.zeros(n, dtype=np.float32)
    mix_r = np.zeros(n, dtype=np.float32)

    breeze = _one_pole_lowpass(
        np.stack([rng.standard_normal(n, dtype=np.float32), rng.standard_normal(n, dtype=np.float32)], axis=1),
        460.0,
    )
    breeze_env = np.where(t < 12.0, 0.16 * (1.0 - 0.4 * t / 12.0), np.where(t < 85.0, 0.08, 0.0)).astype(np.float32)
    mix_l += breeze[:, 0] * breeze_env
    mix_r += breeze[:, 1] * breeze_env

    chords = (
        (0.0, 12.0, (73.42, 110.00, 146.83, 174.61), 0.48),
        (12.0, 24.0, (73.42, 146.83, 185.00, 220.00, 293.66), 0.72),
        (24.0, 34.0, (98.00, 146.83, 196.00, 246.94, 392.00), 0.76),
        (34.0, 42.0, (73.42, 110.00, 146.83, 220.00, 369.99), 0.74),
        (42.0, 47.5, (73.42, 146.83, 185.00, 220.00, 293.66), 0.68),
        (47.0, 57.0, (123.47, 185.00, 246.94, 293.66, 369.99), 0.66),
        (57.0, 67.0, (98.00, 146.83, 196.00, 293.66, 369.99), 0.68),
        (67.0, 76.5, (110.00, 164.81, 220.00, 293.66, 329.63), 0.68),
        (76.0, 86.2, (73.42, 146.83, 185.00, 220.00, 293.66), 0.72),
    )
    for t0, t1, freqs, gain in chords:
        i0 = int(t0 * SAMPLE_RATE)
        i1 = min(n, int(t1 * SAMPLE_RATE))
        tw = t[i0:i1]
        env = np.ones_like(tw)
        fn = min(int(1.1 * SAMPLE_RATE), len(tw) // 3)
        if fn > 0:
            env[:fn] = 0.5 - 0.5 * np.cos(np.linspace(0.0, math.pi, fn, dtype=np.float32))
            env[-fn:] = 0.5 + 0.5 * np.cos(np.linspace(0.0, math.pi, fn, dtype=np.float32))
        for vi, f_hz in enumerate(freqs):
            sl, sr_v = _bowed_string_voice(tw, f_hz, detune_cents=3.2 + vi * 0.9)
            pan = 0.28 + 0.12 * vi
            mix_l[i0:i1] += sl * env * gain * (1.0 - pan * 0.42) * 0.13
            mix_r[i0:i1] += sr_v * env * gain * (0.58 + pan * 0.42) * 0.13

    scale_d_maj = (293.66, 329.63, 369.99, 440.00, 493.88, 587.33, 739.99)
    arp_t = 12.5
    step = 0
    while arp_t < 83.2:
        ai = int(arp_t * SAMPLE_RATE)
        alen = min(int(0.85 * SAMPLE_RATE), n - ai)
        if alen > 64:
            at = np.arange(alen, dtype=np.float32) / float(SAMPLE_RATE)
            note_f = scale_d_maj[(step * 2 + (step // 4)) % len(scale_d_maj)]
            pluck = (
                np.sin(2.0 * math.pi * note_f * at) * np.exp(-at * 4.2)
                + 0.35 * np.sin(2.0 * math.pi * (note_f * 2.0) * at) * np.exp(-at * 7.5)
            ).astype(np.float32)
            atk = min(180, alen)
            pluck[:atk] *= np.linspace(0.0, 1.0, atk, dtype=np.float32)
            pan_a = 0.35 + 0.30 * math.sin(step * 0.9)
            mix_l[ai : ai + alen] += pluck * 0.085 * pan_a
            mix_r[ai : ai + alen] += pluck * 0.085 * (1.0 - pan_a)
        arp_t += 0.833
        step += 1

    mix = _one_pole_lowpass(np.stack([mix_l, mix_r], axis=1), 2800.0)
    fi_n = int(0.6 * SAMPLE_RATE)
    mix[:fi_n] *= (0.5 - 0.5 * np.cos(np.linspace(0.0, math.pi, fi_n, dtype=np.float32)))[:, None]

    i_fade0 = int(84.5 * SAMPLE_RATE)
    i_fade1 = int(86.3 * SAMPLE_RATE)
    fade_len = i_fade1 - i_fade0
    mix[i_fade0:i_fade1] *= (0.5 + 0.5 * np.cos(np.linspace(0.0, math.pi, fade_len, dtype=np.float32)))[:, None]
    mix[i_fade1:] = 0.0

    peak = float(np.max(np.abs(mix)))
    if peak > 1e-6:
        target_lin = 10.0 ** (-2.3 / 20.0)
        mix[:i_fade1] = np.tanh(mix[:i_fade1] / peak * 1.12) / math.tanh(1.12) * target_lin
        mix[i_fade1:] = 0.0
    return mix.astype(np.float32)


def synthesize_demovid_audio() -> np.ndarray:
    n = int(round(2.0 * SAMPLE_RATE))
    t = np.arange(n, dtype=np.float32) / float(SAMPLE_RATE)
    env = np.sin(math.pi * np.clip(t / 2.0, 0.0, 1.0)) ** 1.4
    sig_l = np.zeros(n, dtype=np.float32)
    sig_r = np.zeros(n, dtype=np.float32)
    for vi, f_hz in enumerate((146.83, 220.00, 293.66, 349.23)):
        sl, sr_v = _bowed_string_voice(t, f_hz, detune_cents=3.0 + vi)
        sig_l += sl * (0.28 - 0.03 * vi)
        sig_r += sr_v * (0.22 + 0.03 * vi)
    mix = _one_pole_lowpass(np.stack([sig_l * env, sig_r * env], axis=1), 1900.0)
    peak = float(np.max(np.abs(mix)))
    if peak > 1e-6:
        mix = mix / peak * (10.0 ** (-4.0 / 20.0))
    mix[:64] *= np.linspace(0.0, 1.0, 64, dtype=np.float32)[:, None]
    mix[-128:] *= np.linspace(1.0, 0.0, 128, dtype=np.float32)[:, None]
    mix[-8:] = 0.0
    return mix.astype(np.float32)


def _write_wav_s16le(path: Path, stereo_f32: np.ndarray) -> None:
    pcm = np.clip(np.round(stereo_f32 * 32767.0), -32767, 32767).astype("<i2")
    raw = pcm.tobytes()
    with path.open("wb") as fp:
        fp.write(b"RIFF")
        fp.write(struct.pack("<I", 36 + len(raw)))
        fp.write(b"WAVEfmt ")
        fp.write(struct.pack("<IHHIIHH", 16, 1, 2, SAMPLE_RATE, SAMPLE_RATE * 4, 4, 16))
        fp.write(b"data")
        fp.write(struct.pack("<I", len(raw)))
        fp.write(raw)


# =============================================================================
# 5. Two-Stage Streaming Video Encode + Exact-Duration Faststart AAC Mux
# =============================================================================

def _mux_video_and_wav_faststart(video_only_mp4: Path, wav_path: Path, out_mp4: Path, spec: dict[str, Any]) -> None:
    duration_sec = float(spec["duration_sec"])
    mux_cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-i",
        str(video_only_mp4),
        "-i",
        str(wav_path),
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-profile:a",
        "aac_low",
        "-ar",
        str(SAMPLE_RATE),
        "-ac",
        "2",
        "-b:a",
        str(spec["audio_bitrate"]),
        "-t",
        f"{duration_sec:.3f}",
        "-movflags",
        "+faststart",
        str(out_mp4),
    ]
    subprocess.run(mux_cmd, check=True)


def _encode_transformed_video_streaming(
    src_mp4: Path | None,
    out_mp4: Path,
    wav_path: Path,
    spec: dict[str, Any],
    frame_map: np.ndarray | None,
    transformer: Any | None,
    prebuilt_raw_frames: bytes | None = None,
    keep_video_only_path: Path | None = None,
) -> None:
    width = int(spec["width"])
    height = int(spec["height"])
    target_frames = int(spec["frames"])
    frame_bytes = width * height * 3

    vid_tmp = keep_video_only_path if keep_video_only_path is not None else out_mp4.with_suffix(".video_only.mp4")

    enc_cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{width}x{height}",
        "-r",
        str(FPS),
        "-i",
        "pipe:0",
        "-an",
        "-c:v",
        "libx264",
        "-profile:v",
        "baseline",
        "-level:v",
        "3.1",
        "-pix_fmt",
        "yuv420p",
        "-bf",
        "0",
        "-g",
        "48",
        "-keyint_min",
        "24",
        "-sc_threshold",
        "0",
        "-r",
        str(FPS),
        "-vsync",
        "cfr",
        "-frames:v",
        str(target_frames),
        "-b:v",
        str(spec["video_bitrate"]),
        "-maxrate",
        str(spec["video_maxrate"]),
        "-bufsize",
        str(spec["video_bufsize"]),
        str(vid_tmp),
    ]

    enc_proc = subprocess.Popen(enc_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert enc_proc.stdin is not None

    try:
        if prebuilt_raw_frames is not None:
            enc_proc.stdin.write(prebuilt_raw_frames)
        else:
            assert src_mp4 is not None and transformer is not None
            dec_cmd = [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(src_mp4),
                "-r",
                str(FPS),
                "-vsync",
                "cfr",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "pipe:1",
            ]
            dec_proc = subprocess.Popen(dec_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            assert dec_proc.stdout is not None

            if frame_map is None:
                for out_idx in range(target_frames):
                    buf = dec_proc.stdout.read(frame_bytes)
                    if len(buf) < frame_bytes:
                        raise RuntimeError(f"{src_mp4.name}: erken EOF (kare {out_idx}/{target_frames})")
                    arr = np.frombuffer(buf, dtype=np.uint8).reshape((height, width, 3))
                    out_arr = transformer.transform_frame(arr, out_idx)
                    enc_proc.stdin.write(out_arr.tobytes())
            else:
                cur_src_idx = -1
                cur_frame_arr: np.ndarray | None = None
                for out_idx in range(target_frames):
                    wanted_src = int(frame_map[out_idx])
                    while cur_src_idx < wanted_src:
                        buf = dec_proc.stdout.read(frame_bytes)
                        if len(buf) < frame_bytes:
                            if cur_frame_arr is None:
                                raise RuntimeError(f"{src_mp4.name}: kaynak kare okunamadı!")
                            cur_src_idx = wanted_src
                            break
                        cur_frame_arr = np.frombuffer(buf, dtype=np.uint8).reshape((height, width, 3)).copy()
                        cur_src_idx += 1
                    assert cur_frame_arr is not None
                    out_arr = transformer.transform_frame(cur_frame_arr, out_idx)
                    enc_proc.stdin.write(out_arr.tobytes())

            dec_proc.stdout.close()
            dec_proc.wait()

        enc_proc.stdin.close()
        enc_stderr = enc_proc.stderr.read().decode("utf-8", errors="replace") if enc_proc.stderr else ""
        rc = enc_proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg kodlama hatası ({out_mp4.name}, rc={rc}): {enc_stderr}")
    finally:
        if enc_proc.poll() is None:
            enc_proc.kill()

    _mux_video_and_wav_faststart(vid_tmp, wav_path, out_mp4, spec)
    if keep_video_only_path is None and vid_tmp.exists():
        vid_tmp.unlink()


def _count_decoded_frames_24fps(src_mp4: Path, width: int, height: int) -> int:
    frame_bytes = width * height * 3
    proc = subprocess.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(src_mp4),
            "-r",
            str(FPS),
            "-vsync",
            "cfr",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "pipe:1",
        ],
        stdout=subprocess.PIPE,
    )
    assert proc.stdout is not None
    count = 0
    while True:
        chunk = proc.stdout.read(frame_bytes)
        if len(chunk) < frame_bytes:
            break
        count += 1
    proc.stdout.close()
    proc.wait()
    return count


# =============================================================================
# 6. MP4 Atom Parser, True Peak, Riser Lock & HSV Verification Engine
# =============================================================================

def parse_mp4_top_level_atoms(mp4_path: Path) -> list[tuple[str, int, int]]:
    atoms: list[tuple[str, int, int]] = []
    file_size = mp4_path.stat().st_size
    offset = 0
    with mp4_path.open("rb") as fp:
        while offset + 8 <= file_size:
            fp.seek(offset)
            hdr = fp.read(8)
            if len(hdr) < 8:
                break
            size32, raw_type = struct.unpack(">I4s", hdr)
            box_type = raw_type.decode("latin1", errors="replace")
            if size32 == 1:
                ext = fp.read(8)
                if len(ext) < 8:
                    break
                box_size = struct.unpack(">Q", ext)[0]
            elif size32 == 0:
                box_size = file_size - offset
            else:
                box_size = size32
            if box_size < 8:
                break
            atoms.append((box_type, offset, box_size))
            offset += box_size
    return atoms


def measure_audio_pcm_metrics(mp4_path: Path, expected_duration_sec: float, is_last_map: bool = False) -> dict[str, Any]:
    raw_1x = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(mp4_path),
            "-vn",
            "-f",
            "f32le",
            "-acodec",
            "pcm_f32le",
            "-ar",
            str(SAMPLE_RATE),
            "-ac",
            "2",
            "pipe:1",
        ]
    )
    samples_1x = np.frombuffer(raw_1x, dtype=np.float32).reshape((-1, 2))

    raw_4x = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(mp4_path),
            "-vn",
            "-af",
            f"aresample={SAMPLE_RATE * 4}",
            "-f",
            "f32le",
            "-acodec",
            "pcm_f32le",
            "-ac",
            "2",
            "pipe:1",
        ]
    )
    samples_4x = np.frombuffer(raw_4x, dtype=np.float32)

    sample_peak = float(np.max(np.abs(samples_1x))) if samples_1x.size else 0.0
    true_peak = max(sample_peak, float(np.max(np.abs(samples_4x))) if samples_4x.size else 0.0)
    sample_peak_dbfs = 20.0 * math.log10(max(sample_peak, 1e-9))
    true_peak_dbfs = 20.0 * math.log10(max(true_peak, 1e-9))
    clipped_samples = int(np.sum(np.abs(samples_1x) >= 0.999))
    decoded_dur = samples_1x.shape[0] / float(SAMPLE_RATE)
    duration_sync_ok = bool(abs(decoded_dur - expected_duration_sec) <= 0.08)

    metrics: dict[str, Any] = {
        "decoded_frames_44k1": int(samples_1x.shape[0]),
        "decoded_duration_sec": round(decoded_dur, 4),
        "duration_sync_pass": duration_sync_ok,
        "sample_peak_dbfs": round(sample_peak_dbfs, 3),
        "true_peak_dbfs": round(true_peak_dbfs, 3),
        "clipped_samples": clipped_samples,
        "true_peak_pass": bool(true_peak_dbfs <= MAX_TRUE_PEAK_DBFS and clipped_samples == 0 and duration_sync_ok),
    }

    if is_last_map:
        i_start = int(10.50 * SAMPLE_RATE)
        riser_seg = samples_1x[i_start:]
        head_pk = float(np.max(np.abs(riser_seg[: int(0.035 * SAMPLE_RATE)]))) if len(riser_seg) > 200 else 0.0
        crest_pk = (
            float(np.max(np.abs(riser_seg[int(0.30 * SAMPLE_RATE) :])))
            if len(riser_seg) > int(0.32 * SAMPLE_RATE)
            else 0.0
        )
        tail_abs = float(np.max(np.abs(samples_1x[-32:]))) if len(samples_1x) >= 32 else 1.0
        head_dbfs = 20.0 * math.log10(max(head_pk, 1e-7))
        crest_dbfs = 20.0 * math.log10(max(crest_pk, 1e-7))
        tail_dbfs = 20.0 * math.log10(max(tail_abs, 1e-7))
        riser_pass = bool(
            -30.0 <= head_dbfs <= -18.0
            and -1.8 <= crest_dbfs <= MAX_TRUE_PEAK_DBFS
            and crest_dbfs - head_dbfs >= 19.0
            and tail_abs <= 0.015
        )
        metrics["riser_10_5_to_11_0"] = {
            "start_35ms_peak_dbfs": round(head_dbfs, 3),
            "crest_peak_dbfs": round(crest_dbfs, 3),
            "rise_db": round(crest_dbfs - head_dbfs, 3),
            "tail_zero_crossing_max_abs": round(tail_abs, 6),
            "tail_dbfs": round(tail_dbfs, 2),
            "pass": riser_pass,
        }
    return metrics


def scan_video_forbidden_hsv(mp4_path: Path, sample_every_n_frames: int = 6) -> dict[str, Any]:
    probe = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "quiet", "-print_format", "json", "-select_streams", "v:0", "-show_streams", str(mp4_path)]
        )
    )
    vs = probe["streams"][0]
    w = int(vs["width"])
    h = int(vs["height"])
    frame_bytes = w * h * 3

    proc = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-i", str(mp4_path), "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"],
        stdout=subprocess.PIPE,
    )
    assert proc.stdout is not None

    fi = 0
    sampled = 0
    max_purple_pct = 0.0
    max_cyan_pct = 0.0
    sum_purple_pct = 0.0
    sum_cyan_pct = 0.0
    frame_252_to_263_luma: list[float] = []

    while True:
        buf = proc.stdout.read(frame_bytes)
        if len(buf) < frame_bytes:
            break
        if fi % sample_every_n_frames == 0 or (mp4_path.name == "LastMapVideo.mp4" and fi >= 252):
            arr = np.frombuffer(buf, dtype=np.uint8).reshape((h, w, 3)).astype(np.float32) / 255.0
            if mp4_path.name == "LastMapVideo.mp4" and fi >= 252:
                frame_252_to_263_luma.append(round(float(arr.mean() * 255.0), 2))
            if fi % sample_every_n_frames == 0:
                hue, sat, val = rgb_to_hsv_vec(arr)
                purp = (hue >= 260.0) & (hue <= 325.0) & (sat > 0.22) & (val > 0.15)
                cyan = (hue >= 175.0) & (hue <= 210.0) & (sat > 0.28) & (val > 0.22)
                p_pct = float(purp.mean() * 100.0)
                c_pct = float(cyan.mean() * 100.0)
                max_purple_pct = max(max_purple_pct, p_pct)
                max_cyan_pct = max(max_cyan_pct, c_pct)
                sum_purple_pct += p_pct
                sum_cyan_pct += c_pct
                sampled += 1
        fi += 1

    proc.stdout.close()
    proc.wait()

    mean_p = sum_purple_pct / max(sampled, 1)
    mean_c = sum_cyan_pct / max(sampled, 1)
    res: dict[str, Any] = {
        "decoded_video_frames": fi,
        "sampled_frames": sampled,
        "max_forbidden_purple_pct": round(max_purple_pct, 5),
        "mean_forbidden_purple_pct": round(mean_p, 5),
        "max_forbidden_cyan_pct": round(max_cyan_pct, 5),
        "mean_forbidden_cyan_pct": round(mean_c, 5),
        "pass": bool(max_purple_pct <= MAX_FORBIDDEN_PCT and max_cyan_pct <= MAX_FORBIDDEN_PCT),
    }
    if mp4_path.name == "LastMapVideo.mp4":
        res["frames_252_to_263_mean_rgb255"] = frame_252_to_263_luma
        res["closing_black_pass"] = bool(len(frame_252_to_263_luma) == 12 and frame_252_to_263_luma[-1] <= 18.0)
    return res


# =============================================================================
# 7. Public Specialist API (`ensure_*`, `ensure_and_apply_*`, `verify_*`)
# =============================================================================

def verify_faz6_cinematics(target_dir_or_obb: Path) -> dict[str, Any]:
    """Verifies all 4 Faz 6 cinematics inside a cache directory, `obb_merged_dir`, or packed `.obb`."""
    target = Path(target_dir_or_obb)
    temp_ctx: tempfile.TemporaryDirectory[str] | None = None

    try:
        if target.is_file() and target.suffix.lower() in {".obb", ".zip"}:
            temp_ctx = tempfile.TemporaryDirectory(prefix="faz6_verify_obb_")
            work_dir = Path(temp_ctx.name)
            obb_store_checks: dict[str, int] = {}
            with zipfile.ZipFile(target, "r") as zf:
                for name, spec in VIDEO_SPECS.items():
                    entry = spec["obb_entry"]
                    info = zf.getinfo(entry)
                    obb_store_checks[name] = int(info.compress_type)
                    (work_dir / name).write_bytes(zf.read(entry))
        elif target.is_dir():
            obb_store_checks = {}
            if (target / "assets" / "Fww.mp4").is_file():
                work_dir = target / "assets"
            else:
                work_dir = target
        else:
            raise FileNotFoundError(f"Geçersiz hedef dizin veya OBB dosyası: {target}")

        videos_report: dict[str, Any] = {}
        total_bytes = 0
        all_pass = True

        for name, spec in VIDEO_SPECS.items():
            mp4_p = work_dir / name
            if not mp4_p.is_file():
                raise FileNotFoundError(f"Eksik sinematik video: {mp4_p}")

            fsize = mp4_p.stat().st_size
            total_bytes += fsize
            probe = json.loads(
                subprocess.check_output(
                    ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", str(mp4_p)]
                )
            )
            v_streams = [s for s in probe.get("streams", []) if s.get("codec_type") == "video"]
            a_streams = [s for s in probe.get("streams", []) if s.get("codec_type") == "audio"]
            if len(v_streams) != 1 or len(a_streams) != 1:
                raise AssertionError(f"{name}: tam 1 video + 1 ses akışı bekleniyordu!")

            vs = v_streams[0]
            aus = a_streams[0]
            atoms = parse_mp4_top_level_atoms(mp4_p)
            atom_offsets = {atype: off for atype, off, _ in atoms}
            moov_off = atom_offsets.get("moov", -1)
            mdat_off = atom_offsets.get("mdat", -1)
            faststart_ok = bool(moov_off >= 0 and mdat_off >= 0 and moov_off < mdat_off)

            v_profile = str(vs.get("profile", ""))
            v_level = int(vs.get("level", 999))
            v_pix_fmt = str(vs.get("pix_fmt", ""))
            v_bframes = int(vs.get("has_b_frames", 99))
            v_r_fps = str(vs.get("r_frame_rate", ""))
            v_avg_fps = str(vs.get("avg_frame_rate", ""))
            v_nb_frames = int(vs.get("nb_frames", 0))
            v_width = int(vs.get("width", 0))
            v_height = int(vs.get("height", 0))

            a_codec = str(aus.get("codec_name", ""))
            a_profile = str(aus.get("profile", ""))
            a_sr = int(aus.get("sample_rate", 0))
            a_ch = int(aus.get("channels", 0))

            codec_pass = bool(
                vs.get("codec_name") == "h264"
                and v_profile == "Constrained Baseline"
                and v_level <= 31
                and v_pix_fmt == "yuv420p"
                and v_bframes == 0
                and v_r_fps == "24/1"
                and v_avg_fps == "24/1"
                and v_nb_frames == int(spec["frames"])
                and v_width == int(spec["width"])
                and v_height == int(spec["height"])
                and a_codec == "aac"
                and "LC" in a_profile
                and a_sr == SAMPLE_RATE
                and a_ch == 2
                and faststart_ok
            )

            size_item_pass = True
            if name == "demoVid.mp4" and fsize >= MAX_DEMOVID_BYTES:
                size_item_pass = False

            audio_metrics = measure_audio_pcm_metrics(
                mp4_p,
                expected_duration_sec=float(spec["duration_sec"]),
                is_last_map=(name == "LastMapVideo.mp4"),
            )
            hsv_metrics = scan_video_forbidden_hsv(
                mp4_p, sample_every_n_frames=(1 if name in {"LastMapVideo.mp4", "demoVid.mp4"} else 6)
            )

            riser_ok = True
            closing_ok = True
            if name == "LastMapVideo.mp4":
                riser_ok = bool(audio_metrics["riser_10_5_to_11_0"]["pass"])
                closing_ok = bool(hsv_metrics.get("closing_black_pass", False))

            obb_store_ok = True
            if name in obb_store_checks:
                obb_store_ok = obb_store_checks[name] == zipfile.ZIP_STORED

            item_pass = bool(
                codec_pass
                and size_item_pass
                and audio_metrics["true_peak_pass"]
                and hsv_metrics["pass"]
                and riser_ok
                and closing_ok
                and obb_store_ok
            )
            all_pass = all_pass and item_pass

            videos_report[name] = {
                "pass": item_pass,
                "size_bytes": fsize,
                "size_mib": round(fsize / (1024.0 * 1024.0), 4),
                "sha256": _sha256_file(mp4_p),
                "ffprobe_video": {
                    "codec_name": vs.get("codec_name"),
                    "profile": v_profile,
                    "level": v_level,
                    "pix_fmt": v_pix_fmt,
                    "has_b_frames": v_bframes,
                    "width": v_width,
                    "height": v_height,
                    "r_frame_rate": v_r_fps,
                    "avg_frame_rate": v_avg_fps,
                    "nb_frames": v_nb_frames,
                    "duration": vs.get("duration"),
                    "bit_rate": vs.get("bit_rate"),
                },
                "ffprobe_audio": {
                    "codec_name": a_codec,
                    "profile": a_profile,
                    "sample_rate": a_sr,
                    "channels": a_ch,
                    "duration": aus.get("duration"),
                    "bit_rate": aus.get("bit_rate"),
                },
                "mp4_atoms": {
                    "top_level_order": [a[0] for a in atoms],
                    "moov_offset": moov_off,
                    "mdat_offset": mdat_off,
                    "faststart_moov_before_mdat": faststart_ok,
                },
                "audio_pcm_check": audio_metrics,
                "hsv_forbidden_scan": hsv_metrics,
                **(
                    {"obb_zip_compress_type": obb_store_checks[name]}
                    if name in obb_store_checks
                    else {}
                ),
            }

        total_mib = total_bytes / (1024.0 * 1024.0)
        budget_pass = bool(total_mib <= MAX_TOTAL_MIB)
        all_pass = all_pass and budget_pass

        return {
            "status": "PASS" if all_pass else "FAIL",
            "pass": all_pass,
            "target": str(target),
            "total_size_bytes": total_bytes,
            "total_size_mib": round(total_mib, 4),
            "max_budget_mib": MAX_TOTAL_MIB,
            "budget_pass": budget_pass,
            "preserved_developer_credits": [
                {"role": role, "name": dev} for role, dev in DEVELOPER_CREDITS_CANON
            ],
            "videos": videos_report,
        }
    finally:
        if temp_ctx is not None:
            temp_ctx.cleanup()


def ensure_faz6_cinematics_cache(
    vanilla_obb_path: Path | None = None,
    force_rebuild: bool = False,
) -> dict[str, Any]:
    """Builds (or validates cached) all 4 Faz 6 Eclipse cinematics into `_build/faz6_cinematics_cache/`."""
    cache_dir = DEFAULT_CACHE_DIR
    cache_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = cache_dir / MANIFEST_FILENAME

    if not force_rebuild and manifest_path.is_file() and all((cache_dir / k).is_file() for k in VIDEO_SPECS):
        ver = verify_faz6_cinematics(cache_dir)
        if ver["pass"]:
            return ver

    obb_path = resolve_vanilla_obb(vanilla_obb_path)

    with tempfile.TemporaryDirectory(prefix="faz6_cin_build_") as tmp_str:
        tmp_dir = Path(tmp_str)
        with zipfile.ZipFile(obb_path, "r") as zf:
            for vname in ("Fww.mp4", "LastMapVideo.mp4", "LastGameVideo.mp4"):
                (tmp_dir / f"vanilla_{vname}").write_bytes(zf.read(f"assets/{vname}"))

        # 1. `Fww.mp4` (`720x404 @ 24/1 fps`, `96.000s / 2,304 frames`)
        fww_src = tmp_dir / "vanilla_Fww.mp4"
        fww_src_count = _count_decoded_frames_24fps(fww_src, 720, 404)
        fww_map = build_fww_source_frame_map(fww_src_count)
        fww_wav = tmp_dir / "fww_audio.wav"
        _write_wav_s16le(fww_wav, synthesize_fww_audio())
        _encode_transformed_video_streaming(
            src_mp4=fww_src,
            out_mp4=cache_dir / "Fww.mp4",
            wav_path=fww_wav,
            spec=VIDEO_SPECS["Fww.mp4"],
            frame_map=fww_map,
            transformer=FwwFrameTransformer(720, 404),
        )

        # 2. `LastMapVideo.mp4` (`720x404 @ 24/1 fps`, LOCKED `11.000s / 264 frames`)
        lmv_src = tmp_dir / "vanilla_LastMapVideo.mp4"
        lmv_wav = tmp_dir / "lmv_audio.wav"
        lmv_vid_only = tmp_dir / "lmv_video_only.mp4"
        crest_target = -1.18
        _write_wav_s16le(lmv_wav, synthesize_lastmap_audio(crest_target_dbfs=crest_target))
        _encode_transformed_video_streaming(
            src_mp4=lmv_src,
            out_mp4=cache_dir / "LastMapVideo.mp4",
            wav_path=lmv_wav,
            spec=VIDEO_SPECS["LastMapVideo.mp4"],
            frame_map=None,
            transformer=LastMapFrameTransformer(720, 404),
            keep_video_only_path=lmv_vid_only,
        )
        for _ in range(4):
            m_lmv = measure_audio_pcm_metrics(cache_dir / "LastMapVideo.mp4", 11.0, is_last_map=True)
            tp = float(m_lmv["true_peak_dbfs"])
            cp = float(m_lmv["riser_10_5_to_11_0"]["crest_peak_dbfs"])
            if -1.25 <= tp <= -1.02 and -1.35 <= cp <= -1.02:
                break
            delta_db = -1.08 - max(tp, cp)
            crest_target = float(np.clip(crest_target + delta_db, -2.8, -0.35))
            _write_wav_s16le(lmv_wav, synthesize_lastmap_audio(crest_target_dbfs=crest_target))
            _mux_video_and_wav_faststart(
                lmv_vid_only, lmv_wav, cache_dir / "LastMapVideo.mp4", VIDEO_SPECS["LastMapVideo.mp4"]
            )

        # 3. `LastGameVideo.mp4` (`720x404 @ 24/1 fps`, `90.000s / 2,160 frames`)
        lgv_src = tmp_dir / "vanilla_LastGameVideo.mp4"
        lgv_src_count = _count_decoded_frames_24fps(lgv_src, 720, 404)
        lgv_map = build_lastgame_source_frame_map(lgv_src_count)
        lgv_wav = tmp_dir / "lgv_audio.wav"
        _write_wav_s16le(lgv_wav, synthesize_lastgame_audio())
        _encode_transformed_video_streaming(
            src_mp4=lgv_src,
            out_mp4=cache_dir / "LastGameVideo.mp4",
            wav_path=lgv_wav,
            spec=VIDEO_SPECS["LastGameVideo.mp4"],
            frame_map=lgv_map,
            transformer=LastGameFrameTransformer(720, 404),
        )

        # 4. `demoVid.mp4` (`320x240 @ 24/1 fps`, `2.000s / 48 frames`, `< 150 KB`)
        demo_wav = tmp_dir / "demo_audio.wav"
        _write_wav_s16le(demo_wav, synthesize_demovid_audio())
        demo_raw = render_demovid_frames(320, 240, 48)
        _encode_transformed_video_streaming(
            src_mp4=None,
            out_mp4=cache_dir / "demoVid.mp4",
            wav_path=demo_wav,
            spec=VIDEO_SPECS["demoVid.mp4"],
            frame_map=None,
            transformer=None,
            prebuilt_raw_frames=demo_raw,
        )

    verification = verify_faz6_cinematics(cache_dir)
    manifest = {
        "specialist": "UZM-F6-1",
        "module": "tools/pipeline/faz6_cinematics_specialist.py",
        "vanilla_obb": str(obb_path),
        "cache_dir": str(cache_dir),
        "verification": verification,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if not verification["pass"]:
        raise AssertionError(
            f"Faz 6 sinematik doğrulaması BAŞARISIZ: {json.dumps(verification, indent=2, ensure_ascii=False)}"
        )
    return verification


def ensure_and_apply_faz6_cinematics(
    obb_merged_dir: Path,
    vanilla_obb_path: Path | None = None,
    rebuild_cache: bool = False,
) -> dict[str, Any]:
    """Ensures `_build/faz6_cinematics_cache/` is built & verified, copies the 4 MP4s into
    `obb_merged_dir / "assets"`, and returns full verification results on `obb_merged_dir`.
    """
    ensure_faz6_cinematics_cache(vanilla_obb_path=vanilla_obb_path, force_rebuild=rebuild_cache)
    merged_assets = Path(obb_merged_dir) / "assets"
    merged_assets.mkdir(parents=True, exist_ok=True)
    for name in VIDEO_SPECS:
        shutil.copy2(DEFAULT_CACHE_DIR / name, merged_assets / name)
    ver = verify_faz6_cinematics(Path(obb_merged_dir))
    if not ver["pass"]:
        raise AssertionError(f"Faz 6 obb_merged sinematik doğrulaması BAŞARISIZ: {ver}")
    return ver


def _build_cli() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="UZM-F6-1: Faz 6 4 Tutulma Sinematiği & Constrained Baseline@L3.1 Uzmanı")
    p.add_argument("--obb", type=Path, default=None, help="Salt-okunur vanilya OBB yolu")
    p.add_argument("--force-rebuild", action="store_true", help="Önbelleği sıfırdan yeniden üret")
    p.add_argument("--apply-merged", type=Path, default=None, help="İsteğe bağlı hedef obb_merged dizini")
    p.add_argument("--verify-only", type=Path, default=None, help="Verilen dizin veya OBB üzerinde yalnız doğrulama çalıştır")
    return p


def main(argv: list[str] | None = None) -> int:
    args = _build_cli().parse_args(argv)
    if args.verify_only is not None:
        res = verify_faz6_cinematics(args.verify_only)
    elif args.apply_merged is not None:
        res = ensure_and_apply_faz6_cinematics(
            args.apply_merged, vanilla_obb_path=args.obb, rebuild_cache=args.force_rebuild
        )
    else:
        res = ensure_faz6_cinematics_cache(vanilla_obb_path=args.obb, force_rebuild=args.force_rebuild)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0 if res.get("pass") else 1


if __name__ == "__main__":
    raise SystemExit(main())
