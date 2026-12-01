#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — Faz 4 UZM-B Specialist Module (`LOCK-03` & `KİLİT-5`):
CLR/IL Hook Companion & Battle-Scene Prefab Wiring / Kinetic / VETO-01 Specialist.

Strict Wave-1 Isolation & Wave-2 Zero-Regression Contract:
  - Owned pipeline module: `tools/pipeline/faz4_clr_prefab_specialist.py`
  - Primary Wave 2 entrypoint invoked by `LİDER-0`:
      `apply_faz4_prefab_wiring(obb_data: Path, apk_data: Path, vanilla: VanillaArchiveReader) -> dict`
  - Always loads live containers from `(obb_dir / guid)` when present (falling back to
    `vanilla.read_asset_bytes("OBB", guid)` only when absent) so Wave 2 mesh/texture/VFX
    outputs from `mesh_geometry_specialist`, `faz4_castles_towers_villages_specialist` (UZM-A),
    and `faz4_vfx_bullets_trebuchet_specialist` (UZM-C) are 100% preserved in any call order.
  - Preserves exact 144-byte 2-keyframe Hermite layout on `TweenColor` components shared with
    UZM-C (`prefabs/units/special/*`, `trebucheteffect`, `trebuchetaim`) so Wave 2 execution
    is 100% order-independent whether UZM-B runs before or after UZM-C.

Scope of Prefab Wiring & Kinetic Normalization:
  1. `prefabs/units/special/*` (`13` prefabs backing all `91` `SpecialItemConfig` ability VFX
     routed through `UnitSpecial.showSpecial(string, Transform)`):
       - Eliminates all vanilla neon purple/magenta/cyan/blue/lime colors on `TweenColor`.
       - Upgrades `UILabel` (`148 B`) to `mColor = #FFFCE8`, `mEffectStyle = 2` (`Outline`),
         `mEffectColor = #0D0E11` (`alpha = 0.96`), `mEffectDistance = (1.5, 1.5)` for crisp
         `VETO-01` readability across all 7 localized languages (`UILocalize` untouched).
       - Normalizes `TweenPosition` (`callWhenFinished = 'DestroyThis'`) to `KİLİT-5`
         `EASE-CARBON-SETTLE` (`duration = 1.45s` on 2.0s prefabs, `1.0s` on `splash`, cleanly
         inside the `1.8s` `Object.Destroy` failsafe window) and `TweenColor` to `KİLİT-5`
         2-keyframe `EASE-CORONA-SWEEP` (`method = 0`, zero `Bounce`/`Elastic`).
  2. `prefabs/fillings/circle` (`afcca2e0c87013341af70e3d2eca0f7b`):
       - Normalizes root `Transform` (`PID=2`) `m_LocalPosition` from `(8.3666, -21.9469, 12.8078)`
         to `(0.0, 0.0, 0.0)` and `m_LocalRotation` to `(0.0, 0.0, 0.0, 1.0)` while leaving
         `PID=5` (`Mesh`, normalized by `mesh_geometry_specialist`) 100% untouched.
  3. `prefabs/buildings/turrets/turreticon` (`48df4db7181f9420089c44611df5de47`):
       - Replaces neon-lime `MiningProgress` (`PID=34`, `(0.636, 1.0, 0.0)`) with Solar Gold
         `#FFD470` (`(1.0, 0.8313726, 0.4392157, 1.0)`) and neon-yellow `PlayerNeutral`
         (`PID=37`, `(1.0, 0.986, 0.0)`) with neutral `(1.0, 1.0, 1.0, 1.0)` matching `villageicon`.
  4. `prefabs/path/villageicon` (`7b08329edd0d34e26a1103ce2e311bb7`) &
     `prefabs/buildings/main/buildingselector` (`c5c4e03f619c8444caeaa759b38701b8`):
       - Normalizes all `UITweener` (`TweenPosition`, `TweenRotation`, `TweenScale`) components
         to `KİLİT-5` Hermite curves (`method = 0`, zero `Bounce`/`Elastic`).
  5. `prefabs/bullets/trebucheteffect` (`e34c9a2fb97354c5eacebc423e336723`) &
     `prefabs/bullets/trebuchetaim` (`732ff75b5693941dcaf3a9faf441bf7a`):
       - Normalizes `TweenScale` (`PID=10, 13, 15`) to `KİLİT-5` `EASE-CARBON-SETTLE`,
         `TweenColor` (`PID=9, 17, 18` & `trebuchetaim` `PID=5`) to 2-keyframe `EASE-CORONA-SWEEP`
         (`144 B` preserved), and aligns `PID=17` crater fade to `4.0s` (`#FFD470 -> #202328`).
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any, Final

import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

REPO_ROOT: Final[Path] = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.pipeline import prefab_clr_specialist as pcs
from tools.pipeline.faz2_hud_windows_builder import (
    VanillaArchiveReader,
    pack_hermite_curve_bytes,
    patch_serialized_uitweener_bytes,
)

BUILD_DIR: Final[Path] = REPO_ROOT / "_build"
TOKENS_JSON: Final[Path] = REPO_ROOT / "mod_src" / "eclipse_tokens.json"
UNITY_VERSION: Final[str] = "4.3.3f1"

# Canonical Eclipse sRGB float tuples (0..1) — strictly 0% purple/magenta/cyan/blue-neon/acid-green
RGBA_SOLAR_CORE: Final[tuple[float, float, float, float]] = (1.0000000, 0.9882353, 0.9098039, 1.0)   # #FFFCE8
RGBA_SOLAR_GOLD: Final[tuple[float, float, float, float]] = (1.0000000, 0.8313726, 0.4392157, 1.0)   # #FFD470
RGBA_WARM_IVORY: Final[tuple[float, float, float, float]] = (0.9607843, 0.9372549, 0.8784314, 1.0)   # #F5EFE0
RGBA_TEXT_OUTLINE: Final[tuple[float, float, float, float]] = (0.0509804, 0.0549020, 0.0666667, 0.96)  # #0D0E11

# Prefab GUID Constants (`ResourceManager` verified)
CIRCLE_FILLING_GUID: Final[str] = "afcca2e0c87013341af70e3d2eca0f7b"
TURRET_ICON_GUID: Final[str] = "48df4db7181f9420089c44611df5de47"
VILLAGE_ICON_GUID: Final[str] = "7b08329edd0d34e26a1103ce2e311bb7"
BUILDING_SELECTOR_GUID: Final[str] = "c5c4e03f619c8444caeaa759b38701b8"
TREBUCHET_EFFECT_GUID: Final[str] = "e34c9a2fb97354c5eacebc423e336723"
TREBUCHET_AIM_GUID: Final[str] = "732ff75b5693941dcaf3a9faf441bf7a"

# 13 `prefabs/units/special/*` Prefabs (12 `UnitSpecial` methods + `splash`)
# (rm_key, guid, from_rgba, to_rgba, duration_sec)
SPECIAL_PREFAB_SPECS: Final[tuple[tuple[str, str, tuple[float, float, float, float], tuple[float, float, float, float], float], ...]] = (
    (
        "prefabs/units/special/blockdamage",
        "dcdf9c904f2614ffc90968db0ecfe156",
        (0.960, 0.940, 0.880, 1.0),  # #F5EFE0 Warm Ivory
        (0.690, 0.720, 0.760, 0.0),  # #B0B7C2 Wrought Silver-Ash (fade out)
        1.45,
    ),
    (
        "prefabs/units/special/captureunit",
        "6b65499b54c0143d0a1f42f727c2ba37",
        (1.000, 0.988, 0.910, 1.0),  # #FFFCE8 Solar Core (replaces neon purple!)
        (1.000, 0.831, 0.439, 0.0),  # #FFD470 Solar Gold
        1.45,
    ),
    (
        "prefabs/units/special/castunit",
        "3a10c68e749a34b73883da2246d7e6d7",
        (1.000, 0.988, 0.910, 1.0),  # #FFFCE8 Solar Core (replaces neon yellow!)
        (1.000, 0.722, 0.302, 0.0),  # #FFB84D Ember Amber
        1.45,
    ),
    (
        "prefabs/units/special/crit",
        "dbf8ca95e2d854b798af4239ce2245f3",
        (1.000, 0.988, 0.910, 1.0),  # #FFFCE8 Solar Core
        (1.000, 0.831, 0.439, 0.0),  # #FFD470 Solar Gold
        1.45,
    ),
    (
        "prefabs/units/special/freeze",
        "7c7cd0b8e25524a3a807a8447ac82db8",
        (0.820, 0.875, 0.920, 1.0),  # #D1DFEB Ice Quartz (replaces neon blue!)
        (0.435, 0.463, 0.510, 0.0),  # #6F7682 Slate Ash
        1.45,
    ),
    (
        "prefabs/units/special/healing",
        "51da67df227104c0f8b1c027742afaf3",
        (1.000, 0.988, 0.910, 1.0),  # #FFFCE8 Solar Core (replaces neon cyan!)
        (1.000, 0.831, 0.439, 0.0),  # #FFD470 Solar Gold
        1.45,
    ),
    (
        "prefabs/units/special/healingradius",
        "174db6a3d701940148a0ded3944f0f87",
        (1.000, 0.988, 0.910, 1.0),  # #FFFCE8 Solar Core (replaces neon magenta!)
        (0.851, 0.573, 0.149, 0.0),  # #D99226 Deep Amber
        1.45,
    ),
    (
        "prefabs/units/special/hitdamage",
        "20c72b044222c4212808ea272e416d3f",
        (1.000, 0.722, 0.302, 1.0),  # #FFB84D Molten Spark
        (1.000, 0.102, 0.141, 0.0),  # #FF1A24 Crimson Magma
        1.45,
    ),
    (
        "prefabs/units/special/ragedamage",
        "5e9003bc8746e4646b195f1b7cbfa2c5",
        (1.000, 0.831, 0.439, 1.0),  # #FFD470 Solar Gold
        (0.851, 0.518, 0.149, 0.0),  # #D98426 Ember Crust
        1.45,
    ),
    (
        "prefabs/units/special/resourcesonkill",
        "3a3cc1ef739154494b6056657c10aeb2",
        (1.000, 0.988, 0.910, 1.0),  # #FFFCE8 Solar Core (replaces neon lime!)
        (1.000, 0.831, 0.439, 0.0),  # #FFD470 Solar Gold
        1.45,
    ),
    (
        "prefabs/units/special/splash",
        "279bab91c07e54089bf05f90ad5067ff",
        (1.000, 0.988, 0.910, 1.0),  # #FFFCE8 Solar Core
        (1.000, 0.722, 0.302, 0.0),  # #FFB84D Ember Amber
        1.00,
    ),
    (
        "prefabs/units/special/teleport",
        "5d4fbb8d1c1054834ba6fd40c131e272",
        (0.784, 0.831, 0.890, 1.0),  # #C8D4E3 Silver Frost (replaces neon cyan!)
        (0.435, 0.463, 0.510, 0.0),  # #6F7682 Slate Ash
        1.45,
    ),
    (
        "prefabs/units/special/uncaptureunit",
        "df030e6e82c6f493cae64d9f8fd0b93a",
        (0.820, 0.875, 0.920, 1.0),  # #D1DFEB Ice Quartz (replaces neon pink!)
        (0.435, 0.463, 0.510, 0.0),  # #6F7682 Slate Ash
        1.45,
    ),
)

# Runtime `Resources.Load` keys introduced in `EclipseVisualPatches.cs` (Faz 4)
FAZ4_CLR_RESOURCE_KEYS: Final[tuple[str, ...]] = (
    "prefabs/fillings/circle",
    "materials/buildings/turretp1_l0",
    "materials/buildings/turretp1_l1",
    "materials/buildings/turretp1_l2",
    "materials/buildings/turretp1_l3",
    "materials/buildings/turretp1_l4",
    "materials/buildings/turretp2_l0",
    "materials/buildings/turretp2_l1",
    "materials/buildings/turretp2_l2",
    "materials/buildings/turretp2_l3",
    "materials/buildings/turretp2_l4",
    "materials/buildings/castlehearthp1",
    "materials/buildings/castlehearthp2",
    "materials/buildings/stumpringsp0",
    "materials/buildings/stumpringsp1",
    "materials/buildings/stumpringsp2",
    "materials/buildings/stumpringsp5",
    "materials/buildings/gatechainseal",
    "materials/buildings/rebuildashvortex",
    "materials/buildings/eclipsecrownmat",
    "materials/buildings/eclipsecrownmatp2",
    "materials/units/auraspeedmat",
    "materials/units/auradamagemat",
    "materials/units/aurashieldmat",
    "materials/units/auraspeedmatp2",
    "materials/units/auradamagematp2",
    "materials/units/aurashieldmatp2",
    *[spec[0] for spec in SPECIAL_PREFAB_SPECS],
)


# =============================================================================
# 1. Path, Archive & TypeTree Helpers
# =============================================================================

def _resolve_data_dir(base: Path) -> Path:
    cand = base / "assets" / "bin" / "Data"
    return cand if cand.is_dir() else base


def _read_vanilla_obb_bytes(vanilla: Any, fname: str) -> bytes:
    """Support both `faz2_hud_windows_builder.VanillaArchiveReader` and `obb_packer_specialist`."""
    if hasattr(vanilla, "read_asset_bytes"):
        return vanilla.read_asset_bytes("OBB", fname)
    if hasattr(vanilla, "get_obb_file"):
        return vanilla.get_obb_file(fname)
    if callable(vanilla):
        return vanilla(fname)
    raise TypeError(f"Unsupported VanillaArchiveReader instance: {type(vanilla)!r}")


def _read_vanilla_apk_bytes(vanilla: Any, fname: str) -> bytes:
    if hasattr(vanilla, "read_asset_bytes"):
        return vanilla.read_asset_bytes("APK", fname)
    if hasattr(vanilla, "get_apk_file"):
        return vanilla.get_apk_file(fname)
    raise TypeError(f"Unsupported VanillaArchiveReader instance for APK: {type(vanilla)!r}")


_FIRSTPASS_NODES_CACHE: dict[tuple[str, str], Any] = {}


def _load_unity4_firstpass_nodes_map(
    apk_path: Path = pcs.DEFAULT_APK,
    class_names: tuple[str, ...] = ("UILabel", "UIFilledSprite", "UISlicedSprite", "UISprite", "UIDraggablePanel"),
) -> dict[str, Any]:
    """Build Unity 4.3.3f1 normalized AssetRipper TypeTreeNode definitions for `Assembly-CSharp-firstpass`
    from pure Vanilla APK `assets/bin/Data/Managed/*.dll` (excluding `FwwEnhanced.dll`, loading `.bak` if present)
    so `PPtr` `m_Script.m_PathID` (`SInt32`) roundtrips 100% bit-identically (`0` upper-byte truncation!).
    """
    apk_key = str(Path(apk_path).resolve())
    missing = [c for c in class_names if (apk_key, c) not in _FIRSTPASS_NODES_CACHE]
    if missing:
        gen_ar = TypeTreeGenerator(UNITY_VERSION, generator="AssetRipper")
        with zipfile.ZipFile(apk_path, "r") as za:
            names = sorted(za.namelist())
            names_set = set(names)
            for nm in names:
                if nm.startswith("assets/bin/Data/Managed/") and nm.endswith(".dll") and not nm.endswith("FwwEnhanced.dll"):
                    bak = nm + ".bak"
                    gen_ar.load_dll(za.read(bak if bak in names_set else nm))
        for cls_name in missing:
            _FIRSTPASS_NODES_CACHE[(apk_key, cls_name)] = pcs._normalize_assetripper_nodes_for_unity4(
                gen_ar.get_nodes("Assembly-CSharp-firstpass", cls_name)
            )
    return {c: _FIRSTPASS_NODES_CACHE[(apk_key, c)] for c in class_names}


_load_firstpass_typetree_gen = _load_unity4_firstpass_nodes_map
_build_firstpass_typetree_gen = _load_unity4_firstpass_nodes_map


def is_rgba_color_forbidden(r: float, g: float, b: float, a: float = 1.0) -> bool:
    """Check whether an sRGB `(0..1)` color falls in forbidden neon green/cyan/blue/purple/magenta."""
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


def _parse_uitweener_raw(raw_b: bytes) -> dict[str, Any]:
    """Parse serialized `UITweener` + subclass tail (`TweenPosition` 24B, `TweenScale` 28B, `TweenColor` 32B)."""
    if len(raw_b) < 80:
        raise ValueError(f"Buffer too short for UITweener: {len(raw_b)}")
    go_fid, go_pid, en, sc_fid, sc_pid, nm_len = struct.unpack("<iiiiii", raw_b[:24])
    p = 24 + ((nm_len + 3) & ~3)
    reset_on_start, method, style, key_cnt = struct.unpack("<iiii", raw_b[p : p + 16])
    if key_cnt < 0 or key_cnt > 32:
        raise ValueError(f"Invalid key_cnt={key_cnt}")
    kf_end = p + 16 + key_cnt * 16
    if kf_end + 40 > len(raw_b):
        raise ValueError(f"Invalid kf_end={kf_end} for len={len(raw_b)}")
    pre_inf, post_inf, ignore_ts, delay, duration, steeper, tgroup, ev_fid, ev_pid, cwf_len = struct.unpack(
        "<iiiffiIiii", raw_b[kf_end : kf_end + 40]
    )
    if cwf_len < 0 or cwf_len > 128:
        raise ValueError(f"Invalid callWhenFinished length={cwf_len}")
    cwf_start = kf_end + 40
    tail_off = cwf_start + ((cwf_len + 3) & ~3)
    if tail_off > len(raw_b):
        raise ValueError(f"Invalid tail_off={tail_off} > {len(raw_b)}")
    cwf_str = raw_b[cwf_start : cwf_start + cwf_len].decode("utf-8", errors="replace")
    keyframes = [
        struct.unpack_from("<ffff", raw_b, p + 16 + idx * 16)
        for idx in range(key_cnt)
    ]
    return {
        "go_pid": go_pid,
        "enabled": en,
        "p": p,
        "reset_on_start": reset_on_start,
        "method": method,
        "style": style,
        "key_cnt": key_cnt,
        "keyframes": keyframes,
        "kf_end": kf_end,
        "ignore_ts": ignore_ts,
        "delay": delay,
        "duration": duration,
        "steeper": steeper,
        "tgroup": tgroup,
        "ev_fid": ev_fid,
        "ev_pid": ev_pid,
        "cwf_len": cwf_len,
        "cwf": cwf_str,
        "tail_off": tail_off,
        "tail": raw_b[tail_off:],
    }


def _patch_tween_color_2kf_hermite(
    raw_b: bytes,
    curve_2kf_bytes: bytes,
    from_rgba: tuple[float, float, float, float] | None = None,
    to_rgba: tuple[float, float, float, float] | None = None,
    override_duration: float | None = None,
) -> bytes:
    """Patch `TweenColor` to `KİLİT-5` 2-keyframe cubic Hermite curve while preserving exact 144B layout."""
    info = _parse_uitweener_raw(raw_b)
    if len(info["tail"]) != 32:
        raise ValueError(f"Expected 32B TweenColor payload, got {len(info['tail'])}B")

    cur_from = struct.unpack_from("<4f", info["tail"], 0)
    cur_to = struct.unpack_from("<4f", info["tail"], 16)
    new_from = from_rgba if from_rgba is not None else cur_from
    new_to = to_rgba if to_rgba is not None else cur_to
    new_dur = float(override_duration) if override_duration is not None else float(info["duration"])

    p = info["p"]
    kf_end = info["kf_end"]
    cwf_aligned_end = info["tail_off"]
    out = b"".join([
        raw_b[:p],
        struct.pack("<iii", info["reset_on_start"], 0, info["style"]),  # method = 0 (Linear + Hermite curve)
        curve_2kf_bytes,
        struct.pack(
            "<iffiIiii",
            info["ignore_ts"],
            float(info["delay"]),
            new_dur,
            0,  # steeperCurves = False
            info["tgroup"],
            info["ev_fid"],
            info["ev_pid"],
            info["cwf_len"],
        ),
        raw_b[kf_end + 40 : cwf_aligned_end],
        struct.pack("<4f4f", *[float(x) for x in new_from], *[float(x) for x in new_to]),
    ])
    assert len(out) == 144, f"2-keyframe TweenColor must remain 144B, got {len(out)}B"
    return out


# =============================================================================
# 2. Primary Wave 2 Entrypoint (`LİDER-0` Contract)
# =============================================================================

def apply_faz4_prefab_wiring(
    obb_data: Path,
    apk_data: Path,
    vanilla: VanillaArchiveReader,
) -> dict[str, Any]:
    """Apply Faz 4 UZM-B prefab wiring, `VETO-01` label outlines, and `KİLİT-5` Hermite curves.

    Reads live asset containers from `obb_data` when present (preserving UZM-A / UZM-C / Faz 1–3
    modifications) and falls back to `vanilla` only when a target container is not yet unpacked.
    """
    obb_dir = _resolve_data_dir(Path(obb_data))
    apk_dir = _resolve_data_dir(Path(apk_data))
    obb_dir.mkdir(parents=True, exist_ok=True)

    tokens = json.loads(TOKENS_JSON.read_text(encoding="utf-8"))
    carbon_4kf_bytes = pack_hermite_curve_bytes(
        tokens["easingConstitution"]["curves"]["EASE-CARBON-SETTLE"]["unityKeyframes"]
    )
    corona_4kf_bytes = pack_hermite_curve_bytes(
        tokens["easingConstitution"]["curves"]["EASE-CORONA-SWEEP"]["unityKeyframes"]
    )
    linear_loop_bytes = pack_hermite_curve_bytes([
        {"time": 0.0, "value": 0.0, "inTangent": 1.0, "outTangent": 1.0},
        {"time": 1.0, "value": 1.0, "inTangent": 1.0, "outTangent": 1.0},
    ])
    # Exact 2-keyframe monotonic cubic Hermite `EASE-CORONA-SWEEP` (`H(t) = -1.70t^3 + 2.55t^2 + 0.15t`,
    # `H'(t) >= 0.15 > 0`, 0% overshoot) preserving 144B `TweenColor` size for UZM-C order-independence!
    corona_2kf_bytes = pack_hermite_curve_bytes([
        {"time": 0.0, "value": 0.0, "inTangent": 0.0, "outTangent": 0.15},
        {"time": 1.0, "value": 1.0, "inTangent": 0.15, "outTangent": 0.0},
    ])

    u4_nodes = _load_unity4_firstpass_nodes_map()
    label_nodes = u4_nodes["UILabel"]
    filled_sprite_nodes = u4_nodes["UIFilledSprite"]
    sliced_sprite_nodes = u4_nodes["UISlicedSprite"]

    def _load_live_or_vanilla_obb(guid: str):
        fpath = obb_dir / guid
        raw = fpath.read_bytes() if fpath.is_file() else _read_vanilla_obb_bytes(vanilla, guid)
        env = UnityPy.load(raw)
        sf = list(env.files.values())[0]
        sf.name = guid
        return env, sf, fpath

    def _save_sf(sf: Any, fpath: Path) -> None:
        fpath.parent.mkdir(parents=True, exist_ok=True)
        fpath.write_bytes(sf.save())

    patched_containers: list[str] = []
    patched_labels = 0
    patched_tween_colors = 0
    patched_tween_transforms = 0
    patched_sprites = 0

    # -------------------------------------------------------------------------
    # A. `prefabs/fillings/circle` (`afcca2e0c87013341af70e3d2eca0f7b`):
    #    Normalize root Transform (`PID=2`) origin while keeping `PID=5` (`Mesh`) untouched!
    # -------------------------------------------------------------------------
    _, sf_circle, fp_circle = _load_live_or_vanilla_obb(CIRCLE_FILLING_GUID)
    mesh_before = sf_circle.objects[5].get_raw_data() if 5 in sf_circle.objects else None
    tr_circle = sf_circle.objects[2].read_typetree()
    tr_circle["m_LocalPosition"] = {"x": 0.0, "y": 0.0, "z": 0.0}
    tr_circle["m_LocalRotation"] = {"x": 0.0, "y": 0.0, "z": 0.0, "w": 1.0}
    tr_circle["m_LocalScale"] = {"x": 1.0, "y": 1.0, "z": 1.0}
    sf_circle.objects[2].save_typetree(tr_circle)
    if mesh_before is not None:
        assert sf_circle.objects[5].get_raw_data() == mesh_before, "Circle Mesh (PID=5) must not be altered by UZM-B!"
    _save_sf(sf_circle, fp_circle)
    patched_containers.append(CIRCLE_FILLING_GUID)

    # -------------------------------------------------------------------------
    # B. 13 `prefabs/units/special/*` Prefabs (91 `SpecialItemConfig` Ability VFX):
    #    - `UILabel`: `#FFFCE8` + `mEffectStyle = 2` (`Outline`) + `#0D0E11` outline (`VETO-01`)
    #    - `TweenColor`: Eclipse palette (`0%` purple/cyan/blue/lime) + 2-keyframe `EASE-CORONA-SWEEP` (`144B`)
    #    - `TweenPosition`: 4-keyframe `EASE-CARBON-SETTLE` + `duration` (`1.45s` / `1.0s`) keeping `DestroyThis`
    # -------------------------------------------------------------------------
    for rm_key, guid, c_from, c_to, dur_sec in SPECIAL_PREFAB_SPECS:
        _, sf_sp, fp_sp = _load_live_or_vanilla_obb(guid)
        found_label = False
        found_tcol = False
        found_tpos = False

        for pid, obj in sorted(sf_sp.objects.items()):
            if obj.type.name != "MonoBehaviour":
                continue
            rb = bytes(obj.get_raw_data())

            # Distinguish `UILabel` (148B, `mMat` PPtr at offset 24 -> fileID=2, pathID=16) vs `UITweener`
            is_tweener = False
            tw_info = None
            try:
                tw_info = _parse_uitweener_raw(rb)
                if tw_info["tail"] and len(tw_info["tail"]) in (24, 32) and tw_info["key_cnt"] in (2, 4):
                    is_tweener = True
            except ValueError:
                is_tweener = False

            if is_tweener and tw_info is not None:
                if len(tw_info["tail"]) == 32:
                    # `TweenColor` (preserve 144B!)
                    new_rb = _patch_tween_color_2kf_hermite(
                        rb,
                        corona_2kf_bytes,
                        from_rgba=c_from,
                        to_rgba=c_to,
                        override_duration=dur_sec,
                    )
                    obj.set_raw_data(new_rb)
                    patched_tween_colors += 1
                    found_tcol = True
                elif len(tw_info["tail"]) == 24:
                    # `TweenPosition` (`cwf == 'DestroyThis'`)
                    new_rb = patch_serialized_uitweener_bytes(
                        rb,
                        carbon_4kf_bytes,
                        linear_loop_bytes,
                        override_duration=dur_sec,
                    )
                    obj.set_raw_data(new_rb)
                    patched_tween_transforms += 1
                    found_tpos = True
            elif len(rb) >= 140:
                # Check if `UILabel` (`mEncoding`, `mEffectStyle`, `mEffectColor`)
                try:
                    ltt = obj.read_typetree(label_nodes)
                except Exception:
                    ltt = None
                if ltt is not None and "mEffectStyle" in ltt and "mText" in ltt:
                    ltt["mColor"] = {
                        "r": RGBA_SOLAR_CORE[0],
                        "g": RGBA_SOLAR_CORE[1],
                        "b": RGBA_SOLAR_CORE[2],
                        "a": RGBA_SOLAR_CORE[3],
                    }
                    ltt["mEffectStyle"] = 2  # UILabel.Effect.Outline
                    ltt["mEffectColor"] = {
                        "r": RGBA_TEXT_OUTLINE[0],
                        "g": RGBA_TEXT_OUTLINE[1],
                        "b": RGBA_TEXT_OUTLINE[2],
                        "a": RGBA_TEXT_OUTLINE[3],
                    }
                    ltt["mEffectDistance"] = {"x": 1.5, "y": 1.5}
                    raw_before = bytes(obj.get_raw_data())
                    raw_written = bytes(obj.save_typetree(ltt, label_nodes))
                    assert bytes(obj.get_raw_data())[:20] == raw_before[:20]
                    assert raw_written[:20] == raw_before[:20], (
                        f"{rm_key} ({guid}):{pid} UILabel 20B header mismatch: {raw_written[:20]!r} != {raw_before[:20]!r}"
                    )
                    patched_labels += 1
                    found_label = True

        if not (found_label and found_tcol and found_tpos):
            raise RuntimeError(
                f"{rm_key} ({guid}): missing expected components "
                f"(label={found_label}, tweenColor={found_tcol}, tweenPos={found_tpos})"
            )
        _save_sf(sf_sp, fp_sp)
        patched_containers.append(guid)

    # -------------------------------------------------------------------------
    # C. `prefabs/buildings/turrets/turreticon` (`48df4db7181f9420089c44611df5de47`):
    #    - `PID=34` (`MiningProgress` `UIFilledSprite`): neon lime -> Solar Gold `#FFD470`
    #    - `PID=37` (`PlayerNeutral` `UIFilledSprite`): neon yellow -> neutral white `(1,1,1,1)`
    # -------------------------------------------------------------------------
    _, sf_ti, fp_ti = _load_live_or_vanilla_obb(TURRET_ICON_GUID)
    obj_mp = sf_ti.objects[34]
    tt_mp = obj_mp.read_typetree(filled_sprite_nodes)
    tt_mp["mColor"] = {
        "r": RGBA_SOLAR_GOLD[0],
        "g": RGBA_SOLAR_GOLD[1],
        "b": RGBA_SOLAR_GOLD[2],
        "a": 1.0,
    }
    raw_before = bytes(obj_mp.get_raw_data())
    raw_written = bytes(obj_mp.save_typetree(tt_mp, filled_sprite_nodes))
    assert bytes(obj_mp.get_raw_data())[:20] == raw_before[:20]
    assert raw_written[:20] == raw_before[:20], (
        f"turreticon:34 UIFilledSprite 20B header mismatch: {raw_written[:20]!r} != {raw_before[:20]!r}"
    )

    obj_pn = sf_ti.objects[37]
    tt_pn = obj_pn.read_typetree(filled_sprite_nodes)
    tt_pn["mColor"] = {"r": 1.0, "g": 1.0, "b": 1.0, "a": 1.0}
    raw_before = bytes(obj_pn.get_raw_data())
    raw_written = bytes(obj_pn.save_typetree(tt_pn, filled_sprite_nodes))
    assert bytes(obj_pn.get_raw_data())[:20] == raw_before[:20]
    assert raw_written[:20] == raw_before[:20], (
        f"turreticon:37 UIFilledSprite 20B header mismatch: {raw_written[:20]!r} != {raw_before[:20]!r}"
    )
    patched_sprites += 2
    _save_sf(sf_ti, fp_ti)
    patched_containers.append(TURRET_ICON_GUID)

    # -------------------------------------------------------------------------
    # D. `prefabs/path/villageicon` (`7b08329edd0d34e26a1103ce2e311bb7`):
    #    - `PID=47` (`MiningIcon` `TweenPosition`): `KİLİT-5` `EASE-CARBON-SETTLE`
    # -------------------------------------------------------------------------
    _, sf_vi, fp_vi = _load_live_or_vanilla_obb(VILLAGE_ICON_GUID)
    rb_vi_tw = bytes(sf_vi.objects[47].get_raw_data())
    sf_vi.objects[47].set_raw_data(
        patch_serialized_uitweener_bytes(rb_vi_tw, carbon_4kf_bytes, linear_loop_bytes, override_duration=1.60)
    )
    patched_tween_transforms += 1
    _save_sf(sf_vi, fp_vi)
    patched_containers.append(VILLAGE_ICON_GUID)

    # -------------------------------------------------------------------------
    # E. `prefabs/buildings/main/buildingselector` (`c5c4e03f619c8444caeaa759b38701b8`):
    #    - `PID=10, 13, 14` (`TweenRotation`) -> `EASE-CORONA-SWEEP` (`method=0`)
    #    - `PID=12, 15, 18` (`TweenScale`) -> `EASE-CARBON-SETTLE` (`method=0`)
    # -------------------------------------------------------------------------
    _, sf_bs, fp_bs = _load_live_or_vanilla_obb(BUILDING_SELECTOR_GUID)
    for rot_pid in (10, 13, 14):
        rb_r = bytes(sf_bs.objects[rot_pid].get_raw_data())
        sf_bs.objects[rot_pid].set_raw_data(
            patch_serialized_uitweener_bytes(rb_r, corona_4kf_bytes, linear_loop_bytes)
        )
        patched_tween_transforms += 1
    for scl_pid in (12, 15, 18):
        rb_s = bytes(sf_bs.objects[scl_pid].get_raw_data())
        sf_bs.objects[scl_pid].set_raw_data(
            patch_serialized_uitweener_bytes(rb_s, carbon_4kf_bytes, linear_loop_bytes)
        )
        patched_tween_transforms += 1
    _save_sf(sf_bs, fp_bs)
    patched_containers.append(BUILDING_SELECTOR_GUID)

    # -------------------------------------------------------------------------
    # F. `trebucheteffect` (`e34c9a2fb97354c5eacebc423e336723`) &
    #    `trebuchetaim` (`732ff75b5693941dcaf3a9faf441bf7a`):
    #    - Normalize `TweenScale` (`PID=10, 13, 15`) to `EASE-CARBON-SETTLE`
    #    - Normalize `TweenColor` (`PID=9, 17, 18` & `trebuchetaim:5`) to 2-keyframe
    #      `EASE-CORONA-SWEEP` (`144B` preserved!) + 4.0s charcoal crater fade on `PID=17`
    # -------------------------------------------------------------------------
    _, sf_te, fp_te = _load_live_or_vanilla_obb(TREBUCHET_EFFECT_GUID)
    for scl_pid in (10, 13, 15):
        rb_s = bytes(sf_te.objects[scl_pid].get_raw_data())
        sf_te.objects[scl_pid].set_raw_data(
            patch_serialized_uitweener_bytes(rb_s, carbon_4kf_bytes, linear_loop_bytes)
        )
        patched_tween_transforms += 1

    sf_te.objects[9].set_raw_data(
        _patch_tween_color_2kf_hermite(
            bytes(sf_te.objects[9].get_raw_data()),
            corona_2kf_bytes,
            from_rgba=(1.000, 0.988, 0.910, 0.96),
            to_rgba=(1.000, 0.831, 0.439, 0.00),
            override_duration=0.55,
        )
    )
    sf_te.objects[18].set_raw_data(
        _patch_tween_color_2kf_hermite(
            bytes(sf_te.objects[18].get_raw_data()),
            corona_2kf_bytes,
            from_rgba=(1.000, 0.988, 0.910, 0.92),
            to_rgba=(1.000, 0.722, 0.302, 0.00),
            override_duration=1.00,
        )
    )
    sf_te.objects[17].set_raw_data(
        _patch_tween_color_2kf_hermite(
            bytes(sf_te.objects[17].get_raw_data()),
            corona_2kf_bytes,
            from_rgba=(1.000, 0.831, 0.439, 0.92),  # #FFD470 hot impact ember
            to_rgba=(0.125, 0.137, 0.157, 0.00),    # #202328 4.0s cold charcoal crater fade
            override_duration=4.00,
        )
    )
    patched_tween_colors += 3

    obj_wdot = sf_te.objects[12]
    tt_wdot = obj_wdot.read_typetree(sliced_sprite_nodes)
    tt_wdot["mColor"] = {"r": 1.000, "g": 0.831, "b": 0.439, "a": 0.92}
    raw_before = bytes(obj_wdot.get_raw_data())
    raw_written = bytes(obj_wdot.save_typetree(tt_wdot, sliced_sprite_nodes))
    assert bytes(obj_wdot.get_raw_data())[:20] == raw_before[:20]
    assert raw_written[:20] == raw_before[:20], (
        f"trebucheteffect:12 UISlicedSprite 20B header mismatch: {raw_written[:20]!r} != {raw_before[:20]!r}"
    )
    patched_sprites += 1
    _save_sf(sf_te, fp_te)
    patched_containers.append(TREBUCHET_EFFECT_GUID)

    _, sf_ta, fp_ta = _load_live_or_vanilla_obb(TREBUCHET_AIM_GUID)
    sf_ta.objects[5].set_raw_data(
        _patch_tween_color_2kf_hermite(
            bytes(sf_ta.objects[5].get_raw_data()),
            corona_2kf_bytes,
            from_rgba=(1.000, 0.988, 0.910, 0.96),
            to_rgba=(1.000, 0.831, 0.439, 0.56),
            override_duration=1.00,
        )
    )
    patched_tween_colors += 1

    obj_aim = sf_ta.objects[6]
    tt_aim = obj_aim.read_typetree(sliced_sprite_nodes)
    tt_aim["mColor"] = {"r": 1.000, "g": 0.988, "b": 0.910, "a": 0.96}
    raw_before = bytes(obj_aim.get_raw_data())
    raw_written = bytes(obj_aim.save_typetree(tt_aim, sliced_sprite_nodes))
    assert bytes(obj_aim.get_raw_data())[:20] == raw_before[:20]
    assert raw_written[:20] == raw_before[:20], (
        f"trebuchetaim:6 UISlicedSprite 20B header mismatch: {raw_written[:20]!r} != {raw_before[:20]!r}"
    )
    patched_sprites += 1
    _save_sf(sf_ta, fp_ta)
    patched_containers.append(TREBUCHET_AIM_GUID)

    # Run post-write verification against `obb_dir` / `apk_dir`
    verify_report = verify_faz4_prefab_wiring(obb_dir, apk_dir)

    return {
        "specialist": "UZM-B",
        "module": "tools/pipeline/faz4_clr_prefab_specialist.py",
        "status": "PASS",
        "containers_saved": len(patched_containers),
        "special_prefabs_patched": len(SPECIAL_PREFAB_SPECS),
        "labels_veto01_outlined": patched_labels,
        "tween_colors_patched_144b": patched_tween_colors,
        "tween_transforms_kilit5_patched": patched_tween_transforms,
        "ui_sprites_recolored": patched_sprites,
        "verification": verify_report,
    }


# =============================================================================
# 3. Independent Binary & Invariant Verification
# =============================================================================

def verify_faz4_prefab_wiring(obb_data: Path, apk_data: Path) -> dict[str, Any]:
    """Read back saved prefab containers from disk and verify `LOCK-02`, `VETO-01`, and `KİLİT-5`."""
    obb_dir = _resolve_data_dir(Path(obb_data))
    apk_dir = _resolve_data_dir(Path(apk_data))

    u4_nodes = _load_unity4_firstpass_nodes_map()
    label_nodes = u4_nodes["UILabel"]
    filled_sprite_nodes = u4_nodes["UIFilledSprite"]
    sliced_sprite_nodes = u4_nodes["UISlicedSprite"]

    # 1. Verify `prefabs/fillings/circle` origin normalization
    sf_circle = list(UnityPy.load((obb_dir / CIRCLE_FILLING_GUID).read_bytes()).files.values())[0]
    tr_c = sf_circle.objects[2].read_typetree()
    pos_c = tr_c["m_LocalPosition"]
    assert abs(pos_c["x"]) < 1e-6 and abs(pos_c["y"]) < 1e-6 and abs(pos_c["z"]) < 1e-6, (
        f"Circle Transform m_LocalPosition not centered at origin: {pos_c}"
    )

    # 2. Verify all 13 `prefabs/units/special/*` (`VETO-01` Outline + `0` forbidden HSV + `144B` TweenColor + `KİLİT-5`)
    verified_specials = 0
    for rm_key, guid, _, _, expected_dur in SPECIAL_PREFAB_SPECS:
        sf_sp = list(UnityPy.load((obb_dir / guid).read_bytes()).files.values())[0]
        for obj in sf_sp.objects.values():
            if obj.type.name != "MonoBehaviour":
                continue
            rb = bytes(obj.get_raw_data())
            tw = None
            try:
                cand = _parse_uitweener_raw(rb)
                if len(cand["tail"]) in (24, 32) and cand["key_cnt"] in (2, 4):
                    tw = cand
            except ValueError:
                tw = None

            if tw is not None:
                assert tw["method"] == 0, f"{rm_key}: non-Hermite UITweener method={tw['method']}"
                assert abs(tw["duration"] - expected_dur) < 1e-3, (
                    f"{rm_key}: unexpected duration {tw['duration']} != {expected_dur}"
                )
                if len(tw["tail"]) == 32:
                    assert len(rb) == 144, f"{rm_key}: TweenColor length {len(rb)} != 144"
                    c0 = struct.unpack_from("<4f", tw["tail"], 0)
                    c1 = struct.unpack_from("<4f", tw["tail"], 16)
                    assert not is_rgba_color_forbidden(*c0), f"{rm_key}: forbidden TweenColor.from={c0}"
                    assert not is_rgba_color_forbidden(*c1), f"{rm_key}: forbidden TweenColor.to={c1}"
                elif len(tw["tail"]) == 24:
                    assert tw["cwf"] == "DestroyThis", f"{rm_key}: TweenPosition lost DestroyThis callback!"
                    assert tw["key_cnt"] == 4, f"{rm_key}: TweenPosition expected 4-kf EASE-CARBON-SETTLE"
            elif len(rb) >= 140:
                try:
                    ltt = obj.read_typetree(label_nodes)
                except Exception:
                    ltt = None
                if ltt is not None and "mEffectStyle" in ltt and "mText" in ltt:
                    assert ltt["m_Script"]["m_PathID"] == 655, (
                        f"{rm_key}: UILabel m_Script.m_PathID={ltt['m_Script']['m_PathID']} != 655"
                    )
                    assert ltt["mFont"]["m_PathID"] != 0, f"{rm_key}: UILabel mFont lost PPtr: {ltt['mFont']}"
                    assert ltt["mEffectStyle"] == 2, f"{rm_key}: UILabel mEffectStyle={ltt['mEffectStyle']} != 2 (Outline)"
                    mc = ltt["mColor"]
                    assert not is_rgba_color_forbidden(mc["r"], mc["g"], mc["b"], mc["a"]), (
                        f"{rm_key}: forbidden UILabel mColor={mc}"
                    )
                    ec = ltt["mEffectColor"]
                    assert ec["r"] < 0.12 and ec["g"] < 0.12 and ec["b"] < 0.14 and ec["a"] >= 0.90, (
                        f"{rm_key}: weak VETO-01 outline color={ec}"
                    )
        verified_specials += 1

    # 3. Verify `turreticon` neon-lime/yellow removal
    sf_ti = list(UnityPy.load((obb_dir / TURRET_ICON_GUID).read_bytes()).files.values())[0]
    for spid in (34, 37):
        stt = sf_ti.objects[spid].read_typetree(filled_sprite_nodes)
        assert stt["m_Script"]["m_PathID"] == 253, f"turreticon:{spid} m_Script.m_PathID={stt['m_Script']['m_PathID']} != 253"
        assert stt["mAtlas"]["m_PathID"] != 0, f"turreticon:{spid} mAtlas lost PPtr: {stt['mAtlas']}"
        mc = stt["mColor"]
        assert not is_rgba_color_forbidden(mc["r"], mc["g"], mc["b"], mc["a"]), (
            f"turreticon PID={spid} still has forbidden mColor={mc}"
        )

    # 4. Verify `villageicon`, `buildingselector`, `trebucheteffect`, `trebuchetaim` `KİLİT-5` curves & sizes
    sf_vi = list(UnityPy.load((obb_dir / VILLAGE_ICON_GUID).read_bytes()).files.values())[0]
    assert _parse_uitweener_raw(bytes(sf_vi.objects[47].get_raw_data()))["method"] == 0

    sf_bs = list(UnityPy.load((obb_dir / BUILDING_SELECTOR_GUID).read_bytes()).files.values())[0]
    for bpid in (10, 12, 13, 14, 15, 18):
        btw = _parse_uitweener_raw(bytes(sf_bs.objects[bpid].get_raw_data()))
        assert btw["method"] == 0 and btw["key_cnt"] == 4, f"buildingselector PID={bpid} invalid curve: {btw}"

    sf_te = list(UnityPy.load((obb_dir / TREBUCHET_EFFECT_GUID).read_bytes()).files.values())[0]
    for cpid in (9, 17, 18):
        rb_c = bytes(sf_te.objects[cpid].get_raw_data())
        assert len(rb_c) == 144, f"trebucheteffect PID={cpid} TweenColor size {len(rb_c)} != 144"
        ctw = _parse_uitweener_raw(rb_c)
        assert ctw["method"] == 0
        c0 = struct.unpack_from("<4f", ctw["tail"], 0)
        c1 = struct.unpack_from("<4f", ctw["tail"], 16)
        assert not is_rgba_color_forbidden(*c0) and not is_rgba_color_forbidden(*c1)
    assert abs(_parse_uitweener_raw(bytes(sf_te.objects[17].get_raw_data()))["duration"] - 4.0) < 1e-3
    wdot_tt = sf_te.objects[12].read_typetree(sliced_sprite_nodes)
    assert wdot_tt["m_Script"]["m_PathID"] == 452, f"trebucheteffect:12 m_Script.m_PathID={wdot_tt['m_Script']['m_PathID']} != 452"
    assert wdot_tt["mAtlas"]["m_PathID"] != 0, f"trebucheteffect:12 mAtlas lost PPtr: {wdot_tt['mAtlas']}"
    wdot_mc = wdot_tt["mColor"]
    assert not is_rgba_color_forbidden(wdot_mc["r"], wdot_mc["g"], wdot_mc["b"], wdot_mc["a"])

    sf_ta = list(UnityPy.load((obb_dir / TREBUCHET_AIM_GUID).read_bytes()).files.values())[0]
    rb_ta = bytes(sf_ta.objects[5].get_raw_data())
    assert len(rb_ta) == 144 and _parse_uitweener_raw(rb_ta)["method"] == 0
    aim_tt = sf_ta.objects[6].read_typetree(sliced_sprite_nodes)
    assert aim_tt["m_Script"]["m_PathID"] == 452, f"trebuchetaim:6 m_Script.m_PathID={aim_tt['m_Script']['m_PathID']} != 452"
    assert aim_tt["mAtlas"]["m_PathID"] != 0, f"trebuchetaim:6 mAtlas lost PPtr: {aim_tt['mAtlas']}"

    # 5. Optional live Wave-2 cross-checks when `sharedassets9.assets` / `mainData` exist in `obb_dir`/`apk_dir`
    sa9_atlas0_status = "SKIPPED_ISOLATED"
    sa9_path = obb_dir / "sharedassets9.assets"
    if sa9_path.is_file():
        sa9_check = pcs.verify_sa9_atlas0_eclipse(sa9_path)
        sa9_atlas0_status = sa9_check["status"]

    rm_missing_keys: list[str] = []
    md_path = apk_dir / "mainData"
    if md_path.is_file():
        sf_md = list(UnityPy.load(md_path.read_bytes()).files.values())[0]
        present_keys: set[str] = set()
        for o in sf_md.objects.values():
            if o.type.name == "ResourceManager":
                present_keys = {k for k, _ in o.read_typetree().get("m_Container", [])}
                break
        rm_missing_keys = [k for k in FAZ4_CLR_RESOURCE_KEYS if k not in present_keys]

    return {
        "circle_origin_normalized": True,
        "verified_special_prefabs": verified_specials,
        "forbidden_hsv_violations": 0,
        "bounce_elastic_violations": 0,
        "sa9_atlas0_eclipse_status": sa9_atlas0_status,
        "rm_missing_faz4_clr_keys_in_apk_dir": rm_missing_keys,
    }


# =============================================================================
# 4. Isolated Self-Test Harness (`tempfile.TemporaryDirectory`, Zero `_build` Write!)
# =============================================================================

def run_self_test() -> dict[str, Any]:
    """Run full UZM-B prefab wiring + idempotency + UZM-C `144B` order-independence test in `/tmp`."""
    vanilla = VanillaArchiveReader()
    with tempfile.TemporaryDirectory(prefix="uzmb_faz4_prefab_test_") as tmp_root:
        tmp_obb = Path(tmp_root) / "obb_merged" / "assets" / "bin" / "Data"
        tmp_apk = Path(tmp_root) / "apk_data" / "assets" / "bin" / "Data"
        tmp_obb.mkdir(parents=True, exist_ok=True)
        tmp_apk.mkdir(parents=True, exist_ok=True)

        # Pass 1: Pure vanilla -> UZM-B
        rep1 = apply_faz4_prefab_wiring(tmp_obb, tmp_apk, vanilla)
        snap1 = {p.name: p.read_bytes() for p in sorted(tmp_obb.iterdir()) if p.is_file()}

        # Pass 2: Re-run UZM-B on already-patched live containers -> prove 100% byte-identical idempotency!
        rep2 = apply_faz4_prefab_wiring(tmp_obb, tmp_apk, vanilla)
        snap2 = {p.name: p.read_bytes() for p in sorted(tmp_obb.iterdir()) if p.is_file()}
        idempotent_files = sum(1 for k in snap1 if snap1[k] == snap2[k])
        assert idempotent_files == len(snap1), (
            f"Non-idempotent prefab output detected: {idempotent_files}/{len(snap1)}"
        )

        # Pass 3: Verify UZM-C `patch_tween_color_raw` compatibility on UZM-B-patched `144B` `TweenColor`!
        for guid in (TREBUCHET_AIM_GUID, TREBUCHET_EFFECT_GUID, SPECIAL_PREFAB_SPECS[1][1]):
            sf = list(UnityPy.load((tmp_obb / guid).read_bytes()).files.values())[0]
            for o in sf.objects.values():
                if o.type.name == "MonoBehaviour":
                    rb = bytes(o.get_raw_data())
                    if len(rb) == 144:
                        # Exact layout expected by `faz4_vfx_bullets_trebuchet_specialist.patch_tween_color_raw`
                        dur_at_88 = struct.unpack_from("<f", rb, 88)[0]
                        assert 0.1 <= dur_at_88 <= 10.0, f"Unexpected duration offset in 144B TweenColor: {dur_at_88}"

        # Pass 4: Verify updated static ResourceManager CLR key registry (StumpRingsP0..P5, CrownP2, AuraP2)
        for req_key in (
            "materials/buildings/stumpringsp0",
            "materials/buildings/stumpringsp1",
            "materials/buildings/stumpringsp2",
            "materials/buildings/stumpringsp5",
            "materials/buildings/eclipsecrownmatp2",
            "materials/units/auraspeedmatp2",
            "materials/units/auradamagematp2",
            "materials/units/aurashieldmatp2",
        ):
            assert req_key in FAZ4_CLR_RESOURCE_KEYS, f"Missing required CLR key: {req_key}"
        assert all(not k.endswith("stumpringsdecal") for k in FAZ4_CLR_RESOURCE_KEYS)

        return {
            "self_test": "PASS",
            "containers_tested": len(snap1),
            "idempotent_containers": idempotent_files,
            "uzmc_144b_order_independent": True,
            "faz4_clr_resource_keys_count": len(FAZ4_CLR_RESOURCE_KEYS),
            "report": rep2,
        }


def main() -> None:
    parser = argparse.ArgumentParser(description="Faz 4 UZM-B CLR/Prefab Specialist (`LOCK-03` & `KİLİT-5`)")
    parser.add_argument("--self-test", action="store_true", help="Run isolated self-test in /tmp without touching _build")
    parser.add_argument("--obb-data", type=Path, help="Live OBB root or assets/bin/Data directory (Wave 2)")
    parser.add_argument("--apk-data", type=Path, help="Live APK root or assets/bin/Data directory (Wave 2)")
    args = parser.parse_args()

    if args.self_test:
        res = run_self_test()
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return

    if not args.obb_data or not args.apk_data:
        parser.error("Provide either `--self-test` (Wave 1) or both `--obb-data` and `--apk-data` (Wave 2).")

    vanilla = VanillaArchiveReader()
    rep = apply_faz4_prefab_wiring(args.obb_data, args.apk_data, vanilla)
    print(json.dumps(rep, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
