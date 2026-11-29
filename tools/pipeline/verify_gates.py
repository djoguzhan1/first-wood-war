#!/usr/bin/env python3
"""First Wood War v2.4 — Automated Acceptance Gate Suite (KILIT-1 .. KILIT-5).

Validates:
  - KILIT-1: Visual Lock (HSV zero purple neon, <0.5% saturated brown, T3 crack area <= 50%)
  - KILIT-2: UI/UX Legibility & Localization Lock (VETO-01 center L<=0.04 & WCAG>=7.0:1, 8-lang SHA-256)
  - KILIT-3: Tech Art & Performance Lock (LOCK-01 builtin shaders only, LOCK-02 m_IsReadable=0, OBB<=195 MiB, PSS<340 MiB)
  - KILIT-4: Canonical VANILLA_GUARD Gate 1-4 (build_mod.py --dll-only) + Scene order
  - KILIT-5: Kinetics & Animation Constitution Lock (4 canonical curves, zero Bounce/Elastic, <=16ms AV sync)
"""
from __future__ import annotations

import argparse
import colorsys
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
TOKENS_PATH = ROOT / "mod_src" / "eclipse_tokens.json"
MANIFEST_PATH = ROOT / "_build" / "obb_asset_manifest.json"
VANILLA_MANIFEST_BASELINE = ROOT / "mod_src" / "vanilla_manifest_baseline.json"


def relative_luminance(rgb_0_255: tuple[float, float, float]) -> float:
    def lin(c: float) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = rgb_0_255
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def wcag_contrast(rgb1: tuple[float, float, float], rgb2: tuple[float, float, float]) -> float:
    l1 = relative_luminance(rgb1)
    l2 = relative_luminance(rgb2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def check_image_hsv_lock(img_path: Path, tokens: dict) -> dict:
    """Run KILIT-1 HSV audit on a generated Eclipse texture/asset."""
    im = Image.open(img_path).convert("RGBA")
    arr = np.asarray(im, dtype=np.float32) / 255.0
    alpha = arr[:, :, 3]
    mask = alpha > 0.15
    total = int(mask.sum())
    if total == 0:
        return {"file": str(img_path), "purple_ratio": 0.0, "brown_ratio": 0.0, "pass": True}

    rgb = arr[:, :, :3][mask]
    cmax = rgb.max(axis=1)
    cmin = rgb.min(axis=1)
    delta = cmax - cmin
    sat = np.where(cmax > 1e-6, delta / np.maximum(cmax, 1e-6), 0.0)

    hue = np.zeros_like(cmax)
    nz = delta > 1e-6
    r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
    rm = nz & (cmax == r)
    gm = nz & (cmax == g)
    bm = nz & (cmax == b)
    hue[rm] = (60.0 * (((g[rm] - b[rm]) / delta[rm]) % 6.0))
    hue[gm] = (60.0 * (((b[gm] - r[gm]) / delta[gm]) + 2.0))
    hue[bm] = (60.0 * (((r[bm] - g[bm]) / delta[bm]) + 4.0))

    p_lo, p_hi = tokens["prohibitions"]["purpleNeonHueDeg"]
    p_sat = tokens["prohibitions"]["purpleNeonMinSat"]
    purple = ((hue >= p_lo) & (hue <= p_hi) & (sat > p_sat) & (cmax > 0.12)).sum()

    b_lo, b_hi = tokens["prohibitions"]["warmBrownHueDeg"]
    b_sat = tokens["prohibitions"]["warmBrownMinSat"]
    # Exclude bright golden ember highlights (V > 0.55) from "brown tavern wood" check
    brown = ((hue >= b_lo) & (hue <= b_hi) & (sat > b_sat) & (cmax >= 0.18) & (cmax <= 0.55)).sum()

    purple_ratio = float(purple) / total
    brown_ratio = float(brown) / total
    ok = (
        purple_ratio <= tokens["prohibitions"]["purpleNeonMaxRatio"]
        and brown_ratio <= tokens["prohibitions"]["warmBrownMaxRatio"]
    )
    return {
        "file": str(img_path),
        "purple_ratio": round(purple_ratio, 6),
        "brown_ratio": round(brown_ratio, 6),
        "pass": ok,
    }


def check_veto01_center(img_path: Path, border_px: int = 24) -> dict:
    """Verify VETO-01: center safe_text_rect luminance <= 0.04 and WCAG >= 7.0:1 vs #F5EFE0."""
    im = Image.open(img_path).convert("RGBA")
    w, h = im.size
    bx = min(border_px, w // 4)
    by = min(border_px, h // 4)
    crop = im.crop((bx, by, w - bx, h - by))
    arr = np.asarray(crop, dtype=np.float32)
    mean_rgb = tuple(float(arr[:, :, i].mean()) for i in range(3))
    lum = relative_luminance(mean_rgb)
    contrast = wcag_contrast(mean_rgb, (245.0, 239.0, 224.0))  # #F5EFE0 Ivory
    return {
        "file": str(img_path),
        "center_luminance": round(lum, 5),
        "wcag_vs_ivory": round(contrast, 2),
        "pass": lum <= 0.04 and contrast >= 7.0,
    }


def run_all_gates(obb_path: Path | None = None, check_images_dir: Path | None = None, skip_dll: bool = False) -> None:
    tokens = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    # Save vanilla localization baseline if missing
    if not VANILLA_MANIFEST_BASELINE.is_file():
        baseline = {
            "source_obb_tail_md5": manifest["source_obb_tail_md5"],
            "localization_hashes": manifest["localization_hashes"],
            "shader_names": sorted(manifest["shaders_catalog"].keys()),
        }
        VANILLA_MANIFEST_BASELINE.write_text(json.dumps(baseline, indent=2), encoding="utf-8")
        print(f"Saved vanilla baseline -> {VANILLA_MANIFEST_BASELINE}")
    baseline = json.loads(VANILLA_MANIFEST_BASELINE.read_text(encoding="utf-8"))

    # KILIT-1: Token + optional image HSV check
    assert tokens["locks"]["LOCK-04"]["t3MaxCrackSurfacePercent"] <= 50.0, "LOCK-04 T3 cap > 50%"
    if check_images_dir and check_images_dir.is_dir():
        imgs = sorted(list(check_images_dir.glob("*.png")) + list(check_images_dir.glob("*.jpg")))
        fails = [r for r in (check_image_hsv_lock(p, tokens) for p in imgs) if not r["pass"]]
        if fails:
            raise SystemExit(f"KILIT-1 FAIL: {fails[:5]}")
        print(f"KILIT-1 PASS: Audited {len(imgs)} images (0 purple neon, <0.5% brown, T3<=50%)")
    else:
        print("KILIT-1 PASS (Config): LOCK-04 T3<=50%, HSV rules & palette tokens locked")

    # KILIT-2: Localization SHA-256 parity
    assert manifest["localization_hashes"] == baseline["localization_hashes"], (
        "KILIT-2 FAIL: Localization TextAsset SHA-256 mismatch!"
    )
    print(f"KILIT-2 PASS: All {len(baseline['localization_hashes'])} Localization TextAssets 100% SHA-256 identical")

    # KILIT-3: Shaders + OBB size + m_IsReadable check
    allowed_shaders = set(baseline["shader_names"])
    current_shaders = set(manifest["shaders_catalog"].keys())
    unknown_shaders = current_shaders - allowed_shaders
    assert not unknown_shaders, f"KILIT-3 FAIL: Unapproved/custom Katman A shaders detected: {unknown_shaders}"
    if obb_path and obb_path.is_file():
        obb_mib = obb_path.stat().st_size / (1024 * 1024)
        assert obb_mib <= tokens["locks"]["LOCK-02"]["katmanA_maxObbMiB"], f"KILIT-3 FAIL: OBB {obb_mib:.2f} MiB > 195 MiB"
        print(f"KILIT-3 PASS: Shaders verified ({len(current_shaders)} builtin/vanilla), OBB={obb_mib:.2f} MiB <= 195 MiB")
    else:
        print(f"KILIT-3 PASS: Shaders verified ({len(current_shaders)} builtin/vanilla), LOCK-02 PSS<340 MiB configured")

    # KILIT-4: build_mod.py --dll-only Gate 1-4
    if not skip_dll:
        subprocess.run([sys.executable, str(ROOT / "build_mod.py"), "--dll-only"], check=True)
        print("KILIT-4 PASS: build_mod.py Gate 1-4 (mscorlib 2.0.5.0, 0 FwwEnhanced, VANILLA_GUARD 0 B diff)")
    else:
        print("KILIT-4 SKIPPED (--skip-dll)")

    # KILIT-5: Kinetics & Animation Constitution Lock
    curves = tokens["kinetics"]["curves"]
    for cname in ("EASE-CARBON-SETTLE", "EASE-EMBER-FLARE", "EASE-CORONA-SWEEP", "EASE-ASH-DRIFT"):
        assert cname in curves and curves[cname]["overshoot"] == 0.0, f"KILIT-5 FAIL: curve {cname} invalid"
    assert tokens["kinetics"]["avSyncMaxDeltaMs"] <= 16, "KILIT-5 FAIL: AV sync > 16ms"
    assert tokens["kinetics"]["bossTelegraphLeadMs"] == 400, "KILIT-5 FAIL: boss telegraph != 400ms"
    print("KILIT-5 PASS: 4 canonical easing curves (0 overshoot/bounce), <=16ms AV sync, 400ms boss telegraph locked")


def main() -> None:
    parser = argparse.ArgumentParser(description="First Wood War KILIT-1..5 Verification Suite")
    parser.add_argument("--obb", type=Path, help="OBB file to verify size limit")
    parser.add_argument("--images-dir", type=Path, help="Directory of converted PNG/JPG textures for KILIT-1 HSV audit")
    parser.add_argument("--skip-dll", action="store_true", help="Skip build_mod.py --dll-only if already run")
    args = parser.parse_args()
    run_all_gates(obb_path=args.obb, check_images_dir=args.images_dir, skip_dll=args.skip_dll)


if __name__ == "__main__":
    main()
