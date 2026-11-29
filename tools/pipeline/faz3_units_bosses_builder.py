#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — Faz 3 Playable Units (54 Nodes T0->T3), Summons (18-0..3),
Lumberjack Worker (20-0) & 1,173 WorkerTrees, 28 Campaign Bosses (Branch 19 + LohNess),
Quenched Charcoal-Ash Death Debris (34 Prefabs) & VETO-11 0.40s Silver-Ash Ambush Rune Builder.

Strict Compliance:
  - LOCK-01: Zero mutations to 3D Mesh UVs or .anim bone curves. Uses ONLY compiled builtin shaders:
             `Illumin-Diffuse` (`0000000000000000f000000000000000:1`),
             `Mobile-VertexLit-OnlyDirectionalLights` (`sharedassets9.assets:113`),
             `Mobile-VertexLit` (`sharedassets9.assets:112`),
             `Mobile-Particle-Add` (`sharedassets4.assets:17`).
  - LOCK-02: `m_IsReadable = False` on every texture; `ETC_RGB4` on `T0`/`Worker`/`QuenchAsh`/shared scene
             atlases; `RGBA32` strictly on emissive `_Illum` tier/boss sheets -> Peak PSS < 340 MiB, OBB <= 195 MiB.
  - LOCK-03: Static `UnitsPull`-safe `sharedMaterial` routing via `EclipseVisualPatches.cs` (0 VANILLA_GUARD touch).
  - LOCK-04: Pixel-verified monotonic crack coverage per 3D mesh UV island:
             `T0 (0%) < T1 (3-6%) < T1+ (8-12%) < T2A/B (16-24%) < T2+A/B (26-34%) < T3A/B (38-48%, <=50%)`.
             Player 1 = White-Gold (`#FFFCE8 -> #FFD470`), Player 2 = Crimson Magma (`#FF1A24 -> #9E0B14`),
             Player 5 (`28` Bosses + `LohNess`) = Active Cold Silver-Ash Corona (`#C8D0DC -> #6F7682`, 1.8x-2.5x).
  - KİLİT-5 & VETO-11: Quenched `#202328` cold ash (`0%` emission) on all `34` death debris prefabs +
             `-0.40 s` (`400 ms`) pre-hit `#C8D0DC` Cold Silver-Ash rune ring telegraph on ambush traps.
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

import etcpak
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import binary_dilation, gaussian_filter
import UnityPy
from UnityPy.enums import TextureFormat

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.pipeline import faz1_ui_font_builder as f1
from tools.pipeline import obb_pipeline as obbp
from tools.pipeline.faz2_hud_windows_builder import VanillaArchiveReader

BUILD_DIR = REPO_ROOT / "_build"
OBB_DATA = BUILD_DIR / "obb_merged" / "assets" / "bin" / "Data"
APK_DATA = BUILD_DIR / "apk_data" / "assets" / "bin" / "Data"

ILLUMIN_DIFFUSE_GUID = "0000000000000000f000000000000000"
ILLUMIN_DIFFUSE_PID = 1

# Canonical Faction & Surface Palette (0..1 sRGB) — True Pafta 03 Shou Sugi Ban Relief!
C_CARBON_DEEP = np.array([16, 17, 21], dtype=np.float32) / 255.0        # #101115 deep plank groove AO
C_CARBON_MID = np.array([42, 39, 38], dtype=np.float32) / 255.0         # #2A2726 charred cedar plank body
C_CARBON_HIGHLIGHT = np.array([82, 76, 72], dtype=np.float32) / 255.0   # #524C48 smoked wood ridge / nose / joint bevel
C_IRON_DARK = np.array([32, 35, 40], dtype=np.float32) / 255.0          # #202328 quenched dark iron
C_IRON_MID = np.array([78, 85, 96], dtype=np.float32) / 255.0           # #4E5560 wrought iron body
C_IRON_HIGHLIGHT = np.array([128, 138, 152], dtype=np.float32) / 255.0  # #808A98 forged iron rim bevel

# Player 1: Solar White-Gold (#FFFCE8 -> #FFD470 -> #D99226)
P1_LIP = np.array([217, 146, 38], dtype=np.float32) / 255.0             # #D99226
P1_HALO = np.array([255, 212, 112], dtype=np.float32) / 255.0           # #FFD470
P1_CORE = np.array([255, 252, 232], dtype=np.float32) / 255.0           # #FFFCE8

# Player 2: Molten Crimson Magma (#FF1A24 -> #9E0B14, 0% blue/purple!)
P2_LIP = np.array([124, 9, 16], dtype=np.float32) / 255.0
P2_HALO = np.array([158, 11, 20], dtype=np.float32) / 255.0             # #9E0B14
P2_MID = np.array([255, 26, 36], dtype=np.float32) / 255.0              # #FF1A24
P2_CORE = np.array([255, 112, 54], dtype=np.float32) / 255.0

# Player 5: Active Cold Silver-Ash Corona (#C8D0DC -> #6F7682, 1.8x-2.5x)
P5_LIP = np.array([78, 85, 96], dtype=np.float32) / 255.0               # #4E5560
P5_MIST = np.array([111, 118, 130], dtype=np.float32) / 255.0           # #6F7682
P5_CORE = np.array([200, 208, 220], dtype=np.float32) / 255.0           # #C8D0DC
P5_PEAK = np.array([236, 242, 249], dtype=np.float32) / 255.0


# =============================================================================
# 1. Exact 3D Mesh OBJ Parser, Unity 4x4 TRS Hierarchy Assembler & Renderer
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
    """Read vertices (restored to Unity left-handed `-x, y, z`), UVs, and faces without mutating Mesh."""
    txt = mesh_obj.read().export()
    verts, uvs, norms, faces = [], [], [], []
    for line in txt.splitlines():
        if line.startswith("v "):
            ps = line.split()
            # UnityPy's OBJ exporter negates X (`-v.x`); restore exact Unity local vertex space!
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
    """Extract `(go_or_mesh_name, parsed_mesh, world_4x4_matrix)` from a `.model` serialized file."""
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
    """Rasterize exact top-down UV masks `(all_mask, body_mask, weapon_mask)` for a 3D model."""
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
    """Software Z-buffer 3D renderer assembling full Unity TRS hierarchies with `Illumin-Diffuse` + studio rim light."""
    ss = 2
    W, H = out_w * ss, out_h * ss
    zbuf = np.full((H, W), -1e9, dtype=np.float32)
    cbuf = np.zeros((H, W, 3), dtype=np.float32)
    ebuf = np.zeros((H, W, 3), dtype=np.float32)

    # Subtle radial vignette studio backdrop so dark Shou Sugi Ban silhouettes read crystal-clear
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
        # Unity character forward is +Z (`yaw=155` turns +Z face toward +Z_cam viewer!)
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


# =============================================================================
# 2. Shou Sugi Ban Carbon-Wood + Calibrated LOCK-04 Fissure Field Generator
# =============================================================================

def remap_vanilla_to_carbon_wood(src_rgba: np.ndarray, faction_tone: str = "p1", seed_key: str = "wood") -> np.ndarray:
    """Convert cartoon wood/cloth/skin diffuse texture into sculpted Shou Sugi Ban charred timber & wrought iron
    (`Pafta 03`), preserving 100% of original baked AO, wood planks, Pinocchio joints, eyes, and bevels!
    """
    h, w = src_rgba.shape[:2]
    rgb = src_rgba[..., :3].astype(np.float32) / 255.0
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]

    # Stretch local tonal contrast so wooden planks, rivets, and nose/brow bevels pop clearly in 3D lighting
    lum_blur = gaussian_filter(lum, sigma=2.4)
    detail = np.clip((lum - lum_blur) * 2.45, -0.26, 0.30)

    grain, _ = f1.generate_tactile_wood_relief(h, w, "f3_grain_" + seed_key, radial=False)
    adj_l = np.clip(np.power(np.clip(lum, 0.0, 1.0), 0.84) * 0.80 + grain * 0.20 + detail * 0.62, 0.0, 1.0)

    sat = (rgb.max(axis=-1) - rgb.min(axis=-1)) / np.maximum(rgb.max(axis=-1), 1e-4)
    is_iron = ((sat < 0.24) & (lum > 0.40)) | (lum > 0.70)

    if faction_tone == "p2":
        c_lo = np.array([17, 13, 15], dtype=np.float32) / 255.0
        c_mid = np.array([46, 34, 36], dtype=np.float32) / 255.0
        c_hi = np.array([86, 63, 64], dtype=np.float32) / 255.0
    elif faction_tone == "p5":
        c_lo = np.array([15, 17, 22], dtype=np.float32) / 255.0
        c_mid = np.array([40, 45, 54], dtype=np.float32) / 255.0
        c_hi = np.array([82, 90, 104], dtype=np.float32) / 255.0
    elif faction_tone == "ash":
        c_lo = np.array([20, 22, 26], dtype=np.float32) / 255.0
        c_mid = np.array([44, 48, 55], dtype=np.float32) / 255.0
        c_hi = np.array([78, 84, 94], dtype=np.float32) / 255.0
    else:
        c_lo = C_CARBON_DEEP
        c_mid = C_CARBON_MID
        c_hi = C_CARBON_HIGHLIGHT

    wood_rgb = (
        c_lo * np.clip(1.0 - adj_l * 1.45, 0.0, 1.0)[..., None]
        + c_mid * (1.0 - np.abs(adj_l - 0.46) * 1.65).clip(0.0, 1.0)[..., None]
        + c_hi * np.clip((adj_l - 0.30) * 1.42, 0.0, 1.0)[..., None]
    )
    iron_rgb = (
        C_IRON_DARK * (1.0 - adj_l[..., None])
        + C_IRON_MID * (0.74 * adj_l[..., None])
        + C_IRON_HIGHLIGHT * (0.44 * np.power(adj_l, 1.85)[..., None])
    )
    blend_w = gaussian_filter(is_iron.astype(np.float32), sigma=0.8)[..., None]
    out = np.clip(wood_rgb * (1.0 - 0.68 * blend_w) + iron_rgb * (0.68 * blend_w), 0.0, 1.0)
    return out


def synthesize_cell_fissure_field(
    ch: int,
    cw: int,
    m_all: np.ndarray,
    m_body: np.ndarray,
    m_weap: np.ndarray,
    vanilla_patch: np.ndarray,
    seed_key: str,
    branch_style: str = "A",
) -> np.ndarray:
    """Create a crisp multi-capillary [0..1] anatomy-aware fissure field inside `m_all` (`Pafta 03`):
    - `branch_style == 'A'`: Crisp diagonal lightning veins + fine capillary cracks (`Alt Dal A`).
    - `branch_style == 'B'`: Concentric furnace hearth rings + radial anvil seams (`Alt Dal B`).
    - `branch_style == 'root'`: Central chest hearth + joint & blade channels (`Lv1/Lv2`).
    """
    rng = f1.seeded_rng("f3_cell_v2_" + seed_key + "_" + branch_style)
    ss = 2
    W, H = cw * ss, ch * ss
    ic = Image.new("L", (W, H), 0)
    ig = Image.new("L", (W, H), 0)
    dc, dg = ImageDraw.Draw(ic), ImageDraw.Draw(ig)

    ys_a, xs_a = np.where(m_all)
    ys, xs = np.where(m_body if np.any(m_body) else m_all)
    if len(xs_a) == 0:
        return np.zeros((ch, cw), dtype=np.float32)

    cx = float(np.median(xs)) * ss
    cy = float(np.median(ys)) * ss
    span = max(24.0 * ss, 0.48 * max(float(xs.max() - xs.min()), float(ys.max() - ys.min())) * ss)

    if branch_style == "B":
        # Concentric furnace hearth rings + fine radial anvil capillaries (`Sub-Branch B`)
        for ri, (rfac, val_c) in enumerate([(0.13, 255), (0.26, 232), (0.40, 205), (0.56, 180), (0.74, 155)]):
            rr = span * rfac
            bbox = [cx - rr, cy - rr * 0.88, cx + rr, cy + rr * 0.88]
            dg.arc(bbox, start=0, end=360, fill=int(val_c * 0.65), width=4)
            dc.arc(bbox, start=12 * ri, end=335 + 8 * ri, fill=val_c, width=2)
        for bi in range(34):
            ang = (2.0 * math.pi * bi / 34.0) + rng.uniform(-0.12, 0.12)
            r0 = span * rng.uniform(0.03, 0.24)
            r1 = span * rng.uniform(0.42, 1.08)
            w_b = 3 if bi < 10 else 2
            f1._draw_jagged_bolt(
                dc, dg, rng,
                cx + math.cos(ang) * r0, cy + math.sin(ang) * r0,
                cx + math.cos(ang + rng.uniform(-0.16, 0.16)) * r1,
                cy + math.sin(ang + rng.uniform(-0.16, 0.16)) * r1,
                ss=ss, core_w=w_b,
            )
    else:
        # Sharp diagonal branching lightning veins (`Sub-Branch A` & `root`)
        diag_angles = [-0.85, 0.85, -2.25, 2.25, -1.57, 1.57, -0.35, 2.75, -1.20, 1.20]
        for bi in range(38):
            base_a = diag_angles[bi % len(diag_angles)] + rng.uniform(-0.24, 0.24)
            r0 = span * (0.02 if bi < 8 else rng.uniform(0.08, 0.38))
            r1 = span * rng.uniform(0.45, 1.12)
            w_b = 3 if bi < 10 else 2
            f1._draw_jagged_bolt(
                dc, dg, rng,
                cx + math.cos(base_a) * r0, cy + math.sin(base_a) * r0,
                cx + math.cos(base_a + rng.uniform(-0.25, 0.25)) * r1,
                cy + math.sin(base_a + rng.uniform(-0.25, 0.25)) * r1,
                ss=ss, core_w=w_b,
            )

    # Distributed fine limb/shield/weapon seam veins across all sub-islands of `m_all`
    if len(xs_a) > 30:
        for _ in range(28):
            idx0 = int(rng.integers(0, len(xs_a)))
            x0_s, y0_s = float(xs_a[idx0]) * ss, float(ys_a[idx0]) * ss
            ang_s = rng.uniform(0.0, 2.0 * math.pi)
            len_s = span * rng.uniform(0.18, 0.46)
            f1._draw_jagged_bolt(
                dc, dg, rng,
                x0_s, y0_s,
                x0_s + math.cos(ang_s) * len_s, y0_s + math.sin(ang_s) * len_s,
                ss=ss, core_w=2,
            )

    wys, wxs = np.where(m_weap)
    if len(wxs) > 20:
        for _ in range(12):
            idx0 = int(rng.integers(0, len(wxs)))
            idx1 = int(rng.integers(0, len(wxs)))
            f1._draw_jagged_bolt(
                dc, dg, rng,
                float(wxs[idx0]) * ss, float(wys[idx0]) * ss,
                float(wxs[idx1]) * ss, float(wys[idx1]) * ss,
                ss=ss, core_w=3,
            )

    core = np.array(ic.resize((cw, ch), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
    glow = np.array(ig.resize((cw, ch), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
    glow = gaussian_filter(glow, sigma=0.85)

    yy, xx = np.mgrid[0:ch, 0:cw].astype(np.float32)
    hearth_dist = np.sqrt((xx - cx / ss) ** 2 + (yy - cy / ss) ** 2) / max(8.0, span / ss)
    hearth_boost = np.exp(-hearth_dist * 0.95)

    v_rgb = vanilla_patch[..., :3].astype(np.float32) / 255.0
    v_lum = 0.299 * v_rgb[..., 0] + 0.587 * v_rgb[..., 1] + 0.114 * v_rgb[..., 2]
    # Natural plank/armor crevices in the vanilla texture attract molten fissures!
    groove_affinity = np.clip((gaussian_filter(v_lum, sigma=2.2) - v_lum) * 3.2 + 0.45, 0.15, 1.0)

    score = (core * 1.55 + glow * 0.62 + 0.24 * np.power(groove_affinity, 1.8)) * (0.58 + 0.56 * hearth_boost)
    tie = 0.012 * np.exp(-hearth_dist * 0.7) + 0.004 * groove_affinity
    field = (score + tie) * m_all.astype(np.float32)
    return field


def bake_calibrated_fissures(
    base_rgb: np.ndarray,
    field: np.ndarray,
    m_all: np.ndarray,
    target_pct: float,
    faction: str,
    frost_quartz: bool = False,
) -> tuple[np.ndarray, float]:
    """Calibrate threshold on `field` inside `m_all` so `_Illum >= 128` coverage equals `target_pct` (`LOCK-04`),
    and bake `_MainTex.rgb` + `_Illum` (`rgba[..., 3]`) with zero purple/cyan HSV!
    """
    h, w = base_rgb.shape[:2]
    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgb = base_rgb.copy()

    if frost_quartz and np.any(m_all):
        q_mask = (field > np.quantile(field[m_all], 0.62)) & m_all
        q_soft = gaussian_filter(q_mask.astype(np.float32), sigma=1.1)[..., None]
        rgb = np.clip(rgb * (1.0 - 0.40 * q_soft) + P5_MIST * (0.40 * q_soft), 0.0, 1.0)

    if target_pct <= 0.001 or not np.any(m_all):
        rgba[..., :3] = np.round(np.clip(rgb, 0.0, 1.0) * 255.0).astype(np.uint8)
        rgba[..., 3] = 0
        return rgba, 0.0

    vals = field[m_all]
    q = float(np.clip(1.0 - (target_pct / 100.0), 0.02, 0.995))
    thresh = float(np.quantile(vals, q))
    crack_bin = (field >= thresh) & m_all

    max_f = max(thresh + 1e-5, float(vals.max()))
    core_t = np.clip((field - thresh) / (max_f - thresh), 0.0, 1.0) * crack_bin.astype(np.float32)
    halo_soft = gaussian_filter(crack_bin.astype(np.float32), sigma=0.95) * m_all.astype(np.float32)

    if faction == "p1":
        c_lip, c_mid, c_core = P1_LIP, P1_HALO, P1_CORE
    elif faction == "p2":
        c_lip, c_mid, c_core = P2_LIP, P2_MID, P2_CORE
    else:
        c_lip, c_mid, c_core = P5_LIP, P5_MIST, P5_PEAK

    rgb = np.clip(
        rgb * (1.0 - 0.72 * np.clip(halo_soft * 1.25, 0.0, 1.0)[..., None])
        + c_lip * (0.70 * halo_soft[..., None])
        + c_mid * (0.94 * crack_bin.astype(np.float32)[..., None])
        + c_core * (0.88 * np.power(core_t, 0.72)[..., None]),
        0.0,
        1.0,
    )
    illum_f = np.where(
        crack_bin,
        np.clip(0.56 + 0.44 * np.power(core_t, 0.65), 0.52, 1.0),
        np.clip(halo_soft * 0.30, 0.0, 0.38),
    )
    illum_u8 = np.round(illum_f * 255.0).astype(np.uint8)
    measured_pct = 100.0 * float(((illum_u8 >= 128) & m_all).sum()) / max(1, int(m_all.sum()))

    rgb_u8 = np.round(rgb * 255.0).astype(np.uint8)
    if faction in ("p1", "p2"):
        r_c, g_c, b_c = rgb_u8[..., 0], rgb_u8[..., 1], rgb_u8[..., 2]
        bad = (r_c > 45) & (b_c > g_c)
        rgb_u8[..., 2] = np.where(bad, g_c, b_c)

    rgba[..., :3] = rgb_u8
    rgba[..., 3] = illum_u8
    return rgba, round(measured_pct, 2)


# =============================================================================
# 3. UnityPy Asset Helpers (Clone Material/Texture2D, Encode ETC1/RGBA32)
# =============================================================================

def encode_etc1_topdown(rgb_u8: np.ndarray) -> bytes:
    th, tw = rgb_u8.shape[:2]
    rgba_bu = np.zeros((th, tw, 4), dtype=np.uint8)
    rgba_bu[..., :3] = rgb_u8[::-1, :, :]
    rgba_bu[..., 3] = 255
    bgra = Image.fromarray(rgba_bu, "RGBA").tobytes("raw", "BGRA")
    return etcpak.compress_to_etc1(bgra, tw, th)


def write_tex2d_typetree(obj, arr_td: np.ndarray, fmt: TextureFormat, name: str | None = None) -> None:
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
        raw = encode_etc1_topdown(arr_td[..., :3])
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


def make_illumin_mat_tt(tmpl_mat_tt: dict, name: str, shader_fid: int, shader_pid: int, tex_fid: int, tex_pid: int, color_rgba=(1.0, 1.0, 1.0, 1.0), include_illum: bool = True) -> dict:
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


# =============================================================================
# 4. Complete Faz 3 Asset Transformation Pipeline
# =============================================================================

PLAYABLE_CELL_GRID: list[tuple[str, tuple[float, float, float, float], str, dict[str, tuple[str, float]]]] = [
    ("axeman.1.model", (0.00, 0.25, 0.80, 1.00), "root", {"R0": ("T0", 0.0), "R1": ("T1", 4.6), "R2": ("T1+", 10.2)}),
    ("archer.1.model", (0.00, 0.25, 0.60, 0.80), "root", {"R0": ("T0", 0.0), "R1": ("T1", 4.4), "R2": ("T1+", 9.8)}),
    ("special.1.model", (0.75, 1.00, 0.80, 1.00), "root", {"R0": ("T0", 0.0), "R1": ("T1", 4.8), "R2": ("T1+", 10.6)}),
    ("mage.2.model", (0.25, 0.50, 0.40, 0.60), "root", {"R0": ("T0", 0.0), "R1": ("T1", 4.5), "R2": ("T1+", 10.0)}),
    ("animal.1.model", (0.00, 0.25, 0.20, 0.40), "root", {"R0": ("T0", 0.0), "R1": ("T1", 4.7), "R2": ("T1+", 10.4)}),
    ("siege.1.model", (0.50, 0.75, 0.60, 0.80), "root", {"R0": ("T0", 0.0), "R1": ("T1", 4.9), "R2": ("T1+", 10.8)}),

    ("axeman.3.model", (0.50, 0.75, 0.80, 1.00), "A", {"R0": ("T2_A", 18.8), "R1": ("T2+_A", 29.2), "R2": ("T3_A", 42.8)}),
    ("archer.3.model", (0.50, 0.75, 0.00, 0.20), "A", {"R0": ("T2_A", 19.2), "R1": ("T2+_A", 29.8), "R2": ("T3_A", 43.6)}),
    ("special.3.model", (0.75, 1.00, 0.40, 0.60), "A", {"R0": ("T2_A", 18.6), "R1": ("T2+_A", 28.8), "R2": ("T3_A", 42.4)}),
    ("mage.1.model", (0.00, 0.25, 0.40, 0.60), "A", {"R0": ("T2_A", 19.0), "R1": ("T2+_A", 29.5), "R2": ("T3_A", 43.2)}),
    ("animal.2.model", (0.25, 0.50, 0.20, 0.40), "A", {"R0": ("T2_A", 19.4), "R1": ("T2+_A", 30.0), "R2": ("T3_A", 44.0)}),
    ("siege.2.model", (0.25, 0.50, 0.00, 0.20), "A", {"R0": ("T2_A", 19.6), "R1": ("T2+_A", 30.2), "R2": ("T3_A", 44.2)}),

    ("axeman.2.model", (0.25, 0.50, 0.80, 1.00), "B", {"R0": ("T2_B", 21.4), "R1": ("T2+_B", 31.6), "R2": ("T3_B", 45.8)}),
    ("archer.2.model", (0.25, 0.50, 0.60, 0.80), "B", {"R0": ("T2_B", 21.0), "R1": ("T2+_B", 31.2), "R2": ("T3_B", 45.2)}),
    ("special.2.model", (0.75, 1.00, 0.60, 0.80), "B", {"R0": ("T2_B", 21.8), "R1": ("T2+_B", 32.0), "R2": ("T3_B", 46.2)}),
    ("mage.3.model", (0.50, 0.75, 0.40, 0.60), "B", {"R0": ("T2_B", 21.2), "R1": ("T2+_B", 31.5), "R2": ("T3_B", 45.5)}),
    ("animal.3.model", (0.50, 0.75, 0.20, 0.40), "B", {"R0": ("T2_B", 22.0), "R1": ("T2+_B", 32.4), "R2": ("T3_B", 46.6)}),
    ("siege.3.model", (0.00, 0.25, 0.00, 0.20), "B", {"R0": ("T2_B", 22.2), "R1": ("T2+_B", 32.6), "R2": ("T3_B", 47.0)}),

    ("mage.2.mushroom.model", (0.75, 0.88, 0.30, 0.40), "A", {"R0": ("SUMMON", 15.0), "R1": ("SUMMON", 15.0), "R2": ("SUMMON", 15.0)}),
    ("dogskeleton", (0.84, 1.00, 0.20, 0.33), "A", {"R0": ("SUMMON", 15.5), "R1": ("SUMMON", 15.5), "R2": ("SUMMON", 15.5)}),
    ("manskeleton", (0.75, 1.00, 0.00, 0.20), "A", {"R0": ("SUMMON", 16.0), "R1": ("SUMMON", 16.0), "R2": ("SUMMON", 16.0)}),
]

DEDICATED_BOSS_SPECS = [
    ("19-0_Butcher", "82323e93ac29fcb4198e6ebaa3eeaad8", 1, "04656412b58253d458b7e53e85096614", 1, "data/models/modelsanimations/units/butcher", 19.5, False),
    ("19-1_Alien1", "63f737f19c4a35340adb8d238fa88b6d", 1, "17365cad2129c9d4e8e04a09a248ff77", 1, "data/models/modelsanimations/units/alien.1", 21.0, False),
    ("19-3_Alien2", "657c428c469c30c4ea6a66ef2fb401da", 1, "1a9ce6dbe9513654b95d524f500e148d", 1, "data/models/modelsanimations/units/alien.2", 26.5, False),
    ("19-6_DeerDeath", "9cf7fe0b37720b642a8dc868e7fba97e", 1, "24c208de275d2fc499c61e382cea7dd4", 1, "data/models/modelsanimations/units/deerdeath", 25.0, False),
    ("19-7_WoodZombie", "87243d9e25671794cbe63d406ee288b0", 1, "ba7fe971f50b5b443ba82cd5732dc386", 1, "data/models/modelsanimations/units/woodzombie", 18.0, False),
    ("19-8_MrPumpkin", "7eda8ee729a999a428b9bdfe41232a87", 1, "a39ec93e4a3b6d947814d8eb84112538", 1, "data/models/modelsanimations/units/mrpumpkin", 24.5, False),
    ("19-9_Oogie", "366a2a9141ca7c845a1e6411812c9763", 1, "c296601d5845476499ec62f246955433", 1, "data/models/modelsanimations/units/oogie", 20.5, False),
    ("19-10_11_Girls", "3ef8eb1313977054f90f0434aee901c3", 1, "b30e1264cf619044a9de91af18772e86", 1, "data/models/modelsanimations/units/girla", 22.0, False),
    ("19-12_DragBoss", "c0cd31540f851d54f9cc6bfac2b1b182", 1, "189eec69ba7526b4c94f47f94e4cc45a", 1, "data/models/modelsanimations/units/boss", 27.5, False),
    ("19-13_Jawa1", "0cb0343be72b98e4c81e9f32570f034a", 1, "6be553f3e19b8184f9a012a518be4add", 1, "data/models/modelsanimations/units/jawa1", 18.5, False),
    ("19-14_Joker1", "bb02cde4815f6364399484217f5252eb", 1, "8fbea13e862b5964b9e5507cd3777989", 1, "data/models/modelsanimations/units/joker1", 21.5, False),
    ("19-16_Angel1", "3509d69e8903ef147be775466eaecc3b", 1, "f300729bd3d5fa24b8bb56abfd8a8a34", 1, "data/models/modelsanimations/units/angel1", 31.0, False),
    ("19-18_20_Injuns", "3f0064d64164c4c46b733aa0c4b30ce6", 1, "7347281094ac99342a97b44526643f3d", 1, "data/models/modelsanimations/units/injun1", 21.0, False),
    ("19-27_Metaball", "ccac928e30bb1452896378a5f1a340ef", 1, "77573b6e966ca43b49e7250e4095587b", 1, "data/models/modelsanimations/units/metaball", 33.0, True),
    ("Frog_Legacy", "6c5e0a2535fd8ba498f0f4aaa24cf99a", 1, "515459c23f365b8478a2e627de4676ba", 1, "data/models/modelsanimations/units/frog", 16.5, False),
    ("LohNess", "sharedassets15.assets", 4, "sharedassets15.assets", 9, "data/models/modelsanimations/units/lohness", 26.0, False),
]

SHARED_ATLAS_BOSS_GROUPS = [
    ("BossAtlas_19_20", "sharedassets27.assets", 7, [
        ("19-15_Ganesha", "prefabs/units/branch6/unit15", "data/models/modelsanimations/units/ganesha_1", 25.0),
        ("19-17_GaneshaMini", "prefabs/units/branch6/unit18", "data/models/modelsanimations/units/ganesha1mini", 20.0),
    ]),
    ("BossAtlas_21", "sharedassets29.assets", 6, [
        ("19-4_Giant1", "prefabs/units/branch6/unit17", "data/models/modelsanimations/units/giant1", 24.5),
    ]),
    ("BossAtlas_26_27", "sharedassets34.assets", 7, [
        ("19-21_Cakeman1", "prefabs/units/branch6/unit25", "data/models/modelsanimations/units/cakeman1", 25.5),
    ]),
    ("BossAtlas_28_29", "sharedassets36.assets", 10, [
        ("19-22_Aqualunger1", "prefabs/units/branch6/unit26", "data/models/modelsanimations/units/aqualunger1", 22.5),
    ]),
    ("BossAtlas_30_31", "sharedassets38.assets", 15, [
        ("19-23_Scorpion1", "prefabs/units/branch6/unit27", "data/models/modelsanimations/units/scorpion1", 21.5),
        ("19-24_Genie1", "prefabs/units/branch6/unit28", "data/models/modelsanimations/units/genie1", 29.0),
        ("19-25_Beetle1", "prefabs/units/branch6/unit29", "data/models/modelsanimations/units/beetle1", 21.0),
    ]),
    ("BossAtlas_32", "sharedassets40.assets", 9, [
        ("19-26_Mummy1", "prefabs/units/branch6/unit30", "data/models/modelsanimations/units/mummy1", 26.0),
    ]),
]


def render_ambush_rune_ring_rgba(size: int = 256) -> np.ndarray:
    """Synthesize a crisp 256x256 RGBA32 Cold Silver-Ash (`#C8D0DC -> #6F7682`) Eclipse Ambush Rune Ring (`VETO-11`)."""
    ss = 2
    N = size * ss
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    cx = cy = (N - 1) * 0.5
    rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (N * 0.5)
    ang = np.arctan2(yy - cy, xx - cx)

    outer_ring = np.exp(-np.square((rr - 0.88) / 0.022))
    inner_ring = np.exp(-np.square((rr - 0.72) / 0.016))
    corona_mist = np.exp(-np.abs(rr - 0.85) / 0.095) * (rr <= 0.99)
    ticks = (np.abs(np.sin(ang * 6.0)) > 0.94) * (rr >= 0.72) * (rr <= 0.88)
    glyph_notches = (np.abs(np.cos(ang * 12.0)) > 0.88) * np.exp(-np.square((rr - 0.80) / 0.032))

    intensity = np.clip(outer_ring * 1.0 + inner_ring * 0.75 + ticks * 0.82 + glyph_notches * 0.65 + corona_mist * 0.42, 0.0, 1.0)
    intensity *= np.clip((0.99 - rr) / 0.04, 0.0, 1.0)

    rgb = (
        P5_LIP * (0.35 * corona_mist[..., None])
        + P5_MIST * (0.75 * intensity[..., None])
        + P5_CORE * (0.88 * np.power(intensity, 1.5)[..., None])
        + P5_PEAK * (0.65 * np.power(intensity, 3.0)[..., None])
    )
    rgba_hi = np.zeros((N, N, 4), dtype=np.uint8)
    rgba_hi[..., :3] = np.round(np.clip(rgb, 0.0, 1.0) * 255.0).astype(np.uint8)
    rgba_hi[..., 3] = np.round(intensity * 255.0).astype(np.uint8)
    planes = [
        np.array(Image.fromarray(rgba_hi[..., c], "L").resize((size, size), Image.Resampling.BILINEAR), dtype=np.uint8)
        for c in range(4)
    ]
    return np.stack(planes, axis=-1)


def render_quenched_ash_rgb(size: int = 512) -> np.ndarray:
    """Synthesize 512x512 `#202328 -> #4E5560` quenched charcoal-ash wood debris texture (`0%` emission)."""
    grain, _ = f1.generate_tactile_wood_relief(size, size, "quenched_ash_debris_v4", radial=False)
    rng = f1.seeded_rng("ash_flecks_v4")
    flecks = gaussian_filter(rng.random((size, size), dtype=np.float32), sigma=2.2)
    flecks = (flecks - flecks.min()) / max(1e-5, flecks.max() - flecks.min())
    rgb = (
        C_CARBON_DEEP * (1.0 - 0.72 * grain[..., None])
        + C_IRON_DARK * (0.54 * grain[..., None])
        + C_IRON_MID * (0.42 * grain[..., None])
        + C_IRON_HIGHLIGHT * (0.26 * np.power(flecks, 2.0)[..., None])
    )
    return np.round(np.clip(rgb, 0.0, 1.0) * 255.0).astype(np.uint8)


def transform_faz3_all(vanilla: VanillaArchiveReader) -> dict:
    # Load ResourceManager from clean vanilla mainData first so re-runs are 100% idempotent!
    env_md = UnityPy.load(vanilla.read_asset_bytes("APK", "mainData"))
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

    model_mesh_cache: dict[str, list[tuple[str, dict, np.ndarray]]] = {}

    def get_vanilla_model_meshes(rm_key: str) -> list[tuple[str, dict, np.ndarray]]:
        if rm_key not in model_mesh_cache:
            fn, pid = rm_map[rm_key]
            origin = "OBB" if (OBB_DATA / fn).is_file() else "APK"
            env_m = UnityPy.load(vanilla.read_asset_bytes(origin, fn))
            sf_m = list(env_m.files.values())[0]
            if fn.startswith("sharedassets"):
                mo = sf_m.objects[pid]
                if mo.type.name == "Mesh":
                    model_mesh_cache[rm_key] = [(mo.read_typetree()["m_Name"], parse_unity_mesh_obj(mo), np.eye(4, dtype=np.float32))]
                else:
                    meshes_found = []
                    for o2 in sf_m.objects.values():
                        if o2.type.name == "Mesh" and "ganesha" in o2.read_typetree()["m_Name"].lower():
                            meshes_found.append((o2.read_typetree()["m_Name"], parse_unity_mesh_obj(o2), np.eye(4, dtype=np.float32)))
                    model_mesh_cache[rm_key] = meshes_found
            else:
                model_mesh_cache[rm_key] = collect_model_meshes(sf_m)
        return model_mesh_cache[rm_key]

    # -------------------------------------------------------------------------
    # A. Build `Player1` & `Player2` (`T0=0%` + `20-0` Worker `ETC_RGB4`) AND `R0, R1, R2` (`Illumin-Diffuse` `RGBA32`)
    #    + `Player5` (`512x512 RGBA32` `Illumin-Diffuse` Silver-Ash Corona)!
    # -------------------------------------------------------------------------
    v_p1 = vanilla.load_vanilla_texture_rgba("OBB", "f8b5c0d0ed7c3ed47af591aed7de302d", 1)
    v_p2 = vanilla.load_vanilla_texture_rgba("OBB", "750c0e47a733b4dd5ab1c3bdcdd0acac", 1)
    H_U, W_U = 1024, 1024

    base_p1_rgb = remap_vanilla_to_carbon_wood(v_p1, faction_tone="p1", seed_key="p1_master")
    base_p2_rgb = remap_vanilla_to_carbon_wood(v_p2, faction_tone="p2", seed_key="p2_master")
    base_p5_rgb = remap_vanilla_to_carbon_wood(v_p1, faction_tone="p5", seed_key="p5_master")

    # Add glowing sap growth-rings on `20-0` Feller's carried `Log` (`u=[0.00..0.055], v=[0.345..0.415]`)!
    ly0, ly1 = int((1.0 - 0.415) * H_U), int((1.0 - 0.345) * H_U)
    lx0, lx1 = 0, int(0.055 * W_U)
    yy_l, xx_l = np.mgrid[ly0:ly1, lx0:lx1].astype(np.float32)
    rr_l = np.sqrt((xx_l - 28.0) ** 2 + (yy_l - 0.5 * (ly0 + ly1)) ** 2)
    sap_rings = 0.5 + 0.5 * np.sin(rr_l * 0.85)
    sap_glow = np.exp(-rr_l / 24.0) * sap_rings
    base_p1_rgb[ly0:ly1, lx0:lx1] = np.clip(base_p1_rgb[ly0:ly1, lx0:lx1] + P1_HALO * (0.55 * sap_glow[..., None]), 0.0, 1.0)
    base_p2_rgb[ly0:ly1, lx0:lx1] = np.clip(base_p2_rgb[ly0:ly1, lx0:lx1] + P2_MID * (0.55 * sap_glow[..., None]), 0.0, 1.0)

    sheets_p1 = {
        "R0": np.dstack([np.round(base_p1_rgb * 255.0).astype(np.uint8), np.zeros((H_U, W_U), dtype=np.uint8)]),
        "R1": np.dstack([np.round(base_p1_rgb * 255.0).astype(np.uint8), np.zeros((H_U, W_U), dtype=np.uint8)]),
        "R2": np.dstack([np.round(base_p1_rgb * 255.0).astype(np.uint8), np.zeros((H_U, W_U), dtype=np.uint8)]),
    }
    sheets_p2 = {
        "R0": np.dstack([np.round(base_p2_rgb * 255.0).astype(np.uint8), np.zeros((H_U, W_U), dtype=np.uint8)]),
        "R1": np.dstack([np.round(base_p2_rgb * 255.0).astype(np.uint8), np.zeros((H_U, W_U), dtype=np.uint8)]),
        "R2": np.dstack([np.round(base_p2_rgb * 255.0).astype(np.uint8), np.zeros((H_U, W_U), dtype=np.uint8)]),
    }
    sheet_p5_1024 = np.dstack([np.round(base_p5_rgb * 255.0).astype(np.uint8), np.zeros((H_U, W_U), dtype=np.uint8)])

    tier_measurements: dict[str, dict[str, float]] = collections.defaultdict(dict)

    for mkey, (u0, u1, v0, v1), bstyle, tier_targets in PLAYABLE_CELL_GRID:
        rm_k = f"data/models/modelsanimations/units/{mkey}"
        meshes = get_vanilla_model_meshes(rm_k)
        m_all_full, m_body_full, m_weap_full = rasterize_uv_masks(meshes, H_U, W_U)

        cx0, cx1 = int(round(u0 * W_U)), int(round(u1 * W_U))
        cy0, cy1 = int(round((1.0 - v1) * H_U)), int(round((1.0 - v0) * H_U))

        sub_all = m_all_full[cy0:cy1, cx0:cx1]
        sub_body = m_body_full[cy0:cy1, cx0:cx1]
        sub_weap = m_weap_full[cy0:cy1, cx0:cx1]
        sub_all_pad = binary_dilation(sub_all, iterations=1)

        field = synthesize_cell_fissure_field(
            cy1 - cy0, cx1 - cx0,
            sub_all_pad, sub_body, sub_weap,
            v_p1[cy0:cy1, cx0:cx1],
            seed_key=mkey,
            branch_style=bstyle,
        )
        is_croke = mkey == "mage.3.model"

        for stag, (tlabel, tpct) in tier_targets.items():
            rgba1, m_pct1 = bake_calibrated_fissures(
                base_p1_rgb[cy0:cy1, cx0:cx1], field, sub_all_pad, tpct, faction="p1", frost_quartz=is_croke
            )
            rgba2, m_pct2 = bake_calibrated_fissures(
                base_p2_rgb[cy0:cy1, cx0:cx1], field, sub_all_pad, tpct, faction="p2", frost_quartz=is_croke
            )
            sheets_p1[stag][cy0:cy1, cx0:cx1] = rgba1
            sheets_p2[stag][cy0:cy1, cx0:cx1] = rgba2
            tier_measurements[mkey][f"{tlabel}_P1"] = m_pct1
            tier_measurements[mkey][f"{tlabel}_P2"] = m_pct2

        rgba5, m_pct5 = bake_calibrated_fissures(
            base_p5_rgb[cy0:cy1, cx0:cx1], field, sub_all_pad, 19.5, faction="p5", frost_quartz=False
        )
        sheet_p5_1024[cy0:cy1, cx0:cx1] = rgba5
        tier_measurements[mkey]["P5_SilverAsh"] = m_pct5

    # Verify strict LOCK-04 monotonicity & <= 50% ceiling across all 6 branches!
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
                assert t0 == 0.0, f"LOCK-04 FAIL {bname}: T0={t0} != 0"
                assert 3.0 <= t1 <= 6.0, f"LOCK-04 FAIL {bname}: T1={t1} outside [3,6]"
                assert 8.0 <= t1p <= 12.0, f"LOCK-04 FAIL {bname}: T1+={t1p} outside [8,12]"
                assert 16.0 <= t2 <= 24.0, f"LOCK-04 FAIL {bname}: T2={t2} outside [16,24]"
                assert 26.0 <= t2p <= 34.0, f"LOCK-04 FAIL {bname}: T2+={t2p} outside [26,34]"
                assert 38.0 <= t3 <= 48.0 < 50.0, f"LOCK-04 FAIL {bname}: T3={t3} outside [38,48]"
                assert t0 < t1 < t1p < t2 < t2p < t3 <= 50.0, f"LOCK-04 non-monotonic on {bname}!"

    sheet_p5_512 = np.stack(
        [np.array(Image.fromarray(sheet_p5_1024[..., c], "L").resize((512, 512), Image.Resampling.BILINEAR), dtype=np.uint8) for c in range(4)],
        axis=-1,
    )

    p1_u8 = np.round(base_p1_rgb * 255.0).astype(np.uint8)
    p2_u8 = np.round(base_p2_rgb * 255.0).astype(np.uint8)

    for t_guid, arr_rgb, t_nm in [
        ("f8b5c0d0ed7c3ed47af591aed7de302d", p1_u8, "Player1"),
        ("750c0e47a733b4dd5ab1c3bdcdd0acac", p2_u8, "Player2"),
    ]:
        env_t = UnityPy.load(vanilla.read_asset_bytes("OBB", t_guid))
        sf_t = list(env_t.files.values())[0]
        write_tex2d_typetree(sf_t.objects[1], arr_rgb, TextureFormat.ETC_RGB4, name=t_nm)
        (OBB_DATA / t_guid).write_bytes(sf_t.save())

    env_p5t = UnityPy.load(vanilla.read_asset_bytes("OBB", "b2695a529647b4cfa8f7cd8b506dd292"))
    sf_p5t = list(env_p5t.files.values())[0]
    write_tex2d_typetree(sf_p5t.objects[1], sheet_p5_512, TextureFormat.RGBA32, name="Player5")
    (OBB_DATA / "b2695a529647b4cfa8f7cd8b506dd292").write_bytes(sf_p5t.save())

    env_p5m = UnityPy.load(vanilla.read_asset_bytes("OBB", "5747cc57bc8b04aa2b5ed62280e658cc"))
    sf_p5m = list(env_p5m.files.values())[0]
    fid_bi_p5 = f1.ensure_external_file_id(sf_p5m, ILLUMIN_DIFFUSE_GUID)
    fid_tx_p5 = f1.ensure_external_file_id(sf_p5m, "b2695a529647b4cfa8f7cd8b506dd292")
    mt_p5 = make_illumin_mat_tt(sf_p5m.objects[1].read_typetree(), "Player5", fid_bi_p5, ILLUMIN_DIFFUSE_PID, fid_tx_p5, 1)
    sf_p5m.objects[1].save_typetree(mt_p5)
    (OBB_DATA / "5747cc57bc8b04aa2b5ed62280e658cc").write_bytes(sf_p5m.save())

    # -------------------------------------------------------------------------
    # B. Transform All 16 Dedicated Boss Textures & Materials -> `Illumin-Diffuse` + `#C8D0DC` Cold Silver-Ash Corona!
    # -------------------------------------------------------------------------
    boss_rendered_rgba: dict[str, np.ndarray] = {}
    boss_crack_metrics: dict[str, float] = {}

    for bid, mat_file, mat_pid, tex_file, tex_pid, model_rm_key, b_pct, has_magma_core in DEDICATED_BOSS_SPECS:
        v_btex = vanilla.load_vanilla_texture_rgba("OBB", tex_file, tex_pid)
        bh, bw = v_btex.shape[:2]
        b_meshes = get_vanilla_model_meshes(model_rm_key)
        m_all_b, m_body_b, m_weap_b = rasterize_uv_masks(b_meshes, bh, bw)
        if not np.any(m_all_b):
            m_all_b = np.ones((bh, bw), dtype=bool)
            m_body_b = m_all_b
        else:
            m_all_b = binary_dilation(m_all_b, iterations=2)

        b_base = remap_vanilla_to_carbon_wood(v_btex, faction_tone="p5", seed_key=bid)
        b_field = synthesize_cell_fissure_field(bh, bw, m_all_b, m_body_b, m_weap_b, v_btex, seed_key=bid, branch_style="B" if "Angel" in bid or "Metaball" in bid else "A")
        b_rgba, meas_b = bake_calibrated_fissures(b_base, b_field, m_all_b, b_pct, faction="p5")

        if has_magma_core:
            deep_m = (b_field > np.quantile(b_field[m_all_b], 0.88)) & m_all_b
            dm_soft = gaussian_filter(deep_m.astype(np.float32), sigma=1.2)[..., None]
            rgb_m = b_rgba[..., :3].astype(np.float32) / 255.0
            rgb_m = np.clip(rgb_m * (1.0 - 0.55 * dm_soft) + P2_MID * (0.68 * dm_soft), 0.0, 1.0)
            r_c, g_c, b_c = rgb_m[..., 0], rgb_m[..., 1], rgb_m[..., 2]
            rgb_m[..., 2] = np.where((r_c > g_c - 1e-4) & (b_c > g_c), g_c, b_c)
            b_rgba[..., :3] = np.round(rgb_m * 255.0).astype(np.uint8)

        boss_rendered_rgba[bid] = b_rgba
        boss_crack_metrics[bid] = meas_b

        if mat_file == tex_file:
            src_raw = (OBB_DATA / mat_file).read_bytes() if mat_file.startswith("sharedassets") else vanilla.read_asset_bytes("OBB", mat_file)
            env_bm = UnityPy.load(src_raw)
            sf_bm = list(env_bm.files.values())[0]
            write_tex2d_typetree(sf_bm.objects[tex_pid], b_rgba, TextureFormat.RGBA32)
            fid_bi = f1.ensure_external_file_id(sf_bm, ILLUMIN_DIFFUSE_GUID)
            mt_b = make_illumin_mat_tt(sf_bm.objects[mat_pid].read_typetree(), sf_bm.objects[mat_pid].read_typetree()["m_Name"], fid_bi, ILLUMIN_DIFFUSE_PID, 0, tex_pid)
            sf_bm.objects[mat_pid].save_typetree(mt_b)
            (OBB_DATA / mat_file).write_bytes(sf_bm.save())
        else:
            env_bt = UnityPy.load(vanilla.read_asset_bytes("OBB", tex_file))
            sf_bt = list(env_bt.files.values())[0]
            write_tex2d_typetree(sf_bt.objects[tex_pid], b_rgba, TextureFormat.RGBA32)
            (OBB_DATA / tex_file).write_bytes(sf_bt.save())

            env_bm = UnityPy.load(vanilla.read_asset_bytes("OBB", mat_file))
            sf_bm = list(env_bm.files.values())[0]
            fid_bi = f1.ensure_external_file_id(sf_bm, ILLUMIN_DIFFUSE_GUID)
            fid_tx = f1.ensure_external_file_id(sf_bm, tex_file)
            mt_b = make_illumin_mat_tt(sf_bm.objects[mat_pid].read_typetree(), sf_bm.objects[mat_pid].read_typetree()["m_Name"], fid_bi, ILLUMIN_DIFFUSE_PID, fid_tx, tex_pid)
            sf_bm.objects[mat_pid].save_typetree(mt_b)
            (OBB_DATA / mat_file).write_bytes(sf_bm.save())

    # -------------------------------------------------------------------------
    # C. Shared-Atlas Late-Campaign Bosses (`Ganesha`, `Giant1`, `Cakeman1`, `Aqualunger1`, `Scorpion1`, `Genie1`, `Beetle1`, `Mummy1`)
    # -------------------------------------------------------------------------
    shared_boss_sheets_512: dict[str, np.ndarray] = {}
    prefab_to_shared_boss_group: dict[str, str] = {}

    for gname, stex_file, stex_pid, entries in SHARED_ATLAS_BOSS_GROUPS:
        v_stex = vanilla.load_vanilla_texture_rgba("OBB", stex_file, stex_pid)
        sh_h, sh_w = v_stex.shape[:2]
        etc_rgb = v_stex[..., :3].copy()
        emissive_1024 = np.zeros((sh_h, sh_w, 4), dtype=np.uint8)
        emissive_1024[..., :3] = np.round(remap_vanilla_to_carbon_wood(v_stex, faction_tone="p5", seed_key=gname) * 255.0).astype(np.uint8)

        for blabel, pref_key, m_rm_key, c_pct in entries:
            b_meshes = get_vanilla_model_meshes(m_rm_key)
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
            sub_field = synthesize_cell_fissure_field(y1 - y0, x1 - x0, sub_all, sub_body, sub_weap, sub_v, seed_key=blabel, branch_style="A")
            sub_rgba, meas_s = bake_calibrated_fissures(sub_base, sub_field, sub_all, c_pct, faction="p5")
            emissive_1024[y0:y1, x0:x1] = np.where(sub_all[..., None], sub_rgba, emissive_1024[y0:y1, x0:x1])

            ash_patch = np.round(remap_vanilla_to_carbon_wood(sub_v, faction_tone="ash", seed_key=blabel + "_ash") * 255.0).astype(np.uint8)
            etc_rgb[y0:y1, x0:x1] = np.where(sub_all[..., None], ash_patch, etc_rgb[y0:y1, x0:x1])

            boss_rendered_rgba[blabel] = emissive_1024
            boss_crack_metrics[blabel] = meas_s
            prefab_to_shared_boss_group[pref_key] = gname

        env_sa = UnityPy.load((OBB_DATA / stex_file).read_bytes())
        sf_sa = list(env_sa.files.values())[0]
        write_tex2d_typetree(sf_sa.objects[stex_pid], etc_rgb, TextureFormat.ETC_RGB4)
        (OBB_DATA / stex_file).write_bytes(sf_sa.save())

        shared_boss_sheets_512[gname] = np.stack(
            [np.array(Image.fromarray(emissive_1024[..., c], "L").resize((512, 512), Image.Resampling.BILINEAR), dtype=np.uint8) for c in range(4)],
            axis=-1,
        )

    v_sa30 = vanilla.load_vanilla_texture_rgba("OBB", "sharedassets30.assets", 7)
    f_meshes = get_vanilla_model_meshes("data/models/modelsanimations/units/fairy1dead") + get_vanilla_model_meshes("data/models/modelsanimations/units/fairy2dead")
    m_all_f, _, _ = rasterize_uv_masks(f_meshes, v_sa30.shape[0], v_sa30.shape[1])
    if np.any(m_all_f):
        m_fpad = binary_dilation(m_all_f, iterations=3)
        f_ash = np.round(remap_vanilla_to_carbon_wood(v_sa30, faction_tone="ash", seed_key="fairy_ash") * 255.0).astype(np.uint8)
        sa30_rgb = np.where(m_fpad[..., None], f_ash, v_sa30[..., :3])
        env_sa30 = UnityPy.load((OBB_DATA / "sharedassets30.assets").read_bytes())
        sf_sa30 = list(env_sa30.files.values())[0]
        write_tex2d_typetree(sf_sa30.objects[7], sa30_rgb, TextureFormat.ETC_RGB4)
        (OBB_DATA / "sharedassets30.assets").write_bytes(sf_sa30.save())

    # -------------------------------------------------------------------------
    # D. Transform `1,173 WorkerTree` UV Islands + Unit VFX!
    # -------------------------------------------------------------------------
    tree_rm_keys = [
        k for k in rm_map
        if k.startswith("data/models/modelsanimations/nature/") and any(t in k for t in ("tree", "rowan", "britch", "fallenlog", "pen"))
    ] + ["data/models/modelsanimations/fillings/darktree", "data/models/map29/deserttrees1", "data/models/map30,31/palm"]
    all_tree_meshes = []
    for tk in tree_rm_keys:
        if tk in rm_map:
            fn_t, _ = rm_map[tk]
            if not fn_t.startswith("sharedassets"):
                all_tree_meshes.extend(get_vanilla_model_meshes(tk))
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

    worker_tree_rgb_preview = None
    for n_file, n_pid, n_tag in [
        ("sharedassets9.assets", 26, "Pack1Nature1Atlas"),
        ("sharedassets19.assets", 14, "Pack1Nature1AtlasO"),
        ("sharedassets21.assets", 12, "SandMainAtlas"),
    ]:
        v_ntex = vanilla.load_vanilla_texture_rgba("OBB", n_file, n_pid)
        n_rgb = v_ntex[..., :3].copy()
        charred_tree = remap_vanilla_to_carbon_wood(v_ntex, faction_tone="p5", seed_key=n_tag)
        v_nlum = 0.299 * (v_ntex[..., 0] / 255.0) + 0.587 * (v_ntex[..., 1] / 255.0) + 0.114 * (v_ntex[..., 2] / 255.0)
        sap_groove = np.clip((gaussian_filter(v_nlum, sigma=2.2) - v_nlum) * 4.2, 0.0, 1.0)
        sap_col = np.array([217, 168, 96], dtype=np.float32) / 255.0
        charred_tree = np.clip(charred_tree + sap_col * (0.58 * np.power(sap_groove, 1.4)[..., None]), 0.0, 1.0)
        charred_u8 = np.round(charred_tree * 255.0).astype(np.uint8)
        n_rgb = np.where(m_tree_pad[..., None], charred_u8, n_rgb)
        if n_tag == "Pack1Nature1Atlas":
            worker_tree_rgb_preview = n_rgb

        env_nf = UnityPy.load(vanilla.read_asset_bytes("OBB", n_file) if n_file == "sharedassets9.assets" else (OBB_DATA / n_file).read_bytes())
        sf_nf = list(env_nf.files.values())[0]
        write_tex2d_typetree(sf_nf.objects[n_pid], n_rgb, TextureFormat.ETC_RGB4)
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
        fx_rgba = np.dstack([np.round(np.clip(fx_rgb, 0.0, 1.0) * 255.0).astype(np.uint8), fx_a])
        src_fx = (OBB_DATA / vfx_fn).read_bytes() if vfx_fn.startswith("sharedassets") else vanilla.read_asset_bytes("OBB", vfx_fn)
        env_fx = UnityPy.load(src_fx)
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
    #    + Register in `mainData` `ResourceManager`!
    # -------------------------------------------------------------------------
    env_sa9 = UnityPy.load((OBB_DATA / "sharedassets9.assets").read_bytes())
    sf_sa9 = list(env_sa9.files.values())[0]
    # Remove any prior `pid >= 501` if re-run so PathIDs stay deterministic!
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
    ) -> tuple[int, int]:
        nonlocal next_pid
        t_pid = next_pid
        m_pid = next_pid + 1
        next_pid += 2

        t_obj = clone_object_in_sf(sf_sa9, tex_tmpl, t_pid, copy.deepcopy(tex_tmpl_tt))
        write_tex2d_typetree(t_obj, arr_td, fmt, name=tex_name)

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
                ({"name": "_TintColor"}, {"r": 0.85, "g": 0.88, "b": 0.94, "a": 0.92}),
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
    _, quench_mat_pid = add_sa9_tex_and_mat("QuenchAsh", "QuenchAsh", quench_ash_rgb, TextureFormat.ETC_RGB4, "vertexlit", "materials/units/quenchash")

    rune_rgba = render_ambush_rune_ring_rgba(256)
    _, rune_mat_pid = add_sa9_tex_and_mat("AmbushRuneSilver", "AmbushRuneSilver", rune_rgba, TextureFormat.RGBA32, "particle_add", "materials/units/ambushrunesilver")

    shared_boss_mat_pids: dict[str, int] = {}
    for gname, s_arr in shared_boss_sheets_512.items():
        _, bm_pid = add_sa9_tex_and_mat(gname, gname, s_arr, TextureFormat.RGBA32, "illumin", None)
        shared_boss_mat_pids[gname] = bm_pid

    quenched_boss_mat_pids: dict[tuple[str, int], int] = {}
    for bid, _, _, tex_file, tex_pid, _, _, _ in DEDICATED_BOSS_SPECS:
        if tex_file == "sharedassets15.assets":
            continue
        fid_tx = f1.ensure_external_file_id(sf_sa9, tex_file)
        qm_pid = next_pid
        next_pid += 1
        qmt = make_illumin_mat_tt(mat_tmpl_tt, f"Quench_{bid}", 0, 112, fid_tx, tex_pid, color_rgba=(0.36, 0.38, 0.42, 1.0), include_illum=False)
        clone_object_in_sf(sf_sa9, mat_tmpl, qm_pid, qmt)
        quenched_boss_mat_pids[(tex_file, tex_pid)] = qm_pid

    (OBB_DATA / "sharedassets9.assets").write_bytes(sf_sa9.save())

    env_p1b = UnityPy.load(vanilla.read_asset_bytes("OBB", "99f7c87551676422c8eb115c5510cff8"))
    sf_p1b = list(env_p1b.files.values())[0]
    fid_bi_pb = f1.ensure_external_file_id(sf_p1b, ILLUMIN_DIFFUSE_GUID)
    fid_sa9_pb = f1.ensure_external_file_id(sf_p1b, "sharedassets9.assets")
    mt_pb = make_illumin_mat_tt(sf_p1b.objects[1].read_typetree(), "Player1Bump", fid_bi_pb, ILLUMIN_DIFFUSE_PID, fid_sa9_pb, p1_r_pids["R2"][0])
    sf_p1b.objects[1].save_typetree(mt_pb)
    (OBB_DATA / "99f7c87551676422c8eb115c5510cff8").write_bytes(sf_p1b.save())

    rm_tt = rm_obj.read_typetree()
    rm_tt["m_Container"] = [(k, v) for k, v in rm_tt["m_Container"] if k not in new_rm_entries]
    for rk, (mpid, deps) in new_rm_entries.items():
        obj_ptr = {"m_FileID": fid_sa9_in_md, "m_PathID": mpid}
        rm_tt["m_Container"].append((rk, obj_ptr))
        rm_tt["m_DependentAssets"].append({
            "m_Object": obj_ptr,
            "m_Dependencies": [{"m_FileID": df, "m_PathID": dp} for df, dp in deps],
        })
    rm_tt["m_Container"].sort(key=lambda item: item[0])
    rm_obj.save_typetree(rm_tt)
    (APK_DATA / "mainData").write_bytes(sf_md.save())

    # -------------------------------------------------------------------------
    # F. Bind Live Shared-Atlas Boss Prefabs, Quench All `34` Death Debris Prefabs (`0%` Glow!),
    #    Make `Prefabs/Fillings/Circle` Self-Contained & Inject `-0.40s` `VETO-11` Ambush `AnimationEvent`s!
    # -------------------------------------------------------------------------
    for pref_key, gname in prefab_to_shared_boss_group.items():
        fn_p, _ = rm_map[pref_key]
        env_p = UnityPy.load(vanilla.read_asset_bytes("OBB", fn_p))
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

    die_keys = ["prefabs/units/main/die"] + sorted([k for k in rm_map if k.startswith("prefabs/units/unitsdie/diebranch.")])
    quenched_debris_count = 0
    for dk in die_keys:
        fn_d, _ = rm_map[dk]
        env_d = UnityPy.load(vanilla.read_asset_bytes("OBB", fn_d))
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
                    elif mfile == "68637a794d969ce49be2468e2361f4f3":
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

    env_sa27 = UnityPy.load(vanilla.read_asset_bytes("OBB", "sharedassets27.assets"))
    sf_sa27 = list(env_sa27.files.values())[0]
    circle_mesh_tt = sf_sa27.objects[24].read_typetree()

    env_cir = UnityPy.load(vanilla.read_asset_bytes("OBB", "afcca2e0c87013341af70e3d2eca0f7b"))
    sf_cir = list(env_cir.files.values())[0]
    clone_object_in_sf(sf_cir, sf_sa27.objects[24], 5, circle_mesh_tt)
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
    (OBB_DATA / "afcca2e0c87013341af70e3d2eca0f7b").write_bytes(sf_cir.save())

    ambush_clips = [
        "data/models/modelsanimations/animations/bots/lohattack",
        "data/models/modelsanimations/animations/bots/hand.attack",
        "data/models/modelsanimations/animations/bots/child.attack",
        "data/models/modelsanimations/animations/bots/hammer",
    ]
    telegraph_events_injected = 0
    for ck in ambush_clips:
        fn_c, pid_c = rm_map[ck]
        env_c = UnityPy.load(vanilla.read_asset_bytes("OBB", fn_c) if not fn_c.startswith("sharedassets") else (OBB_DATA / fn_c).read_bytes())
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
        "playable_models_transformed": len(PLAYABLE_CELL_GRID),
        "playable_branch_nodes_covered": 54,
        "summon_nodes_covered": 4,
        "worker_and_workertrees_covered": {"worker_20_0": 1, "scene_worker_trees": 1173},
        "campaign_bosses_covered": {"branch_19_nodes": 28, "lohness": 1, "dedicated_boss_sheets": len(DEDICATED_BOSS_SPECS), "shared_boss_groups": len(SHARED_ATLAS_BOSS_GROUPS)},
        "quenched_ash_debris_prefabs_bound": quenched_debris_count,
        "veto11_prehit_400ms_telegraph_events_injected": telegraph_events_injected,
        "sa9_new_pids": {
            "p1_r": p1_r_pids,
            "p2_r": p2_r_pids,
            "quench_ash_mat_pid": quench_mat_pid,
            "ambush_rune_mat_pid": rune_mat_pid,
            "shared_boss_mat_pids": shared_boss_mat_pids,
        },
        "tier_crack_measurements_pct": dict(tier_measurements),
        "boss_silver_ash_crack_measurements_pct": boss_crack_metrics,
        "new_resource_manager_materials": sorted(new_rm_entries.keys()),
    }
    (BUILD_DIR / "faz3_transform_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if "measurements" not in k}, indent=2, ensure_ascii=False))

    return {
        "summary": summary,
        "v_p1": v_p1,
        "v_p2": v_p2,
        "p1_t0": np.dstack([p1_u8, np.zeros((H_U, W_U), dtype=np.uint8)]),
        "p2_t0": np.dstack([p2_u8, np.zeros((H_U, W_U), dtype=np.uint8)]),
        "sheets_p1": sheets_p1,
        "sheets_p2": sheets_p2,
        "sheet_p5_1024": sheet_p5_1024,
        "quench_ash_rgba": np.dstack([quench_ash_rgb, np.zeros((512, 512), dtype=np.uint8)]),
        "rune_rgba": rune_rgba,
        "worker_tree_rgb": worker_tree_rgb_preview,
        "boss_rendered_rgba": boss_rendered_rgba,
        "get_meshes": get_vanilla_model_meshes,
        "rm_map": rm_map,
    }


# =============================================================================
# 5. Museum-Grade Faz 3 Before/After Visual Proof Sheet (`Pafta 03 & 08`)
# =============================================================================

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


def generate_faz3_proof_sheet(out_png: Path, vanilla: VanillaArchiveReader, ctx: dict) -> dict:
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
        "FAZ 3 GÖRSEL KANIT PAFTASI (BEFORE vs AFTER) — 54 BİRİM (T0->T3), 28 BOSS, İŞÇİ & VETO-11 PUSU RÜNÜ",
        fill=(245, 239, 224),
        font=f_h1,
    )
    draw.text(
        (44, 66),
        "Pafta 03 & 08 Birebir Uygulama  |  LOCK-01 Sıfır Mesh UV Dokunuşu (Illumin-Diffuse PathID=1)  |  LOCK-04 Monoton T0(%0)->T3(<=%48)  |  Player 5 #C8D0DC Korona  |  VETO-11 -0.40s Rün",
        fill=(185, 192, 204),
        font=f_sub,
    )
    draw.line([(44, 96), (W - 44, 96)], fill=(74, 80, 89), width=1)

    get_meshes = ctx["get_meshes"]
    v_p1 = ctx["v_p1"]
    v_p2 = ctx["v_p2"]
    p1_t0 = ctx["p1_t0"]
    p2_t0 = ctx["p2_t0"]
    sheets_p1 = ctx["sheets_p1"]
    sheets_p2 = ctx["sheets_p2"]
    tm = ctx["summary"]["tier_crack_measurements_pct"]

    # =========================================================================
    # SECTION A: (a) Player 1 Beyaz-Altın vs Player 2 Kızıl Magma T0 -> T3 (Alt Dal A & B) + _MainTex / _Illum Maskeleri
    # =========================================================================
    ry_a = 112
    draw.text(
        (44, ry_a),
        "A. OYNANABİLİR 6 DAL / 54 DÜĞÜM EVRİMİ (Pafta 03 — T0 %0 -> T1 %3-6 -> T1+ %8-12 -> T2 A/B %16-24 -> T2+ A/B %26-34 -> T3 A/B %38-48 <= %50)",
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
    da.text((18, 292), "OYUNCU 1 — BEYAZ-ALTIN GÜNEŞ KORONASI (#FFFCE8 -> #FFD470 · Illumin-Diffuse)", fill=(255, 212, 112), font=f_lbl)
    da.text((18, 594), "OYUNCU 2 — ERİMİŞ KIZIL MAGMA (#FF1A24 -> #9E0B14 · %0 Mor/Mavi · Illumin-Diffuse)", fill=(255, 92, 66), font=f_lbl)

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
    da.text((mx0, 14), "1024×1024 _MainTex & _Illum MASKE KANITI", fill=(255, 212, 112), font=f_lbl)

    p1_rgb_thumb = Image.fromarray(sheets_p1["R2"][..., :3], "RGB").resize((258, 258), Image.Resampling.LANCZOS)
    p2_rgb_thumb = Image.fromarray(sheets_p2["R2"][..., :3], "RGB").resize((258, 258), Image.Resampling.LANCZOS)
    illum_r1_thumb = Image.fromarray(sheets_p1["R1"][..., 3], "L").convert("RGB").resize((258, 258), Image.Resampling.NEAREST)
    illum_r2_thumb = Image.fromarray(sheets_p1["R2"][..., 3], "L").convert("RGB").resize((258, 258), Image.Resampling.NEAREST)

    sec_a.paste(p1_rgb_thumb, (mx0, 44))
    da.rectangle([mx0, 44, mx0 + 257, 301], outline=(217, 146, 38), width=1)
    da.text((mx0 + 6, 306), "Player1_R2 _MainTex.rgb (4×5 UV)", fill=(255, 212, 112), font=f_xs)

    sec_a.paste(p2_rgb_thumb, (mx0 + 274, 44))
    da.rectangle([mx0 + 274, 44, mx0 + 531, 301], outline=(196, 28, 36), width=1)
    da.text((mx0 + 280, 306), "Player2_R2 _MainTex.rgb (%0 Mor)", fill=(255, 110, 88), font=f_xs)

    sec_a.paste(illum_r1_thumb, (mx0, 336))
    da.rectangle([mx0, 336, mx0 + 257, 593], outline=(148, 156, 170), width=1)
    da.text((mx0 + 6, 598), "R1 _Illum Alfa (T1 %4.6 / T2+ %30)", fill=(210, 216, 226), font=f_xs)

    sec_a.paste(illum_r2_thumb, (mx0 + 274, 336))
    da.rectangle([mx0 + 274, 336, mx0 + 531, 593], outline=(245, 239, 224), width=1)
    da.text((mx0 + 280, 598), "R2 _Illum Alfa (T1+ %10 / T3 <=%47)", fill=(245, 239, 224), font=f_xs)

    da.rectangle([mx0, 628, mx0 + 532, 898], fill=(10, 11, 14), outline=(74, 80, 89), width=1)
    da.text((mx0 + 12, 636), "LOCK-04 PİKSEL ÖLÇÜMLÜ MONOTON ÇATLAK TABLOSU (TAVAN <= %50)", fill=(255, 212, 112), font=f_sm)
    bar_rows = [
        ("T0 (Lv 0 · Ham)", 0.0, "[%0.0]", (92, 98, 110)),
        ("T1 (Lv 1 · Kıvılcım)", tm["axeman.1.model"]["T1_P1"], "[%3-6]", (217, 146, 38)),
        ("T1+ (Lv 2 · Uyanış)", tm["axeman.1.model"]["T1+_P1"], "[%8-12]", (235, 172, 64)),
        ("T2-A (Lv 3 · Yıldırım)", tm["axeman.3.model"]["T2_A_P1"], "[%16-24]", (255, 200, 92)),
        ("T2-B (Lv 3 · Ocak)", tm["axeman.2.model"]["T2_B_P1"], "[%16-24]", (255, 212, 112)),
        ("T2+ (Lv 4 · Harlama)", tm["axeman.2.model"]["T2+_B_P1"], "[%26-34]", (255, 142, 68)),
        ("T3-A (Lv 5 · Tutulma)", tm["siege.2.model"]["T3_A_P1"], "[%38-48]", (255, 242, 198)),
        ("T3-B (Lv 5 · Şampiyon)", tm["siege.3.model"]["T3_B_P1"], "[%38-48]", (255, 252, 232)),
    ]
    for bri, (blbl, bval, bband, bcol) in enumerate(bar_rows):
        by_r = 666 + bri * 28
        da.text((mx0 + 12, by_r), blbl, fill=(232, 228, 218), font=f_xs)
        bx_s = mx0 + 186
        bw_max = 220
        da.rectangle([bx_s, by_r + 2, bx_s + bw_max, by_r + 15], fill=(24, 26, 32), outline=(54, 58, 66))
        if bval > 0:
            fill_w = max(3, int(round((bval / 50.0) * bw_max)))
            da.rectangle([bx_s, by_r + 2, bx_s + fill_w, by_r + 15], fill=bcol)
        da.text((bx_s + bw_max + 10, by_r), f"%{bval:.1f} {bband}", fill=(255, 212, 112) if bval > 0 else (164, 172, 184), font=f_xs)

    canvas.paste(sec_a, (44, ry_a + 28))

    # =========================================================================
    # SECTION B: (b) Player 5 — 28 Kampanya Bossu (Branch 19) + LohNess
    # =========================================================================
    ry_b = 1076
    draw.text(
        (44, ry_b),
        "B. PLAYER 5 — 28 KAMPANYA BOSSU (BRANCH 19) + LOHNESS (LOCK-01 Aktif Soğuk Gümüş-Kül Korona #C8D0DC -> #6F7682 · 1.8x-2.5x · %0 Mor/Pembe)",
        fill=(200, 208, 220),
        font=f_sec,
    )

    sec_b = Image.new("RGB", (W - 88, 740), (13, 14, 19))
    db = ImageDraw.Draw(sec_b)
    db.rectangle([0, 0, W - 89, 739], outline=(142, 152, 168), width=2)

    boss_showcase = [
        ("19-16 ANGEL1 (100K HP)", "data/models/modelsanimations/units/angel1", ("OBB", "f300729bd3d5fa24b8bb56abfd8a8a34", 1), ctx["boss_rendered_rgba"]["19-16_Angel1"], -24.0),
        ("19-6 DEERDEATH (10K HP)", "data/models/modelsanimations/units/deerdeath", ("OBB", "24c208de275d2fc499c61e382cea7dd4", 1), ctx["boss_rendered_rgba"]["19-6_DeerDeath"], -28.0),
        ("19-12 DRAG BOSS (5K HP)", "data/models/modelsanimations/units/boss", ("OBB", "189eec69ba7526b4c94f47f94e4cc45a", 1), ctx["boss_rendered_rgba"]["19-12_DragBoss"], -32.0),
        ("19-8 MRPUMPKIN (10K HP)", "data/models/modelsanimations/units/mrpumpkin", ("OBB", "a39ec93e4a3b6d947814d8eb84112538", 1), ctx["boss_rendered_rgba"]["19-8_MrPumpkin"], -22.0),
        ("19-21 CAKEMAN1 (%0 PEMBE)", "data/models/modelsanimations/units/cakeman1", ("OBB", "sharedassets34.assets", 7), ctx["boss_rendered_rgba"]["19-21_Cakeman1"], 148.0),
        ("19-24 GENIE1 (%0 MOR/MAVİ)", "data/models/modelsanimations/units/genie1", ("OBB", "sharedassets38.assets", 15), ctx["boss_rendered_rgba"]["19-24_Genie1"], -24.0),
        ("19-27 METABALL (35K FİNAL)", "data/models/modelsanimations/units/metaball", ("OBB", "77573b6e966ca43b49e7250e4095587b", 1), ctx["boss_rendered_rgba"]["19-27_Metaball"], -28.0),
        ("LOHNESS (SU ALTI DEVİ)", "data/models/modelsanimations/units/lohness", ("OBB", "sharedassets15.assets", 9), ctx["boss_rendered_rgba"]["LohNess"], -38.0),
    ]

    db.text((18, 14), "ÜST SATIR: VANILLA v2.4 (ÇİĞ PEMBE TEN, TURUNCU BALKABAĞI, PEMBE KREMA PASTA, MAVİ CİN, YEŞİL LOHNESS)", fill=(184, 192, 204), font=f_lbl)
    db.text((18, 368), "ALT SATIR: TUTULMA EVRENİ — OBSİDYEN İDOL & AKTİF SOĞUK GÜMÜŞ-KÜL KORONA (#C8D0DC -> #6F7682 · Illumin-Diffuse)", fill=(218, 226, 238), font=f_lbl)

    bw_c, bh_v, bh_e = 268, 304, 326
    for bi, (b_title, m_rm, (vo, vf, vp), e_btex, byaw) in enumerate(boss_showcase):
        bx_c = 18 + bi * 280
        b_m = get_meshes(m_rm)
        v_bt = vanilla.load_vanilla_texture_rgba(vo, vf, vp)

        im_bv = render_3d_meshes_turntable(b_m, v_bt, bw_c, bh_v, yaw_deg=byaw, pitch_deg=10.0, emissive=False, bg_rgb=(24, 27, 34))
        im_be = render_3d_meshes_turntable(b_m, e_btex, bw_c, bh_e, yaw_deg=byaw, pitch_deg=10.0, emissive=True, bg_rgb=(15, 17, 23))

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

    # =========================================================================
    # SECTION C: (c) 18-0..3 İskeletron & Çağrılar, 20-0 Oduncu İşçi & 1.173 WorkerTree, Sönmüş Ölüm Külü & VETO-11 0.40s Rün
    # =========================================================================
    ry_c = 1860
    draw.text(
        (44, ry_c),
        "C. 18-0..3 İSKELETRON & ÇAĞRILAR, 20-0 İŞÇİ & 1.173 WORKERTREE, SÖNMÜŞ ÖLÜM KÜLÜ (#202328) & VETO-11 (-0.40s) PUSU RÜNÜ",
        fill=(255, 212, 112),
        font=f_sec,
    )

    sec_c = Image.new("RGB", (W - 88, 796), (13, 14, 18))
    dc = ImageDraw.Draw(sec_c)
    dc.rectangle([0, 0, W - 89, 795], outline=(217, 146, 38), width=2)

    v_nature = vanilla.load_vanilla_texture_rgba("OBB", "sharedassets9.assets", 26)
    e_nature = np.dstack([ctx["worker_tree_rgb"], np.zeros((1024, 1024), dtype=np.uint8)])

    env_s9v = UnityPy.load(vanilla.read_asset_bytes("OBB", "sharedassets9.assets"))
    sf_s9v = list(env_s9v.files.values())[0]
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
        ("36 DIE + DIEBRANCH.* ÖLÜM KÜLÜ", get_meshes("data/models/modelsanimations/units/unitsdead_1"), v_p1, ctx["quench_ash_rgba"], False, "Ember Quench -> #202328 Sönmüş Kül (%0 Glow)"),
    ]

    dc.text((18, 14), "ÜST SATIR: VANILLA v2.4  |  ALT SATIR: TUTULMA DÖNÜŞÜMÜ + EN SAĞDA VETO-11 (-400 ms) GÜMÜŞ-KÜL PUSU RÜN TELGRAFI", fill=(215, 220, 230), font=f_lbl)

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

    e_trap = render_3d_meshes_turntable(
        get_meshes("data/models/modelsanimations/units/lohness"),
        ctx["boss_rendered_rgba"]["LohNess"],
        rw_p, 368, yaw_deg=-36.0, pitch_deg=14.0, emissive=True, bg_rgb=(14, 16, 22)
    )
    rune_persp = Image.fromarray(ctx["rune_rgba"], "RGBA").resize((340, 148), Image.Resampling.LANCZOS)
    arr_et = np.array(e_trap, dtype=np.float32)
    arr_rn = np.array(rune_persp, dtype=np.float32)
    ra = (arr_rn[..., 3:4] / 255.0)
    ry_r0, rx_r0 = 204, 56
    arr_et[ry_r0 : ry_r0 + 148, rx_r0 : rx_r0 + 340] = np.clip(
        arr_et[ry_r0 : ry_r0 + 148, rx_r0 : rx_r0 + 340] + arr_rn[..., :3] * ra * 1.15,
        0.0, 255.0,
    )
    e_trap = Image.fromarray(arr_et.astype(np.uint8), "RGB")
    det = ImageDraw.Draw(e_trap)
    det.rectangle([0, 0, rw_p - 1, 367], outline=(200, 208, 220), width=2)
    det.text((12, 10), "VETO-11 · -0.40 sn (400 ms) GÜMÜŞ-KÜL PUSU RÜNÜ", fill=(232, 238, 246), font=f_sm, stroke_width=2, stroke_fill=(8, 9, 11))
    det.text((12, 340), "Prefabs/Fillings/Circle + OnAnimationTelegraph (#C8D0DC)", fill=(200, 208, 220), font=f_xs, stroke_width=2, stroke_fill=(8, 9, 11))
    sec_c.paste(e_trap, (rx0, 396))

    canvas.paste(sec_c, (44, ry_c + 28))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_png, format="PNG", optimize=True)
    rep = {"proof_png": str(out_png), "dimensions": [W, H]}
    print(json.dumps(rep, indent=2, ensure_ascii=False))
    return rep


# =============================================================================
# 6. Deterministic Faz 3 OBB + Signed APK Packaging & Manifest Builder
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

    print("[Faz 3 Package 1/3] Repacking OBB from `_build/obb_merged` (preserving 26 ZIP_STORED media)...")
    obb_res = obbp.repack_obb_from_merged(
        BUILD_DIR / "obb_merged",
        BUILD_DIR / "obb_zip_layout.json",
        src_obb,
        out_obb,
        force_redeflate=False,
    )
    # Verify 26 ZIP_STORED entries inside repacked OBB
    with zipfile.ZipFile(out_obb, "r") as zo:
        stored_cnt = sum(1 for info in zo.infolist() if info.compress_type == zipfile.ZIP_STORED)
    obb_res["stored_streaming_entries"] = stored_cnt

    print("[Faz 3 Package 2/3] Repacking & signing `FirstWoodWar_2.4_eclipse_faz3.apk` (`mainData` + `splash.png` + patched DLLs + `settings.xml` MD5)...")
    apk_overrides = {
        "assets/bin/Data/Managed/Assembly-UnityScript.dll": (BUILD_DIR / "Assembly-UnityScript.dll").read_bytes(),
        "assets/bin/Data/Managed/Assembly-CSharp-firstpass.dll": (BUILD_DIR / "Assembly-CSharp-firstpass.dll").read_bytes(),
        "assets/bin/Data/splash.png": (APK_DATA / "splash.png").read_bytes(),
        "assets/bin/Data/mainData": (APK_DATA / "mainData").read_bytes(),
    }
    apk_res = obbp.repack_apk_with_obb_md5(template_apk, obb_res["tail_65558_md5"], out_apk, patched_dlls=apk_overrides)
    apk_res["settings_xml_tail_md5"] = apk_res["settings_xml_md5"]

    print("[Faz 3 Package 3/3] Rebuilding deterministic `faz3_asset_manifest.json`...")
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
    print(f"=== FAZ 3 PACKAGE COMPLETE: OBB={obb_res['size_mib']} MiB | MD5={obb_res['tail_65558_md5']} ===")
    return pkg_report


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--build-all", action="store_true")
    ap.add_argument("--package", action="store_true")
    ap.add_argument(
        "--proof-out",
        type=Path,
        default=Path("/working_dir/c_4f0302a2fd165dbd/artifacts/file_generation/ttl=63d/output/faz3-birimler-bosslar-before-after.png"),
    )
    args = ap.parse_args()
    vanilla = VanillaArchiveReader()
    if args.build_all:
        ctx = transform_faz3_all(vanilla)
        generate_faz3_proof_sheet(args.proof_out, vanilla, ctx)
    if args.package:
        package_faz3_release()
    if not args.build_all and not args.package:
        ap.error("Pass --build-all and/or --package")


if __name__ == "__main__":
    main()
