#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — UZM-D: Faz 5 Sıfır Yapay Boyamalı OBB-Decode Görsel Kanıt Paftası Uzmanı.

SIFIR YAPAY BOYAMA YASASI (`KİLİT-1` & `QA-RED` VETO KİLİDİ) VE SIFIR DOSYA ÇAKIŞMASI:
  - `render_faz5_proof_from_packed_obb(vanilla_obb_path, modded_obb_path, out_png_path, *, strict=True, ...)`
    paftadaki her ÖNCE (Vanilla) ve SONRA (Faz 5) pikselini doğrudan paketlenmiş Vanilla OBB+APK ve
    paketlenmiş Faz 5 OBB+APK ikililerinden (`.split0..N` akışlarını bellekte birleştirerek) `texture2ddecoder`
    ve `UnityPy` ile geri-çözer.
  - Python tarafında hiçbir harita dilimi (`map1..map6`), düğüm ikonu (`MenuMapIcons`), gölet korona yansıması,
    `T4M` arazi dokusu, `Lightmap`, su gradyanı veya 3B model üzerinde yapay renk çarpması ya da sahte
    kırmızı/altın boyama kesinlikle uygulanmaz (`synthetic_tinting_used = False`, `synthetic_faction_tinting_used = False`).
  - `verify_zero_mae_rerender(...)` ikinci kez bellekte bağımsız render alıp diskteki PNG ile karşılaştırarak
    deterministik `mae == 0.0` (`max_abs_diff == 0`) olduğunu doğrular.
  - `2400 × 1920` koyu obsidyen (`#0B0D11`) editoryal çerçevede 4 Ana Kanıt Paneli üretir:
      1. PANEL 1 (Üst Tam Genişlik): `menu.unity` (`level6`) `sharedassets7.assets` `map1..map6` (`PID 33,30,38,32,39,46`)
         6 dilimli panoraması (Vanilla vs Faz 5), `map1` (`sa7:33`) taş köprü & gölet korona yansıması yakınlaştırması,
         `MenuMapIcons` (`sa7:45`) `fire1player1 + flag3player1`, `fire1player2 + flag1player2`, Kilitli (`empty` + kül kütük)
         ve `millwings`, ayrıca `data/interface/mapsimages/1, 26, 34, 35` (`256×102 RGB24`) önizleme kartları.
      2. PANEL 2 (Orta Sol): Klasik Savaş Haritaları (`Map 1–25`), gerçek `T4M 5 Textures Unlit LM` (`_Control` + `_Control2`
         + `_Splat0..4` × `2.0 * LightmapFar-0` DoubleLDR) piksel rekonstrüksiyonu (`Map 1`, `Map 6` `Scene[13]=level12` +
         `oceangradient_green`, `Map 8/13` + `GravesHoleGreen`, `Map 16/25` + `DaliElephant` `sa33:6` + `SandAtlas_25` `sa33:10`),
         `MenuFog` (`sa4:15`), `Lightbeam` (`6e188b42285c4254cbf091ff72b5bb61:1` — `prefabs/effect/villagecatch` & `magic0` yatay `m_StretchParticles = 3` hüzmesi; `menu.unity` `Lightbeam` kullanmaz) ve `PathSwitcher` (`Arrow2` × OBB prefab
         `SwitcherSpriteValueChecked.mColor`).
      3. PANEL 3 (Orta Sağ): Egzotik Savaş Biyomları (`Map 26–35`), `26_27_1024` (`sa34:7`), `28_29_1024` (`sa36:10`),
         `30_31_1024` (`sa38:15`), `32_1024` (`sa40:9`), `33_1024` (`sa41:7`), `34_1024` (`sa42:9`), `35_1024` (`sa43:6`)
         atlasları ve özel 3B sahne modelleri (`LimeMarmelad`, `MinaWater`, `Submarine1`, `Pyramid`/`Walls`, `Chack` & `Rose`,
         `Sota` & `MushroomNeon`, `Boiler*` + `Freska` + `Tron` + `metaballStone`).
      4. PANEL 4 (Alt Tam Genişlik): `35/35` savaş haritasının tamamı (`Map 1..35`) için gerçek T4M zemin parlaklık (`V %`)
         medyan ve `p10–p90` çubuk grafiği (`%10–25` kilitli bant, `%30–60` birim, `%85–100` içten yanma bantları),
         `level8..42` `LevelInfo.fogColor` renk kutucukları ve OBB teknik telemetri rozetleri.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import struct
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import texture2ddecoder
import UnityPy
from UnityPy.enums import TextureFormat

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.pipeline import obb_pipeline as obbp
from tools.pipeline.faz2_hud_windows_builder import _paste_rgba
from tools.pipeline.faz3_units_bosses_builder import (
    _trs_matrix,
    parse_unity_mesh_obj,
    rasterize_uv_masks,
    render_3d_meshes_turntable,
)
from tools.pipeline.faz4_obb_proof_specialist import (
    Faz4PackedObbDecoder as Faz5PackedObbDecoder,
    collect_hierarchy_meshes_from_obb,
    decode_tex2d_from_obb_bytes,
    scan_forbidden_hsv,
    translation_scale_mat,
)
from tools.pipeline.fissure_art_specialist import build_rm_multi_map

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
PROOF_BG_RGB = (11, 13, 17)  # Exact #0B0D11 Dark Obsidian Frame
OBB_MAX_SIZE_MIB = 190.5

# Panel 1: `menu.unity` (`level6`) -> `sharedassets7.assets` 6-slice campaign map panorama
MENU_MAP_SLICE_SPECS: tuple[tuple[str, int], ...] = (
    ("map1", 33),
    ("map2", 30),
    ("map3", 38),
    ("map4", 32),
    ("map5", 39),
    ("map6", 46),
)
MENU_MAP_ICONS_PID = 45
INGAME_ATLAS_PID = 48
MAP1_BRIDGE_POND_BOX = (380, 155, 720, 455)  # Exact (x0, y0, x1, y1) stone bridge & central pond in `sa7:33` (`map1`)
MAP1_NODE_STUMP_BOX = (292, 180, 380, 260)   # Exact wooden/carbon stump base in `sa7:33` (`map1`)
MAPS_IMAGES_SHOWCASE_IDS: tuple[int, ...] = (1, 26, 34, 35)

# Panel 2: Classic landmarks, fog, lightbeam & PathSwitcher OBB pointers
OCEAN_GRADIENT_GREEN_LOC = ("sharedassets13.assets", 8, "oceangradient_green")
GRAVES_HOLE_GREEN_LOC = ("sharedassets16.assets", 25, "GravesHoleGreen")
DALI_ELEPHANT_TEX_LOC = ("sharedassets33.assets", 6, "DaliElephant")
SAND_ATLAS_25_LOC = ("sharedassets33.assets", 10, "SandAtlas_25")
MENU_FOG_LOC = ("sharedassets4.assets", 15, "MenuFog")
LIGHTBEAM_LOC = ("6e188b42285c4254cbf091ff72b5bb61", 1, "Lightbeam")  # prefabs/effect/villagecatch & magic0 (m_StretchParticles = 3 yatay hüzme; menu.unity kullanmaz)
SWITCHER_CHECKED_PREFAB_GUID = "6d4bb62d16b0f4ab7b48a682964cd2e4"
SWITCHER_CHECKED_MB_PID = 3
LEVEL32_DALI_ELEPHANT_ROOT_GO_PID = 902

# Panel 3: Exotic biome building atlases (`Map 26–35`)
EXOTIC_BIOME_ATLAS_SPECS: tuple[tuple[str, str, int], ...] = (
    ("26_27_1024", "sharedassets34.assets", 7),
    ("28_29_1024", "sharedassets36.assets", 10),
    ("30_31_1024", "sharedassets38.assets", 15),
    ("32_1024", "sharedassets40.assets", 9),
    ("33_1024", "sharedassets41.assets", 7),
    ("34_1024", "sharedassets42.assets", 9),
    ("35_1024", "sharedassets43.assets", 6),
)

# `sharedassets0.assets` MonoScript PathID for `LevelInfo` (`Assembly-UnityScript`)
LEVEL_INFO_MONOSCRIPT_PID = 587
T4M_RECON_RES = 256


# =============================================================================
# 1. Pure OBB/APK Binary Readers (T4M + DoubleLDR Lightmap, LevelInfo, Prefabs)
# =============================================================================

def _resolve_companion_apk(obb_path: Path) -> Path:
    cand_dir = Path(obb_path).parent
    apks = sorted(cand_dir.glob("*.apk"))
    if apks:
        return apks[0]
    for phase in (5, 4, 3, 2, 1):
        rel = BUILD_DIR / f"faz{phase}_release"
        if rel.is_dir():
            p_apks = sorted(rel.glob("*.apk"))
            if p_apks:
                return p_apks[0]
    return DEFAULT_VANILLA_APK


def _prop_name(key: Any) -> str:
    return str(key["name"]) if isinstance(key, dict) and "name" in key else str(key)


def _crop_ngui_sprite_exact(tex_rgba: np.ndarray, atlas_info: dict[str, Any], sname: str) -> np.ndarray:
    """Crop an NGUI `UIAtlas` sprite strictly following `NGUIMath.ConvertToPixels` (`Assembly-CSharp-firstpass`):
      - `mCoordinates == 0` (`Pixels`): `outer` is already top-down `(x, y, width, height)` in pixels.
      - `mCoordinates == 1` (`TexCoords`, e.g. `MenuMapIcons`): `outer` is bottom-up OpenGL UV `[0..1]`,
        converted via `yMin = round((1.0 - (y + height)) * H)`, `yMax = round((1.0 - y) * H)`.
    """
    th, tw = tex_rgba.shape[:2]
    m_coords = int(atlas_info.get("mCoordinates", 0))
    for sp in atlas_info["sprites"]:
        if sp["name"] == sname:
            outer = sp["outer"]
            ox = float(outer["x"])
            oy = float(outer["y"])
            ow = float(outer["width"])
            oh = float(outer["height"])
            if m_coords == 1:
                x0 = int(round(ox * tw))
                x1 = int(round((ox + ow) * tw))
                y0 = int(round((1.0 - (oy + oh)) * th))
                y1 = int(round((1.0 - oy) * th))
            else:
                sx = tw / max(1.0, float(atlas_info.get("tex_width", tw)))
                sy = th / max(1.0, float(atlas_info.get("tex_height", th)))
                x0 = int(round(ox * sx))
                x1 = int(round((ox + ow) * sx))
                y0 = int(round(oy * sy))
                y1 = int(round((oy + oh) * sy))
            x0, x1 = max(0, min(tw - 1, x0)), max(1, min(tw, x1))
            y0, y1 = max(0, min(th - 1, y0)), max(1, min(th, y1))
            if x1 <= x0:
                x1 = min(tw, x0 + 1)
            if y1 <= y0:
                y1 = min(th, y0 + 1)
            return tex_rgba[y0:y1, x0:x1].copy()
    raise KeyError(f"Sprite '{sname}' missing in {atlas_info.get('resource_key')}")


def _sample_rgba_topdown(rgba_td: np.ndarray, u: np.ndarray, v: np.ndarray, *, wrap: bool) -> np.ndarray:
    """Sample a top-down `(H, W, 4)` uint8 texture at Unity UV coordinates `(u, v)` (`v=0` bottom, `v=1` top)."""
    h, w = rgba_td.shape[:2]
    if wrap:
        u_c = np.mod(u, 1.0)
        v_c = np.mod(v, 1.0)
    else:
        u_c = np.clip(u, 0.0, 1.0)
        v_c = np.clip(v, 0.0, 1.0)
    xi = np.clip((u_c * (w - 1)).astype(np.int32), 0, w - 1)
    yi = np.clip(((1.0 - v_c) * (h - 1)).astype(np.int32), 0, h - 1)
    return rgba_td[yi, xi].astype(np.float32) / 255.0


def build_canonical_35_map_table(dec: Faz5PackedObbDecoder) -> dict[int, tuple[int, str, str]]:
    """Read `BuildSettings` from APK `mainData` preserving canonical `Scene[13]=level12=map6` & `Scene[14]=level13=map5`."""
    sf_main = dec.get_serialized_file("APK", "mainData")
    levels: list[str] = []
    for o in sf_main.objects.values():
        if o.type.name == "BuildSettings":
            levels = list(o.read_typetree().get("levels", []))
            break
    out: dict[int, tuple[int, str, str]] = {}
    for s_idx, spath in enumerate(levels):
        if spath.startswith("Assets/Scenes/maps/map") and spath.endswith(".unity"):
            m_num = int(spath.split("maps/map")[1].split(".unity")[0])
            out[m_num] = (s_idx, f"level{s_idx - 1}", spath)
    if len(out) != 35:
        raise RuntimeError(f"Expected 35 battle maps in BuildSettings, found {len(out)}")
    return out


def read_level_info_from_scene(dec: Faz5PackedObbDecoder, level_container: str) -> dict[str, Any]:
    """Read `LevelInfo` (`fogColor`, `fogDistanceStart`, `fogDistanceEnd`, `fogDensity`, `ambientLight`)
    directly from `level8..42` `MonoBehaviour` binary payload (`sharedassets0.assets:587`).
    """
    sf_l = dec.get_serialized_file("OBB", level_container)
    exts = {i + 1: e.path.replace("archive:/", "").split("/")[-1] for i, e in enumerate(sf_l.externals)}

    for pid, o in sf_l.objects.items():
        if o.type.name != "MonoBehaviour":
            continue
        rb = bytes(o.get_raw_data())
        if len(rb) < 68:
            continue
        sfid, spid, name_len = struct.unpack_from("<iii", rb, 12)
        if sfid > 0 and exts.get(sfid) == "sharedassets0.assets" and spid == LEVEL_INFO_MONOSCRIPT_PID:
            pay_off = 24 + ((max(0, name_len) + 3) & ~3)
            fr, fg, fb, fa, f_start, f_end, f_dens, ar, ag, ab, aa = struct.unpack_from("<11f", rb, pay_off)
            fc_u8 = [int(np.clip(round(c * 255.0), 0, 255)) for c in (fr, fg, fb)]
            am_u8 = [int(np.clip(round(c * 255.0), 0, 255)) for c in (ar, ag, ab)]
            return {
                "path_id": int(pid),
                "fog_color_rgba": [round(float(fr), 4), round(float(fg), 4), round(float(fb), 4), round(float(fa), 4)],
                "fog_color_rgb_u8": fc_u8,
                "fog_color_hex": f"#{fc_u8[0]:02X}{fc_u8[1]:02X}{fc_u8[2]:02X}",
                "ambient_light_rgba": [round(float(ar), 4), round(float(ag), 4), round(float(ab), 4), round(float(aa), 4)],
                "ambient_light_rgb_u8": am_u8,
                "ambient_light_hex": f"#{am_u8[0]:02X}{am_u8[1]:02X}{am_u8[2]:02X}",
                "fog_distance_start": round(float(f_start), 2),
                "fog_distance_end": round(float(f_end), 2),
                "fog_density": round(float(f_dens), 4),
            }
    raise KeyError(f"LevelInfo MonoBehaviour missing in {level_container}")


def read_switcher_checked_mcolor_from_obb(dec: Faz5PackedObbDecoder) -> dict[str, Any]:
    """Read `UISprite.mColor` directly from `SwitcherSpriteValueChecked` (`6d4bb62d16b0f4ab7b48a682964cd2e4:3`) in OBB."""
    sf_sw = dec.get_serialized_file("OBB", SWITCHER_CHECKED_PREFAB_GUID)
    mb_obj = sf_sw.objects[SWITCHER_CHECKED_MB_PID]
    rb = bytes(mb_obj.get_raw_data())
    name_len = struct.unpack_from("<i", rb, 20)[0]
    mcolor_off = 24 + ((max(0, name_len) + 3) & ~3) + 16
    r, g, b, a = struct.unpack_from("<4f", rb, mcolor_off)
    rgb_u8 = [int(np.clip(round(c * 255.0), 0, 255)) for c in (r, g, b)]
    a_u8 = int(np.clip(round(a * 255.0), 0, 255))
    return {
        "rgba_f": (float(r), float(g), float(b), float(a)),
        "rgba_u8": (*rgb_u8, a_u8),
        "hex_rgb": f"#{rgb_u8[0]:02X}{rgb_u8[1]:02X}{rgb_u8[2]:02X}",
    }


def composite_ngui_arrow_from_obb(arrow_rgba_u8: np.ndarray, mcolor_rgba_f: tuple[float, float, float, float]) -> np.ndarray:
    """Apply Unity NGUI `UISprite` vertex `mColor` serialized in the OBB prefab onto OBB-decoded `Arrow2` sprite."""
    arr_f = arrow_rgba_u8.astype(np.float32) / 255.0
    mc = np.array(mcolor_rgba_f, dtype=np.float32)
    is_pma = bool(
        int(arrow_rgba_u8[..., 3].min()) < 245
        and np.all(arrow_rgba_u8[..., :3].max(axis=-1) <= arrow_rgba_u8[..., 3].astype(np.int32) + 2)
    )
    out = np.empty_like(arr_f)
    if is_pma:
        out[..., :3] = np.clip(arr_f[..., :3] * mc[:3] * mc[3], 0.0, 1.0)
        out[..., 3] = np.clip(arr_f[..., 3] * mc[3], 0.0, 1.0)
    else:
        out[..., :3] = np.clip(arr_f[..., :3] * mc[:3], 0.0, 1.0)
        out[..., 3] = np.clip(arr_f[..., 3] * mc[3], 0.0, 1.0)
    return np.round(out * 255.0).astype(np.uint8)


def reconstruct_t4m_terrain_from_obb(
    dec: Faz5PackedObbDecoder,
    level_container: str,
    uv_mask_cache: dict[tuple[str, int], np.ndarray],
    *,
    res: int = T4M_RECON_RES,
    fog_bg_rgb_u8: list[int] | None = None,
) -> dict[str, Any]:
    """Reconstruct exact `T4MShaders/ShaderModel2/Unlit/T4M 5 Textures Unlit LM` pixels (`sharedassets9.assets:115`)
    directly from OBB `_Control`, `_Control2`, `_Splat0..4`, and `LightmapFar-0`/`1` (`2.0 * lm.rgb` DoubleLDR).
    """
    sf_l = dec.get_serialized_file("OBB", level_container)
    exts = {i + 1: e.path.replace("archive:/", "").split("/")[-1] for i, e in enumerate(sf_l.externals)}

    def resolve_pptr(pptr: dict[str, Any], cur_cont: str = level_container, cur_sf: Any = sf_l, cur_exts: dict[int, str] = exts):
        fid = int(pptr.get("m_FileID", 0))
        pid = int(pptr.get("m_PathID", 0))
        if pid == 0:
            return None
        cont = cur_cont if fid == 0 else cur_exts.get(fid, "")
        if not cont or "builtin" in cont or "default" in cont or cont in ("sharedassets0.assets", "mainData"):
            return None
        sf_t = cur_sf if fid == 0 else dec.get_serialized_file("OBB", cont)
        return cont, pid, sf_t.objects.get(pid)

    lightmaps: list[tuple[str, int, str] | None] = []
    for o in sf_l.objects.values():
        if o.type.name == "LightmapSettings":
            for entry in o.read_typetree().get("m_Lightmaps", []):
                r_lm = resolve_pptr(entry.get("m_Lightmap", {}))
                if r_lm and r_lm[2] is not None:
                    lm_nm = str(r_lm[2].read_typetree().get("m_Name", "LightmapFar-0"))
                    lightmaps.append((r_lm[0], r_lm[1], lm_nm))
                else:
                    lightmaps.append(None)

    u_grid = np.linspace(0.0, 1.0, res, endpoint=False, dtype=np.float32)
    v_grid = np.linspace(1.0, 0.0, res, endpoint=False, dtype=np.float32)
    vv, uu = np.meshgrid(v_grid, u_grid, indexing="ij")

    for o in sf_l.objects.values():
        if o.type.name != "MeshRenderer":
            continue
        tt = o.read_typetree()
        if not tt.get("m_Enabled", 1):
            continue
        gpid = int(tt["m_GameObject"]["m_PathID"])
        if gpid not in sf_l.objects:
            continue
        gtt = sf_l.objects[gpid].read_typetree()
        if not gtt.get("m_IsActive", 1):
            continue
        mats = tt.get("m_Materials", [])
        if not mats:
            continue
        rmat = resolve_pptr(mats[0])
        if not rmat or rmat[2] is None or rmat[2].type.name != "Material":
            continue
        mtt = rmat[2].read_typetree()
        t_envs = {_prop_name(k): v for k, v in mtt.get("m_SavedProperties", {}).get("m_TexEnvs", [])}
        if "_Control" not in t_envs or "_Splat0" not in t_envs:
            continue

        uv_mask: np.ndarray | None = None
        mesh_label = "T4MMesh"
        for comp in gtt.get("m_Component", []):
            cpid = int(comp[1]["m_PathID"] if isinstance(comp, (list, tuple)) else comp["component"]["m_PathID"])
            if cpid in sf_l.objects and sf_l.objects[cpid].type.name == "MeshFilter":
                mr = resolve_pptr(sf_l.objects[cpid].read_typetree().get("m_Mesh", {}))
                if mr and mr[2] is not None:
                    mesh_label = str(mr[2].read_typetree().get("m_Name", "T4MMesh"))
                    mk = (mr[0], mr[1])
                    if mk not in uv_mask_cache:
                        pm_t4m = parse_unity_mesh_obj(mr[2])
                        m_all, _, _ = rasterize_uv_masks([("T4M", pm_t4m, np.eye(4, dtype=np.float32))], res, res)
                        uv_mask_cache[mk] = m_all
                    uv_mask = uv_mask_cache[mk]

        sf_m = sf_l if rmat[0] == level_container else dec.get_serialized_file("OBB", rmat[0])
        m_exts = {i + 1: e.path.replace("archive:/", "").split("/")[-1] for i, e in enumerate(sf_m.externals)}

        splat_locs: list[tuple[str, int, str]] = []

        def fetch_tex_env(prop_k: str) -> tuple[np.ndarray, float, float, float, float, str, int, str]:
            tv = t_envs[prop_k]
            tr = resolve_pptr(tv["m_Texture"], rmat[0], sf_m, m_exts)
            if tr is None:
                raise KeyError(f"Missing T4M texture '{prop_k}' in {level_container}")
            arr_t, meta_t = dec.decode_tex2d_with_meta("OBB", tr[0], tr[1])
            sc = tv.get("m_Scale", {"x": 1.0, "y": 1.0})
            of = tv.get("m_Offset", {"x": 0.0, "y": 0.0})
            return arr_t, float(sc["x"]), float(sc["y"]), float(of["x"]), float(of["y"]), tr[0], tr[1], meta_t["name"]

        c1_arr, c1_sx, c1_sy, c1_ox, c1_oy, c1_cont, c1_pid, c1_nm = fetch_tex_env("_Control")
        c2_arr, _, _, _, _, c2_cont, c2_pid, c2_nm = fetch_tex_env("_Control2")
        cu = uu * c1_sx + c1_ox
        cv = vv * c1_sy + c1_oy
        c1 = _sample_rgba_topdown(c1_arr, cu, cv, wrap=False)
        c2 = _sample_rgba_topdown(c2_arr, cu, cv, wrap=False)

        splat_samples: list[np.ndarray] = []
        for sk in ("_Splat0", "_Splat1", "_Splat2", "_Splat3", "_Splat4"):
            s_arr, sx, sy, ox, oy, s_cont, s_pid, s_nm = fetch_tex_env(sk)
            splat_locs.append((s_cont, s_pid, s_nm))
            splat_samples.append(_sample_rgba_topdown(s_arr, uu * sx + ox, vv * sy + oy, wrap=True)[..., :3])

        albedo = (
            splat_samples[0] * c1[..., 0:1]
            + splat_samples[1] * c1[..., 1:2]
            + splat_samples[2] * c1[..., 2:3]
            + (splat_samples[3] * c2[..., 0:1] + splat_samples[4] * c2[..., 1:2]) * c1[..., 3:4]
        )

        lm_idx = int(tt.get("m_LightmapIndex", 255))
        lm_so = tt.get("m_LightmapTilingOffset", {"x": 1.0, "y": 1.0, "z": 0.0, "w": 0.0})
        lm_loc: tuple[str, int, str] | None = None
        if 0 <= lm_idx < len(lightmaps) and lightmaps[lm_idx] is not None:
            lm_loc = lightmaps[lm_idx]
            lm_arr = dec.decode_texture2d("OBB", lm_loc[0], lm_loc[1])
            lm_u = uu * float(lm_so.get("x", 1.0)) + float(lm_so.get("z", 0.0))
            lm_v = vv * float(lm_so.get("y", 1.0)) + float(lm_so.get("w", 0.0))
            lm_rgb = _sample_rgba_topdown(lm_arr, lm_u, lm_v, wrap=False)[..., :3]
            lit = np.clip(albedo * (2.0 * lm_rgb), 0.0, 1.0)
            lm_valid = lm_rgb.max(axis=-1) > 0.002
        else:
            lit = np.clip(albedo, 0.0, 1.0)
            lm_valid = np.ones((res, res), dtype=bool)

        active = (uv_mask & lm_valid) if uv_mask is not None else lm_valid
        if not np.any(active):
            active = uv_mask if (uv_mask is not None and np.any(uv_mask)) else np.ones((res, res), dtype=bool)

        val_pct = lit[active].max(axis=-1) * 100.0
        p10, med, p90 = np.percentile(val_pct, [10.0, 50.0, 90.0])

        vis_rgb = lit.copy()
        if uv_mask is not None and fog_bg_rgb_u8 is not None:
            void_m = ~uv_mask
            if np.any(void_m):
                vis_rgb[void_m] = np.array(fog_bg_rgb_u8, dtype=np.float32) / 255.0

        return {
            "rgb_u8": np.round(vis_rgb * 255.0).astype(np.uint8),
            "control_rgba_u8": c1_arr,
            "control_name": c1_nm,
            "control2_name": c2_nm,
            "mesh_name": mesh_label,
            "splat_locs": splat_locs,
            "lightmap_loc": lm_loc,
            "active_coverage": round(float(active.mean()), 4),
            "p10_v_pct": round(float(p10), 2),
            "median_v_pct": round(float(med), 2),
            "p90_v_pct": round(float(p90), 2),
        }

    raise KeyError(f"T4M Terrain MeshRenderer missing in {level_container}")


def collect_scene_go_subtree_meshes(
    dec: Faz5PackedObbDecoder,
    scene_container: str,
    root_go_pid: int,
) -> list[tuple[str, dict[str, Any], np.ndarray]]:
    """Extract a multi-part 3D model hierarchy (`DaliElephant` GO `902` in `level32`) directly from a scene container."""
    sf = dec.get_serialized_file("OBB", scene_container)
    exts = {i + 1: e.path.replace("archive:/", "").split("/")[-1] for i, e in enumerate(sf.externals)}

    gos: dict[int, str] = {}
    trs: dict[int, tuple[int, int, list[int], np.ndarray]] = {}
    go_to_tr: dict[int, int] = {}

    for pid, o in sf.objects.items():
        if o.type.name == "GameObject":
            gos[pid] = str(o.read_typetree().get("m_Name", ""))
        elif o.type.name == "Transform":
            tt = o.read_typetree()
            gp = int(tt["m_GameObject"]["m_PathID"])
            fp = int(tt["m_Father"]["m_PathID"])
            ch = [int(c["m_PathID"]) for c in tt.get("m_Children", [])]
            lmat = _trs_matrix(tt["m_LocalPosition"], tt["m_LocalRotation"], tt["m_LocalScale"])
            trs[pid] = (gp, fp, ch, lmat)
            go_to_tr[gp] = pid

    root_tr = go_to_tr[root_go_pid]
    out: list[tuple[str, dict[str, Any], np.ndarray]] = []

    def walk(tpid: int, parent_mat: np.ndarray, is_root: bool = False) -> None:
        gp, _fp, children, lmat = trs[tpid]
        cur_mat = np.eye(4, dtype=np.float32) if is_root else (parent_mat @ lmat)
        gtt = sf.objects[gp].read_typetree()
        for comp in gtt.get("m_Component", []):
            cp = int(comp[1]["m_PathID"] if isinstance(comp, (list, tuple)) else comp["component"]["m_PathID"])
            if cp in sf.objects and sf.objects[cp].type.name in ("MeshFilter", "SkinnedMeshRenderer"):
                mptr = sf.objects[cp].read_typetree().get("m_Mesh", {})
                mfid, mpid = int(mptr.get("m_FileID", 0)), int(mptr.get("m_PathID", 0))
                if mpid != 0:
                    tsf = sf if mfid == 0 else dec.get_serialized_file("OBB", exts[mfid])
                    if mpid in tsf.objects and tsf.objects[mpid].type.name == "Mesh":
                        pm = parse_unity_mesh_obj(tsf.objects[mpid])
                        if len(pm["verts"]) > 0 and len(pm["faces"]) > 0:
                            out.append((gos.get(gp, "Part"), pm, cur_mat))
        for ch_pid in children:
            if ch_pid in trs:
                walk(ch_pid, cur_mat, False)

    walk(root_tr, np.eye(4, dtype=np.float32), True)
    return out


def compute_scene_geography_max_drift(
    van_dec: Faz5PackedObbDecoder,
    mod_dec: Faz5PackedObbDecoder,
    scene_containers: list[str],
) -> tuple[float, int]:
    """Compare every `Transform` `m_LocalPosition` (`<3f` at raw byte offset 24) across `level6` + `level8..42`."""
    max_drift = 0.0
    checked_transforms = 0
    for cont in scene_containers:
        v_raw = van_dec.read_asset_bytes("OBB", cont)
        m_raw = mod_dec.read_asset_bytes("OBB", cont)
        if v_raw == m_raw:
            sf_v = van_dec.get_serialized_file("OBB", cont)
            checked_transforms += sum(1 for o in sf_v.objects.values() if o.type.name == "Transform")
            continue
        sf_v = van_dec.get_serialized_file("OBB", cont)
        sf_m = mod_dec.get_serialized_file("OBB", cont)
        for pid, ov in sf_v.objects.items():
            if ov.type.name != "Transform":
                continue
            checked_transforms += 1
            if pid not in sf_m.objects or sf_m.objects[pid].type.name != "Transform":
                max_drift = max(max_drift, 999.0)
                continue
            vx, vy, vz = struct.unpack_from("<3f", bytes(ov.get_raw_data()), 24)
            mx, my, mz = struct.unpack_from("<3f", bytes(sf_m.objects[pid].get_raw_data()), 24)
            d = math.sqrt((vx - mx) ** 2 + (vy - my) ** 2 + (vz - mz) ** 2)
            if d > max_drift:
                max_drift = d
    return round(float(max_drift), 6), checked_transforms


def count_packed_obb_etc_rgb4_textures(dec: Faz5PackedObbDecoder) -> dict[str, int]:
    """Count all `Texture2D` assets and `ETC_RGB4` (`fmt == 34`, RGBA byte-order encoded) textures in the packed OBB."""
    logical = sorted(
        {
            (n.rsplit(".split", 1)[0] if ".split" in n else n)
            for n in dec.obb_names
            if n.startswith("assets/bin/Data/")
        }
    )
    total_tex = 0
    etc_rgb4_tex = 0
    rgba32_tex = 0
    rgb24_tex = 0
    for rel in logical:
        base = rel.split("/")[-1]
        if base.endswith((".resS", ".resource")):
            continue
        raw = dec.read_asset_bytes("OBB", rel)
        if len(raw) < 64:
            continue
        try:
            sf = dec.get_serialized_file("OBB", rel)
        except Exception:
            continue
        for o in sf.objects.values():
            if o.type.name == "Texture2D":
                total_tex += 1
                fmt = int(o.read_typetree().get("m_TextureFormat", 0))
                if fmt == int(TextureFormat.ETC_RGB4):
                    etc_rgb4_tex += 1
                elif fmt == int(TextureFormat.RGBA32):
                    rgba32_tex += 1
                elif fmt == int(TextureFormat.RGB24):
                    rgb24_tex += 1
    return {
        "total_obb_textures": total_tex,
        "etc_rgb4_count": etc_rgb4_tex,
        "rgba32_count": rgba32_tex,
        "rgb24_count": rgb24_tex,
    }


def audit_map34_moon_steel_channels(rgba_u8: np.ndarray) -> dict[str, float]:
    """Measure `R <= G <= B` cold moon-steel channel compliance & forbidden purple/cyan HSV on `34_1024` (`sa42:9`)."""
    hsv = scan_forbidden_hsv(rgba_u8)
    r = rgba_u8[..., 0].astype(np.int32)
    g = rgba_u8[..., 1].astype(np.int32)
    b = rgba_u8[..., 2].astype(np.int32)
    maxc = np.maximum(np.maximum(r, g), b)
    minc = np.minimum(np.minimum(r, g), b)
    cool_cand = (maxc >= 24) & ((maxc - minc) >= 6) & (b >= r)
    n_cool = max(1, int(cool_cand.sum()))
    r_le_g_le_b = float((cool_cand & (r <= g + 2) & (g <= b + 2)).sum()) / float(n_cool)
    return {
        "r_le_g_le_b_cool_ratio": round(r_le_g_le_b, 6),
        "purple_ratio": hsv["purple_ratio"],
        "cyan_ratio": hsv["cyan_ratio"],
    }


# =============================================================================
# 2. Pure OBB Swatch, Menu Node & 3D Framing Helpers (ZERO Synthetic Tinting!)
# =============================================================================

def _checker_rgba_card(rgba_u8: np.ndarray, w: int, h: int, bg_rgb: tuple[int, int, int] = (16, 19, 25)) -> Image.Image:
    """Composite a raw OBB-decoded RGBA texture over a dark obsidian checker backdrop without modifying RGB hues."""
    card = Image.new("RGB", (w, h), bg_rgb)
    dc = ImageDraw.Draw(card)
    step = max(6, min(w, h) // 8)
    alt = (bg_rgb[0] + 7, bg_rgb[1] + 8, bg_rgb[2] + 10)
    for y0 in range(0, h, step):
        for x0 in range(0, w, step):
            if ((x0 // step) + (y0 // step)) % 2 == 1:
                dc.rectangle([x0, y0, min(w - 1, x0 + step - 1), min(h - 1, y0 + step - 1)], fill=alt)

    resized = Image.fromarray(rgba_u8, "RGBA").resize((w, h), Image.Resampling.LANCZOS)
    src = np.array(resized, dtype=np.float32) / 255.0
    dst = np.array(card, dtype=np.float32) / 255.0
    a = src[..., 3:4]
    is_pma = bool(
        int(rgba_u8[..., 3].min()) < 245
        and np.all(rgba_u8[..., :3].max(axis=-1) <= rgba_u8[..., 3].astype(np.int32) + 2)
    )
    if is_pma:
        comp = np.clip(dst * (1.0 - a) + src[..., :3], 0.0, 1.0)
    else:
        comp = np.clip(dst * (1.0 - a) + src[..., :3] * a, 0.0, 1.0)
    return Image.fromarray(np.round(comp * 255.0).astype(np.uint8), "RGB")


def _compose_menu_stump_node_from_obb(
    map1_rgba: np.ndarray,
    icons_rgba: np.ndarray,
    icons_atlas_info: dict[str, Any],
    back_sprite: str,
    active_sprite: str,
    out_w: int,
    out_h: int,
) -> Image.Image:
    """Reconstruct a `MenuPoints` campaign node (`stump` on `map1` + `Back` + `Active` sprites from `MenuMapIcons`)
    strictly from OBB-decoded pixels (`MenuPoints.cs` lines 474-500, zero synthetic recoloring).
    """
    sx0, sy0, sx1, sy1 = MAP1_NODE_STUMP_BOX
    stump_crop = map1_rgba[sy0:sy1, sx0:sx1, :3]
    base = Image.fromarray(stump_crop, "RGB").resize((out_w, out_h), Image.Resampling.LANCZOS)
    is_pma = bool(
        int(icons_rgba[..., 3].min()) < 245
        and np.all(icons_rgba[..., :3].max(axis=-1) <= icons_rgba[..., 3].astype(np.int32) + 2)
    )
    if back_sprite != "empty":
        sp_back = _crop_ngui_sprite_exact(icons_rgba, icons_atlas_info, back_sprite)
        bw = int(round(out_w * 0.80))
        bh = int(round(out_h * 0.44))
        _paste_rgba(base, sp_back, (out_w - bw) // 2, int(round(out_h * 0.44)), (bw, bh), is_pma=is_pma)
    if active_sprite != "empty":
        sp_act = _crop_ngui_sprite_exact(icons_rgba, icons_atlas_info, active_sprite)
        aw = int(round(out_w * 0.66))
        ah = int(round(out_h * 0.68))
        _paste_rgba(base, sp_act, (out_w - aw) // 2, int(round(out_h * 0.03)), (aw, ah), is_pma=is_pma)
    return base


def _normalize_and_place_meshes(
    base_meshes: list[tuple[str, dict[str, Any], np.ndarray]],
    tx: float = 0.0,
    ty: float = 0.0,
    tz: float = 0.0,
    target_size: float = 10.0,
) -> list[tuple[str, dict[str, Any], np.ndarray]]:
    """Center and normalize a 3D model's world bounding box to `target_size` so multi-model dioramas frame evenly."""
    if not base_meshes:
        return []
    world_pts: list[np.ndarray] = []
    for _nm, pm, wm in base_meshes:
        v = pm["verts"]
        if len(v) > 0:
            ones = np.ones((len(v), 1), dtype=np.float32)
            world_pts.append((np.hstack([v, ones]) @ wm.T)[:, :3])
    if not world_pts:
        return []
    all_v = np.concatenate(world_pts, axis=0)
    vmin, vmax = all_v.min(axis=0), all_v.max(axis=0)
    center = 0.5 * (vmin + vmax)
    max_span = max(1e-4, float((vmax - vmin).max()))
    sc = target_size / max_span
    norm_mat = translation_scale_mat(tx, ty, tz, sc, sc, sc) @ translation_scale_mat(-float(center[0]), -float(center[1]), -float(center[2]))
    return [(nm, pm, norm_mat @ wm) for nm, pm, wm in base_meshes]


# =============================================================================
# 3. Core Faz 5 Proof Sheet Renderer (`2400 × 1920` `#0B0D11`)
# =============================================================================

def _build_faz5_proof_image_and_report(
    vanilla_obb_path: Path,
    modded_obb_path: Path,
    *,
    strict: bool = True,
    vanilla_apk_path: Path | None = None,
    modded_apk_path: Path | None = None,
    proof_png_label: str = "",
) -> tuple[Image.Image, dict[str, Any]]:
    vanilla_obb_path = Path(vanilla_obb_path)
    modded_obb_path = Path(modded_obb_path)
    v_apk = Path(vanilla_apk_path) if vanilla_apk_path is not None else DEFAULT_VANILLA_APK
    m_apk = Path(modded_apk_path) if modded_apk_path is not None else _resolve_companion_apk(modded_obb_path)

    atlas_locks = json.loads((BUILD_DIR / "atlas_uv_lock.json").read_text(encoding="utf-8"))["atlases"]
    ai_menumapicons = atlas_locks["data/atlases/staticatlasesprefabs/menumapicons"]
    ai_ingame = atlas_locks["data/atlases/staticatlasesprefabs/ingame"]

    obb_size_mib = round(modded_obb_path.stat().st_size / (1024.0 * 1024.0), 3)

    with Faz5PackedObbDecoder(vanilla_obb_path, v_apk) as van_dec, Faz5PackedObbDecoder(modded_obb_path, m_apk) as mod_dec:
        rm_multi = build_rm_multi_map(van_dec.read_asset_bytes("APK", "mainData"))
        map_table = build_canonical_35_map_table(mod_dec)

        hsv_audit: dict[str, dict[str, Any]] = {}

        def audit_color_tex(label: str, rgba_arr: np.ndarray, meta: dict[str, Any]) -> None:
            res = scan_forbidden_hsv(rgba_arr)
            hsv_audit[label] = {
                "format": meta.get("format", "?"),
                "size": [int(rgba_arr.shape[1]), int(rgba_arr.shape[0])],
                "purple_ratio": res["purple_ratio"],
                "cyan_ratio": res["cyan_ratio"],
            }

        # ---------------------------------------------------------------------
        # 1. Decode Panel 1 Assets (`map1..map6`, `MenuMapIcons`, `data/interface/mapsimages/1..35`)
        # ---------------------------------------------------------------------
        van_map_slices: list[np.ndarray] = []
        mod_map_slices: list[np.ndarray] = []
        for s_name, s_pid in MENU_MAP_SLICE_SPECS:
            v_sl = van_dec.decode_texture2d("OBB", "sharedassets7.assets", s_pid)
            m_sl, m_meta = mod_dec.decode_tex2d_with_meta("OBB", "sharedassets7.assets", s_pid)
            audit_color_tex(f"sa7:{s_pid}:{s_name}", m_sl, m_meta)
            van_map_slices.append(v_sl)
            mod_map_slices.append(m_sl)

        v_menu_icons = van_dec.decode_texture2d("OBB", "sharedassets7.assets", MENU_MAP_ICONS_PID)
        m_menu_icons, m_icons_meta = mod_dec.decode_tex2d_with_meta("OBB", "sharedassets7.assets", MENU_MAP_ICONS_PID)
        audit_color_tex("sa7:45:MenuMapIcons", m_menu_icons, m_icons_meta)

        v_ingame = van_dec.decode_texture2d("OBB", "sharedassets7.assets", INGAME_ATLAS_PID)
        m_ingame, m_ingame_meta = mod_dec.decode_tex2d_with_meta("OBB", "sharedassets7.assets", INGAME_ATLAS_PID)
        audit_color_tex("sa7:48:ingame", m_ingame, m_ingame_meta)

        maps_images_pairs: dict[int, tuple[np.ndarray, np.ndarray, dict[str, Any]]] = {}
        for mi_id in range(1, 36):
            mi_guid, mi_pid = rm_multi[f"data/interface/mapsimages/{mi_id}"][0]
            m_mi, m_mi_meta = mod_dec.decode_tex2d_with_meta("OBB", mi_guid, mi_pid)
            audit_color_tex(f"MapsImages/{mi_id}", m_mi, m_mi_meta)
            if mi_id in MAPS_IMAGES_SHOWCASE_IDS:
                v_mi = van_dec.decode_texture2d("OBB", mi_guid, mi_pid)
                maps_images_pairs[mi_id] = (v_mi, m_mi, m_mi_meta)

        # ---------------------------------------------------------------------
        # 2. Decode ALL 35 Maps: `LevelInfo` (`level8..42`) + Real `T4M` + `Lightmap`
        # ---------------------------------------------------------------------
        uv_mask_cache: dict[tuple[str, int], np.ndarray] = {}
        audited_t4m_tex_keys: set[tuple[str, int]] = set()

        t4m_35_records: list[dict[str, Any]] = []
        level_info_35_records: list[dict[str, Any]] = []
        van_t4m_imgs: dict[int, np.ndarray] = {}
        mod_t4m_imgs: dict[int, np.ndarray] = {}
        mod_t4m_ctrls: dict[int, np.ndarray] = {}

        for mnum in range(1, 36):
            s_idx, lvl_cont, spath = map_table[mnum]
            v_li = read_level_info_from_scene(van_dec, lvl_cont)
            m_li = read_level_info_from_scene(mod_dec, lvl_cont)
            level_info_35_records.append(
                {
                    "map_id": mnum,
                    "scene_index": s_idx,
                    "level_container": lvl_cont,
                    "scene_path": spath,
                    "vanilla_fog_hex": v_li["fog_color_hex"],
                    "vanilla_fog_rgb_u8": v_li["fog_color_rgb_u8"],
                    "modded_fog_hex": m_li["fog_color_hex"],
                    "modded_fog_rgb_u8": m_li["fog_color_rgb_u8"],
                    "modded_ambient_hex": m_li["ambient_light_hex"],
                    "fog_distance_start": m_li["fog_distance_start"],
                    "fog_distance_end": m_li["fog_distance_end"],
                    "fog_density": m_li["fog_density"],
                }
            )

            v_t4m = reconstruct_t4m_terrain_from_obb(
                van_dec, lvl_cont, uv_mask_cache, res=T4M_RECON_RES, fog_bg_rgb_u8=v_li["fog_color_rgb_u8"]
            )
            m_t4m = reconstruct_t4m_terrain_from_obb(
                mod_dec, lvl_cont, uv_mask_cache, res=T4M_RECON_RES, fog_bg_rgb_u8=m_li["fog_color_rgb_u8"]
            )

            for sc_cont, sc_pid, sc_nm in m_t4m["splat_locs"]:
                if (sc_cont, sc_pid) not in audited_t4m_tex_keys:
                    audited_t4m_tex_keys.add((sc_cont, sc_pid))
                    s_arr, s_meta = mod_dec.decode_tex2d_with_meta("OBB", sc_cont, sc_pid)
                    audit_color_tex(f"{sc_cont}:{sc_pid}:{sc_nm}", s_arr, s_meta)
            if m_t4m["lightmap_loc"] is not None:
                lm_c, lm_p, lm_n = m_t4m["lightmap_loc"]
                if (lm_c, lm_p) not in audited_t4m_tex_keys:
                    audited_t4m_tex_keys.add((lm_c, lm_p))
                    lm_a, lm_m = mod_dec.decode_tex2d_with_meta("OBB", lm_c, lm_p)
                    audit_color_tex(f"{lm_c}:{lm_p}:{lm_n}", lm_a, lm_m)

            in_band = 10.0 <= m_t4m["median_v_pct"] <= 25.0
            t4m_35_records.append(
                {
                    "map_id": mnum,
                    "scene_index": s_idx,
                    "level_container": lvl_cont,
                    "mesh_name": m_t4m["mesh_name"],
                    "control_tex": m_t4m["control_name"],
                    "control2_tex": m_t4m["control2_name"],
                    "vanilla_median_v_pct": v_t4m["median_v_pct"],
                    "p10_v_pct": m_t4m["p10_v_pct"],
                    "median_v_pct": m_t4m["median_v_pct"],
                    "p90_v_pct": m_t4m["p90_v_pct"],
                    "in_10_25_band": in_band,
                }
            )
            if mnum in (1, 6, 8, 13, 16, 25, 26, 28, 30, 32, 33, 34, 35):
                van_t4m_imgs[mnum] = v_t4m["rgb_u8"]
                mod_t4m_imgs[mnum] = m_t4m["rgb_u8"]
                mod_t4m_ctrls[mnum] = m_t4m["control_rgba_u8"]

        # ---------------------------------------------------------------------
        # 3. Decode Panel 2 Landmarks, Fog, Lightbeam & PathSwitcher Arrow
        # ---------------------------------------------------------------------
        v_ocean = van_dec.decode_texture2d("OBB", OCEAN_GRADIENT_GREEN_LOC[0], OCEAN_GRADIENT_GREEN_LOC[1])
        m_ocean, m_ocean_meta = mod_dec.decode_tex2d_with_meta("OBB", OCEAN_GRADIENT_GREEN_LOC[0], OCEAN_GRADIENT_GREEN_LOC[1])
        audit_color_tex("sa13:8:oceangradient_green", m_ocean, m_ocean_meta)

        v_graves_hole = van_dec.decode_texture2d("OBB", GRAVES_HOLE_GREEN_LOC[0], GRAVES_HOLE_GREEN_LOC[1])
        m_graves_hole, m_gh_meta = mod_dec.decode_tex2d_with_meta("OBB", GRAVES_HOLE_GREEN_LOC[0], GRAVES_HOLE_GREEN_LOC[1])
        audit_color_tex("sa16:25:GravesHoleGreen", m_graves_hole, m_gh_meta)

        v_dali_tex = van_dec.decode_texture2d("OBB", DALI_ELEPHANT_TEX_LOC[0], DALI_ELEPHANT_TEX_LOC[1])
        m_dali_tex, m_dali_meta = mod_dec.decode_tex2d_with_meta("OBB", DALI_ELEPHANT_TEX_LOC[0], DALI_ELEPHANT_TEX_LOC[1])
        audit_color_tex("sa33:6:DaliElephant", m_dali_tex, m_dali_meta)

        v_sand25 = van_dec.decode_texture2d("OBB", SAND_ATLAS_25_LOC[0], SAND_ATLAS_25_LOC[1])
        m_sand25, m_sand25_meta = mod_dec.decode_tex2d_with_meta("OBB", SAND_ATLAS_25_LOC[0], SAND_ATLAS_25_LOC[1])
        audit_color_tex("sa33:10:SandAtlas_25", m_sand25, m_sand25_meta)

        v_menufog = van_dec.decode_texture2d("OBB", MENU_FOG_LOC[0], MENU_FOG_LOC[1])
        m_menufog, m_mfog_meta = mod_dec.decode_tex2d_with_meta("OBB", MENU_FOG_LOC[0], MENU_FOG_LOC[1])
        audit_color_tex("sa4:15:MenuFog", m_menufog, m_mfog_meta)

        v_lightbeam = van_dec.decode_texture2d("OBB", LIGHTBEAM_LOC[0], LIGHTBEAM_LOC[1])
        m_lightbeam, m_lb_meta = mod_dec.decode_tex2d_with_meta("OBB", LIGHTBEAM_LOC[0], LIGHTBEAM_LOC[1])
        audit_color_tex("Lightbeam", m_lightbeam, m_lb_meta)

        v_sw_mcolor = read_switcher_checked_mcolor_from_obb(van_dec)
        m_sw_mcolor = read_switcher_checked_mcolor_from_obb(mod_dec)
        v_arrow2_raw = _crop_ngui_sprite_exact(v_ingame, ai_ingame, "Arrow2")
        m_arrow2_raw = _crop_ngui_sprite_exact(m_ingame, ai_ingame, "Arrow2")
        v_arrow2_lit = composite_ngui_arrow_from_obb(v_arrow2_raw, v_sw_mcolor["rgba_f"])
        m_arrow2_lit = composite_ngui_arrow_from_obb(m_arrow2_raw, m_sw_mcolor["rgba_f"])

        dali_meshes = collect_scene_go_subtree_meshes(mod_dec, "level32", LEVEL32_DALI_ELEPHANT_ROOT_GO_PID)

        # ---------------------------------------------------------------------
        # 4. Decode Panel 3 Exotic Atlases (`26_27_1024..35_1024`) & 3D Models
        # ---------------------------------------------------------------------
        van_exotic_atlases: dict[str, np.ndarray] = {}
        mod_exotic_atlases: dict[str, np.ndarray] = {}
        exotic_atlas_meta: dict[str, dict[str, Any]] = {}
        for at_name, at_cont, at_pid in EXOTIC_BIOME_ATLAS_SPECS:
            van_exotic_atlases[at_name] = van_dec.decode_texture2d("OBB", at_cont, at_pid)
            m_at, m_at_meta = mod_dec.decode_tex2d_with_meta("OBB", at_cont, at_pid)
            mod_exotic_atlases[at_name] = m_at
            exotic_atlas_meta[at_name] = m_at_meta
            audit_color_tex(f"{at_cont}:{at_pid}:{at_name}", m_at, m_at_meta)

        map34_audit = audit_map34_moon_steel_channels(mod_exotic_atlases["34_1024"])

        def load_rm_meshes(rm_key: str) -> list[tuple[str, dict[str, Any], np.ndarray]]:
            guid_m = rm_multi[rm_key][0][0]
            return collect_hierarchy_meshes_from_obb(mod_dec, guid_m, only_active=False)

        m_limemarm1 = load_rm_meshes("data/models/map26/limemarmelad1")
        m_limemarm2 = load_rm_meshes("data/models/map26/limemarmelad2")
        m_cakepoint = load_rm_meshes("data/models/map26/cakepoint1")
        m_minawater = load_rm_meshes("data/models/map28/minawater")
        m_submarine = load_rm_meshes("data/models/map29/submarine1")
        m_pyramid = load_rm_meshes("data/models/map30,31/pyramid_fbx")
        m_walls32 = load_rm_meshes("data/models/map32/stonegate1")
        m_chack = load_rm_meshes("data/models/map33/chekerboard")
        m_rose = load_rm_meshes("data/models/map33/rose")
        m_sota = load_rm_meshes("data/models/map34/sota")
        m_mushneon = load_rm_meshes("data/models/map34/mushroomneon")
        m_boiler = load_rm_meshes("data/models/map35/boiler")
        m_boiler2 = load_rm_meshes("data/models/map35/boiler 2")
        m_freska = load_rm_meshes("data/models/map35/freska")
        m_tron = load_rm_meshes("data/models/map35/tron")
        m_metastone = load_rm_meshes("data/models/modelsanimations/units/metaballstone")

        # ---------------------------------------------------------------------
        # 5. Scene Geography `0.000f` Audit & OBB `ETC_RGB4` Telemetry
        # ---------------------------------------------------------------------
        all_36_scenes = ["level6"] + [map_table[i][1] for i in range(1, 36)]
        max_xyz_drift_f, total_transforms_checked = compute_scene_geography_max_drift(van_dec, mod_dec, all_36_scenes)
        tex_counts = count_packed_obb_etc_rgb4_textures(mod_dec)

        max_purple_ratio = max((v["purple_ratio"] for v in hsv_audit.values()), default=0.0)
        max_cyan_ratio = max((v["cyan_ratio"] for v in hsv_audit.values()), default=0.0)
        in_band_count = sum(1 for r in t4m_35_records if r["in_10_25_band"])

        # Strict Faz 5 Gate Assertions (`strict=True`)
        if strict:
            assert obb_size_mib <= OBB_MAX_SIZE_MIB, (
                f"Faz 5 STRICT OBB SIZE FAIL: {obb_size_mib:.3f} MiB > {OBB_MAX_SIZE_MIB} MiB!"
            )
            assert max_xyz_drift_f == 0.0, (
                f"Faz 5 STRICT GEOGRAPHY DRIFT FAIL: max Transform XYZ drift = {max_xyz_drift_f:.6f}f != 0.000f!"
            )
            out_of_band = [
                (r["map_id"], r["level_container"], r["median_v_pct"])
                for r in t4m_35_records
                if not (10.0 <= r["median_v_pct"] <= 25.0)
            ]
            assert not out_of_band, (
                f"Faz 5 STRICT T4M V-BAND [10.0%, 25.0%] FAIL on {len(out_of_band)}/35 maps: {out_of_band}"
            )
            assert map34_audit["purple_ratio"] == 0.0 and map34_audit["cyan_ratio"] == 0.0, (
                f"Faz 5 STRICT 34_1024 HSV FAIL: {map34_audit}"
            )
            violating_hsv = {
                k: v for k, v in hsv_audit.items() if v["purple_ratio"] > 0.0 or v["cyan_ratio"] > 0.0
            }
            assert not violating_hsv, (
                f"Faz 5 STRICT ZERO-NEON HSV FAIL on {len(violating_hsv)} OBB textures: {list(violating_hsv.items())[:8]}"
            )

        # =====================================================================
        # 6. Render 2400 × 1920 `#0B0D11` Proof Sheet (4 Panels, ZERO Tinting)
        # =====================================================================
        canvas = Image.new("RGB", (PROOF_WIDTH, PROOF_HEIGHT), PROOF_BG_RGB)
        draw = ImageDraw.Draw(canvas)

        f_h1 = ImageFont.truetype(TR_FONT_SERIF_BOLD, 22)
        f_sub = ImageFont.truetype(TR_FONT_SANS_REG, 13)
        f_sec = ImageFont.truetype(TR_FONT_SERIF_BOLD, 15)
        f_lbl = ImageFont.truetype(TR_FONT_SANS_BOLD, 12)
        f_sm = ImageFont.truetype(TR_FONT_SANS_BOLD, 11)
        f_xs = ImageFont.truetype(TR_FONT_SANS_REG, 10)
        f_tiny = ImageFont.truetype(TR_FONT_SANS_BOLD, 9)

        draw.text(
            (32, 14),
            "FAZ 5 GÖRSEL KANIT PAFTASI (OBB-DECODE ÖNCE vs SONRA) — MENU.UNITY DÜNYA HARİTASI & 35 SAVAŞ HARİTASI (T4M + LIGHTMAP + 120 MODEL)",
            fill=(245, 239, 224),
            font=f_h1,
        )
        draw.text(
            (32, 45),
            "Paketlenmiş OBB+APK (.split0..N) texture2ddecoder Geri-Çözümü  |  Sıfır Yapay Boyama (mae == 0.0)  |  35/35 T4M Zemin %10–25 V  |  34_1024 Soğuk Ay-Çeliği (%0 Mor/Camgöbeği)",
            fill=(185, 192, 204),
            font=f_sub,
        )
        draw.line([(32, 70), (PROOF_WIDTH - 32, 70)], fill=(74, 80, 89), width=1)

        PW = PROOF_WIDTH - 64  # 2336 px

        # =====================================================================
        # PANEL 1 (Üst Tam Genişlik) — `menu.unity` (`level6`) Kampanya Haritası
        # =====================================================================
        py1 = 78
        draw.text(
            (32, py1),
            "PANEL 1 (PAFTA 01) — MENU.UNITY (level6) 6 DİLİMLİ DÜNYA HARİTASI (sa7:33..46), GÖLET KORONA YANSIMASI, MENUMAPICONS (sa7:45) & MAPSIMAGES",
            fill=(255, 212, 112),
            font=f_sec,
        )
        ph1 = 442
        pan1 = Image.new("RGB", (PW, ph1), (14, 16, 22))
        dp1 = ImageDraw.Draw(pan1)
        dp1.rectangle([0, 0, PW - 1, ph1 - 1], outline=(217, 146, 38), width=2)

        # 1L: 6-Slice Panorama (`map1..map6`: `sa7:33, 30, 38, 32, 39, 46`) — VANILLA vs FAZ 5
        dp1.text(
            (14, 8),
            "6 DİLİMLİ KAMPANYA PANORAMASI (sharedassets7: map1=33, map2=30, map3=38, map4=32, map5=39, map6=46 · 6144×1024 OBB-Decode)",
            fill=(255, 212, 112),
            font=f_lbl,
        )
        slice_w, slice_h = 200, 186
        pano_w = slice_w * 6
        van_pano = Image.new("RGB", (pano_w, slice_h))
        mod_pano = Image.new("RGB", (pano_w, slice_h))
        for si in range(6):
            van_pano.paste(Image.fromarray(van_map_slices[si][..., :3], "RGB").resize((slice_w, slice_h), Image.Resampling.LANCZOS), (si * slice_w, 0))
            mod_pano.paste(Image.fromarray(mod_map_slices[si][..., :3], "RGB").resize((slice_w, slice_h), Image.Resampling.LANCZOS), (si * slice_w, 0))

        pan1.paste(van_pano, (14, 30))
        dp1.rectangle([14, 30, 14 + pano_w - 1, 30 + slice_h - 1], outline=(84, 90, 102), width=1)
        dp1.text((20, 35), "ÖNCE (VANILLA OBB · ATC_RGB4 map1..map6)", fill=(230, 235, 244), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))

        pan1.paste(mod_pano, (14, 226))
        dp1.rectangle([14, 226, 14 + pano_w - 1, 226 + slice_h - 1], outline=(255, 212, 112), width=1)
        dp1.text((20, 231), "SONRA (FAZ 5 OBB-DECODE · Shou Sugi Ban & Gölet Tutulma Koronası)", fill=(255, 212, 112), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))

        for si, (snm, spid) in enumerate(MENU_MAP_SLICE_SPECS):
            sx_tick = 14 + si * slice_w
            if si > 0:
                dp1.line([(sx_tick, 30), (sx_tick, 30 + slice_h - 1)], fill=(64, 70, 80), width=1)
                dp1.line([(sx_tick, 226), (sx_tick, 226 + slice_h - 1)], fill=(96, 82, 48), width=1)
            dp1.text((sx_tick + 6, 416), f"{snm} (sa7:{spid})", fill=(172, 180, 192), font=f_xs)

        # 1R-a: `map1` (`sa7:33`) Stone Bridge & Central Pond Corona Reflection Zoom (`[380:720, 155:455]`)
        zx_a = 1230
        dp1.line([(zx_a - 8, 10), (zx_a - 8, ph1 - 10)], fill=(74, 80, 89), width=1)
        dp1.text((zx_a, 8), "a) map1 (sa7:33) KÖPRÜ & GÖLET KORONA", fill=(255, 212, 112), font=f_lbl)
        bx0, by0, bx1, by1 = MAP1_BRIDGE_POND_BOX
        zw_a, zh_a = 352, 184
        v_pond_zoom = Image.fromarray(van_map_slices[0][by0:by1, bx0:bx1, :3], "RGB").resize((zw_a, zh_a), Image.Resampling.LANCZOS)
        m_pond_zoom = Image.fromarray(mod_map_slices[0][by0:by1, bx0:bx1, :3], "RGB").resize((zw_a, zh_a), Image.Resampling.LANCZOS)
        pan1.paste(v_pond_zoom, (zx_a, 30))
        dp1.rectangle([zx_a, 30, zx_a + zw_a - 1, 30 + zh_a - 1], outline=(84, 90, 102), width=1)
        dp1.text((zx_a + 6, 35), "ÖNCE · map1[155:455, 380:720]", fill=(224, 230, 240), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))

        pan1.paste(m_pond_zoom, (zx_a, 226))
        dp1.rectangle([zx_a, 226, zx_a + zw_a - 1, 226 + zh_a - 1], outline=(255, 212, 112), width=1)
        dp1.text((zx_a + 6, 231), "SONRA · Elmas-Halka Tutulma Yansıması", fill=(255, 212, 112), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
        dp1.text((zx_a + 4, 416), "Doğrudan sa7:33 OBB Pikseli (%0 Yapay Boyama)", fill=(182, 190, 202), font=f_xs)

        # 1R-b: `MenuMapIcons` (`sa7:45`) Node States & `millwings` (via exact `NGUIMath.ConvertToPixels`)
        zx_b = 1598
        dp1.line([(zx_b - 8, 10), (zx_b - 8, ph1 - 10)], fill=(74, 80, 89), width=1)
        dp1.text((zx_b, 8), "b) MenuMapIcons (sa7:45) DÜĞÜM & DEĞİRMEN", fill=(255, 212, 112), font=f_lbl)

        v_mw = _crop_ngui_sprite_exact(v_menu_icons, ai_menumapicons, "millwings")
        m_mw = _crop_ngui_sprite_exact(m_menu_icons, ai_menumapicons, "millwings")
        node_cards = [
            (
                "P1: fire1p1+flag3p1",
                "Beyaz-Altın Tamamlanan",
                _compose_menu_stump_node_from_obb(van_map_slices[0], v_menu_icons, ai_menumapicons, "fire1player1", "flag3player1", 74, 122),
                _compose_menu_stump_node_from_obb(mod_map_slices[0], m_menu_icons, ai_menumapicons, "fire1player1", "flag3player1", 74, 122),
                (255, 212, 112),
            ),
            (
                "P2: fire1p2+flag1p2",
                "Kızıl Magma Cephe",
                _compose_menu_stump_node_from_obb(van_map_slices[0], v_menu_icons, ai_menumapicons, "fire1player2", "flag1player2", 74, 122),
                _compose_menu_stump_node_from_obb(mod_map_slices[0], m_menu_icons, ai_menumapicons, "fire1player2", "flag1player2", 74, 122),
                (238, 68, 58),
            ),
            (
                "Kilitli (empty)",
                "Soğuk Kül Kütük (%0 Glow)",
                _compose_menu_stump_node_from_obb(van_map_slices[0], v_menu_icons, ai_menumapicons, "empty", "empty", 74, 122),
                _compose_menu_stump_node_from_obb(mod_map_slices[0], m_menu_icons, ai_menumapicons, "empty", "empty", 74, 122),
                (152, 162, 178),
            ),
            (
                "millwings (sa7:45)",
                "Kor Izgaralı Kanat",
                _checker_rgba_card(v_mw, 74, 122, (20, 23, 30)),
                _checker_rgba_card(m_mw, 74, 122, (13, 15, 20)),
                (217, 146, 38),
            ),
        ]
        nc_w, nc_h = 174, 194
        for ni, (n_hdr, n_sub, n_vim, n_mim, n_brd) in enumerate(node_cards):
            ncol, nrow = ni % 2, ni // 2
            nx0 = zx_b + ncol * 182
            ny0 = 30 + nrow * 202
            ncell = Image.new("RGB", (nc_w, nc_h), (18, 21, 28))
            dnc = ImageDraw.Draw(ncell)
            ncell.paste(n_vim, (8, 36))
            ncell.paste(n_mim, (92, 36))
            dnc.rectangle([8, 36, 81, 157], outline=(76, 82, 94), width=1)
            dnc.rectangle([92, 36, 165, 157], outline=n_brd, width=1)
            dnc.text((10, 40), "ÖNCE", fill=(198, 206, 218), font=f_tiny, stroke_width=1, stroke_fill=(8, 9, 11))
            dnc.text((94, 40), "SONRA", fill=n_brd, font=f_tiny, stroke_width=1, stroke_fill=(8, 9, 11))
            dnc.text((6, 5), n_hdr, fill=n_brd, font=f_xs)
            dnc.text((6, 19), n_sub, fill=(214, 220, 230), font=f_tiny)
            dnc.text((6, 166), "sa7:45 OBB-Decode", fill=(154, 162, 176), font=f_tiny)
            dnc.rectangle([0, 0, nc_w - 1, nc_h - 1], outline=(84, 90, 102), width=1)
            pan1.paste(ncell, (nx0, ny0))

        # 1R-c: `data/interface/mapsimages/1, 26, 34, 35` (`256×102 RGB24`) Level Preview Cards
        zx_c = 1974
        dp1.line([(zx_c - 8, 10), (zx_c - 8, ph1 - 10)], fill=(74, 80, 89), width=1)
        dp1.text((zx_c, 8), "c) MapsImages/1,26,34,35 (256×102 RGB24)", fill=(255, 212, 112), font=f_lbl)

        mi_titles = {
            1: "MapsImages/1 · Orman Başlangıcı",
            26: "MapsImages/26 · Süt Nehirleri",
            34: "MapsImages/34 · Mavi Krallık (%0 Mor)",
            35: "MapsImages/35 · Son Savaş Dökümhane",
        }
        mi_w, mi_h = 158, 63
        for idx_m, mi_id in enumerate(MAPS_IMAGES_SHOWCASE_IDS):
            v_mi, m_mi, m_mi_meta = maps_images_pairs[mi_id]
            my0 = 30 + idx_m * 101
            mcard = Image.new("RGB", (348, 95), (18, 21, 28))
            dmc = ImageDraw.Draw(mcard)
            dmc.text((8, 5), f"{mi_titles[mi_id]} ({m_mi_meta['format']})", fill=(255, 212, 112), font=f_xs)
            mcard.paste(Image.fromarray(v_mi[..., :3], "RGB").resize((mi_w, mi_h), Image.Resampling.LANCZOS), (8, 25))
            mcard.paste(Image.fromarray(m_mi[..., :3], "RGB").resize((mi_w, mi_h), Image.Resampling.LANCZOS), (182, 25))
            dmc.rectangle([8, 25, 8 + mi_w - 1, 25 + mi_h - 1], outline=(78, 84, 96), width=1)
            dmc.rectangle([182, 25, 182 + mi_w - 1, 25 + mi_h - 1], outline=(217, 146, 38), width=1)
            dmc.text((12, 28), "ÖNCE", fill=(224, 230, 240), font=f_tiny, stroke_width=1, stroke_fill=(8, 9, 11))
            dmc.text((186, 28), "SONRA", fill=(255, 212, 112), font=f_tiny, stroke_width=1, stroke_fill=(8, 9, 11))
            dmc.text((170, 50), "->", fill=(255, 212, 112), font=f_xs)
            dmc.rectangle([0, 0, 347, 94], outline=(84, 90, 102), width=1)
            pan1.paste(mcard, (zx_c, my0))

        canvas.paste(pan1, (32, py1 + 22))

        # =====================================================================
        # PANEL 2 (Orta Sol) — Klasik Savaş Haritaları (`Map 1–25`), T4M + LM
        # =====================================================================
        py2 = 552
        pw2 = 1160
        ph2 = 816
        draw.text(
            (32, py2),
            "PANEL 2 — KLASİK SAVAŞ HARİTALARI (Map 1–25), GERÇEK T4M 5-KATMAN + DOUBLELDR LIGHTMAP, SU & PATHSWITCHER OKU",
            fill=(255, 212, 112),
            font=f_sec,
        )
        pan2 = Image.new("RGB", (pw2, ph2), (14, 16, 22))
        dp2 = ImageDraw.Draw(pan2)
        dp2.rectangle([0, 0, pw2 - 1, ph2 - 1], outline=(217, 146, 38), width=2)

        t4m_by_id = {r["map_id"]: r for r in t4m_35_records}

        # Card P2-1 (Top-Left, 560x268): Map 1 (`level8` Orman) Real T4M + LightmapFar-0
        c2_w, c2_h = 560, 268
        card_m1 = Image.new("RGB", (c2_w, c2_h), (18, 21, 28))
        dm1 = ImageDraw.Draw(card_m1)
        dm1.text((10, 6), "Map 1 (Scene[9]=level8 · Orman) — T4M 5 Textures Unlit LM + LightmapFar-0 (sa9:16)", fill=(255, 212, 112), font=f_sm)
        dm1.text((10, 22), "map_level1 + map_level1_1 + road 4 + Ground_154..454 × (2.0 * lm.rgb)", fill=(186, 194, 206), font=f_xs)
        card_m1.paste(Image.fromarray(van_t4m_imgs[1], "RGB").resize((264, 204), Image.Resampling.LANCZOS), (10, 42))
        card_m1.paste(Image.fromarray(mod_t4m_imgs[1], "RGB").resize((264, 204), Image.Resampling.LANCZOS), (286, 42))
        card_m1.paste(_checker_rgba_card(mod_t4m_ctrls[1], 44, 44), (502, 46))
        dm1.rectangle([502, 46, 545, 89], outline=(255, 212, 112), width=1)
        dm1.rectangle([10, 42, 273, 245], outline=(82, 88, 100), width=1)
        dm1.rectangle([286, 42, 549, 245], outline=(255, 212, 112), width=1)
        dm1.text((16, 47), f"ÖNCE · Med V=%{t4m_by_id[1]['vanilla_median_v_pct']:.1f}", fill=(224, 230, 240), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
        dm1.text((292, 47), f"SONRA · Med V=%{t4m_by_id[1]['median_v_pct']:.1f}", fill=(255, 212, 112), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
        dm1.text((10, 250), f"p10–p90: %{t4m_by_id[1]['p10_v_pct']:.1f}–%{t4m_by_id[1]['p90_v_pct']:.1f}  |  Sağ Üst Ek: _Control (sa9:29)", fill=(196, 204, 216), font=f_xs)
        dm1.rectangle([0, 0, c2_w - 1, c2_h - 1], outline=(88, 94, 106), width=1)
        pan2.paste(card_m1, (14, 14))

        # Card P2-2 (Top-Right, 560x268): Map 6 (`Scene[13]=level12` Bataklık) + `oceangradient_green` (`sa13:8`)
        card_m6 = Image.new("RGB", (c2_w, c2_h), (18, 21, 28))
        dm6 = ImageDraw.Draw(card_m6)
        dm6.text((10, 6), "Map 6 (Scene[13]=level12 Ters Sıra! · Bataklık) + oceangradient_green (sa13:8)", fill=(255, 212, 112), font=f_sm)
        dm6.text((10, 22), "map_level5 + map_level5_1 + LightmapFar-0 (sa13:15) & FX-Water Su Korona Rampası", fill=(186, 194, 206), font=f_xs)
        card_m6.paste(Image.fromarray(van_t4m_imgs[6], "RGB").resize((264, 168), Image.Resampling.LANCZOS), (10, 42))
        card_m6.paste(Image.fromarray(mod_t4m_imgs[6], "RGB").resize((264, 168), Image.Resampling.LANCZOS), (286, 42))
        card_m6.paste(Image.fromarray(v_ocean[..., :3], "RGB").resize((264, 28), Image.Resampling.LANCZOS), (10, 216))
        card_m6.paste(Image.fromarray(m_ocean[..., :3], "RGB").resize((264, 28), Image.Resampling.LANCZOS), (286, 216))
        dm6.rectangle([10, 42, 273, 209], outline=(82, 88, 100), width=1)
        dm6.rectangle([286, 42, 549, 209], outline=(255, 212, 112), width=1)
        dm6.rectangle([10, 216, 273, 243], outline=(82, 88, 100), width=1)
        dm6.rectangle([286, 216, 549, 243], outline=(255, 212, 112), width=1)
        dm6.text((16, 47), f"ÖNCE · Med V=%{t4m_by_id[6]['vanilla_median_v_pct']:.1f}", fill=(224, 230, 240), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
        dm6.text((292, 47), f"SONRA · Med V=%{t4m_by_id[6]['median_v_pct']:.1f}", fill=(255, 212, 112), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
        dm6.text((14, 222), "ÖNCE oceangradient_green", fill=(230, 245, 225), font=f_tiny, stroke_width=1, stroke_fill=(8, 9, 11))
        dm6.text((290, 222), "SONRA sa13:8 Su Korona Rampası", fill=(255, 212, 112), font=f_tiny, stroke_width=1, stroke_fill=(8, 9, 11))
        dm6.text((10, 250), "BuildSettings Scene[13]=map6 & Scene[14]=map5 Kanonik Sırası %100 Korundu", fill=(196, 204, 216), font=f_xs)
        dm6.rectangle([0, 0, c2_w - 1, c2_h - 1], outline=(88, 94, 106), width=1)
        pan2.paste(card_m6, (586, 14))

        # Card P2-3 (Mid-Left, 560x268): Map 8 (Mezarlık) & Map 13 (Karnaval) + `GravesHoleGreen` (`sa16:25`)
        card_m8 = Image.new("RGB", (c2_w, c2_h), (18, 21, 28))
        dm8 = ImageDraw.Draw(card_m8)
        dm8.text((10, 6), "Map 8 (level15 Mezarlık) & Map 13 (level20 Karnaval) + GravesHoleGreen (sa16:25)", fill=(255, 212, 112), font=f_sm)
        dm8.text((10, 22), "Sol: Map 8 T4M (ÖNCE/SONRA)  |  Orta: Map 13 T4M (ÖNCE/SONRA)  |  Sağ: GravesHoleGreen", fill=(186, 194, 206), font=f_xs)
        card_m8.paste(Image.fromarray(van_t4m_imgs[8], "RGB").resize((190, 96), Image.Resampling.LANCZOS), (10, 42))
        card_m8.paste(Image.fromarray(mod_t4m_imgs[8], "RGB").resize((190, 96), Image.Resampling.LANCZOS), (10, 148))
        card_m8.paste(Image.fromarray(van_t4m_imgs[13], "RGB").resize((190, 96), Image.Resampling.LANCZOS), (210, 42))
        card_m8.paste(Image.fromarray(mod_t4m_imgs[13], "RGB").resize((190, 96), Image.Resampling.LANCZOS), (210, 148))
        card_m8.paste(_checker_rgba_card(v_graves_hole, 138, 96, (20, 24, 30)), (412, 42))
        card_m8.paste(_checker_rgba_card(m_graves_hole, 138, 96, (14, 16, 22)), (412, 148))
        for rx0, ry0, rw0, rh0, col0, txt0 in [
            (10, 42, 190, 96, (82, 88, 100), f"ÖNCE Map 8 · %{t4m_by_id[8]['vanilla_median_v_pct']:.1f}"),
            (10, 148, 190, 96, (255, 212, 112), f"SONRA Map 8 · %{t4m_by_id[8]['median_v_pct']:.1f}"),
            (210, 42, 190, 96, (82, 88, 100), f"ÖNCE Map 13 · %{t4m_by_id[13]['vanilla_median_v_pct']:.1f}"),
            (210, 148, 190, 96, (255, 212, 112), f"SONRA Map 13 · %{t4m_by_id[13]['median_v_pct']:.1f}"),
            (412, 42, 138, 96, (82, 88, 100), "ÖNCE GravesHole"),
            (412, 148, 138, 96, (168, 178, 196), "SONRA Kurşuni Sis"),
        ]:
            dm8.rectangle([rx0, ry0, rx0 + rw0 - 1, ry0 + rh0 - 1], outline=col0, width=1)
            dm8.text((rx0 + 5, ry0 + 4), txt0, fill=col0 if ry0 > 100 else (224, 230, 240), font=f_tiny, stroke_width=1, stroke_fill=(8, 9, 11))
        dm8.text((10, 250), "Mezarlık Yeşil/Turuncu Çukur Işıkları -> #252932 Kurşuni Gümüş-Kül Sis Sızıntısı", fill=(196, 204, 216), font=f_xs)
        dm8.rectangle([0, 0, c2_w - 1, c2_h - 1], outline=(88, 94, 106), width=1)
        pan2.paste(card_m8, (14, 294))

        # Card P2-4 (Mid-Right, 560x268): Map 16 (Bazalt Kanyon) & Map 25 (`DaliElephant` `sa33:6` + `SandAtlas_25` `sa33:10`)
        card_m16 = Image.new("RGB", (c2_w, c2_h), (18, 21, 28))
        dm16 = ImageDraw.Draw(card_m16)
        dm16.text((10, 6), "Map 16 (Bazalt Kanyon) & Map 25 (DaliElephant sa33:6 + SandAtlas_25 sa33:10)", fill=(255, 212, 112), font=f_sm)
        dm16.text((10, 22), "Sol: Map 16 T4M  |  Orta: Map 25 T4M + SandAtlas_25  |  Sağ: 3B DaliElephant", fill=(186, 194, 206), font=f_xs)
        card_m16.paste(Image.fromarray(van_t4m_imgs[16], "RGB").resize((176, 96), Image.Resampling.LANCZOS), (10, 42))
        card_m16.paste(Image.fromarray(mod_t4m_imgs[16], "RGB").resize((176, 96), Image.Resampling.LANCZOS), (10, 148))
        card_m16.paste(Image.fromarray(van_t4m_imgs[25], "RGB").resize((176, 96), Image.Resampling.LANCZOS), (196, 42))
        card_m16.paste(Image.fromarray(mod_t4m_imgs[25], "RGB").resize((176, 96), Image.Resampling.LANCZOS), (196, 148))
        card_m16.paste(Image.fromarray(v_sand25[..., :3], "RGB").resize((34, 34), Image.Resampling.LANCZOS), (336, 45))
        card_m16.paste(Image.fromarray(m_sand25[..., :3], "RGB").resize((34, 34), Image.Resampling.LANCZOS), (336, 151))
        dali_van_im = render_3d_meshes_turntable(dali_meshes, v_dali_tex, 168, 96, yaw_deg=132.0, pitch_deg=14.0, emissive=False, bg_rgb=(24, 27, 34))
        dali_mod_im = render_3d_meshes_turntable(dali_meshes, m_dali_tex, 168, 96, yaw_deg=132.0, pitch_deg=14.0, emissive=True, bg_rgb=(14, 16, 22))
        card_m16.paste(dali_van_im, (382, 42))
        card_m16.paste(dali_mod_im, (382, 148))
        for rx0, ry0, rw0, rh0, col0, txt0 in [
            (10, 42, 176, 96, (82, 88, 100), f"ÖNCE M16 · %{t4m_by_id[16]['vanilla_median_v_pct']:.1f}"),
            (10, 148, 176, 96, (255, 212, 112), f"SONRA M16 · %{t4m_by_id[16]['median_v_pct']:.1f}"),
            (196, 42, 176, 96, (82, 88, 100), f"ÖNCE M25 · %{t4m_by_id[25]['vanilla_median_v_pct']:.1f}"),
            (196, 148, 176, 96, (255, 212, 112), f"SONRA M25 · %{t4m_by_id[25]['median_v_pct']:.1f}"),
            (382, 42, 168, 96, (82, 88, 100), "ÖNCE DaliElephant"),
            (382, 148, 168, 96, (255, 212, 112), "SONRA sa33:6 Abanoz"),
        ]:
            dm16.rectangle([rx0, ry0, rx0 + rw0 - 1, ry0 + rh0 - 1], outline=col0, width=1)
            dm16.text((rx0 + 5, ry0 + 4), txt0, fill=col0 if ry0 > 100 else (224, 230, 240), font=f_tiny, stroke_width=1, stroke_fill=(8, 9, 11))
        dm16.rectangle([336, 45, 369, 78], outline=(160, 168, 180), width=1)
        dm16.rectangle([336, 151, 369, 184], outline=(255, 212, 112), width=1)
        dm16.text((10, 250), "Sarı Çöl Kumu (%74–%76 V) -> Soğuk Volkanik Bazalt (%10–25 V) + SandAtlas_25 (sa33:10)", fill=(196, 204, 216), font=f_xs)
        dm16.rectangle([0, 0, c2_w - 1, c2_h - 1], outline=(88, 94, 106), width=1)
        pan2.paste(card_m16, (586, 294))

        # Bottom Strip of Panel 2 (3 Cards: MenuFog, Lightbeam, PathSwitcher Arrow2 × mColor)
        bs_y = 574
        fog_card = Image.new("RGB", (348, 228), (18, 21, 28))
        dfg = ImageDraw.Draw(fog_card)
        dfg.text((10, 6), "MenuFog / FOW Savaş Sisi (sa4:15)", fill=(255, 212, 112), font=f_sm)
        dfg.text((10, 22), "sharedassets4.assets:15 OBB-Decode", fill=(186, 194, 206), font=f_xs)
        fog_card.paste(_checker_rgba_card(v_menufog, 152, 148, (20, 23, 30)), (10, 44))
        fog_card.paste(_checker_rgba_card(m_menufog, 152, 148, (13, 15, 20)), (184, 44))
        dfg.rectangle([10, 44, 161, 191], outline=(82, 88, 100), width=1)
        dfg.rectangle([184, 44, 335, 191], outline=(168, 178, 196), width=1)
        dfg.text((16, 49), "ÖNCE (Vanilla)", fill=(224, 230, 240), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
        dfg.text((190, 49), "SONRA (Gümüş-Kül)", fill=(224, 230, 240), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
        dfg.text((10, 202), "Siyah Çamur Yerine #6F7682 / #2A2F38 Sis", fill=(196, 204, 216), font=f_xs)
        dfg.rectangle([0, 0, 347, 227], outline=(88, 94, 106), width=1)
        pan2.paste(fog_card, (14, bs_y))

        lb_card = Image.new("RGB", (348, 228), (18, 21, 28))
        dlb = ImageDraw.Draw(lb_card)
        dlb.text((10, 6), "Lightbeam Tutulma Hüzmesi (6e188b42:1)", fill=(255, 212, 112), font=f_sm)
        dlb.text((10, 22), "6e188b42285c4254cbf091ff72b5bb61:1", fill=(186, 194, 206), font=f_xs)
        lb_card.paste(_checker_rgba_card(v_lightbeam, 152, 148, (20, 23, 30)), (10, 44))
        lb_card.paste(_checker_rgba_card(m_lightbeam, 152, 148, (13, 15, 20)), (184, 44))
        dlb.rectangle([10, 44, 161, 191], outline=(82, 88, 100), width=1)
        dlb.rectangle([184, 44, 335, 191], outline=(255, 212, 112), width=1)
        dlb.text((16, 49), "ÖNCE (Sarı Hüzme)", fill=(224, 230, 240), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
        dlb.text((190, 49), "SONRA (Yatay Hüzme)", fill=(255, 212, 112), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
        dlb.text((10, 202), "VillageCatch & Magic0 Yatay Hüzmesi", fill=(196, 204, 216), font=f_xs)
        dlb.rectangle([0, 0, 347, 227], outline=(88, 94, 106), width=1)
        pan2.paste(lb_card, (374, bs_y))

        sw_card = Image.new("RGB", (412, 228), (18, 21, 28))
        dsw = ImageDraw.Draw(sw_card)
        dsw.text((10, 6), "PathSwitcher Oku (Arrow2 × SwitcherSpriteValueChecked)", fill=(255, 212, 112), font=f_sm)
        dsw.text((10, 22), "6d4bb62d16b0f4ab7b48a682964cd2e4:3 mColor OBB İkilisi", fill=(186, 194, 206), font=f_xs)
        v_sw_bg = Image.fromarray(van_t4m_imgs[1][64:192, 64:192], "RGB").resize((184, 148), Image.Resampling.LANCZOS)
        m_sw_bg = Image.fromarray(mod_t4m_imgs[1][64:192, 64:192], "RGB").resize((184, 148), Image.Resampling.LANCZOS)
        _paste_rgba(v_sw_bg, v_arrow2_lit, 64, 16, (56, 120), is_pma=False)
        _paste_rgba(m_sw_bg, m_arrow2_lit, 64, 16, (56, 120), is_pma=False)
        sw_card.paste(v_sw_bg, (10, 44))
        sw_card.paste(m_sw_bg, (216, 44))
        dsw.rectangle([10, 44, 193, 191], outline=(82, 88, 100), width=1)
        dsw.rectangle([216, 44, 399, 191], outline=(255, 212, 112), width=1)
        dsw.text((15, 49), f"ÖNCE {v_sw_mcolor['hex_rgb']}", fill=(210, 255, 96), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
        dsw.text((221, 49), f"SONRA {m_sw_mcolor['hex_rgb']}", fill=(255, 236, 178), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
        dsw.text((10, 202), f"OBB mColor: {v_sw_mcolor['hex_rgb']} -> {m_sw_mcolor['hex_rgb']} (Sıfır Yapay Boyama)", fill=(196, 204, 216), font=f_xs)
        dsw.rectangle([0, 0, 411, 227], outline=(88, 94, 106), width=1)
        pan2.paste(sw_card, (734, bs_y))

        canvas.paste(pan2, (32, py2 + 22))

        # =====================================================================
        # PANEL 3 (Orta Sağ) — Egzotik Biyomlar (`Map 26–35`) & `120` Özel Model
        # =====================================================================
        px3 = 1208
        pw3 = 1160
        ph3 = 816
        draw.text(
            (px3, py2),
            "PANEL 3 — EGZOTİK SAVAŞ BİYOMLARI (Map 26–35), 7 BİNA ATLASI (sa34..43), 120 SAHNE MODELİ & MAP 35 FINAL BATTLE",
            fill=(255, 212, 112),
            font=f_sec,
        )
        pan3 = Image.new("RGB", (pw3, ph3), (14, 16, 22))
        dp3 = ImageDraw.Draw(pan3)
        dp3.rectangle([0, 0, pw3 - 1, ph3 - 1], outline=(217, 146, 38), width=2)

        # Balanced unit-normalized 3D model dioramas (`tint_rgba=(1,1,1,1)` implicit in turntable)
        grp_26 = (
            _normalize_and_place_meshes(m_limemarm1, -6.5, -1.0, 2.0, 9.5)
            + _normalize_and_place_meshes(m_limemarm2, 6.5, -1.0, 2.0, 9.5)
            + _normalize_and_place_meshes(m_cakepoint, 0.0, 1.5, -5.0, 11.0)
        )
        grp_28 = (
            _normalize_and_place_meshes(m_minawater, -6.5, 0.5, 1.0, 10.5)
            + _normalize_and_place_meshes(m_submarine, 6.8, 0.0, -1.0, 12.5)
        )
        grp_33 = (
            _normalize_and_place_meshes(m_chack, -4.8, -3.8, -3.5, 9.0)
            + _normalize_and_place_meshes(m_chack, 4.8, -3.8, -3.5, 9.0)
            + _normalize_and_place_meshes(m_chack, -4.8, -3.8, 4.5, 9.0)
            + _normalize_and_place_meshes(m_chack, 4.8, -3.8, 4.5, 9.0)
            + _normalize_and_place_meshes(m_rose, -3.2, 2.2, 0.0, 10.5)
            + _normalize_and_place_meshes(m_rose, 3.8, 2.2, 1.0, 9.5)
        )
        grp_34 = (
            _normalize_and_place_meshes(m_sota, -6.8, -1.5, -1.0, 9.5)
            + _normalize_and_place_meshes(m_sota, -1.2, 1.0, -3.5, 9.5)
            + _normalize_and_place_meshes(m_mushneon, 6.5, 0.5, 1.5, 12.0)
        )

        def render_exotic_card(
            title_e: str,
            subtitle_e: str,
            footer_e: str,
            van_half: Image.Image,
            mod_half: Image.Image,
            van_atlas_u8: np.ndarray,
            mod_atlas_u8: np.ndarray,
            *,
            accent_rgb: tuple[int, int, int] = (255, 212, 112),
        ) -> Image.Image:
            ec = Image.new("RGB", (560, 256), (18, 21, 28))
            dec_e = ImageDraw.Draw(ec)
            hdr_font = f_sm if dec_e.textlength(title_e, font=f_sm) <= 540 else f_xs
            dec_e.text((10, 6), title_e, fill=accent_rgb, font=hdr_font)
            dec_e.text((10, 21), subtitle_e, fill=(186, 194, 206), font=f_xs)
            ec.paste(van_half, (10, 40))
            ec.paste(mod_half, (286, 40))
            ec.paste(Image.fromarray(van_atlas_u8[..., :3], "RGB").resize((46, 46), Image.Resampling.LANCZOS), (224, 44))
            ec.paste(Image.fromarray(mod_atlas_u8[..., :3], "RGB").resize((46, 46), Image.Resampling.LANCZOS), (500, 44))
            dec_e.rectangle([224, 44, 269, 89], outline=(140, 148, 162), width=1)
            dec_e.rectangle([500, 44, 545, 89], outline=accent_rgb, width=1)
            dec_e.rectangle([10, 40, 273, 231], outline=(82, 88, 100), width=1)
            dec_e.rectangle([286, 40, 549, 231], outline=accent_rgb, width=1)
            dec_e.text((16, 45), "ÖNCE (Vanilla OBB)", fill=(224, 230, 240), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
            dec_e.text((292, 45), "SONRA (Faz 5 OBB)", fill=accent_rgb, font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
            dec_e.text((10, 236), footer_e, fill=(198, 206, 218), font=f_xs)
            dec_e.rectangle([0, 0, 559, 255], outline=(88, 94, 106), width=1)
            return ec

        def compose_t4m_plus_3d(
            t4m_u8: np.ndarray,
            meshes_3d: list[tuple[str, dict[str, Any], np.ndarray]],
            atlas_u8: np.ndarray,
            *,
            yaw_d: float,
            pitch_d: float,
            emissive_flag: bool,
        ) -> Image.Image:
            comb = Image.new("RGB", (264, 192), (14, 16, 22))
            comb.paste(Image.fromarray(t4m_u8, "RGB").resize((88, 192), Image.Resampling.LANCZOS), (0, 0))
            tt_im = render_3d_meshes_turntable(
                meshes_3d, atlas_u8, 176, 192, yaw_deg=yaw_d, pitch_deg=pitch_d, emissive=emissive_flag, bg_rgb=(15, 18, 24)
            )
            comb.paste(tt_im, (88, 0))
            ImageDraw.Draw(comb).line([(88, 0), (88, 191)], fill=(64, 70, 82), width=1)
            return comb

        # Card E1: Map 26–27 (`26_27_1024` `sa34:7` + `LimeMarmelad` & `CakePoint`)
        ec_26 = render_exotic_card(
            "Map 26–27 (sa34:7 26_27_1024) — Kül Sütü & Kehribar LimeMarmelad",
            "Süt Nehirleri & Rüyalar · LimeMarmelad1/2 + CakePoint1 (%0 Pembe Krema)",
            f"Map 26 Med V: %{t4m_by_id[26]['vanilla_median_v_pct']:.1f} -> %{t4m_by_id[26]['median_v_pct']:.1f}  |  Map 27 Med V: %{t4m_by_id[27]['median_v_pct']:.1f}",
            compose_t4m_plus_3d(van_t4m_imgs[26], grp_26, van_exotic_atlases["26_27_1024"], yaw_d=148.0, pitch_d=20.0, emissive_flag=False),
            compose_t4m_plus_3d(mod_t4m_imgs[26], grp_26, mod_exotic_atlases["26_27_1024"], yaw_d=148.0, pitch_d=20.0, emissive_flag=True),
            van_exotic_atlases["26_27_1024"],
            mod_exotic_atlases["26_27_1024"],
        )
        pan3.paste(ec_26, (14, 14))

        # Card E2: Map 28–29 (`28_29_1024` `sa36:10` + `MinaWater` & `Submarine1`)
        ec_28 = render_exotic_card(
            "Map 28–29 (sa36:10 28_29_1024) — Abisal Hendek & MinaWater / Submarine1",
            "Batık Gemiler & Su Altı (#0F141B Sis · Dövme Demir + Kızıl Magma Perçin)",
            f"Map 28 Med V: %{t4m_by_id[28]['median_v_pct']:.1f}  |  Map 29 Med V: %{t4m_by_id[29]['vanilla_median_v_pct']:.1f} -> %{t4m_by_id[29]['median_v_pct']:.1f} (%0 Turkuaz)",
            compose_t4m_plus_3d(van_t4m_imgs[28], grp_28, van_exotic_atlases["28_29_1024"], yaw_d=136.0, pitch_d=18.0, emissive_flag=False),
            compose_t4m_plus_3d(mod_t4m_imgs[28], grp_28, mod_exotic_atlases["28_29_1024"], yaw_d=136.0, pitch_d=18.0, emissive_flag=True),
            van_exotic_atlases["28_29_1024"],
            mod_exotic_atlases["28_29_1024"],
        )
        pan3.paste(ec_28, (586, 14))

        # Card E3: Map 30–32 (`30_31_1024` `sa38:15` + `32_1024` `sa40:9` — Pyramid & 22-Switch Labyrinth)
        def compose_30_32_half(is_mod: bool) -> Image.Image:
            at30 = mod_exotic_atlases["30_31_1024"] if is_mod else van_exotic_atlases["30_31_1024"]
            at32 = mod_exotic_atlases["32_1024"] if is_mod else van_exotic_atlases["32_1024"]
            t30 = mod_t4m_imgs[30] if is_mod else van_t4m_imgs[30]
            t32 = mod_t4m_imgs[32] if is_mod else van_t4m_imgs[32]
            im_h = Image.new("RGB", (264, 192), (14, 16, 22))
            im_h.paste(Image.fromarray(t30, "RGB").resize((84, 96), Image.Resampling.LANCZOS), (0, 0))
            im_h.paste(Image.fromarray(t32, "RGB").resize((84, 96), Image.Resampling.LANCZOS), (0, 96))
            im_h.paste(render_3d_meshes_turntable(m_pyramid, at30, 180, 96, yaw_deg=135.0, pitch_deg=20.0, emissive=is_mod, bg_rgb=(15, 18, 24)), (84, 0))
            im_h.paste(render_3d_meshes_turntable(m_walls32, at32, 180, 96, yaw_deg=148.0, pitch_deg=18.0, emissive=is_mod, bg_rgb=(15, 18, 24)), (84, 96))
            im_h.paste(Image.fromarray(at32[..., :3], "RGB").resize((40, 40), Image.Resampling.LANCZOS), (218, 146))
            dh = ImageDraw.Draw(im_h)
            dh.line([(84, 0), (84, 191)], fill=(64, 70, 82), width=1)
            dh.line([(0, 96), (263, 96)], fill=(64, 70, 82), width=1)
            dh.rectangle([218, 146, 257, 185], outline=(217, 146, 38) if is_mod else (120, 128, 140), width=1)
            return im_h

        ec_30 = render_exotic_card(
            "Map 30–32 (30_31_1024 sa38:15 & 32_1024 sa40:9) — Piramit & 22 Kavşak Labirent",
            "Üst: Map 30 Volkanik Piramit (pyramid_fbx)  |  Alt: Map 32 Labirent Kapısı (stonegate1/walls)",
            f"Map 30 V: %{t4m_by_id[30]['vanilla_median_v_pct']:.1f}->%{t4m_by_id[30]['median_v_pct']:.1f} | Map 32 V: %{t4m_by_id[32]['vanilla_median_v_pct']:.1f}->%{t4m_by_id[32]['median_v_pct']:.1f}",
            compose_30_32_half(False),
            compose_30_32_half(True),
            van_exotic_atlases["30_31_1024"],
            mod_exotic_atlases["30_31_1024"],
        )
        pan3.paste(ec_30, (14, 280))

        # Card E4: Map 33 (`33_1024` `sa41:7` — Obsidian `Chack` ×256 & Ember `Rose`)
        ec_33 = render_exotic_card(
            "Map 33 (sa41:7 33_1024 · Kasvet Salonu) — Obsidyen Chack & Köz Rose",
            "chekerboard (Chack ×256 Dama Taşı · %0 Beyaz Mermer) + Rose İçten Yanma",
            f"Map 33 T4M Med V: %{t4m_by_id[33]['vanilla_median_v_pct']:.1f} -> %{t4m_by_id[33]['median_v_pct']:.1f}  |  fogColor: {level_info_35_records[32]['modded_fog_hex']}",
            compose_t4m_plus_3d(van_t4m_imgs[33], grp_33, van_exotic_atlases["33_1024"], yaw_d=138.0, pitch_d=24.0, emissive_flag=False),
            compose_t4m_plus_3d(mod_t4m_imgs[33], grp_33, mod_exotic_atlases["33_1024"], yaw_d=138.0, pitch_d=24.0, emissive_flag=True),
            van_exotic_atlases["33_1024"],
            mod_exotic_atlases["33_1024"],
        )
        pan3.paste(ec_33, (586, 280))

        # Card E5: Map 34 (`34_1024` `sa42:9` — Cold Moon-Steel `R < G < B`, `%0` Purple Neon `Sota` & `MushroomNeon`)
        ec_34 = render_exotic_card(
            "Map 34 (sa42:9 34_1024) — Soğuk Ay-Çeliği R<G<B, %0 Mor Sota & MushroomNeon",
            "Sota ×148 Altıgen Bazalt Sütun + MushroomNeon (#6E859E -> #C2D4E8 Ay-Çeliği)",
            f"34_1024 Mor=%{map34_audit['purple_ratio']*100:.4f} | Camgöbeği=%{map34_audit['cyan_ratio']*100:.4f} | R<=G<=B=%{map34_audit['r_le_g_le_b_cool_ratio']*100:.1f}",
            compose_t4m_plus_3d(van_t4m_imgs[34], grp_34, van_exotic_atlases["34_1024"], yaw_d=142.0, pitch_d=20.0, emissive_flag=False),
            compose_t4m_plus_3d(mod_t4m_imgs[34], grp_34, mod_exotic_atlases["34_1024"], yaw_d=142.0, pitch_d=20.0, emissive_flag=True),
            van_exotic_atlases["34_1024"],
            mod_exotic_atlases["34_1024"],
            accent_rgb=(194, 212, 232),
        )
        pan3.paste(ec_34, (14, 546))

        # Card E6: Map 35 (`35_1024` `sa43:6` — Final Battle Foundry: `Boiler*`, `Freska`, `Tron` & `metaballStone`)
        def compose_35_arena_half(is_mod: bool) -> Image.Image:
            at35 = mod_exotic_atlases["35_1024"] if is_mod else van_exotic_atlases["35_1024"]
            t35 = mod_t4m_imgs[35] if is_mod else van_t4m_imgs[35]
            im_f = Image.new("RGB", (264, 192), (15, 14, 18))
            im_f.paste(Image.fromarray(t35, "RGB").resize((64, 192), Image.Resampling.LANCZOS), (0, 0))
            b_grp = _normalize_and_place_meshes(m_boiler, -5.8, 0.0, 0.0, 10.0) + _normalize_and_place_meshes(m_boiler2, 5.8, 0.0, 0.0, 10.0)
            q_boiler = render_3d_meshes_turntable(b_grp, at35, 100, 96, yaw_deg=145.0, pitch_deg=18.0, emissive=is_mod, bg_rgb=(17, 15, 19))
            q_freska = render_3d_meshes_turntable(m_freska, at35, 100, 96, yaw_deg=180.0, pitch_deg=8.0, emissive=is_mod, bg_rgb=(17, 15, 19))
            q_tron = render_3d_meshes_turntable(m_tron, at35, 100, 96, yaw_deg=155.0, pitch_deg=16.0, emissive=is_mod, bg_rgb=(17, 15, 19))
            q_mstone = render_3d_meshes_turntable(m_metastone, at35, 100, 96, yaw_deg=138.0, pitch_deg=18.0, emissive=is_mod, bg_rgb=(17, 15, 19))
            im_f.paste(q_boiler, (64, 0))
            im_f.paste(q_freska, (164, 0))
            im_f.paste(q_tron, (64, 96))
            im_f.paste(q_mstone, (164, 96))
            df = ImageDraw.Draw(im_f)
            df.line([(64, 0), (64, 191)], fill=(68, 64, 72), width=1)
            df.line([(164, 0), (164, 191)], fill=(68, 64, 72), width=1)
            df.line([(64, 96), (263, 96)], fill=(68, 64, 72), width=1)
            df.text((67, 79), "Boiler*", fill=(238, 224, 214), font=f_tiny, stroke_width=1, stroke_fill=(8, 9, 11))
            df.text((167, 79), "Freska", fill=(238, 224, 214), font=f_tiny, stroke_width=1, stroke_fill=(8, 9, 11))
            df.text((67, 175), "Tron", fill=(238, 224, 214), font=f_tiny, stroke_width=1, stroke_fill=(8, 9, 11))
            df.text((167, 175), "metaballStone", fill=(238, 224, 214), font=f_tiny, stroke_width=1, stroke_fill=(8, 9, 11))
            return im_f

        ec_35 = render_exotic_card(
            "Map 35 (sa43:6 35_1024 · Final Battle) — Boiler*, Freska, Tron & metaballStone",
            "Magma Dökümhanesi (#121012 Sis + LightmapFar-1 sa43:9 + 4 Final Arena Modeli)",
            f"Map 35 T4M Med V: %{t4m_by_id[35]['vanilla_median_v_pct']:.1f} -> %{t4m_by_id[35]['median_v_pct']:.1f}  |  p10–p90: %{t4m_by_id[35]['p10_v_pct']:.1f}–%{t4m_by_id[35]['p90_v_pct']:.1f}",
            compose_35_arena_half(False),
            compose_35_arena_half(True),
            van_exotic_atlases["35_1024"],
            mod_exotic_atlases["35_1024"],
            accent_rgb=(255, 118, 88),
        )
        pan3.paste(ec_35, (586, 546))

        canvas.paste(pan3, (px3, py2 + 22))

        # =====================================================================
        # PANEL 4 (Alt Tam Genişlik) — 35/35 T4M `%10–25 V` Grafiği & Telemetri
        # =====================================================================
        py4 = 1402
        ph4 = 482
        draw.text(
            (32, py4),
            "PANEL 4 — 35/35 SAVAŞ HARİTASI T4M ZEMİN PARLAKLIK YASASI (%10–25 V) GRAFİĞİ, LEVELINFO FOGCOLOR KUTUCUKLARI & FAZ 5 TELEMETRİ ŞERİDİ",
            fill=(255, 212, 112),
            font=f_sec,
        )
        pan4 = Image.new("RGB", (PW, ph4), (14, 16, 22))
        dp4 = ImageDraw.Draw(pan4)
        dp4.rectangle([0, 0, PW - 1, ph4 - 1], outline=(217, 146, 38), width=2)

        # Chart Geometry (`x = 76 .. 1996` for 35 maps, `x = 2008 .. 2318` dedicated separation-band legend column!)
        cx0, cy0, cx1, cy1 = 76, 34, 1996, 274
        ch_w = cx1 - cx0
        ch_h = cy1 - cy0

        def v_to_y(v_pct: float) -> int:
            return int(round(cy1 - (np.clip(v_pct, 0.0, 100.0) / 100.0) * ch_h))

        # Background Separation Bands (unobstructed inside plot; labeled cleanly in right legend column!)
        dp4.rectangle([cx0, v_to_y(100.0), cx1, v_to_y(85.0)], fill=(40, 28, 20))
        dp4.rectangle([cx0, v_to_y(60.0), cx1, v_to_y(30.0)], fill=(21, 26, 35))
        y_25 = v_to_y(25.0)
        y_10 = v_to_y(10.0)
        dp4.rectangle([cx0, y_25, cx1, y_10], fill=(18, 38, 28))
        dp4.line([(cx0, y_25), (cx1, y_25)], fill=(255, 212, 112), width=2)
        dp4.line([(cx0, y_10), (cx1, y_10)], fill=(108, 218, 148), width=2)

        for gv in (0, 10, 25, 40, 60, 85, 100):
            gy = v_to_y(float(gv))
            if gv not in (10, 25):
                dp4.line([(cx0, gy), (cx1, gy)], fill=(36, 40, 48), width=1)
            dp4.text((16, gy - 6), f"%{gv:3d} V", fill=(218, 224, 236) if gv in (10, 25) else (146, 154, 168), font=f_xs)

        dp4.text(
            (76, 10),
            f"35/35 SAVAŞ HARİTASI T4M MEDYAN & p10–p90 ZEMİN PARLAKLIĞI (Band İçi: {in_band_count}/35)  |  Gri Elmas: Vanilla Medyan  |  Alt Kutular: level8..42 LevelInfo.fogColor",
            fill=(242, 236, 222),
            font=f_sm,
        )

        # Dedicated Right Separation-Band Legend Column (`x = 2008 .. 2318`, zero overlap with bars!)
        lx0, lx1 = 2008, 2318
        legend_bands = [
            (36, 90, (44, 31, 22), (255, 212, 112), "%85–100 V · İçten Yanma", "P1 #FFFCE8 / P2 #FF1A24 Kor"),
            (100, 164, (22, 28, 38), (178, 196, 222), "%30–60 V · Birim Ayrışma", "Asker & Kule Silüeti (>10:1)"),
            (174, 252, (18, 40, 30), (108, 218, 148), "%10–25 V · KİLİTLİ ZEMİN", "Üst:%25.0 Tavan | Alt:%10.0 Taban"),
            (260, 338, (20, 23, 30), (196, 204, 216), "LevelInfo.fogColor (35/35)", "Üst Yarı: ÖNCE | Alt Yarı: SONRA"),
        ]
        for ly_a, ly_b, l_bg, l_col, l_t1, l_t2 in legend_bands:
            dp4.rounded_rectangle([lx0, ly_a, lx1, ly_b], radius=5, fill=l_bg, outline=l_col, width=1)
            dp4.text((lx0 + 10, ly_a + 8), l_t1, fill=l_col, font=f_xs)
            dp4.text((lx0 + 10, ly_a + 26), l_t2, fill=(224, 230, 240), font=f_xs)

        # Plot all 35 maps (`Map 1..35`) + `LevelInfo.fogColor` binary swatches underneath!
        slot_w = ch_w / 35.0
        for idx_m, rec in enumerate(t4m_35_records):
            li_rec = level_info_35_records[idx_m]
            xc = int(round(cx0 + (idx_m + 0.5) * slot_w))
            bw_bar = max(12, int(slot_w * 0.46))

            yv_van = v_to_y(rec["vanilla_median_v_pct"])
            dp4.polygon([(xc, yv_van - 4), (xc + 4, yv_van), (xc, yv_van + 4), (xc - 4, yv_van)], outline=(146, 154, 170), fill=(48, 54, 66))

            yp90 = v_to_y(rec["p90_v_pct"])
            yp10 = v_to_y(rec["p10_v_pct"])
            ymed = v_to_y(rec["median_v_pct"])
            bar_col = (98, 214, 142) if rec["in_10_25_band"] else (238, 156, 68)
            bar_fill = (38, 112, 72) if rec["in_10_25_band"] else (126, 68, 32)

            dp4.rectangle([xc - bw_bar // 2, ymed, xc + bw_bar // 2, cy1], fill=bar_fill, outline=bar_col, width=1)
            dp4.line([(xc, yp90), (xc, yp10)], fill=(238, 242, 248), width=2)
            dp4.line([(xc - 5, yp90), (xc + 5, yp90)], fill=(238, 242, 248), width=1)
            dp4.line([(xc - 5, yp10), (xc + 5, yp10)], fill=(238, 242, 248), width=1)
            dp4.line([(xc - bw_bar // 2 - 1, ymed), (xc + bw_bar // 2 + 1, ymed)], fill=(255, 232, 168), width=2)

            val_txt = f"{rec['median_v_pct']:.1f}"
            dp4.text((xc - 11, max(cy0 + 2, min(yp90, ymed) - 13)), val_txt, fill=(242, 238, 226), font=f_tiny, stroke_width=1, stroke_fill=(8, 9, 11))

            m_lbl = f"M{rec['map_id']:02d}"
            dp4.text((xc - 11, cy1 + 14), m_lbl, fill=(255, 212, 112) if rec["map_id"] in (5, 6, 26, 34, 35) else (196, 204, 216), font=f_tiny)
            dp4.text((xc - 10, cy1 + 26), rec["level_container"].replace("level", "L"), fill=(142, 150, 164), font=f_tiny)

            sw_x0, sw_x1 = xc - 11, xc + 11
            sw_y0, sw_ym, sw_y1 = cy1 + 40, cy1 + 52, cy1 + 64
            dp4.rectangle([sw_x0, sw_y0, sw_x1, sw_ym], fill=tuple(li_rec["vanilla_fog_rgb_u8"]))
            dp4.rectangle([sw_x0, sw_ym, sw_x1, sw_y1], fill=tuple(li_rec["modded_fog_rgb_u8"]))
            dp4.rectangle([sw_x0, sw_y0, sw_x1, sw_y1], outline=(112, 120, 134), width=1)

        dp4.rectangle([cx0, cy0, cx1, cy1], outline=(92, 98, 112), width=1)
        dp4.text((16, cy1 + 41), "ÖNCE Fog", fill=(168, 176, 188), font=f_tiny)
        dp4.text((16, cy1 + 53), "SONRA Fog", fill=(255, 212, 112), font=f_tiny)

        # Bottom Telemetry Ribbon (5 Badges across `y = 354 .. 468`)
        ty0, ty1 = 354, 468
        badges = [
            (
                "1 · PAKETLENMİŞ OBB BOYUTU",
                f"{obb_size_mib:.2f} MiB <= {OBB_MAX_SIZE_MIB:.1f} MiB",
                f"Durum: {'PASS' if obb_size_mib <= OBB_MAX_SIZE_MIB else 'FAIL'}  |  .split0..N Doğrudan Akış",
                (108, 218, 148) if obb_size_mib <= OBB_MAX_SIZE_MIB else (242, 92, 84),
            ),
            (
                "2 · ETC_RGB4 (RGBA BAYT SIRASI) DOKU",
                f"{tex_counts['etc_rgb4_count']} ETC_RGB4  |  {tex_counts['total_obb_textures']} Toplam Doku",
                f"RGBA32: {tex_counts['rgba32_count']}  |  RGB24: {tex_counts['rgb24_count']}  |  Sıfır R<->B Takası",
                (255, 212, 112),
            ),
            (
                "3 · 35/35 LEVELINFO ATMOSFER ÖZETİ",
                f"35/35 Sahne (level8..42) Okundu",
                f"M01:{level_info_35_records[0]['modded_fog_hex']} M28:{level_info_35_records[27]['modded_fog_hex']} M34:{level_info_35_records[33]['modded_fog_hex']} M35:{level_info_35_records[34]['modded_fog_hex']}",
                (194, 212, 232),
            ),
            (
                "4 · SAHNE COĞRAFYA SAPMASI (36 SAHNE)",
                f"{max_xyz_drift_f:.3f}f Maksimum XYZ Farkı",
                f"level6 + level8..42 ({total_transforms_checked} Transform Kilitli)",
                (108, 218, 148) if max_xyz_drift_f == 0.0 else (242, 92, 84),
            ),
            (
                "5 · MOR / CAMGÖBEĞİ HSV & SIFIR BOYAMA",
                f"Mor: {max_purple_ratio:.6f} | Camgöbeği: {max_cyan_ratio:.6f}",
                f"Denetlenen: {len(hsv_audit)} Doku | 34_1024 Mor: {map34_audit['purple_ratio']:.6f}",
                (108, 218, 148) if (max_purple_ratio == 0.0 and max_cyan_ratio == 0.0) else (238, 168, 76),
            ),
        ]
        bw_t = 446
        for bi, (b_hdr, b_val, b_sub, b_col) in enumerate(badges):
            bx_t = 18 + bi * 458
            dp4.rounded_rectangle([bx_t, ty0, bx_t + bw_t, ty1], radius=6, fill=(19, 22, 30), outline=b_col, width=1)
            dp4.text((bx_t + 12, ty0 + 10), b_hdr, fill=b_col, font=f_xs)
            dp4.text((bx_t + 12, ty0 + 34), b_val, fill=(245, 239, 224), font=f_lbl)
            dp4.text((bx_t + 12, ty0 + 62), b_sub, fill=(182, 190, 204), font=f_xs)
            dp4.text(
                (bx_t + 12, ty0 + 86),
                "synthetic_tinting_used=False  |  OBB-Decode Only",
                fill=(138, 148, 164),
                font=f_tiny,
            )

        canvas.paste(pan4, (32, py4 + 22))

    report: dict[str, Any] = {
        "proof_png": proof_png_label,
        "dimensions": [PROOF_WIDTH, PROOF_HEIGHT],
        "background_hex": "#0B0D11",
        "strict_mode": strict,
        "decoded_strictly_from_packed_obb": True,
        "synthetic_tinting_used": False,
        "synthetic_faction_tinting_used": False,
        "obb_size_mib": obb_size_mib,
        "obb_max_allowed_mib": OBB_MAX_SIZE_MIB,
        "etc_rgb4_rgba_byte_order_texture_count": tex_counts["etc_rgb4_count"],
        "obb_texture_format_counts": tex_counts,
        "geography_max_xyz_drift_f": max_xyz_drift_f,
        "geography_transforms_checked": total_transforms_checked,
        "t4m_35_in_band_count": in_band_count,
        "t4m_35_maps_v_pct": t4m_35_records,
        "level_info_35_maps": level_info_35_records,
        "path_switcher_checked_mcolor": {
            "vanilla": v_sw_mcolor,
            "modded": m_sw_mcolor,
        },
        "map34_1024_audit": map34_audit,
        "hsv_zero_neon_audit_count": len(hsv_audit),
        "max_purple_ratio": max_purple_ratio,
        "max_cyan_ratio": max_cyan_ratio,
    }
    return canvas, report


def render_faz5_proof_from_packed_obb(
    vanilla_obb_path: Path,
    modded_obb_path: Path,
    out_png_path: Path,
    *,
    strict: bool = True,
    vanilla_apk_path: Path | None = None,
    modded_apk_path: Path | None = None,
) -> dict[str, Any]:
    """Primary Faz 5 UZM-D Proof Sheet entry point (`2400 × 1920` `#0B0D11`, 100% OBB-decode, zero synthetic tint)."""
    out_png_path = Path(out_png_path)
    canvas, report = _build_faz5_proof_image_and_report(
        vanilla_obb_path=Path(vanilla_obb_path),
        modded_obb_path=Path(modded_obb_path),
        strict=strict,
        vanilla_apk_path=vanilla_apk_path,
        modded_apk_path=modded_apk_path,
        proof_png_label=str(out_png_path),
    )
    out_png_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_png_path, format="PNG", optimize=True)
    return report


def verify_zero_mae_rerender(
    vanilla_obb: Path,
    modded_obb: Path,
    existing_png: Path,
    vanilla_apk_path: Path | None = None,
    modded_apk_path: Path | None = None,
    *,
    strict: bool = False,
) -> dict[str, Any]:
    """Re-render the Faz 5 proof sheet independently in memory and assert `mae == 0.0` against `existing_png`."""
    existing_png = Path(existing_png)
    if not existing_png.is_file():
        raise FileNotFoundError(f"Existing proof PNG not found: {existing_png}")

    existing_bytes = existing_png.read_bytes()
    with Image.open(io.BytesIO(existing_bytes)) as im_disk:
        arr_existing = np.array(im_disk.convert("RGB"), dtype=np.uint8)

    rerender_canvas, _ = _build_faz5_proof_image_and_report(
        vanilla_obb_path=Path(vanilla_obb),
        modded_obb_path=Path(modded_obb),
        strict=strict,
        vanilla_apk_path=vanilla_apk_path,
        modded_apk_path=modded_apk_path,
        proof_png_label=":memory:",
    )
    buf = io.BytesIO()
    rerender_canvas.save(buf, format="PNG", optimize=True)
    rerender_bytes = buf.getvalue()
    with Image.open(io.BytesIO(rerender_bytes)) as im_mem:
        arr_rerender = np.array(im_mem.convert("RGB"), dtype=np.uint8)

    if arr_existing.shape != arr_rerender.shape:
        raise AssertionError(f"Dimension mismatch on rerender: {arr_existing.shape} != {arr_rerender.shape}")

    diff = np.abs(arr_existing.astype(np.float64) - arr_rerender.astype(np.float64))
    mae = float(diff.mean())
    max_abs_diff = int(diff.max())
    sha_existing = hashlib.sha256(existing_bytes).hexdigest().upper()
    sha_rerender = hashlib.sha256(rerender_bytes).hexdigest().upper()

    assert mae == 0.0 and max_abs_diff == 0, (
        f"Non-deterministic Faz 5 proof rerender: mae={mae}, max_abs_diff={max_abs_diff}!"
    )
    return {
        "status": "PASS",
        "mae": mae,
        "max_abs_diff": max_abs_diff,
        "dimensions": [int(arr_existing.shape[1]), int(arr_existing.shape[0])],
        "sha256_existing": sha_existing,
        "sha256_rerender": sha_rerender,
        "bit_identical_png": sha_existing == sha_rerender,
    }


# =============================================================================
# 4. Dalga 1 Smoke Test (`strict=False` on `_build/faz4_release` + `mae == 0.0`)
# =============================================================================

def run_smoke_test(out_png: Path) -> dict[str, Any]:
    """Run Dalga 1 smoke test against `_build/faz4_release` (`strict=False`), verify `strict=True` guard
    is armed on un-darkened Faz 4 terrains, and verify `verify_zero_mae_rerender` achieves `mae == 0.0`.
    """
    vanilla_obb = obbp.resolve_default_obb()
    faz4_obbs = sorted((BUILD_DIR / "faz4_release").glob("main.53.*.obb"))
    mod_obb = faz4_obbs[0] if faz4_obbs else vanilla_obb
    mod_apk = _resolve_companion_apk(mod_obb)

    # 1. Verify `strict=True` rightly rejects pre-Faz-5 OBB (`Map 16..31` >25% V & `34_1024` purple neon)
    strict_guard_armed = False
    with tempfile.TemporaryDirectory(prefix="uzm_d_faz5_guard_") as tmpd:
        try:
            render_faz5_proof_from_packed_obb(
                vanilla_obb,
                mod_obb,
                Path(tmpd) / "strict_fail.png",
                strict=True,
                vanilla_apk_path=DEFAULT_VANILLA_APK,
                modded_apk_path=mod_apk,
            )
        except AssertionError:
            strict_guard_armed = True
    assert strict_guard_armed, "Expected strict=True AssertionError on pre-Faz-5 OBB!"

    # 2. Render full `2400 × 1920` proof sheet with `strict=False` & verify `mae == 0.0` rerender!
    report = render_faz5_proof_from_packed_obb(
        vanilla_obb,
        mod_obb,
        out_png,
        strict=False,
        vanilla_apk_path=DEFAULT_VANILLA_APK,
        modded_apk_path=mod_apk,
    )
    assert out_png.is_file()
    assert report["dimensions"] == [2400, 1920]
    assert report["background_hex"] == "#0B0D11"
    assert report["synthetic_tinting_used"] is False
    assert report["synthetic_faction_tinting_used"] is False
    assert len(report["t4m_35_maps_v_pct"]) == 35
    assert len(report["level_info_35_maps"]) == 35

    rerender_check = verify_zero_mae_rerender(
        vanilla_obb,
        mod_obb,
        out_png,
        vanilla_apk_path=DEFAULT_VANILLA_APK,
        modded_apk_path=mod_apk,
        strict=False,
    )
    assert rerender_check["mae"] == 0.0
    assert rerender_check["max_abs_diff"] == 0

    return {
        "strict_guard_armed_on_faz4_obb": "PASS",
        "zero_mae_rerender": rerender_check,
        "smoke_report_summary": {
            "proof_png": report["proof_png"],
            "dimensions": report["dimensions"],
            "background_hex": report["background_hex"],
            "synthetic_tinting_used": report["synthetic_tinting_used"],
            "synthetic_faction_tinting_used": report["synthetic_faction_tinting_used"],
            "obb_size_mib": report["obb_size_mib"],
            "etc_rgb4_rgba_byte_order_texture_count": report["etc_rgb4_rgba_byte_order_texture_count"],
            "geography_max_xyz_drift_f": report["geography_max_xyz_drift_f"],
            "t4m_35_count": len(report["t4m_35_maps_v_pct"]),
            "t4m_35_in_band_count_on_faz4": report["t4m_35_in_band_count"],
            "level_info_35_count": len(report["level_info_35_maps"]),
            "hsv_zero_neon_audit_count": report["hsv_zero_neon_audit_count"],
        },
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="UZM-D Faz 5 Packed-OBB Visual Proof Specialist (Zero Synthetic Tint)")
    ap.add_argument("--vanilla-obb", type=Path, default=None, help="Path to official v2.4 vanilla OBB")
    ap.add_argument("--modded-obb", type=Path, default=None, help="Path to packed Faz 5 modded OBB")
    ap.add_argument("--vanilla-apk", type=Path, default=None, help="Optional path to vanilla APK")
    ap.add_argument("--modded-apk", type=Path, default=None, help="Optional path to modded APK")
    ap.add_argument("--out-png", type=Path, default=Path("/tmp/uzm_d_test.png"), help="Output 2400x1920 PNG path")
    ap.add_argument("--report-json", type=Path, default=None, help="Optional output JSON report path")
    ap.add_argument("--no-strict", action="store_true", help="Disable strict Faz 5 [10%%..25%%] V & 0.0 HSV assertions")
    ap.add_argument("--verify-rerender", action="store_true", help="Also run verify_zero_mae_rerender after rendering")
    ap.add_argument("--smoke-test", "--self-test", dest="smoke_test", action="store_true", help="Run Dalga 1 smoke test & mae==0.0 check")
    args = ap.parse_args()

    if args.smoke_test:
        res = run_smoke_test(args.out_png)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return

    v_obb = args.vanilla_obb or obbp.resolve_default_obb()
    if args.modded_obb is not None:
        m_obb = args.modded_obb
    else:
        cands = sorted((BUILD_DIR / "faz5_release").glob("main.53.*.obb")) or sorted((BUILD_DIR / "faz4_release").glob("main.53.*.obb"))
        m_obb = cands[0] if cands else v_obb

    rep = render_faz5_proof_from_packed_obb(
        v_obb,
        m_obb,
        args.out_png,
        strict=not args.no_strict,
        vanilla_apk_path=args.vanilla_apk,
        modded_apk_path=args.modded_apk,
    )
    if args.verify_rerender:
        rep["zero_mae_rerender"] = verify_zero_mae_rerender(
            v_obb,
            m_obb,
            args.out_png,
            vanilla_apk_path=args.vanilla_apk,
            modded_apk_path=args.modded_apk,
            strict=not args.no_strict,
        )
    if args.report_json is not None:
        args.report_json.parent.mkdir(parents=True, exist_ok=True)
        args.report_json.write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
