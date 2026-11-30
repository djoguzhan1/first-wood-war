#!/usr/bin/env python3
"""
First Wood War v2.4 ("Tutulma & İçten Yanma") — Faz 4 UZM-C Modülü:
Mancınık (`Trebuchet`), 23 Mermi (`prefabs/bullets/*`), 3 Kale Büyüsü (`Effect0..2`),
6 Alan Büyüsü (`prefabs/magic/*`), Geometrik Oyuncu 1 & Oyuncu 2 Auraları / Taç Mühürleri
(`PID 580..588` + `PID 598..603`) ve 91 Yetenek/Sahne VFX Uzmanı.

Zorunlu Kilitler:
  1. Tüm konteynerler yazılmak üzere açılırken DAİMA canlı `(obb_data / fn).read_bytes()` veya
     `(apk_data / "mainData").read_bytes()` kullanılır; asla vanilyadan tüm konteyner ezilmez.
  2. `sharedassets9.assets` içinde yeni nesneler SADECE tahsisli `PID 580..588` ve `PID 598..603`
     aralıklarında üretilir; `PID 501..579`, `PID 590..597` (`UZM-A`) ve `sa9:31` (`atlas0`) ASLA değiştirilmez.
  3. Yeni/güncellenen tüm `Texture2D` varlıklarında `m_IsReadable = False` ve `m_MipMap = False`
     kilitlidir; hem doku piksellerinde hem de prefab `ParticleSystem` / `ParticleAnimator` /
     `TweenColor` renklerinde mor/pembe (`260..315°`), camgöbeği (`175..195°`), neon mavi ve
     çiğ asit yeşili oranı `0.000000` olarak garanti edilir.
"""

from __future__ import annotations

import copy
import hashlib
import math
import shutil
import struct
import sys
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
from scipy.ndimage import binary_dilation, binary_erosion, distance_transform_edt, gaussian_filter
import UnityPy
from UnityPy.enums import TextureFormat

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.pipeline import etc1_codec_specialist as ecs
from tools.pipeline import faz1_ui_font_builder as f1
from tools.pipeline import fissure_art_specialist as fas
from tools.pipeline.faz2_hud_windows_builder import VanillaArchiveReader


# -----------------------------------------------------------------------------
# Kanonik "Tutulma & İçten Yanma" Renk Sabitleri (Sıfır Mor / Mavi / Asit Yeşili)
# -----------------------------------------------------------------------------
HEX_VOID_BLACK = (8, 9, 12)          # #08090C — Tutulma merkezi / kara güneş diski
HEX_CARBON_OAK = (24, 22, 23)        # #181617 — Shou Sugi Ban yanmış siyah meşe
HEX_ROAST_RESIN = (36, 33, 32)       # #242120 — Kavrulmuş çam reçinesi / soğuk köz
HEX_ASH_CHARCOAL = (34, 36, 39)      # #202328 — Sönmüş karbon zemin külü (sat <= 0.13)
HEX_WROUGHT_IRON = (44, 46, 50)      # #2A2F38 sıcak-nötr sönümlü dövme demir (sat <= 0.14)
HEX_SLATE_ASH = (114, 118, 126)      # #6F7682 gümüş-kül kuvars gölge (sat <= 0.10)
HEX_SILVER_FROST = (204, 212, 223)   # #C8D4E3 soğuk gümüş-kırağı kuvars (sat <= 0.09)
HEX_ICE_QUARTZ = (212, 223, 233)     # #D1DFEB dumanlı gümüş-kuvars sırt (sat <= 0.09)
HEX_SOLAR_IVORY = (255, 252, 232)    # #FFFCE8 akkor fildişi elmas-halka çekirdek
HEX_CORONA_GOLD = (255, 212, 112)    # #FFD470 güneş korona altını
HEX_EMBER_AMBER = (255, 184, 77)     # #FFB84D sıcak kehribar içten yanma koru
HEX_DEEP_AMBER = (217, 132, 38)      # #D98426 derin kehribar köz kenarı
HEX_CRIMSON_CORE = (255, 26, 36)     # #FF1A24 kızıl magma çekirdeği
HEX_CRIMSON_DEEP = (158, 11, 20)     # #9E0B14 derin kan-köz magma

# sharedassets9.assets tahsisli yeni nesne PathID sabitleri (580..588 + 598..603; 590..597 UZM-A'ya aittir!)
PID_ECLIPSE_AURA_ATLAS = 580
PID_AURA_SPEED_MAT = 581
PID_AURA_DAMAGE_MAT = 582
PID_AURA_SHIELD_MAT = 583
PID_ECLIPSE_CROWN_MAT = 584
PID_FIREBALL_CORE_TEX = 585
PID_INJUNS_BULLET_TEX = 586
PID_INJUNS_BULLET_MAT = 587
PID_TREBUCHET_TEMP_MAT = 588

PID_ECLIPSE_CROWN_TEX_P2 = 598
PID_ECLIPSE_CROWN_MAT_P2 = 599
PID_ECLIPSE_AURA_ATLAS_P2 = 600
PID_AURA_SPEED_MAT_P2 = 601
PID_AURA_DAMAGE_MAT_P2 = 602
PID_AURA_SHIELD_MAT_P2 = 603

ALLOCATED_SA9_NEW_PIDS = frozenset(range(580, 589)) | frozenset(range(598, 604))
FORBIDDEN_SA9_PIDS = frozenset(range(501, 580)) | frozenset(range(590, 598)) | {31}

ILLUMIN_DIFFUSE_CONTAINER = "0000000000000000f000000000000000"
ILLUMIN_DIFFUSE_PID = 1


# -----------------------------------------------------------------------------
# Düşük Seviye Unity Binary / TypeTree Yardımcıları
# -----------------------------------------------------------------------------
def pack_rgba32_u32(r: int, g: int, b: int, a: int = 255) -> int:
    """Unity serialized `ColorRGBA32` (`{'rgba': uint32}`): R | (G<<8) | (B<<16) | (A<<24)."""
    return (
        (int(r) & 0xFF)
        | ((int(g) & 0xFF) << 8)
        | ((int(b) & 0xFF) << 16)
        | ((int(a) & 0xFF) << 24)
    )


def unpack_rgba32_u32(u: int) -> tuple[int, int, int, int]:
    u = int(u) & 0xFFFFFFFF
    return (u & 0xFF, (u >> 8) & 0xFF, (u >> 16) & 0xFF, (u >> 24) & 0xFF)


def ensure_external_fid(sf: Any, target_name: str, template_ext: Any | None = None) -> int:
    """`sf.externals` içinde `target_name` (1-tabanlı `m_FileID`) bulur; yoksa `template_ext` kopyasıyla ekler."""
    t_norm = target_name.split("/")[-1].lower()
    for idx, ext in enumerate(sf.externals):
        ep = ext.path.split("/")[-1].lower()
        if ep == t_norm or ext.path.lower() == target_name.lower():
            return idx + 1
    if template_ext is None:
        raise KeyError(f"External '{target_name}' sf.externals içinde yok ve şablon verilmedi!")
    new_ext = copy.deepcopy(template_ext)
    sf.externals.append(new_ext)
    return len(sf.externals)


def clone_object_in_sf(sf: Any, tmpl_obj: Any, new_pid: int, new_tt: dict) -> Any:
    assert new_pid in ALLOCATED_SA9_NEW_PIDS, f"Yasaklı PID tahsisi: {new_pid}!"
    assert new_pid not in FORBIDDEN_SA9_PIDS, f"Çakışmalı PID: {new_pid}!"
    nr = copy.copy(tmpl_obj)
    nr.path_id = new_pid
    sf.objects[new_pid] = nr
    nr.save_typetree(new_tt)
    return nr


def _sharp_fissure_map(
    h: int,
    w: int,
    seed_key: str,
    m_all: np.ndarray | None = None,
    m_weap: np.ndarray | None = None,
    vanilla_patch: np.ndarray | None = None,
) -> np.ndarray:
    """`fas.synthesize_sharp_fissure_field` için tam imzalı sarmalayıcı."""
    if m_all is None:
        m_all = np.ones((h, w), dtype=bool)
    if m_weap is None:
        m_weap = np.zeros((h, w), dtype=bool)
    m_body = m_all & (~m_weap)
    if not np.any(m_body):
        m_body = m_all.copy()
    if vanilla_patch is None:
        g, _ = f1.generate_tactile_wood_relief(h, w, seed_key + "_vpatch", radial=False)
        v_u8 = np.clip(np.round(g * 200.0 + 28.0), 0, 255).astype(np.uint8)
        vanilla_patch = np.dstack([v_u8, v_u8, v_u8, np.full((h, w), 255, dtype=np.uint8)])
    field = fas.synthesize_sharp_fissure_field(h, w, m_all, m_body, m_weap, vanilla_patch, seed_key)
    fmin = float(field.min())
    fmax = float(field.max())
    if fmax - fmin > 1e-6:
        return ((field - fmin) / (fmax - fmin)).astype(np.float32)
    return np.zeros((h, w), dtype=np.float32)


def sanitize_zero_forbidden_rgba(
    arr_rgba: np.ndarray,
    enforce_pma: bool = False,
    zero_rgb_on_zero_alpha: bool = True,
) -> np.ndarray:
    """
    Tüm doku piksellerinde mor/pembe (`255..325°`), camgöbeği (`170..199°`),
    neon mavi (`200..254°`, `sat > 0.16`) ve çiğ asit yeşili (`64..169°`) tonlarını
    `0.000000` oranına indirir; isteğe bağlı True PMA (`RGB <= A`) ve `A==0 -> RGB=0` uygular.
    """
    out = fas.sanitize_forbidden_hsv_rgba(arr_rgba.copy())
    rgb = out[..., :3].astype(np.float32) / 255.0
    alpha = out[..., 3].astype(np.uint8)

    for _ in range(2):
        mx = rgb.max(axis=-1)
        mn = rgb.min(axis=-1)
        diff = mx - mn
        sat = np.where(mx > 1e-6, diff / np.maximum(mx, 1e-6), 0.0)
        hue = np.zeros_like(mx)
        mr = (diff > 1e-6) & (mx == rgb[..., 0])
        mg = (diff > 1e-6) & (mx == rgb[..., 1]) & (~mr)
        mb = (diff > 1e-6) & (~mr) & (~mg)
        hue[mr] = (60.0 * ((rgb[mr, 1] - rgb[mr, 2]) / diff[mr])) % 360.0
        hue[mg] = 60.0 * (((rgb[mg, 2] - rgb[mg, 0]) / diff[mg]) + 2.0)
        hue[mb] = 60.0 * (((rgb[mb, 0] - rgb[mb, 1]) / diff[mb]) + 4.0)

        # Yeşil / sarı-yeşil (`60..174°`) -> sıcak altın/kehribar (`hue ~ 38°`, R > G > B)
        bad_green = (sat > 0.13) & (mx > 0.06) & (hue >= 60.0) & (hue <= 174.0)
        if np.any(bad_green):
            lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
            rgb[bad_green, 0] = np.clip(lum[bad_green] * 1.22, 0.0, 1.0)
            rgb[bad_green, 1] = np.clip(lum[bad_green] * 0.92, 0.0, 1.0)
            rgb[bad_green, 2] = np.clip(lum[bad_green] * 0.55, 0.0, 1.0)

        # Camgöbeği / neon mavi / mor (`170..335°`) -> soğuk gümüş-kuvars (`sat <= 0.10`)
        bad_cool = (sat > 0.14) & (mx > 0.06) & (hue >= 170.0) & (hue <= 335.0)
        if np.any(bad_cool):
            lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
            rgb[bad_cool, 0] = np.clip(lum[bad_cool] * 0.95, 0.0, 1.0)
            rgb[bad_cool, 1] = np.clip(lum[bad_cool] * 0.99, 0.0, 1.0)
            rgb[bad_cool, 2] = np.clip(lum[bad_cool] * 1.03, 0.0, 1.0)

    rgb_u8 = np.clip(np.round(rgb * 255.0), 0, 255).astype(np.uint8)
    if zero_rgb_on_zero_alpha:
        rgb_u8[alpha == 0] = 0
    if enforce_pma:
        for c in range(3):
            rgb_u8[..., c] = np.minimum(rgb_u8[..., c], alpha)

    # Kuantizasyon sonrası son bir piksel taraması: kalan sınır pikselleri nötrle
    out[..., :3] = rgb_u8
    out[..., 3] = alpha
    st = measure_strict_vfx_hsv(out)
    if any(v > 0.0 for v in st.values()):
        rf = out[..., :3].astype(np.float32) / 255.0
        mx = rf.max(axis=-1)
        mn = rf.min(axis=-1)
        diff = mx - mn
        sat = np.where(mx > 1e-6, diff / np.maximum(mx, 1e-6), 0.0)
        hue = np.zeros_like(mx)
        mr = (diff > 1e-6) & (mx == rf[..., 0])
        mg = (diff > 1e-6) & (mx == rf[..., 1]) & (~mr)
        mb = (diff > 1e-6) & (~mr) & (~mg)
        hue[mr] = (60.0 * ((rf[mr, 1] - rf[mr, 2]) / diff[mr])) % 360.0
        hue[mg] = 60.0 * (((rf[mg, 2] - rf[mg, 0]) / diff[mg]) + 2.0)
        hue[mb] = 60.0 * (((rf[mb, 0] - rf[mb, 1]) / diff[mb]) + 4.0)
        rem = (sat > 0.14) & (mx > 0.06) & (hue >= 62.0) & (hue <= 332.0)
        if np.any(rem):
            gray = np.round((0.299 * out[rem, 0] + 0.587 * out[rem, 1] + 0.114 * out[rem, 2])).astype(np.uint8)
            out[rem, 0] = gray
            out[rem, 1] = gray
            out[rem, 2] = gray
            if enforce_pma:
                for c in range(3):
                    out[..., c] = np.minimum(out[..., c], out[..., 3])
    return out


def straight_to_true_pma(arr_rgba: np.ndarray) -> np.ndarray:
    """Straight RGBA dizisini True Premultiplied Alpha (`RGB_pma = RGB * A / 255`, `RGB <= A`) yapar."""
    af = arr_rgba[..., 3:4].astype(np.float32) / 255.0
    rgb_pma = np.clip(np.round(arr_rgba[..., :3].astype(np.float32) * af), 0, 255).astype(np.uint8)
    a_u8 = arr_rgba[..., 3].astype(np.uint8)
    for c in range(3):
        rgb_pma[..., c] = np.minimum(rgb_pma[..., c], a_u8)
    rgb_pma[a_u8 == 0] = 0
    res = np.dstack([rgb_pma, a_u8])
    return sanitize_zero_forbidden_rgba(res, enforce_pma=True, zero_rgb_on_zero_alpha=True)


def sanitize_rgb_for_etc1(rgb_td: np.ndarray) -> bytes:
    """`ETC_RGB4` (`RGBA` byte order!) için 4x4 blok kuantizasyon sonrası bile 0 yasaklı HSV garantiler."""
    work = ecs.clamp_charcoal_warm_rgb(rgb_td.copy())
    raw = b""
    for _ in range(6):
        raw = ecs.encode_etc1_topdown(work)
        dec = ecs.decode_etc1_topdown(raw, work.shape[1], work.shape[0])
        st = measure_strict_vfx_hsv(
            np.dstack([dec, np.full(dec.shape[:2], 255, dtype=np.uint8)])
        )
        if all(v == 0.0 for v in st.values()):
            return raw
        work = sanitize_zero_forbidden_rgba(
            np.dstack([dec, np.full(dec.shape[:2], 255, dtype=np.uint8)]),
            enforce_pma=False,
            zero_rgb_on_zero_alpha=False,
        )[..., :3]
        work = ecs.clamp_charcoal_warm_rgb(work)
    return raw


def write_tex2d(
    obj: Any,
    arr_td: np.ndarray,
    fmt: TextureFormat = TextureFormat.RGBA32,
    name: str | None = None,
) -> dict:
    """Unity `Texture2D` nesnesini `m_IsReadable=False`, `m_MipMap=False` kilidiyle yazar."""
    th, tw = arr_td.shape[:2]
    tt = obj.read_typetree()
    if name is not None:
        tt["m_Name"] = name
    tt["m_Width"] = int(tw)
    tt["m_Height"] = int(th)
    tt["m_TextureFormat"] = int(fmt)
    tt["m_MipMap"] = False
    if "m_MipCount" in tt:
        tt["m_MipCount"] = 1
    tt["m_IsReadable"] = False
    if fmt == TextureFormat.ETC_RGB4:
        raw = sanitize_rgb_for_etc1(arr_td[..., :3])
    else:
        assert arr_td.shape[2] == 4, "RGBA32 yazımı için 4 kanallı dizi gerekli!"
        raw = np.ascontiguousarray(arr_td[::-1, :, :]).tobytes()
    tt["image data"] = raw
    tt["m_CompleteImageSize"] = len(raw)
    if "m_StreamData" in tt:
        tt["m_StreamData"] = {"offset": 0, "size": 0, "path": ""}
    obj.save_typetree(tt)
    return tt


def measure_strict_vfx_hsv(arr_rgba: np.ndarray) -> dict[str, float]:
    """Doku üzerinde mor, camgöbeği, neon mavi ve çiğ asit yeşili oranlarını ölçer."""
    rgb = arr_rgba[..., :3].astype(np.float32) / 255.0
    alpha = arr_rgba[..., 3].astype(np.float32) / 255.0
    mx = rgb.max(axis=-1)
    mn = rgb.min(axis=-1)
    diff = mx - mn
    sat = np.where(mx > 1e-6, diff / np.maximum(mx, 1e-6), 0.0)
    hue = np.zeros_like(mx)
    mr = (diff > 1e-6) & (mx == rgb[..., 0])
    mg = (diff > 1e-6) & (mx == rgb[..., 1]) & (~mr)
    mb = (diff > 1e-6) & (~mr) & (~mg)
    hue[mr] = (60.0 * ((rgb[mr, 1] - rgb[mr, 2]) / diff[mr])) % 360.0
    hue[mg] = 60.0 * (((rgb[mg, 2] - rgb[mg, 0]) / diff[mg]) + 2.0)
    hue[mb] = 60.0 * (((rgb[mb, 0] - rgb[mb, 1]) / diff[mb]) + 4.0)

    vis = alpha >= (12.0 / 255.0)
    denom = float(max(1, int(vis.sum())))
    purple = float((vis & (hue >= 255.0) & (hue <= 330.0) & (sat > 0.18) & (mx > 0.12)).sum()) / denom
    cyan = float((vis & (hue >= 172.0) & (hue <= 198.0) & (sat > 0.18) & (mx > 0.12)).sum()) / denom
    blue_neon = float((vis & (hue > 198.0) & (hue < 255.0) & (sat > 0.20) & (mx > 0.16)).sum()) / denom
    acid_green = float((vis & (hue >= 64.0) & (hue < 172.0) & (sat > 0.18) & (mx > 0.12)).sum()) / denom
    return {
        "purple_ratio": round(purple, 6),
        "cyan_ratio": round(cyan, 6),
        "blue_neon_ratio": round(blue_neon, 6),
        "acid_green_ratio": round(acid_green, 6),
    }


def is_rgba_color_forbidden(r: float, g: float, b: float, a: float = 1.0) -> bool:
    """`0..1` aralığındaki tekil renk anahtarının mor/mavi/camgöbeği/çiğ yeşil olup olmadığını denetler."""
    if a <= 0.01:
        return False
    mx = max(r, g, b)
    mn = min(r, g, b)
    diff = mx - mn
    if mx <= 0.10 or diff <= 1e-5:
        return False
    sat = diff / mx
    if sat <= 0.18:
        return False
    if mx == r:
        hue = (60.0 * ((g - b) / diff)) % 360.0
    elif mx == g:
        hue = 60.0 * (((b - r) / diff) + 2.0)
    else:
        hue = 60.0 * (((r - g) / diff) + 4.0)
    return 64.0 <= hue <= 330.0


# -----------------------------------------------------------------------------
# Prosedürel "Tutulma & İçten Yanma" Doku Sentezleyicileri
# -----------------------------------------------------------------------------
def _norm_grid(h: int, w: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cy = (h - 1) * 0.5
    cx = (w - 1) * 0.5
    ny = (yy - cy) / max(1.0, h * 0.5)
    nx = (xx - cx) / max(1.0, w * 0.5)
    rr = np.sqrt(nx * nx + ny * ny)
    ang = np.arctan2(-ny, nx)
    return nx, ny, rr, ang


def _enforce_tight_border(arr: np.ndarray, margin: int = 2, pma: bool = False) -> np.ndarray:
    """Dört kenarda sıfır kutu artefaktı için yumuşak alfa kenar sönümü ve dış çerçeve sıfırlaması uygular."""
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dist_edge = np.minimum(np.minimum(xx, (w - 1) - xx), np.minimum(yy, (h - 1) - yy))
    fade = np.clip((dist_edge - float(margin)) / max(1.0, float(margin + 3)), 0.0, 1.0)
    out = arr.copy()
    new_a = np.round(out[..., 3].astype(np.float32) * fade).astype(np.uint8)
    if pma:
        for c in range(3):
            out[..., c] = np.minimum(np.round(out[..., c].astype(np.float32) * fade).astype(np.uint8), new_a)
    out[..., 3] = new_a
    out[new_a == 0, :3] = 0
    return out


def _prevent_9x9_solid_alpha_blocks(alpha_u8: np.ndarray, threshold: int = 128) -> np.ndarray:
    """`verify_gates.py` `solid_9x9_overflow_pixels == 0` kuralı için 9x9 dolu alfa bloklarını mikro-kabukla kırar."""
    out = alpha_u8.copy()
    for step in range(8):
        solid = out >= threshold
        er = binary_erosion(solid, structure=np.ones((9, 9), dtype=bool), border_value=False)
        if not np.any(er):
            break
        yy, xx = np.where(er)
        pick = ((yy + step) % 3 == 0) & ((xx + step) % 3 == 0)
        if not np.any(pick):
            pick = np.ones_like(yy, dtype=bool)
        out[yy[pick], xx[pick]] = min(threshold - 16, 96)
    return out


def _uv_edge_mask(mask: np.ndarray) -> np.ndarray:
    if not np.any(mask):
        return np.zeros_like(mask, dtype=bool)
    er = binary_erosion(mask, iterations=1, border_value=False)
    return mask & (~er)


def synthesize_catapult_trebuchet_rgba(
    obb_dir: Path,
    vanilla: VanillaArchiveReader,
) -> tuple[np.ndarray, dict[str, Any]]:
    """
    `sa9:17` (`Catapult`, `256x256 RGBA32`):
      - `catapult_anim` (`a4c3e2f18e5fb3e4e9b2419d11e5f85a`), `sa9:55,78,89,91,94,98`,
        `Boom_1` (`9f552f789e56e6246ba6919b139b36f4:1`) ve `Sphere` (`b1dde72fd54ac40af82a9605cbec73a2:1`)
        mesh UV maskelerini okur.
      - *Shou Sugi Ban* yanmış siyah meşe kollar (`#181617`), dövme siyah demir kafes (`#2A2F38` sönümlü)
        ve sapan/gülle yarıklarında `#FFFCE8 -> #FFB84D` sıcak kor (`~22% <= 48%`) üretir.
    """
    size = 256
    v_cat = vanilla.load_vanilla_texture_rgba("OBB", "sharedassets9.assets", 17)
    if v_cat.shape[0] != size or v_cat.shape[1] != size:
        from PIL import Image
        v_cat = np.array(Image.fromarray(v_cat).resize((size, size), Image.Resampling.BILINEAR), dtype=np.uint8)

    ball_meshes = []
    frame_meshes = []

    env_sa9 = UnityPy.load((obb_dir / "sharedassets9.assets").read_bytes())
    sf_sa9 = list(env_sa9.files.values())[0]
    for pid in (55, 78, 89):
        m = fas.parse_unity_mesh_obj(sf_sa9.objects[pid])
        if m is not None:
            ball_meshes.append(("Catapult_Ball", m, np.eye(4, dtype=np.float32)))
    for pid in (91, 94, 98):
        m = fas.parse_unity_mesh_obj(sf_sa9.objects[pid])
        if m is not None:
            frame_meshes.append(("Catapult_Frame", m, np.eye(4, dtype=np.float32)))

    for fn, target_list in [
        ("a4c3e2f18e5fb3e4e9b2419d11e5f85a", frame_meshes),
        ("9f552f789e56e6246ba6919b139b36f4", frame_meshes),
        ("b1dde72fd54ac40af82a9605cbec73a2", ball_meshes),
    ]:
        p = obb_dir / fn
        if p.exists():
            env_m = UnityPy.load(p.read_bytes())
            sf_m = list(env_m.files.values())[0]
            for o in sf_m.objects.values():
                if o.type.name == "Mesh":
                    pm = fas.parse_unity_mesh_obj(o)
                    if pm is not None:
                        mname = str(pm.get("name", "")).lower()
                        if "ball" in mname or "sphere" in mname:
                            ball_meshes.append((fn, pm, np.eye(4, dtype=np.float32)))
                        else:
                            target_list.append((fn, pm, np.eye(4, dtype=np.float32)))

    uv_ball, _, _ = fas.rasterize_uv_masks(ball_meshes, size, size)
    uv_frame, _, _ = fas.rasterize_uv_masks(frame_meshes, size, size)
    uv_union = uv_ball | uv_frame
    edge_frame = _uv_edge_mask(uv_frame)

    v_rgb = v_cat[..., :3].astype(np.float32) / 255.0
    v_lum = 0.299 * v_rgb[..., 0] + 0.587 * v_rgb[..., 1] + 0.114 * v_rgb[..., 2]
    v_sat = (v_rgb.max(axis=-1) - v_rgb.min(axis=-1)) / np.maximum(v_rgb.max(axis=-1), 1e-4)
    iron_mask = (v_sat < 0.16) & (v_lum > 0.22)

    grain, _ = f1.generate_tactile_wood_relief(size, size, "catapult_shou_sugi_ban_v4", radial=False)
    oak_t = np.clip(0.35 * v_lum + 0.65 * grain, 0.0, 1.0)

    # Shou Sugi Ban siyah meşe (#181617 etrafında zengin kabuk dokusu)
    base_rgb = np.zeros((size, size, 3), dtype=np.float32)
    base_rgb[..., 0] = 16.0 + 24.0 * oak_t
    base_rgb[..., 1] = 14.0 + 21.0 * oak_t
    base_rgb[..., 2] = 15.0 + 19.0 * oak_t

    # Dövme siyah demir kafes (#2A2F38 sıcak-nötr sönümlü, sıfır mavi/camgöbeği!)
    iron_t = np.clip(0.5 * v_lum + 0.5 * grain, 0.0, 1.0)
    iron_r = 36.0 + 22.0 * iron_t
    iron_g = 38.0 + 23.0 * iron_t
    iron_b = 41.0 + 24.0 * iron_t
    for c, ic in enumerate((iron_r, iron_g, iron_b)):
        base_rgb[..., c] = np.where(iron_mask, ic, base_rgb[..., c])

    fissure_ball = _sharp_fissure_map(size, size, "catapult_boulder_fissure_v4", m_all=uv_union, m_weap=uv_ball, vanilla_patch=v_cat)
    fissure_frame = _sharp_fissure_map(size, size, "catapult_frame_fissure_v4", m_all=uv_union, m_weap=uv_ball, vanilla_patch=v_cat)

    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    bx, by = 0.912 * size, (1.0 - 0.912) * size
    b_dist = np.sqrt((xx - bx) ** 2 + (yy - by) ** 2) / (0.095 * size)
    boulder_boost = np.exp(-0.55 * (b_dist ** 2))

    joint_boost = gaussian_filter(edge_frame.astype(np.float32), sigma=1.6)
    joint_boost = joint_boost / max(1e-5, float(joint_boost.max()))

    ball_score = 0.78 * fissure_ball + 0.22 * boulder_boost
    frame_score = 0.76 * fissure_frame + 0.24 * joint_boost
    if np.any(uv_ball):
        qb = float(np.quantile(ball_score[uv_ball], 1.0 - 0.36))
        ball_norm = ball_score - qb
    else:
        ball_norm = ball_score
    qf = float(np.quantile(frame_score[uv_frame], 1.0 - 0.21))
    frame_norm = frame_score - qf
    combined_field = np.where(uv_ball, ball_norm, frame_norm)

    active_mask = binary_dilation(uv_union, iterations=2)
    q_crack = 0.0
    q_core = float(np.quantile(combined_field[active_mask], 1.0 - 0.065))

    lip_thresh = float(np.quantile(combined_field[active_mask], 1.0 - 0.28))
    lip_mask = active_mask & (combined_field >= lip_thresh)
    crack_mask = active_mask & (combined_field >= q_crack)
    core_mask = active_mask & (combined_field >= q_core)

    dist_in = distance_transform_edt(crack_mask).astype(np.float32)
    dist_out = distance_transform_edt(~crack_mask).astype(np.float32)

    scorch = np.exp(-0.45 * dist_out) * (~crack_mask)
    base_rgb *= (1.0 - 0.48 * scorch[..., None])

    heat = np.clip((combined_field - q_crack) / max(1e-4, float(combined_field[active_mask].max()) - q_crack), 0.0, 1.0)
    ember_rgb = np.zeros_like(base_rgb)
    ember_rgb[..., 0] = 255.0
    ember_rgb[..., 1] = np.where(core_mask, 240.0 + 12.0 * heat, 176.0 + 52.0 * heat)
    ember_rgb[..., 2] = np.where(core_mask, 205.0 + 27.0 * heat, 68.0 + 72.0 * heat)

    lip_blend = np.clip((combined_field - lip_thresh) / max(1e-4, q_crack - lip_thresh), 0.0, 1.0)
    rgb_out = np.where(
        crack_mask[..., None],
        ember_rgb,
        base_rgb * (1.0 - 0.55 * (lip_mask[..., None] * lip_blend[..., None]))
        + np.array([217.0, 128.0, 38.0], dtype=np.float32) * (0.55 * lip_mask[..., None] * lip_blend[..., None]),
    )

    alpha_f = np.zeros((size, size), dtype=np.float32)
    alpha_f[crack_mask] = np.clip(148.0 + 104.0 * heat[crack_mask] + 12.0 * np.minimum(dist_in[crack_mask], 2.0), 132.0, 252.0)
    alpha_f[lip_mask & (~crack_mask)] = np.clip(64.0 * lip_blend[lip_mask & (~crack_mask)], 0.0, 96.0)
    alpha_u8 = _prevent_9x9_solid_alpha_blocks(np.round(alpha_f).astype(np.uint8), threshold=128)

    rgba = np.dstack([np.clip(np.round(rgb_out), 0, 255).astype(np.uint8), alpha_u8])
    rgba = sanitize_zero_forbidden_rgba(rgba, enforce_pma=False, zero_rgb_on_zero_alpha=False)

    crack_ratio = float((rgba[..., 3][uv_union] >= 128).mean())
    boulder_ratio = float((rgba[..., 3][uv_ball] >= 128).mean()) if np.any(uv_ball) else 0.0
    assert 0.14 <= crack_ratio <= 0.45, f"Catapult çatlak oranı aralık dışı: {crack_ratio:.4f}"
    return rgba, {
        "uv_coverage": round(float(uv_union.mean()), 4),
        "crack_ratio": round(crack_ratio, 4),
        "boulder_crack_ratio": round(boulder_ratio, 4),
    }


def synthesize_eclipse_aura_atlas_rgba() -> tuple[np.ndarray, dict[str, Any]]:
    """
    `sa9:580` `EclipseAuraAtlas` (`256x256 RGBA32`, 4 adet `128x128` kadran):
      - Sol-Üst `arr[0:128, 0:128]` (`off=(0.0, 0.5), scale=(0.5, 0.5)`):
        `AuraSpeed` — `+Z` (`y -> 0` / `v -> 1.0`) yönüne bakan 3 keskin chevron rüzgâr yayı, merkez %100 boş!
      - Sağ-Üst `arr[0:128, 128:256]` (`off=(0.5, 0.5), scale=(0.5, 0.5)`):
        `AuraDamage` — ince iç halka + dışa uzanan 12 sivri güneş-mızrağı testere dişi!
      - Sol-Alt `arr[128:256, 0:128]` (`off=(0.0, 0.0), scale=(0.5, 0.5)`):
        `AuraShield` — `#181617` karbon dış kontur + 6 düz kenar kor damarı + 6 köşe perçini (True PMA!).
      - Sağ-Alt `arr[128:256, 128:256]` (`off=(0.5, 0.0), scale=(0.5, 0.5)`):
        `EclipseCrownSeal` — merkezde `#08090C` simsiyah güneş diski + elmas-halka taç koronası (True PMA!).
    """
    atlas = np.zeros((256, 256, 4), dtype=np.uint8)
    q = 128
    nx, ny, rr, _ = _norm_grid(q, q)
    fwd_angle = np.arctan2(nx, -ny)  # [-pi, pi], 0 = ileri (+Z / top-down y=0)
    abs_ang = np.abs(fwd_angle)

    # 1. Sol-Üst: AuraSpeed (Açık İleri 3'lü Chevron Rüzgâr Yayları — Additive)
    q_speed = np.zeros((q, q, 4), dtype=np.uint8)
    arc_env = np.zeros((q, q), dtype=np.float32)
    core_env = np.zeros((q, q), dtype=np.float32)
    chevron_specs = [
        (0.54, 1.02, 0.046, 0.84),
        (0.70, 0.92, 0.050, 0.94),
        (0.86, 0.80, 0.054, 1.00),
    ]
    for r_apex, max_span, width, weight in chevron_specs:
        r_curve = r_apex - 0.12 * np.power(abs_ang / max_span, 1.35) - 0.040 * np.minimum(abs_ang / 0.22, 1.0)
        ang_gate = np.clip((max_span - abs_ang) / 0.16, 0.0, 1.0) ** 1.3
        band = np.exp(-0.5 * ((rr - r_curve) / width) ** 2) * ang_gate
        spine = np.exp(-0.5 * ((rr - r_curve) / (width * 0.42)) ** 2) * ang_gate
        arc_env = np.maximum(arc_env, band * weight)
        core_env = np.maximum(core_env, spine * weight)

    arc_env *= np.clip((rr - 0.39) / 0.04, 0.0, 1.0) * np.clip((0.95 - rr) / 0.05, 0.0, 1.0)
    core_env *= np.clip((rr - 0.40) / 0.04, 0.0, 1.0) * np.clip((0.94 - rr) / 0.05, 0.0, 1.0)
    arc_env[rr < 0.39] = 0.0
    core_env[rr < 0.39] = 0.0

    sp_r = np.clip(255.0 * np.where(arc_env > 0.02, 1.0, 0.0), 0.0, 255.0)
    sp_g = np.clip(208.0 + 44.0 * core_env, 0.0, 252.0)
    sp_b = np.clip(104.0 + 128.0 * (core_env ** 1.4), 0.0, 232.0)
    sp_a = np.clip(np.round(255.0 * (arc_env ** 0.85)), 0, 255).astype(np.uint8)
    sp_a[sp_a < 8] = 0
    q_speed[..., 0] = sp_r.astype(np.uint8)
    q_speed[..., 1] = sp_g.astype(np.uint8)
    q_speed[..., 2] = sp_b.astype(np.uint8)
    q_speed[..., 3] = sp_a
    q_speed = _enforce_tight_border(sanitize_zero_forbidden_rgba(q_speed), margin=3)
    atlas[0:128, 0:128] = q_speed

    # 2. Sağ-Üst: AuraDamage (12 Dişli Dışa Bakan Testere Korona Tacı — Additive)
    q_dmg = np.zeros((q, q, 4), dtype=np.uint8)
    theta = np.arctan2(-ny, nx)
    inner_ring = np.exp(-0.5 * ((rr - 0.50) / 0.026) ** 2)
    sector = ((theta + math.pi) / (2.0 * math.pi) * 12.0) % 1.0
    tooth_dist = np.abs(sector - 0.5) * 2.0
    radial_t = np.clip((rr - 0.49) / (0.91 - 0.49), 0.0, 1.0)
    half_width = np.maximum(0.035, 0.56 * ((1.0 - radial_t) ** 1.28))
    tooth_mask = np.clip((half_width - tooth_dist) / 0.085, 0.0, 1.0) * np.clip((rr - 0.47) / 0.03, 0.0, 1.0) * np.clip((0.92 - rr) / 0.03, 0.0, 1.0)
    tooth_ridge = np.exp(-0.5 * (tooth_dist / np.maximum(0.03, half_width * 0.38)) ** 2) * (rr >= 0.49) * (rr <= 0.90)

    dmg_env = np.clip(np.maximum(inner_ring * 0.78, tooth_mask), 0.0, 1.0)
    dmg_hot = np.clip(np.maximum(inner_ring * 0.55, tooth_ridge * (0.55 + 0.45 * radial_t)), 0.0, 1.0)
    dmg_env[rr < 0.42] = 0.0
    dmg_env[rr > 0.94] = 0.0

    dm_r = np.full((q, q), 255.0, dtype=np.float32)
    dm_g = np.clip(182.0 + 70.0 * dmg_hot, 0.0, 252.0)
    dm_b = np.clip(74.0 + 158.0 * (dmg_hot ** 1.5), 0.0, 232.0)
    dm_a = np.clip(np.round(255.0 * (dmg_env ** 0.85)), 0, 255).astype(np.uint8)
    dm_a[dm_a < 8] = 0
    q_dmg[..., 0] = dm_r.astype(np.uint8)
    q_dmg[..., 1] = dm_g.astype(np.uint8)
    q_dmg[..., 2] = dm_b.astype(np.uint8)
    q_dmg[..., 3] = dm_a
    q_dmg = _enforce_tight_border(sanitize_zero_forbidden_rgba(q_dmg), margin=3)
    atlas[0:128, 128:256] = q_dmg

    # 3. Sol-Alt: AuraShield (Sert Altıgen Karbon-Kabuk Halkası + 6 Perçin — PMA!)
    ax = np.abs(nx)
    ay = np.abs(ny)
    hex_d = np.maximum(ax * 0.8660254 + ay * 0.5, ay)
    shell_band = np.clip(1.0 - np.abs(hex_d - 0.76) / 0.105, 0.0, 1.0)
    shell_solid = np.clip(shell_band * 2.2, 0.0, 1.0)
    vein_line = np.exp(-0.5 * ((hex_d - 0.755) / 0.022) ** 2)

    verts = []
    R_hex = 0.76 / 0.8660254
    for k in range(6):
        ang_k = math.radians(30.0 + 60.0 * k)
        verts.append((R_hex * math.cos(ang_k), R_hex * math.sin(ang_k)))

    rivet_body = np.zeros((q, q), dtype=np.float32)
    rivet_core = np.zeros((q, q), dtype=np.float32)
    for vx, vy in verts:
        vd = np.sqrt((nx - vx) ** 2 + ((-ny) - vy) ** 2)
        rivet_body = np.maximum(rivet_body, np.clip((0.088 - vd) / 0.022, 0.0, 1.0))
        rivet_core = np.maximum(rivet_core, np.exp(-0.5 * (vd / 0.032) ** 2))

    sh_alpha_f = np.maximum(shell_solid * 0.92, rivet_body * 0.96)
    sh_alpha_f[hex_d < 0.62] = 0.0
    sh_alpha_f[hex_d > 0.94] = 0.0

    glow_t = np.clip(np.maximum(vein_line * 0.92, rivet_core * 1.0), 0.0, 1.0)
    sh_rgb = np.zeros((q, q, 3), dtype=np.float32)
    sh_rgb[..., 0] = 24.0 + 20.0 * rivet_body + (255.0 - 24.0) * glow_t
    sh_rgb[..., 1] = 22.0 + 22.0 * rivet_body + (224.0 - 22.0) * (glow_t ** 1.15)
    sh_rgb[..., 2] = 23.0 + 24.0 * rivet_body + (148.0 - 23.0) * (glow_t ** 1.6)

    q_shield_straight = np.dstack([
        np.clip(np.round(sh_rgb), 0, 255).astype(np.uint8),
        np.clip(np.round(sh_alpha_f * 255.0), 0, 255).astype(np.uint8),
    ])
    q_shield_pma = _enforce_tight_border(straight_to_true_pma(q_shield_straight), margin=3, pma=True)
    atlas[128:256, 0:128] = q_shield_pma

    # 4. Sağ-Alt: EclipseCrownSeal (`Effect2` Dev Tutulma Tacı Mührü — PMA!)
    black_disk = np.clip((0.455 - rr) / 0.035, 0.0, 1.0)
    corona_ring = np.exp(-0.5 * ((rr - 0.475) / 0.042) ** 2)
    outer_halo = np.exp(-0.5 * ((rr - 0.54) / 0.14) ** 2) * (rr >= 0.44)
    d_ang = np.arctan2(-ny, nx)
    diamond_knot = np.exp(-0.5 * ((rr - 0.48) / 0.065) ** 2) * np.exp(-0.5 * (((d_ang - 0.68) / 0.28) ** 2))
    crown_rays = (np.cos(d_ang * 8.0) * 0.5 + 0.5) ** 4.0 * np.exp(-0.5 * ((rr - 0.60) / 0.14) ** 2) * (rr >= 0.45)

    corona_total = np.clip(corona_ring + 0.58 * outer_halo + 0.85 * diamond_knot + 0.52 * crown_rays, 0.0, 1.0)
    corona_total *= np.clip((0.93 - rr) / 0.05, 0.0, 1.0)

    cr_a_f = np.clip(np.maximum(black_disk * 0.97, corona_total * 0.92), 0.0, 1.0)
    rim_blend = np.clip(corona_ring * 1.15 + diamond_knot, 0.0, 1.0)
    disk_only = black_disk * (1.0 - np.clip(rim_blend * 0.88, 0.0, 1.0))

    cr_rgb = np.zeros((q, q, 3), dtype=np.float32)
    hot_c = np.clip(corona_ring + diamond_knot, 0.0, 1.0)
    cor_r = 255.0
    cor_g = 212.0 + 40.0 * hot_c
    cor_b = 112.0 + 120.0 * (hot_c ** 1.3)

    cr_rgb[..., 0] = disk_only * 8.0 + (1.0 - disk_only) * cor_r
    cr_rgb[..., 1] = disk_only * 9.0 + (1.0 - disk_only) * cor_g
    cr_rgb[..., 2] = disk_only * 10.0 + (1.0 - disk_only) * cor_b

    q_crown_straight = np.dstack([
        np.clip(np.round(cr_rgb), 0, 255).astype(np.uint8),
        np.clip(np.round(cr_a_f * 255.0), 0, 255).astype(np.uint8),
    ])
    q_crown_pma = _enforce_tight_border(straight_to_true_pma(q_crown_straight), margin=3, pma=True)
    atlas[128:256, 128:256] = q_crown_pma

    stats = {
        "speed_center_alpha_max": int(atlas[48:80, 48:80, 3].max()),
        "damage_nonzero_px": int((atlas[0:128, 128:256, 3] > 0).sum()),
        "shield_nonzero_px": int((atlas[128:256, 0:128, 3] > 0).sum()),
        "crown_center_rgba": [int(x) for x in atlas[192, 192, :4]],
    }
    assert stats["speed_center_alpha_max"] == 0, "AuraSpeed merkezi %100 boş olmalı!"
    return atlas, stats


def _enforce_strict_crimson_rgba(
    arr: np.ndarray,
    active_mask: np.ndarray,
    pma: bool = False,
) -> np.ndarray:
    """Aktif kızıl magma piksellerinde kesin `R > G >= B` (`B <= G`) ve True PMA (`RGB <= A`) sınırını korur."""
    out = arr.copy()
    a = out[..., 3]
    out[a == 0, :3] = 0
    m = active_mask & (a > 0)
    if np.any(m):
        r = out[..., 0].copy()
        g = out[..., 1].copy()
        b = out[..., 2].copy()
        if pma:
            g_cap = np.minimum(g, np.maximum(0, a.astype(np.int16) - 1)).astype(np.uint8)
            b_cap = np.minimum(b, g_cap)
            r_cap = np.minimum(a, np.maximum(r, (g_cap.astype(np.int16) + 1).astype(np.uint8)))
        else:
            g_cap = np.minimum(g, 254)
            b_cap = np.minimum(b, g_cap)
            r_cap = np.maximum(r, (g_cap.astype(np.int16) + 1).astype(np.uint8))
        out[..., 0] = np.where(m, r_cap, out[..., 0])
        out[..., 1] = np.where(m, g_cap, out[..., 1])
        out[..., 2] = np.where(m, b_cap, out[..., 2])
    if pma:
        for c in range(3):
            out[..., c] = np.minimum(out[..., c], out[..., 3])
    return out


def synthesize_eclipse_crown_p2_pma(size: int = 128) -> tuple[np.ndarray, dict[str, Any]]:
    """
    `sa9:598` `EclipseCrownTexP2` (`128x128 RGBA32` True PMA) & `EclipseAuraAtlasP2` Sağ-Alt kadranı:
      - Merkezde `#08090C` (`[8, 9, 10, 247]`) simsiyah güneş diski.
      - Etrafında `#FF1A24` çekirdek -> `#C8161E` -> `#9E0B14` derin kızıl magma elmas-halka & 8-ışınlı taç koronası.
      - True PMA (`RGB <= A`), aktif korona halkasında kesin `R > G >= B` ve `mean R > 2.2 * mean G`,
        `%0.000` yasaklı HSV ve `margin=3` sıkı kenar sönümü.
    """
    q = size
    nx, ny, rr, _ = _norm_grid(q, q)
    black_disk = np.clip((0.455 - rr) / 0.035, 0.0, 1.0)
    corona_ring = np.exp(-0.5 * ((rr - 0.475) / 0.042) ** 2)
    outer_halo = np.exp(-0.5 * ((rr - 0.54) / 0.14) ** 2) * (rr >= 0.44)
    d_ang = np.arctan2(-ny, nx)
    diamond_knot = np.exp(-0.5 * ((rr - 0.48) / 0.065) ** 2) * np.exp(-0.5 * (((d_ang - 0.68) / 0.28) ** 2))
    crown_rays = (np.cos(d_ang * 8.0) * 0.5 + 0.5) ** 4.0 * np.exp(-0.5 * ((rr - 0.60) / 0.14) ** 2) * (rr >= 0.45)

    corona_total = np.clip(corona_ring + 0.58 * outer_halo + 0.85 * diamond_knot + 0.52 * crown_rays, 0.0, 1.0)
    corona_total *= np.clip((0.93 - rr) / 0.05, 0.0, 1.0)

    cr_a_f = np.clip(np.maximum(black_disk * 0.97, corona_total * 0.92), 0.0, 1.0)
    rim_blend = np.clip(corona_ring * 1.15 + diamond_knot, 0.0, 1.0)
    disk_only = black_disk * (1.0 - np.clip(rim_blend * 0.88, 0.0, 1.0))

    hot_c = np.clip(corona_ring * 0.92 + diamond_knot * 1.05, 0.0, 1.0)
    mid_c = np.clip(corona_total, 0.0, 1.0)
    cor_r = 158.0 + 42.0 * mid_c + 55.0 * (hot_c ** 0.65)
    cor_g = 14.0 + 8.0 * mid_c + 26.0 * (hot_c ** 1.25)
    cor_b = 11.0 + 5.0 * mid_c + 14.0 * (hot_c ** 1.45)

    cr_rgb = np.zeros((q, q, 3), dtype=np.float32)
    cr_rgb[..., 0] = disk_only * 8.0 + (1.0 - disk_only) * cor_r
    cr_rgb[..., 1] = disk_only * 9.0 + (1.0 - disk_only) * cor_g
    cr_rgb[..., 2] = disk_only * 10.0 + (1.0 - disk_only) * cor_b

    q_crown_straight = np.dstack([
        np.clip(np.round(cr_rgb), 0, 255).astype(np.uint8),
        np.clip(np.round(cr_a_f * 255.0), 0, 255).astype(np.uint8),
    ])
    q_crown_pma = _enforce_tight_border(straight_to_true_pma(q_crown_straight), margin=3, pma=True)
    faint_corona = (rr >= 0.44) & (q_crown_pma[..., 3] < 6)
    q_crown_pma[faint_corona] = 0
    corona_active = (rr >= 0.435) & (q_crown_pma[..., 3] > 0)
    q_crown_pma = _enforce_strict_crimson_rgba(q_crown_pma, corona_active, pma=True)

    mid = q // 2
    center_rgba = [int(x) for x in q_crown_pma[mid, mid, :4]]
    assert center_rgba == [8, 9, 10, 247], f"EclipseCrownTexP2 merkez piksel hatası: {center_rgba}"
    assert bool(np.all(q_crown_pma[..., :3] <= q_crown_pma[..., 3:4])), "EclipseCrownTexP2 True PMA ihlali!"
    c_ring = (rr >= 0.44) & (q_crown_pma[..., 3] > 0)
    assert int(c_ring.sum()) >= 500, "EclipseCrownTexP2 korona halkası boş!"
    assert int((q_crown_pma[..., 0][c_ring] <= q_crown_pma[..., 1][c_ring]).sum()) == 0, "Koronada R <= G pikseli var!"
    assert int((q_crown_pma[..., 1][c_ring] < q_crown_pma[..., 2][c_ring]).sum()) == 0, "Koronada B > G pikseli var!"
    mean_r = float(q_crown_pma[..., 0][c_ring].mean())
    mean_g = float(q_crown_pma[..., 1][c_ring].mean())
    mean_b = float(q_crown_pma[..., 2][c_ring].mean())
    assert mean_r > 2.2 * max(1e-6, mean_g), f"EclipseCrownTexP2 mean R/G düşük: {mean_r:.2f} / {mean_g:.2f}"

    return q_crown_pma, {
        "center_rgba": center_rgba,
        "corona_active_px": int(c_ring.sum()),
        "corona_mean_rgb": [round(mean_r, 2), round(mean_g, 2), round(mean_b, 2)],
        "corona_r_over_g": round(mean_r / max(1e-6, mean_g), 3),
    }


def synthesize_eclipse_aura_atlas_p2_rgba() -> tuple[np.ndarray, dict[str, Any]]:
    """
    `sa9:600` `EclipseAuraAtlasP2` (`256x256 RGBA32`, `sa9:580` ile birebir 4 geometrik kadran — Erimiş Kızıl Magma):
      - Sol-Üst `[0:128, 0:128]`: `AuraSpeedP2` (3-chevron rüzgâr yayı, merkez `[48:80, 48:80]` `alpha == 0`, Additive).
      - Sağ-Üst `[0:128, 128:256]`: `AuraDamageP2` (12-diş dışa bakan testere tacı, Additive).
      - Sol-Alt `[128:256, 0:128]`: `AuraShieldP2` (`#181617` altıgen karbon kabuk + 6 kızıl magma damar & perçin, True PMA!).
      - Sağ-Alt `[128:256, 128:256]`: `EclipseCrownSealP2` (`EclipseCrownTexP2` ile birebir uyumlu kızıl taç, True PMA!).
    """
    atlas = np.zeros((256, 256, 4), dtype=np.uint8)
    q = 128
    nx, ny, rr, _ = _norm_grid(q, q)
    fwd_angle = np.arctan2(nx, -ny)
    abs_ang = np.abs(fwd_angle)

    # 1. Sol-Üst: AuraSpeedP2 (3-chevron rüzgâr yayı — Additive, Erimiş Kızıl Magma R > G >= B)
    q_speed = np.zeros((q, q, 4), dtype=np.uint8)
    arc_env = np.zeros((q, q), dtype=np.float32)
    core_env = np.zeros((q, q), dtype=np.float32)
    chevron_specs = [
        (0.54, 1.02, 0.046, 0.84),
        (0.70, 0.92, 0.050, 0.94),
        (0.86, 0.80, 0.054, 1.00),
    ]
    for r_apex, max_span, width, weight in chevron_specs:
        r_curve = r_apex - 0.12 * np.power(abs_ang / max_span, 1.35) - 0.040 * np.minimum(abs_ang / 0.22, 1.0)
        ang_gate = np.clip((max_span - abs_ang) / 0.16, 0.0, 1.0) ** 1.3
        band = np.exp(-0.5 * ((rr - r_curve) / width) ** 2) * ang_gate
        spine = np.exp(-0.5 * ((rr - r_curve) / (width * 0.42)) ** 2) * ang_gate
        arc_env = np.maximum(arc_env, band * weight)
        core_env = np.maximum(core_env, spine * weight)

    arc_env *= np.clip((rr - 0.39) / 0.04, 0.0, 1.0) * np.clip((0.95 - rr) / 0.05, 0.0, 1.0)
    core_env *= np.clip((rr - 0.40) / 0.04, 0.0, 1.0) * np.clip((0.94 - rr) / 0.05, 0.0, 1.0)
    arc_env[rr < 0.39] = 0.0
    core_env[rr < 0.39] = 0.0

    t_arc = np.clip(arc_env, 0.0, 1.0)
    t_core = np.clip(core_env, 0.0, 1.0)
    sp_r = np.where(arc_env > 0.02, 158.0 + 42.0 * t_arc + 55.0 * (t_core ** 0.75), 0.0)
    sp_g = np.where(arc_env > 0.02, 13.0 + 9.0 * t_arc + 22.0 * (t_core ** 1.15), 0.0)
    sp_b = np.where(arc_env > 0.02, 11.0 + 7.0 * t_arc + 10.0 * (t_core ** 1.35), 0.0)
    sp_a = np.clip(np.round(255.0 * (arc_env ** 0.85)), 0, 255).astype(np.uint8)
    sp_a[sp_a < 8] = 0
    q_speed[..., 0] = np.clip(np.round(sp_r), 0, 255).astype(np.uint8)
    q_speed[..., 1] = np.clip(np.round(sp_g), 0, 255).astype(np.uint8)
    q_speed[..., 2] = np.clip(np.round(sp_b), 0, 255).astype(np.uint8)
    q_speed[..., 3] = sp_a
    q_speed = _enforce_tight_border(sanitize_zero_forbidden_rgba(q_speed), margin=3)
    q_speed[q_speed[..., 3] < 8] = 0
    q_speed = _enforce_strict_crimson_rgba(q_speed, q_speed[..., 3] > 0, pma=False)
    atlas[0:128, 0:128] = q_speed

    # 2. Sağ-Üst: AuraDamageP2 (12-diş dışa bakan testere tacı — Additive, Erimiş Kızıl Magma R > G >= B)
    q_dmg = np.zeros((q, q, 4), dtype=np.uint8)
    theta = np.arctan2(-ny, nx)
    inner_ring = np.exp(-0.5 * ((rr - 0.50) / 0.026) ** 2)
    sector = ((theta + math.pi) / (2.0 * math.pi) * 12.0) % 1.0
    tooth_dist = np.abs(sector - 0.5) * 2.0
    radial_t = np.clip((rr - 0.49) / (0.91 - 0.49), 0.0, 1.0)
    half_width = np.maximum(0.035, 0.56 * ((1.0 - radial_t) ** 1.28))
    tooth_mask = np.clip((half_width - tooth_dist) / 0.085, 0.0, 1.0) * np.clip((rr - 0.47) / 0.03, 0.0, 1.0) * np.clip((0.92 - rr) / 0.03, 0.0, 1.0)
    tooth_ridge = np.exp(-0.5 * (tooth_dist / np.maximum(0.03, half_width * 0.38)) ** 2) * (rr >= 0.49) * (rr <= 0.90)

    dmg_env = np.clip(np.maximum(inner_ring * 0.78, tooth_mask), 0.0, 1.0)
    dmg_hot = np.clip(np.maximum(inner_ring * 0.55, tooth_ridge * (0.55 + 0.45 * radial_t)), 0.0, 1.0)
    dmg_env[rr < 0.42] = 0.0
    dmg_env[rr > 0.94] = 0.0

    dm_r = 158.0 + 42.0 * dmg_env + 55.0 * (dmg_hot ** 0.75)
    dm_g = 13.0 + 9.0 * dmg_env + 24.0 * (dmg_hot ** 1.15)
    dm_b = 11.0 + 7.0 * dmg_env + 11.0 * (dmg_hot ** 1.35)
    dm_a = np.clip(np.round(255.0 * (dmg_env ** 0.85)), 0, 255).astype(np.uint8)
    dm_a[dm_a < 8] = 0
    q_dmg[..., 0] = np.clip(np.round(dm_r), 0, 255).astype(np.uint8)
    q_dmg[..., 1] = np.clip(np.round(dm_g), 0, 255).astype(np.uint8)
    q_dmg[..., 2] = np.clip(np.round(dm_b), 0, 255).astype(np.uint8)
    q_dmg[..., 3] = dm_a
    q_dmg = _enforce_tight_border(sanitize_zero_forbidden_rgba(q_dmg), margin=3)
    q_dmg[q_dmg[..., 3] < 8] = 0
    q_dmg = _enforce_strict_crimson_rgba(q_dmg, q_dmg[..., 3] > 0, pma=False)
    atlas[0:128, 128:256] = q_dmg

    # 3. Sol-Alt: AuraShieldP2 (#181617 altıgen karbon kabuk + 6 kızıl magma damar & perçin — True PMA!)
    ax = np.abs(nx)
    ay = np.abs(ny)
    hex_d = np.maximum(ax * 0.8660254 + ay * 0.5, ay)
    shell_band = np.clip(1.0 - np.abs(hex_d - 0.76) / 0.105, 0.0, 1.0)
    shell_solid = np.clip(shell_band * 2.2, 0.0, 1.0)
    vein_line = np.exp(-0.5 * ((hex_d - 0.755) / 0.030) ** 2)

    verts = []
    R_hex = 0.76 / 0.8660254
    for k in range(6):
        ang_k = math.radians(30.0 + 60.0 * k)
        verts.append((R_hex * math.cos(ang_k), R_hex * math.sin(ang_k)))

    rivet_body = np.zeros((q, q), dtype=np.float32)
    rivet_core = np.zeros((q, q), dtype=np.float32)
    for vx, vy in verts:
        vd = np.sqrt((nx - vx) ** 2 + ((-ny) - vy) ** 2)
        rivet_body = np.maximum(rivet_body, np.clip((0.088 - vd) / 0.022, 0.0, 1.0))
        rivet_core = np.maximum(rivet_core, np.exp(-0.5 * (vd / 0.034) ** 2))

    sh_alpha_f = np.maximum(shell_solid * 0.92, rivet_body * 0.96)
    sh_alpha_f[hex_d < 0.62] = 0.0
    sh_alpha_f[hex_d > 0.94] = 0.0

    glow_t = np.clip(np.maximum(vein_line * 0.95, rivet_core * 1.0), 0.0, 1.0)
    g_mid = glow_t ** 0.85
    g_hot = glow_t ** 1.8
    sh_rgb = np.zeros((q, q, 3), dtype=np.float32)
    sh_rgb[..., 0] = 24.0 + 16.0 * rivet_body * (1.0 - g_mid) + (255.0 - 24.0) * g_mid
    sh_rgb[..., 1] = 20.0 + 12.0 * rivet_body * (1.0 - g_mid) + (26.0 - 20.0) * g_mid + 18.0 * g_hot
    sh_rgb[..., 2] = 19.0 + 10.0 * rivet_body * (1.0 - g_mid) + (17.0 - 19.0) * g_mid + 10.0 * g_hot

    q_shield_straight = np.dstack([
        np.clip(np.round(sh_rgb), 0, 255).astype(np.uint8),
        np.clip(np.round(sh_alpha_f * 255.0), 0, 255).astype(np.uint8),
    ])
    q_shield_pma = _enforce_tight_border(straight_to_true_pma(q_shield_straight), margin=3, pma=True)
    q_shield_pma[q_shield_pma[..., 3] < 8] = 0
    q_shield_pma = _enforce_strict_crimson_rgba(q_shield_pma, q_shield_pma[..., 3] > 0, pma=True)
    atlas[128:256, 0:128] = q_shield_pma

    # 4. Sağ-Alt: EclipseCrownSealP2 (`EclipseCrownTexP2` ile birebir uyumlu kızıl taç — True PMA!)
    q_crown_p2, crown_p2_stats = synthesize_eclipse_crown_p2_pma(q)
    atlas[128:256, 128:256] = q_crown_p2

    for q_lbl, q_sub in (
        ("AuraSpeedP2", q_speed),
        ("AuraDamageP2", q_dmg),
        ("AuraShieldP2", q_shield_pma),
    ):
        vis_q = q_sub[..., 3] > 0
        assert int(vis_q.sum()) >= 500, f"{q_lbl} boş/seyrek!"
        assert int((q_sub[..., 0][vis_q] <= q_sub[..., 1][vis_q]).sum()) == 0, f"{q_lbl} içinde R <= G pikseli var!"
        assert int((q_sub[..., 1][vis_q] < q_sub[..., 2][vis_q]).sum()) == 0, f"{q_lbl} içinde B > G pikseli var!"

    stats = {
        "speed_center_alpha_max": int(atlas[48:80, 48:80, 3].max()),
        "speed_nonzero_px": int((q_speed[..., 3] > 0).sum()),
        "damage_nonzero_px": int((q_dmg[..., 3] > 0).sum()),
        "shield_nonzero_px": int((q_shield_pma[..., 3] > 0).sum()),
        "crown_center_rgba": crown_p2_stats["center_rgba"],
        "crown_corona_mean_rgb": crown_p2_stats["corona_mean_rgb"],
    }
    assert stats["speed_center_alpha_max"] == 0, "AuraSpeedP2 merkezi %100 boş olmalı!"
    return atlas, stats


def synthesize_peeper_concentric_eclipse_pma(size: int = 64) -> np.ndarray:
    """`archerbullet7` (`ShieldBubble` `64x64 RGBA32` PMA): iç içe konsantrik `#08090C` siyah disk + `#FFFCE8/#C8D4E3` korona halkası."""
    nx, ny, rr, ang = _norm_grid(size, size)
    inner_void = np.clip((0.34 - rr) / 0.05, 0.0, 1.0)
    mid_dark_band = np.exp(-0.5 * ((rr - 0.56) / 0.055) ** 2)
    ring1 = np.exp(-0.5 * ((rr - 0.40) / 0.048) ** 2)
    ring2 = np.exp(-0.5 * ((rr - 0.70) / 0.052) ** 2)
    knot = np.exp(-0.5 * ((rr - 0.41) / 0.06) ** 2) * np.exp(-0.5 * (((ang - 0.6) / 0.45) ** 2))

    corona = np.clip(ring1 * 1.0 + ring2 * 0.85 + knot * 0.55, 0.0, 1.0) * np.clip((0.90 - rr) / 0.06, 0.0, 1.0)
    dark = np.clip(np.maximum(inner_void, mid_dark_band * 0.75 * (1.0 - corona * 0.7)), 0.0, 1.0)
    alpha_f = np.clip(np.maximum(dark * 0.94, corona * 0.95), 0.0, 1.0) * np.clip((0.91 - rr) / 0.06, 0.0, 1.0)

    c_mix = np.clip(ring1 + knot, 0.0, 1.0)
    cor_r = 208.0 + 47.0 * c_mix
    cor_g = 214.0 + 38.0 * c_mix
    cor_b = 222.0 + 10.0 * c_mix
    w_dark = dark * (1.0 - np.clip(corona * 0.85, 0.0, 1.0))

    rgb = np.stack([
        w_dark * 8.0 + (1.0 - w_dark) * cor_r,
        w_dark * 9.0 + (1.0 - w_dark) * cor_g,
        w_dark * 10.0 + (1.0 - w_dark) * cor_b,
    ], axis=-1)
    st = np.dstack([np.clip(np.round(rgb), 0, 255).astype(np.uint8), np.clip(np.round(alpha_f * 255.0), 0, 255).astype(np.uint8)])
    return _enforce_tight_border(straight_to_true_pma(st), margin=2, pma=True)


def synthesize_mini_eclipse_orb_pma(size: int = 64) -> np.ndarray:
    """`archerbullet8`, `turretbulletmagic` & `branch3/turret0..4` (`fairydust` `64x64 RGBA32` PMA): `#08090C` mini-tutulma + `#FFFCE8 -> #FFD470` elmas-halka."""
    nx, ny, rr, ang = _norm_grid(size, size)
    void_disk = np.clip((0.36 - rr) / 0.055, 0.0, 1.0)
    ring = np.exp(-0.5 * ((rr - 0.43) / 0.065) ** 2)
    halo = np.exp(-0.5 * ((rr - 0.56) / 0.15) ** 2) * (rr >= 0.34)
    diamond = np.exp(-0.5 * ((rr - 0.44) / 0.08) ** 2) * np.exp(-0.5 * (((ang - 0.72) / 0.38) ** 2))
    rays = (np.cos(ang * 4.0) * 0.5 + 0.5) ** 6.0 * np.exp(-0.5 * ((rr - 0.58) / 0.16) ** 2)

    cor = np.clip(ring + 0.55 * halo + 0.75 * diamond + 0.38 * rays, 0.0, 1.0) * np.clip((0.90 - rr) / 0.06, 0.0, 1.0)
    alpha_f = np.clip(np.maximum(void_disk * 0.96, cor * 0.94), 0.0, 1.0) * np.clip((0.91 - rr) / 0.06, 0.0, 1.0)

    hot = np.clip(ring * 0.85 + diamond, 0.0, 1.0)
    w_dark = void_disk * (1.0 - np.clip((ring + diamond) * 0.85, 0.0, 1.0))
    rgb = np.stack([
        w_dark * 8.0 + (1.0 - w_dark) * 255.0,
        w_dark * 9.0 + (1.0 - w_dark) * (212.0 + 40.0 * hot),
        w_dark * 10.0 + (1.0 - w_dark) * (112.0 + 120.0 * (hot ** 1.3)),
    ], axis=-1)
    st = np.dstack([np.clip(np.round(rgb), 0, 255).astype(np.uint8), np.clip(np.round(alpha_f * 255.0), 0, 255).astype(np.uint8)])
    return _enforce_tight_border(straight_to_true_pma(st), margin=2, pma=True)


def synthesize_ember_plasma_core_rgba(size: int = 64, seed_key: str = "fireball_core", neutral_ivory: bool = False) -> np.ndarray:
    """`Fireball`, `FlameFireball01`, `flameD` (`64x64 RGBA32`): yüksek kontrastlı temiz kor/plazma çekirdeği."""
    nx, ny, rr, ang = _norm_grid(size, size)
    rng = f1.seeded_rng(seed_key)
    turb = gaussian_filter(rng.random((size, size), dtype=np.float32), sigma=2.4)
    turb = (turb - turb.min()) / max(1e-5, float(turb.max() - turb.min()))

    r_mod = rr + 0.11 * (turb - 0.5)
    core = np.exp(-0.5 * (r_mod / 0.24) ** 2)
    mantle = np.exp(-0.5 * (r_mod / 0.46) ** 2) * np.clip((0.88 - rr) / 0.08, 0.0, 1.0)
    filaments = (np.cos(ang * 5.0 + 2.2 * turb) * 0.5 + 0.5) ** 3.0 * np.exp(-0.5 * ((rr - 0.36) / 0.18) ** 2)

    env = np.clip(np.maximum(core, 0.82 * mantle + 0.32 * filaments), 0.0, 1.0) * np.clip((0.90 - rr) / 0.07, 0.0, 1.0)
    if neutral_ivory:
        r_ch = 248.0 + 7.0 * core
        g_ch = 236.0 + 16.0 * core
        b_ch = 206.0 + 26.0 * core
    else:
        r_ch = np.full((size, size), 255.0, dtype=np.float32)
        g_ch = 184.0 + 68.0 * core
        b_ch = 77.0 + 155.0 * (core ** 1.35)

    rgba = np.dstack([
        np.clip(np.round(r_ch), 0, 255).astype(np.uint8),
        np.clip(np.round(g_ch), 0, 255).astype(np.uint8),
        np.clip(np.round(b_ch), 0, 255).astype(np.uint8),
        np.clip(np.round(env * 255.0), 0, 255).astype(np.uint8),
    ])
    return _enforce_tight_border(sanitize_zero_forbidden_rgba(rgba), margin=2)


def synthesize_puff_fireball_soot_rgba(size: int = 256) -> np.ndarray:
    """`sa9:33` `PuffFireball01` (`256x256 RGBA32`): sıkı kırpılmış koyu kömür-is dumanı + sıcak iç kor."""
    nx, ny, rr, _ = _norm_grid(size, size)
    rng = f1.seeded_rng("puff_fireball_soot_v4")
    n1 = gaussian_filter(rng.random((size, size), dtype=np.float32), sigma=14.0)
    n2 = gaussian_filter(rng.random((size, size), dtype=np.float32), sigma=5.5)
    n1 = (n1 - n1.min()) / max(1e-5, float(n1.max() - n1.min()))
    n2 = (n2 - n2.min()) / max(1e-5, float(n2.max() - n2.min()))
    billow = 0.65 * n1 + 0.35 * n2

    r_warped = np.maximum(0.0, rr + 0.18 * (billow - 0.5))
    smoke_a = np.clip(1.0 - (r_warped / 0.78) ** 1.8, 0.0, 1.0) * (0.62 + 0.38 * billow)
    smoke_a *= np.clip((0.88 - rr) / 0.10, 0.0, 1.0)

    inner_ember = np.exp(-0.5 * (r_warped / 0.32) ** 2) * np.clip((billow - 0.42) / 0.45, 0.0, 1.0)
    soot_lum = 20.0 + 26.0 * billow
    r_ch = soot_lum + (255.0 - soot_lum) * inner_ember
    g_ch = soot_lum * 0.94 + (184.0 - soot_lum * 0.94) * (inner_ember ** 1.15)
    b_ch = soot_lum * 0.92 + (77.0 - soot_lum * 0.92) * (inner_ember ** 1.5)

    rgba = np.dstack([
        np.clip(np.round(r_ch), 0, 255).astype(np.uint8),
        np.clip(np.round(g_ch), 0, 255).astype(np.uint8),
        np.clip(np.round(b_ch), 0, 255).astype(np.uint8),
        np.clip(np.round(smoke_a * 238.0), 0, 255).astype(np.uint8),
    ])
    return _enforce_tight_border(sanitize_zero_forbidden_rgba(rgba), margin=6)


def synthesize_fireball_core_surface_rgba(size: int = 64) -> np.ndarray:
    """
    `sa9:585` `FireballCoreSurface` (`64x64 RGBA32`, `Illumin-Diffuse` gülle yüzeyi):
    `turretbullet3` içindeki `Sphere` (`UV [0.84..1.0, 0.83..1.0]`) dahil tüm UV alanında
    `#181617` yüzen karbon kabuk + `#FFFCE8 -> #FFB84D` erimiş kor yarıkları (`0` adet 9x9 dolu alfa bloğu!).
    """
    fiss = _sharp_fissure_map(size, size, "turretbullet3_sphere_core_v4")
    q_cr = float(np.quantile(fiss, 0.62))
    q_hi = float(np.quantile(fiss, 0.86))
    crack = fiss >= q_cr
    core = fiss >= q_hi
    heat = np.clip((fiss - q_cr) / max(1e-4, float(fiss.max()) - q_cr), 0.0, 1.0)

    grain, _ = f1.generate_tactile_wood_relief(size, size, "fireball_crust_v4", radial=False)
    rgb = np.zeros((size, size, 3), dtype=np.float32)
    rgb[..., 0] = np.where(crack, 255.0, 22.0 + 20.0 * grain)
    rgb[..., 1] = np.where(crack, np.where(core, 242.0, 184.0 + 48.0 * heat), 19.0 + 17.0 * grain)
    rgb[..., 2] = np.where(crack, np.where(core, 218.0, 77.0 + 95.0 * heat), 19.0 + 16.0 * grain)

    alpha = np.where(crack, np.round(160.0 + 92.0 * heat), 0.0).astype(np.uint8)
    alpha = _prevent_9x9_solid_alpha_blocks(alpha, threshold=128)
    rgba = np.dstack([np.clip(np.round(rgb), 0, 255).astype(np.uint8), alpha])
    return sanitize_zero_forbidden_rgba(rgba, enforce_pma=False, zero_rgb_on_zero_alpha=False)


def synthesize_roasted_pine_resin_pma(size: int = 64) -> np.ndarray:
    """`archerbullet10` (`AcidSplatBrownish` `64x64 RGBA32` PMA): kavrulmuş çam reçinesi (`#242120`) + `#FFB84D` sıcak kehribar kor damlası."""
    nx, ny, rr, ang = _norm_grid(size, size)
    rng = f1.seeded_rng("pine_resin_amber_v4")
    lobes = 0.14 * np.cos(ang * 5.0 + 0.7) + 0.08 * np.sin(ang * 8.0 - 1.2)
    noise = gaussian_filter(rng.random((size, size), dtype=np.float32), sigma=2.0)
    noise = (noise - noise.min()) / max(1e-5, float(noise.max() - noise.min()))

    r_eff = rr + lobes * np.clip(rr / 0.5, 0.0, 1.0) + 0.08 * (noise - 0.5)
    resin_shell = np.clip((0.74 - r_eff) / 0.10, 0.0, 1.0) * np.clip((0.88 - rr) / 0.06, 0.0, 1.0)
    amber_drop = np.exp(-0.5 * (r_eff / 0.34) ** 2)
    hot_heart = np.exp(-0.5 * (rr / 0.16) ** 2)

    glow = np.clip(amber_drop * 0.92 + hot_heart * 0.45, 0.0, 1.0)
    rgb = np.stack([
        36.0 + (255.0 - 36.0) * glow,
        33.0 + (188.0 - 33.0) * glow + 58.0 * hot_heart,
        32.0 + (77.0 - 32.0) * glow + 120.0 * (hot_heart ** 1.4),
    ], axis=-1)
    alpha_u8 = np.clip(np.round(np.maximum(resin_shell * 0.92, glow * 0.96) * 255.0), 0, 255).astype(np.uint8)
    st = np.dstack([np.clip(np.round(rgb), 0, 255).astype(np.uint8), alpha_u8])
    return _enforce_tight_border(straight_to_true_pma(st), margin=2, pma=True)


def synthesize_eclipse_silver_splinters_pma(size: int = 64) -> np.ndarray:
    """`sa7:40` `PurpleDarknessDots` (`archerbullet11` & `magic/teleport`, `64x64 RGBA32` PMA): `#08090C` çekirdek + `#C8D4E3 -> #6F7682` gümüş-kül kıymıkları."""
    nx, ny, rr, _ = _norm_grid(size, size)
    dark_core = np.clip((0.30 - rr) / 0.06, 0.0, 1.0)
    corona_rim = np.exp(-0.5 * ((rr - 0.34) / 0.045) ** 2)

    rng = f1.seeded_rng("silver_ash_splinters_v4")
    splinter_env = np.zeros((size, size), dtype=np.float32)
    splinter_bright = np.zeros((size, size), dtype=np.float32)
    for k in range(14):
        ang_k = (2.0 * math.pi * k) / 14.0 + float(rng.uniform(-0.14, 0.14))
        rad_k = float(rng.uniform(0.44, 0.76))
        sx = rad_k * math.cos(ang_k)
        sy = -rad_k * math.sin(ang_k)
        dx = nx - sx
        dy = ny - sy
        ca, sa = math.cos(ang_k), -math.sin(ang_k)
        u_par = dx * ca + dy * sa
        u_perp = -dx * sa + dy * ca
        sp = np.exp(-0.5 * ((u_par / 0.095) ** 2 + (u_perp / 0.032) ** 2))
        splinter_env = np.maximum(splinter_env, sp)
        if k % 2 == 0:
            splinter_bright = np.maximum(splinter_bright, sp)

    silver = np.clip(corona_rim + splinter_env * 0.92, 0.0, 1.0) * np.clip((0.90 - rr) / 0.06, 0.0, 1.0)
    alpha_f = np.clip(np.maximum(dark_core * 0.95, silver * 0.92), 0.0, 1.0)
    w_dark = dark_core * (1.0 - np.clip(corona_rim * 0.85, 0.0, 1.0))
    b_mix = np.clip(corona_rim + splinter_bright * 0.75, 0.0, 1.0)

    s_r = 116.0 + (208.0 - 116.0) * b_mix
    s_g = 120.0 + (214.0 - 120.0) * b_mix
    s_b = 126.0 + (222.0 - 126.0) * b_mix
    rgb = np.stack([
        w_dark * 8.0 + (1.0 - w_dark) * s_r,
        w_dark * 9.0 + (1.0 - w_dark) * s_g,
        w_dark * 10.0 + (1.0 - w_dark) * s_b,
    ], axis=-1)
    st = np.dstack([np.clip(np.round(rgb), 0, 255).astype(np.uint8), np.clip(np.round(alpha_f * 255.0), 0, 255).astype(np.uint8)])
    return _enforce_tight_border(straight_to_true_pma(st), margin=2, pma=True)


def synthesize_injuns_bullet_etc_rgb(obb_dir: Path, vanilla: VanillaArchiveReader) -> tuple[np.ndarray, np.ndarray]:
    """
    `Injuns` mermi dokusu (`256x256`):
      1) `sa9:586` (`InjunsBulletTex`, `ETC_RGB4` `RGBA` byte order): yanık karbon tomahawk/mızrak (`#181617`) + `#FFB84D` kor oyma izi.
      2) `7347281094ac99342a97b44526643f3d:1` silah UV adası maskesi (`uv_weapon`).
    """
    size = 256
    weapon_meshes = []
    for fn in ("2e68dacd202afeb4bb970cbf26ae050d", "44a7a813efd72cd4caba76c1d0d51467"):
        p = obb_dir / fn
        if p.exists():
            env_w = UnityPy.load(p.read_bytes())
            sf_w = list(env_w.files.values())[0]
            for o in sf_w.objects.values():
                if o.type.name == "Mesh":
                    pm = fas.parse_unity_mesh_obj(o)
                    if pm is not None:
                        weapon_meshes.append((fn, pm, np.eye(4, dtype=np.float32)))
    uv_weapon, _, _ = fas.rasterize_uv_masks(weapon_meshes, size, size)
    edge_weapon = _uv_edge_mask(uv_weapon)

    v_inj = vanilla.load_vanilla_texture_rgba("OBB", "7347281094ac99342a97b44526643f3d", 1)
    v_lum = (0.299 * v_inj[..., 0] + 0.587 * v_inj[..., 1] + 0.114 * v_inj[..., 2]) / 255.0
    grain, _ = f1.generate_tactile_wood_relief(size, size, "injuns_tomahawk_carbon_v4", radial=False)
    t_wood = np.clip(0.4 * v_lum + 0.6 * grain, 0.0, 1.0)

    rgb = np.zeros((size, size, 3), dtype=np.float32)
    rgb[..., 0] = 18.0 + 26.0 * t_wood
    rgb[..., 1] = 16.0 + 23.0 * t_wood
    rgb[..., 2] = 17.0 + 21.0 * t_wood

    fiss = _sharp_fissure_map(size, size, "injuns_weapon_ember_v4", m_all=uv_weapon if np.any(uv_weapon) else None, m_weap=uv_weapon, vanilla_patch=v_inj)
    edge_b = gaussian_filter(edge_weapon.astype(np.float32), sigma=1.2)
    if edge_b.max() > 1e-5:
        edge_b = edge_b / float(edge_b.max())
    score = 0.68 * fiss + 0.32 * edge_b

    w_area = binary_dilation(uv_weapon, iterations=2) if np.any(uv_weapon) else np.ones((size, size), dtype=bool)
    q_cr = float(np.quantile(score[w_area], 0.74))
    q_hi = float(np.quantile(score[w_area], 0.91))
    carve = w_area & (score >= q_cr)
    hot = w_area & (score >= q_hi)
    h_t = np.clip((score - q_cr) / max(1e-4, float(score[w_area].max()) - q_cr), 0.0, 1.0)

    rgb[carve, 0] = 255.0
    rgb[carve, 1] = np.where(hot[carve], 232.0, 184.0 + 36.0 * h_t[carve])
    rgb[carve, 2] = np.where(hot[carve], 164.0, 77.0 + 55.0 * h_t[carve])

    rgb_u8 = ecs.clamp_charcoal_warm_rgb(np.clip(np.round(rgb), 0, 255).astype(np.uint8))
    return rgb_u8, uv_weapon


def synthesize_diamond_ring_shockwave_rgba(size: int = 128) -> np.ndarray:
    """`Effect0` (`045cbbdc71b2716439d76425ba3a6e83:1` `BPLightningShockWave`, `128x128 RGBA32`): nötr bembeyaz-fildişi (`#FFFCE8`) Elmas-Halka Şok Dalgası."""
    nx, ny, rr, ang = _norm_grid(size, size)
    main_ring = np.exp(-0.5 * ((rr - 0.68) / 0.048) ** 2)
    inner_echo = np.exp(-0.5 * ((rr - 0.56) / 0.032) ** 2) * 0.42
    diamond = np.exp(-0.5 * ((rr - 0.68) / 0.075) ** 2) * np.exp(-0.5 * (((ang - 0.65) / 0.30) ** 2)) * 0.85
    micro_filaments = (np.cos(ang * 16.0) * 0.5 + 0.5) ** 4.0 * np.exp(-0.5 * ((rr - 0.72) / 0.08) ** 2) * 0.35

    env = np.clip(main_ring + inner_echo + diamond + micro_filaments, 0.0, 1.0)
    env *= np.clip((rr - 0.38) / 0.06, 0.0, 1.0) * np.clip((0.92 - rr) / 0.05, 0.0, 1.0)

    rgba = np.dstack([
        np.full((size, size), 255, dtype=np.uint8),
        np.full((size, size), 252, dtype=np.uint8),
        np.full((size, size), 232, dtype=np.uint8),
        np.clip(np.round(env * 255.0), 0, 255).astype(np.uint8),
    ])
    return _enforce_tight_border(sanitize_zero_forbidden_rgba(rgba), margin=3)


def synthesize_trebuchet_ingame_sprites_pma() -> dict[str, np.ndarray]:
    """
    `sa7:48` (`ingame` UIAtlas) içindeki 3 mancınık sprite dikdörtgeni için True PMA RGBA32 üretir:
      - `trebuchetAim` (`256x256`): kutusuz keskin elmas-halka nişangâh çemberi (`#FFFCE8 -> #FFD470`)
      - `trebuchetWave` (`128x128`): 3 kademeli korona şok halkası (`#FFFCE8 -> #FFD470 -> #FFB84D`)
      - `trebuchetWaveDot` (`30x30`): sönümlenen karbon-kor zemin krater izi
    """
    s_aim = 256
    nx, ny, rr, ang = _norm_grid(s_aim, s_aim)
    outer_ring = np.exp(-0.5 * ((rr - 0.78) / 0.024) ** 2)
    inner_ring = np.exp(-0.5 * ((rr - 0.54) / 0.018) ** 2) * 0.72
    cardinal = (
        np.exp(-0.5 * (nx / 0.016) ** 2) * ((np.abs(ny) >= 0.46) & (np.abs(ny) <= 0.86))
        + np.exp(-0.5 * (ny / 0.016) ** 2) * ((np.abs(nx) >= 0.46) & (np.abs(nx) <= 0.86))
    )
    diamond_flare = np.exp(-0.5 * ((rr - 0.78) / 0.05) ** 2) * (
        np.exp(-0.5 * (((ang - math.pi * 0.25) / 0.16) ** 2))
        + np.exp(-0.5 * (((ang + math.pi * 0.75) / 0.16) ** 2))
    ) * 0.75
    center_pip = np.exp(-0.5 * (rr / 0.035) ** 2) * 0.85

    aim_env = np.clip(outer_ring + inner_ring + cardinal * 0.88 + diamond_flare + center_pip, 0.0, 1.0)
    aim_env *= np.clip((0.92 - rr) / 0.05, 0.0, 1.0)
    aim_hot = np.clip(outer_ring + diamond_flare + center_pip, 0.0, 1.0)
    aim_st = np.dstack([
        np.full((s_aim, s_aim), 255, dtype=np.uint8),
        np.clip(np.round(212.0 + 40.0 * aim_hot), 0, 252).astype(np.uint8),
        np.clip(np.round(112.0 + 120.0 * (aim_hot ** 1.3)), 0, 232).astype(np.uint8),
        np.clip(np.round(aim_env * 248.0), 0, 255).astype(np.uint8),
    ])
    aim_pma = _enforce_tight_border(straight_to_true_pma(aim_st), margin=4, pma=True)

    s_wav = 128
    nx, ny, rr, ang = _norm_grid(s_wav, s_wav)
    w1 = np.exp(-0.5 * ((rr - 0.80) / 0.036) ** 2)
    w2 = np.exp(-0.5 * ((rr - 0.60) / 0.030) ** 2) * 0.78
    w3 = np.exp(-0.5 * ((rr - 0.40) / 0.024) ** 2) * 0.54
    wav_env = np.clip(w1 + w2 + w3, 0.0, 1.0) * np.clip((0.92 - rr) / 0.05, 0.0, 1.0)
    wav_st = np.dstack([
        np.full((s_wav, s_wav), 255, dtype=np.uint8),
        np.clip(np.round(196.0 + 56.0 * w1), 0, 252).astype(np.uint8),
        np.clip(np.round(92.0 + 140.0 * (w1 ** 1.3)), 0, 232).astype(np.uint8),
        np.clip(np.round(wav_env * 245.0), 0, 255).astype(np.uint8),
    ])
    wav_pma = _enforce_tight_border(straight_to_true_pma(wav_st), margin=3, pma=True)

    s_dot = 30
    nx, ny, rr, ang = _norm_grid(s_dot, s_dot)
    scorch_disc = np.clip((0.76 - rr) / 0.16, 0.0, 1.0)
    ember_cracks = np.exp(-0.5 * (rr / 0.38) ** 2) * (0.55 + 0.45 * np.cos(ang * 5.0) ** 2)
    dot_rgb = np.stack([
        34.0 + (255.0 - 34.0) * ember_cracks,
        35.0 + (196.0 - 35.0) * ember_cracks,
        38.0 + (96.0 - 38.0) * ember_cracks,
    ], axis=-1)
    dot_st = np.dstack([
        np.clip(np.round(dot_rgb), 0, 255).astype(np.uint8),
        np.clip(np.round(scorch_disc * 235.0), 0, 255).astype(np.uint8),
    ])
    dot_pma = _enforce_tight_border(straight_to_true_pma(dot_st), margin=2, pma=True)

    return {
        "trebuchetAim": aim_pma,
        "trebuchetWave": wav_pma,
        "trebuchetWaveDot": dot_pma,
    }


def synthesize_generic_vfx_rgba(
    w: int,
    h: int,
    style: str,
    seed_key: str,
) -> np.ndarray:
    """Kale büyüleri, 6 alan büyüsü, `VillageCatch` ve durum VFX dokularını sıkı alfa kırpmalı `RGBA32` üretir."""
    nx, ny, rr, ang = _norm_grid(h, w)
    rng = f1.seeded_rng(seed_key)
    noise = gaussian_filter(rng.random((h, w), dtype=np.float32), sigma=max(1.4, min(h, w) / 18.0))
    noise = (noise - noise.min()) / max(1e-5, float(noise.max() - noise.min()))

    if style == "corona_line":
        if w >= h:
            spine = np.exp(-0.5 * (ny / 0.24) ** 2)
            end_fade = np.clip(1.0 - (np.abs(nx) / 0.90) ** 2.2, 0.0, 1.0)
        else:
            spine = np.exp(-0.5 * (nx / 0.24) ** 2)
            end_fade = np.clip(1.0 - (np.abs(ny) / 0.90) ** 2.2, 0.0, 1.0)
        env = np.clip(spine * end_fade * (0.82 + 0.18 * noise), 0.0, 1.0)
        rgba = np.dstack([
            np.full((h, w), 255, dtype=np.uint8),
            np.full((h, w), 252, dtype=np.uint8),
            np.full((h, w), 232, dtype=np.uint8),
            np.clip(np.round(env * 255.0), 0, 255).astype(np.uint8),
        ])
        return _enforce_tight_border(sanitize_zero_forbidden_rgba(rgba), margin=2)

    if style == "lightbeam":
        beam = np.exp(-0.5 * (nx / 0.30) ** 2) * np.clip(1.0 - (np.abs(ny) / 0.92) ** 1.8, 0.0, 1.0)
        core = np.exp(-0.5 * (nx / 0.11) ** 2) * np.clip(1.0 - (np.abs(ny) / 0.88) ** 1.6, 0.0, 1.0)
        env = np.clip(0.75 * beam + 0.45 * core, 0.0, 1.0)
        rgba = np.dstack([
            np.full((h, w), 255, dtype=np.uint8),
            np.full((h, w), 252, dtype=np.uint8),
            np.clip(np.round(224.0 + 8.0 * core), 0, 232).astype(np.uint8),
            np.clip(np.round(env * 248.0), 0, 255).astype(np.uint8),
        ])
        return _enforce_tight_border(sanitize_zero_forbidden_rgba(rgba), margin=2)

    if style == "rune_halfcircle":
        ring1 = np.exp(-0.5 * ((rr - 0.72) / 0.055) ** 2)
        ring2 = np.exp(-0.5 * ((rr - 0.54) / 0.038) ** 2) * 0.68
        half_gate = np.clip((-ny + 0.12) / 0.22, 0.0, 1.0)
        ticks = (np.cos(ang * 12.0) * 0.5 + 0.5) ** 5.0 * np.exp(-0.5 * ((rr - 0.64) / 0.09) ** 2) * 0.55
        env = np.clip((ring1 + ring2 + ticks) * half_gate, 0.0, 1.0) * np.clip((0.90 - rr) / 0.06, 0.0, 1.0)
        rgba = np.dstack([
            np.full((h, w), 255, dtype=np.uint8),
            np.full((h, w), 250, dtype=np.uint8),
            np.full((h, w), 228, dtype=np.uint8),
            np.clip(np.round(env * 252.0), 0, 255).astype(np.uint8),
        ])
        return _enforce_tight_border(sanitize_zero_forbidden_rgba(rgba), margin=2)

    if style == "diamond_star":
        ax = np.abs(nx)
        ay = np.abs(ny)
        cross = np.exp(-0.5 * (ax / 0.085) ** 2) * np.exp(-0.5 * (ay / 0.52) ** 2) + np.exp(-0.5 * (ay / 0.085) ** 2) * np.exp(-0.5 * (ax / 0.52) ** 2)
        diag = (
            np.exp(-0.5 * ((nx - ny) / 0.09) ** 2) * np.exp(-0.5 * ((nx + ny) / 0.36) ** 2)
            + np.exp(-0.5 * ((nx + ny) / 0.09) ** 2) * np.exp(-0.5 * ((nx - ny) / 0.36) ** 2)
        ) * 0.42
        core = np.exp(-0.5 * (rr / 0.18) ** 2)
        ring = np.exp(-0.5 * ((rr - 0.34) / 0.045) ** 2) * 0.48
        env = np.clip(cross + diag + core + ring, 0.0, 1.0) * np.clip((0.90 - rr) / 0.06, 0.0, 1.0)
        hot = np.clip(core + 0.5 * cross, 0.0, 1.0)
        rgba = np.dstack([
            np.full((h, w), 255, dtype=np.uint8),
            np.clip(np.round(224.0 + 28.0 * hot), 0, 252).astype(np.uint8),
            np.clip(np.round(148.0 + 84.0 * hot), 0, 232).astype(np.uint8),
            np.clip(np.round(env * 255.0), 0, 255).astype(np.uint8),
        ])
        return _enforce_tight_border(sanitize_zero_forbidden_rgba(rgba), margin=2)

    if style == "ember_mote":
        if w == 2 * h:
            left = synthesize_generic_vfx_rgba(h, h, "ember_mote", seed_key + "_f0")
            right = synthesize_generic_vfx_rgba(h, h, "diamond_star", seed_key + "_f1")
            return np.concatenate([left, right], axis=1)
        m1 = np.exp(-0.5 * (((nx + 0.08) / 0.22) ** 2 + ((ny - 0.04) / 0.28) ** 2))
        m2 = np.exp(-0.5 * (((nx - 0.24) / 0.13) ** 2 + ((ny + 0.22) / 0.15) ** 2)) * 0.72
        m3 = np.exp(-0.5 * (((nx + 0.22) / 0.11) ** 2 + ((ny - 0.25) / 0.13) ** 2)) * 0.62
        env = np.clip(m1 + m2 + m3, 0.0, 1.0) * np.clip((0.88 - rr) / 0.07, 0.0, 1.0)
        hot = np.clip(m1 * 1.1, 0.0, 1.0)
        rgba = np.dstack([
            np.full((h, w), 255, dtype=np.uint8),
            np.clip(np.round(212.0 + 40.0 * hot), 0, 252).astype(np.uint8),
            np.clip(np.round(112.0 + 120.0 * (hot ** 1.3)), 0, 232).astype(np.uint8),
            np.clip(np.round(env * 252.0), 0, 255).astype(np.uint8),
        ])
        return _enforce_tight_border(sanitize_zero_forbidden_rgba(rgba), margin=2)

    if style == "ember_streak":
        streak = np.exp(-0.5 * (ny / np.maximum(0.06, 0.18 * (1.0 - 0.45 * nx))) ** 2) * np.clip(1.0 - (np.abs(nx) / 0.88) ** 1.8, 0.0, 1.0)
        head = np.exp(-0.5 * (((nx - 0.28) / 0.20) ** 2 + (ny / 0.14) ** 2))
        env = np.clip(streak * 0.85 + head * 0.95, 0.0, 1.0)
        rgba = np.dstack([
            np.full((h, w), 255, dtype=np.uint8),
            np.clip(np.round(192.0 + 60.0 * head), 0, 252).astype(np.uint8),
            np.clip(np.round(88.0 + 144.0 * (head ** 1.3)), 0, 232).astype(np.uint8),
            np.clip(np.round(env * 252.0), 0, 255).astype(np.uint8),
        ])
        return _enforce_tight_border(sanitize_zero_forbidden_rgba(rgba), margin=2)

    if style == "ember_column":
        rw = np.maximum(0.0, rr + 0.16 * (noise - 0.5))
        cloud = np.clip(1.0 - (rw / 0.78) ** 1.7, 0.0, 1.0) * (0.65 + 0.35 * noise)
        core = np.exp(-0.5 * (rw / 0.34) ** 2)
        env = cloud * np.clip((0.89 - rr) / 0.07, 0.0, 1.0)
        rgba = np.dstack([
            np.clip(np.round(48.0 + 207.0 * np.clip(core + 0.45 * noise, 0.0, 1.0)), 0, 255).astype(np.uint8),
            np.clip(np.round(38.0 + 204.0 * np.clip(core * 0.95 + 0.28 * noise, 0.0, 1.0)), 0, 252).astype(np.uint8),
            np.clip(np.round(32.0 + 184.0 * (core ** 1.45)), 0, 232).astype(np.uint8),
            np.clip(np.round(env * 244.0), 0, 255).astype(np.uint8),
        ])
        return _enforce_tight_border(sanitize_zero_forbidden_rgba(rgba), margin=2)

    if style == "obsidian_crater":
        fiss = _sharp_fissure_map(h, w, seed_key + "_fiss")
        disc = np.clip((0.82 - (rr + 0.10 * (noise - 0.5))) / 0.12, 0.0, 1.0) * np.clip((0.90 - rr) / 0.06, 0.0, 1.0)
        q_c = float(np.quantile(fiss, 0.68))
        cr = (fiss >= q_c) & (rr <= 0.76)
        ht = np.clip((fiss - q_c) / max(1e-4, float(fiss.max()) - q_c), 0.0, 1.0)
        r_ch = np.where(cr, 255.0, 26.0 + 22.0 * noise)
        g_ch = np.where(cr, 184.0 + 64.0 * ht, 24.0 + 20.0 * noise)
        b_ch = np.where(cr, 77.0 + 135.0 * (ht ** 1.3), 25.0 + 20.0 * noise)
        a_ch = np.where(cr, disc * 248.0, disc * 196.0)
        rgba = np.dstack([
            np.clip(np.round(r_ch), 0, 255).astype(np.uint8),
            np.clip(np.round(g_ch), 0, 255).astype(np.uint8),
            np.clip(np.round(b_ch), 0, 255).astype(np.uint8),
            np.clip(np.round(a_ch), 0, 255).astype(np.uint8),
        ])
        return _enforce_tight_border(sanitize_zero_forbidden_rgba(rgba), margin=2)

    if style == "charcoal_dust":
        rw = np.maximum(0.0, rr + 0.18 * (noise - 0.5))
        env = np.clip(1.0 - (rw / 0.78) ** 1.75, 0.0, 1.0) * (0.60 + 0.40 * noise) * np.clip((0.89 - rr) / 0.07, 0.0, 1.0)
        lum = 44.0 + 78.0 * noise
        rgba = np.dstack([
            np.clip(np.round(lum * 0.97), 0, 255).astype(np.uint8),
            np.clip(np.round(lum * 0.99), 0, 255).astype(np.uint8),
            np.clip(np.round(lum * 1.02), 0, 255).astype(np.uint8),
            np.clip(np.round(env * 224.0), 0, 255).astype(np.uint8),
        ])
        return _enforce_tight_border(sanitize_zero_forbidden_rgba(rgba), margin=2)

    if style == "silver_frost_tar":
        lobes = 0.12 * np.cos(ang * 6.0 + 0.4)
        rw = rr + lobes * np.clip(rr / 0.5, 0.0, 1.0) + 0.14 * (noise - 0.5)
        tar_body = np.clip((0.76 - rw) / 0.14, 0.0, 1.0) * np.clip((0.89 - rr) / 0.06, 0.0, 1.0)
        frost_ridge = np.exp(-0.5 * ((rw - 0.36) / 0.16) ** 2) * np.clip((noise - 0.32) / 0.55, 0.0, 1.0)
        frost_core = np.exp(-0.5 * (rr / 0.20) ** 2) * 0.75
        f_mix = np.clip(frost_ridge + frost_core, 0.0, 1.0)
        r_ch = 46.0 + (208.0 - 46.0) * f_mix
        g_ch = 48.0 + (214.0 - 48.0) * f_mix
        b_ch = 51.0 + (222.0 - 51.0) * f_mix
        rgba = np.dstack([
            np.clip(np.round(r_ch), 0, 255).astype(np.uint8),
            np.clip(np.round(g_ch), 0, 255).astype(np.uint8),
            np.clip(np.round(b_ch), 0, 255).astype(np.uint8),
            np.clip(np.round(tar_body * 238.0), 0, 255).astype(np.uint8),
        ])
        return _enforce_tight_border(sanitize_zero_forbidden_rgba(rgba), margin=2)

    if style == "ice_quartz":
        f1_field = _sharp_fissure_map(h, w, seed_key + "_facetA")
        f2_field = _sharp_fissure_map(h, w, seed_key + "_facetB")
        facets = np.abs(f1_field - f2_field)
        facets = (facets - facets.min()) / max(1e-5, float(facets.max() - facets.min()))
        ridges = np.power(np.clip(f1_field, 0.0, 1.0), 3.0)
        t_q = np.clip(0.55 * facets + 0.45 * ridges, 0.0, 1.0)

        r_ch = 114.0 + (212.0 - 114.0) * t_q
        g_ch = 119.0 + (222.0 - 119.0) * t_q
        b_ch = 126.0 + (230.0 - 126.0) * t_q
        a_ch = 148.0 + 92.0 * ridges
        rgba = np.dstack([
            np.clip(np.round(r_ch), 0, 255).astype(np.uint8),
            np.clip(np.round(g_ch), 0, 255).astype(np.uint8),
            np.clip(np.round(b_ch), 0, 255).astype(np.uint8),
            np.clip(np.round(a_ch), 0, 255).astype(np.uint8),
        ])
        return sanitize_zero_forbidden_rgba(rgba, enforce_pma=False, zero_rgb_on_zero_alpha=False)

    raise ValueError(f"Bilinmeyen VFX stili: {style}")


# -----------------------------------------------------------------------------
# Materyal, ParticleSystem, ParticleAnimator, Emitter & UITweener Yamaları
# -----------------------------------------------------------------------------
def make_particle_mat_tt(
    tmpl_mat_tt: dict,
    name: str,
    shader_fid: int,
    shader_pid: int,
    tex_fid: int,
    tex_pid: int,
    scale: tuple[float, float] = (1.0, 1.0),
    offset: tuple[float, float] = (0.0, 0.0),
    tint_rgba: tuple[float, float, float, float] | None = None,
    color_rgba: tuple[float, float, float, float] | None = None,
) -> dict:
    mt = copy.deepcopy(tmpl_mat_tt)
    mt["m_Name"] = name
    mt["m_Shader"] = {"m_FileID": int(shader_fid), "m_PathID": int(shader_pid)}
    mt["m_ShaderKeywords"] = []
    mt["m_SavedProperties"]["m_TexEnvs"] = [
        (
            {"name": "_MainTex"},
            {
                "m_Texture": {"m_FileID": int(tex_fid), "m_PathID": int(tex_pid)},
                "m_Scale": {"x": float(scale[0]), "y": float(scale[1])},
                "m_Offset": {"x": float(offset[0]), "y": float(offset[1])},
            },
        )
    ]
    colors = []
    if tint_rgba is not None:
        colors.append(
            (
                {"name": "_TintColor"},
                {"r": float(tint_rgba[0]), "g": float(tint_rgba[1]), "b": float(tint_rgba[2]), "a": float(tint_rgba[3])},
            )
        )
    if color_rgba is not None:
        colors.append(
            (
                {"name": "_Color"},
                {"r": float(color_rgba[0]), "g": float(color_rgba[1]), "b": float(color_rgba[2]), "a": float(color_rgba[3])},
            )
        )
    mt["m_SavedProperties"]["m_Colors"] = colors
    return mt


def make_illumin_mat_tt(
    tmpl_mat_tt: dict,
    name: str,
    shader_fid: int,
    shader_pid: int,
    tex_fid: int,
    tex_pid: int,
    color_rgba: tuple[float, float, float, float] = (1.0, 1.0, 1.0, 1.0),
    include_illum: bool = True,
) -> dict:
    mt = copy.deepcopy(tmpl_mat_tt)
    mt["m_Name"] = name
    mt["m_Shader"] = {"m_FileID": int(shader_fid), "m_PathID": int(shader_pid)}
    mt["m_ShaderKeywords"] = []
    tex_envs = [
        (
            {"name": "_MainTex"},
            {
                "m_Texture": {"m_FileID": int(tex_fid), "m_PathID": int(tex_pid)},
                "m_Scale": {"x": 1.0, "y": 1.0},
                "m_Offset": {"x": 0.0, "y": 0.0},
            },
        )
    ]
    if include_illum:
        tex_envs.append(
            (
                {"name": "_Illum"},
                {
                    "m_Texture": {"m_FileID": int(tex_fid), "m_PathID": int(tex_pid)},
                    "m_Scale": {"x": 1.0, "y": 1.0},
                    "m_Offset": {"x": 0.0, "y": 0.0},
                },
            )
        )
    mt["m_SavedProperties"]["m_TexEnvs"] = tex_envs
    mt["m_SavedProperties"]["m_Colors"] = [
        (
            {"name": "_Color"},
            {"r": float(color_rgba[0]), "g": float(color_rgba[1]), "b": float(color_rgba[2]), "a": float(color_rgba[3])},
        )
    ]
    return mt


def _sanitize_minmax_gradient(grad: dict, target_rgb: tuple[int, int, int], second_rgb: tuple[int, int, int] | None = None) -> None:
    sec = second_rgb if second_rgb is not None else target_rgb
    for ck, rgb_sel in (("maxColor", target_rgb), ("minColor", sec)):
        if ck in grad and isinstance(grad[ck], dict) and "rgba" in grad[ck]:
            _, _, _, a = unpack_rgba32_u32(grad[ck]["rgba"])
            grad[ck]["rgba"] = pack_rgba32_u32(rgb_sel[0], rgb_sel[1], rgb_sel[2], a if a > 0 else 255)
    for gname in ("maxGradient", "minGradient"):
        if gname in grad and isinstance(grad[gname], dict):
            gdict = grad[gname]
            n_ck = max(2, int(gdict.get("m_NumColorKeys", 2)))
            for ki in range(8):
                kname = f"key{ki}"
                if kname in gdict and isinstance(gdict[kname], dict) and "rgba" in gdict[kname]:
                    r0, g0, b0, a0 = unpack_rgba32_u32(gdict[kname]["rgba"])
                    if ki < n_ck or (r0 | g0 | b0) != 0:
                        t_i = ki / max(1, n_ck - 1)
                        rr = round(target_rgb[0] * (1.0 - t_i) + sec[0] * t_i)
                        gg = round(target_rgb[1] * (1.0 - t_i) + sec[1] * t_i)
                        bb = round(target_rgb[2] * (1.0 - t_i) + sec[2] * t_i)
                        gdict[kname]["rgba"] = pack_rgba32_u32(rr, gg, bb, a0)


def patch_particle_system_tt(
    tt: dict,
    primary_rgba: tuple[int, int, int, int],
    secondary_rgb: tuple[int, int, int] | None = None,
    max_particles: int | None = None,
) -> dict:
    sec = secondary_rgb if secondary_rgb is not None else primary_rgba[:3]
    init = tt["InitialModule"]
    sc = init["startColor"]
    _sanitize_minmax_gradient(sc, primary_rgba[:3], sec)
    sc["maxColor"]["rgba"] = pack_rgba32_u32(*primary_rgba)
    sc["minColor"]["rgba"] = pack_rgba32_u32(sec[0], sec[1], sec[2], primary_rgba[3])

    if max_particles is not None:
        init["maxNumParticles"] = int(max_particles)

    for mod_name in ("ColorModule", "ColorBySpeedModule"):
        if mod_name in tt and isinstance(tt[mod_name], dict) and "gradient" in tt[mod_name]:
            _sanitize_minmax_gradient(tt[mod_name]["gradient"], primary_rgba[:3], sec)
    return tt


def patch_particle_animator_ramp(tt: dict, ramp_5_rgb: list[tuple[int, int, int]], default_alphas: tuple[int, ...] = (0, 230, 200, 110, 0)) -> dict:
    for i in range(5):
        k = f"colorAnimation[{i}]"
        if k in tt:
            _, _, _, orig_a = unpack_rgba32_u32(tt[k]["rgba"])
            use_a = default_alphas[i] if (i in (1, 2, 3) and orig_a == 0) else orig_a
            rgb = ramp_5_rgb[i]
            tt[k]["rgba"] = pack_rgba32_u32(rgb[0], rgb[1], rgb[2], use_a)
    return tt


def cap_ellipsoid_emitter_budget(tt: dict, max_per_instance: float = 10.5) -> dict:
    max_e = float(tt.get("maxEmission", 10.0))
    min_e = float(tt.get("minEmission", max_e))
    max_en = float(tt.get("maxEnergy", 1.0))
    min_en = float(tt.get("minEnergy", max_en))

    if max_en > 1.6:
        scale_en = 1.4 / max_en
        max_en = 1.4
        min_en = max(0.45, min_en * scale_en)
        tt["maxEnergy"] = float(max_en)
        tt["minEnergy"] = float(min_en)

    if max_e * max_en > max_per_instance:
        new_max_e = max(1.0, round(max_per_instance / max(0.25, max_en), 2))
        ratio = new_max_e / max(1e-4, max_e)
        tt["maxEmission"] = float(new_max_e)
        tt["minEmission"] = float(max(1.0, round(min_e * ratio, 2)))
    return tt


def patch_tween_color_raw(
    raw: bytes,
    from_rgba: tuple[float, float, float, float],
    to_rgba: tuple[float, float, float, float],
    duration: float | None = None,
) -> bytes:
    assert len(raw) == 144, f"Beklenmeyen TweenColor boyutu: {len(raw)} (144 beklendi)"
    buf = bytearray(raw)
    if duration is not None:
        struct.pack_into("<f", buf, 88, float(duration))
    struct.pack_into("<4f", buf, 112, *[float(x) for x in from_rgba])
    struct.pack_into("<4f", buf, 128, *[float(x) for x in to_rgba])
    return bytes(buf)


def patch_uiwidget_color_raw(raw: bytes, rgba: tuple[float, float, float, float]) -> bytes:
    buf = bytearray(raw)
    for cand_off in (40, 32):
        if cand_off + 16 <= len(buf):
            r0, g0, b0, a0 = struct.unpack_from("<4f", buf, cand_off)
            if 0.0 <= r0 <= 1.001 and 0.0 <= g0 <= 1.001 and 0.0 <= b0 <= 1.001 and 0.1 <= a0 <= 1.001:
                struct.pack_into("<4f", buf, cand_off, *[float(x) for x in rgba])
                break
    return bytes(buf)


# -----------------------------------------------------------------------------
# Ana Uygulama Giriş Noktası (`LİDER-0` Dalga 2 API'si)
# -----------------------------------------------------------------------------
def apply_vfx_bullets_trebuchet(
    obb_data: Path,
    apk_data: Path,
    vanilla: VanillaArchiveReader,
) -> dict[str, Any]:
    """
    Faz 4 UZM-C dönüşümlerinin tamamını canlı `obb_data` ve `apk_data` dizinlerine uygular.
    Hem kök dizin (`_build/obb_merged`) hem de doğrudan `assets/bin/Data` alt dizini kabul edilir.
    """
    obb_dir = (obb_data / "assets/bin/Data") if (obb_data / "assets/bin/Data").is_dir() else obb_data
    apk_dir = (apk_data / "assets/bin/Data") if (apk_data / "assets/bin/Data").is_dir() else apk_data

    assert (obb_dir / "sharedassets9.assets").is_file(), f"sharedassets9.assets bulunamadı: {obb_dir}"
    assert (apk_dir / "mainData").is_file(), f"mainData bulunamadı: {apk_dir}"

    env_cache: dict[tuple[str, str], tuple[Any, Any, Path]] = {}
    dirty_containers: set[tuple[str, str]] = set()

    def load_live_sf(domain: str, fn: str) -> Any:
        key = (domain, fn)
        if key not in env_cache:
            base = obb_dir if domain == "OBB" else apk_dir
            fpath = base / fn
            assert fpath.is_file(), f"Canlı konteyner eksik: {fpath}"
            env = UnityPy.load(fpath.read_bytes())
            sf = list(env.files.values())[0]
            env_cache[key] = (env, sf, fpath)
        return env_cache[key][1]

    def mark_dirty(domain: str, fn: str) -> None:
        dirty_containers.add((domain, fn))

    sf_tbt = load_live_sf("OBB", "df8d5e5e5affc449f9ca5955696fe037")
    tmpl_ext_sa9 = copy.deepcopy(sf_tbt.externals[0])
    assert tmpl_ext_sa9.path.split("/")[-1] == "sharedassets9.assets"

    sf_sa9 = load_live_sf("OBB", "sharedassets9.assets")
    fid_sa4_in_sa9 = ensure_external_fid(sf_sa9, "sharedassets4.assets")
    fid_illum_in_sa9 = ensure_external_fid(sf_sa9, ILLUMIN_DIFFUSE_CONTAINER)
    tmpl_ext_sa4 = copy.deepcopy(sf_sa9.externals[fid_sa4_in_sa9 - 1])

    protected_sa9_before = {
        pid: sf_sa9.objects[pid].get_raw_data()
        for pid in sf_sa9.objects
        if pid in FORBIDDEN_SA9_PIDS
    }

    updated_textures_log: dict[str, dict[str, Any]] = {}
    updated_prefabs_count = 0
    updated_materials_count = 0

    def record_tex_write(domain: str, fn: str, pid: int, arr_td: np.ndarray, fmt: TextureFormat, name: str | None = None) -> None:
        sf = load_live_sf(domain, fn)
        tt = write_tex2d(sf.objects[pid], arr_td, fmt=fmt, name=name)
        mark_dirty(domain, fn)
        dec = ecs.decode_unity_tex2d_rgba_topdown(tt)
        hsv = measure_strict_vfx_hsv(dec)
        updated_textures_log[f"{fn}:{pid}"] = {
            "name": tt["m_Name"],
            "size": f"{tt['m_Width']}x{tt['m_Height']}",
            "format": int(fmt),
            "is_readable": bool(tt["m_IsReadable"]),
            **hsv,
        }

    # =========================================================================
    # BÖLÜM 1: Mancınık (`Trebuchet` — `sa9:15` Mat & `sa9:17` Tex `Catapult`)
    #          + `sa9:580..588` Yeni Aura/Mermi/Mancınık Nesneleri
    # =========================================================================
    catapult_rgba, catapult_stats = synthesize_catapult_trebuchet_rgba(obb_dir, vanilla)
    record_tex_write("OBB", "sharedassets9.assets", 17, catapult_rgba, fmt=TextureFormat.RGBA32, name="Catapult")

    tmpl_mat_sa9_tt = sf_sa9.objects[15].read_typetree()
    cat_mat_tt = make_illumin_mat_tt(
        tmpl_mat_sa9_tt,
        name="Catapult",
        shader_fid=fid_illum_in_sa9,
        shader_pid=ILLUMIN_DIFFUSE_PID,
        tex_fid=0,
        tex_pid=17,
        color_rgba=(1.0, 1.0, 1.0, 1.0),
        include_illum=True,
    )
    sf_sa9.objects[15].save_typetree(cat_mat_tt)
    updated_materials_count += 1

    # `PID 580`: EclipseAuraAtlas (256x256 RGBA32, m_IsReadable=False)
    aura_atlas_rgba, aura_stats = synthesize_eclipse_aura_atlas_rgba()
    tmpl_tex_sa9 = sf_sa9.objects[17]
    clone_object_in_sf(sf_sa9, tmpl_tex_sa9, PID_ECLIPSE_AURA_ATLAS, tmpl_tex_sa9.read_typetree())
    record_tex_write(
        "OBB",
        "sharedassets9.assets",
        PID_ECLIPSE_AURA_ATLAS,
        aura_atlas_rgba,
        fmt=TextureFormat.RGBA32,
        name="EclipseAuraAtlas",
    )

    # `PID 581..584`: 4 Aura & EclipseCrown Materyali
    aura_mat_specs = [
        (
            PID_AURA_SPEED_MAT,
            "AuraSpeedMat",
            17,
            (0.5, 0.5),
            (0.0, 0.5),
            (0.95, 0.82, 0.52, 0.85),
            "materials/units/auraspeedmat",
        ),
        (
            PID_AURA_DAMAGE_MAT,
            "AuraDamageMat",
            17,
            (0.5, 0.5),
            (0.5, 0.5),
            (1.0, 0.72, 0.35, 0.88),
            "materials/units/auradamagemat",
        ),
        (
            PID_AURA_SHIELD_MAT,
            "AuraShieldMat",
            16,
            (0.5, 0.5),
            (0.0, 0.0),
            None,
            "materials/units/aurashieldmat",
        ),
        (
            PID_ECLIPSE_CROWN_MAT,
            "EclipseCrownMat",
            16,
            (0.5, 0.5),
            (0.5, 0.0),
            None,
            "materials/buildings/eclipsecrownmat",
        ),
    ]
    for m_pid, m_name, sh_pid, m_scale, m_off, m_tint, _ in aura_mat_specs:
        m_tt = make_particle_mat_tt(
            tmpl_mat_sa9_tt,
            name=m_name,
            shader_fid=fid_sa4_in_sa9,
            shader_pid=sh_pid,
            tex_fid=0,
            tex_pid=PID_ECLIPSE_AURA_ATLAS,
            scale=m_scale,
            offset=m_off,
            tint_rgba=m_tint,
        )
        clone_object_in_sf(sf_sa9, sf_sa9.objects[15], m_pid, m_tt)
        updated_materials_count += 1

    # `PID 585`: FireballCoreSurface (64x64 RGBA32)
    fb_surface_rgba = synthesize_fireball_core_surface_rgba(64)
    clone_object_in_sf(sf_sa9, tmpl_tex_sa9, PID_FIREBALL_CORE_TEX, tmpl_tex_sa9.read_typetree())
    record_tex_write(
        "OBB",
        "sharedassets9.assets",
        PID_FIREBALL_CORE_TEX,
        fb_surface_rgba,
        fmt=TextureFormat.RGBA32,
        name="FireballCoreSurface",
    )

    # `PID 586` (`InjunsBulletTex`, `256x256 ETC_RGB4`) & `PID 587` (`InjunsBulletMat`)
    injuns_bullet_rgb, uv_injuns_weapon = synthesize_injuns_bullet_etc_rgb(obb_dir, vanilla)
    clone_object_in_sf(sf_sa9, tmpl_tex_sa9, PID_INJUNS_BULLET_TEX, tmpl_tex_sa9.read_typetree())
    record_tex_write(
        "OBB",
        "sharedassets9.assets",
        PID_INJUNS_BULLET_TEX,
        injuns_bullet_rgb,
        fmt=TextureFormat.ETC_RGB4,
        name="InjunsBulletTex",
    )
    injuns_bmat_tt = make_illumin_mat_tt(
        tmpl_mat_sa9_tt,
        name="InjunsBulletMat",
        shader_fid=0,
        shader_pid=112,
        tex_fid=0,
        tex_pid=PID_INJUNS_BULLET_TEX,
        color_rgba=(1.0, 1.0, 1.0, 1.0),
        include_illum=False,
    )
    clone_object_in_sf(sf_sa9, sf_sa9.objects[15], PID_INJUNS_BULLET_MAT, injuns_bmat_tt)
    updated_materials_count += 1

    # `PID 588` (`TrebuchetTempMat`, `Mobile-VertexLit` `sa9:112`)
    treb_temp_mat_tt = make_illumin_mat_tt(
        tmpl_mat_sa9_tt,
        name="TrebuchetTempMat",
        shader_fid=0,
        shader_pid=112,
        tex_fid=0,
        tex_pid=17,
        color_rgba=(0.32, 0.30, 0.29, 1.0),
        include_illum=False,
    )
    clone_object_in_sf(sf_sa9, sf_sa9.objects[15], PID_TREBUCHET_TEMP_MAT, treb_temp_mat_tt)
    updated_materials_count += 1

    # `PID 598` (`EclipseCrownTexP2`, `128x128 RGBA32` True PMA) & `PID 599` (`EclipseCrownMatP2`, `sa4:16`)
    crown_p2_rgba, crown_p2_stats = synthesize_eclipse_crown_p2_pma(128)
    clone_object_in_sf(sf_sa9, tmpl_tex_sa9, PID_ECLIPSE_CROWN_TEX_P2, tmpl_tex_sa9.read_typetree())
    record_tex_write(
        "OBB",
        "sharedassets9.assets",
        PID_ECLIPSE_CROWN_TEX_P2,
        crown_p2_rgba,
        fmt=TextureFormat.RGBA32,
        name="EclipseCrownTexP2",
    )
    crown_p2_mat_tt = make_particle_mat_tt(
        tmpl_mat_sa9_tt,
        name="EclipseCrownMatP2",
        shader_fid=fid_sa4_in_sa9,
        shader_pid=16,
        tex_fid=0,
        tex_pid=PID_ECLIPSE_CROWN_TEX_P2,
        scale=(1.0, 1.0),
        offset=(0.0, 0.0),
        tint_rgba=None,
    )
    clone_object_in_sf(sf_sa9, sf_sa9.objects[15], PID_ECLIPSE_CROWN_MAT_P2, crown_p2_mat_tt)
    updated_materials_count += 1

    # `PID 600` (`EclipseAuraAtlasP2`, `256x256 RGBA32`) & `PID 601..603` (3 Statik Düşman Aura Materyali)
    aura_atlas_p2_rgba, aura_p2_stats = synthesize_eclipse_aura_atlas_p2_rgba()
    clone_object_in_sf(sf_sa9, tmpl_tex_sa9, PID_ECLIPSE_AURA_ATLAS_P2, tmpl_tex_sa9.read_typetree())
    record_tex_write(
        "OBB",
        "sharedassets9.assets",
        PID_ECLIPSE_AURA_ATLAS_P2,
        aura_atlas_p2_rgba,
        fmt=TextureFormat.RGBA32,
        name="EclipseAuraAtlasP2",
    )
    aura_p2_mat_specs = [
        (
            PID_AURA_SPEED_MAT_P2,
            "AuraSpeedMatP2",
            17,
            (0.5, 0.5),
            (0.0, 0.5),
            "materials/units/auraspeedmatp2",
        ),
        (
            PID_AURA_DAMAGE_MAT_P2,
            "AuraDamageMatP2",
            17,
            (0.5, 0.5),
            (0.5, 0.5),
            "materials/units/auradamagematp2",
        ),
        (
            PID_AURA_SHIELD_MAT_P2,
            "AuraShieldMatP2",
            16,
            (0.5, 0.5),
            (0.0, 0.0),
            "materials/units/aurashieldmatp2",
        ),
    ]
    for m_pid, m_name, sh_pid, m_scale, m_off, _ in aura_p2_mat_specs:
        m_tt = make_particle_mat_tt(
            tmpl_mat_sa9_tt,
            name=m_name,
            shader_fid=fid_sa4_in_sa9,
            shader_pid=sh_pid,
            tex_fid=0,
            tex_pid=PID_ECLIPSE_AURA_ATLAS_P2,
            scale=m_scale,
            offset=m_off,
            tint_rgba=None,
        )
        clone_object_in_sf(sf_sa9, sf_sa9.objects[15], m_pid, m_tt)
        updated_materials_count += 1
    mark_dirty("OBB", "sharedassets9.assets")

    # =========================================================================
    # BÖLÜM 2: `mainData` `ResourceManager` Kayıtları (8 Lowercase Anahtar — P1 + P2)
    # =========================================================================
    sf_md = load_live_sf("APK", "mainData")
    fid_sa9_in_md = ensure_external_fid(sf_md, "sharedassets9.assets", tmpl_ext_sa9)
    fid_sa4_in_md = ensure_external_fid(sf_md, "sharedassets4.assets", tmpl_ext_sa4)

    rm_obj = None
    for o in sf_md.objects.values():
        if o.type.name == "ResourceManager":
            rm_obj = o
            break
    assert rm_obj is not None, "mainData içinde ResourceManager bulunamadı!"

    rm_tt = rm_obj.read_typetree()
    new_rm_keys = {
        "materials/units/auraspeedmat": (PID_AURA_SPEED_MAT, [(fid_sa9_in_md, PID_ECLIPSE_AURA_ATLAS), (fid_sa4_in_md, 17)]),
        "materials/units/auradamagemat": (PID_AURA_DAMAGE_MAT, [(fid_sa9_in_md, PID_ECLIPSE_AURA_ATLAS), (fid_sa4_in_md, 17)]),
        "materials/units/aurashieldmat": (PID_AURA_SHIELD_MAT, [(fid_sa9_in_md, PID_ECLIPSE_AURA_ATLAS), (fid_sa4_in_md, 16)]),
        "materials/buildings/eclipsecrownmat": (PID_ECLIPSE_CROWN_MAT, [(fid_sa9_in_md, PID_ECLIPSE_AURA_ATLAS), (fid_sa4_in_md, 16)]),
        "materials/buildings/eclipsecrownmatp2": (PID_ECLIPSE_CROWN_MAT_P2, [(fid_sa9_in_md, PID_ECLIPSE_CROWN_TEX_P2), (fid_sa4_in_md, 16)]),
        "materials/units/auraspeedmatp2": (PID_AURA_SPEED_MAT_P2, [(fid_sa9_in_md, PID_ECLIPSE_AURA_ATLAS_P2), (fid_sa4_in_md, 17)]),
        "materials/units/auradamagematp2": (PID_AURA_DAMAGE_MAT_P2, [(fid_sa9_in_md, PID_ECLIPSE_AURA_ATLAS_P2), (fid_sa4_in_md, 17)]),
        "materials/units/aurashieldmatp2": (PID_AURA_SHIELD_MAT_P2, [(fid_sa9_in_md, PID_ECLIPSE_AURA_ATLAS_P2), (fid_sa4_in_md, 16)]),
    }
    owned_mat_ptrs = {(fid_sa9_in_md, mpid) for mpid, _ in new_rm_keys.values()}
    rm_tt["m_Container"] = [(k, v) for k, v in rm_tt["m_Container"] if k not in new_rm_keys]
    rm_tt["m_DependentAssets"] = [
        d
        for d in rm_tt["m_DependentAssets"]
        if (int(d["m_Object"]["m_FileID"]), int(d["m_Object"]["m_PathID"])) not in owned_mat_ptrs
    ]
    for rk, (mpid, deps) in sorted(new_rm_keys.items()):
        ptr = {"m_FileID": fid_sa9_in_md, "m_PathID": mpid}
        rm_tt["m_Container"].append((rk, ptr))
        rm_tt["m_DependentAssets"].append({
            "m_Object": ptr,
            "m_Dependencies": [{"m_FileID": df, "m_PathID": dp} for df, dp in deps],
        })
    rm_tt["m_Container"].sort(key=lambda item: item[0])
    rm_obj.save_typetree(rm_tt)
    mark_dirty("APK", "mainData")

    # =========================================================================
    # BÖLÜM 3: 23 Mermi Prefabı, Materyalleri, Dokuları ve `ingame` Nişangâhları
    # =========================================================================
    sf_inj_tex = load_live_sf("OBB", "7347281094ac99342a97b44526643f3d")
    inj_tt_cur = sf_inj_tex.objects[1].read_typetree()
    if int(inj_tt_cur["m_TextureFormat"]) == int(TextureFormat.RGBA32):
        cur_rgba = ecs.decode_unity_tex2d_rgba_topdown(inj_tt_cur)
        if np.any(uv_injuns_weapon):
            fiss_w = _sharp_fissure_map(256, 256, "injuns_shared_weapon_vein_v4", m_all=uv_injuns_weapon, m_weap=uv_injuns_weapon)
            qw = float(np.quantile(fiss_w[uv_injuns_weapon], 0.78))
            vein = uv_injuns_weapon & (fiss_w >= qw)
            cur_rgba[vein, 0] = 255
            cur_rgba[vein, 1] = 184
            cur_rgba[vein, 2] = 77
            cur_rgba[vein, 3] = 210
            w_hi = uv_injuns_weapon & (cur_rgba[..., 3] >= 128) & (~vein)
            cur_rgba[w_hi, 3] = 0
        cur_rgba[..., 3] = _prevent_9x9_solid_alpha_blocks(cur_rgba[..., 3], threshold=128)
        cur_rgba = sanitize_zero_forbidden_rgba(cur_rgba, enforce_pma=False, zero_rgb_on_zero_alpha=False)
        record_tex_write("OBB", "7347281094ac99342a97b44526643f3d", 1, cur_rgba, fmt=TextureFormat.RGBA32)
    else:
        record_tex_write("OBB", "7347281094ac99342a97b44526643f3d", 1, injuns_bullet_rgb, fmt=TextureFormat.ETC_RGB4)

    for inj_pf in ("302243af5b5a8504b93da9d404a37d6e", "1cd664a6975a5e44181c10310bae242c"):
        sf_ip = load_live_sf("OBB", inj_pf)
        fid_sa9_ip = ensure_external_fid(sf_ip, "sharedassets9.assets", tmpl_ext_sa9)
        mr_tt = sf_ip.objects[5].read_typetree()
        mr_tt["m_Materials"] = [{"m_FileID": fid_sa9_ip, "m_PathID": PID_INJUNS_BULLET_MAT}]
        sf_ip.objects[5].save_typetree(mr_tt)
        mark_dirty("OBB", inj_pf)
        updated_prefabs_count += 1

    mr_tbt = sf_tbt.objects[7].read_typetree()
    fid_sa9_tbt = ensure_external_fid(sf_tbt, "sharedassets9.assets", tmpl_ext_sa9)
    mr_tbt["m_Materials"] = [{"m_FileID": fid_sa9_tbt, "m_PathID": PID_TREBUCHET_TEMP_MAT}]
    sf_tbt.objects[7].save_typetree(mr_tbt)
    mark_dirty("OBB", "df8d5e5e5affc449f9ca5955696fe037")
    updated_prefabs_count += 1

    peeper_rgba = synthesize_peeper_concentric_eclipse_pma(64)
    record_tex_write("OBB", "aee6ec9122f535e498007c2e37747800", 1, peeper_rgba, fmt=TextureFormat.RGBA32, name="ShieldBubble")
    sf_sb_mat = load_live_sf("OBB", "da8c7b9d0ed1c054ba7f6b887df9f3eb")
    fid_sa4_sb = ensure_external_fid(sf_sb_mat, "sharedassets4.assets", tmpl_ext_sa4)
    fid_tex_sb = ensure_external_fid(sf_sb_mat, "aee6ec9122f535e498007c2e37747800")
    sb_mat_tt = make_particle_mat_tt(
        sf_sb_mat.objects[1].read_typetree(),
        name="Shieldbubble",
        shader_fid=fid_sa4_sb,
        shader_pid=16,
        tex_fid=fid_tex_sb,
        tex_pid=1,
    )
    sf_sb_mat.objects[1].save_typetree(sb_mat_tt)
    mark_dirty("OBB", "da8c7b9d0ed1c054ba7f6b887df9f3eb")
    updated_materials_count += 1

    sf_ab7 = load_live_sf("OBB", "1b3da3cf6dcf34dc5b8c74563ff7236b")
    for o in sf_ab7.objects.values():
        if o.type.name == "ParticleSystem":
            o.save_typetree(patch_particle_system_tt(o.read_typetree(), (*HEX_SOLAR_IVORY, 255), HEX_SILVER_FROST, max_particles=8))
    mark_dirty("OBB", "1b3da3cf6dcf34dc5b8c74563ff7236b")
    updated_prefabs_count += 1

    mini_eclipse_rgba = synthesize_mini_eclipse_orb_pma(64)
    record_tex_write("OBB", "79ee47d0d7d8347459a63ae804788244", 1, mini_eclipse_rgba, fmt=TextureFormat.RGBA32, name="fairydust")
    sf_fd_mat = load_live_sf("OBB", "74bcba72c2286ce429281c86d5928418")
    fid_sa4_fd = ensure_external_fid(sf_fd_mat, "sharedassets4.assets", tmpl_ext_sa4)
    fid_tex_fd = ensure_external_fid(sf_fd_mat, "79ee47d0d7d8347459a63ae804788244")
    fd_mat_tt = make_particle_mat_tt(
        sf_fd_mat.objects[1].read_typetree(),
        name="Fairy Dust",
        shader_fid=fid_sa4_fd,
        shader_pid=16,
        tex_fid=fid_tex_fd,
        tex_pid=1,
    )
    sf_fd_mat.objects[1].save_typetree(fd_mat_tt)
    mark_dirty("OBB", "74bcba72c2286ce429281c86d5928418")
    updated_materials_count += 1

    for magic_pf, max_p_cap in [
        ("1a253e8772fd14c2dab30017f133fa15", 8),
        ("d3b6c8aa7e31240dab6321ae1567c00b", 8),
        ("46624f3116cd26a4396a842b9133028f", 14),
        ("1138730be6175d344aa84ae006f207b4", 14),
        ("8b4843e7500d7574da3635b821e55c28", 16),
        ("889d412a9f74a4b46b5ab95041d22f47", 16),
        ("53a5e741cad4c9e48b95156f4f2d4f09", 18),
    ]:
        sf_mp = load_live_sf("OBB", magic_pf)
        for o in sf_mp.objects.values():
            if o.type.name == "ParticleSystem":
                o.save_typetree(patch_particle_system_tt(o.read_typetree(), (*HEX_SOLAR_IVORY, 255), HEX_CORONA_GOLD, max_particles=max_p_cap))
        mark_dirty("OBB", magic_pf)
        updated_prefabs_count += 1

    sf_ab9 = load_live_sf("OBB", "d5b569bec71604d3e938db19dc26d160")
    for o in sf_ab9.objects.values():
        if o.type.name == "ParticleSystem":
            o.save_typetree(patch_particle_system_tt(o.read_typetree(), (200, 212, 227, 235), (212, 223, 233), max_particles=8))
    mark_dirty("OBB", "d5b569bec71604d3e938db19dc26d160")
    updated_prefabs_count += 1

    record_tex_write(
        "OBB",
        "d7b48915fd928414a814f288cff6a02d",
        1,
        synthesize_ember_plasma_core_rgba(64, "fireball_main_v4", neutral_ivory=True),
        fmt=TextureFormat.RGBA32,
        name="Fireball",
    )
    record_tex_write(
        "OBB",
        "1a79a79d623fd6647bd07329bf682893",
        1,
        synthesize_ember_plasma_core_rgba(64, "flame_fireball01_v4", neutral_ivory=False),
        fmt=TextureFormat.RGBA32,
        name="FlameFireball01",
    )
    record_tex_write(
        "OBB",
        "sharedassets7.assets",
        47,
        synthesize_ember_plasma_core_rgba(64, "flame_d_sa7_v4", neutral_ivory=False),
        fmt=TextureFormat.RGBA32,
        name="flameD",
    )
    record_tex_write(
        "OBB",
        "sharedassets9.assets",
        33,
        synthesize_puff_fireball_soot_rgba(256),
        fmt=TextureFormat.RGBA32,
        name="PuffFireball01",
    )

    sf_fbm = load_live_sf("OBB", "de1b674066c945b4e9a7c5177fbdab14")
    fid_sa9_fbm = ensure_external_fid(sf_fbm, "sharedassets9.assets", tmpl_ext_sa9)
    fid_ill_fbm = ensure_external_fid(sf_fbm, ILLUMIN_DIFFUSE_CONTAINER)
    fbm_tt = make_illumin_mat_tt(
        sf_fbm.objects[1].read_typetree(),
        name="Fireball",
        shader_fid=fid_ill_fbm,
        shader_pid=ILLUMIN_DIFFUSE_PID,
        tex_fid=fid_sa9_fbm,
        tex_pid=PID_FIREBALL_CORE_TEX,
        color_rgba=(1.0, 0.94, 0.78, 1.0),
        include_illum=True,
    )
    sf_fbm.objects[1].save_typetree(fbm_tt)
    mark_dirty("OBB", "de1b674066c945b4e9a7c5177fbdab14")
    updated_materials_count += 1

    ember_ramp = [HEX_SOLAR_IVORY, HEX_SOLAR_IVORY, HEX_CORONA_GOLD, HEX_EMBER_AMBER, HEX_ROAST_RESIN]
    soot_ramp = [HEX_EMBER_AMBER, HEX_DEEP_AMBER, HEX_ROAST_RESIN, HEX_ASH_CHARCOAL, HEX_CARBON_OAK]

    sf_tb3 = load_live_sf("OBB", "bd957cb2149ff4067b48ded8b155bf0d")
    for o in sf_tb3.objects.values():
        if o.type.name == "ParticleAnimator":
            o.save_typetree(patch_particle_animator_ramp(o.read_typetree(), ember_ramp))
        elif o.type.name == "EllipsoidParticleEmitter":
            o.save_typetree(cap_ellipsoid_emitter_budget(o.read_typetree(), max_per_instance=10.0))
    mark_dirty("OBB", "bd957cb2149ff4067b48ded8b155bf0d")
    updated_prefabs_count += 1

    for treb_b_fn, budget_cap in [
        ("79b9fe61d11814b4d8c097964fff4917", 11.0),
        ("8edf3c8c622544c65b7e00c939eaa073", 9.5),
        ("da72d8440763d400bb4eaa9f3cfdc499", 10.5),
    ]:
        sf_tb = load_live_sf("OBB", treb_b_fn)
        for o in sf_tb.objects.values():
            if o.type.name == "ParticleAnimator":
                o.save_typetree(patch_particle_animator_ramp(o.read_typetree(), soot_ramp))
            elif o.type.name == "EllipsoidParticleEmitter":
                o.save_typetree(cap_ellipsoid_emitter_budget(o.read_typetree(), max_per_instance=budget_cap))
        mark_dirty("OBB", treb_b_fn)
        updated_prefabs_count += 1

    resin_rgba = synthesize_roasted_pine_resin_pma(64)
    record_tex_write("OBB", "55cdd9b17fc05d548b036c5139557696", 1, resin_rgba, fmt=TextureFormat.RGBA32, name="AcidSplatBrownish")
    sf_asb_mat = load_live_sf("OBB", "15dc7254dfbffdb40bce40dd8d78bd81")
    fid_sa4_asb = ensure_external_fid(sf_asb_mat, "sharedassets4.assets", tmpl_ext_sa4)
    fid_tex_asb = ensure_external_fid(sf_asb_mat, "55cdd9b17fc05d548b036c5139557696")
    asb_mat_tt = make_particle_mat_tt(
        sf_asb_mat.objects[1].read_typetree(),
        name="AcidSplatBrownish",
        shader_fid=fid_sa4_asb,
        shader_pid=16,
        tex_fid=fid_tex_asb,
        tex_pid=1,
    )
    sf_asb_mat.objects[1].save_typetree(asb_mat_tt)
    mark_dirty("OBB", "15dc7254dfbffdb40bce40dd8d78bd81")
    updated_materials_count += 1

    sf_ab10 = load_live_sf("OBB", "c9321df819e2a481099cd754f7f013ce")
    for o in sf_ab10.objects.values():
        if o.type.name == "ParticleSystem":
            o.save_typetree(patch_particle_system_tt(o.read_typetree(), (*HEX_SOLAR_IVORY, 245), HEX_EMBER_AMBER, max_particles=10))
    mark_dirty("OBB", "c9321df819e2a481099cd754f7f013ce")
    updated_prefabs_count += 1

    splinters_rgba = synthesize_eclipse_silver_splinters_pma(64)
    record_tex_write("OBB", "sharedassets7.assets", 40, splinters_rgba, fmt=TextureFormat.RGBA32, name="PurpleDarknessDots")

    sf_sa15 = load_live_sf("OBB", "sharedassets15.assets")
    fid_sa4_15 = ensure_external_fid(sf_sa15, "sharedassets4.assets", tmpl_ext_sa4)
    fid_sa7_15 = ensure_external_fid(sf_sa15, "sharedassets7.assets")
    dpd_mat_tt = make_particle_mat_tt(
        sf_sa15.objects[2].read_typetree(),
        name="DarknessPurpleDots",
        shader_fid=fid_sa4_15,
        shader_pid=16,
        tex_fid=fid_sa7_15,
        tex_pid=40,
    )
    sf_sa15.objects[2].save_typetree(dpd_mat_tt)
    mark_dirty("OBB", "sharedassets15.assets")
    updated_materials_count += 1

    sf_sa7 = load_live_sf("OBB", "sharedassets7.assets")
    fid_sa4_7 = ensure_external_fid(sf_sa7, "sharedassets4.assets", tmpl_ext_sa4)
    dpdh_mat_tt = make_particle_mat_tt(
        sf_sa7.objects[3].read_typetree(),
        name="DarknessPurpleDotsHard",
        shader_fid=fid_sa4_7,
        shader_pid=16,
        tex_fid=0,
        tex_pid=40,
    )
    sf_sa7.objects[3].save_typetree(dpdh_mat_tt)
    mark_dirty("OBB", "sharedassets7.assets")
    updated_materials_count += 1

    sf_ab11 = load_live_sf("OBB", "9585b7484cea34647b92fd528900314a")
    for o in sf_ab11.objects.values():
        if o.type.name == "ParticleSystem":
            o.save_typetree(patch_particle_system_tt(o.read_typetree(), (*HEX_SILVER_FROST, 245), HEX_SLATE_ASH, max_particles=10))
    mark_dirty("OBB", "9585b7484cea34647b92fd528900314a")
    updated_prefabs_count += 1

    sf_mtp = load_live_sf("OBB", "ae2a9273322854a4297f85d537074426")
    for pid, o in sf_mtp.objects.items():
        if o.type.name == "ParticleSystem":
            tt_ps = o.read_typetree()
            cap_p = min(int(tt_ps["InitialModule"]["maxNumParticles"]), 24)
            o.save_typetree(patch_particle_system_tt(tt_ps, (*HEX_SOLAR_IVORY, 245), HEX_SILVER_FROST, max_particles=cap_p))
    mark_dirty("OBB", "ae2a9273322854a4297f85d537074426")
    updated_prefabs_count += 1

    # `sa7:48` (`ingame` UIAtlas içinde SADECE `trebuchetAim`, `trebuchetWave`, `trebuchetWaveDot` dikdörtgenleri!)
    ingame_tt = sf_sa7.objects[48].read_typetree()
    ingame_arr = ecs.decode_unity_tex2d_rgba_topdown(ingame_tt).copy()
    treb_sprites = synthesize_trebuchet_ingame_sprites_pma()
    sprite_rects = {
        "trebuchetAim": (202, 768, 256, 256),
        "trebuchetWave": (202, 450, 128, 128),
        "trebuchetWaveDot": (169, 304, 30, 30),
    }
    for sp_name, (rx, ry, rw, rh) in sprite_rects.items():
        sp_img = treb_sprites[sp_name]
        assert sp_img.shape == (rh, rw, 4)
        ingame_arr[ry : ry + rh, rx : rx + rw] = sp_img
    write_tex2d(sf_sa7.objects[48], ingame_arr, fmt=TextureFormat.RGBA32, name="ingame")
    mark_dirty("OBB", "sharedassets7.assets")
    for sp_name, (rx, ry, rw, rh) in sprite_rects.items():
        sub_hsv = measure_strict_vfx_hsv(ingame_arr[ry : ry + rh, rx : rx + rw])
        updated_textures_log[f"sharedassets7.assets:48[{sp_name}]"] = {
            "name": f"ingame:{sp_name}",
            "size": f"{rw}x{rh}",
            "format": int(TextureFormat.RGBA32),
            "is_readable": False,
            **sub_hsv,
        }

    sf_taim = load_live_sf("OBB", "732ff75b5693941dcaf3a9faf441bf7a")
    sf_taim.objects[5].set_raw_data(
        patch_tween_color_raw(
            sf_taim.objects[5].get_raw_data(),
            from_rgba=(1.0, 0.988, 0.910, 0.96),
            to_rgba=(1.0, 0.831, 0.439, 0.56),
            duration=1.0,
        )
    )
    sf_taim.objects[6].set_raw_data(
        patch_uiwidget_color_raw(sf_taim.objects[6].get_raw_data(), (1.0, 0.988, 0.910, 0.96))
    )
    mark_dirty("OBB", "732ff75b5693941dcaf3a9faf441bf7a")
    updated_prefabs_count += 1

    sf_teff = load_live_sf("OBB", "e34c9a2fb97354c5eacebc423e336723")
    sf_teff.objects[9].set_raw_data(
        patch_tween_color_raw(
            sf_teff.objects[9].get_raw_data(),
            from_rgba=(1.0, 0.988, 0.910, 0.96),
            to_rgba=(1.0, 0.831, 0.439, 0.0),
            duration=0.55,
        )
    )
    sf_teff.objects[18].set_raw_data(
        patch_tween_color_raw(
            sf_teff.objects[18].get_raw_data(),
            from_rgba=(1.0, 0.988, 0.910, 0.92),
            to_rgba=(1.0, 0.722, 0.302, 0.0),
            duration=1.0,
        )
    )
    sf_teff.objects[12].set_raw_data(
        patch_uiwidget_color_raw(sf_teff.objects[12].get_raw_data(), (1.0, 0.831, 0.439, 0.92))
    )
    sf_teff.objects[17].set_raw_data(
        patch_tween_color_raw(
            sf_teff.objects[17].get_raw_data(),
            from_rgba=(1.0, 0.831, 0.439, 0.92),
            to_rgba=(0.133, 0.141, 0.153, 0.0),
            duration=4.0,
        )
    )
    mark_dirty("OBB", "e34c9a2fb97354c5eacebc423e336723")
    updated_prefabs_count += 1

    # =========================================================================
    # BÖLÜM 4: 3 Kale Büyüsü (`Effect0..2`), 6 Alan Büyüsü (`prefabs/magic/*`),
    #          `VillageCatch` / `VillagePoint` ve Sahne/Durum VFX Dokuları
    # =========================================================================
    shockwave_rgba = synthesize_diamond_ring_shockwave_rgba(128)
    record_tex_write("OBB", "045cbbdc71b2716439d76425ba3a6e83", 1, shockwave_rgba, fmt=TextureFormat.RGBA32, name="BPLightningShockWave")
    sf_sw_mat = load_live_sf("OBB", "52d5200fa23f2f245912b66194bc598c")
    fid_sa4_sw = ensure_external_fid(sf_sw_mat, "sharedassets4.assets", tmpl_ext_sa4)
    fid_tex_sw = ensure_external_fid(sf_sw_mat, "045cbbdc71b2716439d76425ba3a6e83")
    sw_mat_tt = make_particle_mat_tt(
        sf_sw_mat.objects[1].read_typetree(),
        name="BPLightningShockWave",
        shader_fid=fid_sa4_sw,
        shader_pid=17,
        tex_fid=fid_tex_sw,
        tex_pid=1,
        tint_rgba=(1.0, 1.0, 1.0, 0.95),
    )
    sf_sw_mat.objects[1].save_typetree(sw_mat_tt)
    mark_dirty("OBB", "52d5200fa23f2f245912b66194bc598c")
    updated_materials_count += 1

    sf_eff0 = load_live_sf("OBB", "fb0843fcc704c4a13925511cb4ee3175")
    for o in sf_eff0.objects.values():
        if o.type.name == "ParticleSystem":
            o.save_typetree(patch_particle_system_tt(o.read_typetree(), (*HEX_SOLAR_IVORY, 255), HEX_CORONA_GOLD, max_particles=12))
    mark_dirty("OBB", "fb0843fcc704c4a13925511cb4ee3175")
    updated_prefabs_count += 1

    record_tex_write(
        "OBB",
        "dea91adbb1fe15c4c81e9244e3affe6c",
        1,
        synthesize_generic_vfx_rgba(64, 64, "ember_column", "puff2_ember_col_v4"),
        fmt=TextureFormat.RGBA32,
        name="puff2",
    )
    sf_fbs_mat = load_live_sf("OBB", "ffd852701a0e6b9438f0c5b8041c8fec")
    fid_sa4_fbs = ensure_external_fid(sf_fbs_mat, "sharedassets4.assets", tmpl_ext_sa4)
    fid_tex_fbs = ensure_external_fid(sf_fbs_mat, "dea91adbb1fe15c4c81e9244e3affe6c")
    sf_fbs_mat.objects[1].save_typetree(
        make_particle_mat_tt(
            sf_fbs_mat.objects[1].read_typetree(),
            name="FireBallSmoke",
            shader_fid=fid_sa4_fbs,
            shader_pid=17,
            tex_fid=fid_tex_fbs,
            tex_pid=1,
            tint_rgba=(1.0, 0.94, 0.80, 0.90),
        )
    )
    mark_dirty("OBB", "ffd852701a0e6b9438f0c5b8041c8fec")
    updated_materials_count += 1

    for eff_pf in ("9f64c9464b99d4d9ab29f8fcc3797ffd", "8934b6323784d42849dce0d470d64448", "ec3563a8babaf400eb21038806696ca3"):
        sf_ep = load_live_sf("OBB", eff_pf)
        for o in sf_ep.objects.values():
            if o.type.name == "ParticleSystem":
                o.save_typetree(patch_particle_system_tt(o.read_typetree(), (*HEX_SOLAR_IVORY, 245), HEX_CORONA_GOLD, max_particles=20))
            elif o.type.name == "ParticleAnimator":
                o.save_typetree(patch_particle_animator_ramp(o.read_typetree(), ember_ramp))
        mark_dirty("OBB", eff_pf)
        updated_prefabs_count += 1

    record_tex_write(
        "OBB",
        "sharedassets38.assets",
        16,
        synthesize_generic_vfx_rgba(64, 64, "ember_mote", "smokepuff1_ember_shower_v4"),
        fmt=TextureFormat.RGBA32,
        name="smokepuff1",
    )
    sf_eff2 = load_live_sf("OBB", "e0bcda4253d5a44ca8213420121e896e")
    for o in sf_eff2.objects.values():
        if o.type.name == "ParticleSystem":
            o.save_typetree(patch_particle_system_tt(o.read_typetree(), (*HEX_SOLAR_IVORY, 255), HEX_CORONA_GOLD, max_particles=28))
    mark_dirty("OBB", "e0bcda4253d5a44ca8213420121e896e")
    updated_prefabs_count += 1

    vfx_tex_jobs: list[tuple[str, int, int, int, str, str]] = [
        ("ec29612fda821594dbe7860541973299", 1, 64, 32, "ember_mote", "LeafAnimated"),
        ("2eb5122c05685c34494b122f8c7b22c1", 1, 64, 64, "diamond_star", "starAnim2"),
        ("7ca9f5f4a6f9f51428bfe784ffdd8750", 1, 64, 64, "ember_streak", "BPLightningArrowSpark"),
        ("c82d93d32a8d3534d84e12b8a44d2835", 1, 64, 16, "corona_line", "LongLine"),
        ("sharedassets30.assets", 9, 64, 64, "diamond_star", "BPFlash"),
        ("f6450f1f095731545ae12d93b37ded05", 1, 64, 64, "silver_frost_tar", "AcidSmoke"),
        ("sharedassets42.assets", 6, 64, 64, "silver_frost_tar", "AcidSplatDarker"),
        ("c9ca4d3efb3cdd1459ced91cceb9f53e", 1, 64, 64, "silver_frost_tar", "AcidDrops"),
        ("400d1cfcf359fd44bbf811bda3c525d6", 1, 64, 64, "silver_frost_tar", "AcidBlobs"),
        ("afae5186c5fc3194182685802868b572", 1, 64, 64, "silver_frost_tar", "AcidSplat"),
        ("f7b116cd09a1bb04b95cb3040fdb050f", 1, 64, 64, "ember_column", "FireExplosionBlurred"),
        ("9b5cb437408c3924ea934397100dfcc2", 1, 64, 32, "ember_streak", "FireArrowspark"),
        ("793975b08a6ecf146a223158bebaca24", 1, 64, 64, "obsidian_crater", "FireCrater"),
        ("eab45b21b8f2d6641b86de173a51212a", 1, 64, 64, "diamond_star", "FireFlash"),
        ("65d7b2d68ae108a4fae7a6cfd720f553", 1, 64, 64, "ember_mote", "FireSparks"),
        ("sharedassets35.assets", 4, 64, 64, "charcoal_dust", "SmokyGroundExplo"),
        ("sharedassets7.assets", 31, 64, 64, "ember_column", "BlastFire"),
        ("ede73dc618149834db2070665ff8ba50", 1, 64, 64, "obsidian_crater", "EarthBlast"),
        ("b7aca5f708a1b4b42b9d28dd39abde73", 1, 64, 64, "charcoal_dust", "EarthDustDark"),
        ("60a7579078496cd4e97d0594a7cc9211", 1, 64, 64, "obsidian_crater", "EarthSmallCraters"),
        ("d725b6bdb8edb6c4f8593315d139a414", 1, 64, 64, "charcoal_dust", "EarthDust"),
        ("e025c7ec87f0bf44dbcb25112f77ce06", 1, 64, 64, "obsidian_crater", "EarthPeebles"),
        ("bf4b4e22186d1164fb01557f1302ac36", 1, 64, 64, "charcoal_dust", "Crowstorm_Smoke"),
        ("6e188b42285c4254cbf091ff72b5bb61", 1, 64, 64, "lightbeam", "Lightbeam"),
        ("712a80341d4552c4098c2251db812162", 1, 64, 32, "corona_line", "AnimatedLineBlue"),
        ("ca1177d58525f3342a628de3c89c7b11", 1, 64, 64, "rune_halfcircle", "runes_halfcircle"),
        ("sharedassets32.assets", 9, 64, 64, "diamond_star", "ColorFlare"),
        ("bbf0f98e4ffc8c64396ea00195753d09", 1, 64, 64, "diamond_star", "NatureStar"),
        ("sharedassets7.assets", 44, 64, 64, "diamond_star", "Star02"),
        ("sharedassets7.assets", 42, 64, 64, "ember_column", "rokafark"),
        ("sharedassets7.assets", 27, 64, 64, "charcoal_dust", "smoke"),
        ("sharedassets9.assets", 20, 64, 64, "ember_mote", "LightningSpark"),
        ("sharedassets9.assets", 28, 64, 64, "charcoal_dust", "LightningSmoke"),
        ("sharedassets36.assets", 11, 256, 256, "ice_quartz", "IceBlock"),
    ]
    for t_fn, t_pid, tw, th, t_style, t_name in vfx_tex_jobs:
        arr_v = synthesize_generic_vfx_rgba(tw, th, t_style, f"{t_name}_{t_fn}_{t_pid}_v4")
        record_tex_write("OBB", t_fn, t_pid, arr_v, fmt=TextureFormat.RGBA32, name=t_name)

    healing_ramp = [HEX_SOLAR_IVORY, HEX_SOLAR_IVORY, HEX_CORONA_GOLD, HEX_EMBER_AMBER, HEX_DEEP_AMBER]
    slow_frost_ramp = [HEX_ICE_QUARTZ, HEX_SILVER_FROST, HEX_SLATE_ASH, HEX_WROUGHT_IRON, HEX_ASH_CHARCOAL]
    tornado_ramp = [HEX_SOLAR_IVORY, HEX_SILVER_FROST, HEX_SLATE_ASH, HEX_EMBER_AMBER, HEX_ASH_CHARCOAL]

    for m_fn, m_ramp, m_budget in [
        ("ad41f44be30e74a39900f17f37180db9", healing_ramp, 14.0),
        ("87bd698f9c57d4ca598d01c2ccf7733c", slow_frost_ramp, 14.0),
        ("59dfbbecf4434498e9640a8fce3a2849", ember_ramp, 14.0),
        ("eeea17d208749405fb55d5eb54db7203", ember_ramp, 14.0),
        ("76a2affc3f64048b688230b1bbadeb54", tornado_ramp, 14.0),
    ]:
        sf_mg = load_live_sf("OBB", m_fn)
        for o in sf_mg.objects.values():
            if o.type.name == "ParticleAnimator":
                o.save_typetree(patch_particle_animator_ramp(o.read_typetree(), m_ramp))
            elif o.type.name == "EllipsoidParticleEmitter":
                o.save_typetree(cap_ellipsoid_emitter_budget(o.read_typetree(), max_per_instance=m_budget))
            elif o.type.name == "ParticleSystem":
                o.save_typetree(patch_particle_system_tt(o.read_typetree(), (*m_ramp[0], 245), m_ramp[2], max_particles=20))
        mark_dirty("OBB", m_fn)
        updated_prefabs_count += 1

    sf_vc = load_live_sf("OBB", "c527bfae6db13417ca8377a947f1185d")
    for o in sf_vc.objects.values():
        if o.type.name == "ParticleAnimator":
            o.save_typetree(patch_particle_animator_ramp(o.read_typetree(), healing_ramp))
        elif o.type.name == "EllipsoidParticleEmitter":
            o.save_typetree(cap_ellipsoid_emitter_budget(o.read_typetree(), max_per_instance=10.0))
    mark_dirty("OBB", "c527bfae6db13417ca8377a947f1185d")
    updated_prefabs_count += 1

    sf_vp = load_live_sf("OBB", "b85914eeb4ec842efb8395cbf4a97a2c")
    for o in sf_vp.objects.values():
        if o.type.name == "ParticleSystem":
            o.save_typetree(patch_particle_system_tt(o.read_typetree(), (*HEX_SOLAR_IVORY, 245), HEX_CORONA_GOLD, max_particles=28))
    mark_dirty("OBB", "b85914eeb4ec842efb8395cbf4a97a2c")
    updated_prefabs_count += 1

    for ice_fn, ice_pid in [
        ("sharedassets36.assets", 3),
        ("sharedassets37.assets", 3),
        ("sharedassets43.assets", 3),
    ]:
        sf_ic = load_live_sf("OBB", ice_fn)
        ic_tt = sf_ic.objects[ice_pid].read_typetree()
        ic_tt["m_SavedProperties"]["m_Colors"] = [
            ({"name": "_Color"}, {"r": 0.82, "g": 0.875, "b": 0.92, "a": 0.65}),
            ({"name": "_TintColor"}, {"r": 0.435, "g": 0.463, "b": 0.51, "a": 0.32}),
        ]
        sf_ic.objects[ice_pid].save_typetree(ic_tt)
        mark_dirty("OBB", ice_fn)
        updated_materials_count += 1

    sf_sp = load_live_sf("OBB", "8c4a843165f439242bd7567c1186c608")
    for o in sf_sp.objects.values():
        if o.type.name == "ParticleSystem":
            o.save_typetree(patch_particle_system_tt(o.read_typetree(), (*HEX_CORONA_GOLD, 245), HEX_SOLAR_IVORY, max_particles=36))
    mark_dirty("OBB", "8c4a843165f439242bd7567c1186c608")
    updated_prefabs_count += 1

    sf_sr = load_live_sf("OBB", "3b95aa2dfea5b094f9f41f8a8a4b48e2")
    for o in sf_sr.objects.values():
        if o.type.name == "ParticleSystem":
            o.save_typetree(patch_particle_system_tt(o.read_typetree(), (*HEX_CRIMSON_CORE, 245), HEX_CRIMSON_DEEP, max_particles=36))
    mark_dirty("OBB", "3b95aa2dfea5b094f9f41f8a8a4b48e2")
    updated_prefabs_count += 1

    sf_buy = load_live_sf("OBB", "6cc8bd7a80353457692eacf040b0a4f6")
    for o in sf_buy.objects.values():
        if o.type.name == "ParticleSystem":
            o.save_typetree(patch_particle_system_tt(o.read_typetree(), (*HEX_SOLAR_IVORY, 255), HEX_CORONA_GOLD, max_particles=36))
    mark_dirty("OBB", "6cc8bd7a80353457692eacf040b0a4f6")
    updated_prefabs_count += 1

    sf_stars = load_live_sf("OBB", "0a1690c5aac8e47b5923408a294b1529")
    for o in sf_stars.objects.values():
        if o.type.name == "ParticleAnimator":
            o.save_typetree(patch_particle_animator_ramp(o.read_typetree(), healing_ramp))
        elif o.type.name == "EllipsoidParticleEmitter":
            o.save_typetree(cap_ellipsoid_emitter_budget(o.read_typetree(), max_per_instance=9.0))
        elif o.type.name == "ParticleSystem":
            o.save_typetree(patch_particle_system_tt(o.read_typetree(), (*HEX_SOLAR_IVORY, 255), HEX_CORONA_GOLD, max_particles=12))
    mark_dirty("OBB", "0a1690c5aac8e47b5923408a294b1529")
    updated_prefabs_count += 1

    sf_tf = load_live_sf("OBB", "77ba0d22838444be1a9d79c52447998c")
    for o in sf_tf.objects.values():
        if o.type.name == "ParticleSystem":
            o.save_typetree(patch_particle_system_tt(o.read_typetree(), (*HEX_EMBER_AMBER, 240), HEX_DEEP_AMBER, max_particles=28))
        elif o.type.name == "ParticleAnimator":
            o.save_typetree(patch_particle_animator_ramp(o.read_typetree(), soot_ramp))
    mark_dirty("OBB", "77ba0d22838444be1a9d79c52447998c")
    updated_prefabs_count += 1

    special_tween_specs: list[tuple[str, tuple[float, float, float, float], tuple[float, float, float, float]]] = [
        ("dcdf9c904f2614ffc90968db0ecfe156", (0.96, 0.94, 0.88, 1.0), (0.69, 0.72, 0.76, 0.0)),
        ("6b65499b54c0143d0a1f42f727c2ba37", (1.00, 0.988, 0.91, 1.0), (1.00, 0.831, 0.439, 0.0)),
        ("3a10c68e749a34b73883da2246d7e6d7", (1.00, 0.988, 0.91, 1.0), (1.00, 0.722, 0.302, 0.0)),
        ("dbf8ca95e2d854b798af4239ce2245f3", (1.00, 0.988, 0.91, 1.0), (1.00, 0.831, 0.439, 0.0)),
        ("7c7cd0b8e25524a3a807a8447ac82db8", (0.82, 0.875, 0.92, 1.0), (0.435, 0.463, 0.51, 0.0)),
        ("51da67df227104c0f8b1c027742afaf3", (1.00, 0.988, 0.91, 1.0), (1.00, 0.831, 0.439, 0.0)),
        ("174db6a3d701940148a0ded3944f0f87", (1.00, 0.988, 0.91, 1.0), (0.851, 0.573, 0.149, 0.0)),
        ("20c72b044222c4212808ea272e416d3f", (1.00, 0.722, 0.302, 1.0), (1.00, 0.102, 0.141, 0.0)),
        ("5e9003bc8746e4646b195f1b7cbfa2c5", (1.00, 0.831, 0.439, 1.0), (0.851, 0.518, 0.149, 0.0)),
        ("3a3cc1ef739154494b6056657c10aeb2", (1.00, 0.988, 0.91, 1.0), (1.00, 0.831, 0.439, 0.0)),
        ("279bab91c07e54089bf05f90ad5067ff", (1.00, 0.988, 0.91, 1.0), (1.00, 0.722, 0.302, 0.0)),
        ("5d4fbb8d1c1054834ba6fd40c131e272", (0.784, 0.831, 0.89, 1.0), (0.435, 0.463, 0.51, 0.0)),
        ("df030e6e82c6f493cae64d9f8fd0b93a", (0.82, 0.875, 0.92, 1.0), (0.435, 0.463, 0.51, 0.0)),
    ]
    for sp_fn, c_from, c_to in special_tween_specs:
        sf_spu = load_live_sf("OBB", sp_fn)
        for o in sf_spu.objects.values():
            if o.type.name == "MonoBehaviour":
                raw = o.get_raw_data()
                if len(raw) == 144:
                    o.set_raw_data(patch_tween_color_raw(raw, from_rgba=c_from, to_rgba=c_to))
        mark_dirty("OBB", sp_fn)
        updated_prefabs_count += 1

    for rem_bullet_fn in (
        "259684555cc2b41db9a534b5e695354c",
        "6b5b9cfc5db924ff5819652f11a11abf",
        "2ae4926d9cfc74465b90ebeefcd186f2",
        "a70db4ea69f6445178bcdc383e153744",
        "4b79682229c9d46908a5ef914002aaca",
        "0bbc88ef81dbe4c15b2bd21fb01f27b1",
        "d259cea50fdfb4e2da0d89c05cde7217",
        "4d9df628b0e394829b82fde4edd415ff",
    ):
        sf_rb = load_live_sf("OBB", rem_bullet_fn)
        touched_rb = False
        for o in sf_rb.objects.values():
            if o.type.name == "ParticleAnimator":
                o.save_typetree(patch_particle_animator_ramp(o.read_typetree(), ember_ramp))
                touched_rb = True
            elif o.type.name == "ParticleSystem":
                o.save_typetree(patch_particle_system_tt(o.read_typetree(), (*HEX_SOLAR_IVORY, 245), HEX_EMBER_AMBER, max_particles=8))
                touched_rb = True
        if touched_rb:
            mark_dirty("OBB", rem_bullet_fn)
            updated_prefabs_count += 1

    # =========================================================================
    # BÖLÜM 5: Dokunulmazlık Kilitleri ve Sıfır Yasaklı HSV Denetimi + Kayıt
    # =========================================================================
    for pid, orig_bytes in protected_sa9_before.items():
        assert sf_sa9.objects[pid].get_raw_data() == orig_bytes, f"HATA: Korunan sa9:{pid} değiştirildi!"
    for pid in sf_sa9.objects:
        if pid >= 500 and pid not in protected_sa9_before:
            assert pid in ALLOCATED_SA9_NEW_PIDS, f"HATA: Tahsis dışı yeni sa9 PID üretildi: {pid}!"

    for domain, fn in sorted(dirty_containers):
        _, sf, fpath = env_cache[(domain, fn)]
        fpath.write_bytes(sf.save())

    max_purple = 0.0
    max_cyan = 0.0
    max_blue_neon = 0.0
    max_acid_green = 0.0
    for tk, tv in updated_textures_log.items():
        assert tv["is_readable"] is False, f"m_IsReadable=True kaldı: {tk}"
        max_purple = max(max_purple, tv["purple_ratio"])
        max_cyan = max(max_cyan, tv["cyan_ratio"])
        max_blue_neon = max(max_blue_neon, tv["blue_neon_ratio"])
        max_acid_green = max(max_acid_green, tv["acid_green_ratio"])
        assert tv["purple_ratio"] == 0.0, f"Mor HSV sızıntısı ({tk}): {tv['purple_ratio']}"
        assert tv["cyan_ratio"] == 0.0, f"Camgöbeği HSV sızıntısı ({tk}): {tv['cyan_ratio']}"
        assert tv["blue_neon_ratio"] == 0.0, f"Neon mavi HSV sızıntısı ({tk}): {tv['blue_neon_ratio']}"
        assert tv["acid_green_ratio"] == 0.0, f"Çiğ yeşil HSV sızıntısı ({tk}): {tv['acid_green_ratio']}"

    return {
        "specialist": "UZM-C",
        "dirty_containers_saved": len(dirty_containers),
        "textures_updated": len(updated_textures_log),
        "materials_updated": updated_materials_count,
        "prefabs_updated": updated_prefabs_count,
        "sa9_new_pids": sorted(p for p in sf_sa9.objects if p in ALLOCATED_SA9_NEW_PIDS),
        "rm_keys_registered": sorted(new_rm_keys.keys()),
        "catapult_stats": catapult_stats,
        "aura_atlas_stats": aura_stats,
        "eclipse_crown_p2_stats": crown_p2_stats,
        "aura_atlas_p2_stats": aura_p2_stats,
        "max_forbidden_hsv": {
            "purple_magenta": max_purple,
            "cyan": max_cyan,
            "blue_neon": max_blue_neon,
            "acid_green": max_acid_green,
        },
    }


SELF_TEST_OBB_CONTAINERS: tuple[str, ...] = (
    "045cbbdc71b2716439d76425ba3a6e83",
    "0a1690c5aac8e47b5923408a294b1529",
    "0bbc88ef81dbe4c15b2bd21fb01f27b1",
    "1138730be6175d344aa84ae006f207b4",
    "15dc7254dfbffdb40bce40dd8d78bd81",
    "174db6a3d701940148a0ded3944f0f87",
    "1a253e8772fd14c2dab30017f133fa15",
    "1a79a79d623fd6647bd07329bf682893",
    "1b3da3cf6dcf34dc5b8c74563ff7236b",
    "1cd664a6975a5e44181c10310bae242c",
    "20c72b044222c4212808ea272e416d3f",
    "259684555cc2b41db9a534b5e695354c",
    "279bab91c07e54089bf05f90ad5067ff",
    "2ae4926d9cfc74465b90ebeefcd186f2",
    "2e68dacd202afeb4bb970cbf26ae050d",
    "2eb5122c05685c34494b122f8c7b22c1",
    "302243af5b5a8504b93da9d404a37d6e",
    "3a10c68e749a34b73883da2246d7e6d7",
    "3a3cc1ef739154494b6056657c10aeb2",
    "3b95aa2dfea5b094f9f41f8a8a4b48e2",
    "400d1cfcf359fd44bbf811bda3c525d6",
    "44a7a813efd72cd4caba76c1d0d51467",
    "46624f3116cd26a4396a842b9133028f",
    "4b79682229c9d46908a5ef914002aaca",
    "4d9df628b0e394829b82fde4edd415ff",
    "51da67df227104c0f8b1c027742afaf3",
    "52d5200fa23f2f245912b66194bc598c",
    "53a5e741cad4c9e48b95156f4f2d4f09",
    "55cdd9b17fc05d548b036c5139557696",
    "59dfbbecf4434498e9640a8fce3a2849",
    "5d4fbb8d1c1054834ba6fd40c131e272",
    "5e9003bc8746e4646b195f1b7cbfa2c5",
    "60a7579078496cd4e97d0594a7cc9211",
    "65d7b2d68ae108a4fae7a6cfd720f553",
    "6b5b9cfc5db924ff5819652f11a11abf",
    "6b65499b54c0143d0a1f42f727c2ba37",
    "6cc8bd7a80353457692eacf040b0a4f6",
    "6e188b42285c4254cbf091ff72b5bb61",
    "712a80341d4552c4098c2251db812162",
    "732ff75b5693941dcaf3a9faf441bf7a",
    "7347281094ac99342a97b44526643f3d",
    "74bcba72c2286ce429281c86d5928418",
    "76a2affc3f64048b688230b1bbadeb54",
    "77ba0d22838444be1a9d79c52447998c",
    "793975b08a6ecf146a223158bebaca24",
    "79b9fe61d11814b4d8c097964fff4917",
    "79ee47d0d7d8347459a63ae804788244",
    "7c7cd0b8e25524a3a807a8447ac82db8",
    "7ca9f5f4a6f9f51428bfe784ffdd8750",
    "87bd698f9c57d4ca598d01c2ccf7733c",
    "889d412a9f74a4b46b5ab95041d22f47",
    "8934b6323784d42849dce0d470d64448",
    "8b4843e7500d7574da3635b821e55c28",
    "8c4a843165f439242bd7567c1186c608",
    "8edf3c8c622544c65b7e00c939eaa073",
    "9585b7484cea34647b92fd528900314a",
    "9b5cb437408c3924ea934397100dfcc2",
    "9f552f789e56e6246ba6919b139b36f4",
    "9f64c9464b99d4d9ab29f8fcc3797ffd",
    "a4c3e2f18e5fb3e4e9b2419d11e5f85a",
    "a70db4ea69f6445178bcdc383e153744",
    "ad41f44be30e74a39900f17f37180db9",
    "ae2a9273322854a4297f85d537074426",
    "aee6ec9122f535e498007c2e37747800",
    "afae5186c5fc3194182685802868b572",
    "b1dde72fd54ac40af82a9605cbec73a2",
    "b7aca5f708a1b4b42b9d28dd39abde73",
    "b85914eeb4ec842efb8395cbf4a97a2c",
    "bbf0f98e4ffc8c64396ea00195753d09",
    "bd957cb2149ff4067b48ded8b155bf0d",
    "bf4b4e22186d1164fb01557f1302ac36",
    "c527bfae6db13417ca8377a947f1185d",
    "c82d93d32a8d3534d84e12b8a44d2835",
    "c9321df819e2a481099cd754f7f013ce",
    "c9ca4d3efb3cdd1459ced91cceb9f53e",
    "ca1177d58525f3342a628de3c89c7b11",
    "d259cea50fdfb4e2da0d89c05cde7217",
    "d3b6c8aa7e31240dab6321ae1567c00b",
    "d5b569bec71604d3e938db19dc26d160",
    "d725b6bdb8edb6c4f8593315d139a414",
    "d7b48915fd928414a814f288cff6a02d",
    "da72d8440763d400bb4eaa9f3cfdc499",
    "da8c7b9d0ed1c054ba7f6b887df9f3eb",
    "dbf8ca95e2d854b798af4239ce2245f3",
    "dcdf9c904f2614ffc90968db0ecfe156",
    "de1b674066c945b4e9a7c5177fbdab14",
    "dea91adbb1fe15c4c81e9244e3affe6c",
    "df030e6e82c6f493cae64d9f8fd0b93a",
    "df8d5e5e5affc449f9ca5955696fe037",
    "e025c7ec87f0bf44dbcb25112f77ce06",
    "e0bcda4253d5a44ca8213420121e896e",
    "e34c9a2fb97354c5eacebc423e336723",
    "eab45b21b8f2d6641b86de173a51212a",
    "ec29612fda821594dbe7860541973299",
    "ec3563a8babaf400eb21038806696ca3",
    "ede73dc618149834db2070665ff8ba50",
    "eeea17d208749405fb55d5eb54db7203",
    "f6450f1f095731545ae12d93b37ded05",
    "f7b116cd09a1bb04b95cb3040fdb050f",
    "fb0843fcc704c4a13925511cb4ee3175",
    "ffd852701a0e6b9438f0c5b8041c8fec",
    "sharedassets4.assets",
    "sharedassets7.assets",
    "sharedassets9.assets",
    "sharedassets15.assets",
    "sharedassets30.assets",
    "sharedassets32.assets",
    "sharedassets35.assets",
    "sharedassets36.assets",
    "sharedassets37.assets",
    "sharedassets38.assets",
    "sharedassets42.assets",
    "sharedassets43.assets",
)


def run_isolated_self_test(cleanup: bool = True) -> dict[str, Any]:
    """`/tmp/uzm_c_hotfix_*` altında `_build/*` dizinlerine dokunmadan tam UZM-C doğrulamasını çalıştırır."""
    src_obb = REPO_ROOT / "_build" / "obb_merged" / "assets" / "bin" / "Data"
    src_apk = REPO_ROOT / "_build" / "apk_data" / "assets" / "bin" / "Data"
    tmp_root = Path(tempfile.mkdtemp(prefix="uzm_c_hotfix_", dir="/tmp"))
    tmp_obb = tmp_root / "obb_data"
    tmp_apk = tmp_root / "apk_data"
    tmp_obb.mkdir(parents=True, exist_ok=True)
    tmp_apk.mkdir(parents=True, exist_ok=True)

    v_reader = VanillaArchiveReader()
    try:
        for fn in SELF_TEST_OBB_CONTAINERS:
            if (src_obb / fn).is_file():
                shutil.copy2(src_obb / fn, tmp_obb / fn)
            else:
                (tmp_obb / fn).write_bytes(v_reader.read_asset_bytes("OBB", fn))
        if (src_apk / "mainData").is_file():
            shutil.copy2(src_apk / "mainData", tmp_apk / "mainData")
        else:
            (tmp_apk / "mainData").write_bytes(v_reader.read_asset_bytes("APK", "mainData"))

        # `UZM-A` önce çalıştığında ürettiği `sa9:590..597` nesneleri ve `stumpringsp0..p5` anahtarlarının
        # %100 korunduğunu kanıtlamak için geçici kopyada simüle et:
        env_pre9 = UnityPy.load((tmp_obb / "sharedassets9.assets").read_bytes())
        sf_pre9 = list(env_pre9.files.values())[0]
        uzma_seed_snapshots: dict[int, bytes] = {}
        tmpl_m9 = sf_pre9.objects[15]
        for uzma_pid in range(590, 598):
            if uzma_pid not in sf_pre9.objects:
                nr_u = copy.copy(tmpl_m9)
                nr_u.path_id = uzma_pid
                tt_u = tmpl_m9.read_typetree()
                tt_u["m_Name"] = f"UZMASentinel_{uzma_pid}"
                sf_pre9.objects[uzma_pid] = nr_u
                nr_u.save_typetree(tt_u)
        (tmp_obb / "sharedassets9.assets").write_bytes(sf_pre9.save())
        sf_pre9_disk = list(UnityPy.load((tmp_obb / "sharedassets9.assets").read_bytes()).files.values())[0]
        for uzma_pid in range(590, 598):
            uzma_seed_snapshots[uzma_pid] = sf_pre9_disk.objects[uzma_pid].get_raw_data()

        env_pre_md = UnityPy.load((tmp_apk / "mainData").read_bytes())
        sf_pre_md = list(env_pre_md.files.values())[0]
        fid_sa9_pre = ensure_external_fid(sf_pre_md, "sharedassets9.assets")
        for o_md in sf_pre_md.objects.values():
            if o_md.type.name == "ResourceManager":
                rm_pre = o_md.read_typetree()
                existing_k = {k for k, _ in rm_pre["m_Container"]}
                for idx_s in range(6):
                    sk = f"materials/buildings/stumpringsp{idx_s}"
                    if sk not in existing_k:
                        rm_pre["m_Container"].append((sk, {"m_FileID": fid_sa9_pre, "m_PathID": 592 + idx_s}))
                rm_pre["m_Container"].sort(key=lambda item: item[0])
                o_md.save_typetree(rm_pre)
                break
        (tmp_apk / "mainData").write_bytes(sf_pre_md.save())

        # Pass 1 & Pass 2 (idempotency)
        apply_rep_1 = apply_vfx_bullets_trebuchet(tmp_obb, tmp_apk, v_reader)
        apply_rep_2 = apply_vfx_bullets_trebuchet(tmp_obb, tmp_apk, v_reader)
        assert apply_rep_1["sa9_new_pids"] == apply_rep_2["sa9_new_pids"]

        # Diskten taze okuma ile bağımsız doğrulama
        sf9 = list(UnityPy.load((tmp_obb / "sharedassets9.assets").read_bytes()).files.values())[0]
        ext9 = {i + 1: e.path.replace("archive:/", "").split("/")[-1].lower() for i, e in enumerate(sf9.externals)}

        expected_15_pids = list(range(580, 589)) + list(range(598, 604))
        assert all(p in sf9.objects for p in expected_15_pids), "Eksik UZM-C sa9 PID!"
        for uzma_pid, snap_b in uzma_seed_snapshots.items():
            assert sf9.objects[uzma_pid].get_raw_data() == snap_b, f"UZM-A sa9:{uzma_pid} bozuldu!"

        # PID 598 (`EclipseCrownTexP2`) & PID 599 (`EclipseCrownMatP2`) denetimi
        tt_598 = sf9.objects[PID_ECLIPSE_CROWN_TEX_P2].read_typetree()
        assert tt_598["m_Name"] == "EclipseCrownTexP2"
        assert (tt_598["m_Width"], tt_598["m_Height"]) == (128, 128)
        assert int(tt_598["m_TextureFormat"]) == int(TextureFormat.RGBA32)
        assert tt_598["m_IsReadable"] is False and tt_598["m_MipMap"] is False
        dec_598 = ecs.decode_unity_tex2d_rgba_topdown(tt_598)
        hsv_598_strict = measure_strict_vfx_hsv(dec_598)
        hsv_598_ecs = ecs.measure_forbidden_hsv_and_bg(dec_598)
        assert all(v == 0.0 for v in hsv_598_strict.values()), f"598 yasaklı HSV: {hsv_598_strict}"
        assert hsv_598_ecs["purple_magenta_ratio"] == 0.0 and hsv_598_ecs["cyan_neon_ratio"] == 0.0
        assert bool(np.all(dec_598[..., :3] <= dec_598[..., 3:4])), "598 True PMA ihlali!"
        assert int(dec_598[:3, :, 3].max()) == 0 and int(dec_598[-3:, :, 3].max()) == 0
        assert int(dec_598[:, :3, 3].max()) == 0 and int(dec_598[:, -3:, 3].max()) == 0
        assert [int(x) for x in dec_598[64, 64, :4]] == [8, 9, 10, 247]

        _, _, rr_128, _ = _norm_grid(128, 128)
        c_mask_598 = (rr_128 >= 0.44) & (dec_598[..., 3] > 0)
        r_le_g_598 = int((dec_598[..., 0][c_mask_598] <= dec_598[..., 1][c_mask_598]).sum())
        b_gt_g_598 = int((dec_598[..., 1][c_mask_598] < dec_598[..., 2][c_mask_598]).sum())
        mean_598 = dec_598[..., :3][c_mask_598].mean(axis=0)
        assert r_le_g_598 == 0 and b_gt_g_598 == 0, f"598 korona kanal sırası hatası: {r_le_g_598}, {b_gt_g_598}"
        assert float(mean_598[0]) > 2.2 * float(mean_598[1])

        tt_599 = sf9.objects[PID_ECLIPSE_CROWN_MAT_P2].read_typetree()
        assert tt_599["m_Name"] == "EclipseCrownMatP2"
        assert ext9[int(tt_599["m_Shader"]["m_FileID"])] == "sharedassets4.assets" and int(tt_599["m_Shader"]["m_PathID"]) == 16
        te_599 = dict((k["name"], v) for k, v in tt_599["m_SavedProperties"]["m_TexEnvs"])["_MainTex"]
        assert int(te_599["m_Texture"]["m_FileID"]) == 0 and int(te_599["m_Texture"]["m_PathID"]) == PID_ECLIPSE_CROWN_TEX_P2
        assert (float(te_599["m_Scale"]["x"]), float(te_599["m_Scale"]["y"])) == (1.0, 1.0)
        assert (float(te_599["m_Offset"]["x"]), float(te_599["m_Offset"]["y"])) == (0.0, 0.0)

        # PID 600 (`EclipseAuraAtlasP2`) & PID 601..603 denetimi
        tt_600 = sf9.objects[PID_ECLIPSE_AURA_ATLAS_P2].read_typetree()
        assert tt_600["m_Name"] == "EclipseAuraAtlasP2"
        assert (tt_600["m_Width"], tt_600["m_Height"]) == (256, 256)
        assert int(tt_600["m_TextureFormat"]) == int(TextureFormat.RGBA32)
        assert tt_600["m_IsReadable"] is False and tt_600["m_MipMap"] is False
        dec_600 = ecs.decode_unity_tex2d_rgba_topdown(tt_600)
        hsv_600_strict = measure_strict_vfx_hsv(dec_600)
        hsv_600_ecs = ecs.measure_forbidden_hsv_and_bg(dec_600)
        assert all(v == 0.0 for v in hsv_600_strict.values()), f"600 yasaklı HSV: {hsv_600_strict}"
        assert hsv_600_ecs["purple_magenta_ratio"] == 0.0 and hsv_600_ecs["cyan_neon_ratio"] == 0.0

        quads_600 = {
            "AuraSpeedP2_TL": dec_600[0:128, 0:128],
            "AuraDamageP2_TR": dec_600[0:128, 128:256],
            "AuraShieldP2_BL": dec_600[128:256, 0:128],
            "EclipseCrownP2_BR": dec_600[128:256, 128:256],
        }
        assert len({hashlib.sha256(q_arr.tobytes()).hexdigest() for q_arr in quads_600.values()}) == 4
        assert int(quads_600["AuraSpeedP2_TL"][48:80, 48:80, 3].max()) == 0
        assert bool(np.all(quads_600["AuraShieldP2_BL"][..., :3] <= quads_600["AuraShieldP2_BL"][..., 3:4]))
        assert np.array_equal(quads_600["EclipseCrownP2_BR"], dec_598)

        quad_channel_proof: dict[str, Any] = {}
        for q_key in ("AuraSpeedP2_TL", "AuraDamageP2_TR", "AuraShieldP2_BL"):
            qa = quads_600[q_key]
            vm = qa[..., 3] > 0
            r_le_g = int((qa[..., 0][vm] <= qa[..., 1][vm]).sum())
            b_gt_g = int((qa[..., 1][vm] < qa[..., 2][vm]).sum())
            m_rgb = qa[..., :3][vm].mean(axis=0)
            assert r_le_g == 0 and b_gt_g == 0, f"{q_key} kanal sırası ihlali: {r_le_g}, {b_gt_g}"
            assert float(m_rgb[0]) > 2.2 * float(m_rgb[1])
            quad_channel_proof[q_key] = {
                "active_px": int(vm.sum()),
                "mean_rgb": [round(float(x), 2) for x in m_rgb],
                "r_le_g_violations": r_le_g,
                "b_gt_g_violations": b_gt_g,
            }
        quad_channel_proof["EclipseCrownP2_BR"] = {
            "center_rgba": [int(x) for x in dec_598[64, 64, :4]],
            "corona_active_px": int(c_mask_598.sum()),
            "corona_mean_rgb": [round(float(x), 2) for x in mean_598],
            "corona_r_over_g": round(float(mean_598[0]) / float(mean_598[1]), 3),
            "r_le_g_violations": r_le_g_598,
            "b_gt_g_violations": b_gt_g_598,
        }

        for m_pid, exp_name, exp_sh_pid, exp_off in (
            (PID_AURA_SPEED_MAT_P2, "AuraSpeedMatP2", 17, (0.0, 0.5)),
            (PID_AURA_DAMAGE_MAT_P2, "AuraDamageMatP2", 17, (0.5, 0.5)),
            (PID_AURA_SHIELD_MAT_P2, "AuraShieldMatP2", 16, (0.0, 0.0)),
        ):
            tt_m = sf9.objects[m_pid].read_typetree()
            assert tt_m["m_Name"] == exp_name
            assert ext9[int(tt_m["m_Shader"]["m_FileID"])] == "sharedassets4.assets"
            assert int(tt_m["m_Shader"]["m_PathID"]) == exp_sh_pid
            te_m = dict((k["name"], v) for k, v in tt_m["m_SavedProperties"]["m_TexEnvs"])["_MainTex"]
            assert int(te_m["m_Texture"]["m_FileID"]) == 0 and int(te_m["m_Texture"]["m_PathID"]) == PID_ECLIPSE_AURA_ATLAS_P2
            assert (float(te_m["m_Scale"]["x"]), float(te_m["m_Scale"]["y"])) == (0.5, 0.5)
            assert (float(te_m["m_Offset"]["x"]), float(te_m["m_Offset"]["y"])) == exp_off

        # `mainData` ResourceManager sıralama, UZM-A koruma ve P1+P2 anahtar doğrulaması
        sf_md = list(UnityPy.load((tmp_apk / "mainData").read_bytes()).files.values())[0]
        ext_md = {i + 1: e.path.replace("archive:/", "").split("/")[-1].lower() for i, e in enumerate(sf_md.externals)}
        rm_map: dict[str, tuple[str, int]] = {}
        rm_sorted = False
        for o_md in sf_md.objects.values():
            if o_md.type.name == "ResourceManager":
                cont = o_md.read_typetree()["m_Container"]
                k_list = [k for k, _ in cont]
                rm_sorted = k_list == sorted(k_list)
                assert rm_sorted, "ResourceManager m_Container alfabetik sıralı değil!"
                for k, ptr in cont:
                    f_lbl = "maindata" if int(ptr["m_FileID"]) == 0 else ext_md[int(ptr["m_FileID"])]
                    rm_map[k] = (f_lbl, int(ptr["m_PathID"]))
                break

        expected_rm_targets = {
            "materials/units/auraspeedmat": PID_AURA_SPEED_MAT,
            "materials/units/auradamagemat": PID_AURA_DAMAGE_MAT,
            "materials/units/aurashieldmat": PID_AURA_SHIELD_MAT,
            "materials/buildings/eclipsecrownmat": PID_ECLIPSE_CROWN_MAT,
            "materials/buildings/eclipsecrownmatp2": PID_ECLIPSE_CROWN_MAT_P2,
            "materials/units/auraspeedmatp2": PID_AURA_SPEED_MAT_P2,
            "materials/units/auradamagematp2": PID_AURA_DAMAGE_MAT_P2,
            "materials/units/aurashieldmatp2": PID_AURA_SHIELD_MAT_P2,
        }
        for rk, exp_pid in expected_rm_targets.items():
            assert rm_map.get(rk) == ("sharedassets9.assets", exp_pid), f"Eksik/hatalı RM anahtarı {rk}: {rm_map.get(rk)}"
        for idx_s in range(6):
            sk = f"materials/buildings/stumpringsp{idx_s}"
            assert sk in rm_map, f"UZM-A RM anahtarı koruma hatası: {sk}"

        verify_summary = {
            "status": "PASS",
            "sa9_pids_verified": expected_15_pids,
            "uzma_590_597_preserved": True,
            "uzma_stumpringsp0_p5_rm_preserved": True,
            "rm_container_sorted": rm_sorted,
            "rm_uzmc_8_keys_verified": sorted(expected_rm_targets.keys()),
            "pid_598_hsv": hsv_598_strict,
            "pid_600_hsv": hsv_600_strict,
            "crimson_channel_order_r_gt_g_ge_b": quad_channel_proof,
        }
    finally:
        v_reader.zf_obb.close()
        v_reader.zf_apk.close()
        if cleanup and tmp_root.exists():
            shutil.rmtree(tmp_root)

    return {
        "apply": apply_rep_1,
        "verify": verify_summary,
        "tmp_cleaned": not tmp_root.exists(),
    }


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Faz 4 UZM-C VFX, Mermiler ve Mancınık Uzmanı")
    parser.add_argument("--self-test", action="store_true", help="/tmp/uzm_c_hotfix_* altında izole doğrulamayı çalıştır ve temizle")
    parser.add_argument("--obb-data", type=Path, default=None, help="Canlı OBB kök veya assets/bin/Data dizini")
    parser.add_argument("--apk-data", type=Path, default=None, help="Canlı APK kök veya assets/bin/Data dizini")
    args = parser.parse_args()

    if args.self_test or (args.obb_data is None and args.apk_data is None):
        rep = run_isolated_self_test(cleanup=True)
        print(json.dumps(rep, indent=2, ensure_ascii=False))
    else:
        if args.obb_data is None or args.apk_data is None:
            parser.error("Hem --obb-data hem de --apk-data verilmelidir (veya --self-test kullanın).")
        v_reader = VanillaArchiveReader()
        try:
            rep = apply_vfx_bullets_trebuchet(args.obb_data, args.apk_data, v_reader)
        finally:
            v_reader.zf_obb.close()
            v_reader.zf_apk.close()
        print(json.dumps(rep, indent=2, ensure_ascii=False))
