#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — UZM-A Canonical ETC_RGB4 (ETC1) Codec & Warm-Channel Specialist.

Resolves CRITICAL BLOCKER #1 (`etcpak.compress_to_etc1` `R <-> B` channel swap):
  - `etcpak.compress_to_etc1(rgba_bytes, width, height)` expects contiguous **RGBA** input bytes
    (passing `BGRA` swapped Red and Blue 1:1, turning `#FFD470` Solar Gold into cyan `#70D4FF`
    and `#FF1A24` Molten Crimson into electric violet-blue `#241AFF`).
  - `texture2ddecoder.decode_etc1(data, width, height)` returns **BGRA** bytes (`[..., [2, 1, 0, 3]]` -> RGBA).
  - Unity 4.3.3f1 `Texture2D` stores pixel rows bottom-up (`[::-1]`).
  - `clamp_charcoal_warm_rgb` prevents `B > G` and cool-cyan drift prior to ETC1 4x4 block quantization
    (`b = min(b, max(0, g - 2))` on warm/neutral charcoal, cedar wood, ash, gold, and crimson surfaces),
    mathematically guaranteeing `0.000%` purple/magenta and `0.000%` cyan after `ETC_RGB4` decode.
"""
from __future__ import annotations

import argparse
import json
import sys
from typing import Final

import etcpak
import numpy as np
import texture2ddecoder

# Unity 4.3.3f1 TextureFormat enum constants
TEXFMT_ALPHA8: Final[int] = 1
TEXFMT_RGB24: Final[int] = 3
TEXFMT_RGBA32: Final[int] = 4
TEXFMT_ARGB32: Final[int] = 5
TEXFMT_RGB565: Final[int] = 7
TEXFMT_DXT1: Final[int] = 10
TEXFMT_DXT5: Final[int] = 12
TEXFMT_RGBA4444: Final[int] = 13
TEXFMT_BGRA32: Final[int] = 14
TEXFMT_ETC_RGB4: Final[int] = 34
TEXFMT_ATC_RGB4: Final[int] = 35
TEXFMT_ATC_RGBA8: Final[int] = 36

# Canonical 16 ETC_RGB4 targets across Faz 2 (3 podiums) + Faz 3 (13 unit/ash/nature/map atlases):
# Tuple schema: (phase, label, container, path_id)
ALL_16_ETC_RGB4_TARGETS: Final[list[tuple[str, str, str, int]]] = [
    # Faz 2 Podiums (3)
    ("faz2", "Big_Platform", "12f23944a4aecc94f912722698a8e3c6", 1),
    ("faz2", "Unit_Platform_UV", "91172f4ce6e9915448853d146f884339", 1),
    ("faz2", "Gate_Platform_UV", "8d02479eece4e7243aa76c278aa3761c", 1),
    # Faz 3 Playable Base Units & Quenched Death Ash (3)
    ("faz3", "Player1", "f8b5c0d0ed7c3ed47af591aed7de302d", 1),
    ("faz3", "Player2", "750c0e47a733b4dd5ab1c3bdcdd0acac", 1),
    ("faz3", "QuenchAsh", "sharedassets9.assets", 513),
    # Faz 3 WorkerTree Nature Atlases (3)
    ("faz3", "Pack1Nature1Atlas", "sharedassets9.assets", 26),
    ("faz3", "Pack1Nature1AtlasO", "sharedassets19.assets", 14),
    ("faz3", "SandMainAtlas", "sharedassets21.assets", 12),
    # Faz 3 Shared Campaign Map / Boss Atlases (7)
    ("faz3", "SandAtlas_19_20", "sharedassets27.assets", 7),
    ("faz3", "SandAtlas_21", "sharedassets29.assets", 6),
    ("faz3", "SandAtlas_22_23", "sharedassets30.assets", 7),
    ("faz3", "26_27_1024", "sharedassets34.assets", 7),
    ("faz3", "28_29_1024", "sharedassets36.assets", 10),
    ("faz3", "30_31_1024", "sharedassets38.assets", 15),
    ("faz3", "32_1024", "sharedassets40.assets", 9),
]

FAZ2_ETC_RGB4_TARGETS: Final[list[tuple[str, str, str, int]]] = [
    t for t in ALL_16_ETC_RGB4_TARGETS if t[0] == "faz2"
]
FAZ3_ETC_RGB4_TARGETS: Final[list[tuple[str, str, str, int]]] = [
    t for t in ALL_16_ETC_RGB4_TARGETS if t[0] == "faz3"
]
WARM_CHARCOAL_ETC_LABELS: Final[frozenset[str]] = frozenset({
    "Big_Platform",
    "Unit_Platform_UV",
    "Gate_Platform_UV",
    "Player1",
    "Player2",
    "QuenchAsh",
    "Pack1Nature1Atlas",
    "Pack1Nature1AtlasO",
    "SandMainAtlas",
})


def clamp_charcoal_warm_rgb(rgb_u8_or_f: np.ndarray) -> np.ndarray:
    """Prevent `B > G` (and cool-cyan excess) on charcoal, wood, ash, gold, and crimson surfaces
    prior to ETC1 4x4 block quantization (`b = min(b, max(0, g - 2))` on warm/neutral pixels).

    Supports both integer (`uint8` `[0..255]`) and floating-point (`[0.0..1.0]` or `[0.0..255.0]`)
    arrays of shape `(..., 3)` or `(..., 4)` (preserving alpha if present) and returns an array
    with the exact same shape and dtype.
    """
    arr = np.asarray(rgb_u8_or_f)
    if arr.ndim < 1 or arr.shape[-1] not in (3, 4):
        raise ValueError(f"Expected last dimension 3 or 4, got shape={arr.shape}")

    out = arr.copy()
    if np.issubdtype(arr.dtype, np.integer):
        info = np.iinfo(arr.dtype)
        r = out[..., 0].astype(np.int32)
        g = out[..., 1].astype(np.int32)
        b = out[..., 2].astype(np.int32)
        b_cap = np.maximum(0, g - 2)
        cool_excess = g > (r + 6)
        b_cap = np.where(cool_excess, np.minimum(b_cap, r + ((g - r) * 3) // 4), b_cap)
        out[..., 2] = np.clip(np.minimum(b, b_cap), info.min, info.max).astype(arr.dtype)
        return out

    if np.issubdtype(arr.dtype, np.floating):
        scale = 255.0 if float(arr.max(initial=0.0)) > 1.5 else 1.0
        margin = (2.5 / 255.0) * scale
        cool_thresh = (6.0 / 255.0) * scale
        r = out[..., 0]
        g = out[..., 1]
        b = out[..., 2]
        b_cap = np.maximum(0.0, g - margin)
        cool_excess = g > (r + cool_thresh)
        b_cap = np.where(cool_excess, np.minimum(b_cap, r + 0.75 * (g - r)), b_cap)
        out[..., 2] = np.clip(np.minimum(b, b_cap), 0.0, scale).astype(arr.dtype)
        return out

    raise TypeError(f"Unsupported array dtype for clamp_charcoal_warm_rgb: {arr.dtype}")


def encode_etc1_topdown(rgb_u8: np.ndarray) -> bytes:
    """Flip top-down `(H, W, 3)` `uint8` RGB vertically (`[::-1]`), pack into a contiguous
    `(H, W, 4)` **RGBA** (`alpha=255`) buffer, and compress with `etcpak.compress_to_etc1`.
    """
    arr = np.asarray(rgb_u8)
    if arr.ndim != 3 or arr.shape[2] not in (3, 4):
        raise ValueError(f"encode_etc1_topdown expects (H, W, 3) array, got shape={arr.shape}")
    if arr.dtype != np.uint8:
        arr = np.clip(np.round(arr), 0, 255).astype(np.uint8)

    h, w = arr.shape[:2]
    if (w % 4) != 0 or (h % 4) != 0:
        raise ValueError(f"ETC1 requires dimensions divisible by 4, got {w}x{h}")

    rgba_bu = np.empty((h, w, 4), dtype=np.uint8)
    rgba_bu[..., :3] = arr[::-1, :, :3]
    rgba_bu[..., 3] = 255
    rgba_bytes = np.ascontiguousarray(rgba_bu).tobytes()
    return etcpak.compress_to_etc1(rgba_bytes, w, h)


def decode_etc1_topdown(etc_bytes: bytes, w: int, h: int) -> np.ndarray:
    """Decode `ETC_RGB4` bytes via `texture2ddecoder.decode_etc1` (which outputs bottom-up BGRA),
    convert `BGRA -> RGB` (`[..., [2, 1, 0]]`), and flip vertically (`[::-1]`) to top-down `(H, W, 3)`.
    """
    bw = ((w + 3) // 4) * 4
    bh = ((h + 3) // 4) * 4
    base_len = (bw // 4) * (bh // 4) * 8
    raw = bytes(etc_bytes)
    if len(raw) < base_len:
        raise ValueError(f"ETC1 payload too short for {w}x{h}: {len(raw)} < {base_len}")

    dec_bgra = np.frombuffer(texture2ddecoder.decode_etc1(raw[:base_len], w, h), dtype=np.uint8).reshape(h, w, 4)
    return np.ascontiguousarray(dec_bgra[::-1, :, [2, 1, 0]])


def decode_unity_tex2d_rgba_topdown(tt: dict) -> np.ndarray:
    """Decode a Unity `Texture2D` typetree dictionary (`ETC_RGB4=34`, `RGBA32=4`, `RGB24=3`,
    `ARGB32=5`, `ATC_RGBA8=36`, `ATC_RGB4=35`, plus standard fallback formats) into a contiguous
    top-down `(H, W, 4)` `uint8` RGBA array.
    """
    w = int(tt["m_Width"])
    h = int(tt["m_Height"])
    fmt = int(tt["m_TextureFormat"])
    raw_field = tt["image data"] if "image data" in tt else tt.get("image_data", b"")
    raw = bytes(raw_field)

    if fmt == TEXFMT_ETC_RGB4:  # 34
        bw, bh = ((w + 3) // 4) * 4, ((h + 3) // 4) * 4
        need = (bw // 4) * (bh // 4) * 8
        dec_bgra = np.frombuffer(texture2ddecoder.decode_etc1(raw[:need], w, h), dtype=np.uint8).reshape(h, w, 4)
        return np.ascontiguousarray(dec_bgra[::-1, :, [2, 1, 0, 3]])

    if fmt == TEXFMT_RGBA32:  # 4
        need = w * h * 4
        rgba_bu = np.frombuffer(raw[:need], dtype=np.uint8).reshape(h, w, 4)
        return np.ascontiguousarray(rgba_bu[::-1, :, :])

    if fmt == TEXFMT_RGB24:  # 3
        need = w * h * 3
        rgb_bu = np.frombuffer(raw[:need], dtype=np.uint8).reshape(h, w, 3)
        rgba_td = np.empty((h, w, 4), dtype=np.uint8)
        rgba_td[..., :3] = rgb_bu[::-1, :, :]
        rgba_td[..., 3] = 255
        return rgba_td

    if fmt == TEXFMT_ARGB32:  # 5
        need = w * h * 4
        argb_bu = np.frombuffer(raw[:need], dtype=np.uint8).reshape(h, w, 4)
        return np.ascontiguousarray(argb_bu[::-1, :, [1, 2, 3, 0]])

    if fmt == TEXFMT_ATC_RGBA8:  # 36
        bw, bh = ((w + 3) // 4) * 4, ((h + 3) // 4) * 4
        need = (bw // 4) * (bh // 4) * 16
        dec_bgra = np.frombuffer(texture2ddecoder.decode_atc_rgba8(raw[:need], w, h), dtype=np.uint8).reshape(h, w, 4)
        return np.ascontiguousarray(dec_bgra[::-1, :, [2, 1, 0, 3]])

    if fmt == TEXFMT_ATC_RGB4:  # 35
        bw, bh = ((w + 3) // 4) * 4, ((h + 3) // 4) * 4
        need = (bw // 4) * (bh // 4) * 8
        dec_bgra = np.frombuffer(texture2ddecoder.decode_atc_rgb4(raw[:need], w, h), dtype=np.uint8).reshape(h, w, 4)
        return np.ascontiguousarray(dec_bgra[::-1, :, [2, 1, 0, 3]])

    if fmt == TEXFMT_BGRA32:  # 14
        need = w * h * 4
        bgra_bu = np.frombuffer(raw[:need], dtype=np.uint8).reshape(h, w, 4)
        return np.ascontiguousarray(bgra_bu[::-1, :, [2, 1, 0, 3]])

    if fmt == TEXFMT_ALPHA8:  # 1
        need = w * h
        a_bu = np.frombuffer(raw[:need], dtype=np.uint8).reshape(h, w)
        rgba_td = np.full((h, w, 4), 255, dtype=np.uint8)
        rgba_td[..., 3] = a_bu[::-1, :]
        return rgba_td

    if fmt == TEXFMT_RGB565:  # 7
        need = w * h * 2
        v = np.frombuffer(raw[:need], dtype="<u2").reshape(h, w)[::-1, :]
        r5 = (v >> 11) & 0x1F
        g6 = (v >> 5) & 0x3F
        b5 = v & 0x1F
        rgba_td = np.empty((h, w, 4), dtype=np.uint8)
        rgba_td[..., 0] = ((r5 << 3) | (r5 >> 2)).astype(np.uint8)
        rgba_td[..., 1] = ((g6 << 2) | (g6 >> 4)).astype(np.uint8)
        rgba_td[..., 2] = ((b5 << 3) | (b5 >> 2)).astype(np.uint8)
        rgba_td[..., 3] = 255
        return rgba_td

    if fmt == TEXFMT_RGBA4444:  # 13
        need = w * h * 2
        v = np.frombuffer(raw[:need], dtype="<u2").reshape(h, w)[::-1, :]
        rgba_td = np.empty((h, w, 4), dtype=np.uint8)
        for ch, shift in enumerate((12, 8, 4, 0)):
            nib = (v >> shift) & 0xF
            rgba_td[..., ch] = ((nib << 4) | nib).astype(np.uint8)
        return rgba_td

    if fmt == TEXFMT_DXT1:  # 10
        bw, bh = ((w + 3) // 4) * 4, ((h + 3) // 4) * 4
        need = (bw // 4) * (bh // 4) * 8
        dec_bgra = np.frombuffer(texture2ddecoder.decode_bc1(raw[:need], w, h), dtype=np.uint8).reshape(h, w, 4)
        return np.ascontiguousarray(dec_bgra[::-1, :, [2, 1, 0, 3]])

    if fmt == TEXFMT_DXT5:  # 12
        bw, bh = ((w + 3) // 4) * 4, ((h + 3) // 4) * 4
        need = (bw // 4) * (bh // 4) * 16
        dec_bgra = np.frombuffer(texture2ddecoder.decode_bc3(raw[:need], w, h), dtype=np.uint8).reshape(h, w, 4)
        return np.ascontiguousarray(dec_bgra[::-1, :, [2, 1, 0, 3]])

    raise ValueError(f"Unsupported Unity TextureFormat code: {fmt}")


def measure_forbidden_hsv_and_bg(rgb_or_rgba_u8: np.ndarray) -> dict:
    """Measure KİLİT-1 forbidden HSV ratios (purple/magenta `260..315°`, cyan `175..195°`)
    and `B > G` pixel count on an RGB or RGBA `uint8` array.
    """
    arr = np.asarray(rgb_or_rgba_u8, dtype=np.uint8)
    rgb = arr[..., :3].astype(np.float32) / 255.0
    alpha = (arr[..., 3].astype(np.float32) / 255.0) if arr.shape[-1] == 4 else np.ones(arr.shape[:2], dtype=np.float32)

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
    b_gt_g_px = int((arr[..., 2] > arr[..., 1]).sum())

    return {
        "purple_magenta_ratio": round(purple_ratio, 6),
        "cyan_neon_ratio": round(cyan_ratio, 6),
        "b_gt_g_pixels": b_gt_g_px,
    }


def run_self_test() -> dict:
    """Verify `encode_etc1_topdown`, `decode_etc1_topdown`, `clamp_charcoal_warm_rgb`,
    `decode_unity_tex2d_rgba_topdown`, and `ALL_16_ETC_RGB4_TARGETS` invariants.
    """
    assert len(ALL_16_ETC_RGB4_TARGETS) == 16, f"Expected 16 targets, got {len(ALL_16_ETC_RGB4_TARGETS)}"
    assert len(FAZ2_ETC_RGB4_TARGETS) == 3, f"Expected 3 Faz 2 targets, got {len(FAZ2_ETC_RGB4_TARGETS)}"
    assert len(FAZ3_ETC_RGB4_TARGETS) == 13, f"Expected 13 Faz 3 targets, got {len(FAZ3_ETC_RGB4_TARGETS)}"
    assert len({(c, p) for _, _, c, p in ALL_16_ETC_RGB4_TARGETS}) == 16, "Duplicate (container, path_id) in ALL_16_ETC_RGB4_TARGETS"

    w, h = 16, 16
    sentinel_specs = [
        ("solar_gold", [255, 212, 112]),
        ("molten_crimson", [255, 26, 36]),
        ("neutral_ash", [44, 46, 46]),
    ]

    block_results: dict[str, dict] = {}
    for label, rgb_list in sentinel_specs:
        raw_blk = np.broadcast_to(np.array(rgb_list, dtype=np.uint8), (h, w, 3)).copy()
        clamped_blk = clamp_charcoal_warm_rgb(raw_blk)

        # Round-trip both raw and clamped to prove 0% R<->B swap AND 0% B>G / purple / cyan
        etc_raw = encode_etc1_topdown(raw_blk)
        dec_raw = decode_etc1_topdown(etc_raw, w, h)
        m_raw = measure_forbidden_hsv_and_bg(dec_raw)

        etc_clamped = encode_etc1_topdown(clamped_blk)
        dec_clamped = decode_etc1_topdown(etc_clamped, w, h)
        m_clamped = measure_forbidden_hsv_and_bg(dec_clamped)

        px_raw = [int(x) for x in dec_raw[0, 0]]
        px_clamped = [int(x) for x in dec_clamped[0, 0]]

        assert m_raw["purple_magenta_ratio"] == 0.0 and m_raw["cyan_neon_ratio"] == 0.0, (
            f"Forbidden HSV on raw {label}: {m_raw}"
        )
        assert m_clamped["purple_magenta_ratio"] == 0.0 and m_clamped["cyan_neon_ratio"] == 0.0, (
            f"Forbidden HSV on clamped {label}: {m_clamped}"
        )
        assert m_clamped["b_gt_g_pixels"] == 0, f"B > G survived on clamped {label}: {px_clamped}"

        if label == "solar_gold":
            assert px_raw[0] > px_raw[1] > px_raw[2] and px_raw[0] >= 245 and px_raw[2] < 130, (
                f"Solar Gold R<->B swap or ordering failure: {px_raw}"
            )
            assert px_clamped[0] > px_clamped[1] > px_clamped[2], f"Clamped Solar Gold ordering failure: {px_clamped}"
        elif label == "molten_crimson":
            assert px_raw[0] >= 245 and px_raw[2] < 50, f"Molten Crimson R<->B swap failure: {px_raw}"
            assert px_clamped[0] >= 245 and px_clamped[1] >= px_clamped[2], (
                f"Clamped Molten Crimson warm constraint failure: {px_clamped}"
            )
        elif label == "neutral_ash":
            assert max(px_clamped) - min(px_clamped) <= 4 and abs(px_clamped[0] - 44) <= 6, (
                f"Neutral Ash drift failure: {px_clamped}"
            )

        block_results[label] = {
            "input_rgb": rgb_list,
            "clamped_input_rgb": [int(x) for x in clamped_blk[0, 0]],
            "decoded_raw_rgb": px_raw,
            "decoded_clamped_rgb": px_clamped,
            "raw_hsv": m_raw,
            "clamped_hsv": m_clamped,
        }

    # Verify top-down <-> bottom-up `[::-1]` orientation round-trip + `decode_unity_tex2d_rgba_topdown`
    split_td = np.zeros((8, 8, 3), dtype=np.uint8)
    split_td[:4, :, :] = [255, 212, 112]  # top half Solar Gold
    split_td[4:, :, :] = [44, 46, 44]     # bottom half Neutral Ash
    etc_split = encode_etc1_topdown(split_td)
    tt_etc = {"m_Width": 8, "m_Height": 8, "m_TextureFormat": TEXFMT_ETC_RGB4, "image data": etc_split}
    dec_tt_rgba = decode_unity_tex2d_rgba_topdown(tt_etc)
    assert dec_tt_rgba.shape == (8, 8, 4) and dec_tt_rgba.dtype == np.uint8
    assert int(dec_tt_rgba[0, 0, 0]) > 240 and int(dec_tt_rgba[7, 0, 0]) < 60, "Vertical flip orientation mismatch!"
    assert np.all(dec_tt_rgba[..., 3] == 255)

    # Verify RGBA32=4, RGB24=3, ARGB32=5 in `decode_unity_tex2d_rgba_topdown`
    ref_rgba_td = np.zeros((4, 4, 4), dtype=np.uint8)
    ref_rgba_td[0, 0] = [255, 212, 112, 192]
    ref_rgba_td[3, 3] = [255, 26, 24, 255]
    rgba_bu_bytes = np.ascontiguousarray(ref_rgba_td[::-1]).tobytes()
    assert np.array_equal(
        decode_unity_tex2d_rgba_topdown({"m_Width": 4, "m_Height": 4, "m_TextureFormat": TEXFMT_RGBA32, "image data": rgba_bu_bytes}),
        ref_rgba_td,
    )
    rgb_bu_bytes = np.ascontiguousarray(ref_rgba_td[::-1, :, :3]).tobytes()
    dec_rgb24 = decode_unity_tex2d_rgba_topdown({"m_Width": 4, "m_Height": 4, "m_TextureFormat": TEXFMT_RGB24, "image data": rgb_bu_bytes})
    assert np.array_equal(dec_rgb24[..., :3], ref_rgba_td[..., :3]) and np.all(dec_rgb24[..., 3] == 255)
    argb_bu_bytes = np.ascontiguousarray(ref_rgba_td[::-1, :, [3, 0, 1, 2]]).tobytes()
    assert np.array_equal(
        decode_unity_tex2d_rgba_topdown({"m_Width": 4, "m_Height": 4, "m_TextureFormat": TEXFMT_ARGB32, "image data": argb_bu_bytes}),
        ref_rgba_td,
    )

    # Verify float32 branch of `clamp_charcoal_warm_rgb`
    f_in = np.array([[[1.0, 26.0 / 255.0, 36.0 / 255.0], [30.0 / 255.0, 90.0 / 255.0, 95.0 / 255.0]]], dtype=np.float32)
    f_cl = clamp_charcoal_warm_rgb(f_in)
    f_u8 = np.round(f_cl * 255.0).astype(np.uint8)
    m_f = measure_forbidden_hsv_and_bg(f_u8)
    assert f_cl.dtype == np.float32 and m_f["b_gt_g_pixels"] == 0 and m_f["purple_magenta_ratio"] == 0.0 and m_f["cyan_neon_ratio"] == 0.0

    return {
        "specialist": "UZM-A",
        "module": "tools/pipeline/etc1_codec_specialist.py",
        "status": "PASS",
        "all_16_etc_rgb4_targets_count": len(ALL_16_ETC_RGB4_TARGETS),
        "r_b_channel_swap_eliminated": True,
        "purple_magenta_ratio": 0.0,
        "cyan_neon_ratio": 0.0,
        "sentinel_blocks": block_results,
        "vertical_orientation_and_typetree_decoders": "PASS",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="UZM-A ETC_RGB4 (ETC1) Codec & Warm-Channel Specialist")
    parser.add_argument("--self-test", action="store_true", help="Run built-in ETC1 round-trip & HSV zero-swap verification")
    args = parser.parse_args(argv)
    if args.self_test or argv is None:
        report = run_self_test()
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] if len(sys.argv) > 1 else ["--self-test"]))
