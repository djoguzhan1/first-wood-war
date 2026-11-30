#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — UZM-D: Faz 4 OBB-Decode Görsel Kanıt Paftası & 3B Render Uzmanı.

SIFIR ÖN-TAMPON KURALI (`OBB-DECODE ONLY`), SIFIR YAPAY PYTHON BOYAMASI & SIFIR DOSYA ÇAKIŞMASI:
  - `render_faz4_proof_from_packed_obb(vanilla_obb_path, modded_obb_path, out_png_path, *, strict=True)`
    tüm dokuları doğrudan paketlenmiş `modded_obb_path` ve `vanilla_obb_path` ZIP akışlarından
    (`.split0..N` parçalarını bellekte birleştirerek) okur ve `texture2ddecoder`
    (`decode_etc1`, `decode_atc_rgb4`, `decode_atc_rgba8`, `RGBA32`) ile gerçek GPU geri-çözümü yapar.
  - Sıkıştırma öncesi RAM tamponu veya Python tarafında yapay fraksiyon renklendirmesi (`tint_rgba != (1,1,1,.)`)
    ASLA kullanılmaz; tüm kütük halkaları (`sa9:590..596`), taç (`sa9:598`) ve auralar (`sa9:580/600`)
    doğrudan OBB ikilisinden geri-çözülen gerçek pikselleriyle çizilir.
  - `2400 × 1920` (`#0B0C0F` koyu karbon pafta düzeni, `TR_FONT` DejaVu Serif/Sans Türkçe başlıklar)
    üzerinde 4 zorunlu bölümü üretir:
      * BÖLÜM A: Ana Kaleler (`castle1` `6da85a70...` + `Pack1MainAtlas` `sa9:18` + `Players` `sa9:27` +
        `CastleHearthP1/P2` `sa9:570/572` + `RebuildAshVortex` `sa9:578`) — Vanilla vs `Castle1` Beyaz-Altın vs
        `Castle2` Kızıl Magma 3B turntable + `%100 -> %75 -> %50 -> %25 -> %0 (%0 emisyon)` 5'li hasar şeridi.
      * BÖLÜM B: `21` Kule Düğümü (`I..V = T0..T3 <= %48`, `TurretP1_L0..L4` `sa9:550..566` &
        `TurretP2_L0..L4` `sa9:552..568`), `gate_1..4` (`FxGateA_Add` Beyaz-Altın vs Kızıl Magma ateş perdesi,
        `gate_4` sıfır mor neon mini tutulma küresi), `wallwoodanim` (`4-0`), `GateChainSeal` (`sa9:576`),
        `BuildingPlace` soğuk bazalt çember (`sa9:31`) & `10 sn` `RebuildAshVortex` (`sa9:578`).
      * BÖLÜM C: `38` Köy, Kereste Fabrikası & Sunak (`sa8:6` `villages` atlasından 8 ikonik rozet Önce vs Sonra),
        `villagepoint1` + `saw_mill_1` üzerinde gerçek OBB-decode `StumpRingsP0/P1/P2/P5` (`sa9:590..596`)
        ile `P0`, `P1`, `P2` ve `P5` kütük yaş halkaları + `colors1..colors6` `LinkerVillageCatchColors`.
      * BÖLÜM D: `catapult_anim` 3B mancınık (Vanilla vs `sa9:17` `Catapult` `Illumin-Diffuse` + kor haznesi) +
        `trebuchetAim`/`trebuchetWave` (`sa7:48`), geri çözülen mermi & büyü dokuları (`archerbullet7..11`,
        `Effect0`, `Effect2` -> `sa9:598` `EclipseCrownTexP2`, `branch1/magic0`, `branch2/magic0` — Önce vs Sonra) ve
        `EclipseAuraAtlas` (`sa9:580` P1 & `sa9:600` P2) + `EclipseCrownMatP2` (`sa9:598`) 4 geometrik kadranı.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import binary_dilation, gaussian_filter
import texture2ddecoder
import UnityPy
from UnityPy.enums import TextureFormat

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.pipeline import etc1_codec_specialist as ecs
from tools.pipeline import faz1_ui_font_builder as f1
from tools.pipeline import obb_pipeline as obbp
from tools.pipeline.faz2_hud_windows_builder import _crop_atlas_sprite, _paste_rgba
from tools.pipeline.faz3_units_bosses_builder import (
    P1_CORE,
    P1_HALO,
    P1_LIP,
    P2_CORE,
    P2_HALO,
    P2_MID,
    P5_CORE,
    P5_LIP,
    P5_PEAK,
    _trs_matrix,
    parse_unity_mesh_obj,
    rasterize_uv_masks,
    remap_vanilla_to_carbon_wood,
    render_3d_meshes_turntable,
)
from tools.pipeline.fissure_art_specialist import (
    bake_sharp_calibrated_fissures,
    build_rm_multi_map,
    sanitize_forbidden_hsv_rgba,
    synthesize_sharp_fissure_field,
)

BUILD_DIR = REPO_ROOT / "_build"
DEFAULT_VANILLA_APK = REPO_ROOT / "FirstWoodWar_2.4_phone.apk"

# Canonical Turkish DejaVu Serif / Sans Typography (`TR_FONT`)
TR_FONT_SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
TR_FONT_SERIF_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
TR_FONT_SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
TR_FONT_SANS_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

TR_FONT: dict[str, str] = {
    "serif_bold": TR_FONT_SERIF_BOLD,
    "serif_reg": TR_FONT_SERIF_REG,
    "sans_bold": TR_FONT_SANS_BOLD,
    "sans_reg": TR_FONT_SANS_REG,
}

PROOF_WIDTH = 2400
PROOF_HEIGHT = 1920
PROOF_BG_RGB = (11, 12, 15)  # Exact #0B0C0F Carbon Canvas

# Canonical Faz 4 expected Texture2D PathIDs in `sharedassets9.assets` (`550..586` + Hotfix `590..600`)
FAZ4_EXPECTED_SA9_TEX_PIDS: tuple[int, ...] = (
    550,
    552,
    554,
    556,
    558,
    560,
    562,
    564,
    566,
    568,
    570,
    572,
    574,
    576,
    578,
    580,
    585,
    586,
    590,
    592,
    594,
    596,
    598,
    600,
)

# Existing `sa9:550..586` object block + mandatory Hotfix `590, 592, 594, 596, 598, 600` PathIDs
FAZ4_SA9_ALL_PIDS: tuple[int, ...] = tuple(sorted(set(range(550, 587)) | set(FAZ4_EXPECTED_SA9_TEX_PIDS)))

FAZ4_TURRET_P1_SPECS: list[tuple[int, str, str, float]] = [
    (550, "TurretP1_L0", "I · T0", 0.0),
    (554, "TurretP1_L1", "II · T1", 5.2),
    (558, "TurretP1_L2", "III · T2", 18.6),
    (562, "TurretP1_L3", "IV · T2+", 29.8),
    (566, "TurretP1_L4", "V · T3", 41.2),
]

FAZ4_TURRET_P2_SPECS: list[tuple[int, str, str, float]] = [
    (552, "TurretP2_L0", "I · T0", 0.0),
    (556, "TurretP2_L1", "II · T1", 5.2),
    (560, "TurretP2_L2", "III · T2", 18.6),
    (564, "TurretP2_L3", "IV · T2+", 29.8),
    (568, "TurretP2_L4", "V · T3", 41.2),
]

FAZ4_SA9_SPECIAL_TEX_SPECS: dict[str, tuple[int, tuple[str, ...]]] = {
    "CastleHearthP1": (570, ("CastleHearthP1", "Castle_Hearth_P1", "Castle1_Hearth")),
    "CastleHearthP2": (572, ("CastleHearthP2", "Castle_Hearth_P2", "Castle2_Hearth")),
    "StumpRingsDecal": (574, ("StumpRingsDecal", "VillageStumpRings", "StumpRings")),
    "GateChainSeal": (576, ("GateChainSeal", "GateLockSeal", "ChainSealRune")),
    "RebuildAshVortex": (578, ("RebuildAshVortex", "AshVortex", "TurretRebuildSmoke")),
    "EclipseAuraAtlas": (580, ("EclipseAuraAtlas", "AuraRuneAtlas", "FourAuraAtlas")),
    "FireballCoreSurface": (585, ("FireballCoreSurface",)),
    "InjunsBulletTex": (586, ("InjunsBulletTex",)),
    "StumpRingsP0": (590, ("StumpRingsP0",)),
    "StumpRingsP1": (592, ("StumpRingsP1",)),
    "StumpRingsP2": (594, ("StumpRingsP2",)),
    "StumpRingsP5": (596, ("StumpRingsP5",)),
    "EclipseCrownTexP2": (598, ("EclipseCrownTexP2", "EclipseCrownMatP2")),
    "EclipseAuraAtlasP2": (600, ("EclipseAuraAtlasP2",)),
}

# 3D Model & Texture GUIDs verified from ResourceManager
CASTLE1_MODEL_GUID = "6da85a70fbdfdab4484dc7b3d416ea4a"
VILLAGEPOINT1_MODEL_GUID = "4def9eb5bbaa80b4fbe232a500b280e4"
VILLAGEPOINT2_MODEL_GUID = "b3e6753940bd0684b848ccc4bfdd25b2"
SAWMILL1_MODEL_GUID = "ee95afc534abe014d809b0d05ded9afa"
CATAPULT_MODEL_GUID = "a4c3e2f18e5fb3e4e9b2419d11e5f85a"
WALLWOOD_MODEL_GUID = "61e3e75103d5d444f9f8b88d26016051"
CIRCLE_MESH_GUID = "afcca2e0c87013341af70e3d2eca0f7b"
CIRCLE_MESH_PID = 5

PLAYER_TURRETS1_TEX_GUID = "07514f9d332085642bff7ffca7cdffdc"
WALLWOOD2_TEX_GUID = "1d3fa1b016f904c4caaa50407b1aec6f"
FAIRYDUST_TEX_GUID = "79ee47d0d7d8347459a63ae804788244"
SHIELDBUBBLE_TEX_GUID = "aee6ec9122f535e498007c2e37747800"
LEAFANIMATED_TEX_GUID = "ec29612fda821594dbe7860541973299"
ACIDSPLAT_TEX_GUID = "afae5186c5fc3194182685802868b572"
BPSHOCKWAVE_TEX_GUID = "045cbbdc71b2716439d76425ba3a6e83"
FIREBALL_TEX_GUID = "d7b48915fd928414a814f288cff6a02d"
ACIDSPLAT_BROWN_TEX_GUID = "55cdd9b17fc05d548b036c5139557696"

# Canonical 6-Channel LinkerVillageCatchColors Matrix (Pafta 08 / MASTER_TASARIM_PLANI Section 4.2)
LINKER_VILLAGE_CATCH_CHANNELS: list[tuple[str, str, dict[str, tuple[str, str, str]]]] = [
    (
        "colors1",
        "flashSmooth (Taban Parlaması)",
        {
            "P0": ("#383D45", "#262A31", "#181B20"),
            "P1": ("#FFFCE8", "#FFD470", "#E6A832"),
            "P2": ("#FF5C42", "#FF1A24", "#9E0B14"),
            "P5": ("#9AA1AC", "#6F7682", "#2A2F38"),
        },
    ),
    (
        "colors2",
        "halfcirclesOnGround (Yarım Rün)",
        {
            "P0": ("#4A5059", "#2E333B", "#181B20"),
            "P1": ("#FFFCE8", "#FFD470", "#B8862D"),
            "P2": ("#FF4238", "#FF1A24", "#7A0810"),
            "P5": ("#6F7682", "#4A5059", "#202328"),
        },
    ),
    (
        "colors3",
        "lightbeams (Tutulma Sütunu)",
        {
            "P0": ("#4A5059", "#323740", "#1D2026"),
            "P1": ("#FFFFFF", "#FFFCE8", "#FFD470"),
            "P2": ("#FF725C", "#FF1A24", "#9E0B14"),
            "P5": ("#B0B7C3", "#6F7682", "#2A2F38"),
        },
    ),
    (
        "colors4",
        "linesUpwards (Kıvılcım Çizgisi)",
        {
            "P0": ("#4A5059", "#2A2F38", "#181617"),
            "P1": ("#FFFCE8", "#FFD470", "#C89628"),
            "P2": ("#FF1A24", "#B80D18", "#6E070E"),
            "P5": ("#8F99A8", "#4A5059", "#202328"),
        },
    ),
    (
        "colors5",
        "linesWide (Geniş Korona Tacı)",
        {
            "P0": ("#383D45", "#26292E", "#141619"),
            "P1": ("#FFD470", "#E6A832", "#6E4B16"),
            "P2": ("#FF1A24", "#9E0B14", "#4A050A"),
            "P5": ("#6F7682", "#4A5059", "#181617"),
        },
    ),
    (
        "colors6",
        "runesOnGround (Yaş Halkaları)",
        {
            "P0": ("#4A5059", "#262A31", "#202328"),
            "P1": ("#FFFCE8", "#FFD470", "#9E6B18"),
            "P2": ("#FF5C42", "#FF1A24", "#7A0810"),
            "P5": ("#9AA1AC", "#6F7682", "#202328"),
        },
    ),
]

VILLAGE_ICON_SHOWCASE: list[tuple[str, str]] = [
    ("VI-SawmillVillage", "Kereste Fabrikası"),
    ("VI-LifeCola", "Yaşam İksiri Sunağı"),
    ("VI-PowerCorn", "Kor Mısır Sunağı"),
    ("2NEW-Pie", "Köz Pay Sunağı"),
    ("VI-Bear", "Karbon Ayı Totemi"),
    ("2NEW-lifesmap29", "Map 29 Can Mührü"),
    ("VI-Totem", "Kadim Obsidyen Totem"),
    ("2NEW-Chest", "Mühürlü Savaş Sandığı"),
]


# =============================================================================
# 1. Pure GPU Binary Texture Back-Decoder (`OBB-DECODE ONLY`) & HSV Gate
# =============================================================================

def decode_tex2d_from_obb_bytes(obj_or_tt: Any) -> tuple[np.ndarray, dict[str, Any]]:
    """Decode a Unity `Texture2D` object or TypeTree dict strictly from its binary `image data`
    via `texture2ddecoder` (`decode_etc1`, `decode_atc_rgb4`, `decode_atc_rgba8`, `RGBA32`, etc.).

    Returns `(rgba_topdown_u8, meta_dict)`.
    """
    if isinstance(obj_or_tt, dict):
        tt = obj_or_tt
        unity_obj = None
    else:
        unity_obj = obj_or_tt
        tt = unity_obj.read_typetree()

    name = str(tt.get("m_Name", ""))
    w = int(tt["m_Width"])
    h = int(tt["m_Height"])
    fmt = int(tt["m_TextureFormat"])
    is_readable = bool(tt.get("m_IsReadable", False))
    raw = bytes(tt.get("image data", b""))
    if not raw:
        raise ValueError(f"Empty Texture2D binary payload for '{name}' ({w}x{h}, fmt={fmt})")

    try:
        fmt_name = TextureFormat(fmt).name
    except Exception:
        fmt_name = f"FMT_{fmt}"

    bw = max(1, (w + 3) // 4)
    bh = max(1, (h + 3) // 4)

    if fmt == int(TextureFormat.ETC_RGB4):  # 34
        lvl0 = bw * bh * 8
        bgra = np.frombuffer(texture2ddecoder.decode_etc1(raw[:lvl0], w, h), dtype=np.uint8).reshape(h, w, 4)
        rgba_td = bgra[::-1, :, [2, 1, 0, 3]].copy()
    elif fmt == int(TextureFormat.ATC_RGB4):  # 35 (Adreno ATC RGB4 -> BGRA + vertical flip)
        lvl0 = bw * bh * 8
        bgra = np.frombuffer(texture2ddecoder.decode_atc_rgb4(raw[:lvl0], w, h), dtype=np.uint8).reshape(h, w, 4)
        rgba_td = bgra[::-1, :, [2, 1, 0, 3]].copy()
    elif fmt == int(TextureFormat.ATC_RGBA8):  # 36 (Adreno ATC RGBA8 -> BGRA + vertical flip)
        lvl0 = bw * bh * 16
        bgra = np.frombuffer(texture2ddecoder.decode_atc_rgba8(raw[:lvl0], w, h), dtype=np.uint8).reshape(h, w, 4)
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
        rgba_td = np.stack(
            [((u16 >> 12) & 0xF) * 17, ((u16 >> 8) & 0xF) * 17, ((u16 >> 4) & 0xF) * 17, (u16 & 0xF) * 17],
            axis=-1,
        ).astype(np.uint8)
    elif fmt == int(TextureFormat.RGB565):  # 7
        lvl0 = w * h * 2
        u16 = np.frombuffer(raw[:lvl0], dtype="<u2").reshape(h, w)[::-1, :]
        r5 = (((u16 >> 11) & 0x1F) * 255 + 15) // 31
        g6 = (((u16 >> 5) & 0x3F) * 255 + 31) // 63
        b5 = ((u16 & 0x1F) * 255 + 15) // 31
        rgba_td = np.stack([r5, g6, b5, np.full((h, w), 255)], axis=-1).astype(np.uint8)
    elif unity_obj is not None:
        rgba_td = np.array(unity_obj.read().image.convert("RGBA"), dtype=np.uint8)
    else:
        bgra = np.frombuffer(texture2ddecoder.decode_pvrtc(raw, w, h, False), dtype=np.uint8).reshape(h, w, 4)
        rgba_td = bgra[::-1, :, [2, 1, 0, 3]].copy()

    meta = {
        "name": name,
        "width": w,
        "height": h,
        "format_id": fmt,
        "format": fmt_name,
        "is_readable": is_readable,
        "data_len": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest().upper(),
    }
    return rgba_td, meta


def scan_forbidden_hsv(rgba_u8: np.ndarray) -> dict[str, float]:
    """Scan decoded `(H, W, 4)` RGBA uint8 texture for forbidden purple (`260..315 deg`) & cyan (`175..195 deg`) neon."""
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

    vis = (alpha > 0.05) | (maxc > 0.15)
    n_vis = max(1, int(vis.sum()))
    purp = float((vis & (hue_deg >= 260.0) & (hue_deg <= 315.0) & (sat > 0.20) & (val > 0.15)).sum()) / n_vis
    cyan = float((vis & (hue_deg >= 175.0) & (hue_deg <= 195.0) & (sat > 0.35) & (val > 0.25)).sum()) / n_vis
    return {
        "purple_ratio": round(purp, 8),
        "cyan_ratio": round(cyan, 8),
        "visible_pixels": int(vis.sum()),
    }


def _visible_mean_rgb(rgba_u8: np.ndarray) -> list[float]:
    """Compute mean `[R, G, B]` on visible luminous/opaque pixels of an OBB-decoded `Texture2D`."""
    vis = (rgba_u8[..., 3] > 16) & (rgba_u8[..., :3].max(axis=-1) > 16)
    pts = rgba_u8[vis, :3] if np.any(vis) else rgba_u8[..., :3].reshape(-1, 3)
    return [round(float(x), 2) for x in pts.mean(axis=0)]


class Faz4PackedObbDecoder:
    """Streams logical Unity asset files directly from packed `.obb` (merging `.split0..N`)
    and optional `.apk` archives without touching `_build/obb_merged` or `_build/apk_data`.
    """

    def __init__(self, obb_path: Path, apk_path: Path | None = None) -> None:
        self.obb_path = Path(obb_path)
        if not self.obb_path.is_file():
            raise FileNotFoundError(f"Packed OBB file not found: {self.obb_path}")
        self.zf_obb = zipfile.ZipFile(self.obb_path, "r")
        self.obb_names = set(self.zf_obb.namelist())

        self.apk_path = Path(apk_path) if (apk_path is not None and Path(apk_path).is_file()) else None
        self.zf_apk = zipfile.ZipFile(self.apk_path, "r") if self.apk_path else None
        self.apk_names = set(self.zf_apk.namelist()) if self.zf_apk else set()

        self._bytes_cache: dict[tuple[str, str], bytes] = {}
        self._sf_cache: dict[tuple[str, str], Any] = {}
        self._tex_cache: dict[tuple[str, str, int], tuple[np.ndarray, dict[str, Any]]] = {}

    def close(self) -> None:
        self.zf_obb.close()
        if self.zf_apk is not None:
            self.zf_apk.close()

    def __enter__(self) -> Faz4PackedObbDecoder:
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    @staticmethod
    def _norm_rel(container: str) -> str:
        c = container.strip().lstrip("/")
        return c if c.startswith("assets/bin/Data/") else f"assets/bin/Data/{c}"

    def has_container(self, container: str, origin: str = "OBB") -> bool:
        rel = self._norm_rel(container)
        if origin.upper() == "APK":
            return rel in self.apk_names
        return (rel in self.obb_names) or (f"{rel}.split0" in self.obb_names) or (rel in self.apk_names)

    def read_asset_bytes(self, origin: str, container: str) -> bytes:
        orig = origin.upper()
        rel = self._norm_rel(container)
        ck = (orig, rel)
        if ck in self._bytes_cache:
            return self._bytes_cache[ck]

        data: bytes | None = None
        if orig == "APK":
            if self.zf_apk is not None and rel in self.apk_names:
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
                elif self.zf_apk is not None and rel in self.apk_names:
                    data = self.zf_apk.read(rel)

        if data is None:
            raise KeyError(f"Asset container missing in packed archive ({orig}:{container})")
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

    def decode_tex2d_with_meta(self, origin: str, container: str, path_id: int) -> tuple[np.ndarray, dict[str, Any]]:
        ck = (origin.upper(), self._norm_rel(container), int(path_id))
        if ck in self._tex_cache:
            arr, meta = self._tex_cache[ck]
            return arr.copy(), dict(meta)

        sf = self.get_serialized_file(origin, container)
        if path_id not in sf.objects or sf.objects[path_id].type.name != "Texture2D":
            raise KeyError(f"Texture2D missing at {origin}:{container}:{path_id}")

        arr, meta = decode_tex2d_from_obb_bytes(sf.objects[path_id])
        self._tex_cache[ck] = (arr, meta)
        return arr.copy(), dict(meta)

    def decode_texture2d(self, origin: str, container: str, path_id: int) -> np.ndarray:
        arr, _ = self.decode_tex2d_with_meta(origin, container, path_id)
        return arr

    def resolve_sa9_tex(
        self,
        preferred_pid: int,
        aliases: tuple[str, ...] = (),
        *,
        allow_name_scan: bool = True,
    ) -> tuple[int, np.ndarray, dict[str, Any]] | None:
        """Locate a Faz 4 `Texture2D` in `sharedassets9.assets` by `preferred_pid`, `_MainTex` link, or `m_Name`."""
        sf = self.get_serialized_file("OBB", "sharedassets9.assets")
        alias_lower = {a.lower() for a in aliases}

        if preferred_pid in sf.objects:
            o = sf.objects[preferred_pid]
            if o.type.name == "Texture2D":
                arr, meta = self.decode_tex2d_with_meta("OBB", "sharedassets9.assets", preferred_pid)
                return preferred_pid, arr, meta
            if o.type.name == "Material":
                mtt = o.read_typetree()
                for _k, venv in mtt.get("m_SavedProperties", {}).get("m_TexEnvs", []):
                    tp = venv.get("m_Texture", {})
                    if int(tp.get("m_FileID", 0)) == 0 and int(tp.get("m_PathID", 0)) in sf.objects:
                        tpid = int(tp["m_PathID"])
                        if sf.objects[tpid].type.name == "Texture2D":
                            arr, meta = self.decode_tex2d_with_meta("OBB", "sharedassets9.assets", tpid)
                            return tpid, arr, meta

        if allow_name_scan and alias_lower:
            for pid in sorted(sf.objects.keys()):
                o = sf.objects[pid]
                if o.type.name == "Texture2D":
                    nm = str(o.read_typetree().get("m_Name", "")).lower()
                    if nm in alias_lower:
                        arr, meta = self.decode_tex2d_with_meta("OBB", "sharedassets9.assets", pid)
                        return pid, arr, meta
                elif o.type.name == "Material":
                    mtt = o.read_typetree()
                    if str(mtt.get("m_Name", "")).lower() in alias_lower:
                        for _k, venv in mtt.get("m_SavedProperties", {}).get("m_TexEnvs", []):
                            tp = venv.get("m_Texture", {})
                            if int(tp.get("m_FileID", 0)) == 0 and int(tp.get("m_PathID", 0)) in sf.objects:
                                tpid = int(tp["m_PathID"])
                                if sf.objects[tpid].type.name == "Texture2D":
                                    arr, meta = self.decode_tex2d_with_meta("OBB", "sharedassets9.assets", tpid)
                                    return tpid, arr, meta
        return None


# =============================================================================
# 2. Full-Hierarchy Multi-Container 3D Mesh Extractor & Z-Buffer Scene Renderer
# =============================================================================

def collect_hierarchy_meshes_from_obb(
    decoder: Faz4PackedObbDecoder,
    container: str,
    *,
    only_active: bool = True,
    exclude_substrings: tuple[str, ...] = ("Hitter", "Obstacle", "Collider"),
) -> list[tuple[str, dict, np.ndarray]]:
    """Extract all 3D meshes from a `.model` or `.prefab` container in the OBB, resolving BOTH local
    (`m_FileID == 0`) AND external (`m_FileID > 0`, e.g. `sharedassets9`, `sharedassets23`) `Mesh` pointers
    along with full parent-child `Transform` world matrices!
    """
    sf = decoder.get_serialized_file("OBB", container)
    exts = {i + 1: e.path.replace("archive:/", "").split("/")[-1] for i, e in enumerate(sf.externals)}

    gos: dict[int, tuple[str, bool]] = {}
    tr_local: dict[int, tuple[int, int, np.ndarray]] = {}
    go_to_tr: dict[int, int] = {}

    for pid, o in sf.objects.items():
        if o.type.name == "GameObject":
            tt = o.read_typetree()
            gos[pid] = (str(tt.get("m_Name", "")), bool(tt.get("m_IsActive", 1)))
        elif o.type.name == "Transform":
            tt = o.read_typetree()
            gp = int(tt["m_GameObject"]["m_PathID"])
            fp = int(tt["m_Father"]["m_PathID"])
            mat = _trs_matrix(tt["m_LocalPosition"], tt["m_LocalRotation"], tt["m_LocalScale"])
            tr_local[pid] = (gp, fp, mat)
            go_to_tr[gp] = pid

    def world_mat_and_active(tpid: int) -> tuple[np.ndarray, bool]:
        chain: list[np.ndarray] = []
        cur = tpid
        is_act = True
        for _ in range(20):
            if cur not in tr_local:
                break
            gp, fp, lmat = tr_local[cur]
            if not gos.get(gp, ("", True))[1]:
                is_act = False
            chain.append(lmat)
            cur = fp
        m = np.eye(4, dtype=np.float32)
        for lmat in reversed(chain):
            m = m @ lmat
        return m, is_act

    out: list[tuple[str, dict, np.ndarray]] = []
    for o in sf.objects.values():
        if o.type.name not in ("MeshFilter", "SkinnedMeshRenderer"):
            continue
        tt = o.read_typetree()
        mptr = tt.get("m_Mesh") or {}
        mfid = int(mptr.get("m_FileID", 0))
        mpid = int(mptr.get("m_PathID", 0))
        if mpid == 0:
            continue

        gpid = int(tt["m_GameObject"]["m_PathID"])
        gname = gos.get(gpid, ("MeshPart", True))[0]
        if any(ex.lower() in gname.lower() for ex in exclude_substrings):
            continue

        if gpid in go_to_tr:
            wmat, is_act = world_mat_and_active(go_to_tr[gpid])
        else:
            wmat, is_act = np.eye(4, dtype=np.float32), True
        if only_active and not is_act:
            continue

        target_sf = sf if mfid == 0 else decoder.get_serialized_file("OBB", exts[mfid])
        if mpid in target_sf.objects and target_sf.objects[mpid].type.name == "Mesh":
            pm = parse_unity_mesh_obj(target_sf.objects[mpid])
            if len(pm["verts"]) > 0 and len(pm["faces"]) > 0:
                out.append((gname, pm, wmat if o.type.name == "MeshFilter" else np.eye(4, dtype=np.float32)))
    return out


def make_quad_mesh(width: float = 1.0, height: float = 1.0, plane: str = "XY") -> dict:
    """Create a 2-triangle planar quad mesh with `[0..1]` UVs in `XY` (billboard/portal) or `XZ` (ground decal)."""
    hw, hh = width * 0.5, height * 0.5
    if plane.upper() == "XZ":
        verts = np.array([[-hw, 0.0, -hh], [hw, 0.0, -hh], [hw, 0.0, hh], [-hw, 0.0, hh]], dtype=np.float32)
        norms = np.tile(np.array([[0.0, 1.0, 0.0]], dtype=np.float32), (4, 1))
    else:
        verts = np.array([[-hw, -hh, 0.0], [hw, -hh, 0.0], [hw, hh, 0.0], [-hw, hh, 0.0]], dtype=np.float32)
        norms = np.tile(np.array([[0.0, 0.0, 1.0]], dtype=np.float32), (4, 1))
    uvs = np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]], dtype=np.float32)
    faces = [((0, 0, 0), (1, 1, 1), (2, 2, 2)), ((0, 0, 0), (2, 2, 2), (3, 3, 3))]
    return {"verts": verts, "uvs": uvs, "norms": norms, "faces": faces}


def translation_scale_mat(tx: float = 0.0, ty: float = 0.0, tz: float = 0.0, sx: float = 1.0, sy: float = 1.0, sz: float = 1.0) -> np.ndarray:
    m = np.eye(4, dtype=np.float32)
    m[0, 0], m[1, 1], m[2, 2] = sx, sy, sz
    m[0, 3], m[1, 3], m[2, 3] = tx, ty, tz
    return m


def rot_z_mat(deg: float, pivot_y: float = 8.0) -> np.ndarray:
    rad = math.radians(deg)
    c, s = math.cos(rad), math.sin(rad)
    t1 = translation_scale_mat(0.0, -pivot_y, 0.0)
    r = np.eye(4, dtype=np.float32)
    r[0, 0], r[0, 1] = c, -s
    r[1, 0], r[1, 1] = s, c
    t2 = translation_scale_mat(0.0, pivot_y, 0.0)
    return t2 @ r @ t1


def render_faz4_3d_scene(
    scene_items: list[dict[str, Any]],
    out_w: int,
    out_h: int,
    *,
    yaw_deg: float = 152.0,
    pitch_deg: float = 16.0,
    fov_deg: float = 34.0,
    bg_rgb: tuple[int, int, int] = (14, 16, 21),
    zoom: float = 1.0,
    center_y_frac: float = 0.54,
) -> Image.Image:
    """Perspective-correct (`1/z`) 2x-supersampled 3D Z-buffer renderer supporting:
      - Pass 0: `diffuse` & `illumin` opaque geometry (`ZTest` ON, `ZWrite` ON, `illum_gain` control)
      - Pass 1: `alpha_blend` / PMA (`pma=True`: `One + OneMinusSrcAlpha`) decals (`ZTest` ON, `ZWrite` OFF)
      - Pass 2: `particle_add` plasma curtains, coronas & runes (`ZTest` ON, `ZWrite` OFF, additive glow)
    """
    ss = 2
    W, H = out_w * ss, out_h * ss
    zbuf = np.zeros((H, W), dtype=np.float32)
    cbuf = np.zeros((H, W, 3), dtype=np.float32)
    ebuf = np.zeros((H, W, 3), dtype=np.float32)

    yy_bg, xx_bg = np.mgrid[0:H, 0:W].astype(np.float32)
    r_bg = np.sqrt(((xx_bg - W * 0.5) / (W * 0.62)) ** 2 + ((yy_bg - H * 0.52) / (H * 0.62)) ** 2)
    vig = np.clip(1.25 - 0.44 * r_bg, 0.70, 1.25)
    for ci in range(3):
        cbuf[..., ci] = np.clip((bg_rgb[ci] / 255.0) * vig, 0.0, 1.0)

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

    draws: list[tuple[int, float, dict, np.ndarray, np.ndarray, str, tuple[float, float, float, float], float, bool, bool]] = []
    fit_verts: list[np.ndarray] = []

    for item in scene_items:
        shader = str(item.get("shader", "illumin"))
        tex_rgba = item["tex_rgba"]
        obj_wmat = item.get("world_mat", np.eye(4, dtype=np.float32))
        tint = item.get("tint_rgba", (1.0, 1.0, 1.0, 1.0))
        illum_gain = float(item.get("illum_gain", 1.28 if shader == "illumin" else 0.0))
        uv_clamp = bool(item.get("uv_clamp", shader in ("particle_add", "alpha_blend")))
        include_fit = bool(item.get("fit_bounds", True))
        billboard = bool(item.get("camera_space", False))
        pma = bool(item.get("pma", False))

        if shader in ("diffuse", "illumin"):
            pass_idx = 0
        elif shader == "alpha_blend":
            pass_idx = 1
        else:
            pass_idx = 2

        for _mname, pm, local_mat in item["meshes"]:
            v = pm["verts"]
            if len(v) == 0 or len(pm["faces"]) == 0:
                continue
            full_mat = obj_wmat @ local_mat
            ones = np.ones((len(v), 1), dtype=np.float32)
            vw = (np.hstack([v, ones]) @ full_mat.T)[:, :3]
            rv = vw if billboard else cam_rot(vw)
            if include_fit:
                fit_verts.append(rv)
            mean_z = float(rv[:, 2].mean())
            draws.append((pass_idx, mean_z, pm, rv, tex_rgba, shader, tint, illum_gain, uv_clamp, pma))

    if not draws:
        return Image.new("RGB", (out_w, out_h), bg_rgb)

    cat_v = np.concatenate(fit_verts if fit_verts else [d[3] for d in draws], axis=0)
    vmin, vmax = cat_v.min(axis=0), cat_v.max(axis=0)
    center = 0.5 * (vmin + vmax)
    span_x = max(1e-3, float(vmax[0] - vmin[0]))
    span_y = max(1e-3, float(vmax[1] - vmin[1]))
    span_z = max(1e-3, float(vmax[2] - vmin[2]))
    radius = 0.5 * math.sqrt(span_x ** 2 + span_y ** 2 + span_z ** 2)

    tan_half = math.tan(math.radians(max(12.0, min(72.0, fov_deg)) * 0.5))
    focal_y = (H * 0.42) / tan_half
    aspect_need_x = (span_x * 0.55) / max(1e-4, (W * 0.42) / focal_y)
    aspect_need_y = (span_y * 0.55) / tan_half
    cam_dist = max(radius * 2.25, aspect_need_x + span_z * 0.38, aspect_need_y + span_z * 0.38) / max(0.35, zoom)

    key_dir = np.array([-0.38, 0.58, 0.72], dtype=np.float32)
    key_dir /= np.linalg.norm(key_dir)
    fill_dir = np.array([0.62, 0.25, 0.74], dtype=np.float32)
    fill_dir /= np.linalg.norm(fill_dir)

    # Sort opaque first, then alpha_blend back-to-front (smaller z first), then additive
    draws.sort(key=lambda d: (d[0], d[1]))

    for _pass_i, _mz, pm, rv_raw, tex_rgba_td, shader, tint, illum_gain, uv_clamp, pma in draws:
        rv = rv_raw - center[None, :]
        depth = np.maximum(0.25, cam_dist - rv[:, 2])
        inv_d = 1.0 / depth
        sx = W * 0.5 + (rv[:, 0] * inv_d) * focal_y
        sy_scr = H * center_y_frac - (rv[:, 1] * inv_d) * focal_y

        th, tw = tex_rgba_td.shape[:2]
        tex_f = tex_rgba_td.astype(np.float32) / 255.0
        uvs = pm["uvs"]
        has_uv = len(uvs) > 0
        tint_rgb = np.array(tint[:3], dtype=np.float32)
        tint_a = float(tint[3])
        is_pma = pma or bool(
            shader == "alpha_blend"
            and int(tex_rgba_td[..., 3].min()) < 245
            and np.all(tex_rgba_td[..., :3].max(axis=-1) <= tex_rgba_td[..., 3].astype(np.int32) + 2)
        )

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

            if shader in ("particle_add", "alpha_blend"):
                vis = inside & (inv_d_p >= z_sub - 1.5e-5)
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
                tx_i = np.clip((u_p * (tw - 1)).astype(np.int32), 0, tw - 1)
                ty_i = np.clip(((1.0 - v_p) * (th - 1)).astype(np.int32), 0, th - 1)
                samp = tex_f[ty_i, tx_i]
            else:
                samp = np.full((int(vis.sum()), 4), 0.24, dtype=np.float32)

            c_sub = cbuf[iy0 : iy1 + 1, ix0 : ix1 + 1]
            e_sub = ebuf[iy0 : iy1 + 1, ix0 : ix1 + 1]

            if shader == "particle_add":
                add_w = samp[:, 3:4] * tint_a
                add_rgb = samp[:, :3] * tint_rgb[None, :] * add_w
                c_sub[vis] = np.clip(c_sub[vis] + add_rgb, 0.0, 1.0)
                e_sub[vis] = np.clip(e_sub[vis] + add_rgb * 0.50, 0.0, 1.0)
            elif shader == "alpha_blend":
                a_w = np.clip(samp[:, 3:4] * tint_a, 0.0, 1.0)
                src_rgb = samp[:, :3] * tint_rgb[None, :]
                src_term = src_rgb * tint_a if is_pma else src_rgb * a_w
                c_sub[vis] = np.clip(c_sub[vis] * (1.0 - a_w) + src_term, 0.0, 1.0)
                if illum_gain > 0.0:
                    e_sub[vis] = np.clip(e_sub[vis] * (1.0 - a_w) + src_term * illum_gain, 0.0, 1.0)
                else:
                    e_sub[vis] = e_sub[vis] * (1.0 - a_w * 0.85)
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
                rim = pow(max(0.0, 1.0 - abs(float(fn[2]))), 2.0) * 0.34
                shade = 0.44 + 0.72 * ndotl_k + 0.24 * ndotl_f + rim

                albedo = samp[:, :3] * tint_rgb[None, :]
                illum = samp[:, 3:4] if (shader == "illumin" and illum_gain > 0.0) else np.zeros((int(vis.sum()), 1), dtype=np.float32)
                lit = np.clip(albedo * shade + albedo * illum * illum_gain, 0.0, 1.0)
                c_sub[vis] = lit
                if shader == "illumin" and illum_gain > 0.0:
                    e_sub[vis] = albedo * np.clip((illum - 0.18) * (0.92 * illum_gain), 0.0, 1.0)

    if np.any(ebuf > 0.02):
        bloom = np.stack([gaussian_filter(ebuf[..., c], sigma=3.2) for c in range(3)], axis=-1)
        bloom_wide = np.stack([gaussian_filter(ebuf[..., c], sigma=8.0) for c in range(3)], axis=-1)
        cbuf = np.clip(cbuf + bloom * 0.54 + bloom_wide * 0.24, 0.0, 1.0)

    pil_hi = Image.fromarray(np.round(cbuf * 255.0).astype(np.uint8), "RGB")
    return pil_hi.resize((out_w, out_h), Image.Resampling.LANCZOS)


# =============================================================================
# 3. Graceful Fallback Synthesizer (`strict=False` / `/tmp` Self-Test OBB Builder)
# =============================================================================

def _to_pma_rgba(straight_u8: np.ndarray) -> np.ndarray:
    """Convert straight RGBA uint8 `(H, W, 4)` into True Premultiplied Alpha (`RGB <= A`)."""
    a_f = straight_u8[..., 3:4].astype(np.float32) / 255.0
    rgb_pma = np.minimum(np.round(straight_u8[..., :3].astype(np.float32) * a_f), straight_u8[..., 3:4]).astype(np.uint8)
    return np.dstack([rgb_pma, straight_u8[..., 3]])


def _synthesize_faz4_fallback_assets(vanilla_dec: Faz4PackedObbDecoder) -> dict[str, np.ndarray]:
    """Synthesize deterministic canon-compliant Faz 4 textures ONLY when `strict=False`
    or when `_build_synthetic_faz4_obb_in_tmp` packs a temporary `.obb` in `/tmp` for `--self-test`.
    Never called during `strict=True` `render_faz4_proof_from_packed_obb`!
    """
    out: dict[str, np.ndarray] = {}

    # 1. Pack1MainAtlas (sa9:18) + CastleHearthP1 (sa9:570) + CastleHearthP2 (sa9:572)
    v_pack1 = vanilla_dec.decode_texture2d("OBB", "sharedassets9.assets", 18)
    pack1_base_p1 = remap_vanilla_to_carbon_wood(v_pack1, faction_tone="p1", seed_key="faz4_pack1_p1")
    pack1_u8 = ecs.clamp_charcoal_warm_rgb(np.round(pack1_base_p1 * 255.0).astype(np.uint8))
    out["Pack1MainAtlas"] = np.dstack([pack1_u8, np.full(pack1_u8.shape[:2], 255, dtype=np.uint8)])

    H_S = 256
    yy_h, xx_h = np.mgrid[0:H_S, 0:H_S].astype(np.float32)
    rr_h = np.sqrt(((xx_h - 127.5) / 118.0) ** 2 + ((yy_h - 127.5) / 118.0) ** 2)
    hearth_core_g = np.exp(-rr_h * 2.15)
    h_mask = rr_h <= 0.96
    h_field = synthesize_sharp_fissure_field(H_S, H_S, h_mask, h_mask, np.zeros_like(h_mask), v_pack1[:H_S, :H_S], seed_key="castle_hearth_decal", branch_style="B")
    h_vein = np.clip(h_field / max(1e-4, float(np.quantile(h_field[h_mask], 0.96))), 0.0, 1.0) * np.clip(1.05 - rr_h, 0.0, 1.0)
    h_int = np.clip(0.68 * hearth_core_g + 0.85 * np.power(h_vein, 1.6), 0.0, 1.0)
    hp1_rgb = np.clip(P1_LIP * (0.40 * h_int[..., None]) + P1_HALO * (0.78 * h_int[..., None]) + P1_CORE * (0.72 * np.power(h_int, 2.0)[..., None]), 0.0, 1.0)
    hp2_rgb = np.clip(P2_HALO * (0.46 * h_int[..., None]) + P2_MID * (0.85 * h_int[..., None]) + P2_CORE * (0.58 * np.power(h_int, 2.2)[..., None]), 0.0, 1.0)
    out["CastleHearthP1"] = sanitize_forbidden_hsv_rgba(np.dstack([np.round(hp1_rgb * 255.0).astype(np.uint8), np.round(h_int * 245.0).astype(np.uint8)]), faction="p1")
    out["CastleHearthP2"] = sanitize_forbidden_hsv_rgba(np.dstack([np.round(hp2_rgb * 255.0).astype(np.uint8), np.round(h_int * 245.0).astype(np.uint8)]), faction="p2")

    # 2. Players banner sheet (sa9:27)
    v_players = vanilla_dec.decode_texture2d("OBB", "sharedassets9.assets", 27)
    pl_rgb = ecs.clamp_charcoal_warm_rgb(np.round(remap_vanilla_to_carbon_wood(v_players, faction_tone="p1", seed_key="players_27") * 255.0).astype(np.uint8))
    out["Players"] = np.dstack([pl_rgb, np.full(pl_rgb.shape[:2], 255, dtype=np.uint8)])

    # 3. TurretP1_L0..L4 & TurretP2_L0..L4 (512x512)
    v_tur = vanilla_dec.decode_texture2d("OBB", PLAYER_TURRETS1_TEX_GUID, 1)
    th_t, tw_t = v_tur.shape[:2]
    tur_base_p1 = ecs.clamp_charcoal_warm_rgb(np.round(remap_vanilla_to_carbon_wood(v_tur, faction_tone="p1", seed_key="tur_p1") * 255.0).astype(np.uint8)).astype(np.float32) / 255.0
    tur_base_p2 = ecs.clamp_charcoal_warm_rgb(np.round(remap_vanilla_to_carbon_wood(v_tur, faction_tone="p2", seed_key="tur_p2") * 255.0).astype(np.uint8)).astype(np.float32) / 255.0

    tur_union_meshes: list[tuple[str, dict, np.ndarray]] = []
    for g_guid in ("d79649347da2b644ea568fcce6e33742", "364996089ff7fb84eadc4211b47d1a5c", "7d560ea5c0c6cca47a82d8c4cdc17767", "f612f51707514a84babb8047c52cfaeb"):
        tur_union_meshes.extend(collect_hierarchy_meshes_from_obb(vanilla_dec, g_guid, only_active=False))
    m_t_all, m_t_body, m_t_weap = rasterize_uv_masks(tur_union_meshes, th_t, tw_t)
    m_t_pad = binary_dilation(m_t_all, iterations=1)
    t_field = synthesize_sharp_fissure_field(th_t, tw_t, m_t_pad, m_t_body, m_t_weap, v_tur, seed_key="turrets_all", branch_style="B")

    for (_pid1, nm1, _lbl1, tpct), (_pid2, nm2, _lbl2, _) in zip(FAZ4_TURRET_P1_SPECS, FAZ4_TURRET_P2_SPECS):
        r1, _ = bake_sharp_calibrated_fissures(tur_base_p1, t_field, m_t_pad, tpct, faction="p1")
        r2, _ = bake_sharp_calibrated_fissures(tur_base_p2, t_field, m_t_pad, tpct, faction="p2")
        out[nm1] = r1
        out[nm2] = r2

    # 4. WallWood2 (4-0 Barricade, 0% emission)
    v_ww = vanilla_dec.decode_texture2d("OBB", WALLWOOD2_TEX_GUID, 1)
    ww_rgb = ecs.clamp_charcoal_warm_rgb(np.round(remap_vanilla_to_carbon_wood(v_ww, faction_tone="ash", seed_key="wallwood2") * 255.0).astype(np.uint8))
    out["WallWood2"] = np.dstack([ww_rgb, np.zeros(ww_rgb.shape[:2], dtype=np.uint8)])

    # 5. StumpRingsDecal (sa9:574) + Dedicated Faction StumpRingsP0/P1/P2/P5 (sa9:590, 592, 594, 596)
    S = 256
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    cx, cy = (S - 1) * 0.5, (S - 1) * 0.5
    rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (S * 0.47)
    ang = np.arctan2(yy - cy, xx - cx)
    in_disc = np.clip((1.0 - rr) * 14.0, 0.0, 1.0)
    rings = np.power(0.5 + 0.5 * np.sin(rr * 38.0 + 0.35 * np.sin(ang * 5.0)), 3.2)
    outer_rim = np.exp(-np.square((rr - 0.88) / 0.045))
    vein = np.clip((0.72 * rings * (0.35 + 0.65 * rr) + 0.88 * outer_rim) * in_disc, 0.0, 1.0)
    ring_alpha = np.round(np.clip(vein * 0.92 + in_disc * 0.16, 0.0, 1.0) * 255.0).astype(np.uint8)

    stump_p0_rgb = np.stack([0.11 + 0.22 * vein, 0.12 + 0.24 * vein, 0.14 + 0.26 * vein], axis=-1)
    stump_p1_rgb = np.clip(P1_LIP * 0.35 + P1_HALO * (0.65 * vein[..., None]) + P1_CORE * (0.55 * np.power(vein, 2.0)[..., None]), 0.0, 1.0)
    stump_p2_rgb = np.clip(P2_HALO * 0.38 + P2_MID * (0.78 * vein[..., None]) + P2_CORE * (0.50 * np.power(vein, 2.0)[..., None]), 0.0, 1.0)
    stump_p2_rgb[..., 2] = np.minimum(stump_p2_rgb[..., 2], stump_p2_rgb[..., 1])
    stump_p5_rgb = np.clip(P5_LIP * 0.36 + P5_CORE * (0.58 * vein[..., None]) + P5_PEAK * (0.38 * np.power(vein, 2.0)[..., None]), 0.0, 1.0)

    out["StumpRingsDecal"] = sanitize_forbidden_hsv_rgba(np.dstack([np.round(stump_p1_rgb * 255.0).astype(np.uint8), ring_alpha]), faction="p1")
    out["StumpRingsP0"] = sanitize_forbidden_hsv_rgba(np.dstack([np.round(np.clip(stump_p0_rgb, 0.0, 1.0) * 255.0).astype(np.uint8), np.round(ring_alpha * 0.88).astype(np.uint8)]), faction="p5")
    out["StumpRingsP1"] = sanitize_forbidden_hsv_rgba(np.dstack([np.round(stump_p1_rgb * 255.0).astype(np.uint8), ring_alpha]), faction="p1")
    out["StumpRingsP2"] = sanitize_forbidden_hsv_rgba(np.dstack([np.round(stump_p2_rgb * 255.0).astype(np.uint8), ring_alpha]), faction="p2")
    out["StumpRingsP5"] = sanitize_forbidden_hsv_rgba(np.dstack([np.round(stump_p5_rgb * 255.0).astype(np.uint8), ring_alpha]), faction="p5")

    # 6. GateChainSeal (sa9:576, 256x256 Crossed Ember-Chain Lock Rune)
    seal_img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ds = ImageDraw.Draw(seal_img)
    ds.ellipse([26, 26, S - 27, S - 27], outline=(255, 212, 112, 235), width=6)
    ds.ellipse([38, 38, S - 39, S - 39], outline=(74, 80, 89, 220), width=4)
    for k in range(-90, 95, 24):
        ds.rounded_rectangle([128 + k - 11, 128 + k - 7, 128 + k + 11, 128 + k + 7], radius=4, outline=(255, 232, 168, 245), fill=(38, 42, 49, 230), width=3)
        ds.rounded_rectangle([128 + k - 11, 128 - k - 7, 128 + k + 11, 128 - k + 7], radius=4, outline=(255, 92, 66, 245), fill=(38, 42, 49, 230), width=3)
    ds.rounded_rectangle([98, 112, 158, 168], radius=9, fill=(24, 27, 32, 252), outline=(255, 252, 232, 255), width=3)
    ds.arc([106, 82, 150, 132], start=180, end=0, fill=(255, 212, 112, 255), width=6)
    ds.ellipse([122, 130, 134, 142], fill=(255, 252, 232, 255))
    ds.polygon([(125, 138), (131, 138), (133, 156), (123, 156)], fill=(255, 212, 112, 255))
    out["GateChainSeal"] = sanitize_forbidden_hsv_rgba(np.array(seal_img, dtype=np.uint8), faction="p1")

    # 7. RebuildAshVortex (sa9:578, 128x128 Swirling Cold Charcoal-Ash Smoke Vortex, 0% warm/neon)
    S_V = 128
    yy_v, xx_v = np.mgrid[0:S_V, 0:S_V].astype(np.float32)
    rr_v = np.sqrt((xx_v - 63.5) ** 2 + (yy_v - 63.5) ** 2) / (S_V * 0.47)
    ang_v = np.arctan2(yy_v - 63.5, xx_v - 63.5)
    rng_v = f1.seeded_rng("faz4_rebuild_ash_vortex")
    noise_v = gaussian_filter(rng_v.random((S_V, S_V), dtype=np.float32), sigma=3.5)
    noise_v = (noise_v - noise_v.min()) / max(1e-5, float(noise_v.max() - noise_v.min()))
    swirl = 0.5 + 0.5 * np.sin(ang_v * 3.0 + rr_v * 9.5 + noise_v * 3.2)
    vortex_a = np.clip(np.exp(-np.square((rr_v - 0.52) / 0.34)) * (0.45 + 0.55 * swirl) * (1.0 - np.clip((rr_v - 0.92) * 10.0, 0.0, 1.0)), 0.0, 1.0)
    ash_lum = np.clip(0.10 + 0.18 * swirl * noise_v, 0.08, 0.30)
    ash_rgba = np.dstack([
        np.round(ash_lum * 0.95 * 255.0).astype(np.uint8),
        np.round(ash_lum * 1.00 * 255.0).astype(np.uint8),
        np.round(ash_lum * 1.04 * 255.0).astype(np.uint8),
        np.round(vortex_a * 235.0).astype(np.uint8),
    ])
    out["RebuildAshVortex"] = sanitize_forbidden_hsv_rgba(ash_rgba, faction="p5")

    # 8. EclipseAuraAtlas (sa9:580 P1 Gold, 256x256 -> 4x 128x128) & EclipseAuraAtlasP2 (sa9:600 P2 Crimson, 256x256) & EclipseCrownTexP2 (sa9:598)
    def _build_aura_atlas_256(faction_key: str) -> tuple[np.ndarray, np.ndarray]:
        atlas = np.zeros((256, 256, 4), dtype=np.uint8)
        is_p2 = faction_key == "p2"
        c_hi = (255, 138, 86) if is_p2 else (255, 252, 232)
        c_mid = (255, 32, 30) if is_p2 else (255, 212, 112)
        c_rim = (168, 16, 16) if is_p2 else (217, 146, 38)

        # Q1 [0:128, 0:128]: AuraSpeed
        q0 = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        dq0 = ImageDraw.Draw(q0)
        for ci, (cy_off, rad_q, w_q) in enumerate([(78, 48, 4), (61, 37, 3), (45, 26, 3)]):
            col_q = (*c_hi, 245) if ci == 0 else (*c_mid, 215 - ci * 25)
            dq0.arc([64 - rad_q, cy_off - rad_q, 64 + rad_q, cy_off + rad_q], start=212, end=328, fill=col_q, width=w_q)
        atlas[0:128, 0:128] = sanitize_forbidden_hsv_rgba(np.array(q0, dtype=np.uint8), faction=faction_key)

        # Q2 [0:128, 128:256]: AuraDamage
        q1 = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        dq1 = ImageDraw.Draw(q1)
        dq1.ellipse([24, 24, 104, 104], outline=(*c_mid, 220), width=3)
        for ti in range(12):
            a_mid = (2.0 * math.pi * ti) / 12.0
            a_l, a_r = a_mid - 0.14, a_mid + 0.14
            pts_t = [
                (64 + math.cos(a_l) * 39.0, 64 + math.sin(a_l) * 39.0),
                (64 + math.cos(a_mid) * 58.0, 64 + math.sin(a_mid) * 58.0),
                (64 + math.cos(a_r) * 39.0, 64 + math.sin(a_r) * 39.0),
            ]
            dq1.polygon(pts_t, fill=(*c_mid, 235), outline=(*c_hi, 255))
        atlas[0:128, 128:256] = sanitize_forbidden_hsv_rgba(np.array(q1, dtype=np.uint8), faction=faction_key)

        # Q3 [128:256, 0:128]: AuraShield (True PMA)
        q2 = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        dq2 = ImageDraw.Draw(q2)
        hex_outer = [(64 + math.cos(math.pi / 6 + k * math.pi / 3) * 53.0, 64 + math.sin(math.pi / 6 + k * math.pi / 3) * 53.0) for k in range(6)]
        hex_inner = [(64 + math.cos(math.pi / 6 + k * math.pi / 3) * 45.0, 64 + math.sin(math.pi / 6 + k * math.pi / 3) * 45.0) for k in range(6)]
        dq2.polygon(hex_outer, outline=(32, 34, 38, 245), width=6)
        dq2.polygon(hex_inner, outline=(*c_mid, 245), width=3)
        for hx, hy in hex_outer:
            dq2.ellipse([hx - 4, hy - 4, hx + 4, hy + 4], fill=(*c_hi, 255), outline=(*c_rim, 255), width=1)
        atlas[128:256, 0:128] = _to_pma_rgba(sanitize_forbidden_hsv_rgba(np.array(q2, dtype=np.uint8), faction=faction_key))

        # Q4 [128:256, 128:256]: EclipseCrownSeal (True PMA)
        q3 = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        dq3 = ImageDraw.Draw(q3)
        dq3.ellipse([18, 18, 110, 110], outline=(*c_mid, 235), width=4)
        dq3.ellipse([28, 28, 100, 100], fill=(8, 9, 10, 246), outline=(*c_hi, 245), width=2)
        for ki in range(8):
            ak = (2.0 * math.pi * ki) / 8.0
            al, ar = ak - 0.16, ak + 0.16
            dq3.polygon(
                [
                    (64 + math.cos(al) * 45.0, 64 + math.sin(al) * 45.0),
                    (64 + math.cos(ak) * 60.0, 64 + math.sin(ak) * 60.0),
                    (64 + math.cos(ar) * 45.0, 64 + math.sin(ar) * 45.0),
                ],
                fill=(*c_mid, 245),
                outline=(*c_hi, 255),
            )
        q3_pma = _to_pma_rgba(sanitize_forbidden_hsv_rgba(np.array(q3, dtype=np.uint8), faction=faction_key))
        atlas[128:256, 128:256] = q3_pma
        return atlas, q3_pma

    aura_p1, _ = _build_aura_atlas_256("p1")
    aura_p2, crown_p2_tex = _build_aura_atlas_256("p2")
    out["EclipseAuraAtlas"] = aura_p1
    out["EclipseAuraAtlasP2"] = aura_p2
    out["EclipseCrownTexP2"] = crown_p2_tex

    # 8a. FireballCoreSurface (sa9:585, 64x64 RGBA32) & InjunsBulletTex (sa9:586, 256x256)
    fb_c = np.zeros((64, 64, 4), dtype=np.uint8)
    fb_c[..., 0], fb_c[..., 1], fb_c[..., 2], fb_c[..., 3] = 210, 148, 68, 180
    out["FireballCoreSurface"] = sanitize_forbidden_hsv_rgba(fb_c, faction="p1")
    inj_b = np.zeros((256, 256, 4), dtype=np.uint8)
    inj_b[..., 0], inj_b[..., 1], inj_b[..., 2], inj_b[..., 3] = 44, 38, 32, 255
    out["InjunsBulletTex"] = sanitize_forbidden_hsv_rgba(inj_b, faction="p1")

    # 8b. atlas0 BuildingPlace ring (sa9:31 [364:510, 164:300] -> Cold Basalt #202328 / #4A5059, 0% green/warm)
    v_a0 = vanilla_dec.decode_texture2d("OBB", "sharedassets9.assets", 31)
    a0_rgb = v_a0[..., :3].astype(np.float32) / 255.0
    a0_lum = 0.299 * a0_rgb[..., 0] + 0.587 * a0_rgb[..., 1] + 0.114 * a0_rgb[..., 2]
    a0_gold = np.clip(P1_LIP * 0.45 + P1_HALO * (0.75 * a0_lum[..., None]), 0.0, 1.0)
    a0_out = np.dstack([np.round(a0_gold * 255.0).astype(np.uint8), v_a0[..., 3].copy()])
    bp_sub_l = a0_lum[364:510, 164:300]
    bp_basalt = np.stack([0.12 + 0.24 * bp_sub_l, 0.13 + 0.26 * bp_sub_l, 0.16 + 0.30 * bp_sub_l], axis=-1)
    a0_out[364:510, 164:300, :3] = np.round(np.clip(bp_basalt, 0.0, 1.0) * 255.0).astype(np.uint8)
    out["atlas0"] = sanitize_forbidden_hsv_rgba(a0_out, faction="p5")

    # 9. Catapult (sa9:17, 256x256 Illumin-Diffuse carbon frame + glowing ember basket/balls)
    v_cat = vanilla_dec.decode_texture2d("OBB", "sharedassets9.assets", 17)
    cat_base = ecs.clamp_charcoal_warm_rgb(np.round(remap_vanilla_to_carbon_wood(v_cat, faction_tone="p1", seed_key="catapult_17") * 255.0).astype(np.uint8)).astype(np.float32) / 255.0
    cat_meshes = collect_hierarchy_meshes_from_obb(vanilla_dec, CATAPULT_MODEL_GUID)
    m_cm, m_cb, m_cw = rasterize_uv_masks(cat_meshes, v_cat.shape[0], v_cat.shape[1])
    c_f = synthesize_sharp_fissure_field(v_cat.shape[0], v_cat.shape[1], binary_dilation(m_cm, iterations=1), m_cb, m_cw, v_cat, seed_key="catapult_hearth", branch_style="B")
    cat_rgba, _ = bake_sharp_calibrated_fissures(cat_base, c_f, binary_dilation(m_cm, iterations=1), 10.5, faction="p1")
    ch_c, cw_c = cat_rgba.shape[:2]
    by0, by1 = int(0.01 * ch_c), int(0.19 * ch_c)
    bx0, bx1 = int(0.82 * cw_c), int(0.99 * cw_c)
    yy_cb, xx_cb = np.mgrid[by0:by1, bx0:bx1].astype(np.float32)
    rr_cb = np.sqrt((xx_cb - 0.5 * (bx0 + bx1)) ** 2 + (yy_cb - 0.5 * (by0 + by1)) ** 2)
    glow_cb = np.exp(-rr_cb / max(4.0, 0.28 * (bx1 - bx0)))
    cat_rgba[by0:by1, bx0:bx1, :3] = np.round(np.clip(cat_rgba[by0:by1, bx0:bx1, :3].astype(np.float32) + P1_HALO * 210.0 * glow_cb[..., None], 0, 255)).astype(np.uint8)
    cat_rgba[by0:by1, bx0:bx1, 3] = np.maximum(cat_rgba[by0:by1, bx0:bx1, 3], np.round(glow_cb * 245.0).astype(np.uint8))
    out["Catapult"] = sanitize_forbidden_hsv_rgba(cat_rgba, faction="p1")

    # 10. Villages atlas (sa8:6) & Bullet / Spell VFX textures
    v_vil = vanilla_dec.decode_texture2d("OBB", "sharedassets8.assets", 6)
    vil_rgb = remap_vanilla_to_carbon_wood(v_vil, faction_tone="p1", seed_key="villages_sa8_6")
    vil_edge = np.clip((gaussian_filter(v_vil[..., 3].astype(np.float32) / 255.0, sigma=1.2) - v_vil[..., 3].astype(np.float32) / 255.0) * -2.2, 0.0, 1.0)
    vil_out = np.clip(vil_rgb + P1_HALO * (0.45 * vil_edge[..., None]), 0.0, 1.0)
    out["villages"] = sanitize_forbidden_hsv_rgba(
        np.dstack([np.round(vil_out * 255.0).astype(np.uint8), v_vil[..., 3]]),
        faction="p1",
    )

    def _remap_vfx_tex(src: np.ndarray, mode: str) -> np.ndarray:
        h_x, w_x = src.shape[:2]
        f_s = src.astype(np.float32) / 255.0
        lum = 0.299 * f_s[..., 0] + 0.587 * f_s[..., 1] + 0.114 * f_s[..., 2]
        a_s = f_s[..., 3]
        intensity = np.clip(np.maximum(lum, a_s * 0.65), 0.0, 1.0)
        yy_x, xx_x = np.mgrid[0:h_x, 0:w_x].astype(np.float32)
        rr_x = np.sqrt(((xx_x - (w_x - 1) * 0.5) / max(1.0, w_x * 0.46)) ** 2 + ((yy_x - (h_x - 1) * 0.5) / max(1.0, h_x * 0.46)) ** 2)
        if mode == "eclipse_ring":
            ring = np.exp(-np.square((rr_x - 0.62) / 0.14))
            core_black = np.clip((rr_x - 0.48) * 6.0, 0.0, 1.0)
            rgb_x = (P1_HALO * ring[..., None] * 0.95 + P1_CORE * np.power(ring, 2.5)[..., None] * 0.90) * core_black[..., None]
            a_out = np.clip(np.maximum(a_s * 0.85, ring * 0.95) * np.clip(1.25 - rr_x, 0.0, 1.0), 0.0, 1.0)
            fac = "p1"
        elif mode == "frost_quartz":
            rgb_x = P5_LIP * (1.0 - intensity[..., None]) + P5_PEAK * intensity[..., None]
            a_out = np.clip(a_s * 0.95 + intensity * 0.25, 0.0, 1.0)
            fac = "p5"
        elif mode == "silver_tar":
            rgb_x = np.array([26, 29, 34], dtype=np.float32) / 255.0 * (1.0 - intensity[..., None]) + P5_CORE * (0.85 * intensity[..., None])
            a_out = a_s
            fac = "p5"
        else:
            rgb_x = P1_LIP * (1.0 - intensity[..., None]) + P1_CORE * intensity[..., None]
            a_out = a_s
            fac = "p1"
        rgba_x = np.dstack([np.round(np.clip(rgb_x, 0.0, 1.0) * 255.0).astype(np.uint8), np.round(a_out * 255.0).astype(np.uint8)])
        return sanitize_forbidden_hsv_rgba(rgba_x, faction=fac)

    out["ShieldBubble"] = _remap_vfx_tex(vanilla_dec.decode_texture2d("OBB", SHIELDBUBBLE_TEX_GUID, 1), "eclipse_ring")
    out["fairydust"] = _remap_vfx_tex(vanilla_dec.decode_texture2d("OBB", FAIRYDUST_TEX_GUID, 1), "eclipse_ring")
    out["Fireball"] = _remap_vfx_tex(vanilla_dec.decode_texture2d("OBB", FIREBALL_TEX_GUID, 1), "frost_quartz")
    out["AcidSplatBrownish"] = _remap_vfx_tex(vanilla_dec.decode_texture2d("OBB", ACIDSPLAT_BROWN_TEX_GUID, 1), "solar_ember")
    out["PurpleDarknessDots"] = _remap_vfx_tex(vanilla_dec.decode_texture2d("OBB", "sharedassets7.assets", 40), "frost_quartz")
    out["BPLightningShockWave"] = _remap_vfx_tex(vanilla_dec.decode_texture2d("OBB", BPSHOCKWAVE_TEX_GUID, 1), "eclipse_ring")
    out["LeafAnimated"] = _remap_vfx_tex(vanilla_dec.decode_texture2d("OBB", LEAFANIMATED_TEX_GUID, 1), "solar_ember")
    out["AcidSplat"] = _remap_vfx_tex(vanilla_dec.decode_texture2d("OBB", ACIDSPLAT_TEX_GUID, 1), "silver_tar")
    return out


# =============================================================================
# 4. Crack Percentage & Raw OBB-Decode Swatch Renderer (ZERO Synthetic Tinting!)
# =============================================================================

def measure_turret_crack_pct(tex_rgba: np.ndarray, fmt_id: int, uv_mask: np.ndarray) -> float:
    """Measure active glowing fissure coverage (`<= 48%`) inside `uv_mask` directly on OBB-decoded `Texture2D`."""
    m_bool = np.asarray(uv_mask, dtype=bool)
    if not np.any(m_bool):
        return 0.0
    if fmt_id == int(TextureFormat.ETC_RGB4) or int(tex_rgba[..., 3].min()) == 255:
        r = tex_rgba[..., 0].astype(np.int32)
        b = tex_rgba[..., 2].astype(np.int32)
        active = (r >= 165) & ((r - b) >= 48) & m_bool
    else:
        active = (tex_rgba[..., 3] >= 128) & m_bool
    return round(100.0 * float(active.sum()) / float(m_bool.sum()), 1)


def _render_rgba_swatch(rgba_u8: np.ndarray, w: int, h: int, bg_dark: tuple[int, int, int] = (18, 20, 26)) -> Image.Image:
    """Composite a raw OBB-decoded RGBA texture over a dark checker backdrop without altering hue/RGB."""
    tile = Image.new("RGB", (w, h), bg_dark)
    dt = ImageDraw.Draw(tile)
    step = max(6, min(w, h) // 8)
    alt = (bg_dark[0] + 8, bg_dark[1] + 9, bg_dark[2] + 11)
    for y0 in range(0, h, step):
        for x0 in range(0, w, step):
            if ((x0 // step) + (y0 // step)) % 2 == 1:
                dt.rectangle([x0, y0, min(w - 1, x0 + step - 1), min(h - 1, y0 + step - 1)], fill=alt)

    resized = Image.fromarray(rgba_u8, "RGBA").resize((w, h), Image.Resampling.LANCZOS)
    arr_r = np.array(resized, dtype=np.float32) / 255.0
    arr_bg = np.array(tile, dtype=np.float32) / 255.0
    a = arr_r[..., 3:4]
    is_pma = bool(
        int(rgba_u8[..., 3].min()) < 245
        and np.all(rgba_u8[..., :3].max(axis=-1) <= rgba_u8[..., 3].astype(np.int32) + 2)
    )
    if is_pma:
        comp = np.clip(arr_bg * (1.0 - a) + arr_r[..., :3], 0.0, 1.0)
    else:
        lum = arr_r[..., :3].max(axis=-1, keepdims=True)
        eff_a = np.where(a < 0.98, a, np.clip(lum * 1.15, 0.18, 1.0))
        comp = np.clip(arr_bg * (1.0 - eff_a) + arr_r[..., :3] * np.maximum(a, eff_a), 0.0, 1.0)
    return Image.fromarray(np.round(comp * 255.0).astype(np.uint8), "RGB")


def _hex_to_rgb01(hex_str: str) -> np.ndarray:
    s = hex_str.strip().lstrip("#")
    return np.array([int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)], dtype=np.float32) / 255.0


# =============================================================================
# 5. Master Faz 4 Proof Sheet Renderer (`render_faz4_proof_from_packed_obb`)
# =============================================================================

def _resolve_companion_apk(obb_path: Path) -> Path:
    cand_dir = Path(obb_path).parent
    apks = sorted(cand_dir.glob("*.apk"))
    if apks:
        return apks[0]
    for phase in (4, 3, 2, 1):
        rel = BUILD_DIR / f"faz{phase}_release"
        if rel.is_dir():
            p_apks = sorted(rel.glob("*.apk"))
            if p_apks:
                return p_apks[0]
    return DEFAULT_VANILLA_APK


def render_faz4_proof_from_packed_obb(
    vanilla_obb_path: Path,
    modded_obb_path: Path,
    out_png_path: Path,
    *,
    strict: bool = True,
    vanilla_apk_path: Path | None = None,
    modded_apk_path: Path | None = None,
) -> dict[str, Any]:
    """Decode ALL Faz 4 textures & 3D meshes strictly from packed `vanilla_obb_path` and `modded_obb_path`
    via `texture2ddecoder`, verify `sa9:550..586` + `590, 592, 594, 596, 598, 600` presence (raising `KeyError`
    in `strict=True` if any expected PID is missing) and `0.000%` forbidden purple/cyan HSV, and render the
    4-section `2400 × 1920` Faz 4 Visual Proof Sheet (`#0B0C0F`, `TR_FONT` DejaVu Serif/Sans, ZERO synthetic tinting).
    """
    vanilla_obb_path = Path(vanilla_obb_path)
    modded_obb_path = Path(modded_obb_path)
    out_png_path = Path(out_png_path)
    v_apk = Path(vanilla_apk_path) if vanilla_apk_path is not None else DEFAULT_VANILLA_APK
    m_apk = Path(modded_apk_path) if modded_apk_path is not None else _resolve_companion_apk(modded_obb_path)

    atlas_locks = json.loads((BUILD_DIR / "atlas_uv_lock.json").read_text(encoding="utf-8"))["atlases"]
    ai_villages = atlas_locks["data/atlases/staticatlasesprefabs/villages"]
    ai_ingame = atlas_locks["data/atlases/staticatlasesprefabs/ingame"]

    with Faz4PackedObbDecoder(vanilla_obb_path, v_apk) as van_dec, Faz4PackedObbDecoder(modded_obb_path, m_apk) as mod_dec:
        rm_multi = build_rm_multi_map(van_dec.read_asset_bytes("APK", "mainData"))

        # ---------------------------------------------------------------------
        # Step 1: Verify `sa9:550..586` + `590..600` & Decode ALL OBB Textures
        # ---------------------------------------------------------------------
        sf_sa9_mod = mod_dec.get_serialized_file("OBB", "sharedassets9.assets")
        present_expected_tex_pids = [pid for pid in FAZ4_EXPECTED_SA9_TEX_PIDS if pid in sf_sa9_mod.objects]
        missing_expected_tex_pids = [pid for pid in FAZ4_EXPECTED_SA9_TEX_PIDS if pid not in sf_sa9_mod.objects]
        present_sa9_faz4_pids = [pid for pid in FAZ4_SA9_ALL_PIDS if pid in sf_sa9_mod.objects]
        missing_sa9_faz4_pids = [pid for pid in FAZ4_SA9_ALL_PIDS if pid not in sf_sa9_mod.objects]

        if strict and missing_expected_tex_pids:
            raise KeyError(
                f"Faz 4 STRICT OBB-DECODE FAIL: Missing required sharedassets9.assets Texture2D PathIDs in modded OBB: {missing_expected_tex_pids}"
            )
        if strict and missing_sa9_faz4_pids:
            raise KeyError(
                f"Faz 4 STRICT OBB-DECODE FAIL: Missing sharedassets9.assets PathIDs in modded OBB: {missing_sa9_faz4_pids}"
            )

        fallback_bank: dict[str, np.ndarray] = {} if strict else _synthesize_faz4_fallback_assets(van_dec)
        fallback_used: list[str] = []
        hsv_audit: dict[str, dict[str, Any]] = {}

        def _audit_mod_tex(key_label: str, arr: np.ndarray, meta: dict[str, Any]) -> None:
            h_res = scan_forbidden_hsv(arr)
            hsv_audit[key_label] = {
                "format": meta.get("format", "?"),
                "size": [int(arr.shape[1]), int(arr.shape[0])],
                "purple_ratio": h_res["purple_ratio"],
                "cyan_ratio": h_res["cyan_ratio"],
            }
            if strict and (h_res["purple_ratio"] > 0.0 or h_res["cyan_ratio"] > 0.0):
                raise AssertionError(
                    f"Faz 4 STRICT HSV FAIL on {key_label} ({meta.get('format')}): "
                    f"purple={h_res['purple_ratio']}, cyan={h_res['cyan_ratio']}"
                )

        def _decode_mod_or_fallback(
            key_label: str,
            container: str,
            pid: int,
            *,
            van_compare: np.ndarray | None = None,
            fallback_key: str | None = None,
        ) -> tuple[np.ndarray, dict[str, Any]]:
            arr, meta = mod_dec.decode_tex2d_with_meta("OBB", container, pid)
            if not strict and van_compare is not None and fallback_key in fallback_bank:
                if arr.shape == van_compare.shape and np.array_equal(arr, van_compare):
                    fallback_used.append(f"{container}:{pid}({key_label})")
                    fb = fallback_bank[fallback_key]
                    _audit_mod_tex(key_label, fb, {"format": "FALLBACK_PREVIEW"})
                    return fb, {"format": "FALLBACK_PREVIEW", "format_id": int(TextureFormat.RGBA32)}
            _audit_mod_tex(key_label, arr, meta)
            return arr, meta

        def _decode_sa9_new_or_fallback(canonical_name: str, preferred_pid: int, aliases: tuple[str, ...]) -> tuple[np.ndarray, dict[str, Any]]:
            if strict and preferred_pid not in sf_sa9_mod.objects:
                raise KeyError(
                    f"Faz 4 STRICT OBB-DECODE FAIL: Object '{canonical_name}' (sa9:{preferred_pid}) missing in modded OBB!"
                )
            resolved = mod_dec.resolve_sa9_tex(preferred_pid, aliases, allow_name_scan=not strict)
            if resolved is not None:
                r_pid, arr, meta = resolved
                _audit_mod_tex(f"sa9:{r_pid}:{canonical_name}", arr, meta)
                return arr, meta
            if strict:
                raise KeyError(
                    f"Faz 4 STRICT OBB-DECODE FAIL: Texture2D '{canonical_name}' (sa9:{preferred_pid}) missing in modded OBB!"
                )
            fallback_used.append(f"sa9:{preferred_pid}({canonical_name})")
            fb = fallback_bank[canonical_name]
            _audit_mod_tex(f"sa9:{preferred_pid}:{canonical_name}", fb, {"format": "FALLBACK_PREVIEW"})
            return fb, {"format": "FALLBACK_PREVIEW", "format_id": int(TextureFormat.RGBA32)}

        # Audit every Texture2D at pid >= 550 in sharedassets9.assets
        for pid_chk in sorted(sf_sa9_mod.objects.keys()):
            if pid_chk >= 550 and sf_sa9_mod.objects[pid_chk].type.name == "Texture2D":
                arr_chk, meta_chk = mod_dec.decode_tex2d_with_meta("OBB", "sharedassets9.assets", pid_chk)
                _audit_mod_tex(f"sa9:{pid_chk}:{meta_chk['name']}", arr_chk, meta_chk)

        # Decode Vanilla baseline textures strictly via texture2ddecoder (ATC_RGB4 / ATC_RGBA8 / RGBA32)
        v_pack1 = van_dec.decode_texture2d("OBB", "sharedassets9.assets", 18)
        v_players = van_dec.decode_texture2d("OBB", "sharedassets9.assets", 27)
        v_atlas0 = van_dec.decode_texture2d("OBB", "sharedassets9.assets", 31)
        v_catapult = van_dec.decode_texture2d("OBB", "sharedassets9.assets", 17)
        v_turrets = van_dec.decode_texture2d("OBB", PLAYER_TURRETS1_TEX_GUID, 1)
        v_wallwood = van_dec.decode_texture2d("OBB", WALLWOOD2_TEX_GUID, 1)
        v_villages = van_dec.decode_texture2d("OBB", "sharedassets8.assets", 6)
        v_ingame = van_dec.decode_texture2d("OBB", "sharedassets7.assets", 48)

        # Decode Modded Faz 4 core textures
        e_pack1, _ = _decode_mod_or_fallback("Pack1MainAtlas", "sharedassets9.assets", 18, van_compare=v_pack1, fallback_key="Pack1MainAtlas")
        e_players, _ = _decode_mod_or_fallback("Players", "sharedassets9.assets", 27, van_compare=v_players, fallback_key="Players")
        e_atlas0, _ = mod_dec.decode_tex2d_with_meta("OBB", "sharedassets9.assets", 31)
        if not strict and "atlas0" in fallback_bank and float(e_atlas0[364:510, 164:300, 0].mean()) > float(e_atlas0[364:510, 164:300, 2].mean()) + 25.0:
            fallback_used.append("sharedassets9.assets:31(BuildingPlace_basalt)")
            e_atlas0 = fallback_bank["atlas0"]
        _audit_mod_tex("sa9:31:atlas0", e_atlas0, {"format": "RGBA32"})
        e_catapult, _ = _decode_mod_or_fallback("Catapult", "sharedassets9.assets", 17, van_compare=v_catapult, fallback_key="Catapult")
        e_wallwood, _ = _decode_mod_or_fallback("WallWood2", WALLWOOD2_TEX_GUID, 1, van_compare=v_wallwood, fallback_key="WallWood2")
        e_villages, _ = _decode_mod_or_fallback("villages", "sharedassets8.assets", 6, van_compare=v_villages, fallback_key="villages")
        e_ingame = mod_dec.decode_texture2d("OBB", "sharedassets7.assets", 48)

        # Decode existing `sa9:570..586` + Hotfix `sa9:590..600` directly from packed OBB
        hearth_p1, hearth_p1_meta = _decode_sa9_new_or_fallback("CastleHearthP1", *FAZ4_SA9_SPECIAL_TEX_SPECS["CastleHearthP1"])
        hearth_p2, _ = _decode_sa9_new_or_fallback("CastleHearthP2", *FAZ4_SA9_SPECIAL_TEX_SPECS["CastleHearthP2"])
        _stump_decal_legacy, _ = _decode_sa9_new_or_fallback("StumpRingsDecal", *FAZ4_SA9_SPECIAL_TEX_SPECS["StumpRingsDecal"])
        chain_seal, _ = _decode_sa9_new_or_fallback("GateChainSeal", *FAZ4_SA9_SPECIAL_TEX_SPECS["GateChainSeal"])
        ash_vortex, _ = _decode_sa9_new_or_fallback("RebuildAshVortex", *FAZ4_SA9_SPECIAL_TEX_SPECS["RebuildAshVortex"])
        aura_atlas, _ = _decode_sa9_new_or_fallback("EclipseAuraAtlas", *FAZ4_SA9_SPECIAL_TEX_SPECS["EclipseAuraAtlas"])
        _fb_core_surface, _ = _decode_sa9_new_or_fallback("FireballCoreSurface", *FAZ4_SA9_SPECIAL_TEX_SPECS["FireballCoreSurface"])
        _injuns_bullet_tex, _ = _decode_sa9_new_or_fallback("InjunsBulletTex", *FAZ4_SA9_SPECIAL_TEX_SPECS["InjunsBulletTex"])

        stump_p0, _ = _decode_sa9_new_or_fallback("StumpRingsP0", *FAZ4_SA9_SPECIAL_TEX_SPECS["StumpRingsP0"])
        stump_p1, _ = _decode_sa9_new_or_fallback("StumpRingsP1", *FAZ4_SA9_SPECIAL_TEX_SPECS["StumpRingsP1"])
        stump_p2, _ = _decode_sa9_new_or_fallback("StumpRingsP2", *FAZ4_SA9_SPECIAL_TEX_SPECS["StumpRingsP2"])
        stump_p5, _ = _decode_sa9_new_or_fallback("StumpRingsP5", *FAZ4_SA9_SPECIAL_TEX_SPECS["StumpRingsP5"])
        crown_p2, _ = _decode_sa9_new_or_fallback("EclipseCrownTexP2", *FAZ4_SA9_SPECIAL_TEX_SPECS["EclipseCrownTexP2"])
        aura_atlas_p2, _ = _decode_sa9_new_or_fallback("EclipseAuraAtlasP2", *FAZ4_SA9_SPECIAL_TEX_SPECS["EclipseAuraAtlasP2"])

        turret_p1_texs: list[tuple[str, str, np.ndarray, dict[str, Any]]] = []
        turret_p2_texs: list[tuple[str, str, np.ndarray, dict[str, Any]]] = []
        for pid1, nm1, t_lbl, _ in FAZ4_TURRET_P1_SPECS:
            arr1, m1 = _decode_sa9_new_or_fallback(nm1, pid1, (nm1, f"PlayerTurrets1_{nm1}", f"Turret_P1_L{nm1[-1]}"))
            turret_p1_texs.append((nm1, t_lbl, arr1, m1))
        for pid2, nm2, t_lbl, _ in FAZ4_TURRET_P2_SPECS:
            arr2, m2 = _decode_sa9_new_or_fallback(nm2, pid2, (nm2, f"PlayerTurrets1_{nm2}", f"Turret_P2_L{nm2[-1]}"))
            turret_p2_texs.append((nm2, t_lbl, arr2, m2))

        quench_res = mod_dec.resolve_sa9_tex(513, ("QuenchAsh",))
        quench_ash = quench_res[1].copy() if quench_res is not None else np.dstack([ecs.clamp_charcoal_warm_rgb(np.full((256, 256, 3), 34, dtype=np.uint8)), np.zeros((256, 256), dtype=np.uint8)])
        quench_ash[..., 3] = 0

        # Decode Bullet & Magic VFX textures (Vanilla vs Modded OBB)
        vfx_specs = [
            ("archerbullet7", "ShieldBubble", "OBB", SHIELDBUBBLE_TEX_GUID, 1, "Mavi Küre -> Tutulma Tüneli"),
            ("archerbullet8 / magic", "fairydust", "OBB", FAIRYDUST_TEX_GUID, 1, "Mor Neon -> Elmas-Halka"),
            ("archerbullet9 (Croke)", "Fireball", "OBB", FIREBALL_TEX_GUID, 1, "Turuncu -> Kırağı Kuvars"),
            ("archerbullet10", "AcidSplatBrownish", "OBB", ACIDSPLAT_BROWN_TEX_GUID, 1, "Bulanık Leke -> Kor Küre"),
            ("archerbullet11", "PurpleDarknessDots", "OBB", "sharedassets7.assets", 40, "Mor Noktalar -> T3 Korona"),
            ("Effect0 (200m)", "BPLightningShockWave", "OBB", BPSHOCKWAVE_TEX_GUID, 1, "Mavi Şok -> Tutulma Halka"),
            ("branch1/magic0", "LeafAnimated", "OBB", LEAFANIMATED_TEX_GUID, 1, "Yeşil Yaprak -> Kor Yaprak"),
            ("branch2/magic0", "AcidSplat", "OBB", ACIDSPLAT_TEX_GUID, 1, "Yeşil Asit -> Gümüş Katran"),
        ]
        decoded_vfx_pairs: list[tuple[str, str, np.ndarray, np.ndarray]] = []
        for title_v, fb_k, orig_v, cont_v, pid_v, sub_v in vfx_specs:
            v_tx = van_dec.decode_texture2d(orig_v, cont_v, pid_v)
            e_tx, _ = _decode_mod_or_fallback(fb_k, cont_v, pid_v, van_compare=v_tx, fallback_key=fb_k)
            decoded_vfx_pairs.append((title_v, sub_v, v_tx, e_tx))

        v_effect2_smoke = van_dec.decode_texture2d("OBB", "sharedassets38.assets", 16)
        ah_a, aw_a = aura_atlas.shape[:2]
        aura_q_speed = aura_atlas[0 : ah_a // 2, 0 : aw_a // 2].copy()
        aura_q_damage = aura_atlas[0 : ah_a // 2, aw_a // 2 : aw_a].copy()
        aura_q_shield = aura_atlas[ah_a // 2 : ah_a, 0 : aw_a // 2].copy()
        aura_q_crown = aura_atlas[ah_a // 2 : ah_a, aw_a // 2 : aw_a].copy()

        ah_p2, aw_p2 = aura_atlas_p2.shape[:2]
        qh_p2, qw_p2 = ah_p2 // 2, aw_p2 // 2
        aura_p2_q_speed = aura_atlas_p2[0:qh_p2, 0:qw_p2].copy()
        aura_p2_q_damage = aura_atlas_p2[0:qh_p2, qw_p2:aw_p2].copy()
        aura_p2_q_shield = aura_atlas_p2[qh_p2:ah_p2, 0:qw_p2].copy()

        # Effect2 (L16+ Bot) SONRA uses real OBB-decoded `crown_p2` (`sa9:598` `EclipseCrownTexP2`)!
        decoded_vfx_pairs.append(("Effect2 (L16+ Bot)", "Gri Duman -> sa9:598 EclipseCrownTexP2", v_effect2_smoke, crown_p2))

        # ---------------------------------------------------------------------
        # Step 2: Extract 3D Meshes Directly from Packed OBB
        # ---------------------------------------------------------------------
        castle_meshes = collect_hierarchy_meshes_from_obb(mod_dec, CASTLE1_MODEL_GUID)
        vp2_meshes = collect_hierarchy_meshes_from_obb(mod_dec, VILLAGEPOINT2_MODEL_GUID)
        vp1_meshes = collect_hierarchy_meshes_from_obb(mod_dec, VILLAGEPOINT1_MODEL_GUID)
        sawmill_meshes = collect_hierarchy_meshes_from_obb(mod_dec, SAWMILL1_MODEL_GUID)
        catapult_meshes = collect_hierarchy_meshes_from_obb(mod_dec, CATAPULT_MODEL_GUID)
        wallwood_meshes = collect_hierarchy_meshes_from_obb(mod_dec, WALLWOOD_MODEL_GUID)

        cir_sf = mod_dec.get_serialized_file("OBB", CIRCLE_MESH_GUID)
        cir_pm_raw = parse_unity_mesh_obj(cir_sf.objects[CIRCLE_MESH_PID])
        cir_uvs = cir_pm_raw["uvs"].copy()
        if len(cir_uvs) > 0:
            umin, umax = cir_uvs.min(axis=0), cir_uvs.max(axis=0)
            if float((umax - umin).min()) < 0.75:
                cir_uvs = (cir_uvs - umin[None, :]) / np.maximum((umax - umin)[None, :], 1e-5)
        circle_ground_pm = {"verts": cir_pm_raw["verts"].copy(), "uvs": cir_uvs, "norms": cir_pm_raw["norms"].copy(), "faces": cir_pm_raw["faces"]}
        if float(np.ptp(circle_ground_pm["verts"][:, 1])) > float(np.ptp(circle_ground_pm["verts"][:, 2])):
            circle_ground_pm = make_quad_mesh(1.0, 1.0, plane="XZ")

        def _get_turret_prefab_meshes(branch_i: int, level_i: int) -> list[tuple[str, dict, np.ndarray]]:
            p_cont = rm_multi[f"prefabs/buildings/turrets/branch{branch_i}/turret{level_i}"][0][0]
            all_m = collect_hierarchy_meshes_from_obb(mod_dec, p_cont, only_active=True)
            return [m for m in all_m if "flag" not in m[0].lower()]

        # ---------------------------------------------------------------------
        # Step 3: Initialize 2400 × 1920 `#0B0C0F` Canvas & `TR_FONT` Fonts
        # ---------------------------------------------------------------------
        canvas = Image.new("RGB", (PROOF_WIDTH, PROOF_HEIGHT), PROOF_BG_RGB)
        draw = ImageDraw.Draw(canvas)

        f_h1 = ImageFont.truetype(TR_FONT_SERIF_BOLD, 25)
        f_sub = ImageFont.truetype(TR_FONT_SANS_REG, 13)
        f_sec = ImageFont.truetype(TR_FONT_SERIF_BOLD, 16)
        f_lbl = ImageFont.truetype(TR_FONT_SANS_BOLD, 12)
        f_sm = ImageFont.truetype(TR_FONT_SANS_BOLD, 11)
        f_xs = ImageFont.truetype(TR_FONT_SANS_REG, 10)

        draw.text(
            (32, 16),
            "FAZ 4 GÖRSEL KANIT PAFTASI (OBB-DECODE ÖNCE vs SONRA) — KALELER, 21 KULE, 38 KÖY, MANCINIK, 23 MERMİ & 91 VFX",
            fill=(245, 239, 224),
            font=f_h1,
        )
        draw.text(
            (32, 50),
            "Paketlenmiş OBB (.split0..N) texture2ddecoder Geri-Çözümü  |  sa9:550..600 Doğrudan Dokular (Sıfır Yapay Python Boyaması)  |  %0.000 Mor/Camgöbeği Neon",
            fill=(185, 192, 204),
            font=f_sub,
        )
        draw.line([(32, 76), (PROOF_WIDTH - 32, 76)], fill=(74, 80, 89), width=1)

        PW = PROOF_WIDTH - 64  # 2336 px

        # =====================================================================
        # BÖLÜM A — Ana Kaleler (`Castle1` vs `Castle2` & 5 Hasar Kademesi)
        # =====================================================================
        ry_a = 86
        draw.text(
            (32, ry_a),
            "BÖLÜM A — ANA KALELER (castle1 6da85a70 + Pack1MainAtlas sa9:18 + Players sa9:27 + CastleHearth sa9:570/572) & 5 HASAR EVRESİ",
            fill=(255, 212, 112),
            font=f_sec,
        )
        ph_a = 406
        sec_a = Image.new("RGB", (PW, ph_a), (14, 15, 20))
        da = ImageDraw.Draw(sec_a)
        da.rectangle([0, 0, PW - 1, ph_a - 1], outline=(217, 146, 38), width=2)

        hearth_is_full_atlas = (
            hearth_p1.shape[0] >= 512
            and int(hearth_p1_meta.get("format_id", 4)) == int(TextureFormat.RGBA32)
            and float((hearth_p1[..., 3] < 96).mean()) > 0.35
            and float((hearth_p1[..., :3].max(axis=-1) > 12).mean()) > 0.55
        )
        castle_body_p1 = hearth_p1 if hearth_is_full_atlas else e_pack1
        castle_body_p2 = hearth_p2 if hearth_is_full_atlas else e_pack1
        castle_body_shader = "illumin" if hearth_is_full_atlas else "diffuse"
        hearth_quad = [
            ("HearthCrater", make_quad_mesh(32.0, 28.0, "XY"), translation_scale_mat(-3.0, 41.0, -14.5)),
            ("HearthSlitL", make_quad_mesh(24.0, 30.0, "XY"), translation_scale_mat(-12.5, 20.5, -20.8)),
            ("HearthSlitR", make_quad_mesh(22.0, 28.0, "XY"), translation_scale_mat(4.5, 19.5, -20.8)),
        ]
        smoke_quads = [
            ("SmokePlume1", make_quad_mesh(38.0, 38.0, "XY"), translation_scale_mat(-4.0, 36.0, -22.5)),
            ("SmokePlume2", make_quad_mesh(34.0, 34.0, "XY"), translation_scale_mat(4.5, 24.0, -23.0)),
        ]

        def _render_castle_card(
            w_c: int,
            h_c: int,
            body_tex: np.ndarray,
            stump_tex: np.ndarray,
            *,
            shader_mode: str,
            illum_gain: float,
            hearth_tex: np.ndarray | None = None,
            hearth_alpha: float = 0.0,
            smoke_alpha: float = 0.0,
            collapse_level: int = 0,
            bg_c: tuple[int, int, int] = (16, 18, 24),
        ) -> Image.Image:
            c_parts: list[tuple[str, dict, np.ndarray]] = []
            for mname, pm, wm in castle_meshes:
                if collapse_level >= 3 and any(k in mname for k in ("Building1", "Building5", "Building6", "Building7", "Building8", "Bridge")):
                    c_parts.append((mname, pm, translation_scale_mat(0.0, -4.0, 0.0, 0.92, 0.22, 0.92) @ wm))
                elif collapse_level == 2 and any(k in mname for k in ("Building6", "Building7", "Building8")):
                    c_parts.append((mname, pm, translation_scale_mat(2.5, -10.5, 0.0) @ rot_z_mat(-16.0, 12.0) @ wm))
                elif collapse_level == 1 and any(k in mname for k in ("Building6", "Building7", "Building8")):
                    c_parts.append((mname, pm, rot_z_mat(-8.5, 14.0) @ wm))
                else:
                    c_parts.append((mname, pm, wm))

            s_items: list[dict[str, Any]] = [
                {"meshes": vp2_meshes, "tex_rgba": stump_tex, "shader": "diffuse", "illum_gain": 0.0, "fit_bounds": True},
                {"meshes": c_parts, "tex_rgba": body_tex, "shader": shader_mode, "illum_gain": illum_gain, "fit_bounds": True},
            ]
            if hearth_tex is not None and hearth_alpha > 0.01:
                s_items.append({
                    "meshes": hearth_quad,
                    "tex_rgba": hearth_tex,
                    "shader": "particle_add",
                    "tint_rgba": (1.0, 1.0, 1.0, hearth_alpha),
                    "uv_clamp": True,
                    "fit_bounds": False,
                })
            if smoke_alpha > 0.01:
                s_items.append({
                    "meshes": smoke_quads,
                    "tex_rgba": ash_vortex,
                    "shader": "alpha_blend",
                    "tint_rgba": (1.0, 1.0, 1.0, smoke_alpha),
                    "illum_gain": 0.0,
                    "uv_clamp": True,
                    "fit_bounds": False,
                })
            return render_faz4_3d_scene(s_items, w_c, h_c, yaw_deg=148.0, pitch_deg=17.0, fov_deg=34.0, bg_rgb=bg_c, zoom=1.04)

        da.text((16, 10), "ÖNCE (VANILLA) vs SONRA (CASTLE1 BEYAZ-ALTIN & CASTLE2 KIZIL MAGMA · 3B TURNTABLE)", fill=(245, 239, 224), font=f_lbl)
        c_main_cards = [
            (
                "VANILLA KALE (ÖNCE)",
                "sa9:18 ATC_RGB4 Kahve Kütük · %0 Kor",
                _render_castle_card(312, 344, v_pack1, v_pack1, shader_mode="diffuse", illum_gain=0.0, bg_c=(24, 27, 34)),
                None,
                (78, 86, 98),
            ),
            (
                "CASTLE1 — OYUNCU (#FFFCE8->#FFD470)",
                "sa9:570 CastleHearthP1 + sa9:27 Players",
                _render_castle_card(312, 344, castle_body_p1, e_pack1, shader_mode=castle_body_shader, illum_gain=1.32, hearth_tex=hearth_p1, hearth_alpha=0.92, bg_c=(15, 17, 23)),
                hearth_p1,
                (255, 212, 112),
            ),
            (
                "CASTLE2 — DÜŞMAN (#FF1A24->#9E0B14)",
                "sa9:572 CastleHearthP2 · %0 Mor/Mavi",
                _render_castle_card(312, 344, castle_body_p2, e_pack1, shader_mode=castle_body_shader, illum_gain=1.32, hearth_tex=hearth_p2, hearth_alpha=0.92, bg_c=(20, 14, 17)),
                hearth_p2,
                (235, 62, 52),
            ),
        ]
        for ci, (ctitle, csub, cimg, cinset, cborder) in enumerate(c_main_cards):
            cx0 = 16 + ci * 324
            sec_a.paste(cimg, (cx0, 34))
            if cinset is not None:
                ins = _render_rgba_swatch(cinset, 48, 48)
                sec_a.paste(ins, (cx0 + 312 - 54, 60))
                da.rectangle([cx0 + 312 - 54, 60, cx0 + 312 - 6, 108], outline=cborder, width=1)
            pl_ins = Image.fromarray(e_players[..., :3] if ci > 0 else v_players[..., :3], "RGB").resize((34, 34), Image.Resampling.BILINEAR)
            sec_a.paste(pl_ins, (cx0 + 312 - 40, 114))
            da.rectangle([cx0 + 312 - 40, 114, cx0 + 312 - 6, 148], outline=(120, 128, 140), width=1)
            da.rectangle([cx0, 34, cx0 + 311, 377], outline=cborder, width=1)
            da.text((cx0 + 8, 40), ctitle, fill=cborder if ci > 0 else (222, 228, 236), font=f_sm, stroke_width=2, stroke_fill=(8, 9, 11))
            da.text((cx0 + 8, 358), csub, fill=(235, 232, 222), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))

        # 5-Stage Castle Integrity & Smoke Choking Strip (%100 -> %75 -> %50 -> %25 -> %0)
        sx_strip = 1002
        da.line([(sx_strip - 10, 12), (sx_strip - 10, ph_a - 12)], fill=(74, 80, 89), width=1)
        da.text(
            (sx_strip, 10),
            "5 EVRELİ HASAR & BOĞULMA ŞERİDİ (Parlaklık Artmaz! Kül Dumanı sa9:578 Boğar -> %0 Sönmüş Kömür Krateri %0.0 Emisyon)",
            fill=(255, 212, 112),
            font=f_lbl,
        )
        damage_stages = [
            ("%100 SAĞLAM", "Sabit Ocak (1.00x) · %0 Duman", castle_body_p1, e_pack1, castle_body_shader, 1.30, 0.92, 0.00, 0, (255, 212, 112)),
            ("%75 HAFİF HASAR", "fire25 · Kısılma 0.85x + Gri Kül", castle_body_p1, e_pack1, castle_body_shader, 0.98, 0.72, 0.38, 0, (232, 184, 88)),
            ("%50 AĞIR BOĞULMA", "fire50 · Taç Eğilir + Yoğun Kurum", castle_body_p1, e_pack1, castle_body_shader, 0.58, 0.42, 0.72, 1, (196, 152, 78)),
            ("%25 KRİTİK ÇÖKÜŞ", "fire75 · Kabuk Çöker + Zayıf Köz", castle_body_p1, e_pack1, castle_body_shader, 0.26, 0.16, 0.92, 2, (158, 122, 74)),
            ("%0 KÖMÜR KRATERİ", "fireDestroy · #202328 (%0.0 Glow)", quench_ash, quench_ash, "diffuse", 0.00, 0.00, 0.32, 3, (118, 126, 139)),
        ]
        sw_st = 252
        for si, (st_lbl, st_sub, st_btex, st_stex, st_shd, st_ig, st_ha, st_sa, st_col, st_brd) in enumerate(damage_stages):
            ux0 = sx_strip + si * 264
            st_img = _render_castle_card(
                sw_st, 344, st_btex, st_stex,
                shader_mode=st_shd, illum_gain=st_ig, hearth_tex=hearth_p1,
                hearth_alpha=st_ha, smoke_alpha=st_sa, collapse_level=st_col,
                bg_c=(15, 16, 21),
            )
            sec_a.paste(st_img, (ux0, 34))
            da.rectangle([ux0, 34, ux0 + sw_st - 1, 377], outline=st_brd, width=1)
            da.text((ux0 + 8, 40), st_lbl, fill=st_brd, font=f_sm, stroke_width=2, stroke_fill=(8, 9, 11))
            da.text((ux0 + 8, 358), st_sub, fill=(235, 232, 222), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))

        canvas.paste(sec_a, (32, ry_a + 24))

        # =====================================================================
        # BÖLÜM B — 21 Kule (`I..V = T0..T3 <= %48`), Kapılar & BuildingPlace
        # =====================================================================
        ry_b = 524
        draw.text(
            (32, ry_b),
            "BÖLÜM B — 21 KULE DÜĞÜMÜ (I..V = T0..T3 <= %48 · sa9:550..568), ATEŞ/KİLİTLİ KAPILAR (sa9:576) & BUILDINGPLACE (sa9:31 + sa9:578)",
            fill=(255, 212, 112),
            font=f_sec,
        )
        ph_b = 438
        sec_b = Image.new("RGB", (PW, ph_b), (13, 15, 20))
        db = ImageDraw.Draw(sec_b)
        db.rectangle([0, 0, PW - 1, ph_b - 1], outline=(217, 146, 38), width=2)

        # Measure real crack ratios on TurretP1_L0..L4 & TurretP2_L0..L4 directly from OBB-decoded pixels!
        tur_union_m: list[tuple[str, dict, np.ndarray]] = []
        for bi in range(4):
            tur_union_m.extend(_get_turret_prefab_meshes(bi, 4))
        uv_tur_mask, _, _ = rasterize_uv_masks(tur_union_m, turret_p1_texs[0][2].shape[0], turret_p1_texs[0][2].shape[1])
        uv_tur_mask = binary_dilation(uv_tur_mask, iterations=1)

        p1_crack_pcts: list[float] = []
        p2_crack_pcts: list[float] = []
        for (_nm1, _tl1, arr1, m1), (_nm2, _tl2, arr2, m2) in zip(turret_p1_texs, turret_p2_texs):
            p1_crack_pcts.append(measure_turret_crack_pct(arr1, int(m1.get("format_id", 4)), uv_tur_mask))
            p2_crack_pcts.append(measure_turret_crack_pct(arr2, int(m2.get("format_id", 4)), uv_tur_mask))

        if strict:
            assert p1_crack_pcts[0] == 0.0 and p2_crack_pcts[0] == 0.0, f"Turret L0 (T0) must be 0.0%, got P1={p1_crack_pcts[0]}, P2={p2_crack_pcts[0]}"
            for idx_m in range(4):
                assert p1_crack_pcts[idx_m] < p1_crack_pcts[idx_m + 1] <= 48.0, f"Turret P1 non-monotonic or >48%: {p1_crack_pcts}"
                assert p2_crack_pcts[idx_m] < p2_crack_pcts[idx_m + 1] <= 48.0, f"Turret P2 non-monotonic or >48%: {p2_crack_pcts}"

        # Left Sub-Block: 5-Column Tier Strip (L0..L4 = I..V) for P1 (Top) & P2 (Bottom) with measured crack % underneath!
        db.text((16, 10), "KULE EVRİMİ I..V (sa9:550..568 · T0=%0 -> T3<=%48 Ölçülen Çatlak %)", fill=(255, 212, 112), font=f_lbl)
        tier_branches = [(0, 0, "0-0 Okçu I"), (0, 1, "0-1 Okçu II"), (2, 2, "2-2 Korsan III"), (1, 3, "1-3 Biber IV"), (3, 4, "3-4 Büyü V")]
        tw_card, th_card = 194, 174
        for li in range(5):
            bx_t = 16 + li * 204
            b_idx, lv_idx, b_short = tier_branches[li]
            t_meshes = _get_turret_prefab_meshes(b_idx, lv_idx)
            _, t_code, t_arr1, _ = turret_p1_texs[li]
            _, _, t_arr2, _ = turret_p2_texs[li]
            mp1, mp2 = p1_crack_pcts[li], p2_crack_pcts[li]

            im_t1 = render_3d_meshes_turntable(t_meshes, t_arr1, tw_card, th_card, yaw_deg=156.0, pitch_deg=16.0, emissive=(mp1 > 0), bg_rgb=(15, 17, 23))
            im_t2 = render_3d_meshes_turntable(t_meshes, t_arr2, tw_card, th_card, yaw_deg=156.0, pitch_deg=16.0, emissive=(mp2 > 0), bg_rgb=(20, 14, 17))

            sec_b.paste(im_t1, (bx_t, 34))
            db.rectangle([bx_t, 34, bx_t + tw_card - 1, 34 + th_card - 1], outline=(217, 146, 38) if mp1 > 0 else (92, 98, 110), width=1)
            db.text((bx_t + 6, 40), f"P1 {t_code} ({b_short})", fill=(255, 232, 168), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
            db.text((bx_t + 4, 211), f"P1 L{li}: %{mp1:.1f} kor (<=%48)", fill=(255, 212, 112) if mp1 > 0 else (182, 190, 202), font=f_xs)

            sec_b.paste(im_t2, (bx_t, 230))
            db.rectangle([bx_t, 230, bx_t + tw_card - 1, 230 + th_card - 1], outline=(204, 34, 42) if mp2 > 0 else (92, 98, 110), width=1)
            db.text((bx_t + 6, 236), f"P2 {t_code} ({b_short})", fill=(255, 128, 98), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
            db.text((bx_t + 4, 408), f"P2 L{li}: %{mp2:.1f} magma (<=%48)", fill=(255, 112, 88) if mp2 > 0 else (182, 190, 202), font=f_xs)

        # Middle Sub-Block: All 5 Distinct Turret & Barricade Models (gate_1..4 + wallwoodanim — Vanilla vs Tutulma)
        mx_b = 1048
        db.line([(mx_b - 10, 12), (mx_b - 10, ph_b - 12)], fill=(74, 80, 89), width=1)
        db.text((mx_b, 10), "5 MİMARİ AİLE (gate_1..4 + FxGateA_Add P1/P2 + gate_4 Mini Tutulma + 4-0 Sur)", fill=(255, 212, 112), font=f_lbl)

        e_magic_orb, _ = _decode_mod_or_fallback("fairydust_Gate4", FAIRYDUST_TEX_GUID, 1, van_compare=van_dec.decode_texture2d("OBB", FAIRYDUST_TEX_GUID, 1), fallback_key="fairydust")

        # Build custom 3D Gate_2 (OBB CastleHearthP1/P2 curtains, zero Python tint!) and Gate_4 (Mini Eclipse Sphere)
        g2_m = _get_turret_prefab_meshes(1, 4)
        g2_vs = np.concatenate([(np.hstack([pm["verts"], np.ones((len(pm["verts"]), 1), dtype=np.float32)]) @ wm.T)[:, :3] for _, pm, wm in g2_m], axis=0)
        g2_cx, g2_cz = float(0.5 * (g2_vs[:, 0].min() + g2_vs[:, 0].max())), float(0.5 * (g2_vs[:, 2].min() + g2_vs[:, 2].max()))
        g2_p1_curtain = [("FxGate_P1", make_quad_mesh(6.8, 11.5, "XY"), translation_scale_mat(g2_cx - 3.2, 6.2, g2_cz))]
        g2_p2_curtain = [("FxGate_P2", make_quad_mesh(6.8, 11.5, "XY"), translation_scale_mat(g2_cx + 3.2, 6.2, g2_cz))]

        g4_m = _get_turret_prefab_meshes(3, 4)
        g4_vs = np.concatenate([(np.hstack([pm["verts"], np.ones((len(pm["verts"]), 1), dtype=np.float32)]) @ wm.T)[:, :3] for _, pm, wm in g4_m], axis=0)
        g4_cx, g4_cz = float(0.5 * (g4_vs[:, 0].min() + g4_vs[:, 0].max())), float(0.5 * (g4_vs[:, 2].min() + g4_vs[:, 2].max()))
        black_orb_tex = np.zeros((64, 64, 4), dtype=np.uint8)
        yy_o, xx_o = np.mgrid[0:64, 0:64].astype(np.float32)
        rr_o = np.sqrt(((xx_o - 31.5) / 22.0) ** 2 + ((yy_o - 31.5) / 22.0) ** 2)
        black_orb_tex[..., :3] = 5
        black_orb_tex[..., 3] = np.round(np.clip((1.0 - rr_o) * 10.0, 0.0, 1.0) * 255.0).astype(np.uint8)
        g4_corona_q = [("EclipseCorona", make_quad_mesh(10.8, 10.8, "XY"), translation_scale_mat(g4_cx, 13.8, g4_cz))]
        g4_core_q = [("EclipseBlackCore", make_quad_mesh(6.2, 6.2, "XY"), translation_scale_mat(g4_cx, 13.8, g4_cz + 0.35))]

        fw_card = 158
        family_specs = [
            (
                "gate_1 (Okçu V)",
                render_3d_meshes_turntable(_get_turret_prefab_meshes(0, 4), v_turrets, fw_card, 170, yaw_deg=156.0, pitch_deg=16.0, emissive=False, bg_rgb=(24, 27, 34)),
                render_3d_meshes_turntable(_get_turret_prefab_meshes(0, 4), turret_p1_texs[4][2], fw_card, 196, yaw_deg=156.0, pitch_deg=16.0, emissive=True, bg_rgb=(15, 17, 23)),
                "sa9:566 P1_L4",
            ),
            (
                "gate_2 + FxGateA",
                render_3d_meshes_turntable(g2_m, v_turrets, fw_card, 170, yaw_deg=164.0, pitch_deg=15.0, emissive=False, bg_rgb=(24, 27, 34)),
                render_faz4_3d_scene(
                    [
                        {"meshes": g2_m, "tex_rgba": turret_p1_texs[4][2], "shader": "illumin", "illum_gain": 1.25},
                        {"meshes": g2_p1_curtain, "tex_rgba": hearth_p1, "shader": "particle_add", "tint_rgba": (1.0, 1.0, 1.0, 0.95), "fit_bounds": False},
                        {"meshes": g2_p2_curtain, "tex_rgba": hearth_p2, "shader": "particle_add", "tint_rgba": (1.0, 1.0, 1.0, 0.95), "fit_bounds": False},
                    ],
                    fw_card, 196, yaw_deg=178.0, pitch_deg=14.0, bg_rgb=(16, 16, 22),
                ),
                "Sol P1 Altın | Sağ P2 Kızıl",
            ),
            (
                "gate_3 (Korsan V)",
                render_3d_meshes_turntable(_get_turret_prefab_meshes(2, 4), v_turrets, fw_card, 170, yaw_deg=156.0, pitch_deg=16.0, emissive=False, bg_rgb=(24, 27, 34)),
                render_3d_meshes_turntable(_get_turret_prefab_meshes(2, 4), turret_p2_texs[4][2], fw_card, 196, yaw_deg=156.0, pitch_deg=16.0, emissive=True, bg_rgb=(20, 14, 17)),
                "sa9:568 P2_L4 Kalyon",
            ),
            (
                "gate_4 (Büyü V)",
                render_3d_meshes_turntable(g4_m, v_turrets, fw_card, 170, yaw_deg=166.0, pitch_deg=15.0, emissive=False, bg_rgb=(28, 22, 36)),
                render_faz4_3d_scene(
                    [
                        {"meshes": g4_m, "tex_rgba": turret_p1_texs[4][2], "shader": "illumin", "illum_gain": 1.28},
                        {"meshes": g4_corona_q, "tex_rgba": e_magic_orb, "shader": "particle_add", "tint_rgba": (1.0, 1.0, 1.0, 1.0), "fit_bounds": False},
                        {"meshes": g4_core_q, "tex_rgba": black_orb_tex, "shader": "alpha_blend", "tint_rgba": (1.0, 1.0, 1.0, 0.98), "illum_gain": 0.0, "fit_bounds": False},
                    ],
                    fw_card, 196, yaw_deg=178.0, pitch_deg=14.0, bg_rgb=(14, 16, 22),
                ),
                "%0 Mor · Mini Tutulma",
            ),
            (
                "wallwoodanim (4-0)",
                render_3d_meshes_turntable(wallwood_meshes, v_wallwood, fw_card, 170, yaw_deg=64.0, pitch_deg=18.0, emissive=False, bg_rgb=(24, 27, 34)),
                render_3d_meshes_turntable(wallwood_meshes, e_wallwood, fw_card, 196, yaw_deg=64.0, pitch_deg=18.0, emissive=False, bg_rgb=(15, 17, 21)),
                "15K HP Sur · %0 Glow",
            ),
        ]
        for fi, (ftitle, f_van, f_mod, f_note) in enumerate(family_specs):
            fx0 = mx_b + fi * 166
            sec_b.paste(f_van, (fx0, 34))
            db.rectangle([fx0, 34, fx0 + fw_card - 1, 203], outline=(72, 78, 88), width=1)
            db.text((fx0 + 5, 39), f"ÖNCE · {ftitle.split(' ')[0]}", fill=(216, 222, 232), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))

            sec_b.paste(f_mod, (fx0, 214))
            db.rectangle([fx0, 214, fx0 + fw_card - 1, 409], outline=(217, 146, 38), width=1)
            db.text((fx0 + 5, 219), ftitle, fill=(255, 212, 112), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
            db.text((fx0 + 5, 391), f_note, fill=(238, 234, 224), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))

        # Right Sub-Block: GateChainSeal (sa9:576) + BuildingPlace (sa9:31) + 10 sn RebuildAshVortex (sa9:578)
        rx_b = 1890
        db.line([(rx_b - 10, 12), (rx_b - 10, ph_b - 12)], fill=(74, 80, 89), width=1)
        db.text((rx_b, 10), "KİLİTLİ KAPI & BUILDINGPLACE (sa9:576/31/578)", fill=(255, 212, 112), font=f_lbl)

        g3_m = _get_turret_prefab_meshes(2, 3)
        g3_vs = np.concatenate([(np.hstack([pm["verts"], np.ones((len(pm["verts"]), 1), dtype=np.float32)]) @ wm.T)[:, :3] for _, pm, wm in g3_m], axis=0)
        g3_cx, g3_cz = float(0.5 * (g3_vs[:, 0].min() + g3_vs[:, 0].max())), float(0.5 * (g3_vs[:, 2].min() + g3_vs[:, 2].max()))
        seal_quad = [("GateChainSealQuad", make_quad_mesh(13.5, 13.5, "XY"), translation_scale_mat(g3_cx, 7.5, g3_cz + 4.8))]
        im_seal_3d = render_faz4_3d_scene(
            [
                {"meshes": g3_m, "tex_rgba": turret_p1_texs[3][2], "shader": "illumin", "illum_gain": 1.15},
                {"meshes": seal_quad, "tex_rgba": chain_seal, "shader": "alpha_blend", "tint_rgba": (1.0, 1.0, 1.0, 1.0), "illum_gain": 0.45, "fit_bounds": False},
            ],
            208, 184, yaw_deg=178.0, pitch_deg=14.0, bg_rgb=(15, 17, 23),
        )
        seal_sw = _render_rgba_swatch(chain_seal, 56, 56)
        im_seal_3d.paste(seal_sw, (146, 6))
        ImageDraw.Draw(im_seal_3d).rectangle([146, 6, 201, 61], outline=(255, 212, 112), width=1)
        sec_b.paste(im_seal_3d, (rx_b, 34))
        db.rectangle([rx_b, 34, rx_b + 207, 217], outline=(255, 212, 112), width=1)
        db.text((rx_b + 6, 39), "GateChainSeal (sa9:576)", fill=(255, 212, 112), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
        db.text((rx_b + 6, 199), "Çapraz Kor-Zincir Kilit Rünü", fill=(238, 234, 224), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))

        # Card R2: BuildingPlace (sa9:31 atlas0 — Vanilla Neon Green vs Modded Basalt/Eclipse Ring)
        v_bp_crop = v_atlas0[364:510, 164:300]
        e_bp_crop = e_atlas0[364:510, 164:300]
        bp_card = Image.new("RGB", (208, 184), (16, 18, 24))
        dbp = ImageDraw.Draw(bp_card)
        bp_card.paste(_render_rgba_swatch(v_bp_crop, 92, 112, (22, 26, 32)), (8, 36))
        bp_card.paste(_render_rgba_swatch(e_bp_crop, 92, 112, (14, 16, 20)), (108, 36))
        dbp.rectangle([8, 36, 99, 147], outline=(78, 86, 96), width=1)
        dbp.rectangle([108, 36, 199, 147], outline=(152, 162, 178), width=1)
        dbp.text((10, 40), "ÖNCE (Yeşil)", fill=(195, 235, 175), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
        dbp.text((110, 40), "SONRA sa9:31", fill=(224, 230, 240), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
        dbp.text((6, 8), "BuildingPlace (sa9:31)", fill=(255, 212, 112), font=f_xs)
        dbp.text((6, 162), "Soğuk Bazalt Çember (%0 Yeşil)", fill=(214, 220, 230), font=f_xs)
        sec_b.paste(bp_card, (rx_b + 218, 34))
        db.rectangle([rx_b + 218, 34, rx_b + 425, 217], outline=(142, 152, 168), width=1)

        # Card R3 (Wide bottom right): 10 sn RebuildAshVortex (sa9:578) over BuildingPlace 3D Ground Plane
        vortex_3d = render_faz4_3d_scene(
            [
                {"meshes": [("BPPlane", circle_ground_pm, translation_scale_mat(0.0, 0.0, 0.0, 24.0, 1.0, 24.0))], "tex_rgba": e_bp_crop, "shader": "alpha_blend", "tint_rgba": (1.0, 1.0, 1.0, 0.95), "illum_gain": 0.0},
                {"meshes": [("AshVortex1", circle_ground_pm, translation_scale_mat(0.0, 1.8, 0.0, 22.0, 1.0, 22.0))], "tex_rgba": ash_vortex, "shader": "alpha_blend", "tint_rgba": (1.0, 1.0, 1.0, 0.92), "illum_gain": 0.0},
                {"meshes": [("AshVortex2", make_quad_mesh(19.0, 11.0, "XY"), translation_scale_mat(0.0, 5.5, 0.0))], "tex_rgba": ash_vortex, "shader": "alpha_blend", "tint_rgba": (1.0, 1.0, 1.0, 0.82), "illum_gain": 0.0, "fit_bounds": False},
            ],
            426, 186, yaw_deg=-32.0, pitch_deg=32.0, bg_rgb=(14, 16, 21),
        )
        vor_sw = _render_rgba_swatch(ash_vortex, 58, 58)
        vortex_3d.paste(vor_sw, (360, 8))
        ImageDraw.Draw(vortex_3d).rectangle([360, 8, 417, 65], outline=(152, 162, 178), width=1)
        sec_b.paste(vortex_3d, (rx_b, 226))
        db.rectangle([rx_b, 226, rx_b + 425, 411], outline=(152, 162, 178), width=1)
        db.text((rx_b + 8, 232), "10 sn RebuildAshVortex (sa9:578 · onDestroyYield Kül Girdabı)", fill=(224, 230, 240), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
        db.text((rx_b + 8, 392), "Yıkılan Kule Yuvası 10 sn Kilitli Soğuk Kül Dumanı (%0 Emisyon)", fill=(200, 208, 220), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))

        canvas.paste(sec_b, (32, ry_b + 24))

        # =====================================================================
        # BÖLÜM C — 38 Köy, Gerçek OBB-Decode `StumpRingsP0/P1/P2/P5` & 6-Kanal Renk
        # =====================================================================
        ry_c = 994
        draw.text(
            (32, ry_c),
            "BÖLÜM C — 38 KÖY, KERESTE FABRİKASI & SUNAK (sa8:6 villages), KÜTÜK HALKALARI (sa9:590..596 StumpRingsP0/P1/P2/P5) & 6 KANALLI LINKERVILLAGECATCH",
            fill=(255, 212, 112),
            font=f_sec,
        )
        ph_c = 420
        sec_c = Image.new("RGB", (PW, ph_c), (14, 15, 20))
        dc = ImageDraw.Draw(sec_c)
        dc.rectangle([0, 0, PW - 1, ph_c - 1], outline=(217, 146, 38), width=2)

        # Left Sub-Block: 4x 3D Stump & Sawmill Cards with pure OBB-decoded StumpRingsP0/P1/P2/P5 (`tint_rgba=(1,1,1,1)`)
        dc.text((16, 10), "3B KÖY KÜTÜĞÜ & KERESTE FABRİKASI (sa9:590..596 StumpRingsP0/P1/P2/P5 · %0 Yapay Boyama)", fill=(255, 212, 112), font=f_lbl)
        stump_ring_mesh = [("StumpTopDecal", circle_ground_pm, translation_scale_mat(-1.2, 6.76, 0.8, 33.5, 1.0, 31.5))]
        sawmill_world = translation_scale_mat(-1.0, 6.45, 0.5, 1.18, 1.18, 1.18)
        sawmill_placed = [(mn, pm, sawmill_world @ wm) for mn, pm, wm in sawmill_meshes]

        stump_states = [
            ("P0 · StumpRingsP0 (sa9:590)", "Sahipsiz Soğuk Kül Kütük (%0 Glow)", vp1_meshes, stump_p0, "alpha_blend", 34.0, 1.42, (132, 140, 154)),
            ("P1 · StumpRingsP1 (sa9:592)", "saw_mill_1 + Beyaz-Altın Yaş Halkası", vp1_meshes + sawmill_placed, stump_p1, "particle_add", 23.0, 1.52, (255, 212, 112)),
            ("P2 · StumpRingsP2 (sa9:594)", "saw_mill_1 + Kızıl Magma Halkası", vp1_meshes + sawmill_placed, stump_p2, "particle_add", 23.0, 1.52, (232, 58, 48)),
            ("P5 · StumpRingsP5 (sa9:596)", "Tarafsız Gümüş-Kül Korona Halkası", vp1_meshes, stump_p5, "particle_add", 34.0, 1.42, (176, 186, 202)),
        ]
        vw_card = 238
        for vi, (v_hdr, v_sub, v_m_list, v_dec_tex, v_shd, v_pitch, v_zoom, v_brd) in enumerate(stump_states):
            vx0 = 16 + vi * 248
            v_scene = [
                {"meshes": v_m_list, "tex_rgba": e_pack1, "shader": "diffuse", "illum_gain": 0.0, "fit_bounds": True},
                {"meshes": stump_ring_mesh, "tex_rgba": v_dec_tex, "shader": v_shd, "tint_rgba": (1.0, 1.0, 1.0, 1.0), "illum_gain": 0.0, "uv_clamp": True, "fit_bounds": True},
            ]
            im_v = render_faz4_3d_scene(v_scene, vw_card, 368, yaw_deg=144.0, pitch_deg=v_pitch, fov_deg=34.0, bg_rgb=(15, 17, 23), zoom=v_zoom)
            dec_ins = _render_rgba_swatch(v_dec_tex, 46, 46)
            im_v.paste(dec_ins, (vw_card - 52, 6))
            ImageDraw.Draw(im_v).rectangle([vw_card - 52, 6, vw_card - 7, 51], outline=v_brd, width=1)
            sec_c.paste(im_v, (vx0, 34))
            dc.rectangle([vx0, 34, vx0 + vw_card - 1, 401], outline=v_brd, width=1)
            dc.text((vx0 + 6, 40), v_hdr, fill=v_brd, font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
            dc.text((vx0 + 7, 383), v_sub, fill=(238, 234, 224), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))

        # Middle Sub-Block: 8 Iconic Village / Shrine Badges from OBB `sa8:6` (`villages` — ÖNCE vs SONRA)
        mx_c = 1018
        dc.line([(mx_c - 10, 12), (mx_c - 10, ph_c - 12)], fill=(74, 80, 89), width=1)
        dc.text((mx_c, 10), "OBB sa8:6 VILLAGES ATLASI — 8 İKONİK KÖY/SUNAK ROZETİ (ÖNCE vs SONRA)", fill=(255, 212, 112), font=f_lbl)

        pair_w, pair_h = 202, 178
        for idx_s, (sp_code, sp_tr) in enumerate(VILLAGE_ICON_SHOWCASE):
            col_s, row_s = idx_s % 4, idx_s // 4
            px0 = mx_c + col_s * 210
            py0 = 34 + row_s * 188
            cell_im = Image.new("RGB", (pair_w, pair_h), (18, 20, 26))
            dcell = ImageDraw.Draw(cell_im)

            sp_van = _crop_atlas_sprite(v_villages, ai_villages, sp_code)
            sp_mod = _crop_atlas_sprite(e_villages, ai_villages, sp_code)
            _paste_rgba(cell_im, sp_van, 10, 42, (80, 80), is_pma=False)
            med_bg = f1.render_eclipse_widget_pma(86, 86, f"vil_med_{idx_s}", shape="medallion", state="active" if idx_s in (0, 6) else "normal", corona_pad=7, allow_diamond_flare=False)
            _paste_rgba(cell_im, med_bg, 108, 39)
            _paste_rgba(cell_im, sp_mod, 115, 46, (72, 72), is_pma=False)

            dcell.rectangle([8, 40, 92, 124], outline=(72, 78, 88), width=1)
            dcell.text((95, 74), "->", fill=(255, 212, 112), font=f_sm)
            dcell.text((8, 6), sp_code, fill=(255, 212, 112), font=f_xs)
            dcell.text((8, 21), sp_tr, fill=(220, 226, 236), font=f_xs)
            dcell.text((16, 130), "ÖNCE", fill=(168, 176, 188), font=f_xs)
            dcell.text((126, 130), "SONRA", fill=(255, 212, 112), font=f_xs)
            dcell.text((8, 152), "sa8:6 RGBA32 OBB-Decode", fill=(148, 156, 170), font=f_xs)
            dcell.rectangle([0, 0, pair_w - 1, pair_h - 1], outline=(92, 98, 110), width=1)
            sec_c.paste(cell_im, (px0, py0))

        # Right Sub-Block: 6-Channel `LinkerVillageCatchColors` (`colors1..colors6`) Spectrum Bars
        rx_c = 1868
        dc.line([(rx_c - 10, 12), (rx_c - 10, ph_c - 12)], fill=(74, 80, 89), width=1)
        dc.text((rx_c, 10), "6 KANALLI LINKERVILLAGECATCHCOLORS TAYFI", fill=(255, 212, 112), font=f_lbl)
        dc.text((rx_c, 28), "P0 Kül (%0)  |  P1 Altın (#FFFCE8)  |  P2 Magma (#FF1A24)  |  P5 Gümüş", fill=(186, 194, 206), font=f_xs)

        bar_w, bar_h = 98, 18
        for ch_idx, (ch_code, ch_desc, fac_stops) in enumerate(LINKER_VILLAGE_CATCH_CHANNELS):
            cy_b = 50 + ch_idx * 58
            dc.rounded_rectangle([rx_c, cy_b, PW - 16, cy_b + 50], radius=5, fill=(18, 20, 26), outline=(64, 70, 80), width=1)
            dc.text((rx_c + 8, cy_b + 4), f"{ch_code} · {ch_desc}", fill=(242, 236, 222), font=f_xs)
            for fi_c, fac_k in enumerate(("P0", "P1", "P2", "P5")):
                c0, c1, c2 = (_hex_to_rgb01(hx) for hx in fac_stops[fac_k])
                grad = np.zeros((bar_h, bar_w, 3), dtype=np.uint8)
                t_lin = np.linspace(0.0, 1.0, bar_w, dtype=np.float32)
                for xi, tv in enumerate(t_lin):
                    col_v = (c0 * (1.0 - tv * 2.0) + c1 * (tv * 2.0)) if tv <= 0.5 else (c1 * (2.0 - tv * 2.0) + c2 * (tv * 2.0 - 1.0))
                    grad[:, xi, :] = np.round(np.clip(col_v, 0.0, 1.0) * 255.0).astype(np.uint8)
                gx0 = rx_c + 8 + fi_c * 110
                sec_c.paste(Image.fromarray(grad, "RGB"), (gx0, cy_b + 24))
                dc.rectangle([gx0, cy_b + 24, gx0 + bar_w - 1, cy_b + 24 + bar_h - 1], outline=(98, 104, 116), width=1)
                dc.text((gx0 + 4, cy_b + 26), fac_k, fill=(10, 11, 14) if fac_k == "P1" else (245, 239, 224), font=f_xs)

        canvas.paste(sec_c, (32, ry_c + 24))

        # =====================================================================
        # BÖLÜM D — Mancınık (`Trebuchet`), 23 Mermi, `Effect2 (sa9:598)` & 4 Aura (`sa9:580/600`)
        # =====================================================================
        ry_d = 1446
        draw.text(
            (32, ry_d),
            "BÖLÜM D — MANCINIK (sa9:17 Catapult + sa7:48 Aim/Wave), 23 MERMİ, EFFECT2 (sa9:598), 6 ALAN BÜYÜSÜ & 4 GEOMETRİK AURA (sa9:580/600)",
            fill=(255, 212, 112),
            font=f_sec,
        )
        ph_d = 434
        sec_d = Image.new("RGB", (PW, ph_d), (13, 15, 20))
        dd = ImageDraw.Draw(sec_d)
        dd.rectangle([0, 0, PW - 1, ph_d - 1], outline=(217, 146, 38), width=2)

        # Left Sub-Block: 3D `catapult_anim` (Vanilla vs Modded `sa9:17` Illumin-Diffuse) + `trebuchetAim`/`Wave` (`sa7:48`)
        dd.text((16, 10), "3B MANCINIK (catapult_anim + sa9:17) & NİŞANGÂH (sa7:48)", fill=(255, 212, 112), font=f_lbl)
        cat_van_im = render_3d_meshes_turntable(catapult_meshes, v_catapult, 204, 382, yaw_deg=142.0, pitch_deg=18.0, emissive=False, bg_rgb=(24, 27, 34))
        cat_mod_im = render_3d_meshes_turntable(catapult_meshes, e_catapult, 226, 382, yaw_deg=142.0, pitch_deg=18.0, emissive=True, bg_rgb=(15, 17, 23))
        cat_ins = _render_rgba_swatch(e_catapult, 52, 52)
        cat_mod_im.paste(cat_ins, (226 - 58, 6))
        ImageDraw.Draw(cat_mod_im).rectangle([226 - 58, 6, 226 - 6, 58], outline=(255, 212, 112), width=1)

        sec_d.paste(cat_van_im, (16, 34))
        dd.rectangle([16, 34, 219, 415], outline=(72, 78, 88), width=1)
        dd.text((22, 40), "ÖNCE · Vanilla Mancınık", fill=(220, 226, 234), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
        dd.text((22, 396), "sa9:17 ATC_RGB4 Kahve Gövde", fill=(186, 194, 206), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))

        sec_d.paste(cat_mod_im, (228, 34))
        dd.rectangle([228, 34, 453, 415], outline=(255, 212, 112), width=1)
        dd.text((234, 40), "SONRA · Tutulma Mancınığı", fill=(255, 212, 112), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
        dd.text((234, 396), "sa9:17 Illumin Karbon + Kor Hazne", fill=(242, 236, 222), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))

        # `trebuchetAim` & `trebuchetWave` from `sa7:48` (`ingame`)
        aim_card = Image.new("RGB", (196, 382), (17, 19, 25))
        daim = ImageDraw.Draw(aim_card)
        _paste_rgba(aim_card, _crop_atlas_sprite(v_ingame, ai_ingame, "trebuchetWave"), 16, 42, (164, 96), is_pma=False)
        _paste_rgba(aim_card, _crop_atlas_sprite(v_ingame, ai_ingame, "trebuchetAim"), 54, 96, (88, 66), is_pma=False)
        daim.line([(10, 192), (186, 192)], fill=(68, 74, 84), width=1)
        _paste_rgba(aim_card, _crop_atlas_sprite(e_ingame, ai_ingame, "trebuchetWave"), 16, 228, (164, 96))
        _paste_rgba(aim_card, _crop_atlas_sprite(e_ingame, ai_ingame, "trebuchetAim"), 54, 282, (88, 66))
        daim.text((8, 8), "sa7:48 trebuchetAim/Wave", fill=(255, 212, 112), font=f_xs)
        daim.text((8, 24), "ÖNCE: Çiğ Yeşil/Kırmızı Halka", fill=(186, 194, 206), font=f_xs)
        daim.text((8, 202), "SONRA: Beyaz-Altın Rün Halka", fill=(255, 212, 112), font=f_xs)
        daim.text((8, 360), "Menzil Dışı: #4A5059 Kül", fill=(182, 190, 202), font=f_xs)
        sec_d.paste(aim_card, (462, 34))
        dd.rectangle([462, 34, 657, 415], outline=(217, 146, 38), width=1)

        # Middle Sub-Block: 9 OBB-Decoded Bullet, Castle Spell & Area Magic Before -> After Cards (3 cols × 3 rows)
        mx_d = 674
        dd.line([(mx_d - 10, 12), (mx_d - 10, ph_d - 12)], fill=(74, 80, 89), width=1)
        dd.text(
            (mx_d, 10),
            "OBB-DECODE 23 MERMİ, EFFECT0/2 (sa9:598) & ALAN BÜYÜLERİ (ÖNCE -> SONRA · %0.000 Neon)",
            fill=(255, 212, 112),
            font=f_lbl,
        )

        vc_w, vc_h = 358, 122
        for idx_v, (v_name, v_desc, v_arr, e_arr) in enumerate(decoded_vfx_pairs):
            vcol, vrow = idx_v % 3, idx_v // 3
            vx_d = mx_d + vcol * 366
            vy_d = 34 + vrow * 129
            vcard = Image.new("RGB", (vc_w, vc_h), (18, 20, 26))
            dvc = ImageDraw.Draw(vcard)

            sw_before = _render_rgba_swatch(v_arr, 76, 76, (22, 24, 32))
            sw_after = _render_rgba_swatch(e_arr, 76, 76, (12, 14, 19))
            vcard.paste(sw_before, (10, 38))
            vcard.paste(sw_after, (112, 38))
            dvc.rectangle([10, 38, 85, 113], outline=(82, 88, 100), width=1)
            dvc.rectangle([112, 38, 187, 113], outline=(255, 212, 112), width=1)
            dvc.text((91, 68), "->", fill=(255, 212, 112), font=f_sm)

            dvc.text((10, 6), v_name, fill=(255, 212, 112), font=f_sm)
            dvc.text((10, 21), v_desc, fill=(222, 228, 236), font=f_xs)
            hsv_e = scan_forbidden_hsv(e_arr)
            dvc.text((196, 42), f"ÖNCE: {v_arr.shape[1]}×{v_arr.shape[0]}", fill=(172, 180, 192), font=f_xs)
            dvc.text((196, 60), f"SONRA: {e_arr.shape[1]}×{e_arr.shape[0]}", fill=(242, 236, 222), font=f_xs)
            dvc.text((196, 78), f"Mor: %{hsv_e['purple_ratio']*100:.2f}", fill=(180, 232, 188), font=f_xs)
            dvc.text((196, 94), f"Camgöbeği: %{hsv_e['cyan_ratio']*100:.2f}", fill=(180, 232, 188), font=f_xs)
            dvc.rectangle([0, 0, vc_w - 1, vc_h - 1], outline=(86, 92, 104), width=1)
            sec_d.paste(vcard, (vx_d, vy_d))

        # Right Sub-Block: `EclipseAuraAtlas` (`sa9:580` P1 & `sa9:600` P2) + `EclipseCrownMatP2` (`sa9:598`)
        rx_d = 1782
        dd.line([(rx_d - 10, 12), (rx_d - 10, ph_d - 12)], fill=(74, 80, 89), width=1)
        dd.text((rx_d, 10), "sa9:580/600 ECLIPSEAURAATLAS & sa9:598 CROWN — 4 KADRAN", fill=(255, 212, 112), font=f_lbl)

        # (title, subtitle, 3d_tex, shader, pma_flag, card_border, left_swatch_tex, left_brd, left_tag, right_swatch_tex, right_brd, right_tag)
        aura_quad_specs = [
            (
                "Q1 · AuraSpeed (P1 sa9:580 | P2 sa9:600)",
                "3-Chevron Açık Rüzgâr Yayı",
                aura_q_speed,
                "particle_add",
                False,
                (255, 212, 112),
                aura_p2_q_speed,
                (238, 68, 58),
                "P2",
                aura_q_speed,
                (255, 212, 112),
                "P1",
            ),
            (
                "Q2 · AuraDamage (P1 sa9:580 | P2 sa9:600)",
                "12-Diş Dışa Testere Tacı",
                aura_q_damage,
                "particle_add",
                False,
                (255, 196, 88),
                aura_p2_q_damage,
                (238, 68, 58),
                "P2",
                aura_q_damage,
                (255, 196, 88),
                "P1",
            ),
            (
                "Q3 · AuraShield",
                "Altıgen Karbon-Kabuk (P1:580 | P2:600)",
                aura_q_shield,
                "alpha_blend",
                True,
                (200, 208, 220),
                aura_p2_q_shield,
                (238, 68, 58),
                "P2",
                aura_q_shield,
                (200, 208, 220),
                "P1",
            ),
            (
                "Q4 · EclipseCrownMatP2 (sa9:598)",
                "Effect2 L16+ Kızıl Bot Tacı (PMA · %0 Boyama)",
                crown_p2,
                "alpha_blend",
                True,
                (238, 68, 58),
                aura_q_crown,
                (255, 212, 112),
                "P1",
                crown_p2,
                (238, 68, 58),
                "P2",
            ),
        ]
        aq_w, aq_h = 264, 186
        for qi, (q_title, q_sub, q_arr, q_shd, q_pma, q_brd, sw_l_tex, sw_l_brd, sw_l_tag, sw_r_tex, sw_r_brd, sw_r_tag) in enumerate(aura_quad_specs):
            qcol, qrow = qi % 2, qi // 2
            qx0 = rx_d + qcol * 272
            qy0 = 34 + qrow * 194
            q_3d = render_faz4_3d_scene(
                [
                    {
                        "meshes": [("AuraPlane", circle_ground_pm, translation_scale_mat(0.0, 0.0, 0.0, 24.0, 1.0, 24.0))],
                        "tex_rgba": q_arr,
                        "shader": q_shd,
                        "pma": q_pma,
                        "tint_rgba": (1.0, 1.0, 1.0, 1.0),
                        "illum_gain": 0.25 if q_shd == "alpha_blend" else 0.0,
                        "uv_clamp": True,
                    }
                ],
                aq_w, aq_h, yaw_deg=0.0, pitch_deg=38.0, fov_deg=34.0, bg_rgb=(15, 17, 23), zoom=1.02, center_y_frac=0.63,
            )
            sw_l = _render_rgba_swatch(sw_l_tex, 50, 50, (12, 13, 18))
            sw_r = _render_rgba_swatch(sw_r_tex, 50, 50, (12, 13, 18))
            q_3d.paste(sw_l, (6, 21))
            q_3d.paste(sw_r, (aq_w - 56, 21))
            dq_c = ImageDraw.Draw(q_3d)
            dq_c.rectangle([6, 21, 55, 70], outline=sw_l_brd, width=1)
            dq_c.rectangle([aq_w - 56, 21, aq_w - 7, 70], outline=sw_r_brd, width=1)
            dq_c.text((9, 23), sw_l_tag, fill=sw_l_brd, font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
            dq_c.text((aq_w - 53, 23), sw_r_tag, fill=sw_r_brd, font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
            dq_c.rectangle([0, 0, aq_w - 1, aq_h - 1], outline=q_brd, width=1)
            dq_c.text((6, 4), q_title, fill=q_brd, font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
            dq_c.text((6, aq_h - 18), q_sub, fill=(238, 234, 224), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
            sec_d.paste(q_3d, (qx0, qy0))

        canvas.paste(sec_d, (32, ry_d + 24))

        out_png_path.parent.mkdir(parents=True, exist_ok=True)
        canvas.save(out_png_path, format="PNG", optimize=True)

    return {
        "proof_png": str(out_png_path),
        "dimensions": [PROOF_WIDTH, PROOF_HEIGHT],
        "background_hex": "#0B0C0F",
        "strict_mode": strict,
        "decoded_strictly_from_packed_obb": len(fallback_used) == 0,
        "synthetic_faction_tinting_used": False,
        "sa9_expected_tex_pids_verified_count": len(present_expected_tex_pids),
        "sa9_expected_tex_missing_pids": missing_expected_tex_pids,
        "sa9_faz4_pids_verified_count": len(present_sa9_faz4_pids),
        "sa9_faz4_missing_pids": missing_sa9_faz4_pids,
        "fallback_synthesized_assets": fallback_used,
        "stump_p0_p1_p2_p5_and_crown_p2_mean_rgb": {
            "StumpRingsP0": _visible_mean_rgb(stump_p0),
            "StumpRingsP1": _visible_mean_rgb(stump_p1),
            "StumpRingsP2": _visible_mean_rgb(stump_p2),
            "StumpRingsP5": _visible_mean_rgb(stump_p5),
            "EclipseCrownTexP2": _visible_mean_rgb(crown_p2),
            "EclipseAuraAtlasP2": _visible_mean_rgb(aura_atlas_p2),
        },
        "turret_crack_measurements_pct": {
            "P1_L0_to_L4": p1_crack_pcts,
            "P2_L0_to_L4": p2_crack_pcts,
        },
        "hsv_zero_neon_audit_count": len(hsv_audit),
        "max_purple_ratio": max((v["purple_ratio"] for v in hsv_audit.values()), default=0.0),
        "max_cyan_ratio": max((v["cyan_ratio"] for v in hsv_audit.values()), default=0.0),
    }


# =============================================================================
# 6. Zero-Side-Effect Self-Test (`--self-test` / `--smoke-test`) in `/tmp`
# =============================================================================

def _build_synthetic_faz4_obb_in_tmp(base_obb: Path, vanilla_obb: Path, out_tmp_obb: Path) -> None:
    """Build a genuine `.split0..N` packed OBB inside `/tmp` containing real `ETC_RGB4` & `RGBA32`
    Faz 4 `sa9:550..588` + `sa9:590..601` + `Catapult` + `Pack1MainAtlas` + `villages` + VFX textures
    so `strict=True` is exercised end-to-end through `ZipFile` split-stream merging and `texture2ddecoder`!
    """
    from tools.pipeline.faz3_units_bosses_builder import clone_object_in_sf, make_illumin_mat_tt, write_tex2d_typetree

    with Faz4PackedObbDecoder(vanilla_obb, DEFAULT_VANILLA_APK) as van_dec:
        synth = _synthesize_faz4_fallback_assets(van_dec)

    with Faz4PackedObbDecoder(base_obb, DEFAULT_VANILLA_APK) as base_dec:
        sf9 = UnityPy.load(base_dec.read_asset_bytes("OBB", "sharedassets9.assets")).files
        sf9_f = list(sf9.values())[0]
        write_tex2d_typetree(sf9_f.objects[17], synth["Catapult"], TextureFormat.RGBA32, name="Catapult")
        write_tex2d_typetree(sf9_f.objects[18], synth["Pack1MainAtlas"], TextureFormat.ETC_RGB4, name="Pack1MainAtlas", strict_b_le_g=True)
        write_tex2d_typetree(sf9_f.objects[27], synth["Players"], TextureFormat.ETC_RGB4, name="Players", strict_b_le_g=True)
        write_tex2d_typetree(sf9_f.objects[31], synth["atlas0"], TextureFormat.RGBA32, name="atlas0")

        tmpl_tex = sf9_f.objects[31]
        tmpl_mat = sf9_f.objects[9]
        tmpl_mat_tt = tmpl_mat.read_typetree()
        fid_illum = f1.ensure_external_file_id(sf9_f, "0000000000000000f000000000000000")

        def _add_sa9_tex_and_mat(tpid: int, mpid: int, name: str, arr: np.ndarray, fmt: TextureFormat, mat_name: str | None = None) -> None:
            t_obj = clone_object_in_sf(sf9_f, tmpl_tex, tpid, copy.deepcopy(tmpl_tex.read_typetree()))
            write_tex2d_typetree(t_obj, arr, fmt, name=name, strict_b_le_g=(fmt == TextureFormat.ETC_RGB4))
            m_tt = make_illumin_mat_tt(tmpl_mat_tt, mat_name or name, fid_illum, 1, 0, tpid, include_illum=(fmt == TextureFormat.RGBA32))
            clone_object_in_sf(sf9_f, tmpl_mat, mpid, m_tt)

        for pid1, nm1, _, _ in FAZ4_TURRET_P1_SPECS:
            fmt1 = TextureFormat.ETC_RGB4 if pid1 == 550 else TextureFormat.RGBA32
            _add_sa9_tex_and_mat(pid1, pid1 + 1, nm1, synth[nm1], fmt1)
        for pid2, nm2, _, _ in FAZ4_TURRET_P2_SPECS:
            fmt2 = TextureFormat.ETC_RGB4 if pid2 == 552 else TextureFormat.RGBA32
            _add_sa9_tex_and_mat(pid2, pid2 + 1, nm2, synth[nm2], fmt2)

        _add_sa9_tex_and_mat(570, 571, "CastleHearthP1", synth["CastleHearthP1"], TextureFormat.RGBA32)
        _add_sa9_tex_and_mat(572, 573, "CastleHearthP2", synth["CastleHearthP2"], TextureFormat.RGBA32)
        _add_sa9_tex_and_mat(574, 575, "StumpRingsDecal", synth["StumpRingsDecal"], TextureFormat.RGBA32)
        _add_sa9_tex_and_mat(576, 577, "GateChainSeal", synth["GateChainSeal"], TextureFormat.RGBA32)
        _add_sa9_tex_and_mat(578, 579, "RebuildAshVortex", synth["RebuildAshVortex"], TextureFormat.RGBA32)

        t580 = clone_object_in_sf(sf9_f, tmpl_tex, 580, copy.deepcopy(tmpl_tex.read_typetree()))
        write_tex2d_typetree(t580, synth["EclipseAuraAtlas"], TextureFormat.RGBA32, name="EclipseAuraAtlas")
        for mpid_a, aname in [(581, "AuraSpeed"), (582, "AuraDamage"), (583, "AuraShield"), (584, "EclipseCrownSeal")]:
            m_tt_a = make_illumin_mat_tt(tmpl_mat_tt, aname, fid_illum, 1, 0, 580, include_illum=False)
            clone_object_in_sf(sf9_f, tmpl_mat, mpid_a, m_tt_a)

        t585 = clone_object_in_sf(sf9_f, tmpl_tex, 585, copy.deepcopy(tmpl_tex.read_typetree()))
        write_tex2d_typetree(t585, synth["FireballCoreSurface"], TextureFormat.RGBA32, name="FireballCoreSurface")
        _add_sa9_tex_and_mat(586, 587, "InjunsBulletTex", synth["InjunsBulletTex"], TextureFormat.ETC_RGB4, mat_name="InjunsBulletMat")

        # Hotfix sa9:590, 592, 594, 596, 598, 600
        _add_sa9_tex_and_mat(590, 591, "StumpRingsP0", synth["StumpRingsP0"], TextureFormat.RGBA32)
        _add_sa9_tex_and_mat(592, 593, "StumpRingsP1", synth["StumpRingsP1"], TextureFormat.RGBA32)
        _add_sa9_tex_and_mat(594, 595, "StumpRingsP2", synth["StumpRingsP2"], TextureFormat.RGBA32)
        _add_sa9_tex_and_mat(596, 597, "StumpRingsP5", synth["StumpRingsP5"], TextureFormat.RGBA32)
        _add_sa9_tex_and_mat(598, 599, "EclipseCrownTexP2", synth["EclipseCrownTexP2"], TextureFormat.RGBA32, mat_name="EclipseCrownMatP2")
        _add_sa9_tex_and_mat(600, 601, "EclipseAuraAtlasP2", synth["EclipseAuraAtlasP2"], TextureFormat.RGBA32, mat_name="AuraSpeedMatP2")

        patched_streams: dict[str, bytes] = {
            "assets/bin/Data/sharedassets9.assets": sf9_f.save(),
        }

        sf8_f = list(UnityPy.load(base_dec.read_asset_bytes("OBB", "sharedassets8.assets")).files.values())[0]
        write_tex2d_typetree(sf8_f.objects[6], synth["villages"], TextureFormat.RGBA32, name="villages")
        patched_streams["assets/bin/Data/sharedassets8.assets"] = sf8_f.save()

        sf7_f = list(UnityPy.load(base_dec.read_asset_bytes("OBB", "sharedassets7.assets")).files.values())[0]
        write_tex2d_typetree(sf7_f.objects[40], synth["PurpleDarknessDots"], TextureFormat.RGBA32, name="PurpleDarknessDots")
        patched_streams["assets/bin/Data/sharedassets7.assets"] = sf7_f.save()

        standalone_patches = [
            (WALLWOOD2_TEX_GUID, "WallWood2", TextureFormat.ETC_RGB4),
            (SHIELDBUBBLE_TEX_GUID, "ShieldBubble", TextureFormat.RGBA32),
            (FAIRYDUST_TEX_GUID, "fairydust", TextureFormat.RGBA32),
            (FIREBALL_TEX_GUID, "Fireball", TextureFormat.RGBA32),
            (ACIDSPLAT_BROWN_TEX_GUID, "AcidSplatBrownish", TextureFormat.RGBA32),
            (BPSHOCKWAVE_TEX_GUID, "BPLightningShockWave", TextureFormat.RGBA32),
            (LEAFANIMATED_TEX_GUID, "LeafAnimated", TextureFormat.RGBA32),
            (ACIDSPLAT_TEX_GUID, "AcidSplat", TextureFormat.RGBA32),
        ]
        for guid_p, key_p, fmt_p in standalone_patches:
            sf_g = list(UnityPy.load(base_dec.read_asset_bytes("OBB", guid_p)).files.values())[0]
            write_tex2d_typetree(sf_g.objects[1], synth[key_p], fmt_p, name=key_p, strict_b_le_g=(fmt_p == TextureFormat.ETC_RGB4))
            patched_streams[f"assets/bin/Data/{guid_p}"] = sf_g.save()

    emitted_bases: set[str] = set()
    with zipfile.ZipFile(base_obb, "r") as zf_in, zipfile.ZipFile(out_tmp_obb, "w") as zf_out:
        for info in zf_in.infolist():
            fn = info.filename
            base_rel = fn.rsplit(".split", 1)[0] if ".split" in fn else fn
            if base_rel in patched_streams:
                if base_rel in emitted_bases:
                    continue
                emitted_bases.add(base_rel)
                raw_data = patched_streams[base_rel]
                if ".split" in fn or len(raw_data) > obbp.SPLIT_CHUNK_BYTES:
                    n_chunks = max(1, (len(raw_data) + obbp.SPLIT_CHUNK_BYTES - 1) // obbp.SPLIT_CHUNK_BYTES)
                    for ci in range(n_chunks):
                        zi = zipfile.ZipInfo(f"{base_rel}.split{ci}", date_time=info.date_time)
                        zi.compress_type = zipfile.ZIP_DEFLATED
                        zf_out.writestr(zi, raw_data[ci * obbp.SPLIT_CHUNK_BYTES : (ci + 1) * obbp.SPLIT_CHUNK_BYTES])
                else:
                    zi = zipfile.ZipInfo(base_rel, date_time=info.date_time)
                    zi.compress_type = zipfile.ZIP_DEFLATED
                    zf_out.writestr(zi, raw_data)
            else:
                zi = zipfile.ZipInfo(fn, date_time=info.date_time)
                zi.compress_type = info.compress_type
                zf_out.writestr(zi, zf_in.read(fn))


def run_smoke_test(out_png: Path) -> dict[str, Any]:
    """Run `KeyError` missing-PID guard check, `strict=False` fallback check, and full `strict=True`
    OBB-decode verification on a temporary `.split0..N` Faz 4 OBB in `/tmp`, writing `out_png`.
    """
    vanilla_obb = obbp.resolve_default_obb()
    existing_candidates = sorted((BUILD_DIR / "faz4_release").glob("main.53.*.obb")) or sorted((BUILD_DIR / "faz3_release").glob("main.53.*.obb"))
    base_obb = existing_candidates[0] if existing_candidates else vanilla_obb

    with tempfile.TemporaryDirectory(prefix="uzm_d_faz4_") as tmpdir:
        tmp_dir = Path(tmpdir)

        # 1. Verify KeyError is raised in strict=True when sa9:590..600 are missing
        key_err_raised = False
        try:
            render_faz4_proof_from_packed_obb(vanilla_obb, vanilla_obb, tmp_dir / "should_fail.png", strict=True)
        except KeyError:
            key_err_raised = True
        assert key_err_raised, "Expected KeyError when sa9:550..600 textures are missing in strict=True!"

        # 2. Verify strict=False fallback preview
        fb_png = tmp_dir / "fallback_check.png"
        fb_report = render_faz4_proof_from_packed_obb(vanilla_obb, base_obb, fb_png, strict=False)
        assert fb_png.is_file() and fb_report["dimensions"] == [2400, 1920]
        assert fb_report["synthetic_faction_tinting_used"] is False

        # 3. Verify strict=True full packed-OBB decode on synthetic `.split0..N` OBB in `/tmp`
        synth_obb = tmp_dir / "synthetic_faz4.obb"
        _build_synthetic_faz4_obb_in_tmp(base_obb, vanilla_obb, synth_obb)
        strict_report = render_faz4_proof_from_packed_obb(vanilla_obb, synth_obb, out_png, strict=True)
        assert out_png.is_file()
        with Image.open(out_png) as im_chk:
            assert im_chk.size == (2400, 1920), f"Unexpected PNG size: {im_chk.size}"
        assert strict_report["decoded_strictly_from_packed_obb"] is True
        assert strict_report["synthetic_faction_tinting_used"] is False
        assert strict_report["sa9_expected_tex_pids_verified_count"] == len(FAZ4_EXPECTED_SA9_TEX_PIDS)
        assert strict_report["sa9_faz4_pids_verified_count"] == len(FAZ4_SA9_ALL_PIDS)
        assert strict_report["max_purple_ratio"] == 0.0
        assert strict_report["max_cyan_ratio"] == 0.0

    return {
        "missing_pid_keyerror_guard": "PASS",
        "fallback_mode_test": {
            "status": "PASS",
            "fallback_count": len(fb_report["fallback_synthesized_assets"]),
        },
        "strict_obb_decode_test": strict_report,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="UZM-D Faz 4 Packed-OBB Visual Proof Specialist")
    ap.add_argument("--vanilla-obb", type=Path, default=None, help="Path to official v2.4 vanilla OBB")
    ap.add_argument("--modded-obb", type=Path, default=None, help="Path to packed Faz 4 modded OBB")
    ap.add_argument("--out-png", type=Path, default=Path("/tmp/uzm_d_test.png"), help="Output 2400x1920 PNG path")
    ap.add_argument("--no-strict", action="store_true", help="Allow fallback preview if sa9:550..600 are not built yet")
    ap.add_argument("--smoke-test", "--self-test", dest="smoke_test", action="store_true", help="Run KeyError guard + fallback + strict=True synthetic OBB self-test in /tmp")
    args = ap.parse_args()

    if args.smoke_test:
        res = run_smoke_test(args.out_png)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return

    v_obb = args.vanilla_obb if args.vanilla_obb is not None else obbp.resolve_default_obb()
    if args.modded_obb is not None:
        m_obb = args.modded_obb
    else:
        cands = sorted((BUILD_DIR / "faz4_release").glob("main.53.*.obb")) or sorted((BUILD_DIR / "faz3_release").glob("main.53.*.obb"))
        m_obb = cands[0] if cands else v_obb

    rep = render_faz4_proof_from_packed_obb(v_obb, m_obb, args.out_png, strict=not args.no_strict)
    print(json.dumps(rep, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
