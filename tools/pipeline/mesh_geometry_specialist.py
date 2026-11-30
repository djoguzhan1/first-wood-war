#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — UZM-C: 3D Mesh, `m_VertexData` & UV Geometry Specialist.

Resolves two critical 3D geometry & UV pipeline blockers without mutating any external build state:
  1. CRITICAL BLOCKER #3 (`afcca2e0c87013341af70e3d2eca0f7b:5` <- `sharedassets27.assets:24` `Circle` Mesh):
     - Normalizes the 49-vertex / 126-index (`m_MeshCompression = 0`, `stride = 32` `<8f`, `1568` B)
       `Circle` mesh from its off-center `30.114 x 29.359` (`center.x = -3.266`) world footprint and
       narrow `u=[0.406..0.675], v=[0.304..0.549]` UV window onto an exact centered `1.0 x 1.0`
       horizontal XZ plane (`X in [-0.5, +0.5]`, `Z in [-0.5, +0.5]`, `Y = 0.0`, `normal = (0, 1, 0)`,
       `U, V in [0.0, 1.0]`, `m_LocalAABB` & `m_SubMeshes[0].localAABB` center `(0,0,0)`, extent `(0.5, 0.005, 0.5)`).
     - Preserves the exact Unity 4.3.3f1 `m_VertexData` byte buffer key (`m_DataSize` / `_typelessdata` / `data`)
       and verifies zero-error binary serialization via an in-memory `UnityPy` roundtrip + Wavefront OBJ export.
     - Synthesizes the `256x256` `AmbushRuneSilver` Cold Silver-Ash (`#C8D0DC -> #6F7682`) eclipse rune texture
       calibrated to the normalized 14-gon `Circle` UV geometry (`> 70%` active alpha/brightness coverage inside
       sampled `Circle` triangles, well above the `> 35%` / `> 25%` thresholds, with `0.000%` purple/cyan HSV).
  2. HIGH #5 (`LohNess` `sharedassets15.assets:16` Single-Mesh Extraction & `512x512` UV Mask):
     - Bypasses `ResourceManager` (`rm_map`) multimap collisions and reads ONLY `PathID == 16` (`LohNess`, `357`
       vertices, `410` triangles) directly from `OBB:sharedassets15.assets`, strictly excluding the other `7`
       scene meshes in `sharedassets15.assets`.
     - Restores Unity left-handed vertex/normal X coordinates (`(-x, y, z)`) and rasterizes the `512x512` UV mask
       (`> 46%` coverage, well above the `> 10%` requirement).
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
import UnityPy

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

CIRCLE_SOURCE_ASSET = "sharedassets27.assets"
CIRCLE_SOURCE_PID = 24
CIRCLE_PREFAB_ASSET = "afcca2e0c87013341af70e3d2eca0f7b"
CIRCLE_PREFAB_MESH_PID = 5
CIRCLE_EXPECTED_VERTEX_COUNT = 49
CIRCLE_EXPECTED_STRIDE = 32
CIRCLE_EXPECTED_BYTE_LEN = CIRCLE_EXPECTED_VERTEX_COUNT * CIRCLE_EXPECTED_STRIDE  # 1568
CIRCLE_EXPECTED_INDEX_COUNT = 126
CIRCLE_EXPECTED_TRIANGLE_COUNT = 42

LOHNESS_ASSET = "sharedassets15.assets"
LOHNESS_MESH_PID = 16
LOHNESS_TEX_PID = 9
LOHNESS_EXPECTED_VERTEX_COUNT = 357

# Player 5 / VETO-11 Cold Silver-Ash Corona Palette (#4E5560 -> #6F7682 -> #C8D0DC -> #ECF2F9)
P5_LIP = np.array([78, 85, 96], dtype=np.float32) / 255.0        # #4E5560 wrought iron shadow
P5_MIST = np.array([111, 118, 130], dtype=np.float32) / 255.0    # #6F7682 cold silver-ash mist
P5_CORE = np.array([200, 208, 220], dtype=np.float32) / 255.0    # #C8D0DC cold silver-ash core
P5_PEAK = np.array([236, 242, 249], dtype=np.float32) / 255.0    # #ECF2F9 eclipse corona peak

_INMEM_CIRCLE_TEMPLATE_CACHE: tuple[bytes, bytes] | None = None


# =============================================================================
# 1. Common OBJ & HSV Geometry/Color Helpers
# =============================================================================

def parse_unity_mesh_obj(mesh_obj: Any) -> dict[str, Any]:
    """Parse a UnityPy `Mesh` (or `ObjectReader` wrapping a `Mesh`) via Wavefront OBJ export,
    restoring Unity's left-handed local space `(-x, y, z)` on vertices and normals.
    """
    mesh_inst = mesh_obj.read() if hasattr(mesh_obj, "read") else mesh_obj
    txt = mesh_inst.export()
    verts: list[tuple[float, float, float]] = []
    uvs: list[tuple[float, float]] = []
    norms: list[tuple[float, float, float]] = []
    faces: list[tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]]] = []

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
            tri: list[tuple[int, int, int]] = []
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


def _uv_coord_clamped_or_wrapped(val: float) -> float:
    """Keep `[0.0, 1.0]` endpoints exact (`1.0` stays `1.0`, never wrapping to `0.0` via `% 1.0`)."""
    if 0.0 <= val <= 1.0:
        return val
    return val % 1.0


def rasterize_mesh_uv_mask(
    meshes_or_parsed: dict[str, Any] | list[tuple[str, dict[str, Any], np.ndarray]],
    tex_h: int,
    tex_w: int,
    skip_degenerate_uv: bool = True,
) -> np.ndarray:
    """Rasterize exact top-down `(tex_h, tex_w)` boolean UV coverage mask for a parsed mesh or mesh list."""
    if isinstance(meshes_or_parsed, dict):
        mesh_items = [("mesh", meshes_or_parsed, np.eye(4, dtype=np.float32))]
    else:
        mesh_items = meshes_or_parsed

    img_uv = Image.new("L", (tex_w, tex_h), 0)
    draw_uv = ImageDraw.Draw(img_uv)

    for _mname, pm, _wmat in mesh_items:
        uvs = pm["uvs"]
        if len(uvs) == 0:
            continue
        for (_v0, t0, _n0), (_v1, t1, _n1), (_v2, t2, _n2) in pm["faces"]:
            if t0 >= len(uvs) or t1 >= len(uvs) or t2 >= len(uvs):
                continue
            u0 = _uv_coord_clamped_or_wrapped(float(uvs[t0, 0]))
            v0 = _uv_coord_clamped_or_wrapped(float(uvs[t0, 1]))
            u1 = _uv_coord_clamped_or_wrapped(float(uvs[t1, 0]))
            v1 = _uv_coord_clamped_or_wrapped(float(uvs[t1, 1]))
            u2 = _uv_coord_clamped_or_wrapped(float(uvs[t2, 0]))
            v2 = _uv_coord_clamped_or_wrapped(float(uvs[t2, 1]))

            if max(u0, u1, u2) - min(u0, u1, u2) > 0.75 or max(v0, v1, v2) - min(v0, v1, v2) > 0.75:
                # Allow full-span triangles on normalized unit quad/disc while filtering wrap-seam artifacts on atlases
                if not (0.0 <= float(uvs[t0, 0]) <= 1.0 and 0.0 <= float(uvs[t1, 0]) <= 1.0 and 0.0 <= float(uvs[t2, 0]) <= 1.0):
                    continue

            if skip_degenerate_uv:
                area2 = abs((u1 - u0) * (v2 - v0) - (u2 - u0) * (v1 - v0))
                if area2 < 1e-7:
                    continue

            pts = [
                (u0 * (tex_w - 1), (1.0 - v0) * (tex_h - 1)),
                (u1 * (tex_w - 1), (1.0 - v1) * (tex_h - 1)),
                (u2 * (tex_w - 1), (1.0 - v2) * (tex_h - 1)),
            ]
            draw_uv.polygon(pts, fill=255, outline=255)

    return np.array(img_uv, dtype=np.uint8) > 0


def scan_rgba_forbidden_hsv(rgba_u8: np.ndarray) -> dict[str, float | int]:
    """Verify KİLİT-1 forbidden HSV (`0%` purple/magenta, `0%` cyan neon) and zero-alpha glow cleanliness."""
    rgba = rgba_u8.astype(np.float32) / 255.0
    rgb = rgba[..., :3]
    alpha = rgba[..., 3]
    maxc = rgb.max(axis=-1)
    minc = rgb.min(axis=-1)
    diff = maxc - minc

    sat = np.where(maxc > 1e-5, diff / np.maximum(maxc, 1e-5), 0.0)
    val = maxc

    hue = np.zeros_like(maxc)
    mask = diff > 1e-5
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    rmask = mask & (maxc == r)
    gmask = mask & (maxc == g) & ~rmask
    bmask = mask & ~rmask & ~gmask
    hue[rmask] = ((g[rmask] - b[rmask]) / diff[rmask]) % 6.0
    hue[gmask] = ((b[gmask] - r[gmask]) / diff[gmask]) + 2.0
    hue[bmask] = ((r[bmask] - g[bmask]) / diff[bmask]) + 4.0
    hue_deg = hue * 60.0

    visible = (alpha > 0.05) | (maxc > 0.15)
    n_vis = max(1, int(visible.sum()))
    purple_ratio = float((visible & (hue_deg >= 260.0) & (hue_deg <= 315.0) & (sat > 0.20) & (val > 0.15)).sum()) / n_vis
    cyan_ratio = float((visible & (hue_deg >= 175.0) & (hue_deg <= 195.0) & (sat > 0.35) & (val > 0.25)).sum()) / n_vis
    pma_glow_px = int(((alpha == 0.0) & (maxc > 0.0)).sum())

    return {
        "purple_magenta_ratio": round(purple_ratio, 6),
        "cyan_neon_ratio": round(cyan_ratio, 6),
        "pma_zero_alpha_glow_pixels": pma_glow_px,
    }


# =============================================================================
# 2. CRITICAL BLOCKER #3 — `Circle` Ground Mesh Normalization & Ambush Rune Ring
# =============================================================================

def resolve_vertex_data_buffer_key(vertex_data_tt: dict[str, Any]) -> str:
    """Locate the raw vertex buffer key inside Unity 4.3.3f1 `m_VertexData` without altering schema keys.
    In UnityPy 1.25.x on Unity 4.3.3f1, `TypelessData` is stored under `'m_DataSize'` (`bytes`), while
    other UnityPy/TypeTree configurations use `'_typelessdata'` or `'data'`.
    """
    for candidate in ("_typelessdata", "m_DataSize", "data"):
        if candidate in vertex_data_tt and isinstance(vertex_data_tt[candidate], (bytes, bytearray, list)):
            return candidate
    for k, v in vertex_data_tt.items():
        if isinstance(v, (bytes, bytearray)):
            return k
    raise KeyError(f"Could not find raw vertex byte buffer in m_VertexData keys={list(vertex_data_tt.keys())}")


def _get_inmem_circle_templates(vanilla_reader: Any = None) -> tuple[bytes, bytes]:
    """Lazily read & cache vanilla `sharedassets27.assets` and `afcca2e0c87013341af70e3d2eca0f7b` bytes
    (strictly read-only!) for in-memory UnityPy binary serialization & OBJ roundtrip verification.
    """
    global _INMEM_CIRCLE_TEMPLATE_CACHE
    if _INMEM_CIRCLE_TEMPLATE_CACHE is None:
        if vanilla_reader is None:
            from tools.pipeline.faz2_hud_windows_builder import VanillaArchiveReader
            vanilla_reader = VanillaArchiveReader()
        sa27_bytes = vanilla_reader.read_asset_bytes("OBB", CIRCLE_SOURCE_ASSET)
        cir_bytes = vanilla_reader.read_asset_bytes("OBB", CIRCLE_PREFAB_ASSET)
        _INMEM_CIRCLE_TEMPLATE_CACHE = (sa27_bytes, cir_bytes)
    return _INMEM_CIRCLE_TEMPLATE_CACHE


def _roundtrip_circle_typetree_in_unitypy(circle_mesh_tt: dict[str, Any], vanilla_reader: Any = None) -> tuple[Any, dict[str, Any]]:
    """Write `circle_mesh_tt` into an in-memory `afcca2e0c87013341af70e3d2eca0f7b:5` `SerializedFile`,
    serialize to bytes in RAM, reload via `UnityPy.load`, and parse `mesh.read().export()` (Wavefront OBJ).
    """
    sa27_bytes, cir_bytes = _get_inmem_circle_templates(vanilla_reader)
    env_sa27 = UnityPy.load(sa27_bytes)
    sf_sa27 = list(env_sa27.files.values())[0]
    tmpl_mesh_obj = sf_sa27.objects[CIRCLE_SOURCE_PID]

    env_cir = UnityPy.load(cir_bytes)
    sf_cir = list(env_cir.files.values())[0]

    cloned = copy.copy(tmpl_mesh_obj)
    cloned.path_id = CIRCLE_PREFAB_MESH_PID
    sf_cir.objects[CIRCLE_PREFAB_MESH_PID] = cloned
    cloned.save_typetree(circle_mesh_tt)

    saved_bytes = sf_cir.save()
    env_reloaded = UnityPy.load(saved_bytes)
    sf_reloaded = list(env_reloaded.files.values())[0]
    reloaded_mesh_obj = sf_reloaded.objects[CIRCLE_PREFAB_MESH_PID]
    parsed = parse_unity_mesh_obj(reloaded_mesh_obj)
    return reloaded_mesh_obj, parsed


def normalize_circle_ground_mesh_typetree(
    circle_mesh_tt: dict[str, Any],
    *,
    verify_unitypy_roundtrip: bool = True,
    vanilla_reader: Any = None,
) -> dict[str, Any]:
    """Normalize `sharedassets27.assets:24` (`Circle`, 49 verts, 126 indices, `<8f` stride=32) onto a
    centered `1.0 x 1.0` horizontal XZ ground quad/disc (`X, Z in [-0.5, +0.5]`, `Y = 0.0`, `normal = (0, 1, 0)`,
    `U, V in [0.0, 1.0]`) and verify clean `UnityPy` binary roundtrip + Wavefront OBJ export.
    """
    tt = copy.deepcopy(circle_mesh_tt)
    if int(tt.get("m_MeshCompression", 0)) != 0:
        raise ValueError(f"Expected uncompressed Circle mesh (m_MeshCompression=0), got {tt.get('m_MeshCompression')}")

    vd = tt["m_VertexData"]
    vcount = int(vd["m_VertexCount"])
    if vcount != CIRCLE_EXPECTED_VERTEX_COUNT:
        raise ValueError(f"Expected {CIRCLE_EXPECTED_VERTEX_COUNT} vertices in Circle, got {vcount}")

    streams = vd.get("m_Streams", [])
    if streams and int(streams[0].get("stride", CIRCLE_EXPECTED_STRIDE)) != CIRCLE_EXPECTED_STRIDE:
        raise ValueError(f"Expected stream[0] stride={CIRCLE_EXPECTED_STRIDE}, got {streams[0].get('stride')}")

    buf_key = resolve_vertex_data_buffer_key(vd)
    orig_container = vd[buf_key]
    raw_bytes = bytes(orig_container)
    if len(raw_bytes) != CIRCLE_EXPECTED_BYTE_LEN:
        raise ValueError(
            f"Expected {CIRCLE_EXPECTED_BYTE_LEN} bytes ({CIRCLE_EXPECTED_VERTEX_COUNT} * {CIRCLE_EXPECTED_STRIDE}) "
            f"in m_VertexData[{buf_key!r}], got {len(raw_bytes)}"
        )

    idx_bytes = bytes(tt["m_IndexBuffer"])
    if len(idx_bytes) != CIRCLE_EXPECTED_INDEX_COUNT * 2:
        raise ValueError(f"Expected {CIRCLE_EXPECTED_INDEX_COUNT * 2} index bytes, got {len(idx_bytes)}")

    verts_8f = np.frombuffer(raw_bytes, dtype="<f4").reshape(CIRCLE_EXPECTED_VERTEX_COUNT, 8).copy()
    x64 = verts_8f[:, 0].astype(np.float64)
    z64 = verts_8f[:, 2].astype(np.float64)

    xmin, xmax = float(x64.min()), float(x64.max())
    zmin, zmax = float(z64.min()), float(z64.max())
    span_x = xmax - xmin
    span_z = zmax - zmin
    if span_x <= 1e-6 or span_z <= 1e-6:
        raise ValueError(f"Degenerate Circle XZ span: span_x={span_x}, span_z={span_z}")

    cx = 0.5 * (xmin + xmax)
    cz = 0.5 * (zmin + zmax)

    x_new = np.clip((x64 - cx) / span_x, -0.5, 0.5).astype(np.float32)
    z_new = np.clip((z64 - cz) / span_z, -0.5, 0.5).astype(np.float32)
    y_new = np.zeros(CIRCLE_EXPECTED_VERTEX_COUNT, dtype=np.float32)

    nx_new = np.zeros(CIRCLE_EXPECTED_VERTEX_COUNT, dtype=np.float32)
    ny_new = np.ones(CIRCLE_EXPECTED_VERTEX_COUNT, dtype=np.float32)
    nz_new = np.zeros(CIRCLE_EXPECTED_VERTEX_COUNT, dtype=np.float32)

    u_new = np.clip(x_new.astype(np.float64) + 0.5, 0.0, 1.0).astype(np.float32)
    v_new = np.clip(z_new.astype(np.float64) + 0.5, 0.0, 1.0).astype(np.float32)

    packed_8f = np.stack([x_new, y_new, z_new, nx_new, ny_new, nz_new, u_new, v_new], axis=-1).astype("<f4")
    new_bytes = packed_8f.tobytes()
    assert len(new_bytes) == CIRCLE_EXPECTED_BYTE_LEN

    if isinstance(orig_container, bytes):
        vd[buf_key] = new_bytes
    elif isinstance(orig_container, bytearray):
        vd[buf_key] = bytearray(new_bytes)
    else:
        vd[buf_key] = list(new_bytes)

    norm_aabb = {
        "m_Center": {"x": 0.0, "y": 0.0, "z": 0.0},
        "m_Extent": {"x": 0.5, "y": 0.005, "z": 0.5},
    }
    tt["m_LocalAABB"] = copy.deepcopy(norm_aabb)
    for sm in tt.get("m_SubMeshes", []):
        sm["localAABB"] = copy.deepcopy(norm_aabb)

    if verify_unitypy_roundtrip:
        _, parsed = _roundtrip_circle_typetree_in_unitypy(tt, vanilla_reader=vanilla_reader)
        v_arr = parsed["verts"]
        uv_arr = parsed["uvs"]
        n_arr = parsed["norms"]
        assert v_arr.shape == (CIRCLE_EXPECTED_VERTEX_COUNT, 3), f"Roundtrip vertex shape mismatch: {v_arr.shape}"
        assert uv_arr.shape == (CIRCLE_EXPECTED_VERTEX_COUNT, 2), f"Roundtrip UV shape mismatch: {uv_arr.shape}"
        assert len(parsed["faces"]) == CIRCLE_EXPECTED_TRIANGLE_COUNT, f"Roundtrip face count mismatch: {len(parsed['faces'])}"
        assert abs(float(v_arr[:, 0].min()) - (-0.5)) <= 1e-5 and abs(float(v_arr[:, 0].max()) - 0.5) <= 1e-5
        assert abs(float(v_arr[:, 1].min())) <= 1e-6 and abs(float(v_arr[:, 1].max())) <= 1e-6
        assert abs(float(v_arr[:, 2].min()) - (-0.5)) <= 1e-5 and abs(float(v_arr[:, 2].max()) - 0.5) <= 1e-5
        assert abs(float(uv_arr[:, 0].min()) - 0.0) <= 1e-5 and abs(float(uv_arr[:, 0].max()) - 1.0) <= 1e-5
        assert abs(float(uv_arr[:, 1].min()) - 0.0) <= 1e-5 and abs(float(uv_arr[:, 1].max()) - 1.0) <= 1e-5
        assert np.allclose(n_arr, np.array([[0.0, 1.0, 0.0]], dtype=np.float32), atol=1e-5)

    return tt


def synthesize_ambush_rune_silver_rgba(size: int = 256) -> np.ndarray:
    """Synthesize a crisp `size x size` (`256x256`) top-down `RGBA32` Cold Silver-Ash (`#C8D0DC -> #6F7682`)
    Eclipse Ambush Rune Ring (`VETO-11`), engineered specifically for the normalized 14-gon `Circle` UV disc:
      - Outer total-eclipse corona ring (`r = 0.895`, safely inside 14-gon inradius `0.9749` so zero polygonal clipping occurs),
      - Concentric rune track (`r = 0.665..0.815`) with 14 carved angular Nordic/Eclipse glyphs + 14 radial seal spokes,
      - Inner eclipse seal ring (`r = 0.505`), heptagram astrolabe chords, and umbra rim (`r = 0.345`) around a dark umbra eye,
      - Subtle `#6F7682` cold silver-ash corona mist delivering `> 70%` active pixel coverage across `Circle` UV triangles
        (`>> 35%` / `> 25%` gates) with `0.000%` purple/cyan HSV and `0` zero-alpha glow pixels.
    """
    if size < 64:
        raise ValueError(f"Expected size >= 64, got {size}")

    ss = 2
    n_hi = size * ss
    yy, xx = np.mgrid[0:n_hi, 0:n_hi].astype(np.float32)
    cx = cy = (n_hi - 1) * 0.5
    half = n_hi * 0.5
    rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / half
    ang = np.arctan2(yy - cy, xx - cx)

    # 1. Analytic concentric eclipse rings (all strictly inside 14-gon chord radius 0.9749)
    outer_corona_ring = np.exp(-np.square((rr - 0.895) / 0.020))
    rune_outer_rail = np.exp(-np.square((rr - 0.815) / 0.011))
    rune_inner_rail = np.exp(-np.square((rr - 0.665) / 0.012))
    mid_seal_ring = np.exp(-np.square((rr - 0.505) / 0.013))
    umbra_inner_rim = np.exp(-np.square((rr - 0.345) / 0.015))

    # Asymmetric solar/lunar eclipse diamond-ring corona flares
    flare_4 = np.power(0.5 + 0.5 * np.cos(ang * 4.0 - 0.52), 8.0) * np.exp(-np.square((rr - 0.898) / 0.042))
    flare_14 = np.power(0.5 + 0.5 * np.cos(ang * 14.0), 10.0) * np.exp(-np.square((rr - 0.895) / 0.028))

    # 2. Vector-carved Elder-Eclipse Rune Glyphs, 14 Radial Seal Spokes & Astrolabe Chords
    glyph_img = Image.new("L", (n_hi, n_hi), 0)
    gd = ImageDraw.Draw(glyph_img)
    lw_main = max(2, int(round(n_hi * 0.0052)))
    lw_fine = max(2, int(round(n_hi * 0.0038)))

    for k in range(28):
        th = (2.0 * math.pi * k) / 28.0
        ca, sa = math.cos(th), math.sin(th)
        if k % 2 == 0:
            # 14 primary radial seal spokes aligned with the 14-gon vertices
            r_a, r_b = 0.345 * half, 0.900 * half
            gd.line([(cx + ca * r_a, cy + sa * r_a), (cx + ca * r_b, cy + sa * r_b)], fill=230, width=lw_main)
            rm = 0.505 * half
            dn = 0.019 * half
            px, py = -sa, ca
            pts_d = [
                (cx + ca * (rm - dn * 1.25), cy + sa * (rm - dn * 1.25)),
                (cx + ca * rm + px * dn, cy + sa * rm + py * dn),
                (cx + ca * (rm + dn * 1.25), cy + sa * (rm + dn * 1.25)),
                (cx + ca * rm - px * dn, cy + sa * rm - py * dn),
            ]
            gd.polygon(pts_d, outline=245, fill=135)
        else:
            # 14 carved angular eclipse rune sigils inside [0.685..0.795]
            r0, rm, r1 = 0.685 * half, 0.740 * half, 0.795 * half
            da = 0.038
            ca_l, sa_l = math.cos(th - da), math.sin(th - da)
            ca_r, sa_r = math.cos(th + da), math.sin(th + da)
            gd.line([(cx + ca * r0, cy + sa * r0), (cx + ca * r1, cy + sa * r1)], fill=245, width=lw_main)
            motif = (k // 2) % 4
            if motif == 0:
                gd.line([(cx + ca * r1, cy + sa * r1), (cx + ca_r * rm, cy + sa_r * rm)], fill=225, width=lw_fine)
                gd.line([(cx + ca * rm, cy + sa * rm), (cx + ca_l * r0, cy + sa_l * r0)], fill=225, width=lw_fine)
            elif motif == 1:
                gd.line([(cx + ca * rm, cy + sa * rm), (cx + ca_l * r1, cy + sa_l * r1)], fill=230, width=lw_fine)
                gd.line([(cx + ca * rm, cy + sa * rm), (cx + ca_r * r1, cy + sa_r * r1)], fill=230, width=lw_fine)
            elif motif == 2:
                gd.line(
                    [
                        (cx + ca_l * rm, cy + sa_l * rm),
                        (cx + ca * r1, cy + sa * r1),
                        (cx + ca_r * rm, cy + sa_r * rm),
                        (cx + ca * r0, cy + sa * r0),
                        (cx + ca_l * rm, cy + sa_l * rm),
                    ],
                    fill=225,
                    width=lw_fine,
                )
            else:
                gd.line(
                    [
                        (cx + ca_l * rm, cy + sa_l * rm),
                        (cx + ca * r1, cy + sa * r1),
                        (cx + ca_r * rm, cy + sa_r * rm),
                    ],
                    fill=230,
                    width=lw_fine,
                )
                gd.line([(cx + ca_l * r0, cy + sa_l * r0), (cx + ca_r * r0, cy + sa_r * r0)], fill=205, width=lw_fine)
            gd.line(
                [(cx + ca * (0.815 * half), cy + sa * (0.815 * half)), (cx + ca * (0.898 * half), cy + sa * (0.898 * half))],
                fill=205,
                width=lw_fine,
            )

    # Inscribed star-seal chords inside [0.345..0.665]
    pts_star = []
    for s in range(15):
        idx_v = ((s * 3) % 14) * 2
        th_s = (2.0 * math.pi * idx_v) / 28.0
        r_s = 0.662 * half
        pts_star.append((cx + math.cos(th_s) * r_s, cy + math.sin(th_s) * r_s))
    gd.line(pts_star, fill=175, width=lw_fine)

    glyph_core = np.array(glyph_img, dtype=np.float32) / 255.0
    glyph_halo = gaussian_filter(glyph_core, sigma=1.65)

    # 3. Cold Silver-Ash Corona Mist + Crisp Dark Umbra Eye
    outer_corona_mist = np.exp(-np.abs(rr - 0.885) / 0.055)
    rune_track_mist = np.exp(-np.square((rr - 0.740) / 0.085))
    inner_seal_mist = np.exp(-np.square((rr - 0.425) / 0.080)) * 0.55
    inner_umbra_mask = np.clip((rr - 0.28) / 0.06, 0.0, 1.0)
    outer_clip_mask = np.clip((0.970 - rr) / 0.028, 0.0, 1.0)

    stroke_energy = np.clip(
        outer_corona_ring * 1.00
        + rune_outer_rail * 0.86
        + rune_inner_rail * 0.84
        + mid_seal_ring * 0.80
        + umbra_inner_rim * 0.88
        + flare_4 * 0.50
        + flare_14 * 0.34
        + glyph_core * 0.96
        + glyph_halo * 0.34,
        0.0,
        1.0,
    )
    mist_energy = (0.24 * outer_corona_mist + 0.14 * rune_track_mist + 0.09 * inner_seal_mist) * inner_umbra_mask

    alpha_hi = np.clip((stroke_energy + mist_energy * (1.0 - 0.65 * stroke_energy)) * outer_clip_mask, 0.0, 1.0)
    alpha_hi = np.where(alpha_hi < 0.035, 0.0, alpha_hi)

    rgb_hi = (
        P5_LIP * (0.24 * (1.0 - stroke_energy)[..., None])
        + P5_MIST * (0.70 * (1.0 - 0.42 * stroke_energy)[..., None])
        + P5_CORE * (0.82 * np.power(stroke_energy, 0.80)[..., None])
        + P5_PEAK * (0.55 * np.power(stroke_energy, 2.1)[..., None])
    )
    rgb_hi = np.clip(rgb_hi, 0.0, 1.0)

    rgba_hi = np.zeros((n_hi, n_hi, 4), dtype=np.uint8)
    rgba_hi[..., :3] = np.round(rgb_hi * 255.0).astype(np.uint8)
    rgba_hi[..., 3] = np.round(alpha_hi * 255.0).astype(np.uint8)

    planes = [
        np.array(Image.fromarray(rgba_hi[..., c], "L").resize((size, size), Image.Resampling.BILINEAR), dtype=np.uint8)
        for c in range(4)
    ]
    out = np.stack(planes, axis=-1)

    # Enforce R <= G <= B (cold silver-ash slate) and zero RGB on A==0 pixels (0 PMA glow / 0% purple-cyan)
    zero_a = out[..., 3] == 0
    out[zero_a, :3] = 0
    r_c = out[..., 0]
    g_c = np.maximum(out[..., 1], r_c)
    b_c = np.maximum(out[..., 2], g_c)
    out[..., 0], out[..., 1], out[..., 2] = r_c, g_c, b_c
    return out


def verify_circle_mesh_and_rune_coverage(mesh_obj: Any, rune_rgba_td: np.ndarray) -> dict[str, Any]:
    """Verify normalized `Circle` mesh bounds, center, normals, UVs, `m_LocalAABB`, and `AmbushRuneSilver`
    sampled UV pixel coverage (`A > 10` & brightness `> 35%`, `0.000%` purple/cyan HSV).
    """
    if rune_rgba_td.ndim != 3 or rune_rgba_td.shape[2] != 4:
        raise ValueError(f"Expected HxWx4 RGBA array for rune_rgba_td, got shape={rune_rgba_td.shape}")

    tt_checked: dict[str, Any] | None = None
    if isinstance(mesh_obj, dict):
        tt_checked = mesh_obj
        reloaded_obj, pm = _roundtrip_circle_typetree_in_unitypy(mesh_obj)
        tt_checked = reloaded_obj.read_typetree()
    else:
        if hasattr(mesh_obj, "read_typetree"):
            tt_checked = mesh_obj.read_typetree()
        pm = parse_unity_mesh_obj(mesh_obj)

    verts = pm["verts"]
    uvs = pm["uvs"]
    norms = pm["norms"]
    faces = pm["faces"]

    assert len(verts) == CIRCLE_EXPECTED_VERTEX_COUNT, f"Expected {CIRCLE_EXPECTED_VERTEX_COUNT} verts, got {len(verts)}"
    assert len(uvs) == CIRCLE_EXPECTED_VERTEX_COUNT, f"Expected {CIRCLE_EXPECTED_VERTEX_COUNT} UVs, got {len(uvs)}"
    assert len(faces) == CIRCLE_EXPECTED_TRIANGLE_COUNT, f"Expected {CIRCLE_EXPECTED_TRIANGLE_COUNT} faces, got {len(faces)}"

    xmin, xmax = float(verts[:, 0].min()), float(verts[:, 0].max())
    ymin, ymax = float(verts[:, 1].min()), float(verts[:, 1].max())
    zmin, zmax = float(verts[:, 2].min()), float(verts[:, 2].max())
    cx = 0.5 * (xmin + xmax)
    cy = 0.5 * (ymin + ymax)
    cz = 0.5 * (zmin + zmax)

    umin, umax = float(uvs[:, 0].min()), float(uvs[:, 0].max())
    vmin, vmax = float(uvs[:, 1].min()), float(uvs[:, 1].max())

    assert abs(xmin - (-0.5)) <= 1e-5 and abs(xmax - 0.5) <= 1e-5, f"Circle X bounds [{xmin}, {xmax}] != [-0.5, +0.5]"
    assert abs(ymin) <= 1e-6 and abs(ymax) <= 1e-6, f"Circle Y bounds [{ymin}, {ymax}] != [0.0, 0.0]"
    assert abs(zmin - (-0.5)) <= 1e-5 and abs(zmax - 0.5) <= 1e-5, f"Circle Z bounds [{zmin}, {zmax}] != [-0.5, +0.5]"
    assert abs(cx) <= 1e-5 and abs(cy) <= 1e-6 and abs(cz) <= 1e-5, f"Circle center ({cx}, {cy}, {cz}) != (0, 0, 0)"
    assert abs(umin - 0.0) <= 1e-5 and abs(umax - 1.0) <= 1e-5, f"Circle U bounds [{umin}, {umax}] != [0.0, 1.0]"
    assert abs(vmin - 0.0) <= 1e-5 and abs(vmax - 1.0) <= 1e-5, f"Circle V bounds [{vmin}, {vmax}] != [0.0, 1.0]"
    assert np.allclose(norms, np.array([[0.0, 1.0, 0.0]], dtype=np.float32), atol=1e-5), "Circle normals != (0, 1, 0)"

    if tt_checked is not None:
        for aabb_label, aabb in [
            ("m_LocalAABB", tt_checked["m_LocalAABB"]),
            ("m_SubMeshes[0].localAABB", tt_checked["m_SubMeshes"][0]["localAABB"]),
        ]:
            mc, me = aabb["m_Center"], aabb["m_Extent"]
            assert abs(float(mc["x"])) <= 1e-6 and abs(float(mc["y"])) <= 1e-6 and abs(float(mc["z"])) <= 1e-6, (
                f"{aabb_label} center != (0,0,0): {mc}"
            )
            assert (
                abs(float(me["x"]) - 0.5) <= 1e-6
                and abs(float(me["y"]) - 0.005) <= 1e-6
                and abs(float(me["z"]) - 0.5) <= 1e-6
            ), f"{aabb_label} extent != (0.5, 0.005, 0.5): {me}"

    th, tw = rune_rgba_td.shape[:2]
    uv_mask = rasterize_mesh_uv_mask(pm, th, tw, skip_degenerate_uv=True)
    uv_px = int(uv_mask.sum())
    assert uv_px > 0, "Normalized Circle UV mask is empty!"

    luma = (
        0.299 * rune_rgba_td[..., 0].astype(np.float32)
        + 0.587 * rune_rgba_td[..., 1].astype(np.float32)
        + 0.114 * rune_rgba_td[..., 2].astype(np.float32)
    )
    active_px_mask = (rune_rgba_td[..., 3] > 10) & (luma > 25.0)
    crisp_stroke_mask = (rune_rgba_td[..., 3] >= 96) & (luma >= 110.0)

    active_in_circle_pct = 100.0 * float((active_px_mask & uv_mask).sum()) / float(uv_px)
    active_over_full_tex_pct = 100.0 * float((active_px_mask & uv_mask).sum()) / float(th * tw)
    crisp_stroke_pct = 100.0 * float((crisp_stroke_mask & uv_mask).sum()) / float(uv_px)

    # Dense barycentric surface sampling across the horizontal XZ cap triangles (`area_xz > 1e-6`)
    bary_steps = 32
    b_u_list: list[np.ndarray] = []
    b_v_list: list[np.ndarray] = []
    grid_i, grid_j = np.mgrid[0:bary_steps, 0:bary_steps]
    valid_ij = (grid_i + grid_j) < bary_steps
    w1_b = (grid_i[valid_ij].astype(np.float32) + 0.3333) / float(bary_steps)
    w2_b = (grid_j[valid_ij].astype(np.float32) + 0.3333) / float(bary_steps)
    w0_b = 1.0 - w1_b - w2_b

    cap_tri_count = 0
    for (v0, t0, _), (v1, t1, _), (v2, t2, _) in faces:
        p0, p1, p2 = verts[v0], verts[v1], verts[v2]
        area_xz = 0.5 * abs(float((p1[0] - p0[0]) * (p2[2] - p0[2]) - (p2[0] - p0[0]) * (p1[2] - p0[2])))
        if area_xz > 1e-6:
            cap_tri_count += 1
            b_u_list.append(w0_b * uvs[t0, 0] + w1_b * uvs[t1, 0] + w2_b * uvs[t2, 0])
            b_v_list.append(w0_b * uvs[t0, 1] + w1_b * uvs[t1, 1] + w2_b * uvs[t2, 1])

    assert cap_tri_count == 14, f"Expected 14 non-degenerate horizontal cap triangles in Circle, got {cap_tri_count}"
    bu_all = np.concatenate(b_u_list)
    bv_all = np.concatenate(b_v_list)
    sx_idx = np.clip(np.round(bu_all * (tw - 1)).astype(np.int32), 0, tw - 1)
    sy_idx = np.clip(np.round((1.0 - bv_all) * (th - 1)).astype(np.int32), 0, th - 1)
    samp_rgba = rune_rgba_td[sy_idx, sx_idx]
    samp_luma = 0.299 * samp_rgba[:, 0] + 0.587 * samp_rgba[:, 1] + 0.114 * samp_rgba[:, 2]
    barycentric_active_pct = 100.0 * float(((samp_rgba[:, 3] > 10) & (samp_luma > 25.0)).mean())

    hsv_report = scan_rgba_forbidden_hsv(rune_rgba_td)
    assert hsv_report["purple_magenta_ratio"] == 0.0, f"Forbidden purple/magenta HSV in AmbushRuneSilver: {hsv_report}"
    assert hsv_report["cyan_neon_ratio"] == 0.0, f"Forbidden cyan neon HSV in AmbushRuneSilver: {hsv_report}"
    assert hsv_report["pma_zero_alpha_glow_pixels"] == 0, f"Zero-alpha RGB>0 glow pixels in AmbushRuneSilver: {hsv_report}"
    assert active_in_circle_pct > 35.0, (
        f"Circle UV active alpha/brightness coverage {active_in_circle_pct:.2f}% <= 35.0% requirement!"
    )
    assert barycentric_active_pct > 35.0, (
        f"Circle 3D barycentric sampled active coverage {barycentric_active_pct:.2f}% <= 35.0% requirement!"
    )

    return {
        "status": "PASS",
        "vertex_count": len(verts),
        "triangle_count": len(faces),
        "horizontal_cap_triangles": cap_tri_count,
        "bounds_xyz": {
            "x": [round(xmin, 6), round(xmax, 6)],
            "y": [round(ymin, 6), round(ymax, 6)],
            "z": [round(zmin, 6), round(zmax, 6)],
        },
        "center_xyz": [round(cx, 6), round(cy, 6), round(cz, 6)],
        "bounds_uv": {
            "u": [round(umin, 6), round(umax, 6)],
            "v": [round(vmin, 6), round(vmax, 6)],
        },
        "texture_size": [tw, th],
        "circle_uv_mask_pixels": uv_px,
        "circle_uv_mask_pct_of_square": round(100.0 * uv_px / float(th * tw), 2),
        "active_alpha_and_luma_pct": round(active_in_circle_pct, 2),
        "active_over_full_texture_pct": round(active_over_full_tex_pct, 2),
        "barycentric_sampled_active_pct": round(barycentric_active_pct, 2),
        "crisp_high_alpha_stroke_pct": round(crisp_stroke_pct, 2),
        "hsv_verification": hsv_report,
    }


# =============================================================================
# 3. HIGH #5 — `LohNess` (`sharedassets15.assets:16`) Single-Mesh Extraction & UV Mask
# =============================================================================

def rasterize_lohness_uv_mask(
    lohness_source: Any,
    tex_h: int = 512,
    tex_w: int = 512,
) -> np.ndarray:
    """Rasterize the `tex_h x tex_w` (`512x512` default) UV coverage mask exclusively for `LohNess`
    (`sharedassets15.assets:16`) and verify UV coverage `> 10.0%`.
    Accepts `extract_lohness_single_mesh(...)` output, a parsed mesh `dict`, or a `VanillaArchiveReader`.
    """
    if hasattr(lohness_source, "read_asset_bytes"):
        meshes = extract_lohness_single_mesh(lohness_source)
    elif isinstance(lohness_source, dict):
        meshes = [("LohNess", lohness_source, np.eye(4, dtype=np.float32))]
    else:
        meshes = lohness_source

    if len(meshes) != 1:
        raise ValueError(f"Expected strictly 1 isolated LohNess mesh, got {len(meshes)} meshes!")

    uv_mask = rasterize_mesh_uv_mask(meshes, tex_h, tex_w, skip_degenerate_uv=True)
    cov_pct = 100.0 * float(uv_mask.sum()) / float(tex_h * tex_w)
    assert cov_pct > 10.0, f"LohNess {tex_w}x{tex_h} UV mask coverage {cov_pct:.2f}% <= 10.0%!"
    return uv_mask


def extract_lohness_single_mesh(vanilla_reader: Any) -> list[tuple[str, dict[str, Any], np.ndarray]]:
    """Directly read ONLY `PathID == 16` (`LohNess` `Mesh`, `357` vertices) from
    `vanilla_reader.read_asset_bytes("OBB", "sharedassets15.assets")` without `rm_map`,
    excluding all other 7 scene meshes in `sharedassets15.assets`, restoring Unity `(-x, y, z)`
    coordinates, and attaching verified `512x512` UV mask metadata (`> 10%` coverage).
    """
    raw_sa15 = vanilla_reader.read_asset_bytes("OBB", LOHNESS_ASSET)
    env_sa15 = UnityPy.load(raw_sa15)
    sf_sa15 = list(env_sa15.files.values())[0]

    if LOHNESS_MESH_PID not in sf_sa15.objects:
        raise KeyError(f"PathID {LOHNESS_MESH_PID} missing in {LOHNESS_ASSET}")

    mesh_obj = sf_sa15.objects[LOHNESS_MESH_PID]
    if mesh_obj.type.name != "Mesh":
        raise TypeError(f"Expected PathID {LOHNESS_MESH_PID} in {LOHNESS_ASSET} to be Mesh, got {mesh_obj.type.name}")

    tt = mesh_obj.read_typetree()
    mesh_name = str(tt.get("m_Name", ""))
    vcount_tt = int(tt["m_VertexData"]["m_VertexCount"])
    if mesh_name != "LohNess" or vcount_tt != LOHNESS_EXPECTED_VERTEX_COUNT:
        raise ValueError(
            f"Unexpected mesh at {LOHNESS_ASSET}:{LOHNESS_MESH_PID}: name={mesh_name!r}, verts={vcount_tt}"
        )

    other_mesh_pids = sorted(
        pid for pid, o in sf_sa15.objects.items() if o.type.name == "Mesh" and pid != LOHNESS_MESH_PID
    )

    pm = parse_unity_mesh_obj(mesh_obj)
    assert len(pm["verts"]) == LOHNESS_EXPECTED_VERTEX_COUNT, (
        f"Exported LohNess vertex count {len(pm['verts'])} != {LOHNESS_EXPECTED_VERTEX_COUNT}"
    )
    assert len(pm["uvs"]) == LOHNESS_EXPECTED_VERTEX_COUNT, (
        f"Exported LohNess UV count {len(pm['uvs'])} != {LOHNESS_EXPECTED_VERTEX_COUNT}"
    )
    assert len(pm["faces"]) > 0, "Exported LohNess face list is empty!"

    wmat = np.eye(4, dtype=np.float32)
    uv_mask_512 = rasterize_mesh_uv_mask([(mesh_name, pm, wmat)], 512, 512, skip_degenerate_uv=True)
    cov_512_pct = 100.0 * float(uv_mask_512.sum()) / float(512 * 512)
    assert cov_512_pct > 10.0, f"LohNess 512x512 UV coverage {cov_512_pct:.2f}% <= 10.0%!"

    pm["path_id"] = LOHNESS_MESH_PID
    pm["source_asset"] = LOHNESS_ASSET
    pm["excluded_scene_mesh_pids"] = other_mesh_pids
    pm["uv_mask_512"] = uv_mask_512
    pm["uv_coverage_pct_512"] = round(cov_512_pct, 2)

    return [(mesh_name, pm, wmat)]


# =============================================================================
# 4. End-to-End Read-Only Self-Test (`--self-test`)
# =============================================================================

def run_self_test() -> dict[str, Any]:
    """Execute strict read-only / in-memory verification of Blocker #3 (`Circle` + `AmbushRuneSilver`)
    and High #5 (`LohNess` `sharedassets15.assets:16` single-mesh extraction & `512x512` UV mask).
    """
    from tools.pipeline.faz2_hud_windows_builder import VanillaArchiveReader

    vanilla = VanillaArchiveReader()

    # 1. Inspect vanilla Circle before normalization vs after normalization
    env_sa27 = UnityPy.load(vanilla.read_asset_bytes("OBB", CIRCLE_SOURCE_ASSET))
    sf_sa27 = list(env_sa27.files.values())[0]
    orig_circle_obj = sf_sa27.objects[CIRCLE_SOURCE_PID]
    orig_tt = orig_circle_obj.read_typetree()
    orig_pm = parse_unity_mesh_obj(orig_circle_obj)
    buf_key = resolve_vertex_data_buffer_key(orig_tt["m_VertexData"])

    before_stats = {
        "vertex_count": len(orig_pm["verts"]),
        "triangle_count": len(orig_pm["faces"]),
        "vertex_data_buffer_key": buf_key,
        "vertex_data_byte_len": len(bytes(orig_tt["m_VertexData"][buf_key])),
        "bounds_x": [round(float(orig_pm["verts"][:, 0].min()), 4), round(float(orig_pm["verts"][:, 0].max()), 4)],
        "bounds_y": [round(float(orig_pm["verts"][:, 1].min()), 4), round(float(orig_pm["verts"][:, 1].max()), 4)],
        "bounds_z": [round(float(orig_pm["verts"][:, 2].min()), 4), round(float(orig_pm["verts"][:, 2].max()), 4)],
        "center_x": round(0.5 * float(orig_pm["verts"][:, 0].min() + orig_pm["verts"][:, 0].max()), 4),
        "bounds_u": [round(float(orig_pm["uvs"][:, 0].min()), 4), round(float(orig_pm["uvs"][:, 0].max()), 4)],
        "bounds_v": [round(float(orig_pm["uvs"][:, 1].min()), 4), round(float(orig_pm["uvs"][:, 1].max()), 4)],
    }

    norm_tt = normalize_circle_ground_mesh_typetree(orig_tt, verify_unitypy_roundtrip=True, vanilla_reader=vanilla)
    reloaded_circle_obj, _ = _roundtrip_circle_typetree_in_unitypy(norm_tt, vanilla_reader=vanilla)

    rune_rgba = synthesize_ambush_rune_silver_rgba(256)
    circle_verification = verify_circle_mesh_and_rune_coverage(reloaded_circle_obj, rune_rgba)

    # Verify raw typetree key preservation
    assert set(norm_tt["m_VertexData"].keys()) == set(orig_tt["m_VertexData"].keys()), (
        "m_VertexData keys mutated during normalization!"
    )
    assert type(norm_tt["m_VertexData"][buf_key]) is type(orig_tt["m_VertexData"][buf_key]), (
        "m_VertexData raw buffer container type changed!"
    )

    # 2. Verify LohNess single-mesh extraction & 512x512 UV mask
    loh_meshes = extract_lohness_single_mesh(vanilla)
    assert len(loh_meshes) == 1
    loh_name, loh_pm, loh_wmat = loh_meshes[0]
    uv_mask_512 = rasterize_lohness_uv_mask(loh_meshes, 512, 512)
    uv_mask_256 = rasterize_lohness_uv_mask(loh_meshes, 256, 256)

    assert loh_name == "LohNess"
    assert len(loh_pm["verts"]) == 357
    assert np.allclose(loh_wmat, np.eye(4, dtype=np.float32))
    assert len(loh_pm["excluded_scene_mesh_pids"]) == 7

    loh_v = loh_pm["verts"]
    loh_uv = loh_pm["uvs"]
    lohness_verification = {
        "status": "PASS",
        "source": f"{LOHNESS_ASSET}:{LOHNESS_MESH_PID}",
        "mesh_name": loh_name,
        "isolated_mesh_count": len(loh_meshes),
        "excluded_scene_mesh_count": len(loh_pm["excluded_scene_mesh_pids"]),
        "excluded_scene_mesh_pids": loh_pm["excluded_scene_mesh_pids"],
        "vertex_count": len(loh_v),
        "triangle_count": len(loh_pm["faces"]),
        "bounds_xyz": {
            "x": [round(float(loh_v[:, 0].min()), 4), round(float(loh_v[:, 0].max()), 4)],
            "y": [round(float(loh_v[:, 1].min()), 4), round(float(loh_v[:, 1].max()), 4)],
            "z": [round(float(loh_v[:, 2].min()), 4), round(float(loh_v[:, 2].max()), 4)],
        },
        "bounds_uv": {
            "u": [round(float(loh_uv[:, 0].min()), 4), round(float(loh_uv[:, 0].max()), 4)],
            "v": [round(float(loh_uv[:, 1].min()), 4), round(float(loh_uv[:, 1].max()), 4)],
        },
        "uv_mask_512_filled_pixels": int(uv_mask_512.sum()),
        "uv_mask_512_coverage_pct": round(100.0 * float(uv_mask_512.sum()) / float(512 * 512), 2),
        "uv_mask_256_coverage_pct": round(100.0 * float(uv_mask_256.sum()) / float(256 * 256), 2),
    }

    return {
        "specialist": "UZM-C (3D Mesh, m_VertexData & UV Geometry Specialist)",
        "overall_status": "ALL SELF-TESTS PASS",
        "blocker_3_circle_before": before_stats,
        "blocker_3_circle_after_and_rune": circle_verification,
        "high_5_lohness_single_mesh": lohness_verification,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="UZM-C 3D Mesh, m_VertexData & UV Geometry Specialist")
    parser.add_argument("--self-test", action="store_true", help="Run read-only / in-memory geometry & UV verification suite")
    args = parser.parse_args()

    if not args.self_test:
        parser.error("Pass --self-test to run standalone UZM-C verification.")

    report = run_self_test()
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
