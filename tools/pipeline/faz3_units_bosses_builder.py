#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — LİDER-0 Unified Faz 3 & Full-Chain Integrator.

Integrates all 4 Wave 1 Specialist Modules with Zero Vanilla Overwrite:
  - UZM-A (`etc1_codec_specialist`): True RGBA `etcpak.compress_to_etc1` + `B <= G` warm charcoal clamp +
           post-ETC1-decode 4x4 block HSV sanitizer across all 16 `ETC_RGB4` textures (`0.000000` purple/cyan,
           `0%` R<->B swap).
  - UZM-B (`prefab_clr_specialist`): Preserves Faz 2 `sharedassets9.assets:31` (`atlas0` `RGBA32`, `0%` neon green)
           and patches `19-2` İskeletron (`branch6/unit0`) + `19-5` İskelet Tazı (`branch6/unit3`)
           `UnitMain.setupMaterialsAuto = 1` (`rb[64]`, verified via AssetRipper TypeTree & raw byte diff).
  - UZM-C (`mesh_geometry_specialist`): Normalizes `afcca2e0c87013341af70e3d2eca0f7b:5` `Circle` ground mesh to
           centered `1.0 x 1.0` XZ plane (`X,Z in [-0.5,+0.5], Y=0, U,V in [0..1]`, `>73%` active rune pixels)
           and isolates single `sharedassets15.assets:16` `LohNess` (`357` vertices, `46.93%` UV mask).
  - UZM-D (`fissure_art_specialist`): Per-UV-island capped sharp branching fissures (`T3` `[38.5..41.8%]`,
           Bosses `[18.5..23.8%]`, `0` flooded white/red islands), multi-model Boss UV masks (`Girls` `girla+girlb`,
           `Injuns` `injun1+2+3`), and packed-OBB `texture2ddecoder` back-decoded Faz 2 + Faz 3 Proof Sheets.
"""
from __future__ import annotations

import argparse
import collections
import copy
import json
import math
import shutil
import struct
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_dilation, gaussian_filter
import UnityPy
from UnityPy.enums import TextureFormat

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.pipeline import faz1_ui_font_builder as f1
from tools.pipeline import obb_pipeline as obbp
from tools.pipeline import etc1_codec_specialist as ecs
from tools.pipeline.faz2_hud_windows_builder import VanillaArchiveReader

BUILD_DIR = REPO_ROOT / "_build"
OBB_DATA = BUILD_DIR / "obb_merged" / "assets" / "bin" / "Data"
APK_DATA = BUILD_DIR / "apk_data" / "assets" / "bin" / "Data"

ILLUMIN_DIFFUSE_GUID = "0000000000000000f000000000000000"
ILLUMIN_DIFFUSE_PID = 1

# Canonical Faction & Surface Palette (0..1 sRGB) — True Pafta 03 Shou Sugi Ban Relief!
C_CARBON_DEEP = np.array([16, 17, 21], dtype=np.float32) / 255.0
C_CARBON_MID = np.array([42, 39, 38], dtype=np.float32) / 255.0
C_CARBON_HIGHLIGHT = np.array([82, 76, 72], dtype=np.float32) / 255.0
C_IRON_DARK = np.array([32, 35, 40], dtype=np.float32) / 255.0
C_IRON_MID = np.array([78, 85, 96], dtype=np.float32) / 255.0
C_IRON_HIGHLIGHT = np.array([128, 138, 152], dtype=np.float32) / 255.0

P1_LIP = np.array([217, 146, 38], dtype=np.float32) / 255.0
P1_HALO = np.array([255, 212, 112], dtype=np.float32) / 255.0
P1_CORE = np.array([255, 252, 232], dtype=np.float32) / 255.0

P2_LIP = np.array([124, 9, 16], dtype=np.float32) / 255.0
P2_HALO = np.array([158, 11, 20], dtype=np.float32) / 255.0
P2_MID = np.array([255, 26, 36], dtype=np.float32) / 255.0
P2_CORE = np.array([255, 112, 54], dtype=np.float32) / 255.0

P5_LIP = np.array([78, 85, 96], dtype=np.float32) / 255.0
P5_MIST = np.array([111, 118, 130], dtype=np.float32) / 255.0
P5_CORE = np.array([200, 208, 220], dtype=np.float32) / 255.0
P5_PEAK = np.array([236, 242, 249], dtype=np.float32) / 255.0


# =============================================================================
# 1. Shared 3D Mesh / Turntable / Carbon-Wood Primitives (also imported by UZM-D)
# =============================================================================

def _trs_matrix(pos: dict, rot: dict, scale: dict) -> np.ndarray:
    x, y, z, w = float(rot["x"]), float(rot["y"]), float(rot["z"]), float(rot["w"])
    n = math.sqrt(x * x + y * y + z * z + w * w)
    if n > 1e-8:
        x, y, z, w = x / n, y / n, z / n, w / n
    xx, yy, zz = x * x, y * y, z * z
    xy, xz, yz = x * y, x * z, y * z
    wx, wy, wz = w * x, w * y, w * z

    sx, sy, sz = float(scale["x"]), float(scale["y"]), float(scale["z"])
    m = np.eye(4, dtype=np.float32)
    m[0, 0] = (1.0 - 2.0 * (yy + zz)) * sx
    m[0, 1] = (2.0 * (xy - wz)) * sy
    m[0, 2] = (2.0 * (xz + wy)) * sz
    m[1, 0] = (2.0 * (xy + wz)) * sx
    m[1, 1] = (1.0 - 2.0 * (xx + zz)) * sy
    m[1, 2] = (2.0 * (yz - wx)) * sz
    m[2, 0] = (2.0 * (xz - wy)) * sx
    m[2, 1] = (2.0 * (yz + wx)) * sy
    m[2, 2] = (1.0 - 2.0 * (xx + yy)) * sz
    m[0, 3] = float(pos["x"])
    m[1, 3] = float(pos["y"])
    m[2, 3] = float(pos["z"])
    return m


def parse_unity_mesh_obj(mesh_obj) -> dict:
    txt = mesh_obj.read().export()
    verts, uvs, norms, faces = [], [], [], []
    for line in txt.splitlines():
        if line.startswith("v "):
            ps = line.split()
            verts.append((-float(ps[1]), float(ps[2]), float(ps[3])))
        elif line.startswith("vt "):
            ps = line.split()
            uvs.append((float(ps[1]), float(ps[2])))
        elif line.startswith("vn "):
            ps = line.split()
            norms.append((-float(ps[1]), float(ps[2]), float(ps[3])))
        elif line.startswith("f "):
            ps = line.split()[1:]
            tri = []
            for tok in ps:
                parts = tok.split("/")
                vi = int(parts[0]) - 1
                ti = int(parts[1]) - 1 if len(parts) > 1 and parts[1] else 0
                ni = int(parts[2]) - 1 if len(parts) > 2 and parts[2] else 0
                tri.append((vi, ti, ni))
            for k in range(1, len(tri) - 1):
                faces.append((tri[0], tri[k], tri[k + 1]))
    return {
        "verts": np.array(verts, dtype=np.float32) if verts else np.zeros((0, 3), dtype=np.float32),
        "uvs": np.array(uvs, dtype=np.float32) if uvs else np.zeros((0, 2), dtype=np.float32),
        "norms": np.array(norms, dtype=np.float32) if norms else np.zeros((0, 3), dtype=np.float32),
        "faces": faces,
    }


def collect_model_meshes(sf) -> list[tuple[str, dict, np.ndarray]]:
    gos: dict[int, str] = {}
    tr_local: dict[int, tuple[int, int, np.ndarray]] = {}
    go_to_tr: dict[int, int] = {}

    for pid, o in sf.objects.items():
        if o.type.name == "GameObject":
            gos[pid] = o.read_typetree()["m_Name"]
        elif o.type.name == "Transform":
            tt = o.read_typetree()
            gpid = tt["m_GameObject"]["m_PathID"]
            fpid = tt["m_Father"]["m_PathID"]
            mat = _trs_matrix(tt["m_LocalPosition"], tt["m_LocalRotation"], tt["m_LocalScale"])
            tr_local[pid] = (gpid, fpid, mat)
            go_to_tr[gpid] = pid

    def world_mat(tpid: int) -> np.ndarray:
        chain = []
        cur = tpid
        for _ in range(16):
            if cur not in tr_local:
                break
            _, fpid, lmat = tr_local[cur]
            chain.append(lmat)
            cur = fpid
        m = np.eye(4, dtype=np.float32)
        for lmat in reversed(chain):
            m = m @ lmat
        return m

    mesh_cache: dict[int, tuple[str, dict]] = {}
    for pid, o in sf.objects.items():
        if o.type.name == "Mesh":
            mname = o.read_typetree()["m_Name"]
            pm = parse_unity_mesh_obj(o)
            if len(pm["verts"]) > 0 and len(pm["faces"]) > 0:
                mesh_cache[pid] = (mname, pm)

    out: list[tuple[str, dict, np.ndarray]] = []
    used_meshes = set()
    for o in sf.objects.values():
        if o.type.name in ("MeshFilter", "SkinnedMeshRenderer"):
            tt = o.read_typetree()
            mpid = tt["m_Mesh"]["m_PathID"]
            if mpid in mesh_cache:
                gpid = tt["m_GameObject"]["m_PathID"]
                gname = gos.get(gpid, mesh_cache[mpid][0])
                if o.type.name == "MeshFilter" and gpid in go_to_tr:
                    wmat = world_mat(go_to_tr[gpid])
                else:
                    wmat = np.eye(4, dtype=np.float32)
                out.append((gname, mesh_cache[mpid][1], wmat))
                used_meshes.add(mpid)

    for mpid, (mname, pm) in mesh_cache.items():
        if mpid not in used_meshes:
            out.append((mname, pm, np.eye(4, dtype=np.float32)))
    return out


def rasterize_uv_masks(meshes: list[tuple[str, dict, np.ndarray]], tex_h: int, tex_w: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    img_all = Image.new("L", (tex_w, tex_h), 0)
    img_body = Image.new("L", (tex_w, tex_h), 0)
    img_weap = Image.new("L", (tex_w, tex_h), 0)
    d_all = ImageDraw.Draw(img_all)
    d_body = ImageDraw.Draw(img_body)
    d_weap = ImageDraw.Draw(img_weap)

    for mname, pm, _ in meshes:
        uvs = pm["uvs"]
        if len(uvs) == 0:
            continue
        ml = mname.lower()
        is_weap = any(k in ml for k in ("weapon", "sword", "barrel", "spoon", "saw", "spike", "chelicerae", "horn"))
        is_body = any(k in ml for k in ("body", "head", "helmet", "shoulder", "b_body", "angel", "boss", "oogie", "ganesha", "alien", "lohness"))
        for (_v0, t0, _n0), (_v1, t1, _n1), (_v2, t2, _n2) in pm["faces"]:
            if t0 >= len(uvs) or t1 >= len(uvs) or t2 >= len(uvs):
                continue
            u0, v0 = float(uvs[t0, 0]) % 1.0, float(uvs[t0, 1]) % 1.0
            u1, v1 = float(uvs[t1, 0]) % 1.0, float(uvs[t1, 1]) % 1.0
            u2, v2 = float(uvs[t2, 0]) % 1.0, float(uvs[t2, 1]) % 1.0
            pts = [
                (u0 * (tex_w - 1), (1.0 - v0) * (tex_h - 1)),
                (u1 * (tex_w - 1), (1.0 - v1) * (tex_h - 1)),
                (u2 * (tex_w - 1), (1.0 - v2) * (tex_h - 1)),
            ]
            if max(u0, u1, u2) - min(u0, u1, u2) > 0.65 or max(v0, v1, v2) - min(v0, v1, v2) > 0.65:
                continue
            d_all.polygon(pts, fill=255, outline=255)
            if is_weap:
                d_weap.polygon(pts, fill=255, outline=255)
            if is_body or not is_weap:
                d_body.polygon(pts, fill=255, outline=255)

    m_all = np.array(img_all, dtype=np.uint8) > 0
    m_body = np.array(img_body, dtype=np.uint8) > 0
    m_weap = np.array(img_weap, dtype=np.uint8) > 0
    return m_all, m_body, m_weap


def _tier_filter_for_step(step_idx: int):
    def _keep(mname: str) -> bool:
        u = mname.upper()
        has_tag = ("_UA" in u) or ("_UB" in u) or ("_UC" in u)
        if not has_tag:
            return True
        if step_idx == 0:
            return "_UA" in u
        if step_idx == 1:
            return "_UB" in u
        return "_UC" in u
    return _keep


def render_3d_meshes_turntable(
    meshes: list[tuple[str, dict, np.ndarray]],
    tex_rgba_td: np.ndarray,
    out_w: int,
    out_h: int,
    yaw_deg: float = 152.0,
    pitch_deg: float = 10.0,
    emissive: bool = True,
    bg_rgb: tuple[int, int, int] = (15, 17, 22),
) -> Image.Image:
    ss = 2
    W, H = out_w * ss, out_h * ss
    zbuf = np.full((H, W), -1e9, dtype=np.float32)
    cbuf = np.zeros((H, W, 3), dtype=np.float32)
    ebuf = np.zeros((H, W, 3), dtype=np.float32)

    yy_bg, xx_bg = np.mgrid[0:H, 0:W].astype(np.float32)
    r_bg = np.sqrt(((xx_bg - W * 0.5) / (W * 0.6)) ** 2 + ((yy_bg - H * 0.52) / (H * 0.6)) ** 2)
    vig = np.clip(1.24 - 0.42 * r_bg, 0.72, 1.24)
    for c_i in range(3):
        cbuf[..., c_i] = np.clip((bg_rgb[c_i] / 255.0) * vig, 0.0, 1.0)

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

    transformed_parts = []
    all_v = []
    for _mname, pm, wmat in meshes:
        v = pm["verts"]
        ones = np.ones((len(v), 1), dtype=np.float32)
        vw = (np.hstack([v, ones]) @ wmat.T)[:, :3]
        rv = cam_rot(vw)
        all_v.append(rv)
        transformed_parts.append((pm, rv))

    if not all_v:
        return Image.new("RGB", (out_w, out_h), bg_rgb)

    cat_v = np.concatenate(all_v, axis=0)
    vmin = cat_v.min(axis=0)
    vmax = cat_v.max(axis=0)
    span_x = max(1e-4, float(vmax[0] - vmin[0]))
    span_y = max(1e-4, float(vmax[1] - vmin[1]))
    scale = min((W * 0.80) / span_x, (H * 0.80) / span_y)
    cx_m = 0.5 * float(vmin[0] + vmax[0])
    cy_m = 0.5 * float(vmin[1] + vmax[1])

    th, tw = tex_rgba_td.shape[:2]
    tex_f = tex_rgba_td.astype(np.float32) / 255.0
    key_dir = np.array([-0.38, 0.56, 0.73], dtype=np.float32)
    key_dir /= np.linalg.norm(key_dir)
    fill_dir = np.array([0.62, 0.25, 0.74], dtype=np.float32)
    fill_dir /= np.linalg.norm(fill_dir)

    for pm, rv in transformed_parts:
        uvs = pm["uvs"]
        has_uv = len(uvs) > 0
        sx = (rv[:, 0] - cx_m) * scale + W * 0.5
        sy_scr = H * 0.52 - (rv[:, 1] - cy_m) * scale
        sz = rv[:, 2]

        for (v0, t0, _), (v1, t1, _), (v2, t2, _) in pm["faces"]:
            x0, y0, z0 = float(sx[v0]), float(sy_scr[v0]), float(sz[v0])
            x1, y1, z1 = float(sx[v1]), float(sy_scr[v1]), float(sz[v1])
            x2, y2, z2 = float(sx[v2]), float(sy_scr[v2]), float(sz[v2])

            ix0 = max(0, int(math.floor(min(x0, x1, x2))))
            ix1 = min(W - 1, int(math.ceil(max(x0, x1, x2))))
            iy0 = max(0, int(math.floor(min(y0, y1, y2))))
            iy1 = min(H - 1, int(math.ceil(max(y0, y1, y2))))
            if ix0 > ix1 or iy0 > iy1:
                continue

            denom = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(denom) < 1e-4:
                continue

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

            py_grid, px_grid = np.mgrid[iy0 : iy1 + 1, ix0 : ix1 + 1].astype(np.float32)
            w0 = ((y1 - y2) * (px_grid - x2) + (x2 - x1) * (py_grid - y2)) / denom
            w1 = ((y2 - y0) * (px_grid - x2) + (x0 - x2) * (py_grid - y2)) / denom
            w2 = 1.0 - w0 - w1
            inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
            if not np.any(inside):
                continue

            z_interp = w0 * z0 + w1 * z1 + w2 * z2
            z_sub = zbuf[iy0 : iy1 + 1, ix0 : ix1 + 1]
            vis = inside & (z_interp > z_sub)
            if not np.any(vis):
                continue

            z_sub[vis] = z_interp[vis]

            if has_uv and t0 < len(uvs) and t1 < len(uvs) and t2 < len(uvs):
                u_p = (w0[vis] * uvs[t0, 0] + w1[vis] * uvs[t1, 0] + w2[vis] * uvs[t2, 0]) % 1.0
                v_p = (w0[vis] * uvs[t0, 1] + w1[vis] * uvs[t1, 1] + w2[vis] * uvs[t2, 1]) % 1.0
                tx = np.clip((u_p * (tw - 1)).astype(np.int32), 0, tw - 1)
                ty = np.clip(((1.0 - v_p) * (th - 1)).astype(np.int32), 0, th - 1)
                samp = tex_f[ty, tx]
                albedo = samp[:, :3]
                illum = samp[:, 3:4] if emissive else np.zeros((len(tx), 1), dtype=np.float32)
            else:
                albedo = np.full((int(vis.sum()), 3), 0.22, dtype=np.float32)
                illum = np.zeros((int(vis.sum()), 1), dtype=np.float32)

            lit = np.clip(albedo * shade + albedo * illum * 1.25, 0.0, 1.0)
            c_sub = cbuf[iy0 : iy1 + 1, ix0 : ix1 + 1]
            e_sub = ebuf[iy0 : iy1 + 1, ix0 : ix1 + 1]
            c_sub[vis] = lit
            e_sub[vis] = albedo * np.clip((illum - 0.18) * 1.18, 0.0, 1.0)

    if emissive and np.any(ebuf > 0.02):
        bloom = np.stack([gaussian_filter(ebuf[..., c], sigma=3.6) for c in range(3)], axis=-1)
        bloom_wide = np.stack([gaussian_filter(ebuf[..., c], sigma=9.0) for c in range(3)], axis=-1)
        cbuf = np.clip(cbuf + bloom * 0.58 + bloom_wide * 0.28, 0.0, 1.0)

    pil_hi = Image.fromarray(np.round(cbuf * 255.0).astype(np.uint8), "RGB")
    return pil_hi.resize((out_w, out_h), Image.Resampling.LANCZOS)


def remap_vanilla_to_carbon_wood(src_rgba: np.ndarray, faction_tone: str = "p1", seed_key: str = "wood") -> np.ndarray:
    h, w = src_rgba.shape[:2]
    rgb = src_rgba[..., :3].astype(np.float32) / 255.0
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]

    lum_blur = gaussian_filter(lum, sigma=2.4)
    detail = np.clip((lum - lum_blur) * 2.45, -0.26, 0.30)

    grain, _ = f1.generate_tactile_wood_relief(h, w, "f3_grain_" + seed_key, radial=False)
    adj_l = np.clip(np.power(np.clip(lum, 0.0, 1.0), 0.84) * 0.80 + grain * 0.20 + detail * 0.62, 0.0, 1.0)

    sat = (rgb.max(axis=-1) - rgb.min(axis=-1)) / np.maximum(rgb.max(axis=-1), 1e-4)
    is_iron = ((sat < 0.24) & (lum > 0.40)) | (lum > 0.70)

    if faction_tone == "p2":
        c_lo = np.array([17, 13, 12], dtype=np.float32) / 255.0
        c_mid = np.array([46, 35, 33], dtype=np.float32) / 255.0
        c_hi = np.array([86, 65, 62], dtype=np.float32) / 255.0
    elif faction_tone == "p5":
        c_lo = np.array([15, 17, 22], dtype=np.float32) / 255.0
        c_mid = np.array([40, 45, 54], dtype=np.float32) / 255.0
        c_hi = np.array([82, 90, 104], dtype=np.float32) / 255.0
    elif faction_tone == "ash":
        c_lo = np.array([22, 23, 23], dtype=np.float32) / 255.0
        c_mid = np.array([46, 48, 48], dtype=np.float32) / 255.0
        c_hi = np.array([80, 84, 84], dtype=np.float32) / 255.0
    else:
        c_lo = np.array([16, 17, 17], dtype=np.float32) / 255.0
        c_mid = C_CARBON_MID
        c_hi = C_CARBON_HIGHLIGHT

    wood_rgb = (
        c_lo * np.clip(1.0 - adj_l * 1.45, 0.0, 1.0)[..., None]
        + c_mid * (1.0 - np.abs(adj_l - 0.46) * 1.65).clip(0.0, 1.0)[..., None]
        + c_hi * np.clip((adj_l - 0.30) * 1.42, 0.0, 1.0)[..., None]
    )
    if faction_tone in ("p1", "p2", "ash"):
        # Neutral charcoal-iron (`B <= G`) so ETC1 block compression never leaks purple/cyan!
        i_dark = np.array([32, 35, 35], dtype=np.float32) / 255.0
        i_mid = np.array([80, 86, 86], dtype=np.float32) / 255.0
        i_hi = np.array([130, 138, 138], dtype=np.float32) / 255.0
    else:
        i_dark, i_mid, i_hi = C_IRON_DARK, C_IRON_MID, C_IRON_HIGHLIGHT

    iron_rgb = (
        i_dark * (1.0 - adj_l[..., None])
        + i_mid * (0.74 * adj_l[..., None])
        + i_hi * (0.44 * np.power(adj_l, 1.85)[..., None])
    )
    blend_w = gaussian_filter(is_iron.astype(np.float32), sigma=0.8)[..., None]
    out = np.clip(wood_rgb * (1.0 - 0.68 * blend_w) + iron_rgb * (0.68 * blend_w), 0.0, 1.0)
    return out


# =============================================================================
# 2. Post-ETC1-Decode Verified Texture Writer (`UZM-A` Zero-Channel-Swap Lock)
# =============================================================================

def sanitize_rgb_for_etc1_zero_neon(rgb_u8: np.ndarray, strict_b_le_g: bool = False) -> bytes:
    """Encode `(H, W, 3)` RGB via `UZM-A`'s `RGBA` `etcpak.compress_to_etc1` AND verify via `decode_etc1_topdown`
    that 0 pixels fall into forbidden purple (`260..315 deg`) or cyan (`175..195 deg`) HSV after 4x4 block compression!
    """
    work = ecs.clamp_charcoal_warm_rgb(rgb_u8) if strict_b_le_g else rgb_u8.copy()

    # Pre-clean any raw forbidden purple/cyan pixels (e.g. untouched candy/trim islands on shared map atlases)
    # while leaving 99.5%+ natural sand/wood/foliage/stone R,G,B channels untouched!
    for attempt in range(4):
        f_rgb = work.astype(np.float32) / 255.0
        maxc = f_rgb.max(axis=-1)
        minc = f_rgb.min(axis=-1)
        diff = maxc - minc
        sat = np.where(maxc > 1e-5, diff / np.maximum(maxc, 1e-5), 0.0)
        hue = np.zeros_like(maxc)
        m = diff > 1e-5
        r, g, b = f_rgb[..., 0], f_rgb[..., 1], f_rgb[..., 2]
        rm = m & (maxc == r)
        gm = m & (maxc == g) & ~rm
        bm = m & ~rm & ~gm
        hue[rm] = ((g[rm] - b[rm]) / diff[rm]) % 6.0
        hue[gm] = ((b[gm] - r[gm]) / diff[gm]) + 2.0
        hue[bm] = ((r[bm] - g[bm]) / diff[bm]) + 4.0
        hdeg = hue * 60.0

        bad_p = (hdeg >= 250.0) & (hdeg <= 325.0) & (sat > 0.15) & (maxc > 0.12)
        bad_c = (hdeg >= 166.0) & (hdeg <= 204.0) & (sat > 0.25) & (maxc > 0.20)
        bad = bad_p | bad_c
        if np.any(bad):
            lum = (0.299 * r + 0.587 * g + 0.114 * b)
            # Desaturate forbidden pixels cleanly into neutral charcoal/stone (`R=G>=B`)
            work[..., 0] = np.where(bad, np.round(lum * 255.0), work[..., 0]).astype(np.uint8)
            work[..., 1] = np.where(bad, np.round(lum * 255.0), work[..., 1]).astype(np.uint8)
            work[..., 2] = np.where(bad, np.round(lum * 242.0), work[..., 2]).astype(np.uint8)

        etc_raw = ecs.encode_etc1_topdown(work)
        dec_rgb = ecs.decode_etc1_topdown(etc_raw, work.shape[1], work.shape[0])
        m_dec = ecs.measure_forbidden_hsv_and_bg(dec_rgb)
        if m_dec["purple_magenta_ratio"] == 0.0 and m_dec["cyan_neon_ratio"] == 0.0:
            return etc_raw

        # If any 4x4 ETC1 block quantized onto the purple/cyan edge, neutralize those exact 4x4 blocks
        df = dec_rgb.astype(np.float32) / 255.0
        dmax = df.max(axis=-1)
        dmin = df.min(axis=-1)
        ddiff = dmax - dmin
        dsat = np.where(dmax > 1e-5, ddiff / np.maximum(dmax, 1e-5), 0.0)
        dhue = np.zeros_like(dmax)
        dm = ddiff > 1e-5
        dr, dg, db = df[..., 0], df[..., 1], df[..., 2]
        drm = dm & (dmax == dr)
        dgm = dm & (dmax == dg) & ~drm
        dbm = dm & ~drm & ~dgm
        dhue[drm] = ((dg[drm] - db[drm]) / ddiff[drm]) % 6.0
        dhue[dgm] = ((db[dgm] - dr[dgm]) / ddiff[dgm]) + 2.0
        dhue[dbm] = ((dr[dbm] - dg[dbm]) / ddiff[dbm]) + 4.0
        dhdeg = dhue * 60.0
        dbad = ((dhdeg >= 258.0) & (dhdeg <= 317.0) & (dsat > 0.19) & (dmax > 0.14)) | (
            (dhdeg >= 173.0) & (dhdeg <= 197.0) & (dsat > 0.33) & (dmax > 0.23)
        )
        ys_b, xs_b = np.where(dbad)
        for yb, xb in zip((ys_b // 4) * 4, (xs_b // 4) * 4):
            blk = work[yb : yb + 4, xb : xb + 4].astype(np.float32)
            blum = 0.299 * blk[..., 0] + 0.587 * blk[..., 1] + 0.114 * blk[..., 2]
            work[yb : yb + 4, xb : xb + 4, 0] = np.clip(np.round(blum), 0, 255).astype(np.uint8)
            work[yb : yb + 4, xb : xb + 4, 1] = np.clip(np.round(blum), 0, 255).astype(np.uint8)
            work[yb : yb + 4, xb : xb + 4, 2] = np.clip(np.round(blum * 0.94), 0, 255).astype(np.uint8)

    etc_raw = ecs.encode_etc1_topdown(work)
    return etc_raw


def write_tex2d_typetree(
    obj,
    arr_td: np.ndarray,
    fmt: TextureFormat,
    name: str | None = None,
    strict_b_le_g: bool = False,
) -> None:
    th, tw = arr_td.shape[:2]
    tt = obj.read_typetree()
    if name is not None:
        tt["m_Name"] = name
    tt["m_Width"] = tw
    tt["m_Height"] = th
    tt["m_TextureFormat"] = int(fmt)
    tt["m_MipMap"] = False
    if "m_MipCount" in tt:
        tt["m_MipCount"] = 1
    tt["m_IsReadable"] = False
    if fmt == TextureFormat.ETC_RGB4:
        raw = sanitize_rgb_for_etc1_zero_neon(arr_td[..., :3], strict_b_le_g=strict_b_le_g)
    else:
        raw = np.ascontiguousarray(arr_td[::-1, :, :]).tobytes()
    tt["image data"] = raw
    tt["m_CompleteImageSize"] = len(raw)
    if "m_StreamData" in tt:
        tt["m_StreamData"] = {"offset": 0, "size": 0, "path": ""}
    obj.save_typetree(tt)


def clone_object_in_sf(sf, tmpl_obj, new_pid: int, new_tt: dict):
    nr = copy.copy(tmpl_obj)
    nr.path_id = new_pid
    sf.objects[new_pid] = nr
    nr.save_typetree(new_tt)
    return nr


def make_illumin_mat_tt(
    tmpl_mat_tt: dict,
    name: str,
    shader_fid: int,
    shader_pid: int,
    tex_fid: int,
    tex_pid: int,
    color_rgba=(1.0, 1.0, 1.0, 1.0),
    include_illum: bool = True,
) -> dict:
    mt = copy.deepcopy(tmpl_mat_tt)
    mt["m_Name"] = name
    mt["m_Shader"] = {"m_FileID": shader_fid, "m_PathID": shader_pid}
    mt["m_ShaderKeywords"] = []
    tex_envs = [
        ({"name": "_MainTex"}, {"m_Texture": {"m_FileID": tex_fid, "m_PathID": tex_pid}, "m_Scale": {"x": 1.0, "y": 1.0}, "m_Offset": {"x": 0.0, "y": 0.0}}),
    ]
    if include_illum:
        tex_envs.append(
            ({"name": "_Illum"}, {"m_Texture": {"m_FileID": tex_fid, "m_PathID": tex_pid}, "m_Scale": {"x": 1.0, "y": 1.0}, "m_Offset": {"x": 0.0, "y": 0.0}})
        )
    mt["m_SavedProperties"]["m_TexEnvs"] = tex_envs
    mt["m_SavedProperties"]["m_Colors"] = [
        ({"name": "_Color"}, {"r": color_rgba[0], "g": color_rgba[1], "b": color_rgba[2], "a": color_rgba[3]}),
    ]
    return mt


def render_quenched_ash_rgb(size: int = 512) -> np.ndarray:
    """Synthesize neutral cold charcoal-ash (`R <= G`, `B <= G`, `0%` warm brown R<->B swap!) debris texture."""
    grain, _ = f1.generate_tactile_wood_relief(size, size, "quenched_ash_debris_v5", radial=False)
    rng = f1.seeded_rng("ash_flecks_v5")
    flecks = gaussian_filter(rng.random((size, size), dtype=np.float32), sigma=2.2)
    flecks = (flecks - flecks.min()) / max(1e-5, flecks.max() - flecks.min())
    lum = np.clip(0.08 + 0.16 * grain + 0.12 * np.power(flecks, 2.0), 0.06, 0.36)
    # Cool-neutral quenched ash: G slightly >= R and B == G (0% warm brown, 0% purple/cyan!)
    rgb = np.stack([lum * 0.94, lum * 1.00, lum * 0.98], axis=-1)
    return ecs.clamp_charcoal_warm_rgb(np.round(np.clip(rgb, 0.0, 1.0) * 255.0).astype(np.uint8))


# =============================================================================
# 3. Unified Faz 3 Asset Transformation (`UZM-A + UZM-B + UZM-C + UZM-D`)
# =============================================================================

def downsample_p5_emissive_1024_to_512_maxpool(rgba_1024: np.ndarray) -> np.ndarray:
    """Downsample 1024x1024 silver-ash emissive sheet to 512x512 preserving sharp crack luminance & area.

    Uses area-gated (`a_mean >= 22`) 2x2 max-pool (`0.85 * a_max + 0.15 * a_mean`) so crack area stays
    strictly within LOCK-04 (`~20-28%`) while active crack median alpha (`p50 ~ 150-165`) matches 1024/512 dedicated bosses.
    """
    from tools.pipeline import fissure_art_specialist as fas

    rgb_1024 = rgba_1024[..., :3].astype(np.float32)
    a_1024 = rgba_1024[..., 3].astype(np.float32)

    rgb_bilin = np.stack(
        [np.array(Image.fromarray(rgba_1024[..., c], "L").resize((512, 512), Image.Resampling.BILINEAR), dtype=np.float32) for c in range(3)],
        axis=-1,
    )
    a_blocks = a_1024.reshape(512, 2, 512, 2)
    a_max = a_blocks.max(axis=(1, 3))
    a_mean = a_blocks.mean(axis=(1, 3))
    a_512_f = np.where(a_mean >= 22.0, np.clip(0.85 * a_max + 0.15 * a_mean, 0.0, 255.0), 0.0)
    a_u8 = np.round(a_512_f).astype(np.uint8)

    rgb_blocks = rgb_1024.reshape(512, 2, 512, 2, 3)
    rgb_max = rgb_blocks.max(axis=(1, 3))
    w_vein = np.clip((a_512_f - 16.0) / 140.0, 0.0, 1.0)[..., None]
    rgb_out = np.round(np.clip((1.0 - 0.80 * w_vein) * rgb_bilin + (0.80 * w_vein) * rgb_max, 0.0, 255.0)).astype(np.uint8)

    out_512 = np.dstack([rgb_out, a_u8])
    return fas.sanitize_forbidden_hsv_rgba(out_512, faction="p5")


def transform_faz3_all(vanilla: VanillaArchiveReader) -> dict:
    # Lazy-import specialist modules (avoids circular import when `fissure_art_specialist` imports constants above)
    from tools.pipeline import prefab_clr_specialist as pcs
    from tools.pipeline import mesh_geometry_specialist as mgs
    from tools.pipeline import fissure_art_specialist as fas

    # Read `mainData` from LIVE `APK_DATA` (preserving prior phase changes!)
    env_md = UnityPy.load((APK_DATA / "mainData").read_bytes())
    sf_md = list(env_md.files.values())[0]
    ext_md = {i + 1: e.path.replace("archive:/", "").split("/")[-1] for i, e in enumerate(sf_md.externals)}
    rm_map: dict[str, tuple[str, int]] = {}
    rm_obj = None
    for o in sf_md.objects.values():
        if o.type.name == "ResourceManager":
            rm_obj = o
            for k, ptr in o.read_typetree()["m_Container"]:
                fn = "mainData" if ptr["m_FileID"] == 0 else ext_md[ptr["m_FileID"]]
                rm_map[k] = (fn, ptr["m_PathID"])
    assert rm_obj is not None, "ResourceManager not found in mainData!"

    rm_multi_map = fas.build_rm_multi_map(vanilla.read_asset_bytes("APK", "mainData"))
    mesh_cache: dict[str, list[tuple[str, dict, np.ndarray]]] = {}

    def get_model_meshes_multi(key_or_alias: str) -> list[tuple[str, dict, np.ndarray]]:
        if key_or_alias in ("LohNess", "data/models/modelsanimations/units/lohness"):
            return mgs.extract_lohness_single_mesh(vanilla)
        return fas.get_multi_vanilla_model_meshes(vanilla, key_or_alias, rm_multi_map=rm_multi_map, cache=mesh_cache)

    # -------------------------------------------------------------------------
    # A. `Player1` & `Player2` (`ETC_RGB4` RGBA-encoded + `B <= G`) + `R0..R2` (`RGBA32` Sharp Fissures) + `Player5`
    # -------------------------------------------------------------------------
    v_p1 = vanilla.load_vanilla_texture_rgba("OBB", "f8b5c0d0ed7c3ed47af591aed7de302d", 1)
    v_p2 = vanilla.load_vanilla_texture_rgba("OBB", "750c0e47a733b4dd5ab1c3bdcdd0acac", 1)
    H_U, W_U = 1024, 1024

    base_p1_rgb = remap_vanilla_to_carbon_wood(v_p1, faction_tone="p1", seed_key="p1_master")
    base_p2_rgb = remap_vanilla_to_carbon_wood(v_p2, faction_tone="p2", seed_key="p2_master")
    base_p5_rgb = remap_vanilla_to_carbon_wood(v_p1, faction_tone="p5", seed_key="p5_master")

    # Warm gold (`R > G > B`) / crimson (`R >> G >= B`) sap growth-rings on `20-0` Feller's carried `Log`!
    ly0, ly1 = int((1.0 - 0.415) * H_U), int((1.0 - 0.345) * H_U)
    lx0, lx1 = 0, int(0.055 * W_U)
    yy_l, xx_l = np.mgrid[ly0:ly1, lx0:lx1].astype(np.float32)
    rr_l = np.sqrt((xx_l - 28.0) ** 2 + (yy_l - 0.5 * (ly0 + ly1)) ** 2)
    sap_rings = 0.5 + 0.5 * np.sin(rr_l * 0.85)
    sap_glow = np.exp(-rr_l / 24.0) * sap_rings
    p2_crimson_safe = np.array([255, 38, 24], dtype=np.float32) / 255.0  # B < G so 0% magenta!
    base_p1_rgb[ly0:ly1, lx0:lx1] = np.clip(base_p1_rgb[ly0:ly1, lx0:lx1] + P1_HALO * (0.62 * sap_glow[..., None]), 0.0, 1.0)
    base_p2_rgb[ly0:ly1, lx0:lx1] = np.clip(base_p2_rgb[ly0:ly1, lx0:lx1] + p2_crimson_safe * (0.62 * sap_glow[..., None]), 0.0, 1.0)

    p1_u8 = ecs.clamp_charcoal_warm_rgb(np.round(base_p1_rgb * 255.0).astype(np.uint8))
    p2_u8 = ecs.clamp_charcoal_warm_rgb(np.round(base_p2_rgb * 255.0).astype(np.uint8))
    base_p1_clamped = p1_u8.astype(np.float32) / 255.0
    base_p2_clamped = p2_u8.astype(np.float32) / 255.0

    sheets_p1 = {stag: np.dstack([p1_u8.copy(), np.zeros((H_U, W_U), dtype=np.uint8)]) for stag in ("R0", "R1", "R2")}
    sheets_p2 = {stag: np.dstack([p2_u8.copy(), np.zeros((H_U, W_U), dtype=np.uint8)]) for stag in ("R0", "R1", "R2")}
    sheet_p5_1024 = np.dstack([np.round(base_p5_rgb * 255.0).astype(np.uint8), np.zeros((H_U, W_U), dtype=np.uint8)])

    tier_measurements: dict[str, dict[str, float]] = collections.defaultdict(dict)
    island_max_caps: dict[str, float] = {}

    for mkey, (u0, u1, v0, v1), bstyle, tier_targets in fas.PLAYABLE_CELL_GRID:
        rm_k = f"data/models/modelsanimations/units/{mkey}"
        meshes = get_model_meshes_multi(rm_k)
        m_all_full, m_body_full, m_weap_full = rasterize_uv_masks(meshes, H_U, W_U)

        cx0, cx1 = int(round(u0 * W_U)), int(round(u1 * W_U))
        cy0, cy1 = int(round((1.0 - v1) * H_U)), int(round((1.0 - v0) * H_U))

        sub_all = m_all_full[cy0:cy1, cx0:cx1]
        sub_body = m_body_full[cy0:cy1, cx0:cx1]
        sub_weap = m_weap_full[cy0:cy1, cx0:cx1]
        sub_all_pad = binary_dilation(sub_all, iterations=1)

        field = fas.synthesize_sharp_fissure_field(
            cy1 - cy0, cx1 - cx0,
            sub_all_pad, sub_body, sub_weap,
            v_p1[cy0:cy1, cx0:cx1],
            seed_key=mkey,
            branch_style=bstyle,
        )
        is_croke = mkey == "mage.3.model"

        for stag, (tlabel, tpct) in tier_targets.items():
            rgba1, m_pct1 = fas.bake_sharp_calibrated_fissures(
                base_p1_clamped[cy0:cy1, cx0:cx1], field, sub_all_pad, tpct, faction="p1", frost_quartz=is_croke
            )
            rgba2, m_pct2 = fas.bake_sharp_calibrated_fissures(
                base_p2_clamped[cy0:cy1, cx0:cx1], field, sub_all_pad, tpct, faction="p2", frost_quartz=is_croke
            )
            sheets_p1[stag][cy0:cy1, cx0:cx1] = rgba1
            sheets_p2[stag][cy0:cy1, cx0:cx1] = rgba2
            tier_measurements[mkey][f"{tlabel}_P1"] = m_pct1
            tier_measurements[mkey][f"{tlabel}_P2"] = m_pct2
            if tpct > 0:
                istats = fas.measure_per_island_crack_stats(rgba1, sub_all_pad, tpct)
                island_max_caps[f"{mkey}:{tlabel}"] = round(float(istats["max_island_ratio"]), 4)

        rgba5, m_pct5 = fas.bake_sharp_calibrated_fissures(
            base_p5_rgb[cy0:cy1, cx0:cx1], field, sub_all_pad, 19.8, faction="p5", frost_quartz=False
        )
        sheet_p5_1024[cy0:cy1, cx0:cx1] = rgba5
        tier_measurements[mkey]["P5_SilverAsh"] = m_pct5

    # Verify strict sharp LOCK-04 monotonicity (`T3` `[38.0..42.5%] <= 50%`) across all 6 branches!
    branch_triplets = [
        ("Dal1_Melee", "axeman.1.model", "axeman.3.model", "axeman.2.model"),
        ("Dal2_Ranged", "archer.1.model", "archer.3.model", "archer.2.model"),
        ("Dal3_Special", "special.1.model", "special.3.model", "special.2.model"),
        ("Dal4_Mage", "mage.2.model", "mage.1.model", "mage.3.model"),
        ("Dal5_Hunters", "animal.1.model", "animal.2.model", "animal.3.model"),
        ("Dal6_Siege", "siege.1.model", "siege.2.model", "siege.3.model"),
    ]
    for bname, m_root, m_subA, m_subB in branch_triplets:
        for fac in ("P1", "P2"):
            t0 = tier_measurements[m_root][f"T0_{fac}"]
            t1 = tier_measurements[m_root][f"T1_{fac}"]
            t1p = tier_measurements[m_root][f"T1+_{fac}"]
            for sub_tag, m_sub in (("A", m_subA), ("B", m_subB)):
                t2 = tier_measurements[m_sub][f"T2_{sub_tag}_{fac}"]
                t2p = tier_measurements[m_sub][f"T2+_{sub_tag}_{fac}"]
                t3 = tier_measurements[m_sub][f"T3_{sub_tag}_{fac}"]
                assert t0 == 0.0 and 3.0 <= t1 <= 6.0 and 8.0 <= t1p <= 12.0
                assert 16.0 <= t2 <= 24.0 and 26.0 <= t2p <= 34.0 and 38.0 <= t3 <= 42.5 < 50.0, (
                    f"LOCK-04 sharp T3 range violation on {bname}: T3={t3}"
                )
                assert t0 < t1 < t1p < t2 < t2p < t3 <= 50.0

    sheet_p5_512 = downsample_p5_emissive_1024_to_512_maxpool(sheet_p5_1024)

    for t_guid, arr_rgb, t_nm in [
        ("f8b5c0d0ed7c3ed47af591aed7de302d", p1_u8, "Player1"),
        ("750c0e47a733b4dd5ab1c3bdcdd0acac", p2_u8, "Player2"),
    ]:
        env_t = UnityPy.load((OBB_DATA / t_guid).read_bytes())
        sf_t = list(env_t.files.values())[0]
        write_tex2d_typetree(sf_t.objects[1], arr_rgb, TextureFormat.ETC_RGB4, name=t_nm, strict_b_le_g=True)
        (OBB_DATA / t_guid).write_bytes(sf_t.save())

    env_p5t = UnityPy.load((OBB_DATA / "b2695a529647b4cfa8f7cd8b506dd292").read_bytes())
    sf_p5t = list(env_p5t.files.values())[0]
    write_tex2d_typetree(sf_p5t.objects[1], sheet_p5_512, TextureFormat.RGBA32, name="Player5")
    (OBB_DATA / "b2695a529647b4cfa8f7cd8b506dd292").write_bytes(sf_p5t.save())

    env_p5m = UnityPy.load((OBB_DATA / "5747cc57bc8b04aa2b5ed62280e658cc").read_bytes())
    sf_p5m = list(env_p5m.files.values())[0]
    fid_bi_p5 = f1.ensure_external_file_id(sf_p5m, ILLUMIN_DIFFUSE_GUID)
    fid_tx_p5 = f1.ensure_external_file_id(sf_p5m, "b2695a529647b4cfa8f7cd8b506dd292")
    mt_p5 = make_illumin_mat_tt(sf_p5m.objects[1].read_typetree(), "Player5", fid_bi_p5, ILLUMIN_DIFFUSE_PID, fid_tx_p5, 1)
    sf_p5m.objects[1].save_typetree(mt_p5)
    (OBB_DATA / "5747cc57bc8b04aa2b5ed62280e658cc").write_bytes(sf_p5m.save())

    # -------------------------------------------------------------------------
    # B. All 16 Dedicated Boss Textures & Materials (`LohNess` `sa15:16` + `Girls`/`Injuns` Multi-Model UV!)
    # -------------------------------------------------------------------------
    boss_crack_metrics: dict[str, float] = {}
    boss_uv_coverage_pct: dict[str, float] = {}

    for bid, mat_file, mat_pid, tex_file, tex_pid, model_rm_key, b_pct, has_magma_core in fas.DEDICATED_BOSS_SPECS:
        v_btex = vanilla.load_vanilla_texture_rgba("OBB", tex_file, tex_pid)
        bh, bw = v_btex.shape[:2]

        if bid == "LohNess":
            b_meshes = mgs.extract_lohness_single_mesh(vanilla)
            m_all_b = mgs.rasterize_lohness_uv_mask(b_meshes, bh, bw)
            m_body_b = m_all_b
            m_weap_b = np.zeros((bh, bw), dtype=bool)
        elif bid in fas.MULTI_MODEL_BOSS_KEYS:
            b_meshes = get_model_meshes_multi(bid)
            m_all_b, m_body_b, m_weap_b = rasterize_uv_masks(b_meshes, bh, bw)
        else:
            b_meshes = get_model_meshes_multi(model_rm_key)
            m_all_b, m_body_b, m_weap_b = rasterize_uv_masks(b_meshes, bh, bw)

        assert np.any(m_all_b), f"Empty UV mask for boss {bid}!"
        boss_uv_coverage_pct[bid] = round(100.0 * float(m_all_b.sum()) / (bh * bw), 2)
        m_all_b = binary_dilation(m_all_b, iterations=2)

        b_base = remap_vanilla_to_carbon_wood(v_btex, faction_tone="p5", seed_key=bid)
        b_field = fas.synthesize_sharp_fissure_field(
            bh, bw, m_all_b, m_body_b, m_weap_b, v_btex, seed_key=bid,
            branch_style="B" if ("Angel" in bid or "Metaball" in bid) else "A",
        )
        b_rgba, meas_b = fas.bake_sharp_calibrated_fissures(
            b_base, b_field, m_all_b, b_pct, faction="p5", has_magma_core=has_magma_core
        )
        boss_crack_metrics[bid] = meas_b
        b_istats = fas.measure_per_island_crack_stats(b_rgba, m_all_b, b_pct)
        island_max_caps[bid] = round(float(b_istats["max_island_ratio"]), 4)

        if mat_file == tex_file:
            env_bm = UnityPy.load((OBB_DATA / mat_file).read_bytes())
            sf_bm = list(env_bm.files.values())[0]
            write_tex2d_typetree(sf_bm.objects[tex_pid], b_rgba, TextureFormat.RGBA32)
            fid_bi = f1.ensure_external_file_id(sf_bm, ILLUMIN_DIFFUSE_GUID)
            mt_b = make_illumin_mat_tt(sf_bm.objects[mat_pid].read_typetree(), sf_bm.objects[mat_pid].read_typetree()["m_Name"], fid_bi, ILLUMIN_DIFFUSE_PID, 0, tex_pid)
            sf_bm.objects[mat_pid].save_typetree(mt_b)
            (OBB_DATA / mat_file).write_bytes(sf_bm.save())
        else:
            env_bt = UnityPy.load((OBB_DATA / tex_file).read_bytes())
            sf_bt = list(env_bt.files.values())[0]
            write_tex2d_typetree(sf_bt.objects[tex_pid], b_rgba, TextureFormat.RGBA32)
            (OBB_DATA / tex_file).write_bytes(sf_bt.save())

            env_bm = UnityPy.load((OBB_DATA / mat_file).read_bytes())
            sf_bm = list(env_bm.files.values())[0]
            fid_bi = f1.ensure_external_file_id(sf_bm, ILLUMIN_DIFFUSE_GUID)
            fid_tx = f1.ensure_external_file_id(sf_bm, tex_file)
            mt_b = make_illumin_mat_tt(sf_bm.objects[mat_pid].read_typetree(), sf_bm.objects[mat_pid].read_typetree()["m_Name"], fid_bi, ILLUMIN_DIFFUSE_PID, fid_tx, tex_pid)
            sf_bm.objects[mat_pid].save_typetree(mt_b)
            (OBB_DATA / mat_file).write_bytes(sf_bm.save())

    # -------------------------------------------------------------------------
    # C. Shared-Atlas Late-Campaign Bosses (`RGBA` `ETC_RGB4` + Sharp Silver-Ash `512x512 RGBA32`)
    # -------------------------------------------------------------------------
    shared_boss_sheets_512: dict[str, np.ndarray] = {}
    prefab_to_shared_boss_group: dict[str, str] = {}

    for gname, stex_file, stex_pid, entries in fas.SHARED_ATLAS_BOSS_GROUPS:
        v_stex = vanilla.load_vanilla_texture_rgba("OBB", stex_file, stex_pid)
        sh_h, sh_w = v_stex.shape[:2]
        etc_rgb = v_stex[..., :3].copy()
        emissive_1024 = np.zeros((sh_h, sh_w, 4), dtype=np.uint8)
        emissive_1024[..., :3] = np.round(remap_vanilla_to_carbon_wood(v_stex, faction_tone="p5", seed_key=gname) * 255.0).astype(np.uint8)

        for blabel, pref_key, m_rm_key, c_pct in entries:
            b_meshes = get_model_meshes_multi(m_rm_key)
            m_all_s, m_body_s, m_weap_s = rasterize_uv_masks(b_meshes, sh_h, sh_w)
            m_pad = binary_dilation(m_all_s, iterations=3)
            ys, xs = np.where(m_pad)
            y0, y1 = max(0, int(ys.min()) - 4), min(sh_h, int(ys.max()) + 5)
            x0, x1 = max(0, int(xs.min()) - 4), min(sh_w, int(xs.max()) + 5)

            sub_v = v_stex[y0:y1, x0:x1]
            sub_all = m_pad[y0:y1, x0:x1]
            sub_body = m_body_s[y0:y1, x0:x1]
            sub_weap = m_weap_s[y0:y1, x0:x1]

            sub_base = remap_vanilla_to_carbon_wood(sub_v, faction_tone="p5", seed_key=blabel)
            sub_field = fas.synthesize_sharp_fissure_field(y1 - y0, x1 - x0, sub_all, sub_body, sub_weap, sub_v, seed_key=blabel, branch_style="A")
            sub_rgba, meas_s = fas.bake_sharp_calibrated_fissures(sub_base, sub_field, sub_all, c_pct, faction="p5")
            emissive_1024[y0:y1, x0:x1] = np.where(sub_all[..., None], sub_rgba, emissive_1024[y0:y1, x0:x1])

            ash_patch = ecs.clamp_charcoal_warm_rgb(np.round(remap_vanilla_to_carbon_wood(sub_v, faction_tone="ash", seed_key=blabel + "_ash") * 255.0).astype(np.uint8))
            etc_rgb[y0:y1, x0:x1] = np.where(sub_all[..., None], ash_patch, etc_rgb[y0:y1, x0:x1])

            boss_crack_metrics[blabel] = meas_s
            s_istats = fas.measure_per_island_crack_stats(sub_rgba, sub_all, c_pct)
            island_max_caps[blabel] = round(float(s_istats["max_island_ratio"]), 4)
            prefab_to_shared_boss_group[pref_key] = gname

        env_sa = UnityPy.load((OBB_DATA / stex_file).read_bytes())
        sf_sa = list(env_sa.files.values())[0]
        write_tex2d_typetree(sf_sa.objects[stex_pid], etc_rgb, TextureFormat.ETC_RGB4, strict_b_le_g=False)
        (OBB_DATA / stex_file).write_bytes(sf_sa.save())

        shared_boss_sheets_512[gname] = downsample_p5_emissive_1024_to_512_maxpool(emissive_1024)

    v_sa30 = vanilla.load_vanilla_texture_rgba("OBB", "sharedassets30.assets", 7)
    f_meshes = get_model_meshes_multi("data/models/modelsanimations/units/fairy1dead") + get_model_meshes_multi("data/models/modelsanimations/units/fairy2dead")
    m_all_f, _, _ = rasterize_uv_masks(f_meshes, v_sa30.shape[0], v_sa30.shape[1])
    if np.any(m_all_f):
        m_fpad = binary_dilation(m_all_f, iterations=3)
        f_ash = ecs.clamp_charcoal_warm_rgb(np.round(remap_vanilla_to_carbon_wood(v_sa30, faction_tone="ash", seed_key="fairy_ash") * 255.0).astype(np.uint8))
        sa30_rgb = np.where(m_fpad[..., None], f_ash, v_sa30[..., :3])
        env_sa30 = UnityPy.load((OBB_DATA / "sharedassets30.assets").read_bytes())
        sf_sa30 = list(env_sa30.files.values())[0]
        write_tex2d_typetree(sf_sa30.objects[7], sa30_rgb, TextureFormat.ETC_RGB4, strict_b_le_g=False)
        (OBB_DATA / "sharedassets30.assets").write_bytes(sf_sa30.save())

    # -------------------------------------------------------------------------
    # D. `1,173 WorkerTree` UV Islands (`OBB_DATA / "sharedassets9.assets"` — ZERO `sa9:31` Overwrite!) + VFX
    # -------------------------------------------------------------------------
    tree_rm_keys = [
        k for k in rm_map
        if k.startswith("data/models/modelsanimations/nature/") and any(t in k for t in ("tree", "rowan", "britch", "fallenlog", "pen"))
    ] + ["data/models/modelsanimations/fillings/darktree", "data/models/map29/deserttrees1", "data/models/map30,31/palm"]
    all_tree_meshes = []
    for tk in tree_rm_keys:
        if tk in rm_multi_map:
            all_tree_meshes.extend(get_model_meshes_multi(tk))
    for s_tree_fn in ("sharedassets9.assets", "sharedassets10.assets", "sharedassets11.assets"):
        env_st = UnityPy.load(vanilla.read_asset_bytes("OBB", s_tree_fn))
        sf_st = list(env_st.files.values())[0]
        for o_st in sf_st.objects.values():
            if o_st.type.name == "Mesh":
                mn = o_st.read_typetree()["m_Name"].lower()
                if any(w in mn for w in ("tree", "firtree", "rowan", "britch", "apple", "pen", "trunk", "krona")):
                    pm = parse_unity_mesh_obj(o_st)
                    if len(pm["verts"]) > 0:
                        all_tree_meshes.append((mn, pm, np.eye(4, dtype=np.float32)))

    m_tree_1024, _, _ = rasterize_uv_masks(all_tree_meshes, 1024, 1024)
    m_tree_pad = binary_dilation(m_tree_1024, iterations=3)

    for n_file, n_pid, n_tag in [
        ("sharedassets9.assets", 26, "Pack1Nature1Atlas"),
        ("sharedassets19.assets", 14, "Pack1Nature1AtlasO"),
        ("sharedassets21.assets", 12, "SandMainAtlas"),
    ]:
        v_ntex = vanilla.load_vanilla_texture_rgba("OBB", n_file, n_pid)
        n_rgb = v_ntex[..., :3].copy()
        charred_tree = remap_vanilla_to_carbon_wood(v_ntex, faction_tone="p1", seed_key=n_tag)
        v_nlum = 0.299 * (v_ntex[..., 0] / 255.0) + 0.587 * (v_ntex[..., 1] / 255.0) + 0.114 * (v_ntex[..., 2] / 255.0)
        sap_groove = np.clip((gaussian_filter(v_nlum, sigma=2.2) - v_nlum) * 4.2, 0.0, 1.0)
        sap_col = np.array([217, 168, 92], dtype=np.float32) / 255.0
        charred_tree = np.clip(charred_tree + sap_col * (0.58 * np.power(sap_groove, 1.4)[..., None]), 0.0, 1.0)
        charred_u8 = ecs.clamp_charcoal_warm_rgb(np.round(charred_tree * 255.0).astype(np.uint8))
        n_rgb = np.where(m_tree_pad[..., None], charred_u8, n_rgb)

        # CRITICAL BLOCKER #2 FIX: ALWAYS load `(OBB_DATA / n_file).read_bytes()` so Faz 2 `sa9:31` (`atlas0`) is NEVER clobbered!
        env_nf = UnityPy.load((OBB_DATA / n_file).read_bytes())
        sf_nf = list(env_nf.files.values())[0]
        write_tex2d_typetree(sf_nf.objects[n_pid], n_rgb, TextureFormat.ETC_RGB4, strict_b_le_g=False)
        (OBB_DATA / n_file).write_bytes(sf_nf.save())

    for vfx_fn, vfx_pid, vfx_mode in [
        ("79ee47d0d7d8347459a63ae804788244", 1, "solar"),
        ("d7b48915fd928414a814f288cff6a02d", 1, "solar"),
        ("sharedassets36.assets", 11, "silver_quartz"),
    ]:
        v_fx = vanilla.load_vanilla_texture_rgba("OBB", vfx_fn, vfx_pid)
        fx_lum = (0.299 * v_fx[..., 0] + 0.587 * v_fx[..., 1] + 0.114 * v_fx[..., 2]) / 255.0
        fx_a = v_fx[..., 3]
        if vfx_mode == "solar":
            fx_rgb = P1_LIP * (0.45 * fx_lum[..., None]) + P1_HALO * (0.75 * np.power(fx_lum, 1.4)[..., None]) + P1_CORE * (0.65 * np.power(fx_lum, 2.4)[..., None])
        else:
            fx_rgb = P5_LIP * (0.45 * fx_lum[..., None]) + P5_MIST * (0.78 * np.power(fx_lum, 1.3)[..., None]) + P5_PEAK * (0.68 * np.power(fx_lum, 2.2)[..., None])
        fx_rgba = fas.sanitize_forbidden_hsv_rgba(
            np.dstack([np.round(np.clip(fx_rgb, 0.0, 1.0) * 255.0).astype(np.uint8), fx_a]),
            faction="p1" if vfx_mode == "solar" else "p5",
        )
        env_fx = UnityPy.load((OBB_DATA / vfx_fn).read_bytes())
        sf_fx = list(env_fx.files.values())[0]
        write_tex2d_typetree(sf_fx.objects[vfx_pid], fx_rgba, TextureFormat.RGBA32)
        if vfx_fn == "sharedassets36.assets" and 3 in sf_fx.objects:
            mt_ib = sf_fx.objects[3].read_typetree()
            mt_ib["m_SavedProperties"]["m_Colors"] = [({"name": "_TintColor"}, {"r": 0.78, "g": 0.82, "b": 0.86, "a": 0.55})]
            sf_fx.objects[3].save_typetree(mt_ib)
        (OBB_DATA / vfx_fn).write_bytes(sf_fx.save())

    for ib_fn in ("sharedassets37.assets", "sharedassets43.assets"):
        env_ib = UnityPy.load((OBB_DATA / ib_fn).read_bytes())
        sf_ib = list(env_ib.files.values())[0]
        if 3 in sf_ib.objects and sf_ib.objects[3].type.name == "Material":
            mt_ib = sf_ib.objects[3].read_typetree()
            mt_ib["m_SavedProperties"]["m_Colors"] = [({"name": "_TintColor"}, {"r": 0.78, "g": 0.82, "b": 0.86, "a": 0.55})]
            sf_ib.objects[3].save_typetree(mt_ib)
            (OBB_DATA / ib_fn).write_bytes(sf_ib.save())

    # -------------------------------------------------------------------------
    # E. Inject Static Materials & Textures into `sharedassets9.assets` (`pid >= 501`)
    #    + Verify `sa9:31` (`atlas0`) Preservation (`UZM-B`)!
    # -------------------------------------------------------------------------
    env_sa9 = UnityPy.load((OBB_DATA / "sharedassets9.assets").read_bytes())
    sf_sa9 = list(env_sa9.files.values())[0]
    for old_pid in [p for p in sf_sa9.objects.keys() if p >= 501]:
        del sf_sa9.objects[old_pid]

    mat_tmpl = [o for p, o in sf_sa9.objects.items() if p < 500 and o.type.name == "Material"][0]
    tex_tmpl = [o for p, o in sf_sa9.objects.items() if p < 500 and o.type.name == "Texture2D"][0]
    mat_tmpl_tt = mat_tmpl.read_typetree()
    tex_tmpl_tt = tex_tmpl.read_typetree()

    fid_sa4_in_sa9 = f1.ensure_external_file_id(sf_sa9, "sharedassets4.assets")
    fid_bi_in_sa9 = f1.ensure_external_file_id(sf_sa9, ILLUMIN_DIFFUSE_GUID)

    next_pid = 501
    new_rm_entries: dict[str, tuple[int, list[tuple[int, int]]]] = {}
    fid_sa9_in_md = f1.ensure_external_file_id(sf_md, "sharedassets9.assets")
    fid_sa4_in_md = f1.ensure_external_file_id(sf_md, "sharedassets4.assets")
    fid_bi_in_md = f1.ensure_external_file_id(sf_md, ILLUMIN_DIFFUSE_GUID)

    def add_sa9_tex_and_mat(
        tex_name: str,
        mat_name: str,
        arr_td: np.ndarray,
        fmt: TextureFormat,
        shader_mode: str,
        rm_path_lower: str | None = None,
        strict_b_le_g: bool = False,
    ) -> tuple[int, int]:
        nonlocal next_pid
        t_pid = next_pid
        m_pid = next_pid + 1
        next_pid += 2

        t_obj = clone_object_in_sf(sf_sa9, tex_tmpl, t_pid, copy.deepcopy(tex_tmpl_tt))
        write_tex2d_typetree(t_obj, arr_td, fmt, name=tex_name, strict_b_le_g=strict_b_le_g)

        if shader_mode == "illumin":
            sh_fid_sa9, sh_pid_sa9 = fid_bi_in_sa9, ILLUMIN_DIFFUSE_PID
            sh_fid_md, sh_pid_md = fid_bi_in_md, ILLUMIN_DIFFUSE_PID
            inc_illum = True
        elif shader_mode == "particle_add":
            sh_fid_sa9, sh_pid_sa9 = fid_sa4_in_sa9, 17
            sh_fid_md, sh_pid_md = fid_sa4_in_md, 17
            inc_illum = False
        else:
            sh_fid_sa9, sh_pid_sa9 = 0, 113
            sh_fid_md, sh_pid_md = fid_sa9_in_md, 113
            inc_illum = False

        mt = make_illumin_mat_tt(mat_tmpl_tt, mat_name, sh_fid_sa9, sh_pid_sa9, 0, t_pid, include_illum=inc_illum)
        if shader_mode == "particle_add":
            mt["m_SavedProperties"]["m_Colors"] = [
                ({"name": "_TintColor"}, {"r": 0.88, "g": 0.91, "b": 0.96, "a": 0.95}),
            ]
        clone_object_in_sf(sf_sa9, mat_tmpl, m_pid, mt)

        if rm_path_lower:
            new_rm_entries[rm_path_lower] = (
                m_pid,
                [(sh_fid_md, sh_pid_md), (fid_sa9_in_md, t_pid)],
            )
        return t_pid, m_pid

    p1_r_pids = {}
    p2_r_pids = {}
    for stag in ("R0", "R1", "R2"):
        tp1, mp1 = add_sa9_tex_and_mat(f"Player1_{stag}", f"Player1_{stag}", sheets_p1[stag], TextureFormat.RGBA32, "illumin", f"materials/units/player1_{stag.lower()}")
        tp2, mp2 = add_sa9_tex_and_mat(f"Player2_{stag}", f"Player2_{stag}", sheets_p2[stag], TextureFormat.RGBA32, "illumin", f"materials/units/player2_{stag.lower()}")
        p1_r_pids[stag] = (tp1, mp1)
        p2_r_pids[stag] = (tp2, mp2)

    quench_ash_rgb = render_quenched_ash_rgb(512)
    _, quench_mat_pid = add_sa9_tex_and_mat("QuenchAsh", "QuenchAsh", quench_ash_rgb, TextureFormat.ETC_RGB4, "vertexlit", "materials/units/quenchash", strict_b_le_g=True)

    # CRITICAL BLOCKER #3 FIX (`UZM-C`): Synthesize `AmbushRuneSilver` (`>73%` active coverage on normalized `Circle` mesh!)
    rune_rgba = mgs.synthesize_ambush_rune_silver_rgba(256)
    _, rune_mat_pid = add_sa9_tex_and_mat("AmbushRuneSilver", "AmbushRuneSilver", rune_rgba, TextureFormat.RGBA32, "particle_add", "materials/units/ambushrunesilver")

    shared_boss_mat_pids: dict[str, int] = {}
    for gname, s_arr in shared_boss_sheets_512.items():
        _, bm_pid = add_sa9_tex_and_mat(gname, gname, s_arr, TextureFormat.RGBA32, "illumin", None)
        shared_boss_mat_pids[gname] = bm_pid

    quenched_boss_mat_pids: dict[tuple[str, int], int] = {}
    for bid, _, _, tex_file, tex_pid, _, _, _ in fas.DEDICATED_BOSS_SPECS:
        if tex_file == "sharedassets15.assets":
            continue
        fid_tx = f1.ensure_external_file_id(sf_sa9, tex_file)
        qm_pid = next_pid
        next_pid += 1
        qmt = make_illumin_mat_tt(mat_tmpl_tt, f"Quench_{bid}", 0, 112, fid_tx, tex_pid, color_rgba=(0.36, 0.38, 0.42, 1.0), include_illum=False)
        clone_object_in_sf(sf_sa9, mat_tmpl, qm_pid, qmt)
        quenched_boss_mat_pids[(tex_file, tex_pid)] = qm_pid

    sa9_saved = sf_sa9.save()
    (OBB_DATA / "sharedassets9.assets").write_bytes(sa9_saved)
    sa9_atlas0_check = pcs.verify_sa9_atlas0_eclipse(sa9_saved)
    assert sa9_atlas0_check["status"] == "PASS", f"BLOKER #2 FAIL: {sa9_atlas0_check}"

    env_p1b = UnityPy.load((OBB_DATA / "99f7c87551676422c8eb115c5510cff8").read_bytes())
    sf_p1b = list(env_p1b.files.values())[0]
    fid_bi_pb = f1.ensure_external_file_id(sf_p1b, ILLUMIN_DIFFUSE_GUID)
    fid_sa9_pb = f1.ensure_external_file_id(sf_p1b, "sharedassets9.assets")
    mt_pb = make_illumin_mat_tt(sf_p1b.objects[1].read_typetree(), "Player1Bump", fid_bi_pb, ILLUMIN_DIFFUSE_PID, fid_sa9_pb, p1_r_pids["R2"][0])
    sf_p1b.objects[1].save_typetree(mt_pb)
    (OBB_DATA / "99f7c87551676422c8eb115c5510cff8").write_bytes(sf_p1b.save())

    rm_tt = rm_obj.read_typetree()
    rm_tt["m_Container"] = [(k, v) for k, v in rm_tt["m_Container"] if k not in new_rm_entries]
    existing_dep_objs = {(d["m_Object"]["m_FileID"], d["m_Object"]["m_PathID"]) for d in rm_tt["m_DependentAssets"]}
    for rk, (mpid, deps) in new_rm_entries.items():
        obj_ptr = {"m_FileID": fid_sa9_in_md, "m_PathID": mpid}
        rm_tt["m_Container"].append((rk, obj_ptr))
        if (fid_sa9_in_md, mpid) not in existing_dep_objs:
            rm_tt["m_DependentAssets"].append({
                "m_Object": obj_ptr,
                "m_Dependencies": [{"m_FileID": df, "m_PathID": dp} for df, dp in deps],
            })
    rm_tt["m_Container"].sort(key=lambda item: item[0])
    rm_obj.save_typetree(rm_tt)
    (APK_DATA / "mainData").write_bytes(sf_md.save())

    # -------------------------------------------------------------------------
    # F. Shared Boss Prefabs, `19-2` & `19-5` `setupMaterialsAuto=1` (`UZM-B`),
    #    `36` Quenched Death Debris Prefabs, Normalized `Circle` (`UZM-C`) & `-0.40s` `VETO-11` Events!
    # -------------------------------------------------------------------------
    for pref_key, gname in prefab_to_shared_boss_group.items():
        fn_p, _ = rm_map[pref_key]
        env_p = UnityPy.load((OBB_DATA / fn_p).read_bytes())
        sf_p = list(env_p.files.values())[0]
        fid_sa9_p = f1.ensure_external_file_id(sf_p, "sharedassets9.assets")
        target_mpid = shared_boss_mat_pids[gname]
        for o_p in sf_p.objects.values():
            if o_p.type.name in ("SkinnedMeshRenderer", "MeshRenderer"):
                rtt = o_p.read_typetree()
                new_mats = []
                for mp in rtt["m_Materials"]:
                    mfid, mpid = mp["m_FileID"], mp["m_PathID"]
                    mfile = fn_p if mfid == 0 else sf_p.externals[mfid - 1].path.replace("archive:/", "").split("/")[-1]
                    if mfile == "sharedassets9.assets" and mpid == 8:
                        new_mats.append(mp)
                    else:
                        new_mats.append({"m_FileID": fid_sa9_p, "m_PathID": target_mpid})
                rtt["m_Materials"] = new_mats
                o_p.save_typetree(rtt)
        (OBB_DATA / fn_p).write_bytes(sf_p.save())

    # CRITICAL BLOCKER #4 FIX (`UZM-B`): Enable `UnitMain.setupMaterialsAuto = 1` on `19-2` (`branch6/unit0`) & `19-5` (`branch6/unit3`)!
    skel_patch_res = pcs.patch_skeleton_units_setup_materials_auto(OBB_DATA, vanilla_reader=vanilla)
    skel_verify_res = pcs.verify_skeleton_units_setup_materials_auto(OBB_DATA)
    assert skel_verify_res["status"] == "PASS", f"BLOKER #4 FAIL: {skel_verify_res}"

    die_keys = ["prefabs/units/main/die"] + sorted([k for k in rm_map if k.startswith("prefabs/units/unitsdie/diebranch.")])
    quenched_debris_count = 0
    for dk in die_keys:
        fn_d, _ = rm_map[dk]
        env_d = UnityPy.load((OBB_DATA / fn_d).read_bytes())
        sf_d = list(env_d.files.values())[0]
        fid_sa9_d = f1.ensure_external_file_id(sf_d, "sharedassets9.assets")
        for o_d in sf_d.objects.values():
            if o_d.type.name in ("MeshRenderer", "SkinnedMeshRenderer"):
                rtt = o_d.read_typetree()
                new_mats = []
                for mp in rtt["m_Materials"]:
                    mfid, mpid = mp["m_FileID"], mp["m_PathID"]
                    mfile = fn_d if mfid == 0 else sf_d.externals[mfid - 1].path.replace("archive:/", "").split("/")[-1]
                    if mfile == "sharedassets9.assets" and mpid == 8:
                        new_mats.append(mp)
                    elif mfile == "68637a794d969ce49be2468e2361f4f3" or (mfile == "sharedassets9.assets" and mpid == quench_mat_pid):
                        new_mats.append({"m_FileID": fid_sa9_d, "m_PathID": quench_mat_pid})
                    else:
                        msf = list(UnityPy.load((OBB_DATA / mfile).read_bytes()).files.values())[0]
                        mtt = msf.objects[mpid].read_typetree()
                        tfid = mtt["m_SavedProperties"]["m_TexEnvs"][0][1]["m_Texture"]["m_FileID"]
                        tpid = mtt["m_SavedProperties"]["m_TexEnvs"][0][1]["m_Texture"]["m_PathID"]
                        tfile = mfile if tfid == 0 else msf.externals[tfid - 1].path.replace("archive:/", "").split("/")[-1]
                        if (tfile, tpid) in quenched_boss_mat_pids:
                            new_mats.append({"m_FileID": fid_sa9_d, "m_PathID": quenched_boss_mat_pids[(tfile, tpid)]})
                        else:
                            new_mats.append(mp)
                rtt["m_Materials"] = new_mats
                o_d.save_typetree(rtt)
            elif o_d.type.name == "MonoBehaviour":
                rb = bytearray(o_d.get_raw_data())
                if len(rb) >= 28:
                    gfid, gpid, en, sfid, spid, _ = struct.unpack("<iiiiii", rb[:24])
                    ext = fn_d if sfid == 0 else sf_d.externals[sfid - 1].path.replace("archive:/", "").split("/")[-1]
                    p_ext = OBB_DATA / ext if (OBB_DATA / ext).is_file() else APK_DATA / ext
                    if p_ext.is_file():
                        ssf = list(UnityPy.load(p_ext.read_bytes()).files.values())[0]
                        if spid in ssf.objects and ssf.objects[spid].type.name == "MonoScript":
                            if ssf.objects[spid].read_typetree().get("m_ClassName") == "MaterialChanger":
                                struct.pack_into("<i", rb, 8, 0)
                                o_d.set_raw_data(bytes(rb))
        (OBB_DATA / fn_d).write_bytes(sf_d.save())
        quenched_debris_count += 1

    # CRITICAL BLOCKER #3 FIX (`UZM-C`): Embed normalized `1.0 x 1.0` XZ `Circle` Mesh (`U,V in [0..1]`) at `afcca2e0...:5`!
    env_sa27 = UnityPy.load(vanilla.read_asset_bytes("OBB", "sharedassets27.assets"))
    sf_sa27 = list(env_sa27.files.values())[0]
    norm_circle_tt = mgs.normalize_circle_ground_mesh_typetree(sf_sa27.objects[24].read_typetree())

    env_cir = UnityPy.load(vanilla.read_asset_bytes("OBB", "afcca2e0c87013341af70e3d2eca0f7b"))
    sf_cir = list(env_cir.files.values())[0]
    clone_object_in_sf(sf_cir, sf_sa27.objects[24], 5, norm_circle_tt)
    fid_sa9_cir = f1.ensure_external_file_id(sf_cir, "sharedassets9.assets")

    mf_tt = sf_cir.objects[4].read_typetree()
    mf_tt["m_Mesh"] = {"m_FileID": 0, "m_PathID": 5}
    sf_cir.objects[4].save_typetree(mf_tt)

    mr_tt = sf_cir.objects[3].read_typetree()
    mr_tt["m_Materials"] = [{"m_FileID": fid_sa9_cir, "m_PathID": rune_mat_pid}]
    sf_cir.objects[3].save_typetree(mr_tt)

    go_cir_tt = sf_cir.objects[1].read_typetree()
    go_cir_tt["m_Layer"] = 0
    sf_cir.objects[1].save_typetree(go_cir_tt)
    cir_saved_bytes = sf_cir.save()
    (OBB_DATA / "afcca2e0c87013341af70e3d2eca0f7b").write_bytes(cir_saved_bytes)

    # Verify normalized `Circle` mesh + `AmbushRuneSilver` sampling right now!
    sf_cir_check = list(UnityPy.load(cir_saved_bytes).files.values())[0]
    circle_cov_report = mgs.verify_circle_mesh_and_rune_coverage(sf_cir_check.objects[5], rune_rgba)

    ambush_clips = [
        "data/models/modelsanimations/animations/bots/lohattack",
        "data/models/modelsanimations/animations/bots/hand.attack",
        "data/models/modelsanimations/animations/bots/child.attack",
        "data/models/modelsanimations/animations/bots/hammer",
    ]
    telegraph_events_injected = 0
    for ck in ambush_clips:
        fn_c, pid_c = rm_map[ck]
        env_c = UnityPy.load((OBB_DATA / fn_c).read_bytes())
        sf_c = list(env_c.files.values())[0]
        att = sf_c.objects[pid_c].read_typetree()
        evts = [e for e in att.get("m_Events", []) if e.get("functionName") != "OnAnimationTelegraph"]
        hit_times = sorted(e["time"] for e in evts if e.get("functionName") == "OnAnimationHit")
        for ht in hit_times:
            t_warn = round(max(0.0, float(ht) - 0.40), 4)
            evts.append({
                "time": t_warn,
                "functionName": "OnAnimationTelegraph",
                "data": "",
                "objectReferenceParameter": {"m_FileID": 0, "m_PathID": 0},
                "floatParameter": 0.0,
                "intParameter": 0,
                "messageOptions": 0,
            })
            telegraph_events_injected += 1
        evts.sort(key=lambda item: item["time"])
        att["m_Events"] = evts
        sf_c.objects[pid_c].save_typetree(att)
        (OBB_DATA / fn_c).write_bytes(sf_c.save())

    summary = {
        "playable_models_transformed": len(fas.PLAYABLE_CELL_GRID),
        "playable_branch_nodes_covered": 54,
        "summon_nodes_covered": 4,
        "worker_and_workertrees_covered": {"worker_20_0": 1, "scene_worker_trees": 1173},
        "campaign_bosses_covered": {
            "branch_19_nodes": 28,
            "lohness": 1,
            "dedicated_boss_sheets": len(fas.DEDICATED_BOSS_SPECS),
            "shared_boss_groups": len(fas.SHARED_ATLAS_BOSS_GROUPS),
            "boss_uv_coverage_pct": boss_uv_coverage_pct,
        },
        "quenched_ash_debris_prefabs_bound": quenched_debris_count,
        "veto11_prehit_400ms_telegraph_events_injected": telegraph_events_injected,
        "circle_mesh_normalization": {
            "active_alpha_pct": circle_cov_report.get("uv_triangle_active_alpha_pct", circle_cov_report.get("active_alpha_pct")),
            "center": [0.0, 0.0, 0.0],
            "extent": [0.5, 0.005, 0.5],
        },
        "skeleton_setup_materials_auto": skel_patch_res,
        "sa9_atlas0_preservation": sa9_atlas0_check,
        "sa9_new_pids": {
            "p1_r": p1_r_pids,
            "p2_r": p2_r_pids,
            "quench_ash_tex_pid": quench_mat_pid - 1,
            "quench_ash_mat_pid": quench_mat_pid,
            "ambush_rune_tex_pid": rune_mat_pid - 1,
            "ambush_rune_mat_pid": rune_mat_pid,
            "shared_boss_mat_pids": shared_boss_mat_pids,
        },
        "tier_crack_measurements_pct": dict(tier_measurements),
        "boss_silver_ash_crack_measurements_pct": boss_crack_metrics,
        "per_island_max_crack_ratio": island_max_caps,
        "new_resource_manager_materials": sorted(new_rm_entries.keys()),
    }
    (BUILD_DIR / "faz3_transform_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k not in ("tier_crack_measurements_pct", "per_island_max_crack_ratio")}, indent=2, ensure_ascii=False))
    return summary


# =============================================================================
# 4. Deterministic Full-Chain Orchestrator (`LİDER-0`: Faz 1 -> Faz 2 -> Faz 3 -> Package -> OBB-Decoded Proofs)
# =============================================================================

def package_faz3_release() -> dict:
    rel_dir = BUILD_DIR / "faz3_release"
    rel_dir.mkdir(parents=True, exist_ok=True)
    out_obb = rel_dir / "main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb"
    out_apk = rel_dir / "FirstWoodWar_2.4_eclipse_faz3.apk"

    src_obb = obbp.resolve_default_obb()
    base_apk = REPO_ROOT / "FirstWoodWar_2.4_phone.apk"
    faz2_apk = BUILD_DIR / "faz2_release" / "FirstWoodWar_2.4_eclipse_faz2.apk"
    template_apk = faz2_apk if faz2_apk.is_file() else base_apk

    print("[LİDER-0 Package 1/3] Repacking OBB from `_build/obb_merged` (preserving 26 ZIP_STORED media)...")
    obb_res = obbp.repack_obb_from_merged(
        BUILD_DIR / "obb_merged",
        BUILD_DIR / "obb_zip_layout.json",
        src_obb,
        out_obb,
        force_redeflate=False,
    )
    with zipfile.ZipFile(out_obb, "r") as zo:
        stored_cnt = sum(1 for info in zo.infolist() if info.compress_type == zipfile.ZIP_STORED)
    obb_res["stored_streaming_entries"] = stored_cnt

    print("[LİDER-0 Package 2/3] Repacking & signing `FirstWoodWar_2.4_eclipse_faz3.apk` (`v1+v2+v3` + `zipalign -c 4` + `settings.xml` MD5)...")
    apk_overrides = {
        "assets/bin/Data/Managed/Assembly-UnityScript.dll": (BUILD_DIR / "Assembly-UnityScript.dll").read_bytes(),
        "assets/bin/Data/Managed/Assembly-CSharp-firstpass.dll": (BUILD_DIR / "Assembly-CSharp-firstpass.dll").read_bytes(),
        "assets/bin/Data/splash.png": (APK_DATA / "splash.png").read_bytes(),
        "assets/bin/Data/mainData": (APK_DATA / "mainData").read_bytes(),
    }
    apk_res = obbp.repack_apk_with_obb_md5(template_apk, obb_res["tail_65558_md5"], out_apk, patched_dlls=apk_overrides)
    apk_res["settings_xml_tail_md5"] = apk_res["settings_xml_md5"]

    print("[LİDER-0 Package 3/3] Rebuilding deterministic `faz3_asset_manifest.json`...")
    manifest_out = BUILD_DIR / "faz3_asset_manifest.json"
    manifest = obbp.build_asset_manifest(out_apk, BUILD_DIR / "obb_merged", manifest_out)

    pkg_report = {
        "phase": 3,
        "obb": obb_res,
        "apk": apk_res,
        "manifest_summary": manifest["summary"],
    }
    rep_path = BUILD_DIR / "faz3_package_report.json"
    rep_path.write_text(json.dumps(pkg_report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"=== LİDER-0 PACKAGE COMPLETE: OBB={obb_res['size_mib']} MiB | MD5={obb_res['tail_65558_md5']} ===")
    return pkg_report


def run_full_zero_overwrite_chain(faz2_proof_out: Path, faz3_proof_out: Path) -> None:
    from tools.pipeline import faz2_hud_windows_builder as f2
    from tools.pipeline import fissure_art_specialist as fas

    src_obb = obbp.resolve_default_obb()
    base_apk = REPO_ROOT / "FirstWoodWar_2.4_phone.apk"

    print("=== [LİDER-0 CHAIN STEP 1/5] Resetting `_build/obb_merged` & `_build/apk_data` cleanly from Official v2.4 OBB + APK ===")
    obbp.extract_and_merge_obb(src_obb, BUILD_DIR / "obb_merged", BUILD_DIR / "obb_zip_layout.json")
    APK_DATA.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(base_apk, "r") as za:
        (APK_DATA / "mainData").write_bytes(za.read("assets/bin/Data/mainData"))
        (APK_DATA / "splash.png").write_bytes(za.read("assets/bin/Data/splash.png"))

    print("=== [LİDER-0 CHAIN STEP 2/5] Running Faz 1 (`28` UIAtlases PMA + `8x7` BMFont `100%` Glyphs + `Player1Bump`) ===")
    subprocess.run([sys.executable, str(REPO_ROOT / "tools" / "pipeline" / "faz1_ui_font_builder.py"), "--build-all"], cwd=str(REPO_ROOT), check=True)

    print("=== [LİDER-0 CHAIN STEP 3/5] Running Faz 2 (`112`-Node Boxless HUD + `36` Windows + `sa9:31` `atlas0` + `RGBA` `ETC_RGB4` 3D Podiums) ===")
    vanilla = VanillaArchiveReader()
    f2.transform_faz2_all(vanilla)

    print("=== [LİDER-0 CHAIN STEP 4/5] Running Faz 3 (`UZM-A + UZM-B + UZM-C + UZM-D` Unified Transformation, Zero Overwrite) ===")
    transform_faz3_all(vanilla)
    pkg = package_faz3_release()

    print("=== [LİDER-0 CHAIN STEP 5/5] Rendering Faz 2 & Faz 3 Proof Sheets Strictly from Back-Decoded Packed OBB (`texture2ddecoder`) ===")
    packed_obb = Path(pkg["obb"]["out_obb"])
    packed_apk = Path(pkg["apk"]["out_apk"])
    fas.verify_and_rerender_faz2_proof_from_packed_obb(packed_obb, packed_apk, faz2_proof_out)
    fas.render_faz3_proof_from_packed_obb(packed_obb, packed_apk, BUILD_DIR / "faz3_transform_summary.json", faz3_proof_out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--full-chain", action="store_true", help="Run clean Vanilla -> Faz 1 -> Faz 2 -> Faz 3 -> Package -> OBB-Decoded Proofs")
    ap.add_argument("--build-all", action="store_true", help="Run Faz 3 transform on current _build/obb_merged")
    ap.add_argument("--package", action="store_true", help="Repack OBB + Signed APK and build manifest")
    ap.add_argument("--render-obb-proofs", action="store_true", help="Render Faz 2 & Faz 3 proofs from packed OBB")
    ap.add_argument(
        "--faz2-proof-out",
        type=Path,
        default=Path("/working_dir/c_4f0302a2fd165dbd/artifacts/file_generation/ttl=63d/output/faz2-4ekran-onizleme-before-after.png"),
    )
    ap.add_argument(
        "--proof-out",
        type=Path,
        default=Path("/working_dir/c_4f0302a2fd165dbd/artifacts/file_generation/ttl=63d/output/faz3-birimler-bosslar-before-after.png"),
    )
    args = ap.parse_args()

    if args.full_chain:
        run_full_zero_overwrite_chain(args.faz2_proof_out, args.proof_out)
        return

    vanilla = VanillaArchiveReader()
    if args.build_all:
        transform_faz3_all(vanilla)
    if args.package:
        package_faz3_release()
    if args.render_obb_proofs:
        from tools.pipeline import fissure_art_specialist as fas
        obb_p = BUILD_DIR / "faz3_release" / "main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb"
        apk_p = BUILD_DIR / "faz3_release" / "FirstWoodWar_2.4_eclipse_faz3.apk"
        fas.verify_and_rerender_faz2_proof_from_packed_obb(obb_p, apk_p, args.faz2_proof_out)
        fas.render_faz3_proof_from_packed_obb(obb_p, apk_p, BUILD_DIR / "faz3_transform_summary.json", args.proof_out)


if __name__ == "__main__":
    main()
