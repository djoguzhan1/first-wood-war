#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — R2-UZM-4: 9 Onarılan `mCoordinates == 1` UI Atlası + `level3`/`sa0:2`
Sıfır Yapay Boyamalı İletişim Paftası & `2.252` Dosya `m_Script` Doğrulama Uzmanı.

SIFIR YAPAY BOYAMA YASASI (`synthetic_tinting_used = False`, `MAE == 0.0`) VE SIFIR DOSYA ÇAKIŞMASI:
  - `render_faz6_r2_hotfix_contact_sheet(vanilla_obb_path, modded_obb_path, out_png_path, *, strict=True, ...)`
    paftadaki TÜM `9` `mCoordinates == 1` UI atlasını (`loader`, `flags`, `skills`, `units`, `villages`,
    `achievements`, `windefeat`, `multiplayer`, `onedayheroes`), `24/24` kanonik `UIAtlas` envanterini,
    `APK:sharedassets0.assets:2` (`500x500` — `512×512`) ikonunu, `OBB:level3` `StaticLoader`
    sprite/parçacık bileşenlerini (`PS:111..114`) ve `2.235` konteyner (`24.982` `MonoBehaviour`)
    `m_Script` işaretçilerini doğrudan paketlenmiş OBB ve APK ikililerinden (`UnityPy` + `texture2ddecoder`)
    gerçek zamanlı geri-çözer.
  - Python tarafında hiçbir doku pikseli üzerinde yapay boyama, sahte renk çarpması veya sentetik doku
    üretimi uygulanmaz (`synthetic_tinting_used = False`).
  - `verify_zero_mae_rerender(...)` ikinci kez bağımsız render alarak `mae == 0.0`, `max_abs_diff == 0`
    ve `bit_identical_png == True` determinizmini kanıtlar.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import UnityPy

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.pipeline import obb_pipeline as obbp
from tools.pipeline.faz4_obb_proof_specialist import (
    Faz4PackedObbDecoder as PackedArchiveDecoder,
    scan_forbidden_hsv,
)

BUILD_DIR = REPO_ROOT / "_build"
DEFAULT_VANILLA_APK = REPO_ROOT / "FirstWoodWar_2.4_phone.apk"
DEFAULT_R1_SNAPSHOT_OBB = BUILD_DIR / "faz6_r1_snapshot" / "r1_final.obb"
DEFAULT_R1_SNAPSHOT_APK = BUILD_DIR / "faz6_r1_snapshot" / "r1_final.apk"
ATLAS_UV_LOCK_PATH = BUILD_DIR / "atlas_uv_lock.json"

# Canonical Turkish DejaVu Serif / Sans Typography
TR_FONT_SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
TR_FONT_SERIF_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
TR_FONT_SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
TR_FONT_SANS_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# Exact R2 Contact Sheet Dimensions & Dark Obsidian Eclipse Palette
PROOF_WIDTH = 2400
PROOF_HEIGHT = 1980
PROOF_BG_RGB = (11, 13, 17)          # #0B0D11 Koyu Obsidyen Zemin
COLOR_CARD_BG = (17, 20, 27)         # #11141B Kart Zemini
COLOR_PANEL_BG = (12, 14, 19)        # #0C0E13 İç Doku Kutusu
COLOR_GOLD_HDR = (255, 212, 112)     # #FFD470 Altın Başlık
COLOR_IVORY_HDR = (245, 239, 224)    # #F5EFE0 Sıcak Fildişi Başlık
COLOR_AMBER_BRD = (217, 146, 38)     # #D99226 Kehribar Çerçeve
COLOR_CYAN_UV = (82, 206, 248)       # #52CEF8 Vanilya UV Kutu Çerçevesi
COLOR_GOLD_UV = (255, 212, 112)      # #FFD470 Onarılmış R2 UV Kutu Çerçevesi
COLOR_CRIMSON = (238, 68, 58)        # #EE443A Kesik / Arıza Vurgusu
COLOR_EMERALD = (108, 218, 148)      # #6CDA94 Geçer Kilit Rozeti
COLOR_SLATE_SUB = (182, 190, 204)    # #B6BECC Teknik Alt Başlık
COLOR_MUTED_TXT = (134, 143, 158)    # #868F9E İkincil Metin
COLOR_DIVIDER = (42, 48, 62)         # #2A303E İnce Ayırıcı Çizgi

OBB_MAX_SIZE_MIB = 195.00
EXPECTED_STORED_ENTRIES = 26

# Canonical 9 Repaired `mCoordinates == 1` UI Atlases (`3 × 3` Grid Order)
NINE_MCOORD1_ATLAS_SPECS: tuple[dict[str, Any], ...] = (
    {
        "card_idx": 1,
        "short": "loader",
        "resource_key": "data/atlases/staticatlasesprefabs/loader",
        "tag": "sa4:13",
        "title_tr": "loader (sa4:13 — 5 sprite: b halka, sh1/sh2 dişli, 512x512)",
        "showcase_sprites": ("b", "sh2", "sh1", "512x512"),
    },
    {
        "card_idx": 2,
        "short": "flags",
        "resource_key": "data/atlases/staticatlasesprefabs/flags",
        "tag": "43e44bbd:1",
        "title_tr": "flags (43e44bbd:1 — 10/10 ülke bayrağı eksiksiz)",
        "showcase_sprites": ("TR", "EN", "DE", "CH"),
    },
    {
        "card_idx": 3,
        "short": "skills",
        "resource_key": "data/atlases/staticatlasesprefabs/skills",
        "tag": "sa7:49",
        "title_tr": "skills (sa7:49 — 44 yetenek ikonu)",
        "showcase_sprites": (
            "trebuchet_reload_time_1",
            "units_damage_volume_1",
            "units_crit_damage_1",
            "towers_cost_1",
        ),
    },
    {
        "card_idx": 4,
        "short": "units",
        "resource_key": "data/atlases/staticatlasesprefabs/units",
        "tag": "sa8:4",
        "title_tr": "units (sa8:4 — 92 birim portresi & kalkan)",
        "showcase_sprites": ("unit3", "tower7", "tower10", "buildLock"),
    },
    {
        "card_idx": 5,
        "short": "villages",
        "resource_key": "data/atlases/staticatlasesprefabs/villages",
        "tag": "sa8:6",
        "title_tr": "villages (sa8:6 — 54 kule/köy portresi)",
        "showcase_sprites": ("VI-DeadTrader", "villageMoney", "b-resources", "VillageInfoWindow"),
    },
    {
        "card_idx": 6,
        "short": "achievements",
        "resource_key": "data/atlases/staticatlasesprefabs/achievements",
        "tag": "aeb23ed6:1",
        "title_tr": "achievements (aeb23ed6:1 — 120 başarım madalyonu)",
        "showcase_sprites": ("Trebuchet1000Shoot", "Shoot500times", "Kill250Archers", "UpgradeTowerTo5Level"),
    },
    {
        "card_idx": 7,
        "short": "windefeat",
        "resource_key": "data/atlases/staticatlasesprefabs/windefeat",
        "tag": "sa7:41",
        "title_tr": "windefeat (sa7:41 — 17 zafer/bozgun pencere öğesi)",
        "showcase_sprites": ("vd_window", "victory_img", "master", "cloud"),
    },
    {
        "card_idx": 8,
        "short": "multiplayer",
        "resource_key": "data/atlases/staticatlasesprefabs/multiplayer",
        "tag": "sa7:35",
        "title_tr": "multiplayer (sa7:35 — 9 çok oyunculu öğe)",
        "showcase_sprites": ("GrayWing", "BlueWing", "RedWing", "PhotoFrame"),
    },
    {
        "card_idx": 9,
        "short": "onedayheroes",
        "resource_key": "data/atlases/staticatlasesprefabs/onedayheroes",
        "tag": "sa7:36",
        "title_tr": "onedayheroes (sa7:36 — 3 bilge/etkinlik öğesi)",
        "showcase_sprites": ("freeNutsBack", "salesBack", "master"),
    },
)

LEVEL3_PARTICLE_SPECS: tuple[tuple[int, str, str, tuple[str, int]], ...] = (
    (111, "PS:111 FireRed", "GO:16 · sa4:4 Fire Add", ("OBB", 14)),
    (112, "PS:112 End", "GO:25 · sa4:3 MenuFog", ("OBB", 15)),
    (113, "PS:113 FireBlue", "GO:46 · sa4:4 Fire Add", ("OBB", 14)),
    (114, "PS:114 Back", "GO:48 · sa4:2 Default-Particle", ("OBB", 9)),
)

BMFONT_SPRITE_NAMES: frozenset[str] = frozenset({"20", "25", "30", "35", "40", "45", "50"})


# =============================================================================
# 1. Pure Math & Binary Helpers (`NGUIMath.ConvertToPixels`, HSV, `m_Script`)
# =============================================================================

_FONT_CACHE: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def _get_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    key = (path, int(size))
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(path, int(size))
    return _FONT_CACHE[key]


def _resolve_companion_apk(obb_path: Path, fallback_apk: Path | None = None) -> Path | None:
    cand_dir = Path(obb_path).resolve().parent
    apks = sorted(p for p in cand_dir.glob("*.apk") if not p.name.startswith("_"))
    if apks:
        return apks[0]
    if fallback_apk is not None and Path(fallback_apk).is_file():
        return Path(fallback_apk)
    if DEFAULT_VANILLA_APK.is_file():
        return DEFAULT_VANILLA_APK
    return None


def ngui_convert_to_pixels(
    rect: dict[str, float],
    tex_w: int,
    tex_h: int,
    m_coordinates: int,
) -> tuple[int, int, int, int]:
    """Exact `NGUIMath.ConvertToPixels` conversion from NGUI `UIAtlas.Sprite.outer` to top-down pixel `(x0, y0, w, h)`.

    When `mCoordinates == 1` (`Coordinates.TexCoords`), Unity bottom-left UV `(x, y, width, height)` maps to
    top-down image coordinates via `y0 = (1.0 - (y + height)) * tex_h`.
    """
    if int(m_coordinates) == 1:
        x0 = int(round(float(rect["x"]) * tex_w))
        y0 = int(round((1.0 - (float(rect["y"]) + float(rect["height"]))) * tex_h))
        w = max(1, int(round(float(rect["width"]) * tex_w)))
        h = max(1, int(round(float(rect["height"]) * tex_h)))
    else:
        x0 = int(round(float(rect["x"])))
        y0 = int(round(float(rect["y"])))
        w = max(1, int(round(float(rect["width"]))))
        h = max(1, int(round(float(rect["height"]))))
    return x0, y0, w, h


def _crop_clamped_rgba(rgba_u8: np.ndarray, x0: int, y0: int, w: int, h: int) -> np.ndarray:
    th, tw = rgba_u8.shape[:2]
    cx0 = max(0, min(tw, x0))
    cy0 = max(0, min(th, y0))
    cx1 = max(cx0, min(tw, x0 + w))
    cy1 = max(cy0, min(th, y0 + h))
    if cx1 <= cx0 or cy1 <= cy0:
        return np.zeros((1, 1, 4), dtype=np.uint8)
    return rgba_u8[cy0:cy1, cx0:cx1].copy()


def scan_extended_palette_hsv(rgba_u8: np.ndarray) -> dict[str, Any]:
    """Measure exact HSV ratios for blue (`195..260°`), cyan (`175..195°`), purple (`260..315°`), and lime (`65..175°`)."""
    base_hsv = scan_forbidden_hsv(rgba_u8)
    rgba = rgba_u8.astype(np.float32) / 255.0
    rgb = rgba[..., :3]
    alpha = rgba[..., 3]
    maxc = rgb.max(axis=-1)
    minc = rgb.min(axis=-1)
    diff = maxc - minc
    sat = np.where(maxc > 1e-5, diff / np.maximum(maxc, 1e-5), 0.0)
    val = maxc

    hue = np.zeros_like(maxc)
    m = diff > 1e-5
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    rm = m & (maxc == r)
    gm = m & (maxc == g) & ~rm
    bm = m & ~rm & ~gm
    hue[rm] = ((g[rm] - b[rm]) / diff[rm]) % 6.0
    hue[gm] = ((b[gm] - r[gm]) / diff[gm]) + 2.0
    hue[bm] = ((r[bm] - g[bm]) / diff[bm]) + 4.0
    hue_deg = hue * 60.0

    vis = (alpha > 0.05) & (val > 0.15)
    n_vis = max(1, int(vis.sum()))
    blue_ratio = float((vis & (hue_deg > 195.0) & (hue_deg <= 260.0) & (sat > 0.25) & (val > 0.15)).sum()) / n_vis
    lime_ratio = float((vis & (hue_deg >= 65.0) & (hue_deg < 175.0) & (sat > 0.25) & (val > 0.15)).sum()) / n_vis
    purp_ratio = float(base_hsv["purple_ratio"])
    cyan_ratio = float(base_hsv["cyan_ratio"])
    return {
        "purple_ratio": round(purp_ratio, 8),
        "cyan_ratio": round(cyan_ratio, 8),
        "blue_ratio": round(blue_ratio, 8),
        "lime_ratio": round(lime_ratio, 8),
        "blue_cyan_purple_ratio": round(blue_ratio + cyan_ratio + purp_ratio, 8),
        "visible_pixels": int(vis.sum()),
    }


def _unpack_rgba_u32(val: int) -> tuple[int, int, int, int]:
    v = int(val) & 0xFFFFFFFF
    return (v & 0xFF, (v >> 8) & 0xFF, (v >> 16) & 0xFF, (v >> 24) & 0xFF)


def _rgb_hex(rgba: tuple[int, int, int, int] | tuple[int, int, int]) -> str:
    return f"#{int(rgba[0]):02X}{int(rgba[1]):02X}{int(rgba[2]):02X}"


def _is_forbidden_ps_color_key(rgb: tuple[int, int, int]) -> tuple[bool, float, float]:
    """Detect forbidden lime/green/cyan/blue/purple (`65° .. 325°` with `sat > 0.20, val > 0.15`) on `level3` PS keys."""
    r, g, b = float(rgb[0]) / 255.0, float(rgb[1]) / 255.0, float(rgb[2]) / 255.0
    maxc = max(r, g, b)
    minc = min(r, g, b)
    diff = maxc - minc
    sat = (diff / maxc) if maxc > 1e-5 else 0.0
    if diff <= 1e-5:
        hue_deg = 0.0
    elif maxc == r:
        hue_deg = (((g - b) / diff) % 6.0) * 60.0
    elif maxc == g:
        hue_deg = (((b - r) / diff) + 2.0) * 60.0
    else:
        hue_deg = (((r - g) / diff) + 4.0) * 60.0
    is_leak = (sat > 0.20) and (maxc > 0.15) and (65.0 <= hue_deg <= 325.0)
    return is_leak, round(hue_deg, 1), round(sat, 3)


def inspect_level3_particle_systems(dec: PackedArchiveDecoder) -> dict[str, Any]:
    """Read `PS:111 FireRed`, `PS:112 End`, `PS:113 FireBlue`, `PS:114 Back` live from packed `OBB:level3`."""
    sf_l3 = dec.get_serialized_file("OBB", "level3")
    systems: list[dict[str, Any]] = []
    total_leaks = 0
    ps112_114_leaks = 0

    for pid, label, subtitle, (tex_orig, tex_pid) in LEVEL3_PARTICLE_SPECS:
        tt = sf_l3.objects[pid].read_typetree()
        sc = tt.get("InitialModule", {}).get("startColor", {})
        sc_state = int(sc.get("minMaxState", 0))
        sc_max = _unpack_rgba_u32(sc.get("maxColor", {}).get("rgba", 0xFFFFFFFF))
        sc_min = _unpack_rgba_u32(sc.get("minColor", {}).get("rgba", 0xFFFFFFFF))

        active_swatches: list[dict[str, Any]] = []
        leak_swatches: list[str] = []

        # In Unity 4 MinMaxGradient, state==0 (`kMMGConstant`) stores the constant color in `maxColor`
        start_candidates = [("start.max", sc_max)]
        if sc_state in (2, 3):
            start_candidates.append(("start.min", sc_min))
        for tag, col in start_candidates:
            leak, hdeg, sat = _is_forbidden_ps_color_key(col[:3])
            hx = _rgb_hex(col)
            active_swatches.append(
                {
                    "slot": tag,
                    "rgba": list(col),
                    "hex": hx,
                    "hue_deg": hdeg,
                    "sat": sat,
                    "is_leak": leak,
                }
            )
            if leak:
                leak_swatches.append(f"{tag}:{hx}")

        cm = tt.get("ColorModule", {})
        cm_enabled = bool(cm.get("enabled", False))
        if cm_enabled:
            grad_wrap = cm.get("gradient", {})
            cm_state = int(grad_wrap.get("minMaxState", 1))
            if cm_state in (1, 3):
                mg = grad_wrap.get("maxGradient", {})
                n_keys = int(mg.get("m_NumColorKeys", 0))
                for k_idx in range(min(8, n_keys)):
                    col = _unpack_rgba_u32(mg.get(f"key{k_idx}", {}).get("rgba", 0))
                    leak, hdeg, sat = _is_forbidden_ps_color_key(col[:3])
                    hx = _rgb_hex(col)
                    active_swatches.append(
                        {
                            "slot": f"grad.k{k_idx}",
                            "rgba": list(col),
                            "hex": hx,
                            "hue_deg": hdeg,
                            "sat": sat,
                            "is_leak": leak,
                        }
                    )
                    if leak:
                        leak_swatches.append(f"grad.k{k_idx}:{hx}")

        total_leaks += len(leak_swatches)
        if pid in (112, 113, 114):
            ps112_114_leaks += len(leak_swatches)

        tex_rgba = dec.decode_texture2d(tex_orig, "sharedassets4.assets", tex_pid)
        systems.append(
            {
                "pid": pid,
                "label": label,
                "subtitle": subtitle,
                "start_max_hex": _rgb_hex(sc_max),
                "color_module_enabled": cm_enabled,
                "swatches": active_swatches,
                "leak_swatches": leak_swatches,
                "leak_count": len(leak_swatches),
                "particle_tex_rgba": tex_rgba,
            }
        )

    return {
        "systems": systems,
        "total_leak_count": total_leaks,
        "ps112_114_leak_count": ps112_114_leaks,
    }


def evaluate_atlas_uv_and_iou(
    atlas_info: dict[str, Any],
    van_rgba: np.ndarray,
    mod_rgba: np.ndarray,
    r1_rgba: np.ndarray | None = None,
) -> dict[str, Any]:
    """Audit all sprites of a `UIAtlas` using exact `NGUIMath.ConvertToPixels` (`y0 = (1 - (y + h)) * th`)."""
    th_v, tw_v = van_rgba.shape[:2]
    th_m, tw_m = mod_rgba.shape[:2]
    mc = int(atlas_info["mCoordinates"])
    short = str(atlas_info["resource_key"]).replace("data/atlases/staticatlasesprefabs/", "")

    total_sprites = len(atlas_info["sprites"])
    vis_total = 0
    van_filled = 0
    mod_filled = 0
    r1_filled = 0
    empty_vis_mod: list[str] = []
    truncated_vis_mod: list[str] = []
    broken_vis_r1: list[str] = []

    van_covs: list[float] = []
    mod_covs: list[float] = []
    r1_covs: list[float] = []
    mod_ious: list[float] = []
    r1_ious: list[float] = []
    sprite_records: dict[str, dict[str, Any]] = {}

    for sp in atlas_info["sprites"]:
        sname = str(sp["name"])
        vx, vy, vw, vh = ngui_convert_to_pixels(sp["outer"], tw_v, th_v, mc)
        mx, my, mw, mh = ngui_convert_to_pixels(sp["outer"], tw_m, th_m, mc)

        vcrop = _crop_clamped_rgba(van_rgba, vx, vy, vw, vh)
        mcrop = _crop_clamped_rgba(mod_rgba, mx, my, mw, mh)

        vmask = vcrop[..., 3] > 8
        mmask = mcrop[..., 3] > 8
        v_px = int(vmask.sum())
        m_px = int(mmask.sum())
        v_cov = float(vmask.mean()) if vmask.size else 0.0
        m_cov = float(mmask.mean()) if mmask.size else 0.0

        is_visible_in_vanilla = v_px > 0
        is_mod_broken = False
        is_r1_broken = False
        iou_mod = 1.0
        iou_r1 = 1.0
        r_cov = 0.0

        if is_visible_in_vanilla:
            vis_total += 1
            van_filled += 1
            van_covs.append(v_cov)
            mod_covs.append(m_cov)

            if vmask.shape == mmask.shape:
                union_m = int((vmask | mmask).sum())
                iou_mod = float((vmask & mmask).sum()) / max(1, union_m)
            else:
                iou_mod = 0.0 if m_px == 0 else min(m_cov, v_cov) / max(1e-6, max(m_cov, v_cov))
            mod_ious.append(iou_mod)

            if m_px == 0:
                empty_vis_mod.append(sname)
                is_mod_broken = True
            else:
                mod_filled += 1
                vy, vx = np.where(vmask)
                my, mx = np.where(mmask)
                cshift_mod = float(
                    np.hypot(
                        float(vx.mean()) / max(1, vw) - float(mx.mean()) / max(1, mw),
                        float(vy.mean()) / max(1, vh) - float(my.mean()) / max(1, mh),
                    )
                )
                is_sculpted_crest = (short, sname) in {("windefeat", "victory_img"), ("windefeat", "defeat_img")}
                if is_sculpted_crest:
                    if m_cov < 0.18 or cshift_mod > 0.08:
                        truncated_vis_mod.append(sname)
                        is_mod_broken = True
                elif mc == 1 and iou_mod < 0.50 and m_cov < 0.65 * v_cov:
                    truncated_vis_mod.append(sname)
                    is_mod_broken = True
                elif mc == 0 and sname not in BMFONT_SPRITE_NAMES and m_px < max(1, int(0.12 * v_px)):
                    truncated_vis_mod.append(sname)
                    is_mod_broken = True

            if r1_rgba is not None:
                th_r, tw_r = r1_rgba.shape[:2]
                rx, ry, rw, rh = ngui_convert_to_pixels(sp["outer"], tw_r, th_r, mc)
                rcrop = _crop_clamped_rgba(r1_rgba, rx, ry, rw, rh)
                rmask = rcrop[..., 3] > 8
                r_px = int(rmask.sum())
                r_cov = float(rmask.mean()) if rmask.size else 0.0
                r1_covs.append(r_cov)
                if vmask.shape == rmask.shape:
                    union_r = int((vmask | rmask).sum())
                    iou_r1 = float((vmask & rmask).sum()) / max(1, union_r)
                else:
                    iou_r1 = 0.0
                r1_ious.append(iou_r1)
                if r_px > 0:
                    r1_filled += 1
                if r_px == 0 or (mc == 1 and iou_r1 < 0.50 and r_cov < 0.65 * v_cov):
                    broken_vis_r1.append(sname)
                    is_r1_broken = True

        sprite_records[sname] = {
            "name": sname,
            "rect_van": [vx, vy, vw, vh],
            "rect_mod": [mx, my, mw, mh],
            "visible_in_vanilla": is_visible_in_vanilla,
            "van_cov": round(v_cov, 4),
            "mod_cov": round(m_cov, 4),
            "r1_cov": round(r_cov, 4),
            "alpha_iou_mod": round(iou_mod, 4),
            "alpha_iou_r1": round(iou_r1, 4),
            "is_mod_broken": is_mod_broken,
            "is_r1_broken": is_r1_broken,
        }

    broken_mod_all = sorted(set(empty_vis_mod) | set(truncated_vis_mod))
    return {
        "short": short,
        "resource_key": atlas_info["resource_key"],
        "tex_origin": atlas_info["tex_origin"],
        "tex_file": atlas_info["tex_file"],
        "tex_pathID": int(atlas_info["tex_pathID"]),
        "mCoordinates": mc,
        "total_sprites": total_sprites,
        "visible_sprites": vis_total,
        "van_filled_sprites": van_filled,
        "mod_filled_sprites": mod_filled,
        "r1_filled_sprites": r1_filled if r1_rgba is not None else None,
        "empty_visible_sprites": empty_vis_mod,
        "truncated_visible_sprites": truncated_vis_mod,
        "broken_visible_sprites": broken_mod_all,
        "r1_broken_visible_sprites": broken_vis_r1 if r1_rgba is not None else [],
        "van_mean_alpha_cov": round(float(np.mean(van_covs)) if van_covs else 0.0, 4),
        "mod_mean_alpha_cov": round(float(np.mean(mod_covs)) if mod_covs else 0.0, 4),
        "r1_mean_alpha_cov": round(float(np.mean(r1_covs)) if r1_covs else 0.0, 4) if r1_rgba is not None else None,
        "mod_mean_alpha_iou": round(float(np.mean(mod_ious)) if mod_ious else 1.0, 4),
        "r1_mean_alpha_iou": round(float(np.mean(r1_ious)) if r1_ious else 1.0, 4) if r1_rgba is not None else None,
        "sprites": sprite_records,
    }


def audit_all_monobehaviour_m_scripts(
    van_dec: PackedArchiveDecoder,
    mod_dec: PackedArchiveDecoder,
    r1_dec: PackedArchiveDecoder | None = None,
) -> dict[str, Any]:
    """Scan all `2,235` APK+OBB Data containers (`2,252+` total archive files) via `UnityPy`
    and verify `0` `MonoBehaviour m_Script` PPtr drift or raw truncation across all `24,982` objects.
    """
    apk_serialized = [
        ("APK", "assets/bin/Data/mainData"),
        ("APK", "assets/bin/Data/sharedassets0.assets"),
        ("APK", "assets/bin/Data/unity default resources"),
        ("APK", "assets/bin/Data/Resources/unity_builtin_extra"),
    ]
    seen_obb: set[str] = set()
    obb_logical_all: set[str] = set()
    containers: list[tuple[str, str]] = list(apk_serialized)

    for fn in sorted(van_dec.zf_obb.namelist()):
        if fn.endswith("/"):
            continue
        base = fn.split(".split")[0] if ".split" in fn else fn
        obb_logical_all.add(base)
        if base.endswith((".mp4", ".mov", ".resS")):
            continue
        if base not in seen_obb:
            seen_obb.add(base)
            containers.append(("OBB", base))

    apk_extra_data_files = 0
    if van_dec.zf_apk is not None:
        for fn in van_dec.apk_names:
            if fn in (
                "assets/bin/Data/PlayerConnectionConfigFile",
                "assets/bin/Data/splash.png",
                "assets/bin/Data/settings.xml",
            ):
                apk_extra_data_files += 1

    # Canonical container count: 4 APK serialized + 1 APK PlayerConnectionConfigFile + 2,230 OBB = 2,235
    canonical_container_count = len(containers) + (
        1 if van_dec.zf_apk is not None and "assets/bin/Data/PlayerConnectionConfigFile" in van_dec.apk_names else 0
    )
    total_logical_files = len(obb_logical_all) + len(apk_serialized) + apk_extra_data_files

    total_monobehaviours = 0
    mod_modified_containers = 0
    mod_corrupted: list[dict[str, Any]] = []
    level6_mod_corrupted = 0
    r1_corrupted_count = 0
    r1_level6_corrupted = 0

    for orig, rel in containers:
        vb = van_dec.read_asset_bytes(orig, rel)
        sf_v = list(UnityPy.load(vb).files.values())[0]
        mb = mod_dec.read_asset_bytes(orig, rel)
        sf_m = sf_v if mb == vb else list(UnityPy.load(mb).files.values())[0]
        if sf_m is not sf_v:
            mod_modified_containers += 1

        sf_r = None
        if r1_dec is not None:
            rb = r1_dec.read_asset_bytes(orig, rel)
            sf_r = sf_v if rb == vb else list(UnityPy.load(rb).files.values())[0]

        for pid, obj_v in sf_v.objects.items():
            if obj_v.type.name != "MonoBehaviour":
                continue
            total_monobehaviours += 1

            if sf_m is not sf_v or sf_r is not None:
                rv = bytes(obj_v.get_raw_data())
                if len(rv) < 20:
                    continue
                v_sfid, v_spid = struct.unpack_from("<ii", rv, 12)

                if sf_m is not sf_v:
                    obj_m = sf_m.objects.get(pid)
                    if obj_m is None:
                        mod_corrupted.append({"origin": orig, "container": rel, "pid": pid, "reason": "missing_mb"})
                        if rel.endswith("level6"):
                            level6_mod_corrupted += 1
                    else:
                        rm = bytes(obj_m.get_raw_data())
                        m_sfid, m_spid = struct.unpack_from("<ii", rm, 12) if len(rm) >= 20 else (-1, -1)
                        if (m_sfid, m_spid) != (v_sfid, v_spid) or (len(rv) > 24 and len(rm) <= 24):
                            mod_corrupted.append(
                                {
                                    "origin": orig,
                                    "container": rel,
                                    "pid": int(pid),
                                    "vanilla_script": [int(v_sfid), int(v_spid)],
                                    "modded_script": [int(m_sfid), int(m_spid)],
                                    "vanilla_len": len(rv),
                                    "modded_len": len(rm),
                                }
                            )
                            if rel.endswith("level6"):
                                level6_mod_corrupted += 1

                if sf_r is not None and sf_r is not sf_v:
                    obj_r = sf_r.objects.get(pid)
                    if obj_r is None:
                        r1_corrupted_count += 1
                        if rel.endswith("level6"):
                            r1_level6_corrupted += 1
                    else:
                        rr = bytes(obj_r.get_raw_data())
                        r_sfid, r_spid = struct.unpack_from("<ii", rr, 12) if len(rr) >= 20 else (-1, -1)
                        if (r_sfid, r_spid) != (v_sfid, v_spid) or (len(rv) > 24 and len(rr) <= 24):
                            r1_corrupted_count += 1
                            if rel.endswith("level6"):
                                r1_level6_corrupted += 1

    return {
        "serialized_containers_scanned": len(containers),
        "canonical_unity_containers": canonical_container_count,
        "total_logical_archive_files": total_logical_files,
        "modified_containers_count": mod_modified_containers,
        "total_monobehaviours": total_monobehaviours,
        "corrupted_m_script_count": len(mod_corrupted),
        "level6_corrupted_count": level6_mod_corrupted,
        "corrupted_samples": mod_corrupted[:20],
        "r1_corrupted_m_script_count": r1_corrupted_count if r1_dec is not None else None,
        "r1_level6_corrupted_count": r1_level6_corrupted if r1_dec is not None else None,
    }


def audit_packaging_and_apk_signatures(obb_path: Path, apk_path: Path | None) -> dict[str, Any]:
    """Verify OBB `<= 195.00 MiB`, `26/26 ZIP_STORED`, `0 .dll.bak`, `settings.xml` MD5, and `apksigner v1..v4`."""
    size_bytes = obb_path.stat().st_size
    size_mib = round(size_bytes / (1024.0 * 1024.0), 3)
    tail_md5 = obbp.obb_tail_md5(obb_path)
    with zipfile.ZipFile(obb_path, "r") as zo:
        stored_cnt = sum(1 for info in zo.infolist() if info.compress_type == zipfile.ZIP_STORED)
        total_zip_entries = len(zo.infolist())

    bak_entries: list[str] = []
    xml_md5 = None
    md5_match = False
    v1 = v2 = v3 = v4 = False
    idsig_present = False

    if apk_path is not None and apk_path.is_file():
        with zipfile.ZipFile(apk_path, "r") as za:
            bak_entries = [n for n in za.namelist() if n.lower().endswith(".bak")]
            if "assets/bin/Data/settings.xml" in za.namelist():
                xml_txt = za.read("assets/bin/Data/settings.xml").decode("utf-8", errors="replace")
                m = re.search(r'<bool\s+name="([0-9a-fA-F]{32})"\s*>\s*True\s*</bool>', xml_txt)
                if m:
                    xml_md5 = m.group(1).lower()
                    md5_match = xml_md5 == tail_md5

        idsig = apk_path.resolve().with_name(apk_path.name + ".idsig")
        idsig_present = idsig.is_file()
        apksigner = shutil.which("apksigner")
        if apksigner:
            cmd = [apksigner, "verify", "--verbose"]
            if idsig_present:
                cmd.extend(["--v4-signature-file", str(idsig)])
            cmd.append(str(apk_path.resolve()))
            proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
            out = (proc.stdout or "") + "\n" + (proc.stderr or "")
            v1 = "Verified using v1 scheme (JAR signing): true" in out
            v2 = "Verified using v2 scheme (APK Signature Scheme v2): true" in out
            v3 = "Verified using v3 scheme (APK Signature Scheme v3): true" in out
            v4 = "Verified using v4 scheme (APK Signature Scheme v4): true" in out

    return {
        "obb_path": str(obb_path),
        "obb_size_bytes": size_bytes,
        "obb_size_mib": size_mib,
        "obb_budget_ceiling_mib": OBB_MAX_SIZE_MIB,
        "obb_within_budget": size_mib <= OBB_MAX_SIZE_MIB,
        "obb_headroom_mib": round(OBB_MAX_SIZE_MIB - size_mib, 3),
        "stored_streaming_entries": stored_cnt,
        "expected_stored_entries": EXPECTED_STORED_ENTRIES,
        "total_obb_zip_entries": total_zip_entries,
        "obb_tail_65558_md5": tail_md5,
        "apk_path": str(apk_path) if apk_path else None,
        "apk_settings_md5": xml_md5,
        "apk_obb_md5_match": md5_match,
        "apk_bak_entries": bak_entries,
        "apk_bak_count": len(bak_entries),
        "idsig_present": idsig_present,
        "v1": v1,
        "v2": v2,
        "v3": v3,
        "v4": v4,
    }


# =============================================================================
# 2. Pure Zero-Synthetic-Tint Rendering Helpers (Checkerboard, UV Boxes, Loader)
# =============================================================================

def _make_checkerboard_rgb(w: int, h: int, cell: int = 10) -> np.ndarray:
    yy = (np.arange(h)[:, None] // cell) & 1
    xx = (np.arange(w)[None, :] // cell) & 1
    parity = yy ^ xx
    c0 = np.array([15, 18, 24], dtype=np.uint8)
    c1 = np.array([25, 29, 38], dtype=np.uint8)
    return np.where(parity[..., None] == 1, c1, c0)


def _composite_rgba_over_checker(rgba_u8: np.ndarray, box_w: int, box_h: int, *, cell: int = 8) -> tuple[Image.Image, tuple[int, int, int, int]]:
    """Fit `rgba_u8` proportionally inside `(box_w, box_h)` over a subtle dark obsidian checkerboard without any color tint."""
    th, tw = rgba_u8.shape[:2]
    scale = min(float(box_w) / max(1, tw), float(box_h) / max(1, th))
    rw = max(1, int(round(tw * scale)))
    rh = max(1, int(round(th * scale)))
    ox = (box_w - rw) // 2
    oy = (box_h - rh) // 2

    bg = Image.fromarray(_make_checkerboard_rgb(box_w, box_h, cell=cell), mode="RGB").convert("RGBA")
    interp = Image.Resampling.NEAREST if (tw <= 64 and th <= 64) else Image.Resampling.LANCZOS
    fg = Image.fromarray(rgba_u8, mode="RGBA").resize((rw, rh), resample=interp)
    bg.alpha_composite(fg, dest=(ox, oy))
    return bg.convert("RGB"), (ox, oy, rw, rh)


def _render_uv_boxed_atlas_panel(
    rgba_u8: np.ndarray,
    atlas_info: dict[str, Any],
    sprite_eval: dict[str, dict[str, Any]],
    panel_w: int,
    panel_h: int,
    *,
    uv_color: tuple[int, int, int],
    broken_field: str | None = None,
) -> Image.Image:
    """Render an OBB-decoded `UIAtlas` texture with exact `NGUIMath.ConvertToPixels` UV outlines drawn on top."""
    panel_img, (ox, oy, rw, rh) = _composite_rgba_over_checker(rgba_u8, panel_w, panel_h, cell=8)
    draw = ImageDraw.Draw(panel_img)
    th, tw = rgba_u8.shape[:2]
    mc = int(atlas_info["mCoordinates"])
    sx = float(rw) / max(1, tw)
    sy = float(rh) / max(1, th)

    draw.rectangle([ox, oy, ox + rw - 1, oy + rh - 1], outline=(55, 64, 82), width=1)

    broken_boxes: list[tuple[int, int, int, int]] = []
    for sp in atlas_info["sprites"]:
        sname = str(sp["name"])
        rec = sprite_eval.get(sname, {})
        if not rec.get("visible_in_vanilla", True):
            continue
        px0, py0, pw, ph = ngui_convert_to_pixels(sp["outer"], tw, th, mc)
        bx0 = ox + int(round(px0 * sx))
        by0 = oy + int(round(py0 * sy))
        bx1 = ox + max(int(round(px0 * sx)) + 1, int(round((px0 + pw) * sx)) - 1)
        by1 = oy + max(int(round(py0 * sy)) + 1, int(round((py0 + ph) * sy)) - 1)
        bx0 = max(ox, min(ox + rw - 1, bx0))
        by0 = max(oy, min(oy + rh - 1, by0))
        bx1 = max(bx0, min(ox + rw - 1, bx1))
        by1 = max(by0, min(oy + rh - 1, by1))

        if broken_field and rec.get(broken_field, False):
            broken_boxes.append((bx0, by0, bx1, by1))
        else:
            draw.rectangle([bx0, by0, bx1, by1], outline=uv_color, width=1)

    for bx0, by0, bx1, by1 in broken_boxes:
        draw.rectangle([bx0, by0, bx1, by1], outline=COLOR_CRIMSON, width=2)
        if (bx1 - bx0) >= 8 and (by1 - by0) >= 8:
            draw.line([bx0 + 1, by0 + 1, bx1 - 1, by1 - 1], fill=COLOR_CRIMSON, width=1)

    return panel_img


def _render_level3_static_loader_composite(
    dec: PackedArchiveDecoder,
    atlas_locks: dict[str, Any],
    w: int,
    h: int,
) -> Image.Image:
    """Composite the `level3` `StaticLoader` scene (`512x512`, `b`, `sh2`, `sh1`, `xp_border`, `xp_color`)
    strictly from un-tinted OBB-decoded `loader` (`sa4:13`) & `interface` (`sa4:12`) sprites via `NGUIMath.ConvertToPixels`.
    """
    a_loader = atlas_locks["data/atlases/staticatlasesprefabs/loader"]
    a_iface = atlas_locks["data/atlases/staticatlasesprefabs/interface"]
    tex_loader = dec.decode_texture2d(a_loader["tex_origin"], a_loader["tex_file"], int(a_loader["tex_pathID"]))
    tex_iface = dec.decode_texture2d(a_iface["tex_origin"], a_iface["tex_file"], int(a_iface["tex_pathID"]))

    tl_h, tl_w = tex_loader.shape[:2]
    ti_h, ti_w = tex_iface.shape[:2]
    sp_loader = {s["name"]: s for s in a_loader["sprites"]}
    sp_iface = {s["name"]: s for s in a_iface["sprites"]}

    def _get_sp(tex: np.ndarray, tw: int, th: int, sp_map: dict[str, Any], name: str, mc: int) -> Image.Image:
        s = sp_map[name]
        x0, y0, sw, sh = ngui_convert_to_pixels(s["outer"], tw, th, mc)
        return Image.fromarray(_crop_clamped_rgba(tex, x0, y0, sw, sh), mode="RGBA")

    # Virtual NGUI 2D Root is 768 px tall (`scale = 0.0026041667 = 2 / 768`); fit cleanly into `(w, h)`
    canvas = Image.fromarray(_make_checkerboard_rgb(w, h, cell=10), mode="RGB").convert("RGBA")
    cx, cy = w // 2, h // 2 - 4
    sc = min(float(w) / 760.0, float(h) / 560.0)

    def _place_centered(im: Image.Image, ngui_x: float, ngui_y: float, ngui_w: float, ngui_h: float) -> None:
        dw = max(2, int(round(ngui_w * sc)))
        dh = max(2, int(round(ngui_h * sc)))
        resized = im.resize((dw, dh), resample=Image.Resampling.LANCZOS)
        px = int(round(cx + ngui_x * sc - dw / 2.0))
        py = int(round(cy - ngui_y * sc - dh / 2.0))
        canvas.alpha_composite(resized, dest=(px, py))

    # Depth 0: BackPictures (`512x512`, scale 256x256 at (0, 0))
    _place_centered(_get_sp(tex_loader, tl_w, tl_h, sp_loader, "512x512", 1), 0.0, 0.0, 256.0, 256.0)
    # Depth 1: Back (`b` outer portal frame, scale 520x520 cropped to viewport around (2, 8))
    _place_centered(_get_sp(tex_loader, tl_w, tl_h, sp_loader, "b", 1), 2.0, 8.0, 500.0, 500.0)
    # Depth 3: S2 (`sh2` large gear, scale 426x426 at (0, 0))
    _place_centered(_get_sp(tex_loader, tl_w, tl_h, sp_loader, "sh2", 1), 0.0, 0.0, 426.0, 426.0)
    # Depth 4: S1 (`sh1` small gear, scale 63x63 at (-173.8, 0))
    _place_centered(_get_sp(tex_loader, tl_w, tl_h, sp_loader, "sh1", 1), -173.8, 0.0, 63.0, 63.0)
    # Progress Bar (`xp_border` 148x10 + `xp_color` 110x6 at bottom)
    if "xp_border" in sp_iface:
        _place_centered(_get_sp(tex_iface, ti_w, ti_h, sp_iface, "xp_border", 0), 0.0, -215.0, 220.0, 14.0)
    if "xp_color" in sp_iface:
        _place_centered(_get_sp(tex_iface, ti_w, ti_h, sp_iface, "xp_color", 0), -24.0, -215.0, 168.0, 10.0)

    out = canvas.convert("RGB")
    drw = ImageDraw.Draw(out)
    drw.rectangle([0, 0, w - 1, h - 1], outline=(58, 66, 84), width=1)
    return out


def _draw_pill_badge(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    fg: tuple[int, int, int],
    bg: tuple[int, int, int],
    border: tuple[int, int, int],
    *,
    pad_x: int = 10,
    pad_y: int = 4,
) -> int:
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    bw = tw + 2 * pad_x
    bh = th + 2 * pad_y
    draw.rounded_rectangle([x, y, x + bw, y + bh], radius=6, fill=bg, outline=border, width=1)
    draw.text((x + pad_x - bbox[0], y + pad_y - bbox[1]), text, font=font, fill=fg)
    return bw


# =============================================================================
# 3. Full `2400 × 1980` Contact Sheet Builder & Strict Verification Engine
# =============================================================================

def _resolve_effective_r1_obb(
    modded_obb_path: Path,
    r1_broken_obb_path: Path | None,
) -> tuple[Path | None, Path | None]:
    """Resolve optional `r1` broken snapshot OBB+APK deterministically."""
    if r1_broken_obb_path is not None and Path(r1_broken_obb_path).is_file():
        r1_obb = Path(r1_broken_obb_path)
        r1_apk = _resolve_companion_apk(r1_obb, DEFAULT_R1_SNAPSHOT_APK)
        return r1_obb, r1_apk

    if DEFAULT_R1_SNAPSHOT_OBB.is_file():
        mod_resolved = Path(modded_obb_path).resolve()
        r1_resolved = DEFAULT_R1_SNAPSHOT_OBB.resolve()
        if mod_resolved != r1_resolved:
            if (
                mod_resolved.stat().st_size != r1_resolved.stat().st_size
                or obbp.obb_tail_md5(mod_resolved) != obbp.obb_tail_md5(r1_resolved)
            ):
                r1_apk = DEFAULT_R1_SNAPSHOT_APK if DEFAULT_R1_SNAPSHOT_APK.is_file() else None
                return DEFAULT_R1_SNAPSHOT_OBB, r1_apk
    return None, None


def _build_faz6_r2_contact_sheet_and_report(
    *,
    vanilla_obb_path: Path,
    modded_obb_path: Path,
    strict: bool,
    vanilla_apk_path: Path | None,
    modded_apk_path: Path | None,
    r1_broken_obb_path: Path | None,
    proof_png_label: str,
) -> tuple[Image.Image, dict[str, Any]]:
    van_obb = Path(vanilla_obb_path)
    mod_obb = Path(modded_obb_path)
    van_apk = Path(vanilla_apk_path) if (vanilla_apk_path and Path(vanilla_apk_path).is_file()) else DEFAULT_VANILLA_APK
    mod_apk = (
        Path(modded_apk_path)
        if (modded_apk_path and Path(modded_apk_path).is_file())
        else _resolve_companion_apk(mod_obb, van_apk)
    )
    eff_r1_obb, eff_r1_apk = _resolve_effective_r1_obb(mod_obb, r1_broken_obb_path)

    atlas_locks: dict[str, Any] = json.loads(ATLAS_UV_LOCK_PATH.read_text(encoding="utf-8"))["atlases"]
    canonical_24_keys = sorted(
        k
        for k in atlas_locks
        if not k.startswith("data/atlases/staticatlasesprefabs/map/")
        and k != "data/atlases/staticatlasesprefabs/lang"
    )

    f_hdr = _get_font(TR_FONT_SERIF_BOLD, 24)
    f_sub = _get_font(TR_FONT_SANS_REG, 13)
    f_card_t = _get_font(TR_FONT_SANS_BOLD, 14)
    f_card_s = _get_font(TR_FONT_SANS_REG, 11)
    f_card_b = _get_font(TR_FONT_SANS_BOLD, 11)
    f_tiny = _get_font(TR_FONT_SANS_REG, 10)
    f_tiny_b = _get_font(TR_FONT_SANS_BOLD, 10)
    f_sec_t = _get_font(TR_FONT_SERIF_BOLD, 16)
    f_badge_t = _get_font(TR_FONT_SANS_BOLD, 13)
    f_badge_s = _get_font(TR_FONT_SANS_REG, 12)

    canvas = Image.new("RGB", (PROOF_WIDTH, PROOF_HEIGHT), PROOF_BG_RGB)
    draw = ImageDraw.Draw(canvas)

    with PackedArchiveDecoder(van_obb, van_apk) as van_dec, PackedArchiveDecoder(mod_obb, mod_apk) as mod_dec:
        r1_ctx = PackedArchiveDecoder(eff_r1_obb, eff_r1_apk) if eff_r1_obb is not None else None
        try:
            # -----------------------------------------------------------------
            # A. Decode & Audit All 24 Canonical UIAtlases + 9 `mCoordinates==1`
            # -----------------------------------------------------------------
            atlas_24_reports: dict[str, dict[str, Any]] = {}
            decoded_nine_cache: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray | None, dict[str, Any], dict[str, Any]]] = {}

            for ak in canonical_24_keys:
                ai = atlas_locks[ak]
                v_tex, v_meta = van_dec.decode_tex2d_with_meta(ai["tex_origin"], ai["tex_file"], int(ai["tex_pathID"]))
                m_tex, m_meta = mod_dec.decode_tex2d_with_meta(ai["tex_origin"], ai["tex_file"], int(ai["tex_pathID"]))
                r_tex = (
                    r1_ctx.decode_texture2d(ai["tex_origin"], ai["tex_file"], int(ai["tex_pathID"]))
                    if r1_ctx is not None
                    else None
                )
                ev = evaluate_atlas_uv_and_iou(ai, v_tex, m_tex, r_tex)
                ev["van_format"] = v_meta["format"]
                ev["mod_format"] = m_meta["format"]
                ev["mod_dims"] = [m_meta["width"], m_meta["height"]]
                atlas_24_reports[ak] = ev
                if any(spec["resource_key"] == ak for spec in NINE_MCOORD1_ATLAS_SPECS):
                    decoded_nine_cache[ak] = (v_tex, m_tex, r_tex, v_meta, m_meta)

            # -----------------------------------------------------------------
            # B. Decode & Audit `APK:sharedassets0.assets:2` + `OBB:level3`
            # -----------------------------------------------------------------
            sa0_van_rgba, sa0_van_meta = van_dec.decode_tex2d_with_meta("APK", "sharedassets0.assets", 2)
            sa0_mod_rgba, sa0_mod_meta = mod_dec.decode_tex2d_with_meta("APK", "sharedassets0.assets", 2)
            sa0_van_hsv = scan_extended_palette_hsv(sa0_van_rgba)
            sa0_mod_hsv = scan_extended_palette_hsv(sa0_mod_rgba)

            l3_van_ps = inspect_level3_particle_systems(van_dec)
            l3_mod_ps = inspect_level3_particle_systems(mod_dec)

            l3_van_comp = _render_level3_static_loader_composite(van_dec, atlas_locks, 368, 206)
            l3_mod_comp = _render_level3_static_loader_composite(mod_dec, atlas_locks, 368, 206)

            # -----------------------------------------------------------------
            # C. Audit `2,235` Containers (`24,982` `MonoBehaviour`s) & Packaging
            # -----------------------------------------------------------------
            m_script_audit = audit_all_monobehaviour_m_scripts(van_dec, mod_dec, r1_ctx)
            pkg_audit = audit_packaging_and_apk_signatures(mod_obb, mod_apk)

            # Aggregate 9 `mCoordinates == 1` & 24/24 UIAtlas lock metrics
            nine_reports = [atlas_24_reports[s["resource_key"]] for s in NINE_MCOORD1_ATLAS_SPECS]
            nine_empty_count = sum(len(r["empty_visible_sprites"]) for r in nine_reports)
            nine_trunc_count = sum(len(r["truncated_visible_sprites"]) for r in nine_reports)
            nine_broken_count = sum(len(r["broken_visible_sprites"]) for r in nine_reports)
            nine_intact_atlases = sum(1 for r in nine_reports if not r["broken_visible_sprites"])
            nine_mean_iou = round(float(np.mean([r["mod_mean_alpha_iou"] for r in nine_reports])), 4)

            all24_empty_count = sum(len(r["empty_visible_sprites"]) for r in atlas_24_reports.values())
            all24_broken_count = sum(len(r["broken_visible_sprites"]) for r in atlas_24_reports.values())
            all24_intact_atlases = sum(1 for r in atlas_24_reports.values() if not r["broken_visible_sprites"])
            all24_vis_sprites = sum(int(r["visible_sprites"]) for r in atlas_24_reports.values())
            all24_filled_sprites = sum(int(r["mod_filled_sprites"]) for r in atlas_24_reports.values())
            r1_all24_broken = (
                sum(len(r["r1_broken_visible_sprites"]) for r in atlas_24_reports.values())
                if r1_ctx is not None
                else None
            )

            strict_violations: list[str] = []
            if nine_empty_count > 0 or nine_broken_count > 0:
                bad_list = [
                    f"{r['short']}(boş={len(r['empty_visible_sprites'])}, kesik={len(r['truncated_visible_sprites'])})"
                    for r in nine_reports
                    if r["broken_visible_sprites"]
                ]
                strict_violations.append(
                    f"9/9 mCoordinates==1 UIAtlas kilidi ihlali ({nine_broken_count} bozuk sprite): {', '.join(bad_list)}"
                )
            if all24_empty_count > 0 or all24_broken_count > 0:
                strict_violations.append(
                    f"24/24 UIAtlas Alfa-IoU kilidi ihlali: boş={all24_empty_count}, kesik/bozuk={all24_broken_count}"
                )
            if (
                sa0_mod_hsv["purple_ratio"] != 0.0
                or sa0_mod_hsv["cyan_ratio"] != 0.0
                or sa0_mod_hsv["blue_ratio"] != 0.0
            ):
                strict_violations.append(
                    f"APK:sharedassets0.assets:2 mavi/mor/camgöbeği sızıntısı: "
                    f"blue={sa0_mod_hsv['blue_ratio']}, cyan={sa0_mod_hsv['cyan_ratio']}, purple={sa0_mod_hsv['purple_ratio']}"
                )
            if l3_mod_ps["ps112_114_leak_count"] > 0 or l3_mod_ps["total_leak_count"] > 0:
                strict_violations.append(
                    f"OBB:level3 PS:111..114 mavi/lime/mor sızıntısı: {l3_mod_ps['total_leak_count']} anahtar"
                )
            if m_script_audit["corrupted_m_script_count"] > 0:
                strict_violations.append(
                    f"MonoBehaviour m_Script bozulması: {m_script_audit['corrupted_m_script_count']} nesne "
                    f"(level6={m_script_audit['level6_corrupted_count']})"
                )
            if not pkg_audit["obb_within_budget"] or pkg_audit["stored_streaming_entries"] != EXPECTED_STORED_ENTRIES:
                strict_violations.append(
                    f"OBB LOCK-02 ihlali: size={pkg_audit['obb_size_mib']} MiB, ZIP_STORED={pkg_audit['stored_streaming_entries']}/26"
                )
            if pkg_audit["apk_bak_count"] > 0:
                strict_violations.append(f"APK LOCK-04 .bak sızıntısı: {pkg_audit['apk_bak_entries']}")

            if strict and strict_violations:
                raise AssertionError(
                    "FAZ 6 R2 HOTFIX STRICT PROOF DOĞRULAMA HATASI:\n  - " + "\n  - ".join(strict_violations)
                )

            # =================================================================
            # D. Draw Top Header Bar (`y = 0 .. 76`)
            # =================================================================
            draw.rectangle([0, 0, PROOF_WIDTH - 1, 74], fill=(15, 18, 25))
            draw.line([0, 75, PROOF_WIDTH - 1, 75], fill=COLOR_AMBER_BRD, width=2)

            draw.text(
                (24, 12),
                "FIRST WOOD WAR v2.4 (vc53) — FAZ 6 HOTFIX r2: 9 mCoordinates==1 UI ATLASI & YÜKLEME EKRANI PAFTASI",
                font=f_hdr,
                fill=COLOR_GOLD_HDR,
            )
            mode_lbl = "3'lü Görünüm: Vanilya / R1 Hata / R2 Onarılmış" if r1_ctx is not None else "2'li Görünüm: ÖNCE (Vanilya UV) vs SONRA (Paket OBB UV)"
            draw.text(
                (24, 46),
                f"Sıfır Yapay Boyama (synthetic_tinting_used = False) · NGUIMath.ConvertToPixels (y0 = (1 - (y + h)) * th) · {mode_lbl} · MAE == 0.0",
                font=f_sub,
                fill=COLOR_IVORY_HDR,
            )

            all_pass = len(strict_violations) == 0
            hdr_badge_txt = (
                f"HOTFIX r2 GEÇTİ · 9/9 ATLAS SAĞLAM · 0 m_Script SAPMA"
                if all_pass
                else f"TANI MODU (strict=False) · {len(strict_violations)} KİLİT UYARISI"
            )
            hb_fg = COLOR_EMERALD if all_pass else COLOR_CRIMSON
            hb_bg = (18, 44, 30) if all_pass else (52, 18, 20)
            _draw_pill_badge(draw, PROOF_WIDTH - 492, 20, hdr_badge_txt, f_card_b, hb_fg, hb_bg, hb_fg, pad_x=14, pad_y=8)

            # =================================================================
            # E. Upper & Middle Section: `3 × 3` Grid (`9 / 9` `mCoordinates==1`)
            # =================================================================
            card_w = 772
            card_h = 434
            col_xs = (24, 814, 1604)
            row_ys = (84, 530, 976)

            for idx, spec in enumerate(NINE_MCOORD1_ATLAS_SPECS):
                r_idx, c_idx = divmod(idx, 3)
                cx0 = col_xs[c_idx]
                cy0 = row_ys[r_idx]
                ak = spec["resource_key"]
                ai = atlas_locks[ak]
                ev = atlas_24_reports[ak]
                v_tex, m_tex, r_tex, v_meta, m_meta = decoded_nine_cache[ak]
                card_ok = len(ev["broken_visible_sprites"]) == 0

                # Card container & header strip
                brd_col = COLOR_AMBER_BRD if card_ok else COLOR_CRIMSON
                draw.rounded_rectangle(
                    [cx0, cy0, cx0 + card_w - 1, cy0 + card_h - 1],
                    radius=8,
                    fill=COLOR_CARD_BG,
                    outline=brd_col,
                    width=2 if not card_ok else 1,
                )
                draw.rounded_rectangle(
                    [cx0 + 1, cy0 + 1, cx0 + card_w - 2, cy0 + 34],
                    radius=7,
                    fill=(23, 27, 36),
                )
                draw.line([cx0 + 1, cy0 + 34, cx0 + card_w - 2, cy0 + 34], fill=COLOR_DIVIDER, width=1)

                draw.text(
                    (cx0 + 10, cy0 + 8),
                    f"KART {spec['card_idx']} · {spec['title_tr']}",
                    font=f_card_t,
                    fill=COLOR_GOLD_HDR,
                )
                fmt_badge = f"{m_meta['width']}×{m_meta['height']} · {m_meta['format']}"
                fb_bbox = draw.textbbox((0, 0), fmt_badge, font=f_tiny_b)
                draw.text(
                    (cx0 + card_w - (fb_bbox[2] - fb_bbox[0]) - 10, cy0 + 11),
                    fmt_badge,
                    font=f_tiny_b,
                    fill=COLOR_SLATE_SUB,
                )

                # Side-by-side UV-boxed full atlas views (3-col if R1 distinct, else 2-col)
                atlas_top = cy0 + 40
                atlas_box_h = 224
                if r_tex is not None:
                    pw = 244
                    pxs = (cx0 + 10, cx0 + 264, cx0 + 518)
                    panels = [
                        (
                            v_tex,
                            f"ÖNCE · Vanilya ({ev['van_filled_sprites']}/{ev['visible_sprites']})",
                            COLOR_CYAN_UV,
                            None,
                            COLOR_CYAN_UV,
                        ),
                        (
                            r_tex,
                            f"R1 KESİK ({ev['r1_filled_sprites']}/{ev['visible_sprites']} · {len(ev['r1_broken_visible_sprites'])} hata)",
                            (180, 150, 80),
                            "is_r1_broken",
                            COLOR_CRIMSON,
                        ),
                        (
                            m_tex,
                            f"SONRA · R2 ({ev['mod_filled_sprites']}/{ev['visible_sprites']})",
                            COLOR_GOLD_UV,
                            "is_mod_broken",
                            COLOR_EMERALD if card_ok else COLOR_CRIMSON,
                        ),
                    ]
                else:
                    pw = 370
                    pxs = (cx0 + 10, cx0 + 392)
                    panels = [
                        (
                            v_tex,
                            f"ÖNCE · Vanilya OBB ({v_meta['format']} · Dolu: {ev['van_filled_sprites']}/{ev['visible_sprites']})",
                            COLOR_CYAN_UV,
                            None,
                            COLOR_CYAN_UV,
                        ),
                        (
                            m_tex,
                            f"SONRA · Paket OBB ({m_meta['format']} · Dolu: {ev['mod_filled_sprites']}/{ev['visible_sprites']})",
                            COLOR_GOLD_UV,
                            "is_mod_broken",
                            COLOR_EMERALD if card_ok else COLOR_CRIMSON,
                        ),
                    ]

                for p_px, (p_tex, p_cap, p_uv_col, p_brk_key, p_cap_col) in zip(pxs, panels):
                    draw.text((p_px + 2, atlas_top), p_cap, font=f_tiny_b, fill=p_cap_col)
                    p_img = _render_uv_boxed_atlas_panel(
                        p_tex,
                        ai,
                        ev["sprites"],
                        pw,
                        atlas_box_h - 16,
                        uv_color=p_uv_col,
                        broken_field=p_brk_key,
                    )
                    canvas.paste(p_img, (p_px, atlas_top + 15))

                # Zoomed `NGUIMath.ConvertToPixels` Sprite Showcase Strip (`Önce -> Sonra` crops, ZERO synthetic tint)
                strip_y = cy0 + 268
                strip_h = 114
                draw.rounded_rectangle(
                    [cx0 + 10, strip_y, cx0 + card_w - 10, strip_y + strip_h],
                    radius=6,
                    fill=COLOR_PANEL_BG,
                    outline=COLOR_DIVIDER,
                    width=1,
                )
                draw.text(
                    (cx0 + 16, strip_y + 4),
                    "NGUIMath.ConvertToPixels Yakın Çekim (y0 = (1 - (y + h)) * th · Vanilya -> Paket OBB):",
                    font=f_tiny,
                    fill=COLOR_SLATE_SUB,
                )

                sp_by_name = {s["name"]: s for s in ai["sprites"]}
                sh_names = [n for n in spec["showcase_sprites"] if n in sp_by_name][:4]
                n_sh = max(1, len(sh_names))
                slot_w = (card_w - 32) // n_sh
                th_v, tw_v = v_tex.shape[:2]
                th_m, tw_m = m_tex.shape[:2]

                for s_i, s_nm in enumerate(sh_names):
                    sx0 = cx0 + 16 + s_i * slot_w
                    sy0 = strip_y + 20
                    sp_obj = sp_by_name[s_nm]
                    vx, vy, vw, vh = ngui_convert_to_pixels(sp_obj["outer"], tw_v, th_v, 1)
                    mx, my, mw, mh = ngui_convert_to_pixels(sp_obj["outer"], tw_m, th_m, 1)
                    vc = _crop_clamped_rgba(v_tex, vx, vy, vw, vh)
                    mc_arr = _crop_clamped_rgba(m_tex, mx, my, mw, mh)

                    sub_w = max(28, (slot_w - 18) // 2)
                    sub_h = 68
                    vim, _ = _composite_rgba_over_checker(vc, sub_w, sub_h, cell=6)
                    mim, _ = _composite_rgba_over_checker(mc_arr, sub_w, sub_h, cell=6)
                    canvas.paste(vim, (sx0, sy0))
                    canvas.paste(mim, (sx0 + sub_w + 6, sy0))

                    s_rec = ev["sprites"].get(s_nm, {})
                    s_bad = bool(s_rec.get("is_mod_broken", False))
                    draw.rectangle([sx0, sy0, sx0 + sub_w - 1, sy0 + sub_h - 1], outline=COLOR_CYAN_UV, width=1)
                    draw.rectangle(
                        [sx0 + sub_w + 6, sy0, sx0 + 2 * sub_w + 5, sy0 + sub_h - 1],
                        outline=COLOR_CRIMSON if s_bad else COLOR_GOLD_UV,
                        width=2 if s_bad else 1,
                    )
                    lbl_short = s_nm if len(s_nm) <= 18 else (s_nm[:16] + "..")
                    iou_v = float(s_rec.get("alpha_iou_mod", 1.0))
                    draw.text(
                        (sx0, sy0 + sub_h + 3),
                        f"{lbl_short} (IoU:{iou_v:.2f})",
                        font=f_tiny,
                        fill=COLOR_CRIMSON if s_bad else COLOR_IVORY_HDR,
                    )

                # Card Footer Telemetry Bar
                foot_y = cy0 + 390
                tot_note = (
                    f"{ev['mod_filled_sprites']}/{ev['visible_sprites']} ({ev['total_sprites']} UV)"
                    if ev["total_sprites"] != ev["visible_sprites"]
                    else f"{ev['mod_filled_sprites']}/{ev['visible_sprites']}"
                )
                draw.text(
                    (cx0 + 12, foot_y),
                    f"Dolu Sprite: {tot_note}  ·  Ort. Alfa: %{ev['van_mean_alpha_cov']*100:.1f} -> %{ev['mod_mean_alpha_cov']*100:.1f}  ·  Ort. IoU: {ev['mod_mean_alpha_iou']:.3f}",
                    font=f_card_b,
                    fill=COLOR_IVORY_HDR,
                )
                st_txt = "SAĞLAM" if card_ok else f"KESİK:{len(ev['broken_visible_sprites'])}"
                st_col = COLOR_EMERALD if card_ok else COLOR_CRIMSON
                st_bg = (18, 44, 30) if card_ok else (52, 18, 20)
                _draw_pill_badge(draw, cx0 + card_w - 106, foot_y - 3, st_txt, f_tiny_b, st_col, st_bg, st_col, pad_x=8, pad_y=3)
                draw.text(
                    (cx0 + 12, foot_y + 19),
                    f"Kaynak: {ai['tex_origin']}:{ai['tex_file']}:{ai['tex_pathID']} · mCoordinates=1",
                    font=f_tiny,
                    fill=COLOR_MUTED_TXT,
                )

            # =================================================================
            # F. Bottom Section (`y = 1424 .. 1966`):
            #    Left Box (`sa0:2` + `level3 StaticLoader` + `PS:111..114`)
            #    Right Box (4 Final Hotfix `r2` Device-Lock Badges)
            # =================================================================
            bot_y0 = 1424
            bot_h = 540

            # --- LEFT BOX (`x = 24 .. 1344`, `w = 1320`) ---
            lx0, lw = 24, 1320
            draw.rounded_rectangle(
                [lx0, bot_y0, lx0 + lw - 1, bot_y0 + bot_h - 1],
                radius=8,
                fill=COLOR_CARD_BG,
                outline=COLOR_AMBER_BRD,
                width=1,
            )
            draw.rounded_rectangle([lx0 + 1, bot_y0 + 1, lx0 + lw - 2, bot_y0 + 36], radius=7, fill=(23, 27, 36))
            draw.line([lx0 + 1, bot_y0 + 36, lx0 + lw - 2, bot_y0 + 36], fill=COLOR_DIVIDER, width=1)
            draw.text(
                (lx0 + 14, bot_y0 + 9),
                "ALT PANEL SOL — CANLI YÜKLEME EKRANI: APK:sharedassets0.assets:2 (500x500) + OBB:level3 StaticLoader & PS:111..114",
                font=f_sec_t,
                fill=COLOR_GOLD_HDR,
            )

            # Left Sub-Card: `APK:sharedassets0.assets:2` (`500x500` — `512×512`) Before vs After
            sa0_x, sa0_y, sa0_w, sa0_h = lx0 + 12, bot_y0 + 46, 444, 482
            sa0_clean = (
                sa0_mod_hsv["purple_ratio"] == 0.0
                and sa0_mod_hsv["cyan_ratio"] == 0.0
                and sa0_mod_hsv["blue_ratio"] == 0.0
            )
            draw.rounded_rectangle(
                [sa0_x, sa0_y, sa0_x + sa0_w - 1, sa0_y + sa0_h - 1],
                radius=6,
                fill=COLOR_PANEL_BG,
                outline=COLOR_EMERALD if sa0_clean else COLOR_CRIMSON,
                width=1,
            )
            draw.text(
                (sa0_x + 10, sa0_y + 8),
                "APK:sharedassets0.assets:2 (`500x500` · 512×512)",
                font=f_card_t,
                fill=COLOR_IVORY_HDR,
            )
            draw.text(
                (sa0_x + 10, sa0_y + 28),
                "ÖNCE (Vanilya ATC_RGB4 Mavi Göz) vs SONRA (Paket APK)",
                font=f_card_s,
                fill=COLOR_SLATE_SUB,
            )

            sa0_im_v, _ = _composite_rgba_over_checker(sa0_van_rgba, 202, 202, cell=8)
            sa0_im_m, _ = _composite_rgba_over_checker(sa0_mod_rgba, 202, 202, cell=8)
            draw.text((sa0_x + 12, sa0_y + 52), f"ÖNCE · {sa0_van_meta['format']}", font=f_tiny_b, fill=COLOR_CYAN_UV)
            draw.text(
                (sa0_x + 228, sa0_y + 52),
                f"SONRA · {sa0_mod_meta['format']}",
                font=f_tiny_b,
                fill=COLOR_EMERALD if sa0_clean else COLOR_CRIMSON,
            )
            canvas.paste(sa0_im_v, (sa0_x + 12, sa0_y + 68))
            canvas.paste(sa0_im_m, (sa0_x + 228, sa0_y + 68))
            draw.rectangle([sa0_x + 12, sa0_y + 68, sa0_x + 213, sa0_y + 269], outline=COLOR_CYAN_UV, width=1)
            draw.rectangle(
                [sa0_x + 228, sa0_y + 68, sa0_x + 429, sa0_y + 269],
                outline=COLOR_EMERALD if sa0_clean else COLOR_CRIMSON,
                width=2,
            )

            # Zoomed Eye/Core ROI crop on `sa0:2` (`x=140..372, y=140..340`)
            eye_v, _ = _composite_rgba_over_checker(sa0_van_rgba[140:340, 140:372], 202, 86, cell=6)
            eye_m, _ = _composite_rgba_over_checker(sa0_mod_rgba[140:340, 140:372], 202, 86, cell=6)
            draw.text((sa0_x + 12, sa0_y + 278), "Göz/Çekirdek Yakın Çekim (Vanilya vs Paket):", font=f_tiny, fill=COLOR_SLATE_SUB)
            canvas.paste(eye_v, (sa0_x + 12, sa0_y + 294))
            canvas.paste(eye_m, (sa0_x + 228, sa0_y + 294))
            draw.rectangle([sa0_x + 12, sa0_y + 294, sa0_x + 213, sa0_y + 379], outline=COLOR_CYAN_UV, width=1)
            draw.rectangle(
                [sa0_x + 228, sa0_y + 294, sa0_x + 429, sa0_y + 379],
                outline=COLOR_GOLD_UV if sa0_clean else COLOR_CRIMSON,
                width=1,
            )

            # HSV Telemetry lines for `sa0:2`
            ty_sa0 = sa0_y + 390
            draw.text(
                (sa0_x + 12, ty_sa0),
                f"Vanilya HSV: Mavi+Cyan %{sa0_van_hsv['blue_cyan_purple_ratio']*100:.3f} · Lime %{sa0_van_hsv['lime_ratio']*100:.3f}",
                font=f_card_s,
                fill=COLOR_SLATE_SUB,
            )
            draw.text(
                (sa0_x + 12, ty_sa0 + 20),
                f"Paket HSV  : Mavi %{sa0_mod_hsv['blue_ratio']*100:.3f} · Mor %{sa0_mod_hsv['purple_ratio']*100:.3f} · Cyan %{sa0_mod_hsv['cyan_ratio']*100:.3f}",
                font=f_card_b,
                fill=COLOR_EMERALD if sa0_clean else COLOR_CRIMSON,
            )
            draw.text(
                (sa0_x + 12, ty_sa0 + 40),
                f"Format: {sa0_van_meta['format']} -> {sa0_mod_meta['format']} · m_IsReadable={sa0_mod_meta['is_readable']}",
                font=f_tiny,
                fill=COLOR_IVORY_HDR,
            )
            draw.text(
                (sa0_x + 12, ty_sa0 + 58),
                f"SHA256: {sa0_mod_meta['sha256'][:24]}...",
                font=f_tiny,
                fill=COLOR_MUTED_TXT,
            )

            # Right Sub-Card inside Left Box: `level3 StaticLoader` Composite + `PS:111..114` Color Keys
            l3_x, l3_y, l3_w, l3_h = sa0_x + sa0_w + 12, bot_y0 + 46, 840, 482
            ps_clean = l3_mod_ps["total_leak_count"] == 0
            draw.rounded_rectangle(
                [l3_x, l3_y, l3_x + l3_w - 1, l3_y + l3_h - 1],
                radius=6,
                fill=COLOR_PANEL_BG,
                outline=COLOR_DIVIDER,
                width=1,
            )
            draw.text(
                (l3_x + 12, l3_y + 8),
                "OBB:level3 `StaticLoader` Gerçek Sprite Kompoziti (Sıfır Boyama) & `PS:111..114` Renk Anahtarları",
                font=f_card_t,
                fill=COLOR_IVORY_HDR,
            )

            draw.text((l3_x + 14, l3_y + 32), "ÖNCE · Vanilya level3 StaticLoader", font=f_tiny_b, fill=COLOR_CYAN_UV)
            draw.text(
                (l3_x + 414, l3_y + 32),
                "SONRA · Paket OBB level3 StaticLoader",
                font=f_tiny_b,
                fill=COLOR_EMERALD if (ps_clean and len(atlas_24_reports["data/atlases/staticatlasesprefabs/loader"]["broken_visible_sprites"]) == 0) else COLOR_CRIMSON,
            )
            canvas.paste(l3_van_comp, (l3_x + 14, l3_y + 48))
            canvas.paste(l3_mod_comp, (l3_x + 414, l3_y + 48))
            draw.rectangle([l3_x + 14, l3_y + 48, l3_x + 381, l3_y + 253], outline=COLOR_CYAN_UV, width=1)
            draw.rectangle([l3_x + 414, l3_y + 48, l3_x + 781, l3_y + 253], outline=COLOR_GOLD_UV, width=1)

            # Vertical mini-strip of raw particle textures (`sa4:14 fire4`, `sa4:15 smoke`, `sa4:9 Default-Particle`)
            for pt_i, (pt_pid, pt_nm) in enumerate(((14, "sa4:14"), (15, "sa4:15"), (9, "sa4:9"))):
                pt_rgba = mod_dec.decode_texture2d("OBB", "sharedassets4.assets", pt_pid)
                pt_im, _ = _composite_rgba_over_checker(pt_rgba, 40, 40, cell=5)
                py_pt = l3_y + 52 + pt_i * 68
                canvas.paste(pt_im, (l3_x + 790, py_pt))
                draw.rectangle([l3_x + 790, py_pt, l3_x + 829, py_pt + 39], outline=COLOR_AMBER_BRD, width=1)
                draw.text((l3_x + 788, py_pt + 42), pt_nm, font=f_tiny, fill=COLOR_SLATE_SUB)

            # `PS:111..114` Real OBB Color Key Swatches Table (`y = l3_y + 264 .. l3_y + 474`)
            sw_top = l3_y + 262
            draw.line([l3_x + 10, sw_top, l3_x + l3_w - 10, sw_top], fill=COLOR_DIVIDER, width=1)
            draw.text(
                (l3_x + 14, sw_top + 6),
                "Gerçek OBB `level3` ParticleSystem Renk Anahtarları (Vanilya -> Paket OBB TypeTree Okuması):",
                font=f_card_b,
                fill=COLOR_GOLD_HDR,
            )

            for p_idx, (van_sys, mod_sys) in enumerate(zip(l3_van_ps["systems"], l3_mod_ps["systems"])):
                ry = sw_top + 28 + p_idx * 46
                row_ok = mod_sys["leak_count"] == 0
                draw.rounded_rectangle(
                    [l3_x + 12, ry, l3_x + l3_w - 12, ry + 41],
                    radius=5,
                    fill=(17, 20, 27),
                    outline=COLOR_DIVIDER if row_ok else COLOR_CRIMSON,
                    width=1,
                )
                draw.text((l3_x + 20, ry + 5), mod_sys["label"], font=f_card_b, fill=COLOR_IVORY_HDR)
                draw.text((l3_x + 20, ry + 22), mod_sys["subtitle"], font=f_tiny, fill=COLOR_MUTED_TXT)

                # Draw Vanilla swatches (`x = l3_x + 215`) -> arrow -> Modded swatches (`x = l3_x + 510`)
                vx_cur = l3_x + 212
                draw.text((vx_cur, ry + 13), "ÖNCE:", font=f_tiny_b, fill=COLOR_SLATE_SUB)
                vx_cur += 42
                for sw in van_sys["swatches"][:4]:
                    rgb_t = tuple(int(c) for c in sw["rgba"][:3])
                    draw.rectangle([vx_cur, ry + 6, vx_cur + 22, ry + 24], fill=rgb_t, outline=(210, 215, 225), width=1)
                    draw.text((vx_cur - 2, ry + 26), sw["hex"], font=f_tiny, fill=COLOR_SLATE_SUB)
                    vx_cur += 54

                draw.text((l3_x + 476, ry + 12), "->", font=f_card_b, fill=COLOR_GOLD_HDR)

                mx_cur = l3_x + 502
                draw.text((mx_cur, ry + 13), "SONRA:", font=f_tiny_b, fill=COLOR_IVORY_HDR)
                mx_cur += 48
                for sw in mod_sys["swatches"][:4]:
                    rgb_t = tuple(int(c) for c in sw["rgba"][:3])
                    sw_bad = bool(sw["is_leak"])
                    draw.rectangle(
                        [mx_cur, ry + 6, mx_cur + 22, ry + 24],
                        fill=rgb_t,
                        outline=COLOR_CRIMSON if sw_bad else COLOR_GOLD_UV,
                        width=2 if sw_bad else 1,
                    )
                    draw.text(
                        (mx_cur - 2, ry + 26),
                        sw["hex"],
                        font=f_tiny,
                        fill=COLOR_CRIMSON if sw_bad else COLOR_EMERALD,
                    )
                    mx_cur += 54

                p_st = "0 SIZINTI" if row_ok else f"{mod_sys['leak_count']} SIZINTI"
                _draw_pill_badge(
                    draw,
                    l3_x + l3_w - 98,
                    ry + 9,
                    p_st,
                    f_tiny_b,
                    COLOR_EMERALD if row_ok else COLOR_CRIMSON,
                    (18, 44, 30) if row_ok else (52, 18, 20),
                    COLOR_EMERALD if row_ok else COLOR_CRIMSON,
                    pad_x=7,
                    pad_y=3,
                )

            # --- RIGHT BOX (`x = 1362 .. 2376`, `w = 1014`): 4 Final Hotfix `r2` Lock Badges ---
            rx0, rw_box = 1362, 1014
            draw.rounded_rectangle(
                [rx0, bot_y0, rx0 + rw_box - 1, bot_y0 + bot_h - 1],
                radius=8,
                fill=COLOR_CARD_BG,
                outline=COLOR_AMBER_BRD,
                width=1,
            )
            draw.rounded_rectangle([rx0 + 1, bot_y0 + 1, rx0 + rw_box - 2, bot_y0 + 36], radius=7, fill=(23, 27, 36))
            draw.line([rx0 + 1, bot_y0 + 36, rx0 + rw_box - 2, bot_y0 + 36], fill=COLOR_DIVIDER, width=1)
            draw.text(
                (rx0 + 14, bot_y0 + 9),
                "ALT PANEL SAĞ — FINAL HOTFIX r2 CİHAZ-KİLİT ROZETLERİ (CANLI OBB+APK İKİLİ TELEMETRİ)",
                font=f_sec_t,
                fill=COLOR_GOLD_HDR,
            )

            r1_ms_note = (
                f"r1 snapshot: {m_script_audit['r1_corrupted_m_script_count']} kesik (level6: {m_script_audit['r1_level6_corrupted_count']}) -> Paket: {m_script_audit['corrupted_m_script_count']}"
                if m_script_audit["r1_corrupted_m_script_count"] is not None
                else f"level6 sapma: {m_script_audit['level6_corrupted_count']} · toplam kesik/sapma: {m_script_audit['corrupted_m_script_count']} (r1 referans: 81 kesik -> r2 hedef: 0)"
            )
            r1_atlas_note = (
                f"r1 snapshot bozuk sprite: {r1_all24_broken} -> Paket bozuk sprite: {all24_broken_count} · 9/9 mCoord=1 Ort. Alfa-IoU: {nine_mean_iou:.3f}"
                if r1_all24_broken is not None
                else f"Görünür dolu sprite: {all24_filled_sprites}/{all24_vis_sprites} · boş: {all24_empty_count} · kesik: {all24_broken_count} · 9/9 Ort. IoU: {nine_mean_iou:.3f}"
            )

            lock_badges = [
                (
                    "KİLİT 1 · level6 & 2.235 Konteyner MonoBehaviour m_Script Kilidi",
                    m_script_audit["corrupted_m_script_count"] == 0,
                    f"Taranan: {m_script_audit['canonical_unity_containers']:,} Unity konteyneri ({m_script_audit['total_logical_archive_files']:,} arşiv dosyası) · {m_script_audit['total_monobehaviours']:,} MonoBehaviour nesnesi",
                    r1_ms_note,
                    "0 SAPMA" if m_script_audit["corrupted_m_script_count"] == 0 else f"{m_script_audit['corrupted_m_script_count']} KESİK",
                ),
                (
                    "KİLİT 2 · 24/24 UIAtlas NGUIMath.ConvertToPixels Sprite Alfa-IoU Kilidi",
                    all24_broken_count == 0 and nine_broken_count == 0,
                    f"Sağlam UIAtlas: {all24_intact_atlases}/24 (Onarılan mCoordinates==1: {nine_intact_atlases}/9) · Görünür Sprite: {all24_filled_sprites}/{all24_vis_sprites}",
                    r1_atlas_note,
                    "0 BOŞ/KESİK" if (all24_broken_count == 0 and nine_broken_count == 0) else f"{all24_broken_count} BOZUK",
                ),
                (
                    "KİLİT 3 · level3 + APK:sharedassets0.assets:2 Palet Kilidi (%0.000 Mavi/Lime/Mor)",
                    sa0_clean and ps_clean,
                    f"APK:sa0:2 ({sa0_mod_meta['format']}, 512×512): Mavi %{sa0_mod_hsv['blue_ratio']*100:.3f} · Mor %{sa0_mod_hsv['purple_ratio']*100:.3f} · Cyan %{sa0_mod_hsv['cyan_ratio']*100:.3f} · Lime %{sa0_mod_hsv['lime_ratio']*100:.3f}",
                    f"OBB:level3 PS:111..114 Mavi/Lime/Mor Anahtar Sızıntısı: Vanilya {l3_van_ps['total_leak_count']} -> Paket {l3_mod_ps['total_leak_count']} (PS:112..114 = {l3_mod_ps['ps112_114_leak_count']})",
                    "%0.000 SIZINTI" if (sa0_clean and ps_clean) else "PALET SIZINTISI",
                ),
                (
                    "KİLİT 4 · OBB <= 195.00 MiB (26/26 ZIP_STORED) + 0 .dll.bak + apksigner v1+v2+v3+v4",
                    (
                        pkg_audit["obb_within_budget"]
                        and pkg_audit["stored_streaming_entries"] == EXPECTED_STORED_ENTRIES
                        and pkg_audit["apk_bak_count"] == 0
                        and pkg_audit["v1"]
                        and pkg_audit["v2"]
                        and pkg_audit["v3"]
                        and (pkg_audit["v4"] or not pkg_audit["idsig_present"])
                    ),
                    f"OBB Boyutu: {pkg_audit['obb_size_mib']:.3f} / {OBB_MAX_SIZE_MIB:.2f} MiB (Pay: {pkg_audit['obb_headroom_mib']:+.3f} MiB) · {pkg_audit['stored_streaming_entries']}/26 ZIP_STORED · settings.xml MD5={pkg_audit['apk_obb_md5_match']}",
                    f"APK .bak Girdisi: {pkg_audit['apk_bak_count']} · apksigner: v1={pkg_audit['v1']} v2={pkg_audit['v2']} v3={pkg_audit['v3']} v4={pkg_audit['v4']} (.idsig={pkg_audit['idsig_present']})",
                    "PAKET KİLİTLİ" if (pkg_audit["obb_within_budget"] and pkg_audit["apk_bak_count"] == 0 and pkg_audit["v1"] and pkg_audit["v2"] and pkg_audit["v3"]) else "PAKET UYARISI",
                ),
            ]

            for b_i, (b_title, b_ok, b_line1, b_line2, b_pill) in enumerate(lock_badges):
                by = bot_y0 + 48 + b_i * 120
                bh = 110
                b_col = COLOR_EMERALD if b_ok else COLOR_CRIMSON
                draw.rounded_rectangle(
                    [rx0 + 14, by, rx0 + rw_box - 14, by + bh],
                    radius=7,
                    fill=COLOR_PANEL_BG,
                    outline=b_col,
                    width=2 if not b_ok else 1,
                )
                draw.rectangle([rx0 + 14, by, rx0 + 22, by + bh], fill=b_col)
                draw.text((rx0 + 32, by + 10), b_title, font=f_badge_t, fill=COLOR_GOLD_HDR)
                draw.text((rx0 + 32, by + 38), b_line1, font=f_badge_s, fill=COLOR_IVORY_HDR)
                draw.text((rx0 + 32, by + 64), b_line2, font=f_card_s, fill=COLOR_SLATE_SUB)
                draw.text(
                    (rx0 + 32, by + 86),
                    "Doğrulama Kaynağı: Paketlenmiş OBB + APK ikili akışı (UnityPy + texture2ddecoder, sıfır önbellek)",
                    font=f_tiny,
                    fill=COLOR_MUTED_TXT,
                )
                _draw_pill_badge(
                    draw,
                    rx0 + rw_box - 166,
                    by + 10,
                    b_pill,
                    f_tiny_b,
                    b_col,
                    (18, 44, 30) if b_ok else (52, 18, 20),
                    b_col,
                    pad_x=10,
                    pad_y=4,
                )

            # Strip raw numpy arrays from particle report before JSON serialization
            clean_van_ps = [
                {k: v for k, v in s.items() if k != "particle_tex_rgba"} for s in l3_van_ps["systems"]
            ]
            clean_mod_ps = [
                {k: v for k, v in s.items() if k != "particle_tex_rgba"} for s in l3_mod_ps["systems"]
            ]

            report: dict[str, Any] = {
                "specialist": "R2-UZM-4",
                "status": "PASS" if all_pass else "DIAGNOSTIC_WARN",
                "strict": bool(strict),
                "proof_png": proof_png_label,
                "dimensions": [PROOF_WIDTH, PROOF_HEIGHT],
                "background_hex": "#0B0D11",
                "synthetic_tinting_used": False,
                "r1_comparison_active": eff_r1_obb is not None,
                "r1_obb_path": str(eff_r1_obb) if eff_r1_obb is not None else None,
                "strict_violations": strict_violations,
                "nine_mcoord1_summary": {
                    "atlas_count": 9,
                    "intact_atlases": nine_intact_atlases,
                    "empty_visible_sprites": nine_empty_count,
                    "truncated_visible_sprites": nine_trunc_count,
                    "broken_visible_sprites": nine_broken_count,
                    "mean_alpha_iou": nine_mean_iou,
                    "cards": [
                        {
                            k: v
                            for k, v in atlas_24_reports[s["resource_key"]].items()
                            if k != "sprites"
                        }
                        for s in NINE_MCOORD1_ATLAS_SPECS
                    ],
                },
                "all_24_uiatlases_summary": {
                    "atlas_count": len(canonical_24_keys),
                    "intact_atlases": all24_intact_atlases,
                    "total_visible_sprites": all24_vis_sprites,
                    "filled_visible_sprites": all24_filled_sprites,
                    "empty_visible_sprites": all24_empty_count,
                    "broken_visible_sprites": all24_broken_count,
                    "r1_broken_visible_sprites": r1_all24_broken,
                },
                "sa0_2_icon_audit": {
                    "vanilla_meta": sa0_van_meta,
                    "modded_meta": sa0_mod_meta,
                    "vanilla_hsv": sa0_van_hsv,
                    "modded_hsv": sa0_mod_hsv,
                },
                "level3_particle_audit": {
                    "vanilla_total_leaks": l3_van_ps["total_leak_count"],
                    "modded_total_leaks": l3_mod_ps["total_leak_count"],
                    "modded_ps112_114_leaks": l3_mod_ps["ps112_114_leak_count"],
                    "vanilla_systems": clean_van_ps,
                    "modded_systems": clean_mod_ps,
                },
                "monobehaviour_m_script_audit": m_script_audit,
                "packaging_and_signatures": pkg_audit,
            }
            return canvas, report
        finally:
            if r1_ctx is not None:
                r1_ctx.close()


# =============================================================================
# 4. Public Entry Points (`render_faz6_r2_hotfix_contact_sheet` & Zero-MAE)
# =============================================================================

def render_faz6_r2_hotfix_contact_sheet(
    vanilla_obb_path: Path,
    modded_obb_path: Path,
    out_png_path: Path,
    *,
    strict: bool = True,
    vanilla_apk_path: Path | None = None,
    modded_apk_path: Path | None = None,
    r1_broken_obb_path: Path | None = None,
) -> dict[str, Any]:
    """Render the `2400 × 1980` (`#0B0D11`) R2 Hotfix Contact Sheet directly from packed OBB+APK binaries."""
    out_png_path = Path(out_png_path)
    canvas, report = _build_faz6_r2_contact_sheet_and_report(
        vanilla_obb_path=Path(vanilla_obb_path),
        modded_obb_path=Path(modded_obb_path),
        strict=strict,
        vanilla_apk_path=vanilla_apk_path,
        modded_apk_path=modded_apk_path,
        r1_broken_obb_path=r1_broken_obb_path,
        proof_png_label=str(out_png_path),
    )
    out_png_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_png_path, format="PNG", optimize=True)
    return report


def verify_zero_mae_rerender(
    vanilla_obb_path: Path,
    modded_obb_path: Path,
    reference_png_path: Path,
    vanilla_apk_path: Path | None = None,
    modded_apk_path: Path | None = None,
    strict: bool = True,
    r1_broken_obb_path: Path | None = None,
) -> dict[str, Any]:
    """Independently re-render the `2400 × 1980` R2 contact sheet in memory and assert
    `mae == 0.0`, `max_abs_diff == 0`, and `bit_identical_png == True`.
    """
    reference_png_path = Path(reference_png_path)
    if not reference_png_path.is_file():
        raise FileNotFoundError(f"Reference R2 contact sheet PNG not found: {reference_png_path}")

    ref_bytes = reference_png_path.read_bytes()
    with Image.open(io.BytesIO(ref_bytes)) as im_ref:
        arr_ref = np.array(im_ref.convert("RGB"), dtype=np.uint8)

    rerender_canvas, _ = _build_faz6_r2_contact_sheet_and_report(
        vanilla_obb_path=Path(vanilla_obb_path),
        modded_obb_path=Path(modded_obb_path),
        strict=strict,
        vanilla_apk_path=vanilla_apk_path,
        modded_apk_path=modded_apk_path,
        r1_broken_obb_path=r1_broken_obb_path,
        proof_png_label=":memory:",
    )
    buf = io.BytesIO()
    rerender_canvas.save(buf, format="PNG", optimize=True)
    rerender_bytes = buf.getvalue()
    with Image.open(io.BytesIO(rerender_bytes)) as im_mem:
        arr_mem = np.array(im_mem.convert("RGB"), dtype=np.uint8)

    if arr_ref.shape != arr_mem.shape:
        raise AssertionError(f"R2 rerender dimension mismatch: {arr_ref.shape} != {arr_mem.shape}")

    diff = np.abs(arr_ref.astype(np.float64) - arr_mem.astype(np.float64))
    mae = float(diff.mean())
    max_abs_diff = int(diff.max())
    sha_ref = hashlib.sha256(ref_bytes).hexdigest().upper()
    sha_mem = hashlib.sha256(rerender_bytes).hexdigest().upper()
    bit_identical = sha_ref == sha_mem

    assert mae == 0.0 and max_abs_diff == 0 and bit_identical, (
        f"Non-deterministic R2 contact sheet rerender: mae={mae}, max_abs_diff={max_abs_diff}, bit_identical_png={bit_identical}!"
    )
    return {
        "status": "PASS",
        "mae": mae,
        "max_abs_diff": max_abs_diff,
        "bit_identical_png": bit_identical,
        "dimensions": [int(arr_ref.shape[1]), int(arr_ref.shape[0])],
        "sha256_reference": sha_ref,
        "sha256_rerender": sha_mem,
    }


# Alias for uniform dynamic proof loader compatibility
render_faz6_r2_proof_from_packed_obb = render_faz6_r2_hotfix_contact_sheet


def run_smoke_test(tmp_root: Path = Path("/tmp/r2_uzm4_test")) -> dict[str, Any]:
    """Smoke test against `_build/faz6_r1_snapshot/r1_final.obb` inside `/tmp/r2_uzm4_test/` with `finally` cleanup."""
    tmp_root = Path(tmp_root)
    tmp_root.mkdir(parents=True, exist_ok=True)
    try:
        vanilla_obb = obbp.resolve_default_obb()
        r1_obb = DEFAULT_R1_SNAPSHOT_OBB
        r1_apk = DEFAULT_R1_SNAPSHOT_APK if DEFAULT_R1_SNAPSHOT_APK.is_file() else DEFAULT_VANILLA_APK

        # 1. Negative guard test: `strict=True` on broken `r1_final.obb` MUST raise `AssertionError`
        strict_raised = False
        strict_err_msg = ""
        try:
            render_faz6_r2_hotfix_contact_sheet(
                vanilla_obb,
                r1_obb,
                tmp_root / "should_fail_strict.png",
                strict=True,
                vanilla_apk_path=DEFAULT_VANILLA_APK,
                modded_apk_path=r1_apk,
            )
        except AssertionError as exc:
            strict_raised = True
            strict_err_msg = str(exc)
        assert strict_raised, "Expected strict=True to raise AssertionError on broken r1_final.obb!"

        # 2. Diagnostic render (`strict=False`) + independent Zero-MAE rerender check
        out_png = tmp_root / "faz6-r2-9atlas-yukleme-ekrani-before-after.png"
        rep = render_faz6_r2_hotfix_contact_sheet(
            vanilla_obb,
            r1_obb,
            out_png,
            strict=False,
            vanilla_apk_path=DEFAULT_VANILLA_APK,
            modded_apk_path=r1_apk,
        )
        assert out_png.is_file()
        assert rep["dimensions"] == [2400, 1980]
        assert rep["synthetic_tinting_used"] is False

        rerender = verify_zero_mae_rerender(
            vanilla_obb,
            r1_obb,
            out_png,
            vanilla_apk_path=DEFAULT_VANILLA_APK,
            modded_apk_path=r1_apk,
            strict=False,
        )
        assert rerender["mae"] == 0.0
        assert rerender["bit_identical_png"] is True

        return {
            "status": "PASS",
            "strict_negative_guard_raised": strict_raised,
            "strict_negative_guard_excerpt": strict_err_msg.splitlines()[:6],
            "zero_mae_rerender": rerender,
            "nine_mcoord1_summary": rep["nine_mcoord1_summary"],
            "monobehaviour_m_script_audit": {
                k: v for k, v in rep["monobehaviour_m_script_audit"].items() if k != "corrupted_samples"
            },
            "sa0_2_modded_hsv": rep["sa0_2_icon_audit"]["modded_hsv"],
            "level3_ps_leaks": rep["level3_particle_audit"]["modded_total_leaks"],
        }
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)


def main() -> None:
    ap = argparse.ArgumentParser(
        description="R2-UZM-4: 9 Repaired mCoordinates==1 UIAtlases + level3/sa0:2 Zero-Synthetic-Tint Contact Sheet"
    )
    ap.add_argument("--vanilla-obb", type=Path, default=None, help="Official v2.4 vanilla OBB path")
    ap.add_argument("--modded-obb", type=Path, default=None, help="Packed Faz 6 R2 modded OBB path")
    ap.add_argument("--r1-obb", type=Path, default=None, help="Optional R1 broken snapshot OBB path")
    ap.add_argument("--vanilla-apk", type=Path, default=None, help="Optional vanilla APK path")
    ap.add_argument("--modded-apk", type=Path, default=None, help="Optional modded APK path")
    ap.add_argument(
        "--out-png",
        type=Path,
        default=Path("/tmp/r2_uzm4_contact_sheet.png"),
        help="Output 2400x1980 contact sheet PNG path",
    )
    ap.add_argument("--report-json", type=Path, default=None, help="Optional output JSON report path")
    ap.add_argument("--no-strict", action="store_true", help="Disable strict R2 assertions for diagnostic inspection")
    ap.add_argument("--verify-rerender", action="store_true", help="Verify MAE == 0.0 bit-identical rerender")
    ap.add_argument("--smoke-test", action="store_true", help="Run /tmp/r2_uzm4_test smoke & strict guard suite")
    args = ap.parse_args()

    if args.smoke_test:
        res = run_smoke_test(Path("/tmp/r2_uzm4_test"))
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return

    v_obb = args.vanilla_obb or obbp.resolve_default_obb()
    if args.modded_obb is not None:
        m_obb = args.modded_obb
    else:
        cands = sorted((BUILD_DIR / "faz6_release").glob("main.53.*.obb"))
        m_obb = cands[0] if cands else v_obb

    rep = render_faz6_r2_hotfix_contact_sheet(
        v_obb,
        m_obb,
        args.out_png,
        strict=not args.no_strict,
        vanilla_apk_path=args.vanilla_apk,
        modded_apk_path=args.modded_apk,
        r1_broken_obb_path=args.r1_obb,
    )
    if args.verify_rerender:
        rep["zero_mae_rerender"] = verify_zero_mae_rerender(
            v_obb,
            m_obb,
            args.out_png,
            vanilla_apk_path=args.vanilla_apk,
            modded_apk_path=args.modded_apk,
            strict=not args.no_strict,
            r1_broken_obb_path=args.r1_obb,
        )
    if args.report_json is not None:
        args.report_json.parent.mkdir(parents=True, exist_ok=True)
        args.report_json.write_text(json.dumps(rep, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False, indent=2, default=str))


if __name__ == "__main__":
    main()
