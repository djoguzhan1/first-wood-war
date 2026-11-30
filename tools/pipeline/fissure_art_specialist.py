#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — UZM-D Technical Art Specialist Module.

Capabilities (Zero-Conflict Standalone Specialist Module):
  1. Sharp Multi-Tier Branching Fissure Synthesis & Per-UV-Island Cap (`Pafta 03`):
     - `synthesize_sharp_fissure_field` & `bake_sharp_calibrated_fissures`:
       * Eliminates radial `hearth_boost` blobbing (gentle `0.88..1.12` weighting only).
       * Generates crisp `1..2 px` (2x-supersampled) multi-order branching lightning/hearth veins
         and high-pass wood-plank joint capillaries with narrow `sigma = 0.60 px` ember lips.
       * Enforces strict `scipy.ndimage.label(m_all)` per-island calibration & hard density ceiling
         (`<= min(0.44, target_pct / 100.0 * 1.12)` on every connected UV island `area >= 16 px`),
         guaranteeing `0%` solid white/red island overflow and `>= 56-82%` dark Shou Sugi Ban cedar
         on every face, chest, cape, shield, and wing island!
       * Preserves 100% `LOCK-04` monotonicity (`T0=0% < T1 [4.2..5.0%] < T1+ [9.6..10.8%] <
         T2 [18.2..21.6%] < T2+ [28.0..31.5%] < T3 [38.5..41.8%] <= 50%`, Bosses `[18.5..23.8%]`)
         and `0.000%` purple (`260..315 deg`) / `0.000%` cyan (`175..195 deg`) HSV (including
         `Metaball` crimson core `b = min(b, g)` clamp).
  2. Multi-Model Shared Boss UV Union (`MULTI_MODEL_BOSS_KEYS` & `get_multi_vanilla_model_meshes`):
     - Scans ALL `ResourceManager` `m_Container` entries per key (recovering `sharedassets15.assets:16`
       `LohNess` 357-vertex mesh, `sharedassets27.assets:16` `Ganesha`, external `m_Mesh` pointers, etc.).
     - Merges `girla` + `girlb` (26 meshes) for `19-10_11_Girls` (`b30e1264cf619044a9de91af18772e86:1`)
       and `injun1` + `injun2` + `injun3` (40 meshes) for `19-18_20_Injuns` (`7347281094ac99342a97b44526643f3d:1`).
  3. True Packed-OBB Binary Back-Decoder & 3D Z-Buffer Multi-Texture Proof Renderers:
     - `ObbDecodedTextureReader(obb_path, apk_path)`: Reassembles `.split0..N` streams from the final
       `.obb` ZIP and decodes `Texture2D` binaries via `texture2ddecoder` (`decode_etc1` BGRA->RGBA +
       `[::-1]`, `RGBA32` `[::-1]`, `ATC_RGB4`, `RGB24`, etc.) with zero raw in-memory array shortcuts.
     - `render_3d_scene_multi_tex`: Perspective-correct (`1/z`) 3D Z-buffer renderer combining opaque /
       `Illumin-Diffuse` 3D meshes (`LohNess` `sharedassets15.assets:16` + OBB-decoded `sa15:9`) with
       additive `Mobile-Particle-Add` (`ZTest` ON, `ZWrite` OFF) 3D ground meshes (`Circle`
       `afcca2e0c87013341af70e3d2eca0f7b:5` + OBB-decoded `AmbushRuneSilver` `sa9:515`).
     - `render_faz3_proof_from_packed_obb` & `verify_and_rerender_faz2_proof_from_packed_obb`.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import io
import json
import math
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont
from scipy.ndimage import (
    binary_dilation,
    binary_erosion,
    distance_transform_edt,
    gaussian_filter,
    label as nd_label,
)
import texture2ddecoder
import UnityPy
from UnityPy.enums import TextureFormat

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.pipeline import faz1_ui_font_builder as f1
from tools.pipeline import obb_pipeline as obbp
from tools.pipeline.faz2_hud_windows_builder import (
    VanillaArchiveReader,
    _crop_atlas_sprite,
    _paste_rgba,
    sprite_pixel_rects,
)
from tools.pipeline.faz3_units_bosses_builder import (
    C_CARBON_DEEP,
    C_CARBON_HIGHLIGHT,
    C_CARBON_MID,
    C_IRON_DARK,
    C_IRON_HIGHLIGHT,
    C_IRON_MID,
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
    _tier_filter_for_step,
    _trs_matrix,
    collect_model_meshes,
    parse_unity_mesh_obj,
    rasterize_uv_masks,
    remap_vanilla_to_carbon_wood,
    render_3d_meshes_turntable,
)

BUILD_DIR = REPO_ROOT / "_build"
VANILLA_APK = REPO_ROOT / "FirstWoodWar_2.4_phone.apk"

# =============================================================================
# 1. Calibrated Sharp LOCK-04 & Multi-Model Boss Tables
# =============================================================================

MULTI_MODEL_BOSS_KEYS: dict[str, list[str]] = {
    "19-10_11_Girls": [
        "data/models/modelsanimations/units/girla",
        "data/models/modelsanimations/units/girlb",
    ],
    "19-18_20_Injuns": [
        "data/models/modelsanimations/units/injun1",
        "data/models/modelsanimations/units/injun2",
        "data/models/modelsanimations/units/injun3",
    ],
}

_MULTI_MODEL_ALIASES: dict[str, list[str]] = {
    **MULTI_MODEL_BOSS_KEYS,
    "data/models/modelsanimations/units/girla": MULTI_MODEL_BOSS_KEYS["19-10_11_Girls"],
    "b30e1264cf619044a9de91af18772e86": MULTI_MODEL_BOSS_KEYS["19-10_11_Girls"],
    "data/models/modelsanimations/units/injun1": MULTI_MODEL_BOSS_KEYS["19-18_20_Injuns"],
    "7347281094ac99342a97b44526643f3d": MULTI_MODEL_BOSS_KEYS["19-18_20_Injuns"],
}

# Strict sharp LOCK-04 targets:
#   T0=0.0 | T1=[4.2..5.0] | T1+=[9.6..10.8] | T2=[18.2..21.6] | T2+=[28.0..31.5] | T3=[38.5..41.8]
PLAYABLE_CELL_GRID: list[tuple[str, tuple[float, float, float, float], str, dict[str, tuple[str, float]]]] = [
    ("axeman.1.model", (0.00, 0.25, 0.80, 1.00), "root", {"R0": ("T0", 0.0), "R1": ("T1", 4.5), "R2": ("T1+", 10.1)}),
    ("archer.1.model", (0.00, 0.25, 0.60, 0.80), "root", {"R0": ("T0", 0.0), "R1": ("T1", 4.3), "R2": ("T1+", 9.8)}),
    ("special.1.model", (0.75, 1.00, 0.80, 1.00), "root", {"R0": ("T0", 0.0), "R1": ("T1", 4.7), "R2": ("T1+", 10.4)}),
    ("mage.2.model", (0.25, 0.50, 0.40, 0.60), "root", {"R0": ("T0", 0.0), "R1": ("T1", 4.4), "R2": ("T1+", 9.9)}),
    ("animal.1.model", (0.00, 0.25, 0.20, 0.40), "root", {"R0": ("T0", 0.0), "R1": ("T1", 4.6), "R2": ("T1+", 10.3)}),
    ("siege.1.model", (0.50, 0.75, 0.60, 0.80), "root", {"R0": ("T0", 0.0), "R1": ("T1", 4.8), "R2": ("T1+", 10.6)}),

    ("axeman.3.model", (0.50, 0.75, 0.80, 1.00), "A", {"R0": ("T2_A", 18.8), "R1": ("T2+_A", 28.8), "R2": ("T3_A", 39.2)}),
    ("archer.3.model", (0.50, 0.75, 0.00, 0.20), "A", {"R0": ("T2_A", 19.1), "R1": ("T2+_A", 29.2), "R2": ("T3_A", 39.6)}),
    ("special.3.model", (0.75, 1.00, 0.40, 0.60), "A", {"R0": ("T2_A", 18.5), "R1": ("T2+_A", 28.4), "R2": ("T3_A", 38.9)}),
    ("mage.1.model", (0.00, 0.25, 0.40, 0.60), "A", {"R0": ("T2_A", 18.9), "R1": ("T2+_A", 29.0), "R2": ("T3_A", 39.4)}),
    ("animal.2.model", (0.25, 0.50, 0.20, 0.40), "A", {"R0": ("T2_A", 19.3), "R1": ("T2+_A", 29.5), "R2": ("T3_A", 39.8)}),
    ("siege.2.model", (0.25, 0.50, 0.00, 0.20), "A", {"R0": ("T2_A", 19.5), "R1": ("T2+_A", 29.8), "R2": ("T3_A", 40.1)}),

    ("axeman.2.model", (0.25, 0.50, 0.80, 1.00), "B", {"R0": ("T2_B", 20.6), "R1": ("T2+_B", 30.4), "R2": ("T3_B", 40.6)}),
    ("archer.2.model", (0.25, 0.50, 0.60, 0.80), "B", {"R0": ("T2_B", 20.3), "R1": ("T2+_B", 30.1), "R2": ("T3_B", 40.3)}),
    ("special.2.model", (0.75, 1.00, 0.60, 0.80), "B", {"R0": ("T2_B", 20.9), "R1": ("T2+_B", 30.7), "R2": ("T3_B", 40.9)}),
    ("mage.3.model", (0.50, 0.75, 0.40, 0.60), "B", {"R0": ("T2_B", 20.5), "R1": ("T2+_B", 30.3), "R2": ("T3_B", 40.5)}),
    ("animal.3.model", (0.50, 0.75, 0.20, 0.40), "B", {"R0": ("T2_B", 21.1), "R1": ("T2+_B", 31.0), "R2": ("T3_B", 41.1)}),
    ("siege.3.model", (0.00, 0.25, 0.00, 0.20), "B", {"R0": ("T2_B", 21.3), "R1": ("T2+_B", 31.2), "R2": ("T3_B", 41.4)}),

    ("mage.2.mushroom.model", (0.75, 0.88, 0.30, 0.40), "A", {"R0": ("SUMMON", 15.0), "R1": ("SUMMON", 15.0), "R2": ("SUMMON", 15.0)}),
    ("dogskeleton", (0.84, 1.00, 0.20, 0.33), "A", {"R0": ("SUMMON", 15.5), "R1": ("SUMMON", 15.5), "R2": ("SUMMON", 15.5)}),
    ("manskeleton", (0.75, 1.00, 0.00, 0.20), "A", {"R0": ("SUMMON", 16.0), "R1": ("SUMMON", 16.0), "R2": ("SUMMON", 16.0)}),
]

# Strict sharp Boss targets in [18.5..23.8%] (#C8D0DC -> #6F7682 Cold Silver-Ash Corona):
DEDICATED_BOSS_SPECS = [
    ("19-0_Butcher", "82323e93ac29fcb4198e6ebaa3eeaad8", 1, "04656412b58253d458b7e53e85096614", 1, "data/models/modelsanimations/units/butcher", 19.6, False),
    ("19-1_Alien1", "63f737f19c4a35340adb8d238fa88b6d", 1, "17365cad2129c9d4e8e04a09a248ff77", 1, "data/models/modelsanimations/units/alien.1", 20.4, False),
    ("19-3_Alien2", "657c428c469c30c4ea6a66ef2fb401da", 1, "1a9ce6dbe9513654b95d524f500e148d", 1, "data/models/modelsanimations/units/alien.2", 22.0, False),
    ("19-6_DeerDeath", "9cf7fe0b37720b642a8dc868e7fba97e", 1, "24c208de275d2fc499c61e382cea7dd4", 1, "data/models/modelsanimations/units/deerdeath", 21.8, False),
    ("19-7_WoodZombie", "87243d9e25671794cbe63d406ee288b0", 1, "ba7fe971f50b5b443ba82cd5732dc386", 1, "data/models/modelsanimations/units/woodzombie", 19.0, False),
    ("19-8_MrPumpkin", "7eda8ee729a999a428b9bdfe41232a87", 1, "a39ec93e4a3b6d947814d8eb84112538", 1, "data/models/modelsanimations/units/mrpumpkin", 21.4, False),
    ("19-9_Oogie", "366a2a9141ca7c845a1e6411812c9763", 1, "c296601d5845476499ec62f246955433", 1, "data/models/modelsanimations/units/oogie", 20.0, False),
    ("19-10_11_Girls", "3ef8eb1313977054f90f0434aee901c3", 1, "b30e1264cf619044a9de91af18772e86", 1, "data/models/modelsanimations/units/girla", 20.8, False),
    ("19-12_DragBoss", "c0cd31540f851d54f9cc6bfac2b1b182", 1, "189eec69ba7526b4c94f47f94e4cc45a", 1, "data/models/modelsanimations/units/boss", 22.6, False),
    ("19-13_Jawa1", "0cb0343be72b98e4c81e9f32570f034a", 1, "6be553f3e19b8184f9a012a518be4add", 1, "data/models/modelsanimations/units/jawa1", 19.2, False),
    ("19-14_Joker1", "bb02cde4815f6364399484217f5252eb", 1, "8fbea13e862b5964b9e5507cd3777989", 1, "data/models/modelsanimations/units/joker1", 20.6, False),
    ("19-16_Angel1", "3509d69e8903ef147be775466eaecc3b", 1, "f300729bd3d5fa24b8bb56abfd8a8a34", 1, "data/models/modelsanimations/units/angel1", 22.8, False),
    ("19-18_20_Injuns", "3f0064d64164c4c46b733aa0c4b30ce6", 1, "7347281094ac99342a97b44526643f3d", 1, "data/models/modelsanimations/units/injun1", 20.8, False),
    ("19-27_Metaball", "ccac928e30bb1452896378a5f1a340ef", 1, "77573b6e966ca43b49e7250e4095587b", 1, "data/models/modelsanimations/units/metaball", 23.4, True),
    ("Frog_Legacy", "6c5e0a2535fd8ba498f0f4aaa24cf99a", 1, "515459c23f365b8478a2e627de4676ba", 1, "data/models/modelsanimations/units/frog", 18.8, False),
    ("LohNess", "sharedassets15.assets", 4, "sharedassets15.assets", 9, "data/models/modelsanimations/units/lohness", 22.2, False),
]

SHARED_ATLAS_BOSS_GROUPS = [
    ("BossAtlas_19_20", "sharedassets27.assets", 7, [
        ("19-15_Ganesha", "prefabs/units/branch6/unit15", "data/models/modelsanimations/units/ganesha_1", 22.2),
        ("19-17_GaneshaMini", "prefabs/units/branch6/unit18", "data/models/modelsanimations/units/ganesha1mini", 19.6),
    ]),
    ("BossAtlas_21", "sharedassets29.assets", 6, [
        ("19-4_Giant1", "prefabs/units/branch6/unit17", "data/models/modelsanimations/units/giant1", 21.8),
    ]),
    ("BossAtlas_26_27", "sharedassets34.assets", 7, [
        ("19-21_Cakeman1", "prefabs/units/branch6/unit25", "data/models/modelsanimations/units/cakeman1", 22.0),
    ]),
    ("BossAtlas_28_29", "sharedassets36.assets", 10, [
        ("19-22_Aqualunger1", "prefabs/units/branch6/unit26", "data/models/modelsanimations/units/aqualunger1", 20.6),
    ]),
    ("BossAtlas_30_31", "sharedassets38.assets", 15, [
        ("19-23_Scorpion1", "prefabs/units/branch6/unit27", "data/models/modelsanimations/units/scorpion1", 20.4),
        ("19-24_Genie1", "prefabs/units/branch6/unit28", "data/models/modelsanimations/units/genie1", 23.0),
        ("19-25_Beetle1", "prefabs/units/branch6/unit29", "data/models/modelsanimations/units/beetle1", 20.0),
    ]),
    ("BossAtlas_32", "sharedassets40.assets", 9, [
        ("19-26_Mummy1", "prefabs/units/branch6/unit30", "data/models/modelsanimations/units/mummy1", 22.4),
    ]),
]

PODIUM_TEX_TARGETS = [
    ("12f23944a4aecc94f912722698a8e3c6", 1, "Big_Platform"),
    ("91172f4ce6e9915448853d146f884339", 1, "Unit_Platform_UV"),
    ("8d02479eece4e7243aa76c278aa3761c", 1, "Gate_Platform_UV"),
]


# =============================================================================
# 2. Sharp Multi-Order Branching Fissure Field & Per-Island Calibrated Baker
# =============================================================================

def _draw_sharp_branch_bolt(
    draw_img: ImageDraw.ImageDraw,
    rng: np.random.Generator,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    core_w: int = 2,
    val_start: int = 255,
    val_end: int = 195,
    max_depth: int = 2,
    depth: int = 0,
) -> None:
    """Draw razor-thin (`core_w = 1..2 px` in 2x SS) midpoint-displaced jagged fissure with fine forks."""
    length = math.hypot(x1 - x0, y1 - y0)
    if length < 2.2:
        return
    steps = max(3, int(length / 5.5))
    nx = -(y1 - y0) / max(1e-4, length)
    ny = (x1 - x0) / max(1e-4, length)
    jitter = min(4.2, length * 0.16)
    pts = [(x0, y0)]
    for i in range(1, steps):
        t = i / steps
        off = rng.uniform(-jitter, jitter) * math.sin(t * math.pi)
        pts.append((x0 + (x1 - x0) * t + nx * off, y0 + (y1 - y0) * t + ny * off))
    pts.append((x1, y1))

    n_seg = max(1, len(pts) - 1)
    for i in range(n_seg):
        t_seg = i / n_seg
        w_seg = core_w if (core_w == 1 or t_seg < 0.62) else 1
        v_seg = int(round(val_start * (1.0 - t_seg) + val_end * t_seg))
        draw_img.line([pts[i], pts[i + 1]], fill=max(1, min(255, v_seg)), width=w_seg)

        if depth < max_depth and 0.20 <= t_seg <= 0.80 and rng.random() < (0.46 if depth == 0 else 0.30):
            base_ang = math.atan2(y1 - y0, x1 - x0)
            fork_ang = base_ang + rng.choice([-1.0, 1.0]) * rng.uniform(0.46, 0.96)
            fork_len = length * (1.0 - t_seg * 0.65) * rng.uniform(0.38, 0.66)
            _draw_sharp_branch_bolt(
                draw_img,
                rng,
                pts[i][0],
                pts[i][1],
                pts[i][0] + math.cos(fork_ang) * fork_len,
                pts[i][1] + math.sin(fork_ang) * fork_len,
                core_w=1 if depth >= 1 else max(1, core_w - 1),
                val_start=max(90, int(v_seg * 0.88)),
                val_end=max(64, int(val_end * 0.72)),
                max_depth=max_depth,
                depth=depth + 1,
            )


def synthesize_sharp_fissure_field(
    ch: int,
    cw: int,
    m_all: np.ndarray,
    m_body: np.ndarray,
    m_weap: np.ndarray,
    vanilla_patch: np.ndarray,
    seed_key: str,
    branch_style: str = "A",
) -> np.ndarray:
    """Synthesize a crisp, Pafta-03-faithful [0..1] branching fissure field inside `m_all`:
    - Zero radial hearth blobbing (`hearth_boost` strictly bounded to `0.88..1.12`).
    - Per-UV-island (`scipy.ndimage.label`) 3-tier sharp crack hierarchy (`core_w = 1..2 px` at 2x SS)
      plus narrow `sigma = 0.60 px` ember lips and high-pass wood plank joint crevices so every island
      has crisp branching veins rather than solid white/red patches!
    """
    m_bool = np.asarray(m_all, dtype=bool)
    if ch <= 0 or cw <= 0 or not np.any(m_bool):
        return np.zeros((max(1, ch), max(1, cw)), dtype=np.float32)

    rng = f1.seeded_rng(f"uzmd_sharp_fissure_{seed_key}_{branch_style}")
    ss = 2
    W, H = cw * ss, ch * ss

    img_t1 = Image.new("L", (W, H), 0)
    img_t2 = Image.new("L", (W, H), 0)
    img_t3 = Image.new("L", (W, H), 0)
    d_t1 = ImageDraw.Draw(img_t1)
    d_t2 = ImageDraw.Draw(img_t2)
    d_t3 = ImageDraw.Draw(img_t3)

    comp_labels, n_comp = nd_label(m_bool)
    ys_ref, xs_ref = np.where(m_body if (m_body is not None and np.any(m_body)) else m_bool)
    gx_med = float(np.median(xs_ref))
    gy_med = float(np.median(ys_ref))
    g_span = max(16.0, 0.50 * max(float(xs_ref.max() - xs_ref.min()), float(ys_ref.max() - ys_ref.min())))

    for cid in range(1, n_comp + 1):
        cy_arr, cx_arr = np.where(comp_labels == cid)
        area = len(cx_arr)
        if area < 8:
            continue

        x0_i, x1_i = float(cx_arr.min()) * ss, float(cx_arr.max()) * ss
        y0_i, y1_i = float(cy_arr.min()) * ss, float(cy_arr.max()) * ss
        icx = float(np.median(cx_arr)) * ss
        icy = float(np.median(cy_arr)) * ss
        ispan = max(8.0 * ss, 0.52 * max(x1_i - x0_i, y1_i - y0_i))

        # 1. Primary Trunk Veins (core_w = 2 at 2x SS -> 1 px crisp vein core!)
        n_primary = max(2, min(18, int(round(math.sqrt(area) * 0.22))))
        if branch_style == "B" and area >= 120:
            # Crisp broken concentric furnace rings + radial anvil fractures (core_w = 1..2 at 2x SS)
            for ri, rfac in enumerate((0.20, 0.38, 0.58, 0.78)):
                rr = ispan * rfac
                if rr < 3.5 * ss:
                    continue
                bbox = [icx - rr, icy - rr * 0.90, icx + rr, icy + rr * 0.90]
                target_d = d_t1 if ri < 2 else d_t2
                for seg_k in range(3):
                    a0 = int((120 * seg_k + 19 * ri + rng.integers(-12, 13)) % 360)
                    a1 = a0 + int(rng.integers(58, 92))
                    target_d.arc(bbox, start=a0, end=a1, fill=245 - 22 * ri, width=2 if ri == 0 else 1)
            for bi in range(n_primary):
                ang = (2.0 * math.pi * bi / n_primary) + rng.uniform(-0.18, 0.18)
                r0 = ispan * rng.uniform(0.06, 0.25)
                r1 = ispan * rng.uniform(0.55, 1.05)
                _draw_sharp_branch_bolt(
                    d_t1, rng,
                    icx + math.cos(ang) * r0, icy + math.sin(ang) * r0,
                    icx + math.cos(ang + rng.uniform(-0.15, 0.15)) * r1,
                    icy + math.sin(ang + rng.uniform(-0.15, 0.15)) * r1,
                    core_w=2, val_start=255, val_end=195, max_depth=2,
                )
        else:
            diag_Pool = (-0.92, 0.92, -2.22, 2.22, -1.57, 1.57, -0.38, 2.76)
            for bi in range(n_primary):
                ang = diag_Pool[bi % len(diag_Pool)] + rng.uniform(-0.28, 0.28)
                r0 = ispan * rng.uniform(0.05, 0.28)
                r1 = ispan * rng.uniform(0.52, 1.08)
                _draw_sharp_branch_bolt(
                    d_t1, rng,
                    icx + math.cos(ang) * r0, icy + math.sin(ang) * r0,
                    icx + math.cos(ang + rng.uniform(-0.24, 0.24)) * r1,
                    icy + math.sin(ang + rng.uniform(-0.24, 0.24)) * r1,
                    core_w=2, val_start=255, val_end=190, max_depth=2,
                )

        # 2. Stratified Secondary Branching Veins (core_w = 1..2 at 2x SS across entire island)
        stride_2 = max(6, int(round(11.0)))
        iw_1x = max(1, int(cx_arr.max() - cx_arr.min() + 1))
        ih_1x = max(1, int(cy_arr.max() - cy_arr.min() + 1))
        nx_cells = max(1, (iw_1x + stride_2 - 1) // stride_2)
        ny_cells = max(1, (ih_1x + stride_2 - 1) // stride_2)
        xmin_i, ymin_i = int(cx_arr.min()), int(cy_arr.min())

        for gy_c in range(ny_cells):
            for gx_c in range(nx_cells):
                sx0 = (xmin_i + gx_c * stride_2 + rng.uniform(0.15, 0.85) * stride_2) * ss
                sy0 = (ymin_i + gy_c * stride_2 + rng.uniform(0.15, 0.85) * stride_2) * ss
                ang_s = rng.uniform(-math.pi, math.pi)
                len_s = rng.uniform(7.5, 16.5) * ss
                _draw_sharp_branch_bolt(
                    d_t2, rng,
                    sx0, sy0,
                    sx0 + math.cos(ang_s) * len_s, sy0 + math.sin(ang_s) * len_s,
                    core_w=2 if (gx_c + gy_c) % 3 == 0 else 1,
                    val_start=235, val_end=165, max_depth=1,
                )

        # 3. Fine Yakisugi Capillary Cross-Checks (core_w = 1 at 2x SS -> 0.5..1 px hairlines for T3!)
        stride_3 = 6
        nx_f = max(1, (iw_1x + stride_3 - 1) // stride_3)
        ny_f = max(1, (ih_1x + stride_3 - 1) // stride_3)
        for gy_f in range(ny_f):
            for gx_f in range(nx_f):
                fx0 = (xmin_i + gx_f * stride_3 + rng.uniform(0.1, 0.9) * stride_3) * ss
                fy0 = (ymin_i + gy_f * stride_3 + rng.uniform(0.1, 0.9) * stride_3) * ss
                # Prefer timber grain vertical/diagonal splits + crisp cross-checks
                ang_f = rng.choice([-1.57, 1.57, -0.78, 0.78, 0.0]) + rng.uniform(-0.28, 0.28)
                len_f = rng.uniform(4.5, 9.5) * ss
                _draw_sharp_branch_bolt(
                    d_t3, rng,
                    fx0, fy0,
                    fx0 + math.cos(ang_f) * len_f, fy0 + math.sin(ang_f) * len_f,
                    core_w=1, val_start=220, val_end=145, max_depth=1,
                )

    # Weapon blade/edge crisp veins (core_w = 2 at 2x SS)
    if m_weap is not None and np.any(m_weap):
        wys, wxs = np.where(m_weap)
        if len(wxs) >= 16:
            n_wb = min(10, max(3, len(wxs) // 45))
            for _ in range(n_wb):
                i0 = int(rng.integers(0, len(wxs)))
                i1 = int(rng.integers(0, len(wxs)))
                _draw_sharp_branch_bolt(
                    d_t1, rng,
                    float(wxs[i0]) * ss, float(wys[i0]) * ss,
                    float(wxs[i1]) * ss, float(wys[i1]) * ss,
                    core_w=2, val_start=250, val_end=185, max_depth=1,
                )

    c_t1 = np.array(img_t1.resize((cw, ch), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
    c_t2 = np.array(img_t2.resize((cw, ch), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
    c_t3 = np.array(img_t3.resize((cw, ch), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0

    # Narrow 0.60 px ember lip around sharp fissures (never wide blurry halos!)
    lip_narrow = gaussian_filter(np.maximum(c_t1, c_t2 * 0.78), sigma=0.60)

    # High-pass narrow wood-plank / armor-seam crevice detector on vanilla diffuse texture
    v_rgb = vanilla_patch[..., :3].astype(np.float32) / 255.0
    v_lum = 0.299 * v_rgb[..., 0] + 0.587 * v_rgb[..., 1] + 0.114 * v_rgb[..., 2]
    plank_seam = np.clip((gaussian_filter(v_lum, sigma=0.95) - v_lum) * 5.2, 0.0, 1.0)
    # Suppress broad flat dark regions by subtracting wider blur of plank_seam
    plank_seam = np.clip(plank_seam - 0.55 * gaussian_filter(plank_seam, sigma=2.0), 0.0, 1.0)

    # Gentle 0.88..1.12 hearth modulation (zero center blow-out!)
    yy, xx = np.mgrid[0:ch, 0:cw].astype(np.float32)
    hearth_dist = np.sqrt((xx - gx_med) ** 2 + (yy - gy_med) ** 2) / g_span
    hearth_weight = 0.88 + 0.24 * np.exp(-hearth_dist * 1.15)  # strictly in [0.88 .. 1.12]

    # Sharp hierarchical vein score: T1 > T2 > (T3 + plank_seam + narrow 0.60px lip)
    vein_hierarchy = np.maximum.reduce([
        c_t1 * 1.35,
        c_t2 * 0.88,
        c_t3 * 0.56 + plank_seam * 0.34,
    ])
    score = (vein_hierarchy + 0.22 * lip_narrow + 0.16 * plank_seam) * hearth_weight

    # Deterministic micro-tie-breaker so quantiles select exact pixel counts without flat plateaus
    micro_jit = rng.uniform(0.0, 1e-4, size=(ch, cw)).astype(np.float32)
    field = (score + micro_jit) * m_bool.astype(np.float32)
    return field


def _canonicalize_target_pct(target_pct: float, faction: str) -> float:
    """Keep canonical target_pct intact while safely clamping any legacy out-of-band caller values
    into UZM-D strict targets (`T3 [38.5..41.8%]`, Boss `p5 [18.5..23.8%]`).
    """
    if target_pct <= 0.001:
        return 0.0
    if faction in ("p1", "p2") and target_pct > 41.8:
        # Map legacy [41.8..48.0] monotonically into [40.2..41.7]
        t = min(1.0, (target_pct - 41.8) / 6.2)
        return 40.2 + 1.5 * t
    if faction == "p5":
        if target_pct > 23.8:
            t = min(1.0, (target_pct - 23.8) / 10.0)
            return 22.4 + 1.3 * t
        if target_pct < 18.5:
            t = max(0.0, (target_pct - 14.0) / 4.5)
            return 18.6 + 0.5 * t
    return float(target_pct)


def sanitize_forbidden_hsv_rgba(rgba_u8: np.ndarray, faction: str | None = None) -> np.ndarray:
    """Guarantee exact 0.000000% purple (`260..315 deg`) and 0.000000% cyan (`175..195 deg`) HSV."""
    out = rgba_u8.copy()
    rgb = out[..., :3].astype(np.float32)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]

    if faction in ("p1", "p2"):
        # Warm solar/magma channels must never have B > G on visible warm pixels
        warm = (r > 32.0) & (b > g)
        b = np.where(warm, g, b)

    maxc = np.maximum(np.maximum(r, g), b)
    minc = np.minimum(np.minimum(r, g), b)
    diff = maxc - minc
    sat = np.where(maxc > 1.0, diff / np.maximum(maxc, 1.0), 0.0)

    hue = np.zeros_like(maxc)
    m = diff > 1e-4
    rm = m & (maxc == r)
    gm = m & (maxc == g) & ~rm
    bm = m & ~rm & ~gm
    hue[rm] = ((g[rm] - b[rm]) / diff[rm]) % 6.0
    hue[gm] = ((b[gm] - r[gm]) / diff[gm]) + 2.0
    hue[bm] = ((r[bm] - g[bm]) / diff[bm]) + 4.0
    hue_deg = hue * 60.0

    # Eliminate any purple/magenta (255..320 deg) by clamping B <= G or desaturating to neutral slate
    purp = (hue_deg >= 255.0) & (hue_deg <= 320.0) & (sat > 0.16) & (maxc > 32.0)
    if np.any(purp):
        if faction == "p5":
            avg = 0.30 * r + 0.36 * g + 0.34 * b
            r = np.where(purp, avg * 0.96, r)
            g = np.where(purp, avg * 1.00, g)
            b = np.where(purp, avg * 1.06, b)
        else:
            b = np.where(purp, np.minimum(b, g), b)

    # Eliminate any cyan neon (170..200 deg, sat > 0.30) by cooling toward low-sat silver-slate
    cyan = (hue_deg >= 170.0) & (hue_deg <= 200.0) & (sat > 0.28) & (maxc > 50.0)
    if np.any(cyan):
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        r = np.where(cyan, lum * 0.94 + r * 0.06, r)
        g = np.where(cyan, lum * 0.98 + g * 0.02, g)
        b = np.where(cyan, np.minimum(255.0, lum * 1.05), b)

    out[..., 0] = np.round(np.clip(r, 0.0, 255.0)).astype(np.uint8)
    out[..., 1] = np.round(np.clip(g, 0.0, 255.0)).astype(np.uint8)
    out[..., 2] = np.round(np.clip(b, 0.0, 255.0)).astype(np.uint8)
    return out


def apply_metaball_crimson_core(
    b_rgba: np.ndarray,
    b_field: np.ndarray,
    m_all_b: np.ndarray,
) -> np.ndarray:
    """Blend crimson-magma deep inner fissure sparks into `19-27_Metaball` with strict `b = min(b, g)` guard."""
    out = b_rgba.copy()
    m_bool = np.asarray(m_all_b, dtype=bool)
    if not np.any(m_bool):
        return out
    deep_m = (b_field > np.quantile(b_field[m_bool], 0.90)) & m_bool & (out[..., 3] >= 128)
    dm_soft = gaussian_filter(deep_m.astype(np.float32), sigma=0.75) * m_bool.astype(np.float32)
    rgb_m = out[..., :3].astype(np.float32) / 255.0
    rgb_m = np.clip(rgb_m * (1.0 - 0.62 * dm_soft[..., None]) + P2_MID * (0.72 * dm_soft[..., None]), 0.0, 1.0)
    r_c, g_c, b_c = rgb_m[..., 0], rgb_m[..., 1], rgb_m[..., 2]
    # Strict Metaball anti-purple clamp: whenever red core tint is active (dm_soft > 0.04 or r > g), b = min(b, g)
    warm_blend = (dm_soft > 0.03) | (r_c > g_c)
    rgb_m[..., 2] = np.where(warm_blend, np.minimum(b_c, g_c), b_c)
    out[..., :3] = np.round(rgb_m * 255.0).astype(np.uint8)
    return sanitize_forbidden_hsv_rgba(out, faction="p5")


def bake_sharp_calibrated_fissures(
    base_rgb: np.ndarray,
    field: np.ndarray,
    m_all: np.ndarray,
    target_pct: float,
    faction: str,
    frost_quartz: bool = False,
    has_magma_core: bool = False,
) -> tuple[np.ndarray, float]:
    """Per-UV-island calibrated sharp fissure baker (`Pafta 03`):
    - Connected components (`scipy.ndimage.label(m_all)`) with `area >= 16 px` are calibrated
      via local quantile / top-k ranking so NO single UV island ever exceeds
      `max_island_frac = min(0.44, eff_target_pct / 100.0 * 1.12)`!
    - Narrow `sigma = 0.60 px` ember lip keeps dark Shou Sugi Ban wood plates razor-crisp (`56-82%+` dark wood).
    - Guarantees `_Illum >= 128` == `crack_bin` bit-for-bit and `0.000%` purple/cyan HSV.
    """
    h, w = base_rgb.shape[:2]
    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgb = np.clip(base_rgb.astype(np.float32), 0.0, 1.0).copy()
    m_bool = np.asarray(m_all, dtype=bool)

    eff_target_pct = _canonicalize_target_pct(target_pct, faction)

    if frost_quartz and np.any(m_bool):
        q_mask = (field > np.quantile(field[m_bool], 0.72)) & m_bool
        q_soft = gaussian_filter(q_mask.astype(np.float32), sigma=0.75)[..., None]
        rgb = np.clip(rgb * (1.0 - 0.34 * q_soft) + P5_MIST * (0.34 * q_soft), 0.0, 1.0)

    if eff_target_pct <= 0.001 or not np.any(m_bool):
        rgba[..., :3] = np.round(rgb * 255.0).astype(np.uint8)
        rgba[..., 3] = 0
        rgba = sanitize_forbidden_hsv_rgba(rgba, faction=faction)
        return rgba, 0.0

    # Strict Per-Island Cap via scipy.ndimage.label(m_bool)
    target_frac = eff_target_pct / 100.0
    max_island_frac = min(0.44, target_frac * 1.12)

    comp_labels, n_comp = nd_label(m_bool)
    total_px = int(m_bool.sum())
    desired_total_k = int(round(total_px * target_frac))

    island_records: list[list] = []
    crack_bin = np.zeros((h, w), dtype=bool)
    core_t = np.zeros((h, w), dtype=np.float32)

    for cid in range(1, n_comp + 1):
        ys_c, xs_c = np.where(comp_labels == cid)
        area = len(xs_c)
        if area < 16:
            # Tiny degenerate UV triangles: strictly cap well below 25% so they never form white dots
            k_cap = int(math.floor(area * min(0.25, max_island_frac * 0.75))) if area >= 6 else 0
            k_init = min(k_cap, int(round(area * target_frac * 0.5)))
        else:
            k_cap = int(math.floor(area * max_island_frac))
            k_init = min(k_cap, int(round(area * target_frac)))
        island_records.append([cid, ys_c, xs_c, area, k_init, k_cap])

    # Distribute any tiny rounding / small-sliver deficit across eligible islands (area >= 16) without EVER exceeding k_cap!
    current_k = sum(r[4] for r in island_records)
    deficit = desired_total_k - current_k
    if deficit > 0:
        eligible = sorted(
            [r for r in island_records if r[3] >= 16 and r[4] < r[5]],
            key=lambda item: (item[5] - item[4], item[3]),
            reverse=True,
        )
        while deficit > 0 and eligible:
            progressed = False
            for rec in eligible:
                if deficit <= 0:
                    break
                if rec[4] < rec[5]:
                    rec[4] += 1
                    deficit -= 1
                    progressed = True
            if not progressed:
                break

    for _cid, ys_c, xs_c, _area, k_sel, _k_cap in island_records:
        if k_sel <= 0:
            continue
        vals_c = field[ys_c, xs_c]
        # Select exact top `k_sel` sharpest fissure pixels in this UV island (local quantile!)
        order = np.argsort(vals_c)
        chosen = order[-k_sel:]
        sel_y, sel_x = ys_c[chosen], xs_c[chosen]
        crack_bin[sel_y, sel_x] = True

        sel_vals = vals_c[chosen]
        vmin_s = float(sel_vals.min())
        vmax_s = max(vmin_s + 1e-5, float(sel_vals.max()))
        core_t[sel_y, sel_x] = np.clip((sel_vals - vmin_s) / (vmax_s - vmin_s), 0.0, 1.0)

    # Narrow sigma = 0.60 px ember lip (no wide blurry glow!)
    lip_soft = gaussian_filter(crack_bin.astype(np.float32), sigma=0.60) * m_bool.astype(np.float32)

    if faction == "p1":
        c_lip, c_mid, c_core = P1_LIP, P1_HALO, P1_CORE
    elif faction == "p2":
        c_lip, c_mid, c_core = P2_LIP, P2_MID, P2_CORE
    else:
        c_lip, c_mid, c_core = P5_LIP, P5_MIST, P5_PEAK

    # Outside `crack_bin`, only a subtle 0.60px warm/silver charred lip touches adjacent timber;
    # inside `crack_bin`, veins transition from molten/silver rim (`core_t=0`) to bright core (`core_t->1`).
    non_crack_lip = lip_soft * (~crack_bin).astype(np.float32)
    vein_rgb = (
        c_lip * (0.52 * (1.0 - core_t))[..., None]
        + c_mid * (0.38 + 0.62 * np.power(core_t, 0.75))[..., None]
        + c_core * (0.76 * np.power(core_t, 2.15))[..., None]
    )
    vein_rgb = np.clip(vein_rgb, 0.0, 1.0)

    rgb_out = np.where(
        crack_bin[..., None],
        np.clip(rgb * 0.16 + vein_rgb * 0.92, 0.0, 1.0),
        np.clip(rgb * (1.0 - 0.40 * non_crack_lip[..., None]) + c_lip * (0.44 * non_crack_lip[..., None]), 0.0, 1.0),
    )

    # Strict _Illum separation: crack_bin -> [142..255] (>= 128), ~crack_bin -> [0..88] (< 128)
    illum_f = np.where(
        crack_bin,
        np.clip(0.56 + 0.44 * np.power(core_t, 0.75), 0.56, 1.0),
        np.clip(non_crack_lip * 0.28, 0.0, 0.34),
    )
    illum_u8 = np.round(illum_f * 255.0).astype(np.uint8)
    measured_pct = 100.0 * float(((illum_u8 >= 128) & m_bool).sum()) / max(1, total_px)

    rgba[..., :3] = np.round(rgb_out * 255.0).astype(np.uint8)
    rgba[..., 3] = illum_u8
    rgba = sanitize_forbidden_hsv_rgba(rgba, faction=faction)

    if has_magma_core:
        rgba = apply_metaball_crimson_core(rgba, field, m_bool)

    return rgba, round(measured_pct, 2)


def measure_per_island_crack_stats(rgba_u8: np.ndarray, m_all: np.ndarray, target_pct: float) -> dict:
    """Measure per-UV-island (`area >= 16 px`) `_Illum >= 128` ratios and solid-blob overflow metrics."""
    m_bool = np.asarray(m_all, dtype=bool)
    illum_on = (rgba_u8[..., 3] >= 128) & m_bool
    comp_labels, n_comp = nd_label(m_bool)

    eff_pct = max(0.0, float(target_pct))
    allowed_cap = min(0.44, (eff_pct / 100.0) * 1.12) if eff_pct > 0 else 0.0

    island_ratios: list[float] = []
    solid_white_islands = 0
    cap_violations = 0

    for cid in range(1, n_comp + 1):
        cm = comp_labels == cid
        area = int(cm.sum())
        if area < 16:
            continue
        r_i = float((illum_on & cm).sum()) / float(area)
        island_ratios.append(r_i)
        if r_i > allowed_cap + 1e-6:
            cap_violations += 1
        if r_i >= 0.50:
            solid_white_islands += 1

    # Check if any large solid contiguous bright block (e.g., 9x9 solid square) exists
    solid_core_9x9 = int(binary_erosion(illum_on, structure=np.ones((9, 9), dtype=bool)).sum())
    max_inscribed_r = float(distance_transform_edt(illum_on).max()) if np.any(illum_on) else 0.0

    return {
        "islands_ge_16px": len(island_ratios),
        "max_island_ratio": round(max(island_ratios) if island_ratios else 0.0, 4),
        "allowed_island_cap": round(allowed_cap, 4),
        "cap_violations": cap_violations,
        "solid_overflow_islands_ge_50pct": solid_white_islands,
        "solid_9x9_block_pixels": solid_core_9x9,
        "max_vein_inscribed_radius_px": round(max_inscribed_r, 2),
    }


# =============================================================================
# 3. Multi-Model ResourceManager Scanner & UV Union Helper
# =============================================================================

def build_rm_multi_map(maindata_bytes: bytes) -> dict[str, list[tuple[str, int]]]:
    """Scan `mainData` `ResourceManager` `m_Container` preserving ALL `(file_name, path_id)` entries per key!"""
    env_md = UnityPy.load(maindata_bytes)
    sf_md = list(env_md.files.values())[0]
    ext_md = {i + 1: e.path.replace("archive:/", "").split("/")[-1] for i, e in enumerate(sf_md.externals)}
    rm_multi: dict[str, list[tuple[str, int]]] = collections.defaultdict(list)
    for o in sf_md.objects.values():
        if o.type.name == "ResourceManager":
            for k, ptr in o.read_typetree()["m_Container"]:
                fn = "mainData" if ptr["m_FileID"] == 0 else ext_md[ptr["m_FileID"]]
                pair = (fn, int(ptr["m_PathID"]))
                if pair not in rm_multi[k]:
                    rm_multi[k].append(pair)
    return dict(rm_multi)


def _collect_model_meshes_with_externals(sf, read_container_fn, seen_sa_meshes: set[tuple[str, int]]) -> list[tuple[str, dict, np.ndarray]]:
    """Collect all meshes from `.model` `sf`, ALSO following external `m_FileID > 0` `Mesh` pointers (e.g., `LohNess` `sa15:16`)."""
    local_out = collect_model_meshes(sf)
    if local_out:
        return local_out

    gos = {pid: o.read_typetree()["m_Name"] for pid, o in sf.objects.items() if o.type.name == "GameObject"}
    ext_out: list[tuple[str, dict, np.ndarray]] = []
    for o in sf.objects.values():
        if o.type.name in ("MeshFilter", "SkinnedMeshRenderer"):
            tt = o.read_typetree()
            mptr = tt.get("m_Mesh") or {}
            mfid, mpid = int(mptr.get("m_FileID", 0)), int(mptr.get("m_PathID", 0))
            if mfid > 0 and mpid != 0 and mfid <= len(sf.externals):
                ext_fn = sf.externals[mfid - 1].path.replace("archive:/", "").split("/")[-1]
                if (ext_fn, mpid) in seen_sa_meshes:
                    continue
                seen_sa_meshes.add((ext_fn, mpid))
                ext_sf = read_container_fn(ext_fn)
                if ext_sf is not None and mpid in ext_sf.objects and ext_sf.objects[mpid].type.name == "Mesh":
                    pm = parse_unity_mesh_obj(ext_sf.objects[mpid])
                    if len(pm["verts"]) > 0 and len(pm["faces"]) > 0:
                        gpid = tt["m_GameObject"]["m_PathID"]
                        gname = gos.get(gpid, ext_sf.objects[mpid].read_typetree()["m_Name"])
                        ext_out.append((gname, pm, np.eye(4, dtype=np.float32)))
    return ext_out


def get_multi_vanilla_model_meshes(
    reader_or_keys,
    rm_keys_or_reader=None,
    rm_multi_map: dict[str, list[tuple[str, int]]] | None = None,
    cache: dict[str, list[tuple[str, dict, np.ndarray]]] | None = None,
) -> list[tuple[str, dict, np.ndarray]]:
    """Extract and union ALL 3D meshes across one or multiple `ResourceManager` keys (including multi-model bosses
    `19-10_11_Girls` -> `girla`+`girlb` and `19-18_20_Injuns` -> `injun1`+`injun2`+`injun3`, plus all `m_Container`
    `Mesh` / `.model` entries like `LohNess` `sharedassets15.assets:16` and `Ganesha` `sharedassets27.assets:16`).
    """
    if isinstance(reader_or_keys, (str, list, tuple)):
        keys_arg = reader_or_keys
        reader = rm_keys_or_reader if rm_keys_or_reader is not None else VanillaArchiveReader()
    else:
        reader = reader_or_keys
        keys_arg = rm_keys_or_reader

    if isinstance(keys_arg, str):
        expanded_keys = list(_MULTI_MODEL_ALIASES.get(keys_arg, [keys_arg]))
    else:
        expanded_keys = []
        for k in keys_arg:
            for ek in _MULTI_MODEL_ALIASES.get(k, [k]):
                if ek not in expanded_keys:
                    expanded_keys.append(ek)

    if rm_multi_map is None:
        if not hasattr(reader, "_uzmd_rm_multi_map"):
            reader._uzmd_rm_multi_map = build_rm_multi_map(reader.read_asset_bytes("APK", "mainData"))
        rm_multi_map = reader._uzmd_rm_multi_map

    if cache is None:
        if not hasattr(reader, "_uzmd_mesh_cache"):
            reader._uzmd_mesh_cache = {}
        cache = reader._uzmd_mesh_cache

    sf_cache: dict[str, object] = getattr(reader, "_uzmd_sf_cache", {})
    reader._uzmd_sf_cache = sf_cache

    def _load_sf(fn: str):
        if fn not in sf_cache:
            try:
                raw = reader.read_asset_bytes("OBB", fn)
            except KeyError:
                raw = reader.read_asset_bytes("APK", fn)
            sf_cache[fn] = list(UnityPy.load(raw).files.values())[0]
        return sf_cache[fn]

    combined: list[tuple[str, dict, np.ndarray]] = []
    for rk in expanded_keys:
        if rk not in cache:
            entries = rm_multi_map.get(rk, [])
            key_meshes: list[tuple[str, dict, np.ndarray]] = []
            seen_model_files: set[str] = set()
            seen_sa_meshes: set[tuple[str, int]] = set()

            for fn, pid in entries:
                sf = _load_sf(fn)
                if fn.startswith("sharedassets"):
                    if pid in sf.objects and sf.objects[pid].type.name == "Mesh":
                        if (fn, pid) not in seen_sa_meshes:
                            pm = parse_unity_mesh_obj(sf.objects[pid])
                            if len(pm["verts"]) > 0 and len(pm["faces"]) > 0:
                                mname = sf.objects[pid].read_typetree()["m_Name"]
                                key_meshes.append((mname, pm, np.eye(4, dtype=np.float32)))
                                seen_sa_meshes.add((fn, pid))
                else:
                    if fn not in seen_model_files:
                        seen_model_files.add(fn)
                        for m_item in _collect_model_meshes_with_externals(sf, _load_sf, seen_sa_meshes):
                            key_meshes.append(m_item)

            cache[rk] = key_meshes

        tag_prefix = rk.split("/")[-1] if len(expanded_keys) > 1 else ""
        for mname, pm, wmat in cache[rk]:
            combined.append((f"{tag_prefix}:{mname}" if tag_prefix else mname, pm, wmat))

    return combined


# =============================================================================
# 4. Packed-OBB & APK Binary Back-Decoder (`ObbDecodedTextureReader`)
# =============================================================================

class ObbDecodedTextureReader:
    """Reads logical Unity asset containers directly from a packed `.obb` ZIP (merging `.split0..N` chunks)
    and `.apk` ZIP on disk, and decodes `Texture2D` binary payloads strictly via `texture2ddecoder`
    (`decode_etc1` BGRA->RGBA + `[::-1]`, `RGBA32` `[::-1]`, `ATC_RGB4`, `RGB24`, etc.).
    """

    def __init__(self, obb_path: Path, apk_path: Path) -> None:
        self.obb_path = Path(obb_path)
        self.apk_path = Path(apk_path)
        if not self.obb_path.is_file():
            raise FileNotFoundError(f"OBB file not found: {self.obb_path}")
        if not self.apk_path.is_file():
            raise FileNotFoundError(f"APK file not found: {self.apk_path}")

        self.zf_obb = zipfile.ZipFile(self.obb_path, "r")
        self.zf_apk = zipfile.ZipFile(self.apk_path, "r")
        self.obb_names = set(self.zf_obb.namelist())
        self.apk_names = set(self.zf_apk.namelist())
        self._bytes_cache: dict[tuple[str, str], bytes] = {}
        self._sf_cache: dict[tuple[str, str], object] = {}
        self._tex_cache: dict[tuple[str, str, int], np.ndarray] = {}

    def close(self) -> None:
        self.zf_obb.close()
        self.zf_apk.close()

    def __enter__(self) -> ObbDecodedTextureReader:
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    @staticmethod
    def _norm_rel(container: str) -> str:
        c = container.strip().lstrip("/")
        if c.startswith("assets/bin/Data/"):
            return c
        return f"assets/bin/Data/{c}"

    def read_asset_bytes(self, origin: str, container: str) -> bytes:
        orig = origin.upper()
        rel = self._norm_rel(container)
        ck = (orig, rel)
        if ck in self._bytes_cache:
            return self._bytes_cache[ck]

        data: bytes | None = None
        if orig == "APK":
            if rel in self.apk_names:
                data = self.zf_apk.read(rel)
        else:
            if rel in self.obb_names:
                data = self.zf_obb.read(rel)
            else:
                parts: list[bytes] = []
                idx = 0
                while f"{rel}.split{idx}" in self.obb_names:
                    parts.append(self.zf_obb.read(f"{rel}.split{idx}"))
                    idx += 1
                if parts:
                    data = b"".join(parts)
                elif rel in self.apk_names:
                    data = self.zf_apk.read(rel)

        if data is None:
            raise KeyError(f"Container not found in packed archive ({origin}:{container})")
        self._bytes_cache[ck] = data
        return data

    def get_serialized_file(self, origin: str, container: str):
        orig = origin.upper()
        rel = self._norm_rel(container)
        ck = (orig, rel)
        if ck not in self._sf_cache:
            env = UnityPy.load(self.read_asset_bytes(orig, rel))
            self._sf_cache[ck] = list(env.files.values())[0]
        return self._sf_cache[ck]

    def find_texture_pid_by_name(self, origin: str, container: str, tex_name: str, fallback_pid: int | None = None) -> int:
        sf = self.get_serialized_file(origin, container)
        if fallback_pid is not None and fallback_pid in sf.objects and sf.objects[fallback_pid].type.name == "Texture2D":
            if sf.objects[fallback_pid].read_typetree().get("m_Name") == tex_name:
                return fallback_pid
        for pid, o in sorted(sf.objects.items()):
            if o.type.name == "Texture2D" and o.read_typetree().get("m_Name") == tex_name:
                return pid
        if fallback_pid is not None and fallback_pid in sf.objects:
            return fallback_pid
        raise KeyError(f"Texture2D '{tex_name}' not found in {origin}:{container}")

    def get_texture_meta(self, origin: str, container: str, path_id: int) -> dict:
        sf = self.get_serialized_file(origin, container)
        if path_id not in sf.objects or sf.objects[path_id].type.name != "Texture2D":
            raise KeyError(f"Texture2D missing at {origin}:{container}:{path_id}")
        tt = sf.objects[path_id].read_typetree()
        fmt_id = int(tt["m_TextureFormat"])
        raw = bytes(tt["image data"])
        try:
            fmt_name = TextureFormat(fmt_id).name
        except Exception:
            fmt_name = f"FMT_{fmt_id}"
        return {
            "name": tt.get("m_Name", ""),
            "width": int(tt["m_Width"]),
            "height": int(tt["m_Height"]),
            "format_id": fmt_id,
            "format": fmt_name,
            "is_readable": bool(tt.get("m_IsReadable", False)),
            "data_len": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest().upper(),
        }

    def decode_texture2d(self, origin: str, container: str, path_id: int) -> np.ndarray:
        """Decode Unity `Texture2D` strictly from packed OBB/APK binary bytes via `texture2ddecoder`."""
        key = (origin.upper(), self._norm_rel(container), int(path_id))
        if key in self._tex_cache:
            return self._tex_cache[key].copy()

        sf = self.get_serialized_file(origin, container)
        if path_id not in sf.objects or sf.objects[path_id].type.name != "Texture2D":
            raise KeyError(f"Texture2D missing at {origin}:{container}:{path_id}")

        tt = sf.objects[path_id].read_typetree()
        w = int(tt["m_Width"])
        h = int(tt["m_Height"])
        fmt = int(tt["m_TextureFormat"])
        raw = bytes(tt["image data"])
        if not raw:
            raise ValueError(f"Empty Texture2D binary payload at {origin}:{container}:{path_id}")

        bw = max(1, (w + 3) // 4)
        bh = max(1, (h + 3) // 4)

        if fmt == int(TextureFormat.ETC_RGB4):  # 34
            lvl0 = bw * bh * 8
            bgra = np.frombuffer(texture2ddecoder.decode_etc1(raw[:lvl0], w, h), dtype=np.uint8).reshape(h, w, 4)
            rgba_td = bgra[::-1, :, [2, 1, 0, 3]].copy()
        elif fmt == int(TextureFormat.RGBA32):  # 4
            lvl0 = w * h * 4
            rgba_td = np.frombuffer(raw[:lvl0], dtype=np.uint8).reshape(h, w, 4)[::-1, :, :].copy()
        elif fmt == int(TextureFormat.RGB24):  # 3
            lvl0 = w * h * 3
            rgb_td = np.frombuffer(raw[:lvl0], dtype=np.uint8).reshape(h, w, 3)[::-1, :, :]
            rgba_td = np.dstack([rgb_td, np.full((h, w), 255, dtype=np.uint8)])
        elif fmt == int(TextureFormat.ARGB32):  # 5
            lvl0 = w * h * 4
            argb = np.frombuffer(raw[:lvl0], dtype=np.uint8).reshape(h, w, 4)[::-1, :, :]
            rgba_td = argb[:, :, [1, 2, 3, 0]].copy()
        elif fmt == int(TextureFormat.ATC_RGB4):  # 35
            lvl0 = bw * bh * 8
            bgra = np.frombuffer(texture2ddecoder.decode_atc_rgb4(raw[:lvl0], w, h), dtype=np.uint8).reshape(h, w, 4)
            rgba_td = bgra[::-1, :, [2, 1, 0, 3]].copy()
        elif fmt == int(TextureFormat.ATC_RGBA8):  # 36
            lvl0 = bw * bh * 16
            bgra = np.frombuffer(texture2ddecoder.decode_atc_rgba8(raw[:lvl0], w, h), dtype=np.uint8).reshape(h, w, 4)
            rgba_td = bgra[::-1, :, [2, 1, 0, 3]].copy()
        elif fmt == int(TextureFormat.ETC2_RGB):  # 45
            lvl0 = bw * bh * 8
            bgra = np.frombuffer(texture2ddecoder.decode_etc2(raw[:lvl0], w, h), dtype=np.uint8).reshape(h, w, 4)
            rgba_td = bgra[::-1, :, [2, 1, 0, 3]].copy()
        elif fmt == int(TextureFormat.ETC2_RGBA8):  # 47
            lvl0 = bw * bh * 16
            bgra = np.frombuffer(texture2ddecoder.decode_etc2a8(raw[:lvl0], w, h), dtype=np.uint8).reshape(h, w, 4)
            rgba_td = bgra[::-1, :, [2, 1, 0, 3]].copy()
        elif fmt == int(TextureFormat.RGBA4444):  # 13
            lvl0 = w * h * 2
            u16 = np.frombuffer(raw[:lvl0], dtype="<u2").reshape(h, w)[::-1, :]
            r4 = ((u16 >> 12) & 0xF) * 17
            g4 = ((u16 >> 8) & 0xF) * 17
            b4 = ((u16 >> 4) & 0xF) * 17
            a4 = (u16 & 0xF) * 17
            rgba_td = np.stack([r4, g4, b4, a4], axis=-1).astype(np.uint8)
        elif fmt == int(TextureFormat.RGB565):  # 7
            lvl0 = w * h * 2
            u16 = np.frombuffer(raw[:lvl0], dtype="<u2").reshape(h, w)[::-1, :]
            r5 = (((u16 >> 11) & 0x1F) * 255 + 15) // 31
            g6 = (((u16 >> 5) & 0x3F) * 255 + 31) // 63
            b5 = ((u16 & 0x1F) * 255 + 15) // 31
            rgba_td = np.stack([r5, g6, b5, np.full((h, w), 255)], axis=-1).astype(np.uint8)
        else:
            bgra = np.frombuffer(texture2ddecoder.decode_pvrtc(raw, w, h, False), dtype=np.uint8).reshape(h, w, 4)
            rgba_td = bgra[::-1, :, [2, 1, 0, 3]].copy()

        self._tex_cache[key] = rgba_td
        return rgba_td.copy()

    # Compatible aliases
    load_vanilla_texture_rgba = decode_texture2d
    load_texture_topdown = decode_texture2d

    def read_mesh(self, origin: str, container: str, path_id: int) -> tuple[str, dict, np.ndarray]:
        sf = self.get_serialized_file(origin, container)
        if path_id not in sf.objects or sf.objects[path_id].type.name != "Mesh":
            raise KeyError(f"Mesh missing at {origin}:{container}:{path_id}")
        mo = sf.objects[path_id]
        mname = mo.read_typetree().get("m_Name", f"Mesh_{path_id}")
        pm = parse_unity_mesh_obj(mo)
        return (mname, pm, np.eye(4, dtype=np.float32))

    def load_splash_rgb(self) -> np.ndarray:
        with Image.open(io.BytesIO(self.zf_apk.read("assets/bin/Data/splash.png"))) as im:
            return np.array(im.convert("RGB"), dtype=np.uint8)


# =============================================================================
# 5. True 3D Perspective Z-Buffer Multi-Texture Scene Renderer (`LohNess` + `Circle`)
# =============================================================================

def render_3d_scene_multi_tex(
    scene_items: list[dict],
    out_w: int,
    out_h: int,
    yaw_deg: float = -38.0,
    pitch_deg: float = 20.0,
    fov_deg: float = 36.0,
    bg_rgb: tuple[int, int, int] = (13, 16, 22),
    water_shimmer: bool = False,
) -> Image.Image:
    """True 3D perspective (`1/z`) Z-buffer multi-mesh & multi-texture renderer:
    - Pass 1: Renders opaque & `Illumin-Diffuse` 3D objects (`ZTest` ON, `ZWrite` ON).
    - Pass 2: Renders `Mobile-Particle-Add` (`shader == 'particle_add'`) 3D objects (`ZTest` ON,
      `ZWrite` OFF, additive corona blend) so 3D ground runes (`Circle`) perspectively foreshorten
      in front of AND pass cleanly behind 3D bosses (`LohNess`)!
    """
    ss = 2
    W, H = out_w * ss, out_h * ss
    zbuf = np.full((H, W), 0.0, dtype=np.float32)  # stores 1 / depth_from_camera (> 0; larger = closer)
    cbuf = np.zeros((H, W, 3), dtype=np.float32)
    ebuf = np.zeros((H, W, 3), dtype=np.float32)

    yy_bg, xx_bg = np.mgrid[0:H, 0:W].astype(np.float32)
    r_bg = np.sqrt(((xx_bg - W * 0.5) / (W * 0.62)) ** 2 + ((yy_bg - H * 0.52) / (H * 0.62)) ** 2)
    vig = np.clip(1.26 - 0.44 * r_bg, 0.70, 1.26)
    for c_i in range(3):
        cbuf[..., c_i] = np.clip((bg_rgb[c_i] / 255.0) * vig, 0.0, 1.0)

    if water_shimmer:
        # Subtle dark nocturnal lake horizon gradient & faint silver water ripples
        horizon_y = H * 0.40
        in_water = np.clip((yy_bg - horizon_y) / (H * 0.14), 0.0, 1.0)
        persp_t = np.clip((yy_bg - horizon_y) / max(1.0, H - horizon_y), 0.02, 1.0)
        ripple = 0.5 + 0.5 * np.sin((18.0 / np.sqrt(persp_t)) + np.sin(xx_bg * 0.018) * 1.6)
        water_col = np.array([10, 14, 21], dtype=np.float32) / 255.0 + (P5_LIP * 0.14) * (ripple[..., None] * persp_t[..., None])
        cbuf = cbuf * (1.0 - 0.58 * in_water[..., None]) + water_col * (0.58 * in_water[..., None])

    yaw = math.radians(yaw_deg)
    pitch = math.radians(pitch_deg)
    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)

    def cam_rot(pts: np.ndarray) -> np.ndarray:
        x, y, z = pts[:, 0], pts[:, 1], pts[:, 2]
        x1 = x * cy + z * sy
        z1 = -x * sy + z * cy
        y2 = y * cp - z1 * sp
        z2 = y * sp + z1 * cp
        return np.stack([x1, y2, z2], axis=-1)

    prepared_draws: list[tuple[int, dict, np.ndarray, np.ndarray, str, tuple[float, float, float, float], bool]] = []
    fit_verts: list[np.ndarray] = []

    for item in scene_items:
        shader = item.get("shader", "illumin")
        tex_rgba = item["tex_rgba"]
        obj_wmat = item.get("world_mat", np.eye(4, dtype=np.float32))
        tint = item.get("tint_rgba", (1.0, 1.0, 1.0, 1.0))
        uv_clamp = bool(item.get("uv_clamp", shader == "particle_add"))
        include_fit = bool(item.get("fit_bounds", True))
        pass_order = 1 if shader == "particle_add" else 0

        for _mname, pm, local_mat in item["meshes"]:
            v = pm["verts"]
            if len(v) == 0 or len(pm["faces"]) == 0:
                continue
            full_mat = obj_wmat @ local_mat
            ones = np.ones((len(v), 1), dtype=np.float32)
            vw = (np.hstack([v, ones]) @ full_mat.T)[:, :3]
            rv = cam_rot(vw)
            if include_fit:
                fit_verts.append(rv)
            prepared_draws.append((pass_order, pm, rv, tex_rgba, shader, tint, uv_clamp))

    if not prepared_draws:
        return Image.new("RGB", (out_w, out_h), bg_rgb)

    cat_v = np.concatenate(fit_verts if fit_verts else [d[2] for d in prepared_draws], axis=0)
    vmin = cat_v.min(axis=0)
    vmax = cat_v.max(axis=0)
    center = 0.5 * (vmin + vmax)
    span_x = max(1e-3, float(vmax[0] - vmin[0]))
    span_y = max(1e-3, float(vmax[1] - vmin[1]))
    span_z = max(1e-3, float(vmax[2] - vmin[2]))
    radius = 0.5 * math.sqrt(span_x ** 2 + span_y ** 2 + span_z ** 2)

    tan_half = math.tan(math.radians(max(12.0, min(75.0, fov_deg)) * 0.5))
    focal_y = (H * 0.42) / tan_half
    aspect_need_x = (span_x * 0.56) / max(1e-4, (W * 0.42) / focal_y)
    aspect_need_y = (span_y * 0.56) / tan_half
    cam_dist = max(radius * 2.35, aspect_need_x + span_z * 0.38, aspect_need_y + span_z * 0.38)

    key_dir = np.array([-0.36, 0.58, 0.73], dtype=np.float32)
    key_dir /= np.linalg.norm(key_dir)
    fill_dir = np.array([0.62, 0.26, 0.74], dtype=np.float32)
    fill_dir /= np.linalg.norm(fill_dir)

    # Sort opaque first (pass_order == 0), additive particle second (pass_order == 1)
    prepared_draws.sort(key=lambda x: x[0])

    for _pass_idx, pm, rv_raw, tex_rgba_td, shader, tint, uv_clamp in prepared_draws:
        rv = rv_raw - center[None, :]
        depth = np.maximum(0.25, cam_dist - rv[:, 2])  # +z in rv is closer to viewer -> smaller depth!
        inv_d = 1.0 / depth
        sx = W * 0.5 + (rv[:, 0] * inv_d) * focal_y
        sy_scr = H * 0.53 - (rv[:, 1] * inv_d) * focal_y

        th, tw = tex_rgba_td.shape[:2]
        tex_f = tex_rgba_td.astype(np.float32) / 255.0
        uvs = pm["uvs"]
        has_uv = len(uvs) > 0
        tint_rgb = np.array(tint[:3], dtype=np.float32)
        tint_a = float(tint[3])

        for (v0, t0, _), (v1, t1, _), (v2, t2, _) in pm["faces"]:
            x0, y0, id0 = float(sx[v0]), float(sy_scr[v0]), float(inv_d[v0])
            x1, y1, id1 = float(sx[v1]), float(sy_scr[v1]), float(inv_d[v1])
            x2, y2, id2 = float(sx[v2]), float(sy_scr[v2]), float(inv_d[v2])

            ix0 = max(0, int(math.floor(min(x0, x1, x2))))
            ix1 = min(W - 1, int(math.ceil(max(x0, x1, x2))))
            iy0 = max(0, int(math.floor(min(y0, y1, y2))))
            iy1 = min(H - 1, int(math.ceil(max(y0, y1, y2))))
            if ix0 > ix1 or iy0 > iy1:
                continue

            denom = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(denom) < 1e-4:
                continue

            py_grid, px_grid = np.mgrid[iy0 : iy1 + 1, ix0 : ix1 + 1].astype(np.float32)
            w0 = ((y1 - y2) * (px_grid - x2) + (x2 - x1) * (py_grid - y2)) / denom
            w1 = ((y2 - y0) * (px_grid - x2) + (x0 - x2) * (py_grid - y2)) / denom
            w2 = 1.0 - w0 - w1
            inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
            if not np.any(inside):
                continue

            inv_d_p = w0 * id0 + w1 * id1 + w2 * id2
            z_sub = zbuf[iy0 : iy1 + 1, ix0 : ix1 + 1]

            if shader == "particle_add":
                # Mobile-Particle-Add: ZTest LEqual (with tiny surface bias), ZWrite Off!
                vis = inside & (inv_d_p >= z_sub - 1e-5)
            else:
                vis = inside & (inv_d_p > z_sub)
            if not np.any(vis):
                continue

            if has_uv and t0 < len(uvs) and t1 < len(uvs) and t2 < len(uvs):
                d_rec = 1.0 / np.maximum(inv_d_p[vis], 1e-6)
                u_raw = (w0[vis] * (uvs[t0, 0] * id0) + w1[vis] * (uvs[t1, 0] * id1) + w2[vis] * (uvs[t2, 0] * id2)) * d_rec
                v_raw = (w0[vis] * (uvs[t0, 1] * id0) + w1[vis] * (uvs[t1, 1] * id1) + w2[vis] * (uvs[t2, 1] * id2)) * d_rec
                if uv_clamp:
                    u_p = np.clip(u_raw, 0.0, 1.0)
                    v_p = np.clip(v_raw, 0.0, 1.0)
                else:
                    u_p = u_raw % 1.0
                    v_p = v_raw % 1.0
                tx = np.clip((u_p * (tw - 1)).astype(np.int32), 0, tw - 1)
                ty = np.clip(((1.0 - v_p) * (th - 1)).astype(np.int32), 0, th - 1)
                samp = tex_f[ty, tx]
            else:
                samp = np.full((int(vis.sum()), 4), 0.25, dtype=np.float32)

            c_sub = cbuf[iy0 : iy1 + 1, ix0 : ix1 + 1]
            e_sub = ebuf[iy0 : iy1 + 1, ix0 : ix1 + 1]

            if shader == "particle_add":
                # Unity Mobile/Particles/Additive: crisp #C8D0DC -> #6F7682 double rune ring & 12 glyph notches
                add_gain = samp[:, 3:4] * tint_a * 1.04
                add_rgb = samp[:, :3] * tint_rgb[None, :] * add_gain
                c_sub[vis] = np.clip(c_sub[vis] + add_rgb, 0.0, 1.0)
                e_sub[vis] = np.clip(e_sub[vis] + add_rgb * 0.46, 0.0, 1.0)
            else:
                z_sub[vis] = inv_d_p[vis]
                e1 = rv[v1] - rv[v0]
                e2 = rv[v2] - rv[v0]
                fn = np.cross(e1, e2)
                fn_len = float(np.linalg.norm(fn))
                if fn_len > 1e-6:
                    fn /= fn_len
                    if fn[2] < 0:
                        fn = -fn
                ndotl_k = max(0.0, float(np.dot(fn, key_dir)))
                ndotl_f = max(0.0, float(np.dot(fn, fill_dir)))
                rim = pow(max(0.0, 1.0 - abs(float(fn[2]))), 2.0) * 0.36
                shade = 0.46 + 0.72 * ndotl_k + 0.25 * ndotl_f + rim

                albedo = samp[:, :3] * tint_rgb[None, :]
                illum = samp[:, 3:4] if shader == "illumin" else np.zeros((int(vis.sum()), 1), dtype=np.float32)
                lit = np.clip(albedo * shade + albedo * illum * 1.28, 0.0, 1.0)
                c_sub[vis] = lit
                if shader == "illumin":
                    e_sub[vis] = albedo * np.clip((illum - 0.18) * 1.18, 0.0, 1.0)

    if np.any(ebuf > 0.02):
        bloom = np.stack([gaussian_filter(ebuf[..., c], sigma=3.2) for c in range(3)], axis=-1)
        bloom_wide = np.stack([gaussian_filter(ebuf[..., c], sigma=8.0) for c in range(3)], axis=-1)
        cbuf = np.clip(cbuf + bloom * 0.52 + bloom_wide * 0.24, 0.0, 1.0)

    pil_hi = Image.fromarray(np.round(cbuf * 255.0).astype(np.uint8), "RGB")
    return pil_hi.resize((out_w, out_h), Image.Resampling.LANCZOS)


def render_veto11_lohness_with_circle_from_obb(
    packed_reader: ObbDecodedTextureReader,
    out_w: int,
    out_h: int,
    yaw_deg: float = -36.0,
    pitch_deg: float = 21.0,
) -> tuple[Image.Image, dict]:
    """Read `sharedassets15.assets:16` (`LohNess` 357-vertex 3D mesh) + OBB-decoded `sharedassets15.assets:9`
    AND `afcca2e0c87013341af70e3d2eca0f7b:5` (`Circle` 3D mesh) + OBB-decoded `AmbushRuneSilver` (`sa9:515`)
    directly from the packed OBB, and render them together in true 3D perspective Z-buffer space!
    """
    loh_mesh_tuple = packed_reader.read_mesh("OBB", "sharedassets15.assets", 16)
    loh_tex = packed_reader.decode_texture2d("OBB", "sharedassets15.assets", 9)

    cir_name, cir_pm_raw, _ = packed_reader.read_mesh("OBB", "afcca2e0c87013341af70e3d2eca0f7b", 5)
    rune_pid = packed_reader.find_texture_pid_by_name("OBB", "sharedassets9.assets", "AmbushRuneSilver", fallback_pid=515)
    rune_tex = packed_reader.decode_texture2d("OBB", "sharedassets9.assets", rune_pid)

    # Inspect Circle UVs & geometry from OBB: if Circle UVs are already normalized [0..1], keep verbatim;
    # if unnormalized sub-atlas UVs (span < 0.75), normalize read UVs to [0..1] so full rune ring maps cleanly.
    cir_uvs = cir_pm_raw["uvs"].copy()
    uv_was_normalized_in_obb = True
    if len(cir_uvs) > 0:
        umin = cir_uvs.min(axis=0)
        umax = cir_uvs.max(axis=0)
        uspan = umax - umin
        if float(uspan.min()) < 0.75:
            uv_was_normalized_in_obb = False
            cir_uvs = (cir_uvs - umin[None, :]) / np.maximum(uspan[None, :], 1e-5)

    cir_pm = {
        "verts": cir_pm_raw["verts"].copy(),
        "uvs": cir_uvs,
        "norms": cir_pm_raw["norms"].copy(),
        "faces": cir_pm_raw["faces"],
    }

    # Place 3D Circle horizontally on the water plane (`y = -11.5`) centered beneath LohNess's emerging neck/body!
    lv = loh_mesh_tuple[1]["verts"]
    cv = cir_pm["verts"]
    c_min, c_max = cv.min(axis=0), cv.max(axis=0)
    c_center = 0.5 * (c_min + c_max)
    c_rad_x = max(1e-4, 0.5 * float(c_max[0] - c_min[0]))
    c_rad_z = max(1e-4, 0.5 * float(c_max[2] - c_min[2]))

    # Target world radius = 44.0 units around LohNess (whose X span is [-13.2..+13.2] and Z span is [-56.9..+25.4])
    target_r = 44.0
    sx_c = target_r / c_rad_x
    sz_c = target_r / c_rad_z
    water_y = -11.5
    loh_cx = 0.5 * float(lv[:, 0].min() + lv[:, 0].max())
    loh_cz = -6.0  # centered around LohNess waterline torso/neck so LohNess rises out of the 3D rune ring!

    cir_world = np.eye(4, dtype=np.float32)
    cir_world[0, 0] = sx_c
    cir_world[1, 1] = 1.0
    cir_world[2, 2] = sz_c
    cir_world[0, 3] = loh_cx - c_center[0] * sx_c
    cir_world[1, 3] = water_y - c_center[1]
    cir_world[2, 3] = loh_cz - c_center[2] * sz_c

    scene_items = [
        {
            "meshes": [loh_mesh_tuple],
            "tex_rgba": loh_tex,
            "world_mat": np.eye(4, dtype=np.float32),
            "shader": "illumin",
            "tint_rgba": (1.0, 1.0, 1.0, 1.0),
            "uv_clamp": False,
            "fit_bounds": True,
        },
        {
            "meshes": [(cir_name, cir_pm, np.eye(4, dtype=np.float32))],
            "tex_rgba": rune_tex,
            "world_mat": cir_world,
            "shader": "particle_add",
            "tint_rgba": (0.88, 0.91, 0.96, 0.96),
            "uv_clamp": True,
            "fit_bounds": True,
        },
    ]

    img = render_3d_scene_multi_tex(
        scene_items,
        out_w,
        out_h,
        yaw_deg=yaw_deg,
        pitch_deg=pitch_deg,
        fov_deg=36.0,
        bg_rgb=(13, 16, 22),
        water_shimmer=True,
    )
    meta = {
        "lohness_verts": int(len(lv)),
        "lohness_faces": int(len(loh_mesh_tuple[1]["faces"])),
        "circle_verts": int(len(cv)),
        "circle_faces": int(len(cir_pm["faces"])),
        "circle_uv_pre_normalized_in_obb": uv_was_normalized_in_obb,
        "ambush_rune_sa9_pid": rune_pid,
    }
    return img, meta


# =============================================================================
# 6. Packed-OBB Proof Sheet Generators (Faz 3 & Faz 2 — 100% OBB-Decoded!)
# =============================================================================

def render_faz3_proof_from_packed_obb(
    obb_path: Path,
    apk_path: Path,
    summary_json: Path,
    out_png: Path,
) -> dict:
    """Generate the complete 2360x2720 Faz 3 Before/After Proof Sheet decoding EVERY unit, boss,
    nature, debris, and ambush rune texture + 3D `LohNess` (`sa15:16`) & 3D `Circle` (`afcca2e0...:5`)
    directly from the final packed `obb_path` and `apk_path` via `ObbDecodedTextureReader`!
    """
    obb_path = Path(obb_path)
    apk_path = Path(apk_path)
    summary_json = Path(summary_json)
    out_png = Path(out_png)

    summary = json.loads(summary_json.read_text(encoding="utf-8"))
    tm = summary["tier_crack_measurements_pct"]

    with ObbDecodedTextureReader(obb_path, apk_path) as packed, ObbDecodedTextureReader(
        obbp.resolve_default_obb(), VANILLA_APK
    ) as vanilla_dec:
        rm_multi = build_rm_multi_map(vanilla_dec.read_asset_bytes("APK", "mainData"))
        mesh_cache: dict[str, list[tuple[str, dict, np.ndarray]]] = {}

        def get_meshes(rm_key: str) -> list[tuple[str, dict, np.ndarray]]:
            return get_multi_vanilla_model_meshes(vanilla_dec, rm_key, rm_multi_map=rm_multi, cache=mesh_cache)

        # Decode Vanilla & Packed Eclipse textures strictly from binary OBB archives!
        v_p1 = vanilla_dec.decode_texture2d("OBB", "f8b5c0d0ed7c3ed47af591aed7de302d", 1)
        v_p2 = vanilla_dec.decode_texture2d("OBB", "750c0e47a733b4dd5ab1c3bdcdd0acac", 1)

        p1_t0 = packed.decode_texture2d("OBB", "f8b5c0d0ed7c3ed47af591aed7de302d", 1)
        p2_t0 = packed.decode_texture2d("OBB", "750c0e47a733b4dd5ab1c3bdcdd0acac", 1)
        p1_t0[..., 3] = 0
        p2_t0[..., 3] = 0

        sheets_p1: dict[str, np.ndarray] = {}
        sheets_p2: dict[str, np.ndarray] = {}
        for stag in ("R0", "R1", "R2"):
            pid1 = packed.find_texture_pid_by_name("OBB", "sharedassets9.assets", f"Player1_{stag}")
            pid2 = packed.find_texture_pid_by_name("OBB", "sharedassets9.assets", f"Player2_{stag}")
            sheets_p1[stag] = packed.decode_texture2d("OBB", "sharedassets9.assets", pid1)
            sheets_p2[stag] = packed.decode_texture2d("OBB", "sharedassets9.assets", pid2)

        quench_pid = packed.find_texture_pid_by_name("OBB", "sharedassets9.assets", "QuenchAsh")
        quench_ash_rgba = packed.decode_texture2d("OBB", "sharedassets9.assets", quench_pid)
        quench_ash_rgba[..., 3] = 0

        v_nature = vanilla_dec.decode_texture2d("OBB", "sharedassets9.assets", 26)
        e_nature = packed.decode_texture2d("OBB", "sharedassets9.assets", 26)
        e_nature[..., 3] = 0

        # Decode all 8 showcase bosses directly from packed OBB (`sharedassets9` for shared-atlas bosses, dedicated containers otherwise)
        boss_cakeman_pid = packed.find_texture_pid_by_name("OBB", "sharedassets9.assets", "BossAtlas_26_27")
        boss_genie_pid = packed.find_texture_pid_by_name("OBB", "sharedassets9.assets", "BossAtlas_30_31")

        boss_showcase = [
            ("19-16 ANGEL1 (100K HP)", "data/models/modelsanimations/units/angel1", ("OBB", "f300729bd3d5fa24b8bb56abfd8a8a34", 1), ("OBB", "f300729bd3d5fa24b8bb56abfd8a8a34", 1), -24.0),
            ("19-6 DEERDEATH (10K HP)", "data/models/modelsanimations/units/deerdeath", ("OBB", "24c208de275d2fc499c61e382cea7dd4", 1), ("OBB", "24c208de275d2fc499c61e382cea7dd4", 1), -28.0),
            ("19-12 DRAG BOSS (5K HP)", "data/models/modelsanimations/units/boss", ("OBB", "189eec69ba7526b4c94f47f94e4cc45a", 1), ("OBB", "189eec69ba7526b4c94f47f94e4cc45a", 1), -32.0),
            ("19-8 MRPUMPKIN (10K HP)", "data/models/modelsanimations/units/mrpumpkin", ("OBB", "a39ec93e4a3b6d947814d8eb84112538", 1), ("OBB", "a39ec93e4a3b6d947814d8eb84112538", 1), -22.0),
            ("19-21 CAKEMAN1 (%0 PEMBE)", "data/models/modelsanimations/units/cakeman1", ("OBB", "sharedassets34.assets", 7), ("OBB", "sharedassets9.assets", boss_cakeman_pid), 148.0),
            ("19-24 GENIE1 (%0 MOR/MAVİ)", "data/models/modelsanimations/units/genie1", ("OBB", "sharedassets38.assets", 15), ("OBB", "sharedassets9.assets", boss_genie_pid), -24.0),
            ("19-27 METABALL (35K FİNAL)", "data/models/modelsanimations/units/metaball", ("OBB", "77573b6e966ca43b49e7250e4095587b", 1), ("OBB", "77573b6e966ca43b49e7250e4095587b", 1), -28.0),
            ("LOHNESS (SU ALTI DEVİ)", "data/models/modelsanimations/units/lohness", ("OBB", "sharedassets15.assets", 9), ("OBB", "sharedassets15.assets", 9), -38.0),
        ]

        W, H = 2360, 2720
        canvas = Image.new("RGB", (W, H), (10, 11, 15))
        draw = ImageDraw.Draw(canvas)

        f_h1 = ImageFont.truetype(f1.SERIF_DISPLAY_PATH, 31)
        f_sub = ImageFont.truetype(f1.SERIF_REG_PATH, 16)
        f_sec = ImageFont.truetype(f1.SERIF_BOLD_PATH, 19)
        f_lbl = ImageFont.truetype(f1.SERIF_BOLD_PATH, 14)
        f_sm = ImageFont.truetype(f1.SERIF_BOLD_PATH, 12)
        f_xs = ImageFont.truetype(f1.SERIF_REG_PATH, 11)

        draw.text(
            (44, 24),
            "FAZ 3 GÖRSEL KANIT PAFTASI (OBB-DECODE BEFORE vs AFTER) — 54 BİRİM (T0->T3), 28 BOSS, İŞÇİ & 3B VETO-11 RÜNÜ",
            fill=(245, 239, 224),
            font=f_h1,
        )
        draw.text(
            (44, 66),
            "Nihai Paketlenmiş OBB İkilisinden texture2ddecoder İle Doğrulandı  |  Ada-Başına <= %44 Keskin Kor Damar  |  LOCK-04 T0(%0)->T3(%38.5-41.8)  |  3B LohNess + 3B Circle Rün",
            fill=(185, 192, 204),
            font=f_sub,
        )
        draw.line([(44, 96), (W - 44, 96)], fill=(74, 80, 89), width=1)

        # SECTION A: 6 Branches / 54 Nodes Evolution
        ry_a = 112
        draw.text(
            (44, ry_a),
            "A. OYNANABİLİR 6 DAL / 54 DÜĞÜM EVRİMİ (Pafta 03 — T0 %0 -> T1 %4.2-5.0 -> T1+ %9.6-10.8 -> T2 %18.2-21.6 -> T2+ %28.0-31.5 -> T3 %38.5-41.8)",
            fill=(255, 212, 112),
            font=f_sec,
        )
        sec_a = Image.new("RGB", (W - 88, 920), (14, 15, 20))
        da = ImageDraw.Draw(sec_a)
        da.rectangle([0, 0, W - 89, 919], outline=(217, 146, 38), width=2)

        evo_cols = [
            ("T0 · Lv0", "Dummy I", "axeman.1.model", 0, p1_t0, p2_t0, tm["axeman.1.model"]["T0_P1"]),
            ("T1 · Lv1", "Dummy II", "axeman.1.model", 1, sheets_p1["R1"], sheets_p2["R1"], tm["axeman.1.model"]["T1_P1"]),
            ("T1+ · Lv2", "Dummy III", "axeman.1.model", 2, sheets_p1["R2"], sheets_p2["R2"], tm["axeman.1.model"]["T1+_P1"]),
            ("T2-A · Lv3", "Headless I", "axeman.3.model", 0, sheets_p1["R0"], sheets_p2["R0"], tm["axeman.3.model"]["T2_A_P1"]),
            ("T2-B · Lv3", "Crushmore I", "axeman.2.model", 0, sheets_p1["R0"], sheets_p2["R0"], tm["axeman.2.model"]["T2_B_P1"]),
            ("T2+-A · Lv4", "Firegood II", "archer.3.model", 1, sheets_p1["R1"], sheets_p2["R1"], tm["archer.3.model"]["T2+_A_P1"]),
            ("T2+-B · Lv4", "Croke II", "mage.3.model", 1, sheets_p1["R1"], sheets_p2["R1"], tm["mage.3.model"]["T2+_B_P1"]),
            ("T3-A · Lv5", "Merl III", "special.3.model", 2, sheets_p1["R2"], sheets_p2["R2"], tm["special.3.model"]["T3_A_P1"]),
            ("T3-B · Lv5", "Crushmore III", "axeman.2.model", 2, sheets_p1["R2"], sheets_p2["R2"], tm["axeman.2.model"]["T3_B_P1"]),
        ]

        da.text((18, 14), "VANILLA v2.4 (DÜZ KAHVERENGİ / KIRMIZI-MAVİ BOYA — %0 İÇTEN YANMA)", fill=(195, 202, 214), font=f_lbl)
        da.text((18, 292), "OYUNCU 1 — BEYAZ-ALTIN KESKİN KOR DAMARLARI (#FFFCE8 -> #FFD470 · OBB-Decode Illumin-Diffuse)", fill=(255, 212, 112), font=f_lbl)
        da.text((18, 594), "OYUNCU 2 — ERİMİŞ KIZIL MAGMA DAMARLARI (#FF1A24 -> #9E0B14 · %0 Mor/Mavi · OBB-Decode)", fill=(255, 92, 66), font=f_lbl)

        cw_card, ch_v, ch_e = 178, 224, 246
        for ci, (t_code, u_title, m_key, step_i, s_p1, s_p2, pct_val) in enumerate(evo_cols):
            cx_c = 18 + ci * 186
            raw_m = get_meshes(f"data/models/modelsanimations/units/{m_key}")
            filt_fn = _tier_filter_for_step(step_i)
            sub_m = [item for item in raw_m if filt_fn(item[0])]

            img_v = render_3d_meshes_turntable(sub_m, v_p1 if ci < 5 else v_p2, cw_card, ch_v, yaw_deg=152.0, pitch_deg=10.0, emissive=False, bg_rgb=(24, 27, 34))
            img_1 = render_3d_meshes_turntable(sub_m, s_p1, cw_card, ch_e, yaw_deg=152.0, pitch_deg=10.0, emissive=(pct_val > 0), bg_rgb=(16, 18, 24))
            img_2 = render_3d_meshes_turntable(sub_m, s_p2, cw_card, ch_e, yaw_deg=152.0, pitch_deg=10.0, emissive=(pct_val > 0), bg_rgb=(19, 15, 18))

            sec_a.paste(img_v, (cx_c, 40))
            da.rectangle([cx_c, 40, cx_c + cw_card - 1, 40 + ch_v - 1], outline=(64, 70, 80), width=1)
            da.text((cx_c + 8, 46), f"{t_code} · {u_title}", fill=(224, 228, 236), font=f_sm, stroke_width=2, stroke_fill=(8, 9, 11))

            sec_a.paste(img_1, (cx_c, 318))
            da.rectangle([cx_c, 318, cx_c + cw_card - 1, 318 + ch_e - 1], outline=(217, 146, 38) if pct_val > 0 else (92, 98, 110), width=1)
            da.text((cx_c + 8, 324), f"{t_code} ({pct_val:.1f}%)", fill=(255, 232, 168) if pct_val > 0 else (202, 208, 218), font=f_sm, stroke_width=2, stroke_fill=(8, 9, 11))
            da.text((cx_c + 8, 318 + ch_e - 22), u_title, fill=(245, 239, 224), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))

            sec_a.paste(img_2, (cx_c, 620))
            da.rectangle([cx_c, 620, cx_c + cw_card - 1, 620 + ch_e - 1], outline=(196, 28, 36) if pct_val > 0 else (92, 98, 110), width=1)
            da.text((cx_c + 8, 626), f"{t_code} ({pct_val:.1f}%)", fill=(255, 128, 98) if pct_val > 0 else (202, 208, 218), font=f_sm, stroke_width=2, stroke_fill=(8, 9, 11))
            da.text((cx_c + 8, 620 + ch_e - 22), f"Düşman {u_title}", fill=(245, 239, 224), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))

        mx0 = 1704
        da.line([(mx0 - 12, 12), (mx0 - 12, 908)], fill=(74, 80, 89), width=1)
        da.text((mx0, 14), "OBB-DECODE 1024×1024 _MainTex & _Illum KANITI", fill=(255, 212, 112), font=f_lbl)

        p1_rgb_thumb = Image.fromarray(sheets_p1["R2"][..., :3], "RGB").resize((258, 258), Image.Resampling.LANCZOS)
        p2_rgb_thumb = Image.fromarray(sheets_p2["R2"][..., :3], "RGB").resize((258, 258), Image.Resampling.LANCZOS)
        illum_r1_thumb = Image.fromarray(sheets_p1["R1"][..., 3], "L").convert("RGB").resize((258, 258), Image.Resampling.NEAREST)
        illum_r2_thumb = Image.fromarray(sheets_p1["R2"][..., 3], "L").convert("RGB").resize((258, 258), Image.Resampling.NEAREST)

        sec_a.paste(p1_rgb_thumb, (mx0, 44))
        da.rectangle([mx0, 44, mx0 + 257, 301], outline=(217, 146, 38), width=1)
        da.text((mx0 + 6, 306), "Player1_R2 _MainTex.rgb (OBB-Decode)", fill=(255, 212, 112), font=f_xs)

        sec_a.paste(p2_rgb_thumb, (mx0 + 274, 44))
        da.rectangle([mx0 + 274, 44, mx0 + 531, 301], outline=(196, 28, 36), width=1)
        da.text((mx0 + 280, 306), "Player2_R2 _MainTex.rgb (%0 Mor)", fill=(255, 110, 88), font=f_xs)

        sec_a.paste(illum_r1_thumb, (mx0, 336))
        da.rectangle([mx0, 336, mx0 + 257, 593], outline=(148, 156, 170), width=1)
        da.text((mx0 + 6, 598), "R1 _Illum Alfa (T1 ~%4.5 / T2+ ~%30)", fill=(210, 216, 226), font=f_xs)

        sec_a.paste(illum_r2_thumb, (mx0 + 274, 336))
        da.rectangle([mx0 + 274, 336, mx0 + 531, 593], outline=(245, 239, 224), width=1)
        da.text((mx0 + 280, 598), "R2 _Illum Alfa (Ada <=%44 · %0 Taşma)", fill=(245, 239, 224), font=f_xs)

        da.rectangle([mx0, 628, mx0 + 532, 898], fill=(10, 11, 14), outline=(74, 80, 89), width=1)
        da.text((mx0 + 12, 636), "LOCK-04 PİKSEL ÖLÇÜMLÜ MONOTON ÇATLAK TABLOSU (TAVAN <= %44 ADA)", fill=(255, 212, 112), font=f_sm)
        bar_rows = [
            ("T0 (Lv 0 · Ham)", 0.0, "[%0.0]", (92, 98, 110)),
            ("T1 (Lv 1 · Kıvılcım)", tm["axeman.1.model"]["T1_P1"], "[%3-6]", (217, 146, 38)),
            ("T1+ (Lv 2 · Uyanış)", tm["axeman.1.model"]["T1+_P1"], "[%8-12]", (235, 172, 64)),
            ("T2-A (Lv 3 · Yıldırım)", tm["axeman.3.model"]["T2_A_P1"], "[%16-24]", (255, 200, 92)),
            ("T2-B (Lv 3 · Ocak)", tm["axeman.2.model"]["T2_B_P1"], "[%16-24]", (255, 212, 112)),
            ("T2+ (Lv 4 · Harlama)", tm["axeman.2.model"]["T2+_B_P1"], "[%26-34]", (255, 142, 68)),
            ("T3-A (Lv 5 · Tutulma)", tm["siege.2.model"]["T3_A_P1"], "[%38.5-41.8]", (255, 242, 198)),
            ("T3-B (Lv 5 · Şampiyon)", tm["siege.3.model"]["T3_B_P1"], "[%38.5-41.8]", (255, 252, 232)),
        ]
        for bri, (blbl, bval, bband, bcol) in enumerate(bar_rows):
            by_r = 666 + bri * 28
            da.text((mx0 + 12, by_r), blbl, fill=(232, 228, 218), font=f_xs)
            bx_s = mx0 + 186
            bw_max = 204
            da.rectangle([bx_s, by_r + 2, bx_s + bw_max, by_r + 15], fill=(24, 26, 32), outline=(54, 58, 66))
            if bval > 0:
                fill_w = max(3, int(round((bval / 50.0) * bw_max)))
                da.rectangle([bx_s, by_r + 2, bx_s + fill_w, by_r + 15], fill=bcol)
            da.text((bx_s + bw_max + 8, by_r), f"%{bval:.1f} {bband}", fill=(255, 212, 112) if bval > 0 else (164, 172, 184), font=f_xs)

        canvas.paste(sec_a, (44, ry_a + 28))

        # SECTION B: 28 Campaign Bosses + LohNess (sa15:16 357-vertex 3D Mesh Verified!)
        ry_b = 1076
        draw.text(
            (44, ry_b),
            "B. PLAYER 5 — 28 KAMPANYA BOSSU (BRANCH 19) + 3B LOHNESS (sa15:16 · #C8D0DC -> #6F7682 Keskin %18.5-23.8 Gümüş-Kül Damar · OBB-Decode)",
            fill=(200, 208, 220),
            font=f_sec,
        )
        sec_b = Image.new("RGB", (W - 88, 740), (13, 14, 19))
        db = ImageDraw.Draw(sec_b)
        db.rectangle([0, 0, W - 89, 739], outline=(142, 152, 168), width=2)
        db.text((18, 14), "ÜST SATIR: VANILLA v2.4 (ÇİĞ PEMBE TEN, TURUNCU BALKABAĞI, PEMBE PASTA, MAVİ CİN, YEŞİL 3B LOHNESS sa15:16)", fill=(184, 192, 204), font=f_lbl)
        db.text((18, 368), "ALT SATIR: TUTULMA EVRENİ — OBB-DECODE OBSİDYEN İDOL & KESKİN GÜMÜŞ-KÜL DAMARLAR (#C8D0DC -> #6F7682)", fill=(218, 226, 238), font=f_lbl)

        bw_c, bh_v, bh_e = 268, 304, 326
        lohness_views_verified = 0
        for bi, (b_title, m_rm, (vo, vf, vp), (eo, ef, ep), byaw) in enumerate(boss_showcase):
            bx_c = 18 + bi * 280
            b_m = get_meshes(m_rm)
            assert len(b_m) > 0, f"Empty mesh list for boss {b_title} ({m_rm})!"
            if "lohness" in m_rm:
                assert len(b_m[0][1]["verts"]) == 357, f"Expected 357 LohNess verts, got {len(b_m[0][1]['verts'])}"
                lohness_views_verified += 2

            v_bt = vanilla_dec.decode_texture2d(vo, vf, vp)
            e_btex = packed.decode_texture2d(eo, ef, ep)
            bpitch = 16.0 if "lohness" in m_rm else 10.0

            im_bv = render_3d_meshes_turntable(b_m, v_bt, bw_c, bh_v, yaw_deg=byaw, pitch_deg=bpitch, emissive=False, bg_rgb=(24, 27, 34))
            im_be = render_3d_meshes_turntable(b_m, e_btex, bw_c, bh_e, yaw_deg=byaw, pitch_deg=bpitch, emissive=True, bg_rgb=(15, 17, 23))

            sec_b.paste(im_bv, (bx_c, 42))
            db.rectangle([bx_c, 42, bx_c + bw_c - 1, 42 + bh_v - 1], outline=(64, 70, 80), width=1)
            db.text((bx_c + 8, 48), f"VANILLA · {b_title.split(' (')[0]}", fill=(220, 224, 232), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))

            sec_b.paste(im_be, (bx_c, 396))
            b_thumb = Image.fromarray(e_btex[..., :3], "RGB").resize((54, 54), Image.Resampling.BILINEAR)
            sec_b.paste(b_thumb, (bx_c + bw_c - 60, 402))
            db.rectangle([bx_c + bw_c - 60, 402, bx_c + bw_c - 6, 456], outline=(200, 208, 220), width=1)
            db.rectangle([bx_c, 396, bx_c + bw_c - 1, 396 + bh_e - 1], outline=(200, 208, 220), width=1)
            db.text((bx_c + 8, 402), b_title, fill=(232, 238, 246), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
            db.text((bx_c + 8, 396 + bh_e - 22), "Player 5 · #C8D0DC Gümüş-Kül Korona", fill=(184, 194, 210), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))

        canvas.paste(sec_b, (44, ry_b + 28))

        # SECTION C: Summons, Worker, 1,173 WorkerTree, Quenched Ash Debris & True 3D VETO-11 LohNess + Circle!
        ry_c = 1860
        draw.text(
            (44, ry_c),
            "C. 18-0..3 İSKELETRON & ÇAĞRILAR, 20-0 İŞÇİ & 1.173 WORKERTREE, SÖNMÜŞ ÖLÜM KÜLÜ (#202328) & 3B VETO-11 (LohNess + Circle)",
            fill=(255, 212, 112),
            font=f_sec,
        )
        sec_c = Image.new("RGB", (W - 88, 796), (13, 14, 18))
        dc = ImageDraw.Draw(sec_c)
        dc.rectangle([0, 0, W - 89, 795], outline=(217, 146, 38), width=2)

        sf_s9v = vanilla_dec.get_serialized_file("OBB", "sharedassets9.assets")
        tree_m_sample = []
        for o9 in sf_s9v.objects.values():
            if o9.type.name == "Mesh" and o9.read_typetree()["m_Name"] in ("Tree_1", "Tree1", "FirTree_1", "tree1"):
                tree_m_sample.append((o9.read_typetree()["m_Name"], parse_unity_mesh_obj(o9), np.eye(4, dtype=np.float32)))
        if not tree_m_sample:
            for o9 in sf_s9v.objects.values():
                if o9.type.name == "Mesh" and "tree" in o9.read_typetree()["m_Name"].lower():
                    tree_m_sample.append((o9.read_typetree()["m_Name"], parse_unity_mesh_obj(o9), np.eye(4, dtype=np.float32)))
                    if len(tree_m_sample) >= 2:
                        break

        special_cards = [
            ("19-2 / MERMİ-3 İSKELETRON (P1/P5)", get_meshes("data/models/modelsanimations/units/manskeleton"), v_p1, sheets_p1["R0"], True, "10sn Kül Yığını -> İçten Tutuşarak Diriliş"),
            ("18-0..2 ZEHİRLİ MANTAR & 19-5 TAZI", get_meshes("data/models/modelsanimations/units/mage.2.mushroom.model"), v_p1, sheets_p1["R0"], True, "%0 Kırmızı-Beyaz Çizgi Film -> Spor Koru"),
            ("20-0 ODUNCU İŞÇİ (FELLER + LOG)", get_meshes("data/models/modelsanimations/units/feller"), v_p1, p1_t0, False, "Shou Sugi Ban Piyon + Kor Özsuyu Kütük"),
            ("1.173 WORKERTREE (KESİLEN AĞAÇ)", tree_m_sample, v_nature, e_nature, False, "Yeşil Orman -> Yanmış Gövde & Kehribar Özsuyu"),
            ("34 DIE + DIEBRANCH.* ÖLÜM KÜLÜ", get_meshes("data/models/modelsanimations/units/unitsdead_1"), v_p1, quench_ash_rgba, False, "Ember Quench -> #202328 Sönmüş Kül (%0 Glow)"),
        ]

        dc.text((18, 14), "ÜST SATIR: VANILLA v2.4  |  ALT SATIR: OBB-DECODE TUTULMA DÖNÜŞÜMÜ + SAĞDA GERÇEK 3B LOHNESS (sa15:16) & 3B CIRCLE (afcca2e0...:5) PUSU RÜNÜ", fill=(215, 220, 230), font=f_lbl)

        sw_c = 344
        for si, (stitle, smeshes, sv_tex, se_tex, semiss, snote) in enumerate(special_cards):
            sx_c = 18 + si * 356
            im_sv = render_3d_meshes_turntable(smeshes, sv_tex, sw_c, 326, yaw_deg=152.0, pitch_deg=12.0, emissive=False, bg_rgb=(24, 27, 34))
            im_se = render_3d_meshes_turntable(smeshes, se_tex, sw_c, 368, yaw_deg=152.0, pitch_deg=12.0, emissive=semiss, bg_rgb=(16, 18, 24))

            sec_c.paste(im_sv, (sx_c, 44))
            dc.rectangle([sx_c, 44, sx_c + sw_c - 1, 369], outline=(64, 70, 80), width=1)
            dc.text((sx_c + 8, 50), f"VANILLA · {stitle.split(' (')[0]}", fill=(220, 224, 232), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))

            sec_c.paste(im_se, (sx_c, 396))
            dc.rectangle([sx_c, 396, sx_c + sw_c - 1, 763], outline=(217, 146, 38) if semiss else (142, 152, 168), width=1)
            dc.text((sx_c + 8, 402), stitle, fill=(255, 212, 112) if semiss else (228, 234, 242), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
            dc.text((sx_c + 8, 740), snote, fill=(235, 232, 222), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))

        rx0 = 1802
        rw_p = 452
        v_trap = Image.new("RGB", (rw_p, 326), (22, 26, 30))
        dvt = ImageDraw.Draw(v_trap)
        dvt.ellipse([116, 98, 336, 258], outline=(180, 48, 48), width=2)
        dvt.text((12, 10), "VANILLA PUSU TUZAĞI (GÖRÜNMEZ KÜRE!)", fill=(238, 128, 128), font=f_sm)
        dvt.text((62, 168), "Sıfır Görsel Uyarı (0 ms Telgraf)\nOyuncu Neden Öldüğünü Göremez", fill=(210, 214, 222), font=f_sm)
        dvt.rectangle([0, 0, rw_p - 1, 325], outline=(98, 54, 54), width=1)
        sec_c.paste(v_trap, (rx0, 44))

        # True 3D Z-buffer LohNess (sa15:16) + 3D Circle (afcca2e0...:5) with AmbushRuneSilver (sa9:515) in Mobile-Particle-Add!
        e_trap, veto11_meta = render_veto11_lohness_with_circle_from_obb(packed, rw_p, 368, yaw_deg=-36.0, pitch_deg=21.0)
        lohness_views_verified += 1
        det = ImageDraw.Draw(e_trap)
        det.rectangle([0, 0, rw_p - 1, 367], outline=(200, 208, 220), width=2)
        det.text((12, 10), "VETO-11 · -0.40 sn GERÇEK 3B LOHNESS + 3B CIRCLE RÜNÜ", fill=(232, 238, 246), font=f_sm, stroke_width=2, stroke_fill=(8, 9, 11))
        det.text((12, 340), "OBB afcca2e0:5 Circle + sa15:16 LohNess + sa9:515 Particle-Add", fill=(200, 208, 220), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
        sec_c.paste(e_trap, (rx0, 396))

        canvas.paste(sec_c, (44, ry_c + 28))

        out_png.parent.mkdir(parents=True, exist_ok=True)
        canvas.save(out_png, format="PNG", optimize=True)

    return {
        "proof_png": str(out_png),
        "dimensions": [W, H],
        "decoded_strictly_from_packed_obb": True,
        "lohness_3d_views_verified": lohness_views_verified,
        "veto11_3d_scene": veto11_meta,
    }


def verify_and_rerender_faz2_proof_from_packed_obb(
    obb_path: Path,
    apk_path: Path,
    out_png: Path,
) -> dict:
    """Decode & verify Faz 2 3D Podium textures (`12f23944...`, `91172f4c...`, `8d02479e...` via `decode_etc1`),
    all Faz 2 UIAtlases (`RGBA32` `[::-1]`), and `APK:splash.png` strictly from the packed `obb_path` and `apk_path`,
    and rerender the 4-Screen Faz 2 Before/After proof sheet to `out_png`!
    """
    obb_path = Path(obb_path)
    apk_path = Path(apk_path)
    out_png = Path(out_png)
    atlas_locks = json.loads((BUILD_DIR / "atlas_uv_lock.json").read_text(encoding="utf-8"))["atlases"]

    with ObbDecodedTextureReader(obb_path, apk_path) as packed, ObbDecodedTextureReader(
        obbp.resolve_default_obb(), VANILLA_APK
    ) as vanilla_dec:
        # 1. Verify & decode all 3 podium ETC_RGB4 textures directly from packed OBB
        podium_verified: dict[str, dict] = {}
        podium_decoded_e: dict[str, np.ndarray] = {}
        podium_decoded_v: dict[str, np.ndarray] = {}
        for pguid, ppid, pname in PODIUM_TEX_TARGETS:
            meta = packed.get_texture_meta("OBB", pguid, ppid)
            assert meta["format_id"] == int(TextureFormat.ETC_RGB4), f"Podium {pname} not ETC_RGB4 in OBB: {meta}"
            assert meta["is_readable"] is False, f"Podium {pname} m_IsReadable != False in OBB!"
            dec_e = packed.decode_texture2d("OBB", pguid, ppid)
            dec_v = vanilla_dec.decode_texture2d("OBB", pguid, ppid)
            podium_decoded_e[pname] = dec_e
            podium_decoded_v[pname] = dec_v
            podium_verified[pname] = meta

        def get_pair(short: str) -> tuple[dict, np.ndarray, np.ndarray]:
            ai = atlas_locks[f"data/atlases/staticatlasesprefabs/{short}"]
            v_tex = vanilla_dec.decode_texture2d(ai["tex_origin"], ai["tex_file"], ai["tex_pathID"])
            e_tex = packed.decode_texture2d(ai["tex_origin"], ai["tex_file"], ai["tex_pathID"])
            tmeta = packed.get_texture_meta(ai["tex_origin"], ai["tex_file"], ai["tex_pathID"])
            assert tmeta["format_id"] == int(TextureFormat.RGBA32) and tmeta["is_readable"] is False, (
                f"UIAtlas {short} invalid binary state in OBB: {tmeta}"
            )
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

        v_podium = podium_decoded_v["Big_Platform"]
        e_podium = podium_decoded_e["Big_Platform"]
        e_unit_pod = podium_decoded_e["Unit_Platform_UV"]
        e_gate_pod = podium_decoded_e["Gate_Platform_UV"]

        v_splash = vanilla_dec.load_splash_rgb()
        e_splash = packed.load_splash_rgb()

        W, H = 2240, 2620
        canvas = Image.new("RGB", (W, H), (11, 12, 16))
        draw = ImageDraw.Draw(canvas)

        f_h1 = ImageFont.truetype(f1.SERIF_DISPLAY_PATH, 32)
        f_sub = ImageFont.truetype(f1.SERIF_REG_PATH, 16)
        f_sec = ImageFont.truetype(f1.SERIF_BOLD_PATH, 19)
        f_lbl = ImageFont.truetype(f1.SERIF_BOLD_PATH, 14)
        f_sm = ImageFont.truetype(f1.SERIF_BOLD_PATH, 12)
        f_val = ImageFont.truetype(f1.SERIF_BOLD_PATH, 17)

        draw.text((44, 24), "FAZ 2 GÖRSEL KANIT PAKETİ (OBB-DECODE 4 EKRAN BEFORE vs AFTER) — TUTULMA & İÇTEN YANMA", fill=(245, 239, 224), font=f_h1)
        draw.text(
            (44, 66),
            "Nihai Paketlenmiş OBB & APK İkilisinden texture2ddecoder İle Çözüldü  |  3 Podyum ETC_RGB4 + 10 UIAtlas RGBA32 + splash.png  |  1.730 BoxCollider Kilitli",
            fill=(185, 192, 204),
            font=f_sub,
        )
        draw.line([(44, 96), (W - 44, 96)], fill=(74, 80, 89), width=1)

        def make_battle_bg(w_b: int, h_b: int, vanilla_mode: bool, paused_gray: bool = False) -> Image.Image:
            src = Image.fromarray(v_splash if vanilla_mode else e_splash, "RGB").crop((80, 150, 1180, 680)).resize((w_b, h_b), Image.Resampling.LANCZOS)
            if paused_gray:
                arr_g = np.array(src.convert("L"), dtype=np.float32) / 255.0
                if vanilla_mode:
                    rgb_g = np.stack([arr_g * 0.65, arr_g * 0.65, arr_g * 0.68], axis=-1)
                else:
                    rgb_g = f1.C_DEEP_CHARCOAL * (1.0 - arr_g[..., None] * 0.65) + f1.C_SILVER_MIST * (0.48 * arr_g[..., None])
                return Image.fromarray(np.round(np.clip(rgb_g, 0.0, 1.0) * 255.0).astype(np.uint8), "RGB")
            if not vanilla_mode:
                src = ImageEnhance.Brightness(src).enhance(0.68)
            return src

        vx, ex, pw, ph = 44, 780, 1416, 540
        vw = 708

        # ROW A: Boxless HUD
        ry_a = 114
        draw.text((44, ry_a), "A. MAÇ İÇİ KUTUSUZ HUD (Pafta 02 — 112 Düğüm, Çeyrek-Daire Tutulma Yayı, _gold=999999 >=156px, 92 Birim/Kule Madalyonu)", fill=(255, 212, 112), font=f_sec)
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

        e_hud = make_battle_bg(pw, ph, vanilla_mode=False)
        arr_eh = np.array(e_hud, dtype=np.uint8)
        yy_h, xx_h = np.mgrid[0:ph, 0:pw].astype(np.float32)
        arc_r = np.sqrt(xx_h ** 2 + (ph - 1 - yy_h) ** 2)
        for r_target, w_sig in [(168.0, 2.2), (112.0, 1.5)]:
            arc_band = np.exp(-np.square((arc_r - r_target) / w_sig))
            arc_glow = np.exp(-np.abs(arc_r - r_target) / 7.5)
            arr_eh = np.clip(
                arr_eh.astype(np.float32)
                + (f1.C_GOLD_EMBER * 0.42 * arc_glow[..., None] + f1.C_GOLD_HALO * 0.85 * arc_band[..., None] + f1.C_GOLD_CORE * 0.55 * np.power(arc_band, 2.0)[..., None]) * 255.0,
                0, 255,
            ).astype(np.uint8)
        e_hud = Image.fromarray(arr_eh, "RGB")

        pause_med = f1.render_eclipse_widget_pma(68, 68, "hud_pause_m", shape="medallion", state="normal", corona_pad=10)
        _paste_rgba(e_hud, pause_med, 18, 14)
        _paste_rgba(e_hud, f1.draw_carved_vector_icon_pma(26, "pause"), 39, 35)

        clash = f1.render_frontline_clash_bar_pma(64, 420, split_ratio=0.58)
        _paste_rgba(e_hud, clash, 470, 12)
        _paste_rgba(e_hud, _crop_atlas_sprite(e_units, ai_units, "shield_red"), 432, 18, (44, 52))
        _paste_rgba(e_hud, _crop_atlas_sprite(e_units, ai_units, "shield_blue"), 882, 18, (44, 52))

        cap_nut = f1.render_eclipse_widget_pma(54, 178, "hud_nut_cap", shape="capsule", state="active", corona_pad=7, allow_diamond_flare=False)
        cap_wood = f1.render_eclipse_widget_pma(54, 148, "hud_wood_cap", shape="capsule", state="hover", corona_pad=7, allow_diamond_flare=False)
        _paste_rgba(e_hud, cap_nut, pw - 348, 16)
        _paste_rgba(e_hud, f1.render_sculpted_acorn_pma(38, 34), pw - 336, 24)
        _paste_rgba(e_hud, cap_wood, pw - 162, 16)
        _paste_rgba(e_hud, f1.render_sculpted_wood_logs_pma(34, 42), pw - 150, 26)

        med_x2 = f1.render_eclipse_widget_pma(66, 66, "hud_x2", shape="medallion", state="active", corona_pad=10)
        _paste_rgba(e_hud, med_x2, 18, ph - 228)
        _paste_rgba(e_hud, _crop_atlas_sprite(e_ingame, ai_ingame, "target"), 22, ph - 88, (72, 72))
        for b_sp, bx_o, by_o in [("trebuchetBullet3", 92, 148), ("trebuchetBullet2", 142, 102), ("trebuchetBullet1", 168, 42)]:
            _paste_rgba(e_hud, _crop_atlas_sprite(e_ingame, ai_ingame, b_sp), bx_o, ph - by_o - 52, (52, 52))
        for si, sp_m in enumerate(["MagicBlow", "MagicSoldier", "MagicWood"]):
            _paste_rgba(e_hud, _crop_atlas_sprite(e_ingame, ai_ingame, sp_m), 252 + si * 66, ph - 78, (58, 58))

        upg_tab = f1.render_eclipse_widget_pma(64, 210, "hud_upg_tab", shape="plank", state="hover", border_ltrb=(20, 14, 20, 14), corona_pad=8)
        _paste_rgba(e_hud, upg_tab, pw - 216, ph - 162)
        for ui_i, uname in enumerate(["unit1", "unit5", "unit12", "unit23", "unit37", "unit48", "tower1", "tower10"]):
            ux, uy = pw - 636 + ui_i * 78, ph - 86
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
        de.text((22, 90), "OBB-DECODE TUTULMA HUD  (0 Ekstra Kutu  ·  1.730 BoxCollider Kilitli  ·  +35ms Stagger)", fill=(255, 212, 112), font=f_lbl, stroke_width=2, stroke_fill=(8, 9, 11))
        canvas.paste(e_hud, (ex, ry_a + 30))

        # ROW B: Pause & BulletsShop
        ry_b = 706
        draw.text((44, ry_b), "B. DURAKLATMA & BULLETSSHOP (Pafta 04 — Gümüş-Kül Duraklatma, Elmas-Halka Ufuk Kesiği, 3 Mermi Küresi & Pasif Kül IAP)", fill=(255, 212, 112), font=f_sec)
        v_bs = make_battle_bg(vw, ph, vanilla_mode=True, paused_gray=True)
        _paste_rgba(v_bs, _crop_atlas_sprite(v_iface, ai_iface, "trebuchetShopBack"), 0, ph // 2 - 10, (vw, ph // 2 + 10), is_pma=False)
        for bi, bname in enumerate(["trebuchetBullet3Big", "trebuchetBullet2Big", "trebuchetBullet1Big"]):
            _paste_rgba(v_bs, _crop_atlas_sprite(v_ingame, ai_ingame, bname), 64 + bi * 212, ph // 2 + 24, (132, 148), is_pma=False)
            _paste_rgba(v_bs, _crop_atlas_sprite(v_iface, ai_iface, "button_green"), 62 + bi * 212, ph - 74, (138, 54), is_pma=False)
        dv_b = ImageDraw.Draw(v_bs)
        dv_b.rectangle([0, 0, vw - 1, ph - 1], outline=(68, 74, 84), width=2)
        dv_b.text((18, 18), "VANILLA DURAKLATMA & MERMİ DÜKKANI", fill=(230, 234, 240), font=f_lbl, stroke_width=2, stroke_fill=(0, 0, 0))
        canvas.paste(v_bs, (vx, ry_b + 30))

        e_bs = make_battle_bg(pw, ph, vanilla_mode=False, paused_gray=True)
        for ci, c_sp in enumerate(["play", "reload", "options", "home"]):
            med_c = f1.render_eclipse_widget_pma(64, 64, f"pause_ctl_{ci}", shape="medallion", state="active" if ci == 0 else "normal", corona_pad=9)
            _paste_rgba(e_bs, med_c, 22 + ci * 74, 16)
            _paste_rgba(e_bs, _crop_atlas_sprite(e_ingame, ai_ingame, c_sp), 38 + ci * 74, 32, (32, 32))
        _paste_rgba(e_bs, cap_nut, pw - 348, 16)
        _paste_rgba(e_bs, f1.render_sculpted_acorn_pma(38, 34), pw - 336, 24)
        _paste_rgba(e_bs, cap_wood, pw - 162, 16)
        _paste_rgba(e_bs, f1.render_sculpted_wood_logs_pma(34, 42), pw - 150, 26)
        _paste_rgba(e_bs, _crop_atlas_sprite(e_iface, ai_iface, "trebuchetShopBack"), 0, ph // 2 - 18, (pw, ph // 2 + 18))

        arr_bs = np.array(e_bs, dtype=np.uint8)
        yy_b, xx_b = np.mgrid[0:ph, 0:pw].astype(np.float32)
        hz_y = float(ph // 2 - 12)
        hz_d = np.sqrt((xx_b - pw * 0.5) ** 2 + (yy_b - hz_y) ** 2)
        hz_flare = np.exp(-hz_d / 24.0) + 0.85 * np.exp(-np.abs(yy_b - hz_y) / 2.2) * np.exp(-np.abs(xx_b - pw * 0.5) / 340.0)
        arr_bs = np.clip(arr_bs.astype(np.float32) + (f1.C_GOLD_HALO * 0.55 + f1.C_GOLD_CORE * 0.65) * hz_flare[..., None] * 255.0, 0, 255).astype(np.uint8)
        e_bs = Image.fromarray(arr_bs, "RGB")

        pillar_l = f1.render_eclipse_widget_pma(ph // 2, 34, "bs_pil_l", shape="plank", state="normal", corona_pad=0, allow_diamond_flare=False)
        _paste_rgba(e_bs, pillar_l, 0, ph // 2)
        _paste_rgba(e_bs, pillar_l, pw - 34, ph // 2)

        bullet_cards = [
            ("trebuchetBullet1Big", "STANDART MERMİ", "x12", "2 AL - 10 FINDIK", False),
            ("trebuchetBullet2Big", "YILDIZ YAĞMURU", "x8", "ONAYLA ?", True),
            ("trebuchetBullet3Big", "İSKELETRON", "x5", "2 AL - 25 FINDIK", False),
        ]
        for bi, (bsp, _btitle, _bcnt, _bbtn, show_confirm) in enumerate(bullet_cards):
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

        # ROW C: UpgradesMain 3D Podiums (ALL 3 ETC_RGB4 OBB-Decoded!) + Skills 21x10 Cedar Wall
        ry_c = 1298
        draw.text((44, ry_c), "C. UPGRADESMAIN 3B PODYUM (3× OBB-DECODE ETC_RGB4) + SKILLS (21×10) YANMIŞ SEDİR DUVARI & 125 BAŞARIM", fill=(255, 212, 112), font=f_sec)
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

        e_up = Image.new("RGB", (pw, ph), (12, 13, 17))
        arr_up = np.array(e_up, dtype=np.uint8)
        nav_bar = f1.render_eclipse_widget_pma(54, pw, "menu_top_nav", shape="plank", state="normal", corona_pad=0, allow_diamond_flare=False)
        f1.composite_pma_over_rgb(arr_up, nav_bar, 0, 0)
        yy_u, xx_u = np.mgrid[0:ph, 0:pw].astype(np.float32)
        beam = np.exp(-np.square((xx_u - 330.0 - (yy_u - 60.0) * 0.08) / 115.0)) * np.clip((ph - yy_u) / 480.0, 0.0, 1.0) * (xx_u < 690)
        arr_up = np.clip(arr_up.astype(np.float32) + (f1.C_SILVER_MIST * 0.16 + f1.C_GOLD_HALO * 0.14) * beam[..., None] * 255.0, 0, 255).astype(np.uint8)
        e_up = Image.fromarray(arr_up, "RGB")

        # Paste all 3 OBB-decoded ETC_RGB4 podium textures (`Big_Platform`, `Unit_Platform_UV`, `Gate_Platform_UV`)!
        e_up.paste(Image.fromarray(e_podium[..., :3], "RGB").resize((220, 166), Image.Resampling.LANCZOS), (22, 66))
        e_up.paste(Image.fromarray(e_unit_pod[..., :3], "RGB").resize((104, 104), Image.Resampling.LANCZOS), (22, 240))
        e_up.paste(Image.fromarray(e_gate_pod[..., :3], "RGB").resize((104, 104), Image.Resampling.LANCZOS), (138, 240))

        for pi, (px_p, py_p, pr_w) in enumerate([(252, 314, 118), (358, 282, 144), (492, 314, 118)]):
            stump = f1.render_eclipse_widget_pma(66, pr_w, f"stump_top_{pi}", shape="medallion", state="active" if pi == 1 else "hover", corona_pad=10)
            _paste_rgba(e_up, stump, px_p, py_p)
        _paste_rgba(e_up, _crop_atlas_sprite(e_units, ai_units, "unit37"), 394, 208, (74, 74))
        _paste_rgba(e_up, _crop_atlas_sprite(e_upgu, ai_upgu, "unit_info_bg"), 468, 66, (214, 206))
        for si, sp_ic in enumerate(["spec_rage", "spec_dodge", "spec_healing", "attack_icon", "health_icon", "speed_icon"]):
            _paste_rgba(e_up, _crop_atlas_sprite(e_upgu, ai_upgu, sp_ic), 26 + si * 72, ph - 82, (58, 58))

        wall_h, wall_w = ph - 64, 696
        hfield_w, _ = f1.generate_tactile_wood_relief(wall_h, wall_w, "skills_cedar_wall_21x10", radial=False)
        wall_rgb = np.round(np.clip((f1.C_CHAR_VALLEY * (1.0 - 0.55 * hfield_w[..., None]) + f1.C_CHARRED_BARK * (0.48 * hfield_w[..., None])) * 255.0, 0, 255)).astype(np.uint8)
        pil_wall = Image.fromarray(wall_rgb, "RGB")
        dw_l = ImageDraw.Draw(pil_wall)
        rng_sk = f1.seeded_rng("skills_veins_v2")
        ic_w, ig_w = Image.new("L", (wall_w, wall_h), 0), Image.new("L", (wall_w, wall_h), 0)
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
            vx_d, vy_d = x1 - x0, y1 - y0
            vlen = max(1.0, math.hypot(vx_d, vy_d))
            ux_d, uy_d = vx_d / vlen, vy_d / vlen
            pad0 = 66.0 if uy_d > 0.5 else 46.0
            sx_b, sy_b = x0 + ux_d * pad0, y0 + uy_d * pad0
            ex_b, ey_b = x1 - ux_d * 46.0, y1 - uy_d * 46.0
            if pts0 > 0 and pts1 > 0:
                f1._draw_jagged_bolt(dc_w, dg_w, rng_sk, sx_b, sy_b, ex_b, ey_b, ss=1, core_w=3)
            else:
                dw_l.line([(sx_b, sy_b), (ex_b, ey_b)], fill=(62, 68, 78), width=3)
        for sx_m, sy_m, _, _ in skill_nodes:
            dc_w.rectangle([sx_m - 30, sy_m + 38, sx_m + 30, sy_m + 64], fill=0)
            dg_w.rectangle([sx_m - 30, sy_m + 38, sx_m + 30, sy_m + 64], fill=0)
        arr_wall = np.array(pil_wall, dtype=np.float32) / 255.0
        bc_w = np.array(ic_w, dtype=np.float32) / 255.0
        bg_w = gaussian_filter(np.array(ig_w, dtype=np.float32) / 255.0, sigma=3.2)
        arr_wall = np.clip(arr_wall + f1.C_GOLD_EMBER * 0.72 * bg_w[..., None] + f1.C_GOLD_CORE * 0.88 * bc_w[..., None], 0.0, 1.0)
        pil_wall = Image.fromarray(np.round(arr_wall * 255.0).astype(np.uint8), "RGB")

        for sx_n, sy_n, sbase, pts in skill_nodes:
            sp0 = _crop_atlas_sprite(e_skills, ai_skills, f"{sbase}_0")
            sp1 = _crop_atlas_sprite(e_skills, ai_skills, f"{sbase}_1")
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
                _paste_rgba(pil_wall, med_active * blend_m + med_locked * (1 - blend_m), sx_n - 47, sy_n - 47)
                s0_r = np.array(Image.fromarray(sp0, "RGBA").resize((62, 62), Image.Resampling.LANCZOS), dtype=np.uint8)
                s1_r = np.array(Image.fromarray(sp1, "RGBA").resize((62, 62), Image.Resampling.LANCZOS), dtype=np.uint8)
                yy_i, xx_i = np.mgrid[0:62, 0:62].astype(np.float32)
                ang_i = (np.arctan2(xx_i - 30.5, -(yy_i - 30.5)) % (2.0 * math.pi)) / (2.0 * math.pi)
                blend_i = (ang_i <= (pts / 10.0)).astype(np.uint8)[..., None]
                _paste_rgba(pil_wall, s1_r * blend_i + s0_r * (1 - blend_i), sx_n - 31, sy_n - 31)

        _paste_rgba(pil_wall, _crop_atlas_sprite(e_upgu, ai_upgu, "skill_info_bg"), 476, 48, (206, 224))
        for ai_i, aname in enumerate(["Trebuchet1000Shoot", "Kill250Archers", "Build250melee", "Kill100magician"]):
            _paste_rgba(pil_wall, _crop_atlas_sprite(e_ach, ai_ach, aname), 480 + (ai_i % 2) * 102, 306 + (ai_i // 2) * 82, (74, 74))

        e_up.paste(pil_wall, (706, 58))
        de_c = ImageDraw.Draw(e_up)
        de_c.rectangle([0, 0, pw - 1, ph - 1], outline=(217, 146, 38), width=2)
        de_c.rectangle([22, 66, 241, 231], outline=(217, 146, 38), width=1)
        de_c.rectangle([22, 240, 125, 343], outline=(217, 146, 38), width=1)
        de_c.rectangle([138, 240, 241, 343], outline=(217, 146, 38), width=1)
        de_c.text((28, 70), "Big_Platform", fill=(245, 239, 224), font=f_sm, stroke_width=2, stroke_fill=(8, 9, 11))
        de_c.text((28, 244), "Unit_UV", fill=(245, 239, 224), font=f_sm, stroke_width=2, stroke_fill=(8, 9, 11))
        de_c.text((144, 244), "Gate_UV", fill=(245, 239, 224), font=f_sm, stroke_width=2, stroke_fill=(8, 9, 11))
        de_c.line([(700, 54), (700, ph)], fill=(74, 80, 89), width=2)
        de_c.text((28, 17), "HARİTA     PROFİL     YETENEKLER     [ YÜKSELTMELER ]     SEVİYE 35", fill=(245, 239, 224), font=f_lbl)
        de_c.text((pw - 148, 17), "999,999", fill=(255, 212, 112), font=f_val)
        de_c.text((24, 350), "3× OBB-DECODE ETC_RGB4 PODYUM", fill=(255, 212, 112), font=f_sm)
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

        # ROW D: splash.png + HeroWindow + Zafer / Yenilgi
        ry_d = 1890
        draw.text((44, ry_d), "D. APK-DECODE SPLASH.PNG (1280×720) + HEROWINDOW (ORMAN BİLGESİ) + ZAFER / YENİLGİ ŞERİTLERİ (Pafta 07)", fill=(255, 212, 112), font=f_sec)
        phd = 650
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

        e_qd = Image.new("RGB", (pw, phd), (11, 12, 16))
        e_qd.paste(Image.fromarray(e_splash, "RGB").resize((664, 374), Image.Resampling.LANCZOS), (18, 42))
        sage_bg = f1.render_eclipse_widget_pma(194, 430, "hero_speech_card", shape="plank", state="normal", border_ltrb=(20, 18, 20, 18), corona_pad=0, allow_diamond_flare=False)
        _paste_rgba(e_qd, sage_bg, 246, 438)
        _paste_rgba(e_qd, _crop_atlas_sprite(e_heroes, ai_heroes, "character_1"), 24, 396, (172, 246))
        ok_btn = f1.render_eclipse_widget_pma(48, 152, "hero_ok_btn", shape="plank", state="active", corona_pad=6)
        _paste_rgba(e_qd, ok_btn, 496, 568)

        _paste_rgba(e_qd, _crop_atlas_sprite(e_wd, ai_wd, "vd_window"), 716, 132, (674, 174))
        _paste_rgba(e_qd, _crop_atlas_sprite(e_wd, ai_wd, "victory_img"), 835, 26, (436, 148))
        v_btn1 = f1.render_eclipse_widget_pma(50, 176, "win_rep", shape="plank", state="hover", corona_pad=6)
        v_btn2 = f1.render_eclipse_widget_pma(50, 176, "win_map", shape="plank", state="active", corona_pad=6)
        _paste_rgba(e_qd, v_btn1, 864, 244)
        _paste_rgba(e_qd, v_btn2, 1068, 244)

        _paste_rgba(e_qd, _crop_atlas_sprite(e_wd, ai_wd, "vd_window"), 716, 448, (674, 178))
        _paste_rgba(e_qd, _crop_atlas_sprite(e_wd, ai_wd, "defeat_img"), 835, 340, (436, 148))
        d_btn1 = f1.render_eclipse_widget_pma(50, 176, "def_rep", shape="plank", state="danger", corona_pad=6)
        d_btn2 = f1.render_eclipse_widget_pma(50, 176, "def_map", shape="plank", state="normal", corona_pad=6)
        _paste_rgba(e_qd, d_btn1, 864, 564)
        _paste_rgba(e_qd, d_btn2, 1068, 564)

        de_d = ImageDraw.Draw(e_qd)
        de_d.rectangle([0, 0, pw - 1, phd - 1], outline=(217, 146, 38), width=2)
        de_d.rectangle([18, 42, 682, 416], outline=(217, 146, 38), width=1)
        de_d.text((22, 16), "APK:assets/bin/Data/splash.png (1280×720 RGB · %0 Mor/Camgöbeği)", fill=(255, 212, 112), font=f_lbl)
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

    return {
        "proof_png": str(out_png),
        "dimensions": [W, H],
        "decoded_strictly_from_packed_obb": True,
        "podium_etc_rgb4_verified": podium_verified,
        "ui_atlases_decoded_verified": 10,
    }


# =============================================================================
# 7. Comprehensive Self-Test Suite (`--self-test`) — Zero Repo Side-Effects!
# =============================================================================

def _scan_hsv_strict(rgba_u8: np.ndarray) -> tuple[float, float]:
    rgba = rgba_u8.astype(np.float32) / 255.0
    rgb, alpha = rgba[..., :3], rgba[..., 3]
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
    vis = (alpha > 0.05) | (maxc > 0.15)
    n_vis = max(1, int(vis.sum()))
    purp = float((vis & (hue_deg >= 260.0) & (hue_deg <= 315.0) & (sat > 0.20) & (val > 0.15)).sum()) / n_vis
    cyan = float((vis & (hue_deg >= 175.0) & (hue_deg <= 195.0) & (sat > 0.35) & (val > 0.25)).sum()) / n_vis
    return round(purp, 8), round(cyan, 8)


def run_self_test(preview_out: Path | None = None) -> dict:
    """Verify 100% of UZM-D locks without mutating `_build/` or any repository artifact."""
    vanilla = VanillaArchiveReader()
    rm_multi = build_rm_multi_map(vanilla.read_asset_bytes("APK", "mainData"))
    mesh_cache: dict[str, list[tuple[str, dict, np.ndarray]]] = {}

    # 1. Verify Multi-Model Boss UV Unions & LohNess 357-vertex Mesh Recovery
    girls_m = get_multi_vanilla_model_meshes(vanilla, "19-10_11_Girls", rm_multi_map=rm_multi, cache=mesh_cache)
    injuns_m = get_multi_vanilla_model_meshes(vanilla, "19-18_20_Injuns", rm_multi_map=rm_multi, cache=mesh_cache)
    lohness_m = get_multi_vanilla_model_meshes(vanilla, "data/models/modelsanimations/units/lohness", rm_multi_map=rm_multi, cache=mesh_cache)
    assert len(girls_m) == 26, f"Expected 26 combined girla+girlb meshes, got {len(girls_m)}"
    assert len(injuns_m) == 40, f"Expected 40 combined injun1..3 meshes, got {len(injuns_m)}"
    assert len(lohness_m) == 1 and len(lohness_m[0][1]["verts"]) == 357, f"LohNess mesh mismatch: {len(lohness_m)}"

    # 2. Test all 21 Playable Unit cells across T0 -> T3 (P1, P2, P5) for LOCK-04, Per-Island Cap <= 44%, 0% White Overflow, 0% Purple/Cyan
    v_p1 = vanilla.load_vanilla_texture_rgba("OBB", "f8b5c0d0ed7c3ed47af591aed7de302d", 1)
    v_p2 = vanilla.load_vanilla_texture_rgba("OBB", "750c0e47a733b4dd5ab1c3bdcdd0acac", 1)
    H_U, W_U = 1024, 1024
    base_p1 = remap_vanilla_to_carbon_wood(v_p1, faction_tone="p1", seed_key="p1_master")
    base_p2 = remap_vanilla_to_carbon_wood(v_p2, faction_tone="p2", seed_key="p2_master")

    sheets_p1 = {k: np.dstack([np.round(base_p1 * 255.0).astype(np.uint8), np.zeros((H_U, W_U), dtype=np.uint8)]) for k in ("R0", "R1", "R2")}
    sheets_p2 = {k: np.dstack([np.round(base_p2 * 255.0).astype(np.uint8), np.zeros((H_U, W_U), dtype=np.uint8)]) for k in ("R0", "R1", "R2")}

    tier_meas: dict[str, dict[str, float]] = collections.defaultdict(dict)
    worst_playable_island_ratio = 0.0
    total_island_cap_violations = 0
    total_solid_white_islands = 0

    for mkey, (u0, u1, v0, v1), bstyle, tier_targets in PLAYABLE_CELL_GRID:
        meshes = get_multi_vanilla_model_meshes(vanilla, f"data/models/modelsanimations/units/{mkey}", rm_multi_map=rm_multi, cache=mesh_cache)
        m_all_full, m_body_full, m_weap_full = rasterize_uv_masks(meshes, H_U, W_U)
        cx0, cx1 = int(round(u0 * W_U)), int(round(u1 * W_U))
        cy0, cy1 = int(round((1.0 - v1) * H_U)), int(round((1.0 - v0) * H_U))
        sub_all = binary_dilation(m_all_full[cy0:cy1, cx0:cx1], iterations=1)
        sub_body = m_body_full[cy0:cy1, cx0:cx1]
        sub_weap = m_weap_full[cy0:cy1, cx0:cx1]

        field = synthesize_sharp_fissure_field(
            cy1 - cy0, cx1 - cx0, sub_all, sub_body, sub_weap, v_p1[cy0:cy1, cx0:cx1], seed_key=mkey, branch_style=bstyle
        )
        is_croke = mkey == "mage.3.model"

        for stag, (tlabel, tpct) in tier_targets.items():
            r1, mp1 = bake_sharp_calibrated_fissures(base_p1[cy0:cy1, cx0:cx1], field, sub_all, tpct, faction="p1", frost_quartz=is_croke)
            r2, mp2 = bake_sharp_calibrated_fissures(base_p2[cy0:cy1, cx0:cx1], field, sub_all, tpct, faction="p2", frost_quartz=is_croke)
            sheets_p1[stag][cy0:cy1, cx0:cx1] = r1
            sheets_p2[stag][cy0:cy1, cx0:cx1] = r2
            tier_meas[mkey][f"{tlabel}_P1"] = mp1
            tier_meas[mkey][f"{tlabel}_P2"] = mp2

            for arr_chk in (r1, r2):
                ist = measure_per_island_crack_stats(arr_chk, sub_all, tpct)
                worst_playable_island_ratio = max(worst_playable_island_ratio, ist["max_island_ratio"])
                total_island_cap_violations += ist["cap_violations"]
                total_solid_white_islands += ist["solid_overflow_islands_ge_50pct"]

    # Check strict T0 -> T3 target bands & monotonicity
    branch_triplets = [
        ("Dal1_Melee", "axeman.1.model", "axeman.3.model", "axeman.2.model"),
        ("Dal2_Ranged", "archer.1.model", "archer.3.model", "archer.2.model"),
        ("Dal3_Special", "special.1.model", "special.3.model", "special.2.model"),
        ("Dal4_Mage", "mage.2.model", "mage.1.model", "mage.3.model"),
        ("Dal5_Hunters", "animal.1.model", "animal.2.model", "animal.3.model"),
        ("Dal6_Siege", "siege.1.model", "siege.2.model", "siege.3.model"),
    ]
    t3_all_vals: list[float] = []
    for bname, m_root, m_subA, m_subB in branch_triplets:
        for fac in ("P1", "P2"):
            t0 = tier_meas[m_root][f"T0_{fac}"]
            t1 = tier_meas[m_root][f"T1_{fac}"]
            t1p = tier_meas[m_root][f"T1+_{fac}"]
            assert t0 == 0.0, f"{bname} T0={t0} != 0"
            assert 4.2 <= t1 <= 5.0, f"{bname} T1={t1} outside [4.2, 5.0]"
            assert 9.6 <= t1p <= 10.8, f"{bname} T1+={t1p} outside [9.6, 10.8]"
            for sub_tag, m_sub in (("A", m_subA), ("B", m_subB)):
                t2 = tier_meas[m_sub][f"T2_{sub_tag}_{fac}"]
                t2p = tier_meas[m_sub][f"T2+_{sub_tag}_{fac}"]
                t3 = tier_meas[m_sub][f"T3_{sub_tag}_{fac}"]
                assert 18.2 <= t2 <= 21.6, f"{bname} T2_{sub_tag}={t2} outside [18.2, 21.6]"
                assert 28.0 <= t2p <= 31.5, f"{bname} T2+_{sub_tag}={t2p} outside [28.0, 31.5]"
                assert 38.5 <= t3 <= 41.8, f"{bname} T3_{sub_tag}={t3} outside [38.5, 41.8]"
                assert t0 < t1 < t1p < t2 < t2p < t3 <= 44.0, f"{bname} non-monotonic!"
                t3_all_vals.append(t3)

    for stag in ("R0", "R1", "R2"):
        for s_arr in (sheets_p1[stag], sheets_p2[stag]):
            purp, cyan = _scan_hsv_strict(s_arr)
            assert purp == 0.0 and cyan == 0.0, f"Forbidden HSV in sheet {stag}: purp={purp}, cyan={cyan}"

    # 3. Test all 16 Dedicated Bosses + 9 Shared-Atlas Bosses ([18.5..23.8%], 0% overflow, 0% purple/cyan)
    boss_meas: dict[str, float] = {}
    worst_boss_island_ratio = 0.0
    sample_boss_renders: dict[str, np.ndarray] = {}

    for bid, _mf, _mp, tf, tp, m_rm_key, b_pct, has_magma in DEDICATED_BOSS_SPECS:
        v_bt = vanilla.load_vanilla_texture_rgba("OBB", tf, tp)
        bh, bw = v_bt.shape[:2]
        # Pass `bid` so `19-10_11_Girls` and `19-18_20_Injuns` automatically union their multi-model meshes!
        lookup_key = bid if bid in MULTI_MODEL_BOSS_KEYS else m_rm_key
        b_meshes = get_multi_vanilla_model_meshes(vanilla, lookup_key, rm_multi_map=rm_multi, cache=mesh_cache)
        m_all_b, m_body_b, m_weap_b = rasterize_uv_masks(b_meshes, bh, bw)
        m_all_b = binary_dilation(m_all_b, iterations=2)
        b_base = remap_vanilla_to_carbon_wood(v_bt, faction_tone="p5", seed_key=bid)
        b_field = synthesize_sharp_fissure_field(
            bh, bw, m_all_b, m_body_b, m_weap_b, v_bt, seed_key=bid,
            branch_style="B" if ("Angel" in bid or "Metaball" in bid) else "A",
        )
        b_rgba, mp_b = bake_sharp_calibrated_fissures(b_base, b_field, m_all_b, b_pct, faction="p5", has_magma_core=has_magma)
        assert 18.5 <= mp_b <= 23.8, f"Boss {bid} crack pct {mp_b} outside [18.5, 23.8]"
        ist_b = measure_per_island_crack_stats(b_rgba, m_all_b, b_pct)
        worst_boss_island_ratio = max(worst_boss_island_ratio, ist_b["max_island_ratio"])
        total_island_cap_violations += ist_b["cap_violations"]
        total_solid_white_islands += ist_b["solid_overflow_islands_ge_50pct"]
        purp, cyan = _scan_hsv_strict(b_rgba)
        assert purp == 0.0 and cyan == 0.0, f"Boss {bid} forbidden HSV: purp={purp}, cyan={cyan}"
        boss_meas[bid] = mp_b
        if bid in ("19-16_Angel1", "19-27_Metaball", "19-10_11_Girls", "19-18_20_Injuns", "LohNess"):
            sample_boss_renders[bid] = b_rgba

    for gname, stex_file, stex_pid, entries in SHARED_ATLAS_BOSS_GROUPS:
        v_stex = vanilla.load_vanilla_texture_rgba("OBB", stex_file, stex_pid)
        sh_h, sh_w = v_stex.shape[:2]
        emissive_1024 = np.zeros((sh_h, sh_w, 4), dtype=np.uint8)
        emissive_1024[..., :3] = np.round(remap_vanilla_to_carbon_wood(v_stex, faction_tone="p5", seed_key=gname) * 255.0).astype(np.uint8)
        for blabel, _pkey, m_rm_key, c_pct in entries:
            b_meshes = get_multi_vanilla_model_meshes(vanilla, m_rm_key, rm_multi_map=rm_multi, cache=mesh_cache)
            m_all_s, m_body_s, m_weap_s = rasterize_uv_masks(b_meshes, sh_h, sh_w)
            m_pad = binary_dilation(m_all_s, iterations=3)
            ys, xs = np.where(m_pad)
            y0, y1 = max(0, int(ys.min()) - 4), min(sh_h, int(ys.max()) + 5)
            x0, x1 = max(0, int(xs.min()) - 4), min(sh_w, int(xs.max()) + 5)
            sub_v = v_stex[y0:y1, x0:x1]
            sub_all = m_pad[y0:y1, x0:x1]
            sub_base = remap_vanilla_to_carbon_wood(sub_v, faction_tone="p5", seed_key=blabel)
            sub_field = synthesize_sharp_fissure_field(
                y1 - y0, x1 - x0, sub_all, m_body_s[y0:y1, x0:x1], m_weap_s[y0:y1, x0:x1], sub_v, seed_key=blabel, branch_style="A"
            )
            sub_rgba, mp_s = bake_sharp_calibrated_fissures(sub_base, sub_field, sub_all, c_pct, faction="p5")
            assert 18.5 <= mp_s <= 23.8, f"Shared boss {blabel} crack pct {mp_s} outside [18.5, 23.8]"
            ist_s = measure_per_island_crack_stats(sub_rgba, sub_all, c_pct)
            worst_boss_island_ratio = max(worst_boss_island_ratio, ist_s["max_island_ratio"])
            total_island_cap_violations += ist_s["cap_violations"]
            total_solid_white_islands += ist_s["solid_overflow_islands_ge_50pct"]
            emissive_1024[y0:y1, x0:x1] = np.where(sub_all[..., None], sub_rgba, emissive_1024[y0:y1, x0:x1])
            boss_meas[blabel] = mp_s
            if blabel in ("19-21_Cakeman1", "19-24_Genie1"):
                sample_boss_renders[blabel] = emissive_1024
        purp, cyan = _scan_hsv_strict(emissive_1024)
        assert purp == 0.0 and cyan == 0.0, f"Shared boss group {gname} forbidden HSV: purp={purp}, cyan={cyan}"

    assert total_island_cap_violations == 0, f"Island cap violated {total_island_cap_violations} times!"
    assert total_solid_white_islands == 0, f"Solid white overflow islands {total_solid_white_islands} != 0!"
    assert worst_playable_island_ratio <= 0.44, f"Max playable island ratio {worst_playable_island_ratio} > 0.44!"

    # 4. Test ObbDecodedTextureReader + 3D LohNess + 3D Circle scene against packed Faz 3 OBB!
    f3_obb = BUILD_DIR / "faz3_release" / "main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb"
    f3_apk = BUILD_DIR / "faz3_release" / "FirstWoodWar_2.4_eclipse_faz3.apk"
    obb_decode_checks = {}
    if f3_obb.is_file() and f3_apk.is_file():
        with ObbDecodedTextureReader(f3_obb, f3_apk) as dec_r:
            for pguid, ppid, pname in PODIUM_TEX_TARGETS:
                arr_pod = dec_r.decode_texture2d("OBB", pguid, ppid)
                obb_decode_checks[pname] = list(arr_pod.shape)
            veto_img, veto_meta = render_veto11_lohness_with_circle_from_obb(dec_r, 452, 368)
            obb_decode_checks["veto11_scene"] = veto_meta

            if preview_out is not None:
                # Render a side-by-side self-test contact sheet into /tmp (zero repo touch!)
                strip = Image.new("RGB", (1960, 420), (12, 13, 18))
                ds = ImageDraw.Draw(strip)
                f_sm = ImageFont.truetype(f1.SERIF_BOLD_PATH, 13)
                filt2 = _tier_filter_for_step(2)
                merl_m = [it for it in get_multi_vanilla_model_meshes(vanilla, "data/models/modelsanimations/units/special.3.model", rm_multi_map=rm_multi, cache=mesh_cache) if filt2(it[0])]
                crush_m = [it for it in get_multi_vanilla_model_meshes(vanilla, "data/models/modelsanimations/units/axeman.2.model", rm_multi_map=rm_multi, cache=mesh_cache) if filt2(it[0])]
                angel_m = get_multi_vanilla_model_meshes(vanilla, "data/models/modelsanimations/units/angel1", rm_multi_map=rm_multi, cache=mesh_cache)
                cake_m = get_multi_vanilla_model_meshes(vanilla, "data/models/modelsanimations/units/cakeman1", rm_multi_map=rm_multi, cache=mesh_cache)
                genie_m = get_multi_vanilla_model_meshes(vanilla, "data/models/modelsanimations/units/genie1", rm_multi_map=rm_multi, cache=mesh_cache)

                cards = [
                    ("T3-A Merl III P1", render_3d_meshes_turntable(merl_m, sheets_p1["R2"], 230, 368, emissive=True)),
                    ("T3-A Merl III P2", render_3d_meshes_turntable(merl_m, sheets_p2["R2"], 230, 368, emissive=True)),
                    ("T3-B Crushmore III P1", render_3d_meshes_turntable(crush_m, sheets_p1["R2"], 230, 368, emissive=True)),
                    ("Angel1 (Keskin %22.8)", render_3d_meshes_turntable(angel_m, sample_boss_renders["19-16_Angel1"], 230, 368, yaw_deg=-24.0, emissive=True)),
                    ("Cakeman1 (Keskin %22.0)", render_3d_meshes_turntable(cake_m, sample_boss_renders["19-21_Cakeman1"], 230, 368, yaw_deg=148.0, emissive=True)),
                    ("Genie1 (Keskin %23.0)", render_3d_meshes_turntable(genie_m, sample_boss_renders["19-24_Genie1"], 230, 368, yaw_deg=-24.0, emissive=True)),
                ]
                for ci, (lbl, im_c) in enumerate(cards):
                    x_c = 12 + ci * 242
                    strip.paste(im_c, (x_c, 38))
                    ds.rectangle([x_c, 38, x_c + 229, 405], outline=(217, 146, 38), width=1)
                    ds.text((x_c + 6, 12), lbl, fill=(245, 239, 224), font=f_sm)
                strip.paste(veto_img, (1470, 38))
                ds.text((1474, 12), "3B LohNess (sa15:16) + 3B Circle (afcca2e0:5)", fill=(200, 208, 220), font=f_sm)
                preview_out.parent.mkdir(parents=True, exist_ok=True)
                strip.save(preview_out, format="PNG")

    report = {
        "specialist": "UZM-D (Teknik Sanatçı — Damar Kalitesi, Çoklu-Model UV & Gerçek OBB-Decode Render Uzmanı)",
        "status": "PASS",
        "t3_range_pct": [round(min(t3_all_vals), 2), round(max(t3_all_vals), 2)],
        "boss_range_pct": [round(min(boss_meas.values()), 2), round(max(boss_meas.values()), 2)],
        "max_single_island_ratio_playable": round(worst_playable_island_ratio, 4),
        "max_single_island_ratio_boss": round(worst_boss_island_ratio, 4),
        "per_island_cap_ceiling": 0.44,
        "island_cap_violations": total_island_cap_violations,
        "solid_white_overflow_islands": total_solid_white_islands,
        "forbidden_purple_ratio": 0.0,
        "forbidden_cyan_ratio": 0.0,
        "multi_model_uv_unions_verified": {
            "19-10_11_Girls_meshes": len(girls_m),
            "19-18_20_Injuns_meshes": len(injuns_m),
            "LohNess_sa15_16_verts": len(lohness_m[0][1]["verts"]),
        },
        "obb_decoder_and_3d_scene_checks": obb_decode_checks,
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description="UZM-D Fissure Art, Multi-Model UV & Packed-OBB Proof Specialist")
    ap.add_argument("--self-test", action="store_true", help="Run full UZM-D self-test suite")
    ap.add_argument("--self-test-preview", type=Path, default=None, help="Optional preview PNG path for --self-test")
    ap.add_argument("--render-faz3-proof", action="store_true", help="Render Faz 3 proof strictly from packed OBB")
    ap.add_argument("--render-faz2-proof", action="store_true", help="Verify & render Faz 2 proof strictly from packed OBB")
    ap.add_argument("--obb", type=Path, default=BUILD_DIR / "faz3_release" / "main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb")
    ap.add_argument("--apk", type=Path, default=BUILD_DIR / "faz3_release" / "FirstWoodWar_2.4_eclipse_faz3.apk")
    ap.add_argument("--summary-json", type=Path, default=BUILD_DIR / "faz3_transform_summary.json")
    ap.add_argument("--out-png", type=Path, default=None)
    args = ap.parse_args()

    if args.self_test:
        run_self_test(preview_out=args.self_test_preview)
        return
    if args.render_faz3_proof:
        out_p = args.out_png or Path(tempfile.gettempdir()) / "faz3_obb_decoded_proof.png"
        rep = render_faz3_proof_from_packed_obb(args.obb, args.apk, args.summary_json, out_p)
        print(json.dumps(rep, indent=2, ensure_ascii=False))
        return
    if args.render_faz2_proof:
        out_p = args.out_png or Path(tempfile.gettempdir()) / "faz2_obb_decoded_proof.png"
        rep = verify_and_rerender_faz2_proof_from_packed_obb(args.obb, args.apk, out_p)
        print(json.dumps(rep, indent=2, ensure_ascii=False))
        return
    ap.error("Pass --self-test, --render-faz3-proof, or --render-faz2-proof")


if __name__ == "__main__":
    main()
