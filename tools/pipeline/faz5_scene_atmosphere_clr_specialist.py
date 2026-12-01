#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — Faz 5 UZM-B / R2-UZM-2 Specialist Module:
46-Scene Atmosphere (`LevelInfo` / `RenderSettings`), `level3` (`main.unity`) Loading Screen
(`ParticleSystem` + `UIFilledSprite` + `APK:sharedassets0.assets:2` `500x500` Eclipse Icon),
`level6` (`menu.unity`) Podium Isolation, `MenuFog` (`sa4:3` + `sa4:15`), `Lightbeam`,
`PathSwitcher` Junction Arrows & `MenuPoints` CLR/IL Companion.

Strict Wave-1 Isolation & Wave-2 Order-Independence Contract:
  - Owned pipeline module: `tools/pipeline/faz5_scene_atmosphere_clr_specialist.py`
  - Companion CLR/IL patch: `tools/ModPatcher/EclipseVisualPatches.cs` (`PatchMenuPointsCampaignNodes`)
  - Primary Wave 2 entrypoints:
      * `apply_level3_and_sa0_loading_screen_eclipse(obb_dir: Path, apk_dir: Path, vanilla=None) -> dict`
      * `apply_scene_atmosphere_and_menupoints(obb_dir: Path, apk_dir: Path, vanilla=None) -> dict`
      * `apply_faz5_scene_atmosphere_and_prefabs(obb_dir: Path, apk_dir: Path, vanilla=None) -> dict`
      * `verify_faz5_scene_atmosphere_and_geography(obb_dir: Path, apk_dir: Path, vanilla=None) -> dict`
  - Disjoint Container Ownership & Live-Container Preservation:
      Always loads live containers from `obb_dir` / `apk_dir` when present (falling back to `vanilla.read_asset_bytes`
      only when absent) so Faz 1–4 and Wave 1/2 `UZM-A` / `UZM-C` outputs are 100% preserved in any order:
      1. `level8 .. level42` (`35` battle scenes, honoring `Scene[13]=level12=map6.unity` &
         `Scene[14]=level13=map5.unity`): mutates ONLY `LevelInfo` (`raw[24:68]` 11 float32s, preserving
         `raw[:24]` header & `raw[68:]` `castles[]` byte-for-byte) and `RenderSettings` (`m_Fog = False`
         preserved for `CameraFog.cs` UI isolation). `0.000000f` deviation on ALL `Transform`, `Mesh`,
         `PathPoint`, `PathPoints`, `PathSwitcher`, `BuildingPlace`, `VillageMain`, and `LastMapTrigger`.
      2. `level6` (`menu.unity`): sets `RenderSettings` (`m_Fog = False`, `m_FogColor = #2A2F38`,
         `m_AmbientLight = #444954`), `FXCamera` (`PID=1948`) background `#2A2F38`, and sanitizes
         forbidden cyan/purple/neon-lime `ParticleSystem` vertex colors in `level6` while keeping all
         `Transform` (`35` `Point1..35` etc.) and `Mesh` objects at `0.000000f` deviation.
      3. `level3` (`main.unity` / `StaticLoader`) & `APK:sharedassets0.assets:2` (`500x500` `512x512`):
         calibrates `PS:113` (`FireBlue` -> Crimson Magma `#FF1A24 -> #9E0B14`), `PS:111` (`FireRed` ->
         White-Gold/Amber `#FFFCE8 -> #FFD470` preserving original alpha), `PS:112` (`End` -> Eclipse Gold
         `#FFD470 -> #D99226`), `PS:114` (`Back` -> White-Gold -> Eclipse Gold `#FFFCE8 -> #FFD470`),
         `MB:128` (`LoaderBack`), `MB:156` (`Loader`), and `MB:150` (`Foreground`) -> `#FFD470` (`0` `m_Script`
         drift across all `68` `MonoBehaviour`s), and converts `APK:sharedassets0.assets:2` (`500x500`) to
         Shou Sugi Ban charred wood (`#0D0E11 -> #242120`) + P1 White-Gold (`x < 256`) + P2 Crimson Magma
         (`x >= 256`, `B <= G` clamped `0%` purple/cyan) in `ETC_RGB4` (`131,072 B`) while keeping `sa0:1`
         and all `715` `MonoScript`s (`sa0:3..717`) 100% byte-identical.
      4. `sharedassets4.assets:3` (`MenuFog`) + `sharedassets4.assets:15` (`smoke` `32x32 RGBA32`):
         keeps `sa4:3` `m_Shader` strictly bound to `sa4:17` (`Mobile-Particle-Add`) for `KİLİT-3`
         shader-property self-test compatibility, and calibrates `sa4:15` to `#464E5C -> #A6B0BE`
         silver-ash eclipse mist (`peak alpha ~217`, additive energy `~30.5`, `m_MipMap=False`, `m_IsReadable=False`).
      5. `Lightbeam` (`14232fbb24ca11946a528f6f2240b43c:1` + `6e188b42285c4254cbf091ff72b5bb61:1`):
         preserves `sa4:17` shader binding and synthesizes a horizontal (`U`-axis, `m_StretchParticles=3`)
         left-to-right attenuating clean warm-white (`#F8F6F1 -> #FFFDF8`, `R >= G >= B`, `peak alpha ~242`)
         `64x64 RGBA32` shaft (`m_MipMap=False`, `m_IsReadable=False`) so both P1 white-gold and P2 crimson
         `LinkerVillageCatchColors` vertex colors multiply at full saturation without grey choking.
      6. `PathSwitcher` Junction Arrows (`Map 1–35` & `Map 32` `22` junctions — `>= 10:1` WCAG contrast):
         - `SwitcherSpriteValue:3` & `SwitcherSpriteMinimapValue:3` -> `#5A6270` (`a=0.58`) cold ash-steel
         - `SwitcherSpriteValueChecked:3` & `SwitcherSpriteMinimapValueChecked:3` -> `#FFF9E0` (`a=0.96`)
           incandescent white-gold (`0%` neon green, preserving exact `m_Script` PIDs `253` & `452`)
         - `sharedassets7.assets:48` (`ingame` `1024x1024 RGBA32` PMA): updates EXCLUSIVELY the `Arrow2`
           sprite rect (`x=0..201, y=536..1024`) with a crisp `2px` `#090A0D` obsidian outer contour and
           `#FFFCE8 -> #FFD470` ivory-gold core (`0` pixels modified outside `Arrow2`).
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import struct
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
import texture2ddecoder
import UnityPy
from UnityPy.enums import TextureFormat
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

REPO_ROOT: Final[Path] = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.pipeline import etc1_codec_specialist as ecs
from tools.pipeline import faz1_ui_font_builder as f1
from tools.pipeline import faz4_castles_towers_villages_specialist as uzma
from tools.pipeline import prefab_clr_specialist as pcs
from tools.pipeline.faz2_hud_windows_builder import VanillaArchiveReader

DEFAULT_APK: Final[Path] = REPO_ROOT / "FirstWoodWar_2.4_phone.apk"
UNITY_VERSION: Final[str] = "4.3.3f1"

# Container & Asset Identifiers
LOADING_SCENE_STREAM: Final[str] = "level3"
LOADING_MB_COUNT: Final[int] = 68
LOADING_GOLD_MB_TARGETS: Final[tuple[tuple[int, int, str, str], ...]] = (
    (128, 9, "LoaderBack", "waitingProgress"),
    (150, 34, "Foreground", "xp_color"),
    (156, 36, "Loader", "waitingProgress"),
)
ECLIPSE_GOLD_RGBA_F: Final[tuple[float, float, float, float]] = (1.0, 0.8313726, 0.4392157, 1.0)  # #FFD470

SA0_CONTAINER: Final[str] = "sharedassets0.assets"
SA0_ICON_TEX_PID: Final[int] = 2
SA0_ICON_TEX_NAME: Final[str] = "500x500"
SA0_ICON_SIZE: Final[int] = 512
SA0_ICON_ETC1_BYTES: Final[int] = 131072

MENU_SCENE_STREAM: Final[str] = "level6"
MENU_RENDER_SETTINGS_PID: Final[int] = 2068
MENU_FX_CAMERA_PID: Final[int] = 1948

SA4_CONTAINER: Final[str] = "sharedassets4.assets"
SA4_MENUFOG_MAT_PID: Final[int] = 3
SA4_SMOKE_TEX_PID: Final[int] = 15
SA4_PARTICLE_ADD_SHADER_PID: Final[int] = 17

LIGHTBEAM_MAT_GUID: Final[str] = "14232fbb24ca11946a528f6f2240b43c"
LIGHTBEAM_TEX_GUID: Final[str] = "6e188b42285c4254cbf091ff72b5bb61"

SA7_CONTAINER: Final[str] = "sharedassets7.assets"
SA7_INGAME_TEX_PID: Final[int] = 48
ARROW2_RECT_XYWH: Final[tuple[int, int, int, int]] = (0, 536, 201, 488)  # x=0..201, y=536..1024 (top-down)

SWITCHER_SPRITE_VALUE_GUID: Final[str] = "4d59a148d6ee94c51be5b313db5bb232"
SWITCHER_SPRITE_MINIMAP_VALUE_GUID: Final[str] = "6e552ee8c9fc049a7afad53cf4fae1d5"
SWITCHER_SPRITE_VALUE_CHECKED_GUID: Final[str] = "6d4bb62d16b0f4ab7b48a682964cd2e4"
SWITCHER_SPRITE_MINIMAP_VALUE_CHECKED_GUID: Final[str] = "e27e6146079b4487b8c5665f71d7ec0e"

SWITCHER_PASSIVE_RGBA: Final[tuple[float, float, float, float]] = (0.353, 0.384, 0.439, 0.58)  # #5A6270
SWITCHER_ACTIVE_RGBA: Final[tuple[float, float, float, float]] = (1.000, 0.976, 0.880, 0.96)   # #FFF9E0

LEVEL6_FOG_HEX: Final[str] = "#2A2F38"
LEVEL6_AMBIENT_HEX: Final[str] = "#444954"

# Protected gameplay MonoScript `m_PathID`s inside `sharedassets0.assets` (KİLİT-4 immobility audit)
PROTECTED_SHAREDASSETS0_SCRIPT_PIDS: Final[dict[int, str]] = {
    115: "PathPoint",
    681: "PathPoints",
    560: "BuildingPlace",
    31: "VillageMain",
}
PROTECTED_GAMEPLAY_CLASS_NAMES: Final[frozenset[str]] = frozenset({
    "PathPoint",
    "PathPoints",
    "PathSwitcher",
    "BuildingPlace",
    "VillageMain",
    "LastMapTrigger",
})


@dataclass(frozen=True)
class BattleSceneAtmosphereSpec:
    map_number: int
    scene_index: int
    level_stream: str
    unity_scene_path: str
    biome_group: str
    fog_hex: str
    ambient_hex: str
    min_fog_start: float = 95.0
    min_fog_end: float = 195.0
    fog_density: float = 0.018


def _build_canonical_35_battle_scene_specs() -> tuple[BattleSceneAtmosphereSpec, ...]:
    """Build exact 35-scene `LevelInfo` / `RenderSettings` atmosphere table (`MASTER_TASARIM_PLANI.md`
    L2733–2757 & L2875–2884), strictly honoring `Scene[13]=level12=map6.unity` and
    `Scene[14]=level13=map5.unity` reverse ordering.
    """
    # Map number -> (biome_group, fog_hex, ambient_hex, min_start, min_end, density)
    per_map_params: dict[int, tuple[str, str, str, float, float, float]] = {
        # Forest (`Map 1..4, 11, 14, 15`): fog `#272C35..#2A2F38`, ambient `#424854`
        1: ("Forest", "#2A2F38", "#424854", 95.0, 195.0, 0.018),
        2: ("Forest", "#2A2F38", "#424854", 95.0, 195.0, 0.018),
        3: ("Forest", "#292E37", "#424854", 95.0, 195.0, 0.018),
        4: ("Forest", "#272C35", "#424854", 95.0, 195.0, 0.018),
        # Swamp / Lake (`Map 5=level13!, Map 6=level12!, Map 7=level14, Map 10=level17`): fog `#242932..#262B34`, ambient `#3E4550`
        5: ("SwampLake", "#262B34", "#3E4550", 95.0, 195.0, 0.018),
        6: ("SwampLake", "#252A33", "#3E4550", 95.0, 195.0, 0.018),
        7: ("SwampLake", "#242932", "#3E4550", 95.0, 195.0, 0.018),
        # Cemetery / Carnival (`Map 8, 9, 12, 13`): fog `#252932`, ambient `#3D414C` (0% purple)
        8: ("CemeteryCarnival", "#252932", "#3D414C", 95.0, 195.0, 0.018),
        9: ("CemeteryCarnival", "#252932", "#3D414C", 95.0, 195.0, 0.018),
        10: ("SwampLake", "#262B34", "#3E4550", 95.0, 195.0, 0.018),
        11: ("Forest", "#282D36", "#424854", 95.0, 195.0, 0.018),
        12: ("CemeteryCarnival", "#252932", "#3D414C", 95.0, 195.0, 0.018),
        13: ("CemeteryCarnival", "#252932", "#3D414C", 95.0, 195.0, 0.018),
        14: ("Forest", "#282D36", "#424854", 95.0, 195.0, 0.018),
        15: ("Forest", "#272C35", "#424854", 95.0, 195.0, 0.018),
        # Basalt Canyon / Ganesha / Olympus / Western / Dalí (`Map 16..25`): fog `#252A34..#2B303A`, ambient `#434752`
        16: ("BasaltCanyon", "#2A2E37", "#434752", 95.0, 195.0, 0.018),
        17: ("BasaltCanyon", "#292D36", "#434752", 95.0, 195.0, 0.018),
        18: ("BasaltCanyon", "#292D36", "#434752", 95.0, 195.0, 0.018),
        19: ("BasaltCanyon", "#282C35", "#434752", 95.0, 195.0, 0.018),
        20: ("BasaltCanyon", "#2B303A", "#434752", 95.0, 195.0, 0.018),
        21: ("BasaltCanyon", "#282C35", "#434752", 95.0, 195.0, 0.018),
        22: ("BasaltCanyon", "#272B34", "#434752", 95.0, 195.0, 0.018),
        23: ("BasaltCanyon", "#282C34", "#434752", 95.0, 195.0, 0.018),
        24: ("BasaltCanyon", "#272B33", "#434752", 95.0, 195.0, 0.018),
        25: ("BasaltCanyon", "#252A34", "#434752", 95.0, 195.0, 0.018),
        # Exotic Biomes (`Map 26..35`)
        26: ("MilkRivers", "#26282E", "#48464D", 95.0, 195.0, 0.018),
        27: ("Dreams", "#1F2229", "#424048", 95.0, 195.0, 0.018),
        28: ("AbyssalUnderwater", "#0F141B", "#344252", 95.0, 195.0, 0.018),
        29: ("AbyssalUnderwater", "#0F141B", "#344252", 95.0, 195.0, 0.018),
        30: ("VolcanicPyramids", "#2B2E34", "#4A4644", 95.0, 195.0, 0.018),
        31: ("VolcanicPyramids", "#262930", "#4A4644", 95.0, 195.0, 0.018),
        32: ("PyramidLabyrinth22", "#181A1F", "#4A4D56", 135.0, 280.0, 0.012),
        33: ("HallOfGloom", "#0D0E11", "#3C404C", 95.0, 195.0, 0.018),
        34: ("BlueKingdomMoonSteel", "#121A24", "#364759", 95.0, 195.0, 0.018),
        35: ("FinalBattleFoundry", "#121012", "#463A3C", 95.0, 195.0, 0.018),
    }

    specs: list[BattleSceneAtmosphereSpec] = []
    for scene_idx in range(9, 44):
        level_stream = f"level{scene_idx - 1}"
        # Reverse-order pair in BuildSettings: Scene[13]=level12=map6.unity, Scene[14]=level13=map5.unity!
        if scene_idx == 13:
            map_num = 6
        elif scene_idx == 14:
            map_num = 5
        else:
            map_num = scene_idx - 8
        biome, fog_hex, amb_hex, min_s, min_e, dens = per_map_params[map_num]
        specs.append(
            BattleSceneAtmosphereSpec(
                map_number=map_num,
                scene_index=scene_idx,
                level_stream=level_stream,
                unity_scene_path=f"Assets/Scenes/maps/map{map_num}.unity",
                biome_group=biome,
                fog_hex=fog_hex,
                ambient_hex=amb_hex,
                min_fog_start=min_s,
                min_fog_end=min_e,
                fog_density=dens,
            )
        )
    return tuple(specs)


BATTLE_SCENE_SPECS: Final[tuple[BattleSceneAtmosphereSpec, ...]] = _build_canonical_35_battle_scene_specs()


# =============================================================================
# 1. Color, Luminance, HSV & Archive Helpers
# =============================================================================

def _resolve_data_dir(base: Path) -> Path:
    base = Path(base)
    cand = base / "assets" / "bin" / "Data"
    return cand if cand.is_dir() else base


def _read_vanilla_bytes(vanilla: Any, source: str, fname: str) -> bytes:
    if vanilla is None:
        vanilla = VanillaArchiveReader()
    if hasattr(vanilla, "read_asset_bytes"):
        return vanilla.read_asset_bytes(source, fname)
    if source.upper() == "OBB" and hasattr(vanilla, "get_obb_file"):
        return vanilla.get_obb_file(fname)
    if source.upper() == "APK" and hasattr(vanilla, "get_apk_file"):
        return vanilla.get_apk_file(fname)
    raise TypeError(f"Unsupported VanillaArchiveReader object: {type(vanilla)!r}")


def hex_to_rgba_f(hex_code: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    h = hex_code.lstrip("#")
    if len(h) != 6:
        raise ValueError(f"Expected 6-digit HEX, got {hex_code!r}")
    return (
        int(h[0:2], 16) / 255.0,
        int(h[2:4], 16) / 255.0,
        int(h[4:6], 16) / 255.0,
        float(alpha),
    )


def hex_to_rgb_u8(hex_code: str) -> tuple[int, int, int]:
    h = hex_code.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _srgb_to_linear_scalar(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rgba_f_luminance(r: float, g: float, b: float) -> float:
    return (
        0.2126 * _srgb_to_linear_scalar(r)
        + 0.7152 * _srgb_to_linear_scalar(g)
        + 0.0722 * _srgb_to_linear_scalar(b)
    )


def wcag_contrast_rgb_f(rgb_a: tuple[float, float, float], rgb_b: tuple[float, float, float]) -> float:
    l1, l2 = sorted([rgba_f_luminance(*rgb_a), rgba_f_luminance(*rgb_b)], reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def is_scene_atmosphere_color_forbidden(r: float, g: float, b: float) -> tuple[bool, str]:
    """Check KİLİT-1 forbidden HSV on scene `fogColor` / `ambientLight`:
      - Zero purple/magenta (`260..345°` with `sat > 0.16` and `val > 0.15`)
      - Zero cyan/turquoise (`165..198°` with `sat > 0.25` and `val > 0.16`)
      - Zero neon/saturated green (`68..165°` with `sat > 0.22` and `val > 0.16`)
      - Zero pastel pink / saturated yellow-orange (`sat > 0.35` and `val > 0.35`)
    """
    mx = max(r, g, b)
    mn = min(r, g, b)
    diff = mx - mn
    if mx <= 1e-5 or diff <= 1e-5:
        return False, ""
    sat = diff / mx
    if mx == r:
        hue = (60.0 * ((g - b) / diff)) % 360.0
    elif mx == g:
        hue = 60.0 * (((b - r) / diff) + 2.0)
    else:
        hue = 60.0 * (((r - g) / diff) + 4.0)

    if 255.0 <= hue <= 345.0 and sat > 0.16 and mx > 0.15:
        return True, f"purple_pink_hue({hue:.1f},sat={sat:.3f},val={mx:.3f})"
    if 165.0 <= hue <= 198.0 and sat > 0.25 and mx > 0.16:
        return True, f"cyan_turquoise_hue({hue:.1f},sat={sat:.3f},val={mx:.3f})"
    if 68.0 <= hue < 165.0 and sat > 0.22 and mx > 0.16:
        return True, f"green_neon_hue({hue:.1f},sat={sat:.3f},val={mx:.3f})"
    if sat > 0.35 and mx > 0.36:
        return True, f"oversaturated_atmosphere({hue:.1f},sat={sat:.3f},val={mx:.3f})"
    return False, ""


def _build_unity4_firstpass_nodes(apk_path: Path = DEFAULT_APK):
    """Build both `uzma._load_uiatlas_and_tk2d_typetree_gen` (`get_nodes_up`) for schema inspection
    and `AssetRipper` Unity 4 normalized `UIFilledSprite` TypeTreeNode so `m_Script` (`SInt32` 4B PPtr)
    roundtrips 100% bit-identically on both `UIFilledSprite` (`PID=253`) and `UISlicedSprite` (`PID=452`).
    """
    tt_gen_up = uzma._load_uiatlas_and_tk2d_typetree_gen(apk_path)
    up_filled_nodes = tt_gen_up.get_nodes_up("Assembly-CSharp-firstpass", "UIFilledSprite")

    gen_ar = TypeTreeGenerator(UNITY_VERSION, generator="AssetRipper")
    with zipfile.ZipFile(apk_path, "r") as za:
        names = sorted(za.namelist())
        names_set = set(names)
        for nm in names:
            if nm.startswith("assets/bin/Data/Managed/") and nm.endswith(".dll") and not nm.endswith("FwwEnhanced.dll"):
                bak = nm + ".bak"
                gen_ar.load_dll(za.read(bak if bak in names_set else nm))
    u4_filled_nodes = pcs._normalize_assetripper_nodes_for_unity4(
        gen_ar.get_nodes("Assembly-CSharp-firstpass", "UIFilledSprite")
    )
    return up_filled_nodes, u4_filled_nodes


def _write_rgba32_tex2d_typetree(
    tex_obj: Any,
    rgba_topdown: np.ndarray,
    expected_name: str | None = None,
    wrap_mode: int = 1,
    filter_mode: int = 1,
) -> None:
    arr = np.asarray(rgba_topdown, dtype=np.uint8)
    if arr.ndim != 3 or arr.shape[2] != 4:
        raise ValueError(f"Expected (H, W, 4) uint8 RGBA array, got {arr.shape}")
    h, w = arr.shape[:2]
    raw_bu = np.ascontiguousarray(arr[::-1, :, :]).tobytes()

    tt = tex_obj.read_typetree()
    if expected_name is not None:
        tt["m_Name"] = expected_name
    tt["m_Width"] = int(w)
    tt["m_Height"] = int(h)
    tt["m_TextureFormat"] = int(TextureFormat.RGBA32)
    tt["m_MipMap"] = False
    tt["m_IsReadable"] = False
    tt["m_ImageCount"] = 1
    tt["m_CompleteImageSize"] = len(raw_bu)
    if "m_TextureSettings" in tt and isinstance(tt["m_TextureSettings"], dict):
        tt["m_TextureSettings"]["m_FilterMode"] = int(filter_mode)
        tt["m_TextureSettings"]["m_WrapMode"] = int(wrap_mode)
    tt["image data"] = raw_bu
    tex_obj.save_typetree(tt)


# =============================================================================
# 2. Procedural Texture Generators (`MenuFog` `sa4:15`, `Lightbeam`, `Arrow2`, `sa0:2`)
# =============================================================================

def synthesize_menufog_smoke_rgba32(size: int = 32) -> np.ndarray:
    """Generate `sharedassets4.assets:15` (`smoke` `32x32 RGBA32`, `m_MipMap=False`, `m_IsReadable=False`):
    Balanced eclipse silver-ash cloud puff transitioning from `#464E5C` `(70, 78, 92)` outer mist to
    `#A6B0BE` `(166, 176, 190)` cloud core with `~217` peak alpha (`mean(rgb * a / 255) ~ 30.5`,
    `2px` zero border, and `0.000%` purple/cyan HSV).
    """
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    center = (size - 1) * 0.5
    nx = (xx - center) / (size * 0.5)
    ny = (yy - center) / (size * 0.5)
    rr = np.sqrt(nx * nx + ny * ny)
    ang = np.arctan2(ny, nx)

    rng = f1.seeded_rng("faz5_menufog_silver_ash_smoke_32")
    wisp_noise = gaussian_filter(rng.random((size, size), dtype=np.float32), sigma=2.2)
    wisp_noise = (wisp_noise - float(wisp_noise.min())) / max(1e-5, float(wisp_noise.max() - wisp_noise.min()))

    lobe = 0.06 * np.cos(ang * 3.0 + 0.5) + 0.04 * np.sin(ang * 5.0 - 0.9)
    r_eff = np.clip(rr + lobe * np.clip(rr / 0.65, 0.0, 1.0) + 0.07 * (wisp_noise - 0.5), 0.0, 1.5)

    # Smooth cosine-Gaussian puff fading cleanly to 0 before the 2px outer border (`mean additive energy ~30.5`)
    puff = np.exp(-0.5 * (r_eff / 0.48) ** 2) * np.clip((0.88 - r_eff) / 0.22, 0.0, 1.0)
    core_mix = np.clip(puff * (0.85 + 0.15 * wisp_noise), 0.0, 1.0)

    # Outer mist `#464E5C` (70, 78, 92) -> inner cloud `#A6B0BE` (166, 176, 190)
    r_ch = 70.0 + (166.0 - 70.0) * core_mix
    g_ch = 78.0 + (176.0 - 78.0) * core_mix
    b_ch = 92.0 + (190.0 - 92.0) * core_mix
    a_ch = np.clip(np.round(puff * 218.0), 0.0, 224.0).astype(np.uint8)

    # Zero 2px border so quad edges never clip visibly
    a_ch[:2, :] = 0
    a_ch[-2:, :] = 0
    a_ch[:, :2] = 0
    a_ch[:, -2:] = 0

    rgba = np.stack([
        np.where(a_ch > 0, np.clip(np.round(r_ch), 0, 255).astype(np.uint8), 0),
        np.where(a_ch > 0, np.clip(np.round(g_ch), 0, 255).astype(np.uint8), 0),
        np.where(a_ch > 0, np.clip(np.round(b_ch), 0, 255).astype(np.uint8), 0),
        a_ch,
    ], axis=-1)
    return rgba


def synthesize_lightbeam_rgba32(width: int = 64, height: int = 64) -> np.ndarray:
    """Generate `6e188b42285c4254cbf091ff72b5bb61:1` (`Lightbeam` `64x64 RGBA32`, `m_MipMap=False`,
    `m_IsReadable=False`):
    Horizontal (`U`-axis, `m_StretchParticles=3`) left-to-right attenuating beam centered on `cy = 31.5`
    (`row 0..3` & `row 60..63` `alpha = 0`, `Var(x) >> Var(y)`, soft `1-2 px` entry at `x=0..1`,
    peak at `x=2..10`, smooth decay `x=10..61`, `x=62..63` `alpha = 0`). Clean neutral/warm-white RGB
    (`R in [248..255]`, `G in [246..253]`, `B in [240..250]`, `R >= G >= B`, `0%` grey darkening,
    `peak alpha ~242`) preserves full P1 white-gold and P2 crimson `LinkerVillageCatchColors` tinting.
    """
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    cy = (height - 1) * 0.5
    dy = yy - cy

    rng = f1.seeded_rng("faz5_eclipse_lightbeam_horiz_64")
    fine_noise = gaussian_filter(rng.random((height, width), dtype=np.float32), sigma=(1.3, 3.4))
    fine_noise = (fine_noise - float(fine_noise.min())) / max(1e-5, float(fine_noise.max() - fine_noise.min()))

    # Vertical cross-section (`y = 0..63`): narrow horizontal shaft around `cy = 31.5`, zero at rows 0..3 & 60..63
    sigma_core = 2.9 * (height / 64.0)
    sigma_halo = 6.0 * (height / 64.0)
    vert_core = np.exp(-0.5 * (dy / sigma_core) ** 2)
    vert_halo = np.exp(-0.5 * (dy / sigma_halo) ** 2)
    max_half_h = (height * 0.5) - 4.5
    vert_edge = np.clip((max_half_h - np.abs(dy)) / 5.5, 0.0, 1.0)
    vert = np.clip(0.55 * vert_halo + 0.45 * vert_core, 0.0, 1.0) * vert_edge

    # Horizontal profile (`x = 0..63`): soft 1-2 px entry (`x=0` ~35%, `x=1` ~75%), `x=2..10` 100% peak,
    # smooth exponential + power decay across `x=10..61`, and `x=62..63` strictly `alpha = 0`
    sx = xx * (63.0 / max(1.0, float(width - 1)))
    left_ramp = np.where(sx < 0.5, 0.35, np.where(sx < 1.5, 0.75, 1.0))
    t_decay = np.clip((sx - 10.0) / 52.0, 0.0, 1.0)
    tip_taper = np.clip((62.0 - sx) / 7.0, 0.0, 1.0)
    right_decay = (
        0.72 * np.exp(-1.90 * t_decay) * (1.0 - t_decay)
        + 0.28 * ((1.0 - t_decay) ** 0.65)
    ) * (0.35 + 0.65 * tip_taper)
    horiz = np.where(sx <= 10.0, left_ramp, np.where(sx < 61.5, right_decay, 0.0))

    flute = 0.97 + 0.03 * np.cos((dy / max(1.0, sigma_halo)) * math.pi * 0.75)
    env = np.clip(horiz * vert * flute * (0.97 + 0.03 * fine_noise), 0.0, 1.0)

    # Peak alpha in `[236..248]` (`~242`) with strict zero border on rows `0..3`, `60..63`, and cols `62..63`
    a_ch = np.clip(np.round(env * 245.0), 0.0, 246.0).astype(np.uint8)
    a_ch[:4, :] = 0
    a_ch[-4:, :] = 0
    a_ch[:, -2:] = 0

    # Clean neutral/warm-white RGB (`R in [248..255]`, `G in [246..253]`, `B in [240..250]`, `R >= G >= B`)
    spine_mix = np.clip(0.65 * vert_core + 0.35 * np.clip(1.0 - t_decay, 0.0, 1.0), 0.0, 1.0)
    r_ch = np.clip(np.round(248.0 + 7.0 * spine_mix), 248.0, 255.0).astype(np.uint8)
    g_ch = np.clip(np.round(246.0 + 7.0 * spine_mix), 246.0, 253.0).astype(np.uint8)
    b_ch = np.clip(np.round(241.0 + 7.0 * spine_mix), 240.0, 250.0).astype(np.uint8)
    g_ch = np.minimum(g_ch, r_ch)
    b_ch = np.minimum(b_ch, g_ch)

    rgba = np.stack([
        np.where(a_ch > 0, r_ch, 0),
        np.where(a_ch > 0, g_ch, 0),
        np.where(a_ch > 0, b_ch, 0),
        a_ch,
    ], axis=-1)
    return rgba


def synthesize_arrow2_pma_patch(vanilla_arrow2_rgba: np.ndarray) -> np.ndarray:
    """Synthesize the `Arrow2` (`488x201` True PMA `RGBA32`) sprite patch inside `sa7:48` (`ingame`):
      - Preserves the exact vanilla `Arrow2` silhouette (`a_van`) for `0 px` UV/hitbox drift.
      - Carves a crisp `2px` dark obsidian outer contour (`#090A0D` PMA) around the arrow silhouette.
      - Renders a high-contrast incandescent ivory-gold inner body (`#FFFCE8 -> #FFD470` PMA) so:
          * Multiplied by passive `SwitcherSpriteValue` (`#5A6270`, `a=0.58`) -> matte cold ash-steel arrow.
          * Multiplied by active `SwitcherSpriteValueChecked` (`#FFF9E0`, `a=0.96`) -> `>= 10:1` WCAG contrast
            white-gold arrow against both `Map 32` basalt labyrinth (`#222428` / `#181A1F`) and `#090A0D` rim.
    """
    src = np.asarray(vanilla_arrow2_rgba, dtype=np.uint8)
    if src.shape != (488, 201, 4):
        raise ValueError(f"Expected Arrow2 patch shape (488, 201, 4), got {src.shape}")

    a_van = src[..., 3]
    a_norm = a_van.astype(np.float32) / 255.0
    solid = a_van >= 220

    dist_in = distance_transform_edt(solid).astype(np.float32)
    dist_out = distance_transform_edt(~(a_van >= 64)).astype(np.float32)

    # Subtle tactile relief from vanilla grayscale luminance (~0.96..1.00)
    van_lum = (0.299 * src[..., 0] + 0.587 * src[..., 1] + 0.114 * src[..., 2]) / 255.0
    relief = np.clip(0.95 + 0.05 * ((van_lum - 0.55) / 0.35), 0.94, 1.00)

    # Outer 2px contour (`dist_in <= 2.15`) -> `#090A0D` (9, 10, 13)
    # Inner body (`dist_in >= 3.35`) -> bevel `#FFD470` (255, 212, 112) to spine `#FFFCE8` (255, 252, 232)
    body_blend = np.clip((dist_in - 2.15) / 1.20, 0.0, 1.0)
    core_blend = np.clip((dist_in - 3.35) / 9.50, 0.0, 1.0)

    inner_r = 255.0 * relief
    inner_g = (212.0 + (252.0 - 212.0) * core_blend) * relief
    inner_b = (112.0 + (232.0 - 112.0) * core_blend) * relief

    st_r = 9.0 * (1.0 - body_blend) + inner_r * body_blend
    st_g = 10.0 * (1.0 - body_blend) + inner_g * body_blend
    st_b = 13.0 * (1.0 - body_blend) + inner_b * body_blend

    # Premultiply straight RGB by `a_norm` (`RGB <= A` strictly where `A > 0`)
    pma_r = np.clip(np.round(st_r * a_norm), 0.0, a_van.astype(np.float32)).astype(np.uint8)
    pma_g = np.clip(np.round(st_g * a_norm), 0.0, a_van.astype(np.float32)).astype(np.uint8)
    pma_b = np.clip(np.round(st_b * a_norm), 0.0, a_van.astype(np.float32)).astype(np.uint8)

    # Subtle 1..2px True PMA zero-alpha corona (`A=0, RGB>0`) well inside the 16px transparent margin
    zero_halo = (a_van == 0) & (dist_out <= 2.2)
    halo_falloff = np.clip((2.4 - dist_out) / 2.4, 0.0, 1.0)
    halo_r = np.clip(np.round(14.0 * halo_falloff), 0, 16).astype(np.uint8)
    halo_g = np.clip(np.round(12.0 * halo_falloff), 0, 14).astype(np.uint8)
    halo_b = np.clip(np.round(6.0 * halo_falloff), 0, 8).astype(np.uint8)

    pma_r = np.where(zero_halo, halo_r, np.where(a_van > 0, pma_r, 0))
    pma_g = np.where(zero_halo, halo_g, np.where(a_van > 0, pma_g, 0))
    pma_b = np.where(zero_halo, halo_b, np.where(a_van > 0, pma_b, 0))

    # Enforce strict 0 RGBA on 4px outer boundary of Arrow2 rect so neighbor sprites never see bleed
    out = np.stack([pma_r, pma_g, pma_b, a_van], axis=-1)
    out[:4, :, :] = 0
    out[-4:, :, :] = 0
    out[:, :4, :] = 0
    out[:, -4:, :] = 0
    return out


def _smoothstep_f32(edge0: float, edge1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - edge0) / max(1e-6, edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def decode_vanilla_sa0_500x500_topdown_rgb(vanilla: Any = None) -> np.ndarray:
    """Decode vanilla `APK:sharedassets0.assets:2` (`500x500` `512x512` `ATC_RGB4`) via
    `texture2ddecoder.decode_atc_rgb4` into a contiguous top-down `(512, 512, 3)` `uint8` RGB array.
    """
    van_sa0_bytes = _read_vanilla_bytes(vanilla, "APK", SA0_CONTAINER)
    sf_van = list(UnityPy.load(van_sa0_bytes).files.values())[0]
    tt = sf_van.objects[SA0_ICON_TEX_PID].read_typetree()
    w = int(tt["m_Width"])
    h = int(tt["m_Height"])
    fmt = int(tt["m_TextureFormat"])
    assert (w, h) == (SA0_ICON_SIZE, SA0_ICON_SIZE) and fmt == ecs.TEXFMT_ATC_RGB4, (
        f"Unexpected vanilla sa0:2 metadata: {w}x{h} fmt={fmt}"
    )
    raw = bytes(tt["image data"])
    need = (w // 4) * (h // 4) * 8
    dec_bgra = np.frombuffer(texture2ddecoder.decode_atc_rgb4(raw[:need], w, h), dtype=np.uint8).reshape(h, w, 4)
    return np.ascontiguousarray(dec_bgra[::-1, :, [2, 1, 0]])


def synthesize_sa0_500x500_eclipse_rgb(vanilla_rgb_u8: np.ndarray) -> np.ndarray:
    """Transform `APK:sharedassets0.assets:2` (`500x500`, `512x512`) split tree-golem emblem:
      - Wood body & concentric mechanical rings -> rich *Shou Sugi Ban* charred carbon wood (`#0D0E11 -> #242120`),
      - Left half (`x < 256`) eye/fissure/rim glow -> **Player 1 White-Gold (`#FFFCE8 -> #FFD470`)**,
      - Right half (`x >= 256`) blue/cyan eye/fissure/rim glow -> **Player 2 Crimson Magma (`#FF1A24 -> #9E0B14`)**,
      - Strict `B <= G` warm-channel clamping so `ETC_RGB4` (`etcpak.compress_to_etc1` RGBA) round-trips
        with `0.000%` purple/magenta, `0.000%` cyan/neon-green, and `0` `B > G` pixels.
    """
    src = np.asarray(vanilla_rgb_u8, dtype=np.uint8)
    if src.shape != (SA0_ICON_SIZE, SA0_ICON_SIZE, 3):
        raise ValueError(f"Expected (512, 512, 3) RGB uint8 array for sa0:2, got {src.shape}")

    h, w = src.shape[:2]
    rf = src[..., 0].astype(np.float32) / 255.0
    gf = src[..., 1].astype(np.float32) / 255.0
    bf = src[..., 2].astype(np.float32) / 255.0
    lum = 0.299 * rf + 0.587 * gf + 0.114 * bf
    mx = np.maximum(np.maximum(rf, gf), bf)
    mn = np.minimum(np.minimum(rf, gf), bf)
    chroma = mx - mn
    sat = np.where(mx > 1e-5, chroma / np.maximum(mx, 1e-5), 0.0)

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rr = np.sqrt((xx - 255.5) ** 2 + (yy - 255.5) ** 2)
    left_mask = xx < 256.0
    right_mask = ~left_mask

    # 1. Shou Sugi Ban charred carbon wood (`#0D0E11 -> #242120`, warm-safe) + seamless radial outer vignette
    outer_ring_w = _smoothstep_f32(132.0, 148.0, rr)
    lum_inner_norm = _smoothstep_f32(0.04, 0.84, lum)
    lum_outer_norm = _smoothstep_f32(0.016, 0.25, lum)
    wood_base_t = (1.0 - outer_ring_w) * lum_inner_norm + outer_ring_w * lum_outer_norm

    hi_freq = lum - gaussian_filter(lum, sigma=2.2)
    wood_t = np.clip(wood_base_t + hi_freq * 1.40, 0.0, 1.0)

    radial_fade = 1.0 - _smoothstep_f32(220.0, 248.0, rr)
    bg_fade = _smoothstep_f32(0.006, 0.036, lum) * radial_fade

    wood_r = bg_fade * (13.0 + (36.0 - 13.0) * wood_t + 4.0 * (wood_t ** 2.6))
    wood_g = bg_fade * (14.0 + (33.0 - 14.0) * wood_t + 4.0 * (wood_t ** 2.6))
    wood_b = bg_fade * (11.0 + (29.0 - 11.0) * wood_t + 3.0 * (wood_t ** 2.6))

    # 2. Left Half (`x < 256`): Player 1 White-Gold (`#FFFCE8 -> #FFD470`)
    left_flame_plasma = np.where(
        left_mask,
        _smoothstep_f32(0.40, 0.70, rf - bf) * _smoothstep_f32(0.60, 0.84, sat) * _smoothstep_f32(0.28, 0.60, lum),
        0.0,
    )
    left_rim_glow = np.where(
        left_mask,
        _smoothstep_f32(124.0, 136.0, rr) * _smoothstep_f32(0.10, 0.36, rf - gf) * _smoothstep_f32(0.08, 0.30, rf),
        0.0,
    )
    left_socket_env = np.clip(gaussian_filter(left_flame_plasma, sigma=13.5) * 6.5, 0.0, 1.0)
    left_eye_core = np.where(
        left_mask,
        left_socket_env * _smoothstep_f32(0.62, 0.82, lum) * _smoothstep_f32(0.84, 0.96, rf),
        0.0,
    )
    left_bounce = np.where(
        left_mask,
        0.52 * _smoothstep_f32(0.26, 0.54, rf - bf) * _smoothstep_f32(0.44, 0.72, sat) * _smoothstep_f32(0.16, 0.52, lum),
        0.0,
    )
    left_glow = np.clip(
        np.maximum(np.maximum(left_flame_plasma, left_rim_glow), np.maximum(left_eye_core, left_bounce)),
        0.0,
        1.0,
    )

    p1_energy = np.clip(np.maximum(lum, rf * 0.78), 0.0, 1.0)
    p1_dark_t = _smoothstep_f32(0.08, 0.36, p1_energy)
    p1_mid_t = _smoothstep_f32(0.32, 0.72, p1_energy)
    p1_core_t = _smoothstep_f32(0.72, 0.92, lum) * left_socket_env

    p1_r = 110.0 + (217.0 - 110.0) * p1_dark_t + (255.0 - 217.0) * p1_mid_t
    p1_g = 68.0 + (146.0 - 68.0) * p1_dark_t + (212.0 - 146.0) * p1_mid_t + (252.0 - 212.0) * p1_core_t
    p1_b = 18.0 + (38.0 - 18.0) * p1_dark_t + (112.0 - 38.0) * p1_mid_t + (228.0 - 112.0) * p1_core_t

    # 3. Right Half (`x >= 256`): Player 2 Crimson Magma (`#FF1A24 -> #9E0B14`, `B <= G` clamped `%0` purple!)
    blue_excess = np.maximum(bf - rf, (bf - gf) * 1.15)
    right_flame_plasma = np.where(
        right_mask,
        _smoothstep_f32(0.12, 0.44, blue_excess) * _smoothstep_f32(0.14, 0.38, bf),
        0.0,
    )
    right_socket_env = np.clip(gaussian_filter(right_flame_plasma, sigma=11.5) * 5.5, 0.0, 1.0)
    right_eye_core = np.where(
        right_mask,
        right_socket_env * _smoothstep_f32(0.55, 0.78, lum) * _smoothstep_f32(0.78, 0.94, bf),
        0.0,
    )
    right_bounce = np.where(
        right_mask,
        0.46
        * _smoothstep_f32(0.03, 0.18, blue_excess)
        * _smoothstep_f32(0.12, 0.40, bf)
        * _smoothstep_f32(0.10, 0.42, np.maximum(lum, bf)),
        0.0,
    )
    right_glow = np.clip(np.maximum(right_flame_plasma, np.maximum(right_eye_core, right_bounce)), 0.0, 1.0)

    p2_energy = np.clip(np.maximum(lum, bf * 0.90), 0.0, 1.0)
    p2_dark_t = _smoothstep_f32(0.08, 0.34, p2_energy)
    p2_mid_t = _smoothstep_f32(0.30, 0.68, p2_energy)
    p2_core_t = _smoothstep_f32(0.74, 0.94, lum) * right_socket_env

    p2_r = 96.0 + (158.0 - 96.0) * p2_dark_t + (255.0 - 158.0) * p2_mid_t
    p2_g = 9.0 + (14.0 - 9.0) * p2_dark_t + (26.0 - 14.0) * p2_mid_t + (64.0 - 26.0) * p2_core_t
    p2_b = 6.0 + (10.0 - 6.0) * p2_dark_t + (20.0 - 10.0) * p2_mid_t + (38.0 - 20.0) * p2_core_t

    out_r = wood_r * (1.0 - left_glow) + p1_r * left_glow
    out_g = wood_g * (1.0 - left_glow) + p1_g * left_glow
    out_b = wood_b * (1.0 - left_glow) + p1_b * left_glow

    out_r = out_r * (1.0 - right_glow) + p2_r * right_glow
    out_g = out_g * (1.0 - right_glow) + p2_g * right_glow
    out_b = out_b * (1.0 - right_glow) + p2_b * right_glow

    rgb_pre = np.stack([
        np.clip(np.round(out_r), 0, 255).astype(np.uint8),
        np.clip(np.round(out_g), 0, 255).astype(np.uint8),
        np.clip(np.round(out_b), 0, 255).astype(np.uint8),
    ], axis=-1)

    rgb_clamped = ecs.clamp_charcoal_warm_rgb(rgb_pre)
    rgb_clamped[..., 2] = np.minimum(
        rgb_clamped[..., 2],
        np.maximum(0, rgb_clamped[..., 1].astype(np.int32) - 3),
    ).astype(np.uint8)
    return rgb_clamped


def _measure_green_and_blue_hsv_ratios(rgb_u8: np.ndarray) -> dict[str, float]:
    """Measure residual green/neon-lime (`65..175°`) and cool-blue (`195..260°`) HSV ratios on `uint8` RGB."""
    rgb = np.asarray(rgb_u8, dtype=np.uint8)[..., :3].astype(np.float32) / 255.0
    maxc = rgb.max(axis=-1)
    minc = rgb.min(axis=-1)
    diff = maxc - minc
    sat = np.where(maxc > 1e-5, diff / np.maximum(maxc, 1e-5), 0.0)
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

    vis = maxc > 0.15
    n_vis = max(1, int(vis.sum()))
    green_ratio = float((vis & (hue_deg >= 65.0) & (hue_deg < 175.0) & (sat > 0.20)).sum()) / n_vis
    blue_ratio = float((vis & (hue_deg > 195.0) & (hue_deg < 260.0) & (sat > 0.20)).sum()) / n_vis
    return {
        "green_neon_ratio": round(green_ratio, 6),
        "electric_blue_ratio": round(blue_ratio, 6),
    }


# =============================================================================
# 3. `level6` (`menu.unity`) & `level3` (`main.unity`) ParticleSystem Helpers
# =============================================================================

def _pack_u32_preserving_alpha(orig_u32: int, r: int, g: int, b: int) -> int:
    """Pack Unity `ColorRGBA` `uint32` (`0xAABBGGRR` = `r | (g << 8) | (b << 16) | (a << 24)`),
    preserving the exact original alpha byte `a = (orig_u32 >> 24) & 0xFF`.
    """
    a = (int(orig_u32) >> 24) & 0xFF
    return (a << 24) | ((int(b) & 0xFF) << 16) | ((int(g) & 0xFF) << 8) | (int(r) & 0xFF)


def _unpack_u32_rgba(u32: int) -> tuple[int, int, int, int]:
    v = int(u32) & 0xFFFFFFFF
    return (v & 0xFF, (v >> 8) & 0xFF, (v >> 16) & 0xFF, (v >> 24) & 0xFF)


def _lerp_rgb_u8(c0: tuple[int, int, int], c1: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    tc = max(0.0, min(1.0, float(t)))
    return (
        int(round(c0[0] + (c1[0] - c0[0]) * tc)),
        int(round(c0[1] + (c1[1] - c0[1]) * tc)),
        int(round(c0[2] + (c1[2] - c0[2]) * tc)),
    )


def _apply_ps_two_stop_ramp(
    ps_tt: dict[str, Any],
    van_ps_tt: dict[str, Any],
    *,
    start_max_rgb: tuple[int, int, int],
    start_min_rgb: tuple[int, int, int],
    grad_c0_rgb: tuple[int, int, int],
    grad_c1_rgb: tuple[int, int, int],
) -> None:
    """Apply a clean 2-stop color ramp `(grad_c0_rgb -> grad_c1_rgb)` across `InitialModule.startColor`
    and `ColorModule.gradient` while strictly preserving vanilla alpha bytes (`a` & `key0..7` upper bytes),
    `atime0..7`, `ctime0..7`, `m_NumAlphaKeys`, and `m_NumColorKeys`.
    """
    sc = ps_tt["InitialModule"]["startColor"]
    van_sc = van_ps_tt["InitialModule"]["startColor"]
    sc["maxColor"]["rgba"] = _pack_u32_preserving_alpha(van_sc["maxColor"]["rgba"], *start_max_rgb)
    sc["minColor"]["rgba"] = _pack_u32_preserving_alpha(van_sc["minColor"]["rgba"], *start_min_rgb)

    for gkey in ("maxGradient", "minGradient"):
        grad = sc[gkey]
        van_grad = van_sc[gkey]
        num_c = int(van_grad.get("m_NumColorKeys", 0))
        grad["m_NumColorKeys"] = num_c
        grad["m_NumAlphaKeys"] = int(van_grad.get("m_NumAlphaKeys", 0))
        for idx in range(8):
            grad[f"ctime{idx}"] = int(van_grad[f"ctime{idx}"])
            grad[f"atime{idx}"] = int(van_grad[f"atime{idx}"])
            orig_k = int(van_grad[f"key{idx}"]["rgba"])
            if idx < num_c:
                t_norm = float(van_grad[f"ctime{idx}"]) / 65535.0 if num_c > 1 else 0.0
                rgb_k = _lerp_rgb_u8(grad_c0_rgb, grad_c1_rgb, t_norm)
                grad[f"key{idx}"]["rgba"] = _pack_u32_preserving_alpha(orig_k, *rgb_k)
            else:
                grad[f"key{idx}"]["rgba"] = orig_k

    cm = ps_tt.get("ColorModule", {})
    van_cm = van_ps_tt.get("ColorModule", {})
    if cm.get("enabled"):
        cgrad = cm["gradient"]
        van_cgrad = van_cm["gradient"]
        cgrad["maxColor"]["rgba"] = _pack_u32_preserving_alpha(van_cgrad["maxColor"]["rgba"], *grad_c0_rgb)
        cgrad["minColor"]["rgba"] = _pack_u32_preserving_alpha(van_cgrad["minColor"]["rgba"], *grad_c1_rgb)
        for gkey in ("maxGradient", "minGradient"):
            grad = cgrad[gkey]
            van_grad = van_cgrad[gkey]
            num_c = int(van_grad.get("m_NumColorKeys", 0))
            grad["m_NumColorKeys"] = num_c
            grad["m_NumAlphaKeys"] = int(van_grad.get("m_NumAlphaKeys", 0))
            for idx in range(8):
                grad[f"ctime{idx}"] = int(van_grad[f"ctime{idx}"])
                grad[f"atime{idx}"] = int(van_grad[f"atime{idx}"])
                orig_k = int(van_grad[f"key{idx}"]["rgba"])
                if idx < num_c:
                    t_norm = float(van_grad[f"ctime{idx}"]) / 65535.0 if num_c > 1 else 0.0
                    rgb_k = _lerp_rgb_u8(grad_c0_rgb, grad_c1_rgb, t_norm)
                    grad[f"key{idx}"]["rgba"] = _pack_u32_preserving_alpha(orig_k, *rgb_k)
                else:
                    grad[f"key{idx}"]["rgba"] = orig_k


def _sanitize_u32_particle_color(rgba_u32: int, prefer_gold: bool = False) -> tuple[int, bool]:
    """Sanitize a packed Unity `Color32` (`0xAABBGGRR`) if and only if its RGB hue falls in
    forbidden cyan/blue/purple/magenta/neon-lime, preserving the exact alpha byte `A`.
    Guaranteed exact mathematical fixed point (`_sanitize_u32_particle_color(out)[1] is False`).
    """
    r = rgba_u32 & 0xFF
    g = (rgba_u32 >> 8) & 0xFF
    b = (rgba_u32 >> 16) & 0xFF
    a = (rgba_u32 >> 24) & 0xFF

    mx = max(r, g, b)
    mn = min(r, g, b)
    diff = mx - mn
    if mx < 28 or diff < 14:
        return rgba_u32, False

    sat = diff / float(mx)
    if sat <= 0.20:
        return rgba_u32, False

    if mx == r:
        hue = (60.0 * ((g - b) / float(diff))) % 360.0
    elif mx == g:
        hue = 60.0 * (((b - r) / float(diff)) + 2.0)
    else:
        hue = 60.0 * (((r - g) / float(diff)) + 4.0)

    # Forbidden neon green / cyan / blue / purple / magenta: `64..335°`
    if not (64.0 <= hue <= 335.0):
        return rgba_u32, False

    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
    if prefer_gold:
        # Solar Gold `#FFD470` scaled by luminance (`hue ~ 42° < 64°` -> strict fixed point)
        scale = max(0.55, min(1.0, lum / 0.80))
        nr = int(round(255.0 * scale))
        ng = int(round(212.0 * scale))
        nb = int(round(112.0 * scale))
    else:
        # Neutral Silver-Ash `#303236 -> #9EA3AA` scaled by luminance (`diff <= 12 < 14`, `sat <= 0.11 <= 0.20`)
        t = max(0.0, min(1.0, lum))
        nr = int(round(48.0 + (158.0 - 48.0) * t))
        ng = int(round(50.0 + (163.0 - 50.0) * t))
        nb = int(round(54.0 + (170.0 - 54.0) * t))

    new_u32 = (a << 24) | (nb << 16) | (ng << 8) | nr
    return new_u32, (new_u32 != rgba_u32)


def _sanitize_level6_particle_systems(sf6: Any) -> int:
    """Sanitize forbidden cyan/purple/neon-lime `ParticleSystem` vertex colors in `level6` (`menu.unity`)
    such as `Pack3/Fog` (`MenuFog`), `FXCamera/Clouds` (cyan `3DCamera` clouds), `Teleport` (purple/cyan),
    and `PanelTop` XP progress glow (neon lime), without touching any `Transform` or `Mesh`.
    """
    go_names: dict[int, str] = {}
    for pid, obj in sf6.objects.items():
        if obj.type.name == "GameObject":
            go_names[pid] = obj.read_typetree().get("m_Name", "")

    patched_ps_count = 0
    for pid, obj in sorted(sf6.objects.items()):
        if obj.type.name != "ParticleSystem":
            continue
        tt = obj.read_typetree()
        gname = go_names.get(int(tt["m_GameObject"]["m_PathID"]), "")
        prefer_gold = gname in ("Back", "End", "Item2", "Item5", "Light")

        changed = False
        sc = tt.get("InitialModule", {}).get("startColor", {})
        for ckey in ("minColor", "maxColor"):
            if ckey in sc and "rgba" in sc[ckey]:
                new_u, did = _sanitize_u32_particle_color(int(sc[ckey]["rgba"]), prefer_gold=prefer_gold)
                if did:
                    sc[ckey]["rgba"] = new_u
                    changed = True
        for gkey in ("maxGradient", "minGradient"):
            grad = sc.get(gkey, {})
            for k in range(int(grad.get("m_NumColorKeys", 0))):
                kn = f"key{k}"
                if kn in grad and "rgba" in grad[kn]:
                    new_u, did = _sanitize_u32_particle_color(int(grad[kn]["rgba"]), prefer_gold=prefer_gold)
                    if did:
                        grad[kn]["rgba"] = new_u
                        changed = True

        cm = tt.get("ColorModule", {})
        if cm.get("enabled"):
            cgrad = cm.get("gradient", {})
            for gkey in ("maxGradient", "minGradient"):
                grad = cgrad.get(gkey, {})
                for k in range(int(grad.get("m_NumColorKeys", 0))):
                    kn = f"key{k}"
                    if kn in grad and "rgba" in grad[kn]:
                        new_u, did = _sanitize_u32_particle_color(int(grad[kn]["rgba"]), prefer_gold=prefer_gold)
                        if did:
                            grad[kn]["rgba"] = new_u
                            changed = True

        if changed:
            obj.save_typetree(tt)
            patched_ps_count += 1
    return patched_ps_count


# =============================================================================
# 3B. `OBB:level3` (`main.unity`) & `APK:sharedassets0.assets:2` (`500x500`) Eclipse Specialist
# =============================================================================

def apply_level3_and_sa0_loading_screen_eclipse(
    obb_dir: Path,
    apk_dir: Path,
    vanilla: Any = None,
) -> dict[str, Any]:
    """Eliminate electric-blue (`#003EFF`) right eye and neon-lime/cyan (`#ADFF00` / `#00B4FF`)
    loading bar palette leaks on `OBB:level3` (`main.unity` / `StaticLoader`) and
    `APK:sharedassets0.assets:2` (`500x500` `512x512` split tree-golem emblem):
      1. `OBB:level3` (`main.unity`):
         - `PS:113` (`GO=46 'FireBlue'` — Right Eye / P2) -> Crimson Magma (`#FF1A24 -> #9E0B14`)
         - `PS:111` (`GO=16 'FireRed'` — Left Eye / P1) -> White-Gold / Amber (`#FFFCE8 -> #FFD470`, preserving original alpha)
         - `PS:112` (`GO=25 'End'` — Bar Tip Spark) -> Eclipse Gold (`#FFD470 -> #D99226`)
         - `PS:114` (`GO=48 'Back'` — Bar Lower Halo) -> White-Gold -> Eclipse Gold (`#FFFCE8 -> #FFD470`)
         - `MB:128` (`LoaderBack`), `MB:156` (`Loader`), `MB:150` (`Foreground`) -> Eclipse Gold `#FFD470`
           via normalized `AssetRipper` `u4_filled_nodes`, asserting `raw_after[:20] == raw_before[:20]`
           across all `68` `MonoBehaviour` objects (`0` `m_Script` drift!).
      2. `APK:sharedassets0.assets:2` (`m_Name = '500x500'`, `512x512`):
         - Decodes vanilla `ATC_RGB4` via `texture2ddecoder.decode_atc_rgb4`, converts wood to Shou Sugi Ban
           charred carbon (`#0D0E11 -> #242120`), left glow (`x < 256`) to P1 White-Gold (`#FFFCE8 -> #FFD470`),
           and right glow (`x >= 256`) to P2 Crimson Magma (`#FF1A24 -> #9E0B14`, `B <= G` clamped),
         - Encodes via `ecs.encode_etc1_topdown` (`RGBA` -> `ETC_RGB4`, `fmt=34`, `m_MipMap=False`,
           `m_ImageCount=1`, `m_IsReadable=False`, `131,072 B`), keeping `sa0:1` (`PreloadData`) and all
           `715` `MonoScript`s (`sa0:3..717`) 100% byte-for-byte untouched!
    """
    obb_data = _resolve_data_dir(obb_dir)
    apk_data = _resolve_data_dir(apk_dir)
    obb_data.mkdir(parents=True, exist_ok=True)
    apk_data.mkdir(parents=True, exist_ok=True)
    if vanilla is None:
        vanilla = VanillaArchiveReader()

    # -------------------------------------------------------------------------
    # Part 1: `OBB:level3` (`main.unity`) ParticleSystem & UIFilledSprite Calibration
    # -------------------------------------------------------------------------
    l3_path = obb_data / LOADING_SCENE_STREAM
    van_l3_bytes = _read_vanilla_bytes(vanilla, "OBB", LOADING_SCENE_STREAM)
    live_l3_bytes = l3_path.read_bytes() if l3_path.is_file() else van_l3_bytes

    sf_l3 = list(UnityPy.load(live_l3_bytes).files.values())[0]
    sf_l3_van = list(UnityPy.load(van_l3_bytes).files.values())[0]

    mb_raw_before: dict[int, bytes] = {
        pid: bytes(obj.get_raw_data())
        for pid, obj in sf_l3.objects.items()
        if obj.type.name == "MonoBehaviour"
    }
    mb_raw_van: dict[int, bytes] = {
        pid: bytes(obj.get_raw_data())
        for pid, obj in sf_l3_van.objects.items()
        if obj.type.name == "MonoBehaviour"
    }
    assert len(mb_raw_before) == LOADING_MB_COUNT and len(mb_raw_van) == LOADING_MB_COUNT, (
        f"level3 expected {LOADING_MB_COUNT} MonoBehaviours, got live={len(mb_raw_before)} van={len(mb_raw_van)}"
    )

    # ParticleSystem palette specs:
    # (ps_pid, expected_go_pid, expected_go_name, start_max_rgb, start_min_rgb, grad_c0_rgb, grad_c1_rgb)
    ps_specs: tuple[
        tuple[int, int, str, tuple[int, int, int], tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]],
        ...,
    ] = (
        # PS:111 (GO=16 'FireRed' — Left Eye / P1): White-Gold -> Solar Gold (#FFFCE8 -> #FFD470, preserving original alpha!)
        (111, 16, "FireRed", (255, 212, 112), (255, 252, 232), (255, 252, 232), (255, 212, 112)),
        # PS:112 (GO=25 'End' — Loading Bar Spark Tip): Eclipse Gold (#FFD470 -> #D99226)
        (112, 25, "End", (255, 212, 112), (217, 146, 38), (255, 212, 112), (217, 146, 38)),
        # PS:113 (GO=46 'FireBlue' — Right Eye / P2): Crimson Magma (#FF1A24 -> #9E0B14)
        (113, 46, "FireBlue", (255, 26, 36), (158, 11, 20), (255, 26, 36), (158, 11, 20)),
        # PS:114 (GO=48 'Back' — Loading Bar Lower Halo): White-Gold -> Eclipse Gold (#FFFCE8 -> #FFD470)
        (114, 48, "Back", (255, 252, 232), (255, 212, 112), (255, 252, 232), (255, 212, 112)),
    )

    l3_go_names = {
        pid: obj.read_typetree().get("m_Name", "")
        for pid, obj in sf_l3.objects.items()
        if obj.type.name == "GameObject"
    }

    patched_ps_report: dict[str, Any] = {}
    for ps_pid, exp_go_pid, exp_go_name, s_max, s_min, g_c0, g_c1 in ps_specs:
        ps_obj = sf_l3.objects[ps_pid]
        assert ps_obj.type.name == "ParticleSystem" and int(ps_obj.class_id) == 198, (
            f"level3 PID={ps_pid} is not ParticleSystem (class_id={ps_obj.class_id})"
        )
        ps_tt = ps_obj.read_typetree()
        van_ps_tt = sf_l3_van.objects[ps_pid].read_typetree()
        go_pid = int(ps_tt["m_GameObject"]["m_PathID"])
        assert go_pid == exp_go_pid and l3_go_names.get(go_pid) == exp_go_name, (
            f"level3 PS:{ps_pid} unexpected GO={go_pid} ({l3_go_names.get(go_pid)!r}), expected {exp_go_pid} ({exp_go_name!r})"
        )
        _apply_ps_two_stop_ramp(
            ps_tt,
            van_ps_tt,
            start_max_rgb=s_max,
            start_min_rgb=s_min,
            grad_c0_rgb=g_c0,
            grad_c1_rgb=g_c1,
        )
        ps_obj.save_typetree(ps_tt)
        patched_ps_report[f"PS:{ps_pid}_{exp_go_name}"] = {
            "start_max_rgba": list(_unpack_u32_rgba(ps_tt["InitialModule"]["startColor"]["maxColor"]["rgba"])),
            "grad_key0_rgba": list(_unpack_u32_rgba(ps_tt["ColorModule"]["gradient"]["maxGradient"]["key0"]["rgba"])),
            "grad_key1_rgba": list(_unpack_u32_rgba(ps_tt["ColorModule"]["gradient"]["maxGradient"]["key1"]["rgba"])),
        }

    # Patch neon-lime `waitingProgress` rings (`MB:128`, `MB:156`) and `xp_color` bar (`MB:150`)
    up_filled_nodes, u4_filled_nodes = _build_unity4_firstpass_nodes(DEFAULT_APK)
    patched_mb_report: dict[str, Any] = {}
    for mb_pid, exp_go_pid, exp_go_name, exp_sprite in LOADING_GOLD_MB_TARGETS:
        mb_obj = sf_l3.objects[mb_pid]
        tt_up = mb_obj.read_typetree(up_filled_nodes)
        assert int(tt_up["m_GameObject"]["m_PathID"]) == exp_go_pid, f"MB:{mb_pid} unexpected GO"
        assert l3_go_names.get(exp_go_pid) == exp_go_name, f"MB:{mb_pid} unexpected GO name"
        assert tt_up.get("mSpriteName") == exp_sprite, f"MB:{mb_pid} unexpected sprite {tt_up.get('mSpriteName')!r}"

        tt_u4 = mb_obj.read_typetree(u4_filled_nodes)
        tt_u4["mColor"] = {
            "r": float(ECLIPSE_GOLD_RGBA_F[0]),
            "g": float(ECLIPSE_GOLD_RGBA_F[1]),
            "b": float(ECLIPSE_GOLD_RGBA_F[2]),
            "a": float(ECLIPSE_GOLD_RGBA_F[3]),
        }
        mb_obj.save_typetree(tt_u4, u4_filled_nodes)
        after_mb_rb = bytes(mb_obj.data)
        van_mb_rb = mb_raw_van[mb_pid]
        assert len(after_mb_rb) == len(van_mb_rb), f"MB:{mb_pid} length drifted: {len(after_mb_rb)} != {len(van_mb_rb)}"
        assert after_mb_rb[:40] == van_mb_rb[:40] and after_mb_rb[56:] == van_mb_rb[56:], (
            f"MB:{mb_pid} mutated bytes outside mColor [40:56]!"
        )
        patched_mb_report[f"MB:{mb_pid}_{exp_go_name}"] = {
            "sprite": exp_sprite,
            "mColor": list(ECLIPSE_GOLD_RGBA_F),
        }

    saved_l3_bytes = sf_l3.save()
    l3_path.write_bytes(saved_l3_bytes)

    # Immediate post-save assertion on ALL 68 MonoBehaviours in `level3` (`0` `m_Script` drift!)
    sf_l3_re = list(UnityPy.load(l3_path.read_bytes()).files.values())[0]
    gold_mb_pid_set = {t[0] for t in LOADING_GOLD_MB_TARGETS}
    checked_mb_68 = 0
    for pid, van_rb in sorted(mb_raw_van.items()):
        re_rb = bytes(sf_l3_re.objects[pid].get_raw_data())
        bef_rb = mb_raw_before[pid]
        assert re_rb[:20] == bef_rb[:20] == van_rb[:20], (
            f"KİLİT-4 FAIL: level3 MB:{pid} m_GameObject/m_Enabled/m_Script header raw[:20] drifted!"
        )
        if pid in gold_mb_pid_set:
            assert re_rb[:40] == van_rb[:40] and re_rb[56:] == van_rb[56:], (
                f"level3 MB:{pid} non-mColor payload drifted!"
            )
        else:
            assert re_rb == van_rb, f"level3 non-target MB:{pid} drifted!"
        checked_mb_68 += 1
    assert checked_mb_68 == LOADING_MB_COUNT, f"Expected {LOADING_MB_COUNT} MonoBehaviours verified, got {checked_mb_68}"

    # -------------------------------------------------------------------------
    # Part 2: `APK:sharedassets0.assets:2` (`500x500` `512x512` `ETC_RGB4`) Calibration
    # -------------------------------------------------------------------------
    sa0_path = apk_data / SA0_CONTAINER
    van_sa0_bytes = _read_vanilla_bytes(vanilla, "APK", SA0_CONTAINER)
    live_sa0_bytes = sa0_path.read_bytes() if sa0_path.is_file() else van_sa0_bytes

    sf_sa0 = list(UnityPy.load(live_sa0_bytes).files.values())[0]
    sf_sa0_van = list(UnityPy.load(van_sa0_bytes).files.values())[0]

    van_rgb_512 = decode_vanilla_sa0_500x500_topdown_rgb(vanilla)
    eclipse_rgb_512 = synthesize_sa0_500x500_eclipse_rgb(van_rgb_512)
    etc_payload = ecs.encode_etc1_topdown(eclipse_rgb_512)
    assert len(etc_payload) == SA0_ICON_ETC1_BYTES, (
        f"sa0:2 ETC_RGB4 payload length {len(etc_payload)} != {SA0_ICON_ETC1_BYTES}"
    )

    tex2_obj = sf_sa0.objects[SA0_ICON_TEX_PID]
    tt_sa0_2 = tex2_obj.read_typetree()
    assert tt_sa0_2.get("m_Name") == SA0_ICON_TEX_NAME, f"Unexpected sa0:2 m_Name={tt_sa0_2.get('m_Name')!r}"
    tt_sa0_2["m_Name"] = SA0_ICON_TEX_NAME
    tt_sa0_2["m_Width"] = SA0_ICON_SIZE
    tt_sa0_2["m_Height"] = SA0_ICON_SIZE
    tt_sa0_2["m_TextureFormat"] = int(ecs.TEXFMT_ETC_RGB4)  # 34
    tt_sa0_2["m_MipMap"] = False
    if "m_MipCount" in tt_sa0_2:
        tt_sa0_2["m_MipCount"] = 1
    tt_sa0_2["m_ImageCount"] = 1
    tt_sa0_2["m_IsReadable"] = False
    tt_sa0_2["m_CompleteImageSize"] = len(etc_payload)
    tt_sa0_2["image data"] = etc_payload
    tex2_obj.save_typetree(tt_sa0_2)

    sa0_path.write_bytes(sf_sa0.save())

    # Immediate post-save verification of `sharedassets0.assets` & back-decoded `sa0:2`
    ver_ls = verify_level3_and_sa0_loading_screen_eclipse(obb_data, apk_data, vanilla)
    return {
        "level3_stream": LOADING_SCENE_STREAM,
        "level3_particle_systems": patched_ps_report,
        "level3_ui_filled_sprites": patched_mb_report,
        "level3_monobehaviours_0_script_drift": checked_mb_68,
        "sa0_icon": {
            "container": SA0_CONTAINER,
            "path_id": SA0_ICON_TEX_PID,
            "name": SA0_ICON_TEX_NAME,
            "dimensions": [SA0_ICON_SIZE, SA0_ICON_SIZE],
            "texture_format": int(ecs.TEXFMT_ETC_RGB4),
            "payload_bytes": len(etc_payload),
        },
        "verification": ver_ls,
    }


def verify_level3_and_sa0_loading_screen_eclipse(
    obb_dir: Path,
    apk_dir: Path,
    vanilla: Any = None,
) -> dict[str, Any]:
    """Independently verify `OBB:level3` (`main.unity` `ParticleSystem`s + `68` `MonoBehaviour`s
    with `0` `m_Script` drift + `48` `Transform`s with `0` coordinate drift) and
    `APK:sharedassets0.assets:2` (`500x500` `512x512` `ETC_RGB4` back-decoded HSV & `716` untouched objects).
    """
    obb_data = _resolve_data_dir(obb_dir)
    apk_data = _resolve_data_dir(apk_dir)
    if vanilla is None:
        vanilla = VanillaArchiveReader()

    l3_path = obb_data / LOADING_SCENE_STREAM
    sa0_path = apk_data / SA0_CONTAINER
    assert l3_path.is_file(), f"Missing calibrated loading scene: {l3_path}"
    assert sa0_path.is_file(), f"Missing calibrated APK sharedassets0.assets: {sa0_path}"

    sf_l3 = list(UnityPy.load(l3_path.read_bytes()).files.values())[0]
    sf_l3_van = list(UnityPy.load(_read_vanilla_bytes(vanilla, "OBB", LOADING_SCENE_STREAM)).files.values())[0]
    assert set(sf_l3.objects.keys()) == set(sf_l3_van.objects.keys()), "level3 PathID set changed!"

    # 1. Verify all 48 Transforms & 68 MonoBehaviours in `level3`
    l3_transforms_checked = 0
    l3_mb_checked = 0
    gold_mb_pid_set = {t[0] for t in LOADING_GOLD_MB_TARGETS}
    up_filled_nodes, _ = _build_unity4_firstpass_nodes(DEFAULT_APK)

    for pid, v_obj in sorted(sf_l3_van.objects.items()):
        l_obj = sf_l3.objects[pid]
        tname = v_obj.type.name
        v_rb = bytes(v_obj.get_raw_data())
        l_rb = bytes(l_obj.get_raw_data())
        if tname == "Transform":
            assert l_rb == v_rb, f"level3 Transform PID={pid} mutated!"
            l3_transforms_checked += 1
        elif tname == "MonoBehaviour":
            assert l_rb[:20] == v_rb[:20], (
                f"KİLİT-4 FAIL: level3 MB:{pid} raw[:20] (m_GameObject/m_Enabled/m_Script) drifted!"
            )
            if pid in gold_mb_pid_set:
                assert l_rb[:40] == v_rb[:40] and l_rb[56:] == v_rb[56:], (
                    f"level3 MB:{pid} non-mColor bytes drifted!"
                )
                mc = l_obj.read_typetree(up_filled_nodes)["mColor"]
                for ci, ck in enumerate(("r", "g", "b", "a")):
                    assert abs(float(mc[ck]) - ECLIPSE_GOLD_RGBA_F[ci]) < 2e-4, (
                        f"level3 MB:{pid} mColor[{ck}]={mc[ck]} != {ECLIPSE_GOLD_RGBA_F[ci]}"
                    )
            else:
                assert l_rb == v_rb, f"level3 non-target MonoBehaviour PID={pid} mutated!"
            l3_mb_checked += 1
        elif tname != "ParticleSystem":
            assert l_rb == v_rb, f"level3 unexpected mutation on {tname} PID={pid}!"

    assert l3_mb_checked == LOADING_MB_COUNT, f"Expected {LOADING_MB_COUNT} MonoBehaviours in level3, got {l3_mb_checked}"
    assert l3_transforms_checked == 48, f"Expected 48 Transforms in level3, got {l3_transforms_checked}"

    # 2. Verify all 4 ParticleSystems (`PS:111..114`) in `level3` (0% forbidden HSV, exact vanilla alpha/times)
    expected_ps_checks = {
        111: ((255, 212, 112), (255, 252, 232), (255, 212, 112)),
        112: ((255, 212, 112), (255, 212, 112), (217, 146, 38)),
        113: ((255, 26, 36), (255, 26, 36), (158, 11, 20)),
        114: ((255, 252, 232), (255, 252, 232), (255, 212, 112)),
    }
    for ps_pid, (exp_smax, exp_k0, exp_kend) in expected_ps_checks.items():
        tt_ps = sf_l3.objects[ps_pid].read_typetree()
        van_ps = sf_l3_van.objects[ps_pid].read_typetree()
        sc = tt_ps["InitialModule"]["startColor"]
        van_sc = van_ps["InitialModule"]["startColor"]
        smax_rgba = _unpack_u32_rgba(sc["maxColor"]["rgba"])
        van_smax_a = (int(van_sc["maxColor"]["rgba"]) >> 24) & 0xFF
        assert smax_rgba[:3] == exp_smax and smax_rgba[3] == van_smax_a, (
            f"level3 PS:{ps_pid} startColor.maxColor={smax_rgba} expected RGB={exp_smax} A={van_smax_a}"
        )
        assert _sanitize_u32_particle_color(int(sc["maxColor"]["rgba"]))[1] is False
        assert _sanitize_u32_particle_color(int(sc["minColor"]["rgba"]))[1] is False

        cgrad = tt_ps["ColorModule"]["gradient"]["maxGradient"]
        van_cgrad = van_ps["ColorModule"]["gradient"]["maxGradient"]
        num_c = int(cgrad["m_NumColorKeys"])
        num_a = int(cgrad["m_NumAlphaKeys"])
        assert num_c == int(van_cgrad["m_NumColorKeys"]) and num_a == int(van_cgrad["m_NumAlphaKeys"])
        for idx in range(8):
            assert int(cgrad[f"ctime{idx}"]) == int(van_cgrad[f"ctime{idx}"])
            assert int(cgrad[f"atime{idx}"]) == int(van_cgrad[f"atime{idx}"])
            ku = int(cgrad[f"key{idx}"]["rgba"])
            vku = int(van_cgrad[f"key{idx}"]["rgba"])
            assert ((ku >> 24) & 0xFF) == ((vku >> 24) & 0xFF), f"PS:{ps_pid} key{idx} alpha drifted!"
            if idx < num_c:
                assert _sanitize_u32_particle_color(ku)[1] is False, f"PS:{ps_pid} key{idx} has forbidden HSV!"

        k0_rgb = _unpack_u32_rgba(cgrad["key0"]["rgba"])[:3]
        kend_rgb = _unpack_u32_rgba(cgrad[f"key{num_c - 1}"]["rgba"])[:3]
        assert k0_rgb == exp_k0 and kend_rgb == exp_kend, (
            f"PS:{ps_pid} ColorModule gradient endpoints {k0_rgb}->{kend_rgb} != {exp_k0}->{exp_kend}"
        )

    # 3. Verify `APK:sharedassets0.assets:2` (`500x500` `512x512` `ETC_RGB4`) & 716 untouched sibling objects
    sf_sa0 = list(UnityPy.load(sa0_path.read_bytes()).files.values())[0]
    sf_sa0_van = list(UnityPy.load(_read_vanilla_bytes(vanilla, "APK", SA0_CONTAINER)).files.values())[0]
    assert set(sf_sa0.objects.keys()) == set(sf_sa0_van.objects.keys()), "sharedassets0.assets PathID set changed!"

    untouched_sa0_objects = 0
    untouched_monoscripts = 0
    for pid, v_obj in sorted(sf_sa0_van.objects.items()):
        l_obj = sf_sa0.objects[pid]
        assert l_obj.type == v_obj.type, f"sa0:{pid} type changed!"
        if pid != SA0_ICON_TEX_PID:
            assert bytes(l_obj.get_raw_data()) == bytes(v_obj.get_raw_data()), (
                f"sharedassets0.assets:{pid} ({v_obj.type.name}) was modified!"
            )
            untouched_sa0_objects += 1
            if v_obj.type.name == "MonoScript":
                untouched_monoscripts += 1

    assert untouched_sa0_objects == len(sf_sa0_van.objects) - 1 == 716, (
        f"Expected 716 untouched objects in sharedassets0.assets, got {untouched_sa0_objects}"
    )
    assert untouched_monoscripts == 715, f"Expected 715 untouched MonoScripts in sa0, got {untouched_monoscripts}"

    tt_sa0_2 = sf_sa0.objects[SA0_ICON_TEX_PID].read_typetree()
    etc_raw = bytes(tt_sa0_2["image data"])
    assert (
        tt_sa0_2.get("m_Name") == SA0_ICON_TEX_NAME
        and int(tt_sa0_2["m_Width"]) == SA0_ICON_SIZE
        and int(tt_sa0_2["m_Height"]) == SA0_ICON_SIZE
        and int(tt_sa0_2["m_TextureFormat"]) == int(ecs.TEXFMT_ETC_RGB4)
        and tt_sa0_2["m_MipMap"] is False
        and int(tt_sa0_2.get("m_MipCount", 1)) == 1
        and int(tt_sa0_2["m_ImageCount"]) == 1
        and tt_sa0_2["m_IsReadable"] is False
        and int(tt_sa0_2["m_CompleteImageSize"]) == SA0_ICON_ETC1_BYTES
        and len(etc_raw) == SA0_ICON_ETC1_BYTES
    ), f"sa0:2 invalid ETC_RGB4 Texture2D metadata: { {k: v for k, v in tt_sa0_2.items() if k != 'image data'} }"

    dec_sa0_rgb = ecs.decode_etc1_topdown(etc_raw, SA0_ICON_SIZE, SA0_ICON_SIZE)
    sa0_hsv = ecs.measure_forbidden_hsv_and_bg(dec_sa0_rgb)
    sa0_extra_hsv = _measure_green_and_blue_hsv_ratios(dec_sa0_rgb)
    assert (
        sa0_hsv["purple_magenta_ratio"] == 0.0
        and sa0_hsv["cyan_neon_ratio"] == 0.0
        and sa0_hsv["b_gt_g_pixels"] == 0
        and sa0_extra_hsv["green_neon_ratio"] == 0.0
        and sa0_extra_hsv["electric_blue_ratio"] == 0.0
    ), f"sa0:2 back-decoded ETC1 forbidden HSV leak: {sa0_hsv} | {sa0_extra_hsv}"

    # Verify split P1 White-Gold left eye (`x < 256`) vs P2 Crimson Magma right eye (`x >= 256`)
    left_eye_patch = dec_sa0_rgb[210:248, 155:210].astype(np.float32)
    right_eye_patch = dec_sa0_rgb[210:248, 300:355].astype(np.float32)
    left_mean = left_eye_patch.mean(axis=(0, 1))
    right_mean = right_eye_patch.mean(axis=(0, 1))
    assert float(left_mean[0]) >= 180.0 and float(left_mean[1]) >= 160.0 and float(left_mean[0]) >= float(left_mean[1]) >= float(left_mean[2]), (
        f"sa0:2 left P1 White-Gold eye invalid mean RGB: {left_mean.tolist()}"
    )
    assert float(right_mean[0]) >= 190.0 and float(right_mean[1]) <= 70.0 and float(right_mean[1]) >= float(right_mean[2]), (
        f"sa0:2 right P2 Crimson Magma eye invalid mean RGB: {right_mean.tolist()}"
    )

    return {
        "level3_particle_systems_verified": 4,
        "level3_monobehaviours_0_script_drift_count": l3_mb_checked,
        "level3_transforms_0_drift_count": l3_transforms_checked,
        "sa0_untouched_objects_count": untouched_sa0_objects,
        "sa0_untouched_monoscripts_count": untouched_monoscripts,
        "sa0_2_etc_rgb4_bytes": len(etc_raw),
        "sa0_2_forbidden_hsv": {**sa0_hsv, **sa0_extra_hsv},
        "sa0_2_left_p1_eye_mean_rgb": [round(float(x), 2) for x in left_mean],
        "sa0_2_right_p2_eye_mean_rgb": [round(float(x), 2) for x in right_mean],
    }


# =============================================================================
# 4. Primary Wave 2 Application Entrypoints
# =============================================================================

def apply_faz5_scene_atmosphere_and_prefabs(
    obb_dir: Path,
    apk_dir: Path,
    vanilla: VanillaArchiveReader | None = None,
) -> dict[str, Any]:
    """Calibrate all `35` battle scenes (`level8..level42`), `level6` (`menu.unity`),
    `level3` (`main.unity`) + `APK:sharedassets0.assets:2` (`500x500`), `MenuFog` (`sa4:3`+`sa4:15`),
    `Lightbeam` (`14232fbb...`+`6e188b42...`), and `PathSwitcher` junction arrows (`SwitcherSprite*` + `sa7:48` `Arrow2`).
    """
    obb_data = _resolve_data_dir(obb_dir)
    apk_data = _resolve_data_dir(apk_dir)
    obb_data.mkdir(parents=True, exist_ok=True)
    apk_data.mkdir(parents=True, exist_ok=True)
    if vanilla is None:
        vanilla = VanillaArchiveReader()

    def _load_live_or_vanilla_obb(fname: str) -> tuple[Any, Path]:
        fpath = obb_data / fname
        raw = fpath.read_bytes() if fpath.is_file() else _read_vanilla_bytes(vanilla, "OBB", fname)
        env = UnityPy.load(raw)
        sf = list(env.files.values())[0]
        return sf, fpath

    def _save_sf(sf: Any, fpath: Path) -> None:
        fpath.parent.mkdir(parents=True, exist_ok=True)
        fpath.write_bytes(sf.save())

    # Resolve `LevelInfo` MonoScript (`sharedassets0.assets:587`) from APK `sharedassets0.assets`
    sf0_apk = list(UnityPy.load(_read_vanilla_bytes(vanilla, "APK", "sharedassets0.assets")).files.values())[0]
    levelinfo_script_pid: int | None = None
    for spid, sobj in sf0_apk.objects.items():
        if sobj.type.name == "MonoScript" and sobj.read_typetree().get("m_ClassName") == "LevelInfo":
            levelinfo_script_pid = spid
            break
    if levelinfo_script_pid is None:
        raise RuntimeError("Could not locate LevelInfo MonoScript in APK sharedassets0.assets!")

    # -------------------------------------------------------------------------
    # 1. Calibrate all 35 Battle Scenes (`level8 .. level42` -> `Map 1 .. Map 35`)
    # -------------------------------------------------------------------------
    calibrated_battle_scenes: list[dict[str, Any]] = []
    for spec in BATTLE_SCENE_SPECS:
        sf_live, fp_live = _load_live_or_vanilla_obb(spec.level_stream)
        sf_van = list(UnityPy.load(_read_vanilla_bytes(vanilla, "OBB", spec.level_stream)).files.values())[0]

        # Locate sharedassets0.assets external fileID in this scene
        sa0_fid: int | None = None
        for idx_e, ext in enumerate(sf_live.externals, start=1):
            if ext.path.replace("archive:/", "").split("/")[-1].lower() == "sharedassets0.assets":
                sa0_fid = idx_e
                break
        if sa0_fid is None:
            raise RuntimeError(f"{spec.level_stream}: sharedassets0.assets external reference missing!")

        # Locate unique LevelInfo MonoBehaviour & RenderSettings
        li_pid: int | None = None
        rs_pid: int | None = None
        for pid, obj in sf_live.objects.items():
            if obj.type.name == "RenderSettings":
                rs_pid = pid
            elif obj.type.name == "MonoBehaviour":
                rb = bytes(obj.get_raw_data())
                if len(rb) >= 68:
                    _, _, _, sfid, spid, _ = struct.unpack_from("<6i", rb, 0)
                    if sfid == sa0_fid and spid == levelinfo_script_pid:
                        li_pid = pid
        if li_pid is None or rs_pid is None:
            raise RuntimeError(f"{spec.level_stream}: missing LevelInfo ({li_pid}) or RenderSettings ({rs_pid})!")

        # Read vanilla fogDistanceStart / fogDistanceEnd from vanilla scene for 100% idempotency
        van_li_rb = bytes(sf_van.objects[li_pid].get_raw_data())
        live_li_rb = bytes(sf_live.objects[li_pid].get_raw_data())
        _, _, _, _, _, nm_len = struct.unpack_from("<6i", live_li_rb, 0)
        if nm_len != 0:
            raise AssertionError(f"{spec.level_stream}: LevelInfo m_Name length={nm_len} != 0!")
        if live_li_rb[68:] != van_li_rb[68:]:
            raise AssertionError(f"{spec.level_stream}: LevelInfo castles[] payload at raw[68:] drifted before Faz 5!")

        van_f11 = struct.unpack_from("<11f", van_li_rb, 24)
        van_start = float(van_f11[4])
        van_end = float(van_f11[5])

        fog_r, fog_g, fog_b, _ = hex_to_rgba_f(spec.fog_hex, 1.0)
        amb_r, amb_g, amb_b, _ = hex_to_rgba_f(spec.ambient_hex, 1.0)
        target_start = max(van_start, spec.min_fog_start)
        target_end = max(van_end, spec.min_fog_end)
        target_density = float(spec.fog_density)

        packed_11f = struct.pack(
            "<11f",
            fog_r, fog_g, fog_b, 1.0,
            target_start,
            target_end,
            target_density,
            amb_r, amb_g, amb_b, 1.0,
        )
        new_li_rb = live_li_rb[:24] + packed_11f + live_li_rb[68:]
        assert len(new_li_rb) == len(live_li_rb) and new_li_rb[68:] == van_li_rb[68:]
        sf_live.objects[li_pid].set_raw_data(new_li_rb)

        # Sync RenderSettings (`m_Fog = False` strictly preserved for `CameraFog.cs`!)
        rs_tt = sf_live.objects[rs_pid].read_typetree()
        rs_tt["m_Fog"] = False
        rs_tt["m_FogColor"] = {"r": fog_r, "g": fog_g, "b": fog_b, "a": 1.0}
        rs_tt["m_AmbientLight"] = {"r": amb_r, "g": amb_g, "b": amb_b, "a": 1.0}
        rs_tt["m_LinearFogStart"] = target_start
        rs_tt["m_LinearFogEnd"] = target_end
        rs_tt["m_FogDensity"] = target_density
        sf_live.objects[rs_pid].save_typetree(rs_tt)

        _save_sf(sf_live, fp_live)
        calibrated_battle_scenes.append({
            "map": spec.map_number,
            "scene_index": spec.scene_index,
            "stream": spec.level_stream,
            "unity_scene": spec.unity_scene_path,
            "biome": spec.biome_group,
            "level_info_pid": li_pid,
            "render_settings_pid": rs_pid,
            "fog_hex": spec.fog_hex,
            "ambient_hex": spec.ambient_hex,
            "fog_start": round(target_start, 3),
            "fog_end": round(target_end, 3),
            "fog_density": target_density,
        })

    # -------------------------------------------------------------------------
    # 2. Calibrate `level6` (`menu.unity`): `RenderSettings`, `FXCamera`, & Particle Tints
    # -------------------------------------------------------------------------
    sf6_live, fp6_live = _load_live_or_vanilla_obb(MENU_SCENE_STREAM)
    l6_fog_r, l6_fog_g, l6_fog_b, _ = hex_to_rgba_f(LEVEL6_FOG_HEX, 1.0)
    l6_amb_r, l6_amb_g, l6_amb_b, _ = hex_to_rgba_f(LEVEL6_AMBIENT_HEX, 1.0)

    rs6_tt = sf6_live.objects[MENU_RENDER_SETTINGS_PID].read_typetree()
    rs6_tt["m_Fog"] = False  # Only UpgradesMain.OnShow() enables fog at y=26.04 podium!
    rs6_tt["m_FogColor"] = {"r": l6_fog_r, "g": l6_fog_g, "b": l6_fog_b, "a": 1.0}
    rs6_tt["m_AmbientLight"] = {"r": l6_amb_r, "g": l6_amb_g, "b": l6_amb_b, "a": 1.0}
    sf6_live.objects[MENU_RENDER_SETTINGS_PID].save_typetree(rs6_tt)

    # Sync `FXCamera` (`PID=1948`, `clearFlags=SolidColor`) + non-cyan fallback camera backgrounds in `level6`
    for cam_pid in (MENU_FX_CAMERA_PID, 1946, 1947):
        if cam_pid in sf6_live.objects and sf6_live.objects[cam_pid].type.name == "Camera":
            cam_tt = sf6_live.objects[cam_pid].read_typetree()
            old_alpha = float(cam_tt["m_BackGroundColor"].get("a", 1.0))
            cam_tt["m_BackGroundColor"] = {"r": l6_fog_r, "g": l6_fog_g, "b": l6_fog_b, "a": old_alpha}
            sf6_live.objects[cam_pid].save_typetree(cam_tt)

    sanitized_l6_particles = _sanitize_level6_particle_systems(sf6_live)
    _save_sf(sf6_live, fp6_live)

    # -------------------------------------------------------------------------
    # 2B. Calibrate `OBB:level3` (`main.unity`) & `APK:sharedassets0.assets:2` (`500x500`)
    # -------------------------------------------------------------------------
    loading_screen_eclipse = apply_level3_and_sa0_loading_screen_eclipse(obb_data, apk_data, vanilla)

    # -------------------------------------------------------------------------
    # 3. Calibrate `MenuFog` (`sharedassets4.assets:3` + `smoke` `sharedassets4.assets:15`)
    #    CRITICAL: Keep `sa4:3` `m_Shader` bound to `sa4:17` (`Mobile-Particle-Add`)!
    # -------------------------------------------------------------------------
    sf4_live, fp4_live = _load_live_or_vanilla_obb(SA4_CONTAINER)
    mf_tt = sf4_live.objects[SA4_MENUFOG_MAT_PID].read_typetree()
    assert mf_tt["m_Shader"] == {"m_FileID": 0, "m_PathID": SA4_PARTICLE_ADD_SHADER_PID}, (
        f"MenuFog shader drifted prior to Faz 5: {mf_tt['m_Shader']}"
    )
    # Keep `m_Shader = sa4:17` untouched; calibrate serialized `_TintColor` to `#6F7682` (alpha 0.44)
    mf_r, mf_g, mf_b, _ = hex_to_rgba_f("#6F7682", 1.0)
    for col_entry in mf_tt.get("m_SavedProperties", {}).get("m_Colors", []):
        if isinstance(col_entry, (list, tuple)) and len(col_entry) == 2:
            cname = col_entry[0].get("name") if isinstance(col_entry[0], dict) else str(col_entry[0])
            if cname == "_TintColor" and isinstance(col_entry[1], dict):
                col_entry[1]["r"] = mf_r
                col_entry[1]["g"] = mf_g
                col_entry[1]["b"] = mf_b
                col_entry[1]["a"] = 0.44
            elif cname == "_Color" and isinstance(col_entry[1], dict):
                col_entry[1]["r"] = 1.0
                col_entry[1]["g"] = 1.0
                col_entry[1]["b"] = 1.0
                col_entry[1]["a"] = 1.0
    sf4_live.objects[SA4_MENUFOG_MAT_PID].save_typetree(mf_tt)

    smoke_rgba = synthesize_menufog_smoke_rgba32(32)
    _write_rgba32_tex2d_typetree(
        sf4_live.objects[SA4_SMOKE_TEX_PID],
        smoke_rgba,
        expected_name="smoke",
        wrap_mode=1,
        filter_mode=1,
    )
    _save_sf(sf4_live, fp4_live)

    # -------------------------------------------------------------------------
    # 4. Calibrate `Lightbeam` (`14232fbb24ca11946a528f6f2240b43c:1` + `6e188b42285c4254cbf091ff72b5bb61:1`)
    # -------------------------------------------------------------------------
    sf_lbm, fp_lbm = _load_live_or_vanilla_obb(LIGHTBEAM_MAT_GUID)
    lbm_tt = sf_lbm.objects[1].read_typetree()
    # Keep `m_Shader` strictly bound to `sharedassets4.assets:17` (`Mobile-Particle-Add`)
    assert int(lbm_tt["m_Shader"]["m_PathID"]) == SA4_PARTICLE_ADD_SHADER_PID
    for col_entry in lbm_tt.get("m_SavedProperties", {}).get("m_Colors", []):
        if isinstance(col_entry, (list, tuple)) and len(col_entry) == 2:
            cname = col_entry[0].get("name") if isinstance(col_entry[0], dict) else str(col_entry[0])
            if cname == "_TintColor" and isinstance(col_entry[1], dict):
                col_entry[1]["r"] = 0.910
                col_entry[1]["g"] = 0.933
                col_entry[1]["b"] = 0.961
                col_entry[1]["a"] = 0.42
    sf_lbm.objects[1].save_typetree(lbm_tt)
    _save_sf(sf_lbm, fp_lbm)

    sf_lbt, fp_lbt = _load_live_or_vanilla_obb(LIGHTBEAM_TEX_GUID)
    lb_rgba = synthesize_lightbeam_rgba32(64, 64)
    _write_rgba32_tex2d_typetree(
        sf_lbt.objects[1],
        lb_rgba,
        expected_name="Lightbeam",
        wrap_mode=1,
        filter_mode=1,
    )
    _save_sf(sf_lbt, fp_lbt)

    # -------------------------------------------------------------------------
    # 5. Calibrate `PathSwitcher` Junction Arrows (`4` `SwitcherSprite*` Prefabs + `sa7:48` `Arrow2`)
    # -------------------------------------------------------------------------
    apk_for_tt = DEFAULT_APK
    up_filled_nodes, u4_filled_nodes = _build_unity4_firstpass_nodes(apk_for_tt)

    switcher_targets = (
        ("SwitcherSpriteValue", SWITCHER_SPRITE_VALUE_GUID, SWITCHER_PASSIVE_RGBA),
        ("SwitcherSpriteMinimapValue", SWITCHER_SPRITE_MINIMAP_VALUE_GUID, SWITCHER_PASSIVE_RGBA),
        ("SwitcherSpriteValueChecked", SWITCHER_SPRITE_VALUE_CHECKED_GUID, SWITCHER_ACTIVE_RGBA),
        ("SwitcherSpriteMinimapValueChecked", SWITCHER_SPRITE_MINIMAP_VALUE_CHECKED_GUID, SWITCHER_ACTIVE_RGBA),
    )
    patched_switchers: list[dict[str, Any]] = []
    for sw_label, sw_guid, rgba_target in switcher_targets:
        sf_sw, fp_sw = _load_live_or_vanilla_obb(sw_guid)
        obj_sw = sf_sw.objects[3]
        before_rb = bytes(obj_sw.get_raw_data())

        # Cross-read via `uzma._load_uiatlas_and_tk2d_typetree_gen` (`UIFilledSprite`) & save via Unity 4 normalized nodes
        tt_up = obj_sw.read_typetree(up_filled_nodes)
        assert tt_up.get("mSpriteName") == "Arrow2", f"{sw_label}: unexpected mSpriteName={tt_up.get('mSpriteName')!r}"

        tt_u4 = obj_sw.read_typetree(u4_filled_nodes)
        tt_u4["mColor"] = {
            "r": float(rgba_target[0]),
            "g": float(rgba_target[1]),
            "b": float(rgba_target[2]),
            "a": float(rgba_target[3]),
        }
        obj_sw.save_typetree(tt_u4, u4_filled_nodes)
        after_rb = bytes(obj_sw.data)

        # Guarantee ONLY `mColor` (`rb[40:56]`) changed (`0` drift on `m_Script` or sprite settings!)
        assert len(after_rb) == len(before_rb) == 104, f"{sw_label}: unexpected byte length {len(after_rb)}"
        assert after_rb[:40] == before_rb[:40] and after_rb[56:] == before_rb[56:], (
            f"{sw_label}: non-mColor bytes mutated!"
        )
        _save_sf(sf_sw, fp_sw)
        patched_switchers.append({
            "name": sw_label,
            "guid": sw_guid,
            "rgba": list(rgba_target),
        })

    # Update ONLY `Arrow2` (`x=0..201, y=536..1024`) inside `sharedassets7.assets:48` (`ingame`)
    sf7_live, fp7_live = _load_live_or_vanilla_obb(SA7_CONTAINER)
    live_sa7_48 = ecs.decode_unity_tex2d_rgba_topdown(sf7_live.objects[SA7_INGAME_TEX_PID].read_typetree())
    van_sa7_sf = list(UnityPy.load(_read_vanilla_bytes(vanilla, "OBB", SA7_CONTAINER)).files.values())[0]
    van_sa7_48 = ecs.decode_unity_tex2d_rgba_topdown(van_sa7_sf.objects[SA7_INGAME_TEX_PID].read_typetree())

    ax, ay, aw, ah = ARROW2_RECT_XYWH
    arrow2_patch = synthesize_arrow2_pma_patch(van_sa7_48[ay : ay + ah, ax : ax + aw])
    updated_sa7_48 = live_sa7_48.copy()
    updated_sa7_48[ay : ay + ah, ax : ax + aw] = arrow2_patch

    # Verify 0 pixels changed outside `Arrow2` (`[536:1024, 0:201]`)
    outside_mask = np.ones(live_sa7_48.shape[:2], dtype=bool)
    outside_mask[ay : ay + ah, ax : ax + aw] = False
    assert np.array_equal(updated_sa7_48[outside_mask], live_sa7_48[outside_mask]), (
        "Non-Arrow2 pixels in sharedassets7.assets:48 were modified!"
    )

    # Preserve existing WrapMode/FilterMode on `ingame` UIAtlas texture (`WrapMode=1`, `FilterMode=0` or `1`)
    sa7_tt_orig = sf7_live.objects[SA7_INGAME_TEX_PID].read_typetree()
    orig_filter = int(sa7_tt_orig.get("m_TextureSettings", {}).get("m_FilterMode", 0))
    orig_wrap = int(sa7_tt_orig.get("m_TextureSettings", {}).get("m_WrapMode", 1))
    _write_rgba32_tex2d_typetree(
        sf7_live.objects[SA7_INGAME_TEX_PID],
        updated_sa7_48,
        expected_name="ingame",
        wrap_mode=orig_wrap,
        filter_mode=orig_filter,
    )
    _save_sf(sf7_live, fp7_live)

    verification = verify_faz5_scene_atmosphere_and_geography(obb_data, apk_data, vanilla)
    return {
        "specialist": "UZM-B",
        "module": "tools/pipeline/faz5_scene_atmosphere_clr_specialist.py",
        "status": "PASS",
        "battle_scenes_calibrated_count": len(calibrated_battle_scenes),
        "battle_scenes": calibrated_battle_scenes,
        "menu_level6_calibrated": {
            "stream": MENU_SCENE_STREAM,
            "fog_enabled": False,
            "fog_hex": LEVEL6_FOG_HEX,
            "ambient_hex": LEVEL6_AMBIENT_HEX,
            "fx_camera_bg_hex": LEVEL6_FOG_HEX,
            "sanitized_particle_systems": sanitized_l6_particles,
        },
        "loading_screen_level3_and_sa0": loading_screen_eclipse,
        "menufog_sa4_calibrated": {
            "material": f"{SA4_CONTAINER}:{SA4_MENUFOG_MAT_PID}",
            "shader_preserved": f"{SA4_CONTAINER}:{SA4_PARTICLE_ADD_SHADER_PID}",
            "smoke_texture": f"{SA4_CONTAINER}:{SA4_SMOKE_TEX_PID}",
        },
        "lightbeam_calibrated": {
            "material": f"{LIGHTBEAM_MAT_GUID}:1",
            "texture": f"{LIGHTBEAM_TEX_GUID}:1",
        },
        "path_switcher_arrows": {
            "prefabs": patched_switchers,
            "ingame_arrow2_rect": list(ARROW2_RECT_XYWH),
        },
        "verification": verification,
    }


def apply_scene_atmosphere_and_menupoints(
    obb_dir: Path,
    apk_dir: Path,
    vanilla: VanillaArchiveReader | None = None,
) -> dict[str, Any]:
    """Canonical entrypoint alias invoking `apply_faz5_scene_atmosphere_and_prefabs` (which automatically
    calls `apply_level3_and_sa0_loading_screen_eclipse` and `verify_faz5_scene_atmosphere_and_geography`).
    """
    return apply_faz5_scene_atmosphere_and_prefabs(obb_dir, apk_dir, vanilla)


# =============================================================================
# 5. Independent Binary, Geography & Atmosphere Verification
# =============================================================================

def verify_faz5_scene_atmosphere_and_geography(
    obb_dir: Path,
    apk_dir: Path,
    vanilla: VanillaArchiveReader | None = None,
) -> dict[str, Any]:
    """Verify:
      1. `46` `BuildSettings` scene order (`Scene[7]=menu`, `Scene[13]=map6`, `Scene[14]=map5`),
      2. `0.000000f` `Transform` & `Mesh` coordinate deviation across `level6` (`35` `Point1..35`)
         and all `35` battle maps (`level8..level42`), plus 100% byte-identity on `PathPoint`,
         `PathPoints`, `PathSwitcher`, `BuildingPlace`, `VillageMain`, and `LastMapTrigger`,
      3. `35/35` `LevelInfo` & `RenderSettings` calibration (`m_Fog == False`, `0%` forbidden HSV),
      4. `level6` `RenderSettings`, `sa4:3` `MenuFog` shader lock (`sa4:17`), `sa4:15` `smoke`, and `Lightbeam`,
      5. `SwitcherSprite*` & `sa7:48` `Arrow2` (`>= 10:1` WCAG contrast, `0%` neon green),
      6. `OBB:level3` (`main.unity` `ParticleSystem`s + `68` `MonoBehaviour`s `0` `m_Script` drift) &
         `APK:sharedassets0.assets:2` (`500x500` `512x512` `ETC_RGB4`, `0.000%` forbidden HSV, `716` untouched objects).
    """
    obb_data = _resolve_data_dir(obb_dir)
    apk_data = _resolve_data_dir(apk_dir)
    if vanilla is None:
        vanilla = VanillaArchiveReader()

    # 1. Verify 46-scene `BuildSettings` order in `mainData`
    md_path = apk_data / "mainData"
    md_bytes = md_path.read_bytes() if md_path.is_file() else _read_vanilla_bytes(vanilla, "APK", "mainData")
    sf_md = list(UnityPy.load(md_bytes).files.values())[0]
    levels: list[str] = []
    for obj in sf_md.objects.values():
        if obj.type.name == "BuildSettings":
            levels = list(obj.read_typetree().get("levels", []))
            break
    assert len(levels) == 46, f"Expected 46 BuildSettings scenes, got {len(levels)}"
    assert levels[7] == "Assets/Scenes/menu.unity", f"Scene[7] mismatch: {levels[7]}"
    assert levels[8] == "Assets/Scenes/mapPreloader.unity", f"Scene[8] mismatch: {levels[8]}"
    assert levels[13] == "Assets/Scenes/maps/map6.unity", f"Scene[13] reverse-order broken: {levels[13]}"
    assert levels[14] == "Assets/Scenes/maps/map5.unity", f"Scene[14] reverse-order broken: {levels[14]}"
    for spec in BATTLE_SCENE_SPECS:
        assert levels[spec.scene_index] == spec.unity_scene_path, (
            f"BuildSettings Scene[{spec.scene_index}]={levels[spec.scene_index]!r} != {spec.unity_scene_path!r}"
        )

    # Resolve MonoScript class names in `sharedassets0.assets` for gameplay immobility audit
    sf0_apk = list(UnityPy.load(_read_vanilla_bytes(vanilla, "APK", "sharedassets0.assets")).files.values())[0]
    sa0_script_class: dict[int, str] = {}
    for spid, sobj in sf0_apk.objects.items():
        if sobj.type.name == "MonoScript":
            sa0_script_class[spid] = sobj.read_typetree().get("m_ClassName", "")

    # 2. Verify `level6` (`menu.unity`): `35` `Point1..35` + `0.000000f` Transform/Mesh deviation + RenderSettings
    sf6_live = list(UnityPy.load((obb_data / MENU_SCENE_STREAM).read_bytes()).files.values())[0]
    sf6_van = list(UnityPy.load(_read_vanilla_bytes(vanilla, "OBB", MENU_SCENE_STREAM)).files.values())[0]

    l6_transforms_checked = 0
    l6_meshes_checked = 0
    l6_max_tr_dev = 0.0
    l6_point_names: set[str] = set()
    for pid, v_obj in sf6_van.objects.items():
        assert pid in sf6_live.objects, f"level6: missing object PID={pid}"
        l_obj = sf6_live.objects[pid]
        tname = v_obj.type.name
        if tname == "GameObject":
            nm = l_obj.read_typetree().get("m_Name", "")
            if nm.startswith("Point") and nm[5:].isdigit():
                l6_point_names.add(nm)
        elif tname == "Transform":
            if bytes(l_obj.get_raw_data()) != bytes(v_obj.get_raw_data()):
                vt = v_obj.read_typetree()
                lt = l_obj.read_typetree()
                unexpected_dev = 0.0
                for k_tr in ("m_LocalPosition", "m_LocalRotation", "m_LocalScale"):
                    for ax_k, vv in vt[k_tr].items():
                        lv = float(lt[k_tr][ax_k])
                        # Faz 2 locked NGUI counter width `100.0 -> 156.0` on `TowersBack/Back` (1350) & `UnitsBack/Back` (1447)
                        if pid in (1350, 1447) and k_tr == "m_LocalScale" and ax_k == "x" and lv in (100.0, 156.0):
                            continue
                        unexpected_dev = max(unexpected_dev, abs(lv - float(vv)))
                l6_max_tr_dev = max(l6_max_tr_dev, unexpected_dev)
                if unexpected_dev > 0.0:
                    raise AssertionError(f"level6 Transform PID={pid} mutated (max_dev={unexpected_dev:.6f})!")
            l6_transforms_checked += 1
        elif tname == "Mesh":
            assert bytes(l_obj.get_raw_data()) == bytes(v_obj.get_raw_data()), f"level6 Mesh PID={pid} mutated!"
            l6_meshes_checked += 1

    expected_points = {f"Point{i}" for i in range(1, 36)}
    assert l6_point_names == expected_points, f"level6 missing campaign Point1..35 nodes: {expected_points - l6_point_names}"

    rs6 = sf6_live.objects[MENU_RENDER_SETTINGS_PID].read_typetree()
    assert rs6["m_Fog"] is False, "level6 RenderSettings.m_Fog must remain False!"
    exp_l6_fog = hex_to_rgba_f(LEVEL6_FOG_HEX, 1.0)
    exp_l6_amb = hex_to_rgba_f(LEVEL6_AMBIENT_HEX, 1.0)
    for ch_i, ch_k in enumerate(("r", "g", "b")):
        assert abs(float(rs6["m_FogColor"][ch_k]) - exp_l6_fog[ch_i]) < 2e-3, f"level6 m_FogColor mismatch: {rs6['m_FogColor']}"
        assert abs(float(rs6["m_AmbientLight"][ch_k]) - exp_l6_amb[ch_i]) < 2e-3, f"level6 m_AmbientLight mismatch: {rs6['m_AmbientLight']}"

    fx_cam_bg = sf6_live.objects[MENU_FX_CAMERA_PID].read_typetree()["m_BackGroundColor"]
    bad_fx, fx_reason = is_scene_atmosphere_color_forbidden(fx_cam_bg["r"], fx_cam_bg["g"], fx_cam_bg["b"])
    assert not bad_fx, f"level6 FXCamera background still forbidden ({fx_reason}): {fx_cam_bg}"

    # 3. Verify all `35` Battle Scenes (`level8..level42`): `0.000000f` Transform/Mesh/Gameplay drift + `LevelInfo`
    total_battle_transforms_checked = 0
    total_battle_meshes_checked = 0
    protected_gameplay_counts: dict[str, int] = {k: 0 for k in sorted(PROTECTED_GAMEPLAY_CLASS_NAMES)}
    map32_switcher_count = 0
    forbidden_hsv_scene_count = 0

    li_tt_node = pcs.get_unityscript_typetree_nodes(DEFAULT_APK, ("LevelInfo",))["LevelInfo"]

    for spec in BATTLE_SCENE_SPECS:
        fpath = obb_data / spec.level_stream
        assert fpath.is_file(), f"Missing calibrated battle scene in obb_dir: {spec.level_stream}"
        sf_live = list(UnityPy.load(fpath.read_bytes()).files.values())[0]
        sf_van = list(UnityPy.load(_read_vanilla_bytes(vanilla, "OBB", spec.level_stream)).files.values())[0]

        assert set(sf_live.objects.keys()) == set(sf_van.objects.keys()), (
            f"{spec.level_stream}: object PathID set changed!"
        )
        sa0_fid = next(
            i + 1
            for i, e in enumerate(sf_live.externals)
            if e.path.replace("archive:/", "").split("/")[-1].lower() == "sharedassets0.assets"
        )

        li_verified = False
        rs_verified = False
        exp_fog = hex_to_rgba_f(spec.fog_hex, 1.0)
        exp_amb = hex_to_rgba_f(spec.ambient_hex, 1.0)

        for pid, v_obj in sf_van.objects.items():
            l_obj = sf_live.objects[pid]
            tname = v_obj.type.name
            v_rb = bytes(v_obj.get_raw_data())
            l_rb = bytes(l_obj.get_raw_data())

            if tname == "Transform":
                if l_rb != v_rb:
                    raise AssertionError(f"KİLİT-4 GEOGRAPHY FAIL: {spec.level_stream} Transform PID={pid} modified!")
                total_battle_transforms_checked += 1
            elif tname == "Mesh":
                if l_rb != v_rb:
                    raise AssertionError(f"KİLİT-4 GEOGRAPHY FAIL: {spec.level_stream} Mesh PID={pid} modified!")
                total_battle_meshes_checked += 1
            elif tname == "RenderSettings":
                rs_tt = l_obj.read_typetree()
                assert rs_tt["m_Fog"] is False, (
                    f"VETO-01 / CameraFog FAIL: {spec.level_stream} RenderSettings.m_Fog must remain False!"
                )
                fc = rs_tt["m_FogColor"]
                ac = rs_tt["m_AmbientLight"]
                for ci, ck in enumerate(("r", "g", "b")):
                    assert abs(float(fc[ck]) - exp_fog[ci]) < 2e-3, f"{spec.level_stream} RS fogColor mismatch: {fc}"
                    assert abs(float(ac[ck]) - exp_amb[ci]) < 2e-3, f"{spec.level_stream} RS ambientLight mismatch: {ac}"
                rs_verified = True
            elif tname == "MonoBehaviour" and len(v_rb) >= 24:
                _, _, _, sfid, spid, _ = struct.unpack_from("<6i", v_rb, 0)
                cname = sa0_script_class.get(spid, "") if sfid == sa0_fid else ""
                if cname in PROTECTED_GAMEPLAY_CLASS_NAMES:
                    assert l_rb == v_rb, (
                        f"KİLİT-4 GAMEPLAY FAIL: {spec.level_stream} {cname} PID={pid} was modified!"
                    )
                    protected_gameplay_counts[cname] += 1
                    if spec.map_number == 32 and cname == "PathSwitcher":
                        map32_switcher_count += 1
                elif cname == "LevelInfo":
                    assert l_rb[:24] == v_rb[:24], f"{spec.level_stream} LevelInfo header modified!"
                    assert l_rb[68:] == v_rb[68:], f"{spec.level_stream} LevelInfo castles[] modified!"
                    f11 = struct.unpack_from("<11f", l_rb, 24)
                    van_f11 = struct.unpack_from("<11f", v_rb, 24)
                    fr, fg, fb, fa, f_start, f_end, f_dens, ar, ag, ab, aa = f11

                    bad_f, reason_f = is_scene_atmosphere_color_forbidden(fr, fg, fb)
                    bad_a, reason_a = is_scene_atmosphere_color_forbidden(ar, ag, ab)
                    if bad_f or bad_a:
                        forbidden_hsv_scene_count += 1
                        raise AssertionError(
                            f"{spec.level_stream} (Map {spec.map_number}) forbidden LevelInfo HSV: "
                            f"fog={reason_f} amb={reason_a}"
                        )
                    if spec.map_number == 34:
                        assert fr < fg < fb and ar < ag < ab, (
                            f"Map 34 Blue Kingdom must obey R < G < B moon-steel! fog={(fr,fg,fb)} amb={(ar,ag,ab)}"
                        )
                    assert abs(fr - exp_fog[0]) < 2e-3 and abs(fg - exp_fog[1]) < 2e-3 and abs(fb - exp_fog[2]) < 2e-3
                    assert abs(ar - exp_amb[0]) < 2e-3 and abs(ag - exp_amb[1]) < 2e-3 and abs(ab - exp_amb[2]) < 2e-3
                    assert abs(fa - 1.0) < 1e-5 and abs(aa - 1.0) < 1e-5
                    assert abs(f_start - max(float(van_f11[4]), spec.min_fog_start)) < 1e-3
                    assert abs(f_end - max(float(van_f11[5]), spec.min_fog_end)) < 1e-3
                    assert abs(f_dens - spec.fog_density) < 1e-4

                    # Verify TypeTree deserialization of LevelInfo
                    li_tt = l_obj.read_typetree(li_tt_node)
                    assert len(li_tt["castles"]) >= 2
                    li_verified = True
                else:
                    assert l_rb == v_rb, (
                        f"{spec.level_stream}: unexpected collateral MonoBehaviour mutation on PID={pid} ({cname})!"
                    )
            else:
                assert l_rb == v_rb, (
                    f"{spec.level_stream}: unexpected collateral mutation on {tname} PID={pid}!"
                )

        assert li_verified and rs_verified, f"{spec.level_stream}: missing verified LevelInfo or RenderSettings!"

    assert map32_switcher_count == 22, f"Expected 22 PathSwitcher junctions in Map 32, found {map32_switcher_count}"
    assert protected_gameplay_counts["LastMapTrigger"] >= 1, "Missing LastMapTrigger in Map 35 (level42)!"

    # 4. Verify `sa4:3` (`MenuFog`) shader lock (`sa4:17`) + `sa4:15` (`smoke`) + `Lightbeam`
    sf4 = list(UnityPy.load((obb_data / SA4_CONTAINER).read_bytes()).files.values())[0]
    mf_mat = sf4.objects[SA4_MENUFOG_MAT_PID].read_typetree()
    assert mf_mat["m_Shader"] == {"m_FileID": 0, "m_PathID": SA4_PARTICLE_ADD_SHADER_PID}, (
        f"KİLİT-3 FAIL: MenuFog (sa4:3) m_Shader changed from sa4:17 to {mf_mat['m_Shader']}!"
    )
    smoke_tt = sf4.objects[SA4_SMOKE_TEX_PID].read_typetree()
    assert (
        int(smoke_tt["m_TextureFormat"]) == int(TextureFormat.RGBA32)
        and int(smoke_tt["m_Width"]) == 32
        and int(smoke_tt["m_Height"]) == 32
        and smoke_tt["m_MipMap"] is False
        and smoke_tt["m_IsReadable"] is False
    ), f"MenuFog smoke (sa4:15) invalid Texture2D metadata: {smoke_tt.get('m_TextureFormat')}"
    smoke_rgba = ecs.decode_unity_tex2d_rgba_topdown(smoke_tt)
    smoke_hsv = ecs.measure_forbidden_hsv_and_bg(smoke_rgba)
    assert smoke_hsv["purple_magenta_ratio"] == 0.0 and smoke_hsv["cyan_neon_ratio"] == 0.0, (
        f"Forbidden HSV in MenuFog smoke (sa4:15): {smoke_hsv}"
    )
    assert (
        int(smoke_rgba[:2, :, 3].max()) == 0
        and int(smoke_rgba[-2:, :, 3].max()) == 0
        and int(smoke_rgba[:, :2, 3].max()) == 0
        and int(smoke_rgba[:, -2:, 3].max()) == 0
    ), "MenuFog smoke (sa4:15) violated 2px zero-alpha border!"
    smoke_max_alpha = int(smoke_rgba[..., 3].max())
    smoke_add_energy = float(
        (smoke_rgba[..., :3].astype(np.float64) * (smoke_rgba[..., 3:4].astype(np.float64) / 255.0)).mean()
    )
    assert 205 <= smoke_max_alpha <= 230 and 25.0 <= smoke_add_energy <= 36.0, (
        f"MenuFog smoke energy/alpha out of range: max_alpha={smoke_max_alpha}, add_energy={smoke_add_energy:.2f}"
    )

    sf_lbm = list(UnityPy.load((obb_data / LIGHTBEAM_MAT_GUID).read_bytes()).files.values())[0]
    lbm_tt = sf_lbm.objects[1].read_typetree()
    lbm_sh_ext = sf_lbm.externals[int(lbm_tt["m_Shader"]["m_FileID"]) - 1].path.replace("archive:/", "").split("/")[-1]
    assert lbm_sh_ext == SA4_CONTAINER and int(lbm_tt["m_Shader"]["m_PathID"]) == SA4_PARTICLE_ADD_SHADER_PID

    sf_lbt = list(UnityPy.load((obb_data / LIGHTBEAM_TEX_GUID).read_bytes()).files.values())[0]
    lbt_tt = sf_lbt.objects[1].read_typetree()
    assert (
        int(lbt_tt["m_TextureFormat"]) == int(TextureFormat.RGBA32)
        and int(lbt_tt["m_Width"]) == 64
        and int(lbt_tt["m_Height"]) == 64
        and lbt_tt["m_MipMap"] is False
        and lbt_tt["m_IsReadable"] is False
    )
    lb_rgba = ecs.decode_unity_tex2d_rgba_topdown(lbt_tt)
    lb_hsv = ecs.measure_forbidden_hsv_and_bg(lb_rgba)
    assert lb_hsv["purple_magenta_ratio"] == 0.0 and lb_hsv["cyan_neon_ratio"] == 0.0, (
        f"Forbidden HSV in Lightbeam texture: {lb_hsv}"
    )
    # Horizontal (`U`-axis, `m_StretchParticles=3`) left -> right attenuation, variance, peak alpha & clean core RGB checks
    lb_left_alpha = float(lb_rgba[:, :32, 3].mean())
    lb_right_alpha = float(lb_rgba[:, 32:, 3].mean())
    assert lb_left_alpha > 3.0 * lb_right_alpha, (
        f"Lightbeam horizontal left->right decay invalid: left={lb_left_alpha:.2f}, right={lb_right_alpha:.2f}!"
    )
    yy_lb, xx_lb = np.mgrid[0 : lb_rgba.shape[0], 0 : lb_rgba.shape[1]].astype(np.float64)
    w_lb = lb_rgba[..., 3].astype(np.float64)
    w_lb_sum = float(w_lb.sum())
    assert w_lb_sum > 0.0, "Lightbeam texture is completely transparent!"
    lb_mx = float((xx_lb * w_lb).sum() / w_lb_sum)
    lb_my = float((yy_lb * w_lb).sum() / w_lb_sum)
    lb_x_var = float((((xx_lb - lb_mx) ** 2) * w_lb).sum() / w_lb_sum)
    lb_y_var = float((((yy_lb - lb_my) ** 2) * w_lb).sum() / w_lb_sum)
    assert lb_x_var >= 130.0 and lb_y_var <= 45.0 and lb_x_var > 3.5 * lb_y_var, (
        f"Lightbeam coordinate variance invalid: x_var={lb_x_var:.2f}, y_var={lb_y_var:.2f}!"
    )
    assert (
        int(lb_rgba[:4, :, 3].max()) == 0
        and int(lb_rgba[-4:, :, 3].max()) == 0
        and int(lb_rgba[:, -2:, 3].max()) == 0
    ), "Lightbeam violated top/bottom 4px or right 2px zero-alpha border!"
    lb_max_alpha = int(lb_rgba[..., 3].max())
    assert 220 <= lb_max_alpha <= 255, f"Lightbeam max alpha out of [220, 255]: {lb_max_alpha}!"
    lb_core_mask = lb_rgba[..., 3] >= 180
    assert int(lb_core_mask.sum()) > 0, "Lightbeam missing bright core (alpha >= 180)!"
    lb_core_rgb = lb_rgba[lb_core_mask][:, :3].astype(np.float64).mean(axis=0)
    assert bool(np.all(lb_core_rgb >= 240.0)), (
        f"Lightbeam core RGB grey-choked (< 240.0): {lb_core_rgb.tolist()}!"
    )

    # 5. Verify `PathSwitcher` Prefabs & `sa7:48` `Arrow2` (`>= 10:1` Contrast, `0%` Neon Green)
    up_filled_nodes, _ = _build_unity4_firstpass_nodes(DEFAULT_APK)
    for sw_guid, exp_rgba, exp_spid in (
        (SWITCHER_SPRITE_VALUE_GUID, SWITCHER_PASSIVE_RGBA, 253),
        (SWITCHER_SPRITE_MINIMAP_VALUE_GUID, SWITCHER_PASSIVE_RGBA, 452),
        (SWITCHER_SPRITE_VALUE_CHECKED_GUID, SWITCHER_ACTIVE_RGBA, 253),
        (SWITCHER_SPRITE_MINIMAP_VALUE_CHECKED_GUID, SWITCHER_ACTIVE_RGBA, 452),
    ):
        sf_sw = list(UnityPy.load((obb_data / sw_guid).read_bytes()).files.values())[0]
        rb_sw = bytes(sf_sw.objects[3].get_raw_data())
        _, _, _, _, spid_sw, _ = struct.unpack_from("<6i", rb_sw, 0)
        assert spid_sw == exp_spid, f"Switcher {sw_guid}:3 m_Script.m_PathID={spid_sw} != {exp_spid}"
        mc = sf_sw.objects[3].read_typetree(up_filled_nodes)["mColor"]
        for ci, ck in enumerate(("r", "g", "b", "a")):
            assert abs(float(mc[ck]) - exp_rgba[ci]) < 2e-3, f"Switcher {sw_guid} mColor mismatch: {mc}"
        # Zero neon green check
        assert not (float(mc["g"]) > 0.90 and float(mc["b"]) < 0.20), f"Neon green remained on {sw_guid}: {mc}"

    sf7 = list(UnityPy.load((obb_data / SA7_CONTAINER).read_bytes()).files.values())[0]
    sa7_tt = sf7.objects[SA7_INGAME_TEX_PID].read_typetree()
    assert (
        int(sa7_tt["m_TextureFormat"]) == int(TextureFormat.RGBA32)
        and sa7_tt["m_MipMap"] is False
        and sa7_tt["m_IsReadable"] is False
    )
    sa7_rgba = ecs.decode_unity_tex2d_rgba_topdown(sa7_tt)

    ax, ay, aw, ah = ARROW2_RECT_XYWH
    arrow2 = sa7_rgba[ay : ay + ah, ax : ax + aw]
    arrow2_hsv = ecs.measure_forbidden_hsv_and_bg(arrow2)
    assert arrow2_hsv["purple_magenta_ratio"] == 0.0 and arrow2_hsv["cyan_neon_ratio"] == 0.0, (
        f"Forbidden HSV in Arrow2 sprite rect of sharedassets7.assets:48: {arrow2_hsv}"
    )

    # When Faz 2 / Faz 4 merged `sa7:48` is active (non-Arrow2 sprites differ from vanilla), verify 0% forbidden HSV sheet-wide too
    van_sa7_sf = list(UnityPy.load(_read_vanilla_bytes(vanilla, "OBB", SA7_CONTAINER)).files.values())[0]
    van_sa7_48 = ecs.decode_unity_tex2d_rgba_topdown(van_sa7_sf.objects[SA7_INGAME_TEX_PID].read_typetree())
    non_arrow2_mask = np.ones(sa7_rgba.shape[:2], dtype=bool)
    non_arrow2_mask[ay : ay + ah, ax : ax + aw] = False
    if not np.array_equal(sa7_rgba[non_arrow2_mask], van_sa7_48[non_arrow2_mask]):
        sa7_hsv = ecs.measure_forbidden_hsv_and_bg(sa7_rgba)
        assert sa7_hsv["purple_magenta_ratio"] == 0.0 and sa7_hsv["cyan_neon_ratio"] == 0.0, (
            f"Forbidden HSV in merged sharedassets7.assets:48 (ingame): {sa7_hsv}"
        )

    a_pos = arrow2[..., 3] > 0
    assert bool(np.all(arrow2[a_pos, :3] <= arrow2[a_pos, 3:4])), "Arrow2 violated PMA (RGB <= A on A > 0)!"
    neon_green_arrow_px = int(
        ((arrow2[..., 3] > 32) & (arrow2[..., 1] > 180) & (arrow2[..., 0] < 160) & (arrow2[..., 2] < 50)).sum()
    )
    assert neon_green_arrow_px == 0, f"Arrow2 still has {neon_green_arrow_px} neon green pixels!"

    # Measure WCAG contrast of active `Arrow2 * SwitcherSpriteValueChecked` (`#FFF9E0`, a=0.96) over Map 32 road (`#222428`) & fog (`#181A1F`)
    solid_a2 = arrow2[..., 3] >= 240
    dist_a2 = distance_transform_edt(solid_a2)
    core_px = arrow2[dist_a2 >= 6.0][:, :3].astype(np.float32) / 255.0
    rim_px = arrow2[solid_a2 & (dist_a2 <= 1.5)][:, :3].astype(np.float32) / 255.0
    assert len(core_px) >= 5000 and len(rim_px) >= 1000, "Arrow2 contour/core masks unexpected size!"

    core_mean = core_px.mean(axis=0)
    rim_mean = rim_px.mean(axis=0)
    assert float(rim_mean.max()) <= 0.08, f"Arrow2 2px obsidian rim too bright: {rim_mean.tolist()}"

    # Composite active arrow (`mColor = #FFF9E0`, alpha = 0.96) over Map 32 basalt road `#222428`
    road_rgb = hex_to_rgba_f("#222428")[:3]
    fog32_rgb = hex_to_rgba_f("#181A1F")[:3]
    act_alpha = SWITCHER_ACTIVE_RGBA[3]
    act_rgb_over_road = (
        float(core_mean[0]) * SWITCHER_ACTIVE_RGBA[0] * act_alpha + road_rgb[0] * (1.0 - act_alpha),
        float(core_mean[1]) * SWITCHER_ACTIVE_RGBA[1] * act_alpha + road_rgb[1] * (1.0 - act_alpha),
        float(core_mean[2]) * SWITCHER_ACTIVE_RGBA[2] * act_alpha + road_rgb[2] * (1.0 - act_alpha),
    )
    contrast_vs_map32_road = wcag_contrast_rgb_f(act_rgb_over_road, road_rgb)
    contrast_vs_map32_fog = wcag_contrast_rgb_f(act_rgb_over_road, fog32_rgb)
    contrast_vs_rim = wcag_contrast_rgb_f(
        act_rgb_over_road,
        (float(rim_mean[0]), float(rim_mean[1]), float(rim_mean[2])),
    )
    assert contrast_vs_map32_road >= 10.0 and contrast_vs_map32_fog >= 10.0 and contrast_vs_rim >= 10.0, (
        f"Active PathSwitcher Arrow2 contrast < 10:1! road={contrast_vs_map32_road:.2f}, "
        f"fog={contrast_vs_map32_fog:.2f}, rim={contrast_vs_rim:.2f}"
    )

    # 6. Verify `OBB:level3` (`main.unity`) & `APK:sharedassets0.assets:2` (`500x500`) Eclipse calibration
    loading_screen_ver = verify_level3_and_sa0_loading_screen_eclipse(obb_data, apk_data, vanilla)

    return {
        "status": "PASS",
        "build_settings_46_scenes_verified": True,
        "scene_13_map6_reverse_order_verified": levels[13],
        "scene_14_map5_reverse_order_verified": levels[14],
        "level6_campaign_points_verified": len(l6_point_names),
        "level6_transforms_0_drift_count": l6_transforms_checked,
        "level6_meshes_0_drift_count": l6_meshes_checked,
        "battle_scenes_verified_count": len(BATTLE_SCENE_SPECS),
        "battle_transforms_0_drift_count": total_battle_transforms_checked,
        "battle_meshes_0_drift_count": total_battle_meshes_checked,
        "max_transform_coordinate_deviation": 0.0,
        "protected_gameplay_objects_byte_identical": protected_gameplay_counts,
        "map32_path_switcher_junctions_verified": map32_switcher_count,
        "level_info_forbidden_hsv_count": forbidden_hsv_scene_count,
        "all_36_scenes_render_settings_m_fog_false": True,
        "sa4_3_menufog_shader_sa4_17_locked": True,
        "sa4_15_smoke_rgba32_32x32_verified": True,
        "menufog_smoke_metrics": {
            "max_rgba": [int(x) for x in smoke_rgba.max(axis=(0, 1))],
            "mean_additive_energy": round(smoke_add_energy, 2),
            "forbidden_hsv": smoke_hsv,
        },
        "lightbeam_rgba32_64x64_verified": True,
        "lightbeam_metrics": {
            "x_var": round(lb_x_var, 2),
            "y_var": round(lb_y_var, 2),
            "x_over_y_var_ratio": round(lb_x_var / lb_y_var, 2),
            "left_half_alpha_mean": round(lb_left_alpha, 2),
            "right_half_alpha_mean": round(lb_right_alpha, 2),
            "left_over_right_alpha_ratio": round(lb_left_alpha / lb_right_alpha, 2),
            "max_alpha": lb_max_alpha,
            "core_rgb_mean": [round(float(c), 2) for c in lb_core_rgb],
            "forbidden_hsv": lb_hsv,
        },
        "arrow2_active_wcag_contrast_vs_map32_road": round(contrast_vs_map32_road, 2),
        "arrow2_active_wcag_contrast_vs_map32_fog": round(contrast_vs_map32_fog, 2),
        "arrow2_active_wcag_contrast_vs_obsidian_rim": round(contrast_vs_rim, 2),
        "loading_screen_level3_and_sa0": loading_screen_ver,
    }


# =============================================================================
# 6. Isolated Self-Test Harness (`/tmp/r2_uzm2_test/`, Auto-Cleaned, Zero `_build` Touch!)
# =============================================================================

def run_self_test(test_root: Path = Path("/tmp/r2_uzm2_test")) -> dict[str, Any]:
    """Run full end-to-end UZM-B / R2-UZM-2 `level3` + `sa0:2` + 36-scene atmosphere + prefab +
    idempotency self-test inside `/tmp/r2_uzm2_test/` and clean up `/tmp/r2_uzm2_test/` in `finally`.
    """
    test_root = Path(test_root)
    if test_root.exists():
        shutil.rmtree(test_root)

    vanilla = VanillaArchiveReader()
    try:
        # Mode 0: Dedicated standalone `level3` + `sharedassets0.assets` copy test & Pass-2 idempotency
        iso_obb = test_root / "standalone_l3_sa0" / "obb" / "assets" / "bin" / "Data"
        iso_apk = test_root / "standalone_l3_sa0" / "apk" / "assets" / "bin" / "Data"
        iso_obb.mkdir(parents=True, exist_ok=True)
        iso_apk.mkdir(parents=True, exist_ok=True)
        (iso_obb / LOADING_SCENE_STREAM).write_bytes(_read_vanilla_bytes(vanilla, "OBB", LOADING_SCENE_STREAM))
        (iso_apk / SA0_CONTAINER).write_bytes(_read_vanilla_bytes(vanilla, "APK", SA0_CONTAINER))

        ls_rep1 = apply_level3_and_sa0_loading_screen_eclipse(iso_obb, iso_apk, vanilla)
        l3_b1 = (iso_obb / LOADING_SCENE_STREAM).read_bytes()
        sa0_b1 = (iso_apk / SA0_CONTAINER).read_bytes()
        ls_rep2 = apply_level3_and_sa0_loading_screen_eclipse(iso_obb, iso_apk, vanilla)
        assert l3_b1 == (iso_obb / LOADING_SCENE_STREAM).read_bytes(), "level3 failed Pass-2 byte idempotency!"
        assert sa0_b1 == (iso_apk / SA0_CONTAINER).read_bytes(), "sharedassets0.assets failed Pass-2 byte idempotency!"

        # Mode A: Seed `sharedassets7.assets` from `_build/obb_merged` (proves 100% non-destructive
        # coexistence with Faz 2 HUD & Faz 4 UZM-C trebuchet sprites!)
        tmp_obb = test_root / "obb_merged" / "assets" / "bin" / "Data"
        tmp_apk = test_root / "apk_data" / "assets" / "bin" / "Data"
        tmp_obb.mkdir(parents=True, exist_ok=True)
        tmp_apk.mkdir(parents=True, exist_ok=True)

        live_merged_sa7 = REPO_ROOT / "_build" / "obb_merged" / "assets" / "bin" / "Data" / SA7_CONTAINER
        if live_merged_sa7.is_file():
            shutil.copy2(live_merged_sa7, tmp_obb / SA7_CONTAINER)
        (tmp_apk / "mainData").write_bytes(_read_vanilla_bytes(vanilla, "APK", "mainData"))
        (tmp_apk / SA0_CONTAINER).write_bytes(_read_vanilla_bytes(vanilla, "APK", SA0_CONTAINER))

        # Pass 1: Apply via `apply_scene_atmosphere_and_menupoints`
        rep1 = apply_scene_atmosphere_and_menupoints(tmp_obb, tmp_apk, vanilla)
        snap_obb1 = {p.name: p.read_bytes() for p in sorted(tmp_obb.iterdir()) if p.is_file()}
        snap_apk1 = {p.name: p.read_bytes() for p in sorted(tmp_apk.iterdir()) if p.is_file()}

        # Pass 2: Re-apply on already-patched live containers -> prove 100% byte-for-byte idempotency!
        rep2 = apply_scene_atmosphere_and_menupoints(tmp_obb, tmp_apk, vanilla)
        snap_obb2 = {p.name: p.read_bytes() for p in sorted(tmp_obb.iterdir()) if p.is_file()}
        snap_apk2 = {p.name: p.read_bytes() for p in sorted(tmp_apk.iterdir()) if p.is_file()}
        idempotent_obb = sum(1 for k in snap_obb1 if snap_obb1[k] == snap_obb2[k])
        idempotent_apk = sum(1 for k in snap_apk1 if snap_apk1[k] == snap_apk2[k])
        assert idempotent_obb == len(snap_obb1), (
            f"OBB idempotency failure: only {idempotent_obb}/{len(snap_obb1)} containers byte-identical on Pass 2!"
        )
        assert idempotent_apk == len(snap_apk1), (
            f"APK idempotency failure: only {idempotent_apk}/{len(snap_apk1)} containers byte-identical on Pass 2!"
        )

        # Mode B: Verify pure-vanilla standalone fallback (no pre-seeded files)
        van_obb = test_root / "vanilla_only" / "assets" / "bin" / "Data"
        van_apk = test_root / "vanilla_apk" / "assets" / "bin" / "Data"
        van_obb.mkdir(parents=True, exist_ok=True)
        van_apk.mkdir(parents=True, exist_ok=True)
        rep_van = apply_faz5_scene_atmosphere_and_prefabs(van_obb, van_apk, vanilla)
        assert rep_van["status"] == "PASS"

        return {
            "self_test": "PASS",
            "test_root_cleaned": True,
            "obb_containers_written": len(snap_obb1),
            "apk_containers_written": len(snap_apk1),
            "idempotent_obb_containers": idempotent_obb,
            "idempotent_apk_containers": idempotent_apk,
            "standalone_level3_sa0_report": ls_rep2,
            "vanilla_standalone_fallback_verified": True,
            "summary": rep2["verification"],
        }
    finally:
        if test_root.exists():
            shutil.rmtree(test_root)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Faz 5 UZM-B / R2-UZM-2 Scene Atmosphere, Loading Screen Eclipse, Lightbeam & PathSwitcher"
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run full isolated self-test in /tmp/r2_uzm2_test/ and clean up",
    )
    parser.add_argument("--obb-dir", type=Path, help="Target OBB root or assets/bin/Data directory (Wave 2)")
    parser.add_argument("--apk-dir", type=Path, help="Target APK root or assets/bin/Data directory (Wave 2)")
    args = parser.parse_args()

    if args.self_test:
        res = run_self_test()
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return

    if not args.obb_dir or not args.apk_dir:
        parser.error("Specify `--self-test` (Wave 1) or both `--obb-dir` and `--apk-dir` (Wave 2).")

    vanilla = VanillaArchiveReader()
    res = apply_faz5_scene_atmosphere_and_prefabs(args.obb_dir, args.apk_dir, vanilla)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
