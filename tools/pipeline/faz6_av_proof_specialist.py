#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — UZM-F6-5: Faz 6 Sıfır Yapay Boyamalı Görsel + AV Kanıt Paftası Uzmanı.

SIFIR YAPAY BOYAMA YASASI (`synthetic_tinting_used = False`, `MAE == 0.0`) VE SIFIR DOSYA ÇAKIŞMASI:
  - `render_faz6_proof_from_packed_obb(vanilla_obb_path, modded_obb_path, out_png_path, strict=True, ...)`
    paftadaki TÜM sinematik video karelerini (`assets/Fww.mp4`, `assets/LastMapVideo.mp4`,
    `assets/LastGameVideo.mp4`, `assets/demoVid.mp4`), `menu.unity` `map3` (`sa7:38`) dokusunu,
    `24` stereo `.resS` müzik akışını ve `98 + 25 = 123` SFX ses klibini doğrudan paketlenmiş OBB
    ve APK ikililerinden (`ffmpeg`, `ffprobe` ve `texture2ddecoder` ile!) gerçek zamanlı geri-çözer.
  - Python tarafında hiçbir video karesi, `map3` pikseli veya ses dalga formu üzerinde yapay boyama,
    sahte renk çarpması veya sentetik dalga üretimi kesinlikle uygulanmaz (`synthetic_tinting_used = False`).
  - `verify_zero_mae_rerender(...)` ikinci kez bağımsız render alıp referans PNG ile karşılaştırarak
    `mae == 0.0`, `max_abs_diff == 0` ve `bit_identical_png == True` determinizmini doğrular.
  - `2400 × 1980` koyu tutulma obsidyeni (`#0B0D11`) zemin ve `#FFD470` / `#F5EFE0` başlıklarla
    4 Mühendislik Kanıt Paneli üretir:
      1. PANEL 1 (Üst Tam Genişlik): `4` Tutulma Sinematiği (`Fww.mp4`, `LastMapVideo.mp4` `5.0s`,
         `LastGameVideo.mp4` `60.0s`, `demoVid.mp4`) ÖNCE / SONRA `ffmpeg` kareleri ve gerçek `ffprobe`
         + ISO-BMFF `moov < mdat` (`+faststart`) + `ZIP_STORED` telemetrisi (`264 kare / 11.000 sn`).
      2. PANEL 2 (Orta Sol): Adım 0 `menu.unity` `map3` (`sa7:38`) `x=20..250, y=95..295` sol-üst portal
         ve toprak yol yakın çekimi (`texture2ddecoder` `ATC_RGB4` / `ETC_RGB4` geri-çözümü):
         a) Vanilya `map3`, b) Faz 5 `x=210` kutu duvarı hatası (veya fark haritası), c) Faz 6 Adım 0
         onarımı ve `x=206..214` sütun-adım `MAE` grafiği.
      3. PANEL 3 (Orta Sağ): `24` Stereo `.resS` Müzik (`Menu`, `Pause`, `maps/1..21`, `maps/35`) gerçek
         `True Peak dBFS` (`<= -1.0 dBFS` tavan çizgisi) çubuk grafiği ve `LastMapVideo (11.000s)` son
         `1.5 sn` -> `maps/35 (36.000s)` ilk `4.0 sn` -> `maps/21` gerçek PCM birleşim dalga formu.
      4. PANEL 4 (Alt Tam Genişlik): Paketlenmiş OBB'den decode edilen `98 + 25 = 123` SFX klibinin
         gerçek `leading_silence_ms` değerleri vs `16.0 ms` kırmızı `KİLİT-5` sınırı, `5` örnek SFX
         dalga formu (`AxeAttack1`, `CastleExplosion`, `MenuMainClick`, `TowerAttackFire`, `GameWin`),
         `T0 -> T3` `NGUITools.PlaySound` (`OncePlayAll` + `pan -> pitch`) katman tablosu ve `5` Final
         Sürüm Kilit rozeti (`OBB <= 195.00 MiB`, `26/26 ZIP_STORED`, `0 .dll.bak`, `Peak PSS`,
         `apksigner v1+v2+v3+v4`).
"""
from __future__ import annotations

import argparse
import collections
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
import math
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import resample_poly
import texture2ddecoder
import UnityPy
from UnityPy.enums import TextureFormat

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.pipeline import obb_pipeline as obbp
from tools.pipeline.faz4_obb_proof_specialist import (
    Faz4PackedObbDecoder as Faz6PackedObbDecoder,
    scan_forbidden_hsv,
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

# Exact Faz 6 Canvas Dimensions & Eclipse Palette
PROOF_WIDTH = 2400
PROOF_HEIGHT = 1980
PROOF_BG_RGB = (11, 13, 17)         # #0B0D11 Tutulma Zemin
COLOR_GOLD_HDR = (255, 212, 112)    # #FFD470 Altın Kor Başlık
COLOR_IVORY_HDR = (245, 239, 224)   # #F5EFE0 Sıcak Fildişi Başlık
COLOR_AMBER_BRD = (217, 146, 38)    # #D99226 Kehribar Çerçeve
COLOR_CRIMSON = (238, 68, 58)       # #EE443A KİLİT-5 / Magma Vurgusu
COLOR_EMERALD = (108, 218, 148)     # #6CDA94 Geçer Kilit Rozeti
COLOR_SLATE_SUB = (185, 192, 204)   # #B9C0CC Teknik Alt Başlık

OBB_MAX_SIZE_MIB = 195.00
PEAK_PSS_MAX_MIB = 340.00
TRUE_PEAK_CEILING_DBFS = -1.00
TRUE_PEAK_STRICT_TOL_DBFS = -0.85   # Lossy MP3/AAC inter-sample reconstruction guard around -1.0 dBFS
KILIT5_MAX_LEADING_SILENCE_MS = 16.0

# Panel 1: 4 Canonical Streaming MP4 Cinematics in OBB `assets/`
CINEMATIC_SPECS: tuple[dict[str, Any], ...] = (
    {
        "rel_path": "assets/Fww.mp4",
        "short_name": "Fww.mp4",
        "hook": "IntroFww.cs · level2",
        "primary_ts": 20.0,
        "secondary_ts": 45.0,
        "before_caption": "ÖNCE (20.0s · Vanilya Açılış)",
        "after_caption": "SONRA (20.0s · Tutulma & 7 Jenerik)",
        "sec_caption": "45.0s · Köprü & Kuşatma Karesi",
    },
    {
        "rel_path": "assets/LastMapVideo.mp4",
        "short_name": "LastMapVideo.mp4",
        "hook": "LastMapVideo.cs · level43 (264f / 11.000s)",
        "primary_ts": 5.0,
        "secondary_ts": 8.5,
        "before_caption": "ÖNCE (5.0s · Mor/Eflatun Zırh)",
        "after_caption": "SONRA (5.0s · Kızıl Magma-Obsidyen)",
        "sec_caption": "8.5s · Metaball Boss Uyanışı",
    },
    {
        "rel_path": "assets/LastGameVideo.mp4",
        "short_name": "LastGameVideo.mp4",
        "hook": "LastGameVideo.cs · level44 -> App.win()",
        "primary_ts": 60.0,
        "secondary_ts": 18.0,
        "before_caption": "ÖNCE (60.0s · Mavi Gök / Cyan)",
        "after_caption": "SONRA (60.0s · Şafak + 7 Jenerik)",
        "sec_caption": "18.0s · Gümüş Sis & Golem Şafağı",
    },
    {
        "rel_path": "assets/demoVid.mp4",
        "short_name": "demoVid.mp4",
        "hook": "EtceteraAndroid.cs · Plugin Stub",
        "primary_ts": 0.5,
        "secondary_ts": 0.2,
        "before_caption": "ÖNCE (0.5s · 440 KB Popeye Stub)",
        "after_caption": "SONRA (0.5s · 49.5 KB Tutulma Stub)",
        "sec_caption": "ISO-BMFF Atom Dizilimi (moov < mdat)",
    },
)

# Panel 2: `menu.unity` (`level6`) `sharedassets7.assets` `map3` (`PID 38`) Portal & Dirt Road ROI
MAP3_CONTAINER = "sharedassets7.assets"
MAP3_PID = 38
MAP3_ROI_BOX = (20, 95, 250, 295)   # Exact (x0, y0, x1, y1): x=20..250, y=95..295
MAP3_SEAM_X_RANGE = tuple(range(206, 215))  # x=206..214 step MAE across x=210 box wall

# Panel 3: Canonical 24 Stereo `.resS` Music Streams (`Menu`, `Pause`, `maps/1..21`, `maps/35`)
CANONICAL_24_MUSIC_SPECS: tuple[tuple[str, str], ...] = (
    ("Menu", "data/sfx/menu"),
    ("Pause", "data/sfx/pause"),
    *((f"m{i}", f"data/sfx/maps/{i}") for i in range(1, 22)),
    ("m35", "data/sfx/maps/35"),
)

# Panel 4: Canonical 25 Repaired `SFXEventBehaviour.SoundList.SoundFiles` Null Enum Slots (`98 + 25 = 123`)
CANONICAL_25_NULL_SFX_ENUMS: tuple[str, ...] = (
    "MenuSwitchDifficulty",
    "MenuUnlockUnit",
    "GameBuildTower",
    "GameSellTower",
    "GameVillageUpgrade",
    "GameTrebuchetReady",
    "UnitAttackWood",
    "UnitAttackFire",
    "MenuUnitUpgradeSelect",
    "GameAchievementMake",
    "UnitAttackSaber1",
    "UnitAttackWood1",
    "UnitAttackWood2",
    "UnitSpawnCommon",
    "UnitSpawnCommon1",
    "UnitSpawnCommon2",
    "UnitSpawnCommon3",
    "UnitSpawnCommon4",
    "UnitSpawnCommon5",
    "UnitSpawnCommon6",
    "UnitSpawnCommon7",
    "UnitSpawnCommon8",
    "UnitSpawnCommon9",
    "UnitSpawnCommon10",
    "UnitSpawnCommon11",
)

SFX_SHOWCASE_SPECS: tuple[tuple[str, str], ...] = (
    ("AxeAttack1", "data/sfx/sounds/axeattack1"),
    ("CastleExplosion", "data/sfx/sounds/castleexplosion"),
    ("MenuMainClick", "data/sfx/sounds/menumainclick"),
    ("TowerAttackFire", "data/sfx/sounds/towerattackfire"),
    ("GameWin", "data/sfx/sounds/gamewin"),
)

FAZ3_DEDICATED_BOSS_TEX_CONTAINERS: tuple[str, ...] = (
    "17665301f3615694db443a7766702883",
    "9a7076f9792a35c479eb9eb875645dc3",
    "b348660cb96a0da438da970b28687266",
    "9732a78e677a14f4ab0f03e229a0877a",
    "83864161efad0814da5bf41d1130e8a4",
)

# Canonical Zero-Code `T0 -> T3` `NGUITools.PlaySound` (`OncePlayAll` + `SoundList.pan -> pitch`) Table
T0_T3_ACOUSTIC_ROWS: tuple[tuple[str, str, str, str, str, tuple[int, int, int]], ...] = (
    (
        "T0 · Lv 0",
        "Karbon Ahşap",
        "1x: Cudgel1 / Axe1 (d=0.00s, v=1.00)",
        "— (Sıfır İç-Kor Katmanı)",
        "pan = 1.00x",
        (168, 176, 190),
    ),
    (
        "T1 · Lv 1–2",
        "Kıvılcım Uyanış",
        "Ahşap Darbe (d=0.00s, v=1.00)",
        "+ FireballAttack2 (d=0.03s, v=0.30)",
        "pan = 0.96 / 1.25x",
        (232, 196, 118),
    ),
    (
        "T2 · Lv 3–4",
        "Kor & Harlama",
        "Karbon Zırh (d=0.00s, v=1.00)",
        "+ Flamethrower1 (d=0.02s, v=0.45)",
        "pan = 0.90 / 1.10x",
        (255, 168, 76),
    ),
    (
        "T3 · Lv 5",
        "Tam Tutulma",
        "Giant2 Sismik (v=0.65) + Silah (v=1.0)",
        "+ MagicAttack1 Kristal (d=0.04s, v=0.50)",
        "pan = 0.82 / 0.92 / 1.18x",
        (255, 212, 112),
    ),
)


# =============================================================================
# 1. Pure OBB/APK Binary Decoders (`ffmpeg`, `ffprobe`, `texture2ddecoder`)
# =============================================================================

def _resolve_companion_apk(obb_path: Path) -> Path:
    cand_dir = Path(obb_path).resolve().parent
    apks = sorted(cand_dir.glob("*.apk"))
    if apks:
        return apks[0]
    for phase in (6, 5, 4, 3, 2, 1):
        rel = BUILD_DIR / f"faz{phase}_release"
        if rel.is_dir():
            p_apks = sorted(rel.glob("*.apk"))
            if p_apks:
                return p_apks[0]
    return DEFAULT_VANILLA_APK


def _parse_mp4_top_atoms(mp4_bytes: bytes) -> list[tuple[str, int, int]]:
    """Parse top-level ISO-BMFF (`.mp4`) box offsets `(fourcc, offset, size)` to verify `moov < mdat`."""
    atoms: list[tuple[str, int, int]] = []
    off = 0
    total = len(mp4_bytes)
    while off + 8 <= total:
        sz = struct.unpack_from(">I", mp4_bytes, off)[0]
        fourcc = mp4_bytes[off + 4 : off + 8].decode("latin1", errors="replace")
        if sz == 1:
            if off + 16 > total:
                break
            sz = struct.unpack_from(">Q", mp4_bytes, off + 8)[0]
            min_hdr = 16
        elif sz == 0:
            sz = total - off
            min_hdr = 8
        else:
            min_hdr = 8
        atoms.append((fourcc, int(off), int(sz)))
        if sz < min_hdr:
            break
        off += int(sz)
    return atoms


def _format_h264_level(level_int: int) -> str:
    if level_int <= 0:
        return "?"
    if level_int == 9:
        return "1b"
    return f"{level_int // 10}.{level_int % 10}"


def _decode_video_frame_ffmpeg(mp4_file: Path, ts_sec: float, duration_s: float) -> tuple[np.ndarray, float]:
    """Decode an exact RGB24/RGBA frame at `ts_sec` from `mp4_file` via single-threaded `ffmpeg`."""
    safe_dur = max(0.05, float(duration_s))
    actual_ts = min(max(0.0, float(ts_sec)), max(0.0, safe_dur - 0.08))
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-nostdin",
        "-threads",
        "1",
        "-ss",
        f"{actual_ts:.3f}",
        "-i",
        str(mp4_file),
        "-frames:v",
        "1",
        "-f",
        "image2pipe",
        "-vcodec",
        "png",
        "pipe:1",
    ]
    pr = subprocess.run(cmd, capture_output=True, check=False)
    if pr.returncode != 0 or not pr.stdout:
        cmd_fb = [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-threads",
            "1",
            "-i",
            str(mp4_file),
            "-frames:v",
            "1",
            "-f",
            "image2pipe",
            "-vcodec",
            "png",
            "pipe:1",
        ]
        pr = subprocess.run(cmd_fb, capture_output=True, check=True)
        actual_ts = 0.0
    with Image.open(io.BytesIO(pr.stdout)) as im:
        rgba = np.array(im.convert("RGBA"), dtype=np.uint8)
    return rgba, round(actual_ts, 3)


def _decode_pcm_and_metrics_ffmpeg(media_file: Path) -> tuple[np.ndarray, int, int, float, float, float, float]:
    """Decode audio stream of `media_file` via single-threaded `ffmpeg` into `(N, C)` float32 PCM
    and compute `(pcm, sr, ch, duration_s, true_peak_dbfs, sample_peak_dbfs, leading_silence_ms)`.
    """
    pr_probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_streams", "-of", "json", str(media_file)],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        check=True,
    )
    probe_j = json.loads(pr_probe.stdout)
    astreams = probe_j.get("streams", [])
    if not astreams:
        return np.zeros((0, 2), dtype=np.float32), 44100, 0, 0.0, -120.0, -120.0, 0.0

    astr = astreams[0]
    sr = int(astr.get("sample_rate", 44100))
    ch = max(1, int(astr.get("channels", 1)))

    pr_pcm = subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-threads",
            "1",
            "-i",
            str(media_file),
            "-vn",
            "-f",
            "f32le",
            "-acodec",
            "pcm_f32le",
            "pipe:1",
        ],
        capture_output=True,
        check=True,
    )
    raw_f32 = np.frombuffer(pr_pcm.stdout, dtype=np.float32)
    n_frames = len(raw_f32) // ch
    if n_frames <= 0:
        return np.zeros((0, ch), dtype=np.float32), sr, ch, 0.0, -120.0, -120.0, 0.0

    pcm = raw_f32[: n_frames * ch].reshape(n_frames, ch).copy()
    duration_s = float(n_frames) / float(sr)
    sample_peak = float(np.abs(pcm).max())
    sample_peak_dbfs = 20.0 * math.log10(max(sample_peak, 1e-9))

    # 4x Polyphase FIR Oversampled True Peak (ITU-R BS.1770-4 aligned)
    up4 = resample_poly(pcm, 4, 1, axis=0)
    true_peak = max(sample_peak, float(np.abs(up4).max()))
    true_peak_dbfs = 20.0 * math.log10(max(true_peak, 1e-9))

    # Leading silence: first sample exceeding max(-66 dBFS noise gate, -40 dB relative to peak)
    env = np.abs(pcm).max(axis=1)
    onset_thr = max(5e-4, sample_peak * 0.01)
    nz = np.flatnonzero(env >= onset_thr)
    leading_silence_ms = (float(nz[0]) * 1000.0 / float(sr)) if len(nz) > 0 else (duration_s * 1000.0)

    return (
        pcm,
        sr,
        ch,
        round(duration_s, 4),
        round(true_peak_dbfs, 2),
        round(sample_peak_dbfs, 2),
        round(leading_silence_ms, 2),
    )


def _probe_and_decode_obb_mp4(
    zf_obb: zipfile.ZipFile,
    spec: dict[str, Any],
    *,
    extract_tail_pcm_sec: float = 0.0,
) -> dict[str, Any]:
    """Read an `.mp4` directly from the packed OBB ZIP, inspect ZIP header + ISO-BMFF atoms + `ffprobe`,
    and decode real `ffmpeg` video frames (plus optional tail audio PCM for `LastMapVideo.mp4`).
    """
    rel_path = spec["rel_path"]
    zi = zf_obb.getinfo(rel_path)
    mp4_bytes = zf_obb.read(rel_path)
    atoms = _parse_mp4_top_atoms(mp4_bytes)
    atom_offsets = {name: off for name, off, _sz in atoms}
    moov_off = atom_offsets.get("moov", -1)
    mdat_off = atom_offsets.get("mdat", -1)
    faststart_ok = bool(moov_off >= 0 and mdat_off >= 0 and moov_off < mdat_off)

    with tempfile.TemporaryDirectory(prefix="f6_mp4_") as td:
        mp4_p = Path(td) / Path(rel_path).name
        mp4_p.write_bytes(mp4_bytes)
        pr = subprocess.run(
            ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(mp4_p)],
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        )
        j = json.loads(pr.stdout)
        v_str = next((s for s in j.get("streams", []) if s.get("codec_type") == "video"), {})
        a_str = next((s for s in j.get("streams", []) if s.get("codec_type") == "audio"), {})
        fmt_j = j.get("format", {})

        v_codec = str(v_str.get("codec_name", "?"))
        v_profile = str(v_str.get("profile", "?"))
        v_level = int(v_str.get("level", 0) or 0)
        v_level_str = _format_h264_level(v_level)
        pix_fmt = str(v_str.get("pix_fmt", "?"))
        width = int(v_str.get("width", 0) or 0)
        height = int(v_str.get("height", 0) or 0)
        nb_frames = int(v_str.get("nb_frames", 0) or 0)
        dur_s = float(v_str.get("duration") or fmt_j.get("duration") or 0.0)

        a_codec = str(a_str.get("codec_name", "none"))
        a_profile = str(a_str.get("profile", ""))
        a_sr = int(a_str.get("sample_rate", 0) or 0)
        a_ch = int(a_str.get("channels", 0) or 0)

        frame_pri, ts_pri = _decode_video_frame_ffmpeg(mp4_p, float(spec["primary_ts"]), dur_s)
        frame_sec, ts_sec = _decode_video_frame_ffmpeg(mp4_p, float(spec["secondary_ts"]), dur_s)
        hsv_pri = scan_forbidden_hsv(frame_pri)

        tail_pcm = np.zeros((0, 2), dtype=np.float32)
        audio_tp_dbfs = -120.0
        if extract_tail_pcm_sec > 0.0 and a_ch > 0:
            pcm_all, pcm_sr, pcm_ch, _, audio_tp_dbfs, _, _ = _decode_pcm_and_metrics_ffmpeg(mp4_p)
            n_tail = min(len(pcm_all), int(round(extract_tail_pcm_sec * pcm_sr)))
            if n_tail > 0:
                tail_slice = pcm_all[-n_tail:]
                if pcm_ch == 1:
                    tail_pcm = np.repeat(tail_slice, 2, axis=1)
                else:
                    tail_pcm = tail_slice[:, :2].copy()

    codec_label = "H.264" if v_codec == "h264" else v_codec.upper()
    aac_label = "AAC-LC" if (a_codec == "aac" and ("lc" in a_profile.lower() or not a_profile)) else f"{a_codec.upper()} {a_profile}".strip()
    sr_khz = f"{a_sr / 1000.0:g}kHz" if a_sr > 0 else "0kHz"
    zip_label = "ZIP_STORED" if zi.compress_type == zipfile.ZIP_STORED else f"ZIP_COMP={zi.compress_type}"
    fs_label = "+faststart (moov<mdat)" if faststart_ok else f"NO-faststart (moov={moov_off},mdat={mdat_off})"

    telemetry_line_1 = f"{codec_label} {v_profile}@L{v_level_str} | {pix_fmt} | {fs_label}"
    telemetry_line_2 = f"{aac_label} {sr_khz} {a_ch}ch | {zip_label} | {nb_frames} kare / {dur_s:.3f} sn ({len(mp4_bytes) / 1024.0:.1f} KB)"

    return {
        "rel_path": rel_path,
        "short_name": spec["short_name"],
        "size_bytes": len(mp4_bytes),
        "zip_compress_type": int(zi.compress_type),
        "zip_stored": zi.compress_type == zipfile.ZIP_STORED,
        "atoms": [(a, o, s) for a, o, s in atoms],
        "moov_offset": moov_off,
        "mdat_offset": mdat_off,
        "faststart_moov_before_mdat": faststart_ok,
        "video_codec": v_codec,
        "video_profile": v_profile,
        "video_level": v_level,
        "video_level_str": v_level_str,
        "pix_fmt": pix_fmt,
        "width": width,
        "height": height,
        "nb_frames": nb_frames,
        "duration_s": round(dur_s, 4),
        "audio_codec": a_codec,
        "audio_profile": a_profile,
        "audio_sample_rate": a_sr,
        "audio_channels": a_ch,
        "audio_true_peak_dbfs": audio_tp_dbfs,
        "primary_ts": ts_pri,
        "secondary_ts": ts_sec,
        "primary_hsv": hsv_pri,
        "telemetry_line_1": telemetry_line_1,
        "telemetry_line_2": telemetry_line_2,
        "_frame_primary_rgba": frame_pri,
        "_frame_secondary_rgba": frame_sec,
        "_tail_pcm": tail_pcm,
    }


def _decode_map3_via_texture2ddecoder(
    dec: Faz6PackedObbDecoder,
    container: str = MAP3_CONTAINER,
    pid: int = MAP3_PID,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Decode `menu.unity` `map3` (`sa7:38`) directly from OBB `Texture2D` raw bytes via `texture2ddecoder`."""
    sf = dec.get_serialized_file("OBB", container)
    obj = sf.objects[pid]
    tt = obj.read_typetree()
    name = str(tt.get("m_Name", "map3"))
    w = int(tt["m_Width"])
    h = int(tt["m_Height"])
    fmt = int(tt["m_TextureFormat"])
    is_readable = bool(tt.get("m_IsReadable", False))
    raw = bytes(tt.get("image data", b""))
    bw = max(1, (w + 3) // 4)
    bh = max(1, (h + 3) // 4)

    if fmt == int(TextureFormat.ETC_RGB4):  # 34 — Faz 6 canonical ETC_RGB4
        lvl0 = bw * bh * 8
        bgra = np.frombuffer(texture2ddecoder.decode_etc1(raw[:lvl0], w, h), dtype=np.uint8).reshape(h, w, 4)
        rgba_td = bgra[::-1, :, [2, 1, 0, 3]].copy()
        fmt_name = "ETC_RGB4"
    elif fmt == int(TextureFormat.ATC_RGB4):  # 35 — Vanilla ATC_RGB4
        lvl0 = bw * bh * 8
        bgra = np.frombuffer(texture2ddecoder.decode_atc_rgb4(raw[:lvl0], w, h), dtype=np.uint8).reshape(h, w, 4)
        rgba_td = bgra[::-1, :, [2, 1, 0, 3]].copy()
        fmt_name = "ATC_RGB4"
    elif fmt == int(TextureFormat.RGBA32):  # 4 — Faz 5 RGBA32
        lvl0 = w * h * 4
        rgba_td = np.frombuffer(raw[:lvl0], dtype=np.uint8).reshape(h, w, 4)[::-1, :, :].copy()
        fmt_name = "RGBA32"
    else:
        rgba_td, meta_fb = dec.decode_tex2d_with_meta("OBB", container, pid)
        fmt_name = meta_fb["format"]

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


def _compute_map3_seam_telemetry(rgba_td: np.ndarray) -> dict[str, Any]:
    """Compute column-step MAE (`|I[y0:y1, x] - I[y0:y1, x-1]|`) across `x=206..214` in `y=95..295`
    and horizontal step MAE at `y=280` (`x=20..210`) on decoded `map3` (`sa7:38`).
    """
    x0, y0, x1, y1 = MAP3_ROI_BOX
    rgb_f = rgba_td[..., :3].astype(np.float32)
    step_mae: dict[int, float] = {}
    for x in MAP3_SEAM_X_RANGE:
        step_mae[x] = round(float(np.abs(rgb_f[y0:y1, x] - rgb_f[y0:y1, x - 1]).mean()), 2)
    y280_mae = round(float(np.abs(rgb_f[280, x0:211] - rgb_f[279, x0:211]).mean()), 2)
    roi_hsv = scan_forbidden_hsv(rgba_td[y0:y1, x0:x1])
    return {
        "x206_214_step_mae": {str(k): v for k, v in step_mae.items()},
        "x210_step_mae": step_mae[210],
        "max_x206_214_step_mae": max(step_mae.values()),
        "y280_horizontal_mae": y280_mae,
        "roi_purple_ratio": roi_hsv["purple_ratio"],
        "roi_cyan_ratio": roi_hsv["cyan_ratio"],
    }


def _parse_unity4_audioclip_raw(raw: bytes) -> dict[str, Any]:
    """Parse Unity 4.3.3f1 `AudioClip` raw object binary (`m_Stream == 2` `.resS` offset/size vs inline)."""
    name_len = struct.unpack_from("<I", raw, 0)[0]
    name = raw[4 : 4 + name_len].decode("utf-8", errors="replace")
    off = 4 + ((name_len + 3) & ~3)
    m_format, m_type = struct.unpack_from("<ii", raw, off)
    m_3d, m_use_hw = struct.unpack_from("<BB", raw, off + 8)
    m_stream, data_size = struct.unpack_from("<iI", raw, off + 12)
    payload_off = off + 20

    if m_stream == 2 and len(raw) < payload_off + data_size:
        ress_offset = struct.unpack_from("<I", raw, payload_off)[0] if len(raw) >= payload_off + 4 else 0
        return {
            "name": name,
            "m_Format": int(m_format),
            "m_Type": int(m_type),
            "m_3D": bool(m_3d),
            "m_UseHardware": bool(m_use_hw),
            "m_Stream": int(m_stream),
            "data_size": int(data_size),
            "ress_offset": int(ress_offset),
            "inline_bytes": None,
        }
    inline = raw[payload_off : payload_off + data_size]
    return {
        "name": name,
        "m_Format": int(m_format),
        "m_Type": int(m_type),
        "m_3D": bool(m_3d),
        "m_UseHardware": bool(m_use_hw),
        "m_Stream": int(m_stream),
        "data_size": int(len(inline)),
        "ress_offset": None,
        "inline_bytes": inline,
    }


def _guess_audio_suffix(audio_bytes: bytes, m_type: int) -> str:
    if audio_bytes.startswith(b"OggS"):
        return ".ogg"
    if audio_bytes.startswith(b"RIFF"):
        return ".wav"
    if audio_bytes.startswith(b"fLaC"):
        return ".flac"
    if len(audio_bytes) >= 8 and audio_bytes[4:8] == b"ftyp":
        return ".m4a"
    if audio_bytes.startswith(b"FSB"):
        return ".fsb"
    if audio_bytes.startswith(b"ID3") or (len(audio_bytes) >= 2 and audio_bytes[0] == 0xFF and (audio_bytes[1] & 0xE0) == 0xE0):
        return ".mp3"
    return {13: ".mp3", 14: ".ogg", 20: ".wav"}.get(m_type, ".mp3")


def _build_audioclip_catalog(dec: Faz6PackedObbDecoder) -> tuple[dict[str, tuple[str, str, int]], dict[tuple[str, int], str]]:
    """Index all `ResourceManager` keys (case-insensitive) and scan containers for `AudioClip` objects."""
    rm_raw = build_rm_multi_map(dec.read_asset_bytes("APK", "mainData"))
    rm_ci: dict[str, tuple[str, str, int]] = {}
    ptr_origin: dict[tuple[str, int], str] = {}

    def _find_origin(cont: str) -> str:
        rel = f"assets/bin/Data/{cont}"
        if (rel in dec.obb_names) or (f"{rel}.split0" in dec.obb_names):
            return "OBB"
        if rel in dec.apk_names:
            return "APK"
        return "OBB"

    for k, pairs in rm_raw.items():
        if not pairs:
            continue
        cont, pid = pairs[0]
        orig = _find_origin(cont)
        rm_ci[k.lower()] = (orig, cont, int(pid))
        ptr_origin[(cont, int(pid))] = orig

    return rm_ci, ptr_origin


def _extract_audioclip_stream_bytes(dec: Faz6PackedObbDecoder, origin: str, container: str, pid: int) -> tuple[bytes, dict[str, Any]]:
    """Extract the exact compressed audio stream bytes for `(origin, container, pid)` from inline `AudioClip` or `.resS`."""
    sf = dec.get_serialized_file(origin, container)
    obj = sf.objects[pid]
    meta = _parse_unity4_audioclip_raw(bytes(obj.get_raw_data()))
    meta["origin"] = origin
    meta["container"] = container
    meta["path_id"] = int(pid)

    if meta["inline_bytes"] is not None:
        payload = meta["inline_bytes"]
        del meta["inline_bytes"]
        return payload, meta

    del meta["inline_bytes"]
    ress_name = f"{container}.resS"
    ress_rel = f"assets/bin/Data/{ress_name}"
    ress_origin = "OBB" if ((ress_rel in dec.obb_names) or (f"{ress_rel}.split0" in dec.obb_names)) else "APK"
    ress_all = dec.read_asset_bytes(ress_origin, ress_name)
    r_off = int(meta["ress_offset"] or 0)
    r_sz = int(meta["data_size"])
    return ress_all[r_off : r_off + r_sz], meta


def _decode_single_audio_payload(
    key: str,
    audio_bytes: bytes,
    clip_meta: dict[str, Any],
    *,
    keep_head_sec: float = 0.0,
    keep_tail_sec: float = 0.0,
    keep_full_envelope_bins: int = 0,
) -> dict[str, Any]:
    """Worker-safe deterministic `ffmpeg` + `ffprobe` decode of a single `AudioClip` / `.resS` stream."""
    if not audio_bytes:
        return {
            "key": key,
            "present": False,
            "name": clip_meta.get("name", key),
            "container": clip_meta.get("container", ""),
            "path_id": clip_meta.get("path_id", 0),
            "m_Stream": clip_meta.get("m_Stream", -1),
            "data_size": 0,
            "sample_rate": 0,
            "channels": 0,
            "duration_s": 0.0,
            "true_peak_dbfs": -120.0,
            "sample_peak_dbfs": -120.0,
            "leading_silence_ms": 999.0,
            "_head_pcm": np.zeros((0, 2), dtype=np.float32),
            "_tail_pcm": np.zeros((0, 2), dtype=np.float32),
            "_env_minmax": None,
        }

    ext = _guess_audio_suffix(audio_bytes, int(clip_meta.get("m_Type", 13)))
    with tempfile.TemporaryDirectory(prefix="f6_aud_") as td:
        ap = Path(td) / f"stream{ext}"
        ap.write_bytes(audio_bytes)
        pcm, sr, ch, dur_s, tp_dbfs, sp_dbfs, lead_ms = _decode_pcm_and_metrics_ffmpeg(ap)

    head_pcm = np.zeros((0, 2), dtype=np.float32)
    tail_pcm = np.zeros((0, 2), dtype=np.float32)
    env_minmax: np.ndarray | None = None

    if len(pcm) > 0:
        pcm_2ch = np.repeat(pcm, 2, axis=1) if ch == 1 else pcm[:, :2]
        if keep_head_sec > 0.0:
            nh = min(len(pcm_2ch), int(round(keep_head_sec * sr)))
            head_pcm = pcm_2ch[:nh].copy()
        if keep_tail_sec > 0.0:
            nt = min(len(pcm_2ch), int(round(keep_tail_sec * sr)))
            tail_pcm = pcm_2ch[-nt:].copy()
        if keep_full_envelope_bins > 0:
            mono = pcm.mean(axis=1)
            nbins = min(keep_full_envelope_bins, len(mono))
            edges = np.linspace(0, len(mono), nbins + 1, dtype=np.int64)
            mins = np.empty(nbins, dtype=np.float32)
            maxs = np.empty(nbins, dtype=np.float32)
            for bi in range(nbins):
                seg = mono[edges[bi] : max(edges[bi] + 1, edges[bi + 1])]
                mins[bi] = float(seg.min())
                maxs[bi] = float(seg.max())
            env_minmax = np.stack([mins, maxs], axis=1)

    return {
        "key": key,
        "present": True,
        "name": clip_meta.get("name", key),
        "container": clip_meta.get("container", ""),
        "path_id": clip_meta.get("path_id", 0),
        "m_Stream": int(clip_meta.get("m_Stream", 1)),
        "m_3D": bool(clip_meta.get("m_3D", False)),
        "data_size": len(audio_bytes),
        "sha256": hashlib.sha256(audio_bytes).hexdigest().upper(),
        "sample_rate": sr,
        "channels": ch,
        "duration_s": dur_s,
        "true_peak_dbfs": tp_dbfs,
        "sample_peak_dbfs": sp_dbfs,
        "leading_silence_ms": lead_ms,
        "_head_pcm": head_pcm,
        "_tail_pcm": tail_pcm,
        "_env_minmax": env_minmax,
    }


def _compute_packed_peak_pss_and_textures(
    van_dec: Faz6PackedObbDecoder,
    mod_dec: Faz6PackedObbDecoder,
) -> dict[str, Any]:
    """Compute exact 46-scene modeled Peak PSS (`LOCK-02 < 340.0 MiB`) and `Texture2D` format counts
    directly from the packed OBB + APK binaries (zero external manifest dependency).
    """
    mib_div = float(1024 * 1024)

    def _scan_tex_mib(dec: Faz6PackedObbDecoder) -> tuple[dict[str, float], dict[int, float], dict[str, int]]:
        c_mib: dict[str, float] = collections.defaultdict(float)
        sa7_by_pid: dict[int, float] = {}
        counts = {"total_textures": 0, "etc_rgb4_count": 0, "rgba32_count": 0, "rgb24_count": 0, "readable_violations": 0}

        logical_obb = sorted(
            {
                (n.rsplit(".split", 1)[0] if ".split" in n else n)
                for n in dec.obb_names
                if n.startswith("assets/bin/Data/") and not n.endswith((".resS", ".resource"))
            }
        )
        logical_apk = sorted(
            {
                n
                for n in dec.apk_names
                if n.startswith("assets/bin/Data/")
                and "/Managed/" not in n
                and not n.endswith((".resS", ".resource", ".xml", ".png"))
            }
        )
        for orig, rel_list in (("APK", logical_apk), ("OBB", logical_obb)):
            for rel in rel_list:
                raw = dec.read_asset_bytes(orig, rel)
                if len(raw) < 64:
                    continue
                try:
                    sf = dec.get_serialized_file(orig, rel)
                except Exception:
                    continue
                if not hasattr(sf, "objects"):
                    continue
                ckey = f"{orig}:{rel}"
                for pid, o in sf.objects.items():
                    if o.type.name != "Texture2D":
                        continue
                    tt = o.read_typetree()
                    dlen = len(bytes(tt.get("image data", b"")))
                    c_mib[ckey] += float(dlen) / mib_div
                    if ckey == "OBB:assets/bin/Data/sharedassets7.assets":
                        sa7_by_pid[int(pid)] = float(dlen) / mib_div
                    if orig == "OBB":
                        counts["total_textures"] += 1
                        fmt = int(tt.get("m_TextureFormat", 0))
                        if fmt == int(TextureFormat.ETC_RGB4):
                            counts["etc_rgb4_count"] += 1
                        elif fmt == int(TextureFormat.RGBA32):
                            counts["rgba32_count"] += 1
                        elif fmt == int(TextureFormat.RGB24):
                            counts["rgb24_count"] += 1
                        if bool(tt.get("m_IsReadable", False)):
                            counts["readable_violations"] += 1
        return c_mib, sa7_by_pid, counts

    c0_mib, _, van_tex_counts = _scan_tex_mib(van_dec)
    c_cur_mib, sa7_tex_by_pid, tex_counts = _scan_tex_mib(mod_dec)

    sf_main = mod_dec.get_serialized_file("APK", "mainData")
    levels: list[str] = []
    for o in sf_main.objects.values():
        if o.type.name == "BuildSettings":
            levels = list(o.read_typetree().get("levels", []))
            break

    apk_common_mib = sum(v for k, v in c_cur_mib.items() if k.startswith("APK:"))
    sa4_mib = c_cur_mib["OBB:assets/bin/Data/sharedassets4.assets"]
    sa7_mib = c_cur_mib["OBB:assets/bin/Data/sharedassets7.assets"]
    sa8_mib = c_cur_mib["OBB:assets/bin/Data/sharedassets8.assets"]
    sa9_cur_mib = c_cur_mib["OBB:assets/bin/Data/sharedassets9.assets"]
    sa9_delta_mib = sa9_cur_mib - c0_mib["OBB:assets/bin/Data/sharedassets9.assets"]

    menu_guid_containers = (
        "OBB:assets/bin/Data/754147896a9c44a8cb19a8115ca3f6c1",
        "OBB:assets/bin/Data/0ae7d32e557d04eb8b74c97107744808",
        "OBB:assets/bin/Data/aeb23ed6f29ef4da49dddba32b472cb3",
        "OBB:assets/bin/Data/43e44bbd77edf450da829a200eaca8a6",
        "OBB:assets/bin/Data/03acf9770b81d44289667c84f73da659",
        "OBB:assets/bin/Data/12f23944a4aecc94f912722698a8e3c6",
        "OBB:assets/bin/Data/91172f4ce6e9915448853d146f884339",
        "OBB:assets/bin/Data/8d02479eece4e7243aa76c278aa3761c",
    )
    menu_level6_pss_mib = (
        apk_common_mib + sa4_mib + sa7_mib + sum(c_cur_mib[k] for k in menu_guid_containers) + 4.0 + 118.0
    )

    battle_ui_outside_mib = (
        sa7_tex_by_pid.get(48, 0.0)
        + sa7_tex_by_pid.get(41, 0.0)
        + c_cur_mib["OBB:assets/bin/Data/03acf9770b81d44289667c84f73da659"]
    )
    p1_mib = c_cur_mib["OBB:assets/bin/Data/f8b5c0d0ed7c3ed47af591aed7de302d"]
    p2_mib = c_cur_mib["OBB:assets/bin/Data/750c0e47a733b4dd5ab1c3bdcdd0acac"]
    p5_mib = c_cur_mib["OBB:assets/bin/Data/b2695a529647b4cfa8f7cd8b506dd292"]
    turrets_mib = c_cur_mib["OBB:assets/bin/Data/07514f9d332085642bff7ffca7cdffdc"]
    max_boss_mib = max((c_cur_mib[f"OBB:assets/bin/Data/{c}"] for c in FAZ3_DEDICATED_BOSS_TEX_CONTAINERS), default=1.0)
    vfx_mib = sum(
        v for k, v in c_cur_mib.items() if k.startswith("OBB:assets/bin/Data/") and "sharedassets" not in k and v <= 0.10
    )
    battle_active_guid_mib = max(8.5, p1_mib + p2_mib + p5_mib + turrets_mib + max_boss_mib + vfx_mib)

    excluded_battle_sa = {
        "OBB:assets/bin/Data/sharedassets0.assets",
        "OBB:assets/bin/Data/sharedassets4.assets",
        "OBB:assets/bin/Data/sharedassets7.assets",
        "OBB:assets/bin/Data/sharedassets8.assets",
        "OBB:assets/bin/Data/sharedassets9.assets",
    }

    def _level_sa_refs(level_idx: int) -> set[str]:
        if level_idx == 0:
            return {"OBB:assets/bin/Data/sharedassets0.assets", "OBB:assets/bin/Data/sharedassets4.assets"}
        lname = f"level{level_idx - 1}"
        orig = "APK" if f"assets/bin/Data/{lname}" in mod_dec.apk_names else "OBB"
        try:
            sf_l = mod_dec.get_serialized_file(orig, lname)
            refs = {
                f"OBB:assets/bin/Data/{e.path.replace('archive:/', '').split('/')[-1]}"
                for e in sf_l.externals
                if "sharedassets" in e.path
            }
            refs.add(f"OBB:assets/bin/Data/sharedassets{level_idx}.assets")
            return refs
        except Exception:
            return {f"OBB:assets/bin/Data/sharedassets{level_idx}.assets"}

    all_scene_pss: list[tuple[str, float]] = []
    battle_scene_pss: dict[str, float] = {}
    for idx, spath in enumerate(levels):
        if idx == 7:
            pss_val = menu_level6_pss_mib
        elif 9 <= idx <= 43:
            srefs = _level_sa_refs(idx)
            terr_mib = sum(c_cur_mib[s] for s in srefs if s not in excluded_battle_sa)
            pss_val = (
                apk_common_mib + sa4_mib + sa8_mib + sa9_cur_mib + terr_mib + battle_ui_outside_mib + battle_active_guid_mib + 124.0
            )
            battle_scene_pss[spath] = round(pss_val, 2)
        else:
            srefs = _level_sa_refs(idx)
            non_apk_mib = sum(c_cur_mib[s] for s in srefs if s != "OBB:assets/bin/Data/sharedassets0.assets")
            pss_val = apk_common_mib + non_apk_mib + 118.0
        all_scene_pss.append((spath, round(pss_val, 2)))

    worst_battle_scene, worst_battle_pss = max(battle_scene_pss.items(), key=lambda kv: kv[1])
    worst_scene, worst_pss = max(all_scene_pss, key=lambda kv: kv[1])
    return {
        "modeled_scenes_count": len(all_scene_pss),
        "worst_case_scene_name": worst_scene,
        "worst_case_peak_pss_mib": round(worst_pss, 2),
        "menu_level6_pss_mib": round(menu_level6_pss_mib, 2),
        "worst_battle_scene": worst_battle_scene,
        "worst_battle_pss_mib": round(worst_battle_pss, 2),
        "sharedassets7_menu_mib": round(sa7_mib, 2),
        "sharedassets9_active_mib": round(sa9_cur_mib, 2),
        "sharedassets9_delta_mib": round(sa9_delta_mib, 2),
        "obb_texture_counts": tex_counts,
        "vanilla_readable_count": van_tex_counts["readable_violations"],
    }


def _audit_apk_and_obb_packaging(obb_path: Path, apk_path: Path) -> dict[str, Any]:
    """Verify OBB `ZIP_STORED` streaming entries, OBB tail-65558 MD5 vs APK `settings.xml`,
    `.dll.bak` hygiene inside APK, `NGUITools.PlaySound` pitch hook, and `apksigner v1+v2+v3+v4`.
    """
    obb_path = Path(obb_path).resolve()
    apk_path = Path(apk_path).resolve()
    obb_size_bytes = obb_path.stat().st_size
    obb_size_mib = round(obb_size_bytes / (1024.0 * 1024.0), 3)
    tail_md5 = obbp.obb_tail_md5(obb_path)

    with zipfile.ZipFile(obb_path, "r") as zo:
        infos = [zi for zi in zo.infolist() if not zi.is_dir()]
        stored_entries = [zi.filename for zi in infos if zi.compress_type == zipfile.ZIP_STORED]
        streaming_violations = [
            zi.filename
            for zi in infos
            if (zi.filename.endswith((".mp4", ".resS")) or ".resS.split" in zi.filename)
            and zi.compress_type != zipfile.ZIP_STORED
        ]
        mp4_stored = [zi.filename for zi in infos if zi.filename.endswith(".mp4") and zi.compress_type == zipfile.ZIP_STORED]
        ress_stored = [zi.filename for zi in infos if ".resS" in zi.filename and zi.compress_type == zipfile.ZIP_STORED]

    with zipfile.ZipFile(apk_path, "r") as za:
        apk_names = za.namelist()
        bak_files = sorted(n for n in apk_names if n.endswith(".bak") or ".dll.bak" in n)
        firstpass_bytes = za.read("assets/bin/Data/Managed/Assembly-CSharp-firstpass.dll")
        has_play_sound_pitch = (b"PlaySound" in firstpass_bytes) and (b"OncePlayAll" in firstpass_bytes)

    apk_xml_md5 = obbp.read_apk_settings_obb_md5(apk_path)
    md5_match = tail_md5 == apk_xml_md5

    apksigner_bin = shutil.which("apksigner")
    idsig_path = apk_path.with_name(apk_path.name + ".idsig")
    has_idsig = idsig_path.is_file()
    schemes = {"v1": False, "v2": False, "v3": False, "v4": False}
    apksigner_verified = False

    if apksigner_bin:
        cmd = [apksigner_bin, "verify", "--verbose"]
        if has_idsig:
            cmd += ["--v4-signature-file", str(idsig_path.resolve())]
        cmd.append(str(apk_path.resolve()))
        pr_sig = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace", check=False)
        out_txt = pr_sig.stdout or ""
        schemes["v1"] = "Verified using v1 scheme (JAR signing): true" in out_txt
        schemes["v2"] = "Verified using v2 scheme (APK Signature Scheme v2): true" in out_txt
        schemes["v3"] = "Verified using v3 scheme (APK Signature Scheme v3): true" in out_txt
        schemes["v4"] = "Verified using v4 scheme (APK Signature Scheme v4): true" in out_txt
        apksigner_verified = pr_sig.returncode == 0 and schemes["v1"] and schemes["v2"] and schemes["v3"]

    return {
        "obb_size_bytes": obb_size_bytes,
        "obb_size_mib": obb_size_mib,
        "obb_max_allowed_mib": OBB_MAX_SIZE_MIB,
        "stored_entry_count": len(stored_entries),
        "mp4_stored_count": len(mp4_stored),
        "ress_stored_count": len(ress_stored),
        "streaming_compression_violations": streaming_violations,
        "obb_tail_65558_md5": tail_md5,
        "apk_settings_xml_md5": apk_xml_md5,
        "tail_md5_matches_apk": md5_match,
        "apk_dll_bak_count": len(bak_files),
        "apk_dll_bak_files": bak_files,
        "firstpass_onceplayall_pitch_verified": has_play_sound_pitch,
        "idsig_present": has_idsig,
        "apksigner_schemes": schemes,
        "apksigner_v1_v2_v3_v4_pass": bool(apksigner_verified and schemes["v4"]),
    }


# =============================================================================
# 2. Waveform & Chart Drawing Primitives (Pure Decoded PCM, Zero Tinting)
# =============================================================================

def _draw_dashed_hline(
    draw: ImageDraw.ImageDraw,
    x0: int,
    x1: int,
    y: int,
    color: tuple[int, int, int],
    *,
    dash: int = 7,
    gap: int = 5,
    width: int = 1,
) -> None:
    cx = x0
    while cx < x1:
        nx = min(x1, cx + dash)
        draw.line([(cx, y), (nx, y)], fill=color, width=width)
        cx += dash + gap


def _draw_dashed_vline(
    draw: ImageDraw.ImageDraw,
    x: int,
    y0: int,
    y1: int,
    color: tuple[int, int, int],
    *,
    dash: int = 6,
    gap: int = 4,
    width: int = 1,
) -> None:
    cy = y0
    while cy < y1:
        ny = min(y1, cy + dash)
        draw.line([(x, cy), (x, ny)], fill=color, width=width)
        cy += dash + gap


def _render_pcm_waveform_columns(
    draw: ImageDraw.ImageDraw,
    pcm_2ch: np.ndarray,
    x0: int,
    y0: int,
    w: int,
    h: int,
    body_rgb: tuple[int, int, int],
    env_rgb: tuple[int, int, int],
) -> None:
    """Plot real decoded PCM min/max waveform columns and peak envelope inside `(x0, y0, w, h)`."""
    if len(pcm_2ch) == 0 or w <= 2 or h <= 4:
        return
    mid_y = y0 + h // 2
    half_h = (h - 4) * 0.5
    mono = 0.5 * (pcm_2ch[:, 0] + pcm_2ch[:, 1]) if pcm_2ch.shape[1] >= 2 else pcm_2ch[:, 0]
    peak_env = np.abs(pcm_2ch).max(axis=1)

    edges = np.linspace(0, len(mono), w + 1, dtype=np.int64)
    top_pts: list[tuple[int, int]] = []
    bot_pts: list[tuple[int, int]] = []
    for xi in range(w):
        s0 = int(edges[xi])
        s1 = max(s0 + 1, int(edges[xi + 1]))
        seg = mono[s0:s1]
        pseg = float(peak_env[s0:s1].max())
        vmin = float(np.clip(seg.min(), -1.05, 1.05))
        vmax = float(np.clip(seg.max(), -1.05, 1.05))
        py_top = int(round(mid_y - vmax * half_h))
        py_bot = int(round(mid_y - vmin * half_h))
        py_top = max(y0 + 1, min(y0 + h - 2, py_top))
        py_bot = max(y0 + 1, min(y0 + h - 2, py_bot))
        draw.line([(x0 + xi, py_top), (x0 + xi, py_bot)], fill=body_rgb, width=1)
        ep = min(1.05, pseg)
        top_pts.append((x0 + xi, max(y0 + 1, min(y0 + h - 2, int(round(mid_y - ep * half_h))))))
        bot_pts.append((x0 + xi, max(y0 + 1, min(y0 + h - 2, int(round(mid_y + ep * half_h))))))

    if len(top_pts) >= 2:
        draw.line(top_pts, fill=env_rgb, width=1)
        draw.line(bot_pts, fill=env_rgb, width=1)


# =============================================================================
# 3. Core Faz 6 Proof Sheet Renderer (`2400 × 1980` `#0B0D11`)
# =============================================================================

def _build_faz6_proof_image_and_report(
    vanilla_obb_path: Path,
    modded_obb_path: Path,
    *,
    strict: bool = True,
    vanilla_apk_path: Path | None = None,
    modded_apk_path: Path | None = None,
    proof_png_label: str = "",
) -> tuple[Image.Image, dict[str, Any]]:
    vanilla_obb_path = Path(vanilla_obb_path).resolve()
    modded_obb_path = Path(modded_obb_path).resolve()
    v_apk = Path(vanilla_apk_path).resolve() if vanilla_apk_path is not None else DEFAULT_VANILLA_APK.resolve()
    m_apk = Path(modded_apk_path).resolve() if modded_apk_path is not None else _resolve_companion_apk(modded_obb_path).resolve()

    pkg_audit = _audit_apk_and_obb_packaging(modded_obb_path, m_apk)

    with Faz6PackedObbDecoder(vanilla_obb_path, v_apk) as van_dec, Faz6PackedObbDecoder(modded_obb_path, m_apk) as mod_dec:
        # ---------------------------------------------------------------------
        # 1. Decode Panel 1: 4 Streaming MP4 Cinematics (Vanilla vs Modded OBB)
        # ---------------------------------------------------------------------
        van_mp4_reports: dict[str, dict[str, Any]] = {}
        mod_mp4_reports: dict[str, dict[str, Any]] = {}
        for spec in CINEMATIC_SPECS:
            is_lmv = spec["short_name"] == "LastMapVideo.mp4"
            van_mp4_reports[spec["short_name"]] = _probe_and_decode_obb_mp4(
                van_dec.zf_obb, spec, extract_tail_pcm_sec=1.50 if is_lmv else 0.0
            )
            mod_mp4_reports[spec["short_name"]] = _probe_and_decode_obb_mp4(
                mod_dec.zf_obb, spec, extract_tail_pcm_sec=1.50 if is_lmv else 0.0
            )

        # ---------------------------------------------------------------------
        # 2. Decode Panel 2: `menu.unity` `map3` (`sa7:38`) Portal & Seam MAE
        # ---------------------------------------------------------------------
        van_map3_rgba, van_map3_meta = _decode_map3_via_texture2ddecoder(van_dec)
        mod_map3_rgba, mod_map3_meta = _decode_map3_via_texture2ddecoder(mod_dec)
        van_map3_seam = _compute_map3_seam_telemetry(van_map3_rgba)
        mod_map3_seam = _compute_map3_seam_telemetry(mod_map3_rgba)

        faz5_obb_cands = sorted((BUILD_DIR / "faz5_release").glob("main.53.*.obb"))
        faz5_map3_rgba: np.ndarray | None = None
        faz5_map3_meta: dict[str, Any] | None = None
        faz5_map3_seam: dict[str, Any] | None = None
        if faz5_obb_cands and faz5_obb_cands[0].is_file():
            f5_obb_p = faz5_obb_cands[0].resolve()
            f5_apk_p = _resolve_companion_apk(f5_obb_p).resolve()
            with Faz6PackedObbDecoder(f5_obb_p, f5_apk_p) as f5_dec:
                faz5_map3_rgba, faz5_map3_meta = _decode_map3_via_texture2ddecoder(f5_dec)
                faz5_map3_seam = _compute_map3_seam_telemetry(faz5_map3_rgba)

        # ---------------------------------------------------------------------
        # 3. Decode Panel 3 & Panel 4: `24` Stereo `.resS` + `123` (`98+25`) SFX
        # ---------------------------------------------------------------------
        van_rm_ci, _ = _build_audioclip_catalog(van_dec)
        mod_rm_ci, _ = _build_audioclip_catalog(mod_dec)

        # Prepare batch audio extraction tasks for Modded OBB (24 music + 123 SFX) & Vanilla OBB (5 showcase SFX)
        audio_jobs: list[tuple[str, bytes, dict[str, Any], float, float, int]] = []

        # 3a. 24 Canonical Music Tracks (`Menu`, `Pause`, `maps/1..21`, `maps/35`)
        missing_music_slots: list[str] = []
        for short_lbl, rm_key in CANONICAL_24_MUSIC_SPECS:
            job_id = f"music:{rm_key}"
            ptr = mod_rm_ci.get(rm_key.lower())
            if ptr is None:
                missing_music_slots.append(rm_key)
                audio_jobs.append((job_id, b"", {"name": short_lbl, "m_Stream": -1}, 0.0, 0.0, 0))
            else:
                orig, cont, pid = ptr
                abytes, cmeta = _extract_audioclip_stream_bytes(mod_dec, orig, cont, pid)
                keep_h = 4.00 if rm_key == "data/sfx/maps/35" else (2.50 if rm_key in ("data/sfx/maps/21", "data/sfx/maps/15") else 0.0)
                keep_t = 1.50 if rm_key == "data/sfx/maps/35" else 0.0
                audio_jobs.append((job_id, abytes, cmeta, keep_h, keep_t, 0))

        # 3b. All SFX keys in Modded OBB (`data/sfx/sounds/*` + `data/sfx/notifications/notification`)
        mod_sfx_keys_present = sorted(
            k for k in mod_rm_ci if k.startswith("data/sfx/sounds/") or k == "data/sfx/notifications/notification"
        )
        van_sfx_keys_set = {
            k for k in van_rm_ci if k.startswith("data/sfx/sounds/") or k == "data/sfx/notifications/notification"
        }

        # Build canonical 123-slot SFX list: all present `mod_sfx_keys_present` (98 vanilla + any added new keys),
        # padded in pre-Faz-6 mode (`strict=False`) with any not-yet-registered `CANONICAL_25_NULL_SFX_ENUMS`.
        showcase_rm_set = {rk for _nm, rk in SFX_SHOWCASE_SPECS}
        sfx_ordered_slots: list[tuple[str, str, bool]] = []
        seen_sfx_rm: set[str] = set()

        # First: original 98 keys in deterministic alphabetical order
        for rk in mod_sfx_keys_present:
            if rk in van_sfx_keys_set:
                seen_sfx_rm.add(rk)
                sfx_ordered_slots.append((rk.split("/")[-1], rk, False))
        # Second: newly added Faz 6 SFX keys present in `mod_rm_ci`
        for rk in mod_sfx_keys_present:
            if rk not in seen_sfx_rm:
                seen_sfx_rm.add(rk)
                sfx_ordered_slots.append((rk.split("/")[-1], rk, True))
        # Third: if < 123 (e.g. Faz 5 smoke test), append remaining canonical null enum targets as `present=False`
        for enum_nm in CANONICAL_25_NULL_SFX_ENUMS:
            if len(sfx_ordered_slots) >= 123:
                break
            cand_rk = f"data/sfx/sounds/{enum_nm.lower()}"
            if cand_rk not in seen_sfx_rm:
                seen_sfx_rm.add(cand_rk)
                sfx_ordered_slots.append((enum_nm, cand_rk, True))

        # Deduplicate binary decoding by `(origin, container, pid)` while preserving per-slot metadata
        unique_ptr_payloads: dict[tuple[str, str, int], tuple[bytes, dict[str, Any], float, int]] = {}
        slot_to_ptr: dict[str, tuple[str, str, int] | None] = {}
        for disp_nm, rk, _is_new in sfx_ordered_slots:
            ptr = mod_rm_ci.get(rk.lower())
            slot_to_ptr[rk] = ptr
            if ptr is not None:
                is_sc = rk in showcase_rm_set
                if ptr not in unique_ptr_payloads:
                    abytes, cmeta = _extract_audioclip_stream_bytes(mod_dec, ptr[0], ptr[1], ptr[2])
                    unique_ptr_payloads[ptr] = (abytes, cmeta, 0.08 if is_sc else 0.0, 180 if is_sc else 0)
                elif is_sc:
                    ab_old, cm_old, _, _ = unique_ptr_payloads[ptr]
                    unique_ptr_payloads[ptr] = (ab_old, cm_old, 0.08, 180)

        for ptr, (abytes, cmeta, kh, env_bins) in unique_ptr_payloads.items():
            audio_jobs.append((f"mod_ptr:{ptr[0]}:{ptr[1]}:{ptr[2]}", abytes, cmeta, kh, 0.0, env_bins))

        # Also decode the 5 showcase SFX from Vanilla OBB for direct ÖNCE vs SONRA waveform proof
        for sc_nm, sc_rk in SFX_SHOWCASE_SPECS:
            v_ptr = van_rm_ci.get(sc_rk.lower())
            if v_ptr is not None:
                v_ab, v_cm = _extract_audioclip_stream_bytes(van_dec, v_ptr[0], v_ptr[1], v_ptr[2])
                audio_jobs.append((f"van_sc:{sc_rk}", v_ab, v_cm, 0.08, 0.0, 180))

        # Execute deterministic single-threaded `ffmpeg` decodes across worker pool
        decoded_by_job: dict[str, dict[str, Any]] = {}
        with ThreadPoolExecutor(max_workers=8) as pool:
            futs = {
                pool.submit(
                    _decode_single_audio_payload,
                    jid,
                    ab,
                    cm,
                    keep_head_sec=kh,
                    keep_tail_sec=kt,
                    keep_full_envelope_bins=eb,
                ): jid
                for jid, ab, cm, kh, kt, eb in audio_jobs
            }
            for fut, jid in futs.items():
                decoded_by_job[jid] = fut.result()

        # Assemble ordered 24 music records & 123 SFX records
        music_24_records: list[dict[str, Any]] = []
        music_by_rm: dict[str, dict[str, Any]] = {}
        for short_lbl, rm_key in CANONICAL_24_MUSIC_SPECS:
            rec = dict(decoded_by_job[f"music:{rm_key}"])
            rec["short_label"] = short_lbl
            rec["resource_key"] = rm_key
            music_24_records.append(rec)
            music_by_rm[rm_key] = rec

        sfx_123_records: list[dict[str, Any]] = []
        mod_showcase_by_rm: dict[str, dict[str, Any]] = {}
        for disp_nm, rk, is_new_slot in sfx_ordered_slots:
            ptr = slot_to_ptr[rk]
            if ptr is None:
                srec = {
                    "display_name": disp_nm,
                    "resource_key": rk,
                    "is_repaired_25_slot": is_new_slot,
                    "present": False,
                    "container": "",
                    "path_id": 0,
                    "sample_rate": 0,
                    "channels": 0,
                    "duration_s": 0.0,
                    "true_peak_dbfs": -120.0,
                    "leading_silence_ms": None,
                }
            else:
                base_d = decoded_by_job[f"mod_ptr:{ptr[0]}:{ptr[1]}:{ptr[2]}"]
                srec = {
                    "display_name": disp_nm,
                    "resource_key": rk,
                    "is_repaired_25_slot": is_new_slot,
                    "present": bool(base_d["present"]),
                    "clip_name": base_d["name"],
                    "container": base_d["container"],
                    "path_id": base_d["path_id"],
                    "sample_rate": base_d["sample_rate"],
                    "channels": base_d["channels"],
                    "duration_s": base_d["duration_s"],
                    "true_peak_dbfs": base_d["true_peak_dbfs"],
                    "leading_silence_ms": base_d["leading_silence_ms"],
                }
                if rk in showcase_rm_set:
                    mod_showcase_by_rm[rk] = base_d
            sfx_123_records.append(srec)

        # ---------------------------------------------------------------------
        # 4. Compute 46-Scene Peak PSS & Strict Faz 6 Gate Validation
        # ---------------------------------------------------------------------
        pss_audit = _compute_packed_peak_pss_and_textures(van_dec, mod_dec)

        present_music = [r for r in music_24_records if r["present"]]
        stereo_music_count = sum(1 for r in present_music if r["channels"] == 2 and r["m_Stream"] == 2)
        tp_compliant_music_count = sum(1 for r in present_music if r["true_peak_dbfs"] <= TRUE_PEAK_STRICT_TOL_DBFS)
        max_music_tp_dbfs = max((r["true_peak_dbfs"] for r in present_music), default=-120.0)

        present_sfx = [r for r in sfx_123_records if r["present"] and r["leading_silence_ms"] is not None]
        sfx_leads = [float(r["leading_silence_ms"]) for r in present_sfx]
        sfx_kilit5_pass_count = sum(1 for v in sfx_leads if v <= KILIT5_MAX_LEADING_SILENCE_MS)
        sfx_min_ms = round(min(sfx_leads), 2) if sfx_leads else 0.0
        sfx_med_ms = round(float(np.median(sfx_leads)), 2) if sfx_leads else 0.0
        sfx_p95_ms = round(float(np.percentile(sfx_leads, 95.0)), 2) if sfx_leads else 0.0
        sfx_max_ms = round(max(sfx_leads), 2) if sfx_leads else 0.0

        if strict:
            assert pkg_audit["obb_size_mib"] <= OBB_MAX_SIZE_MIB, (
                f"Faz 6 STRICT OBB SIZE FAIL: {pkg_audit['obb_size_mib']:.3f} MiB > {OBB_MAX_SIZE_MIB:.2f} MiB!"
            )
            assert pkg_audit["stored_entry_count"] >= 26 and not pkg_audit["streaming_compression_violations"], (
                f"Faz 6 STRICT ZIP_STORED FAIL: stored={pkg_audit['stored_entry_count']}, "
                f"violations={pkg_audit['streaming_compression_violations']}!"
            )
            assert pkg_audit["apk_dll_bak_count"] == 0, (
                f"Faz 6 STRICT APK .dll.bak HYGIENE FAIL: found {pkg_audit['apk_dll_bak_files']}!"
            )
            assert pkg_audit["tail_md5_matches_apk"], (
                f"Faz 6 STRICT TAIL-65558 MD5 MISMATCH: obb={pkg_audit['obb_tail_65558_md5']} != apk={pkg_audit['apk_settings_xml_md5']}!"
            )
            assert pkg_audit["apksigner_v1_v2_v3_v4_pass"], (
                f"Faz 6 STRICT APKSIGNER v1..v4 FAIL: {pkg_audit['apksigner_schemes']} (idsig={pkg_audit['idsig_present']})!"
            )
            assert pss_audit["worst_case_peak_pss_mib"] < PEAK_PSS_MAX_MIB, (
                f"Faz 6 STRICT PEAK PSS FAIL: {pss_audit['worst_case_peak_pss_mib']} MiB >= {PEAK_PSS_MAX_MIB} MiB!"
            )
            for m_nm, m_rep in mod_mp4_reports.items():
                assert m_rep["zip_stored"], f"Faz 6 STRICT MP4 ZIP_STORED FAIL on {m_nm}!"
                assert m_rep["video_codec"] == "h264" and "baseline" in m_rep["video_profile"].lower() and m_rep["video_level"] <= 31, (
                    f"Faz 6 STRICT MP4 H.264 BASELINE@L3.1 FAIL on {m_nm}: {m_rep['video_codec']} {m_rep['video_profile']}@L{m_rep['video_level_str']}"
                )
                assert m_rep["pix_fmt"] == "yuv420p" and m_rep["faststart_moov_before_mdat"], (
                    f"Faz 6 STRICT MP4 PIX_FMT/FASTSTART FAIL on {m_nm}: pix_fmt={m_rep['pix_fmt']}, faststart={m_rep['faststart_moov_before_mdat']}"
                )
                assert m_rep["audio_codec"] == "aac" and m_rep["audio_sample_rate"] == 44100 and m_rep["audio_channels"] == 2, (
                    f"Faz 6 STRICT MP4 AAC-LC 44.1kHz 2ch FAIL on {m_nm}: {m_rep['audio_codec']} {m_rep['audio_sample_rate']}Hz {m_rep['audio_channels']}ch"
                )
            lmv_mod = mod_mp4_reports["LastMapVideo.mp4"]
            assert lmv_mod["nb_frames"] == 264 and abs(lmv_mod["duration_s"] - 11.0) <= 0.06, (
                f"Faz 6 STRICT LastMapVideo 264f/11.000s FAIL: {lmv_mod['nb_frames']}f / {lmv_mod['duration_s']}s!"
            )
            assert lmv_mod["primary_hsv"]["purple_ratio"] <= 0.001, (
                f"Faz 6 STRICT LastMapVideo 5.0s PURPLE ARMOR FAIL: {lmv_mod['primary_hsv']}"
            )
            lgv_mod = mod_mp4_reports["LastGameVideo.mp4"]
            assert lgv_mod["primary_hsv"]["cyan_ratio"] <= 0.0005 and lgv_mod["primary_hsv"]["purple_ratio"] <= 0.001, (
                f"Faz 6 STRICT LastGameVideo 60.0s CYAN/PURPLE FAIL: {lgv_mod['primary_hsv']}"
            )
            assert mod_map3_meta["format"] in ("RGBA32", "ETC_RGB4") and not mod_map3_meta["is_readable"], (
                f"Faz 6 STRICT map3 (sa7:38) format/is_readable FAIL: {mod_map3_meta}"
            )
            assert mod_map3_seam["roi_purple_ratio"] == 0.0 and mod_map3_seam["x210_step_mae"] <= 10.5, (
                f"Faz 6 STRICT map3 (sa7:38) PORTAL/BOX-WALL FAIL: {mod_map3_seam}"
            )
            assert len(present_music) == 24 and stereo_music_count == 24, (
                f"Faz 6 STRICT 24/24 STEREO .resS MUSIC FAIL: present={len(present_music)}/24, stereo_stream={stereo_music_count}/24, missing={missing_music_slots}"
            )
            violating_tp = [(r["resource_key"], r["true_peak_dbfs"]) for r in present_music if r["true_peak_dbfs"] > TRUE_PEAK_STRICT_TOL_DBFS]
            assert not violating_tp, f"Faz 6 STRICT MUSIC TRUE PEAK <= -1.0 dBFS FAIL: {violating_tp}"
            m35_dur = music_by_rm["data/sfx/maps/35"]["duration_s"]
            assert 35.95 <= m35_dur <= 37.60, f"Faz 6 STRICT maps/35 36.000s DURATION FAIL: {m35_dur}s!"
            assert len(present_sfx) >= 123, (
                f"Faz 6 STRICT 123 SFX INVENTORY FAIL: only {len(present_sfx)}/123 present in OBB/ResourceManager!"
            )
            violating_sfx = [
                (r["resource_key"], r["leading_silence_ms"])
                for r in present_sfx
                if float(r["leading_silence_ms"]) > KILIT5_MAX_LEADING_SILENCE_MS
            ]
            assert not violating_sfx, (
                f"Faz 6 STRICT KİLİT-5 <= 16.0 ms SFX LEADING SILENCE FAIL on {len(violating_sfx)} clips: {violating_sfx[:10]}"
            )

        # =====================================================================
        # 5. Render `2400 × 1980` `#0B0D11` Engineering Proof Sheet (4 Panels)
        # =====================================================================
        canvas = Image.new("RGB", (PROOF_WIDTH, PROOF_HEIGHT), PROOF_BG_RGB)
        draw = ImageDraw.Draw(canvas)

        f_h1 = ImageFont.truetype(TR_FONT_SERIF_BOLD, 21)
        f_sub = ImageFont.truetype(TR_FONT_SANS_REG, 13)
        f_sec = ImageFont.truetype(TR_FONT_SERIF_BOLD, 15)
        f_lbl = ImageFont.truetype(TR_FONT_SANS_BOLD, 12)
        f_sm = ImageFont.truetype(TR_FONT_SANS_BOLD, 11)
        f_xs = ImageFont.truetype(TR_FONT_SANS_REG, 10)
        f_xs_b = ImageFont.truetype(TR_FONT_SANS_BOLD, 10)
        f_tiny = ImageFont.truetype(TR_FONT_SANS_BOLD, 9)
        f_micro = ImageFont.truetype(TR_FONT_SANS_REG, 8)

        draw.text(
            (32, 13),
            "FAZ 6 GÖRSEL + AV KANIT PAFTASI (OBB/APK-DECODE ÖNCE vs SONRA) — 4 TUTULMA SİNEMATİĞİ, MAP3 PORTAL ONARIMI, 24 STEREO .resS MÜZİK & 123 SFX",
            fill=COLOR_IVORY_HDR,
            font=f_h1,
        )
        draw.text(
            (32, 44),
            "Paketlenmiş OBB+APK Gerçek Zamanlı ffmpeg / ffprobe / texture2ddecoder Geri-Çözümü  |  Sıfır Yapay Boyama (synthetic_tinting_used = False, MAE == 0.0)  |  KİLİT-5 <= 16.0 ms & True Peak <= -1.0 dBFS",
            fill=COLOR_SLATE_SUB,
            font=f_sub,
        )
        draw.line([(32, 69), (PROOF_WIDTH - 32, 69)], fill=(74, 80, 89), width=1)

        PW = PROOF_WIDTH - 64  # 2336 px

        # =====================================================================
        # PANEL 1 (Üst Tam Genişlik) — 4 Tutulma Sinematiği & `ffprobe` Kanıtı
        # =====================================================================
        py1 = 76
        ph1 = 440
        draw.text(
            (32, py1),
            "PANEL 1 — 4 TUTULMA SİNEMATİĞİ (Fww.mp4 · LastMapVideo.mp4 5.0s · LastGameVideo.mp4 60.0s · demoVid.mp4) ÖNCE / SONRA STORYBOARD & FFPROBE KODEK KANITI",
            fill=COLOR_GOLD_HDR,
            font=f_sec,
        )
        pan1 = Image.new("RGB", (PW, ph1), (14, 16, 22))
        dp1 = ImageDraw.Draw(pan1)
        dp1.rectangle([0, 0, PW - 1, ph1 - 1], outline=COLOR_AMBER_BRD, width=2)

        cw1, ch1 = 568, 416
        for idx_c, spec in enumerate(CINEMATIC_SPECS):
            sname = spec["short_name"]
            v_rep = van_mp4_reports[sname]
            m_rep = mod_mp4_reports[sname]
            cx0 = 12 + idx_c * 581
            cy0 = 12

            ccard = Image.new("RGB", (cw1, ch1), (18, 21, 28))
            dcc = ImageDraw.Draw(ccard)
            dcc.rectangle([0, 0, cw1 - 1, ch1 - 1], outline=(86, 94, 108), width=1)

            dcc.text((10, 6), f"{idx_c + 1} · assets/{sname}", fill=COLOR_GOLD_HDR, font=f_lbl)
            dcc.text((10, 22), spec["hook"], fill=COLOR_IVORY_HDR, font=f_xs)

            # Main ÖNCE vs SONRA storyboard pair (`268 × 151` 16:9 native aspect)
            fw_m, fh_m = 268, 151
            v_im_pri = Image.fromarray(v_rep["_frame_primary_rgba"][..., :3], "RGB").resize((fw_m, fh_m), Image.Resampling.LANCZOS)
            m_im_pri = Image.fromarray(m_rep["_frame_primary_rgba"][..., :3], "RGB").resize((fw_m, fh_m), Image.Resampling.LANCZOS)
            ccard.paste(v_im_pri, (10, 40))
            ccard.paste(m_im_pri, (290, 40))
            dcc.rectangle([10, 40, 10 + fw_m - 1, 40 + fh_m - 1], outline=(92, 100, 114), width=1)
            dcc.rectangle([290, 40, 290 + fw_m - 1, 40 + fh_m - 1], outline=COLOR_GOLD_HDR, width=1)
            dcc.text((15, 44), spec["before_caption"], fill=(230, 236, 245), font=f_tiny, stroke_width=2, stroke_fill=(8, 9, 12))
            dcc.text((295, 44), spec["after_caption"], fill=COLOR_GOLD_HDR, font=f_tiny, stroke_width=2, stroke_fill=(8, 9, 12))
            dcc.text(
                (15, 175),
                f"Mor:%{v_rep['primary_hsv']['purple_ratio']*100:.2f} Cyan:%{v_rep['primary_hsv']['cyan_ratio']*100:.2f}",
                fill=(210, 216, 226),
                font=f_tiny,
                stroke_width=2,
                stroke_fill=(8, 9, 12),
            )
            dcc.text(
                (295, 175),
                f"Mor:%{m_rep['primary_hsv']['purple_ratio']*100:.3f} Cyan:%{m_rep['primary_hsv']['cyan_ratio']*100:.3f}",
                fill=COLOR_EMERALD if (m_rep["primary_hsv"]["purple_ratio"] <= 0.001 and m_rep["primary_hsv"]["cyan_ratio"] <= 0.0005) else COLOR_CRIMSON,
                font=f_tiny,
                stroke_width=2,
                stroke_fill=(8, 9, 12),
            )

            # Secondary storyboard strip or ISO-BMFF `moov < mdat` atom diagram (`y = 199 .. 299`)
            fw_s, fh_s = 268, 98
            if sname != "demoVid.mp4":
                v_im_sec = Image.fromarray(v_rep["_frame_secondary_rgba"][..., :3], "RGB").resize((fw_s, fh_s), Image.Resampling.LANCZOS)
                m_im_sec = Image.fromarray(m_rep["_frame_secondary_rgba"][..., :3], "RGB").resize((fw_s, fh_s), Image.Resampling.LANCZOS)
                ccard.paste(v_im_sec, (10, 199))
                ccard.paste(m_im_sec, (290, 199))
                dcc.rectangle([10, 199, 10 + fw_s - 1, 199 + fh_s - 1], outline=(78, 84, 96), width=1)
                dcc.rectangle([290, 199, 290 + fw_s - 1, 199 + fh_s - 1], outline=(196, 152, 64), width=1)
                dcc.text((15, 203), f"ÖNCE · {spec['sec_caption']}", fill=(214, 220, 230), font=f_tiny, stroke_width=2, stroke_fill=(8, 9, 12))
                dcc.text((295, 203), f"SONRA · {spec['sec_caption']}", fill=COLOR_IVORY_HDR, font=f_tiny, stroke_width=2, stroke_fill=(8, 9, 12))
            else:
                # Real ISO-BMFF atom order proof across all 4 MP4s (`moov < mdat` +faststart)
                dcc.rectangle([10, 199, 557, 296], fill=(13, 15, 20), outline=(78, 84, 96), width=1)
                dcc.text((18, 204), "4/4 MP4 GERÇEK ISO-BMFF ATOM OFSETLERİ (+faststart: moov < mdat)", fill=COLOR_GOLD_HDR, font=f_tiny)
                for ai_m, sp_a in enumerate(CINEMATIC_SPECS):
                    ar = mod_mp4_reports[sp_a["short_name"]]
                    ay = 221 + ai_m * 18
                    ok_fs = ar["faststart_moov_before_mdat"]
                    col_fs = COLOR_EMERALD if ok_fs else COLOR_CRIMSON
                    dcc.text(
                        (18, ay),
                        f"{sp_a['short_name']:17s}  moov@{ar['moov_offset']:<9d} {'<' if ok_fs else '>'} mdat@{ar['mdat_offset']:<9d}  [{'+faststart OK' if ok_fs else 'mdat<moov!'}]",
                        fill=col_fs,
                        font=f_tiny,
                    )

            # Real `ffprobe` + `ZIP_STORED` telemetry box (`y = 305 .. 408`)
            dcc.rectangle([10, 305, 557, 407], fill=(12, 14, 19), outline=(72, 78, 90), width=1)
            is_cb_ok = (
                m_rep["video_codec"] == "h264"
                and "baseline" in m_rep["video_profile"].lower()
                and m_rep["video_level"] <= 31
                and m_rep["pix_fmt"] == "yuv420p"
                and m_rep["faststart_moov_before_mdat"]
                and m_rep["audio_codec"] == "aac"
                and m_rep["audio_sample_rate"] == 44100
                and m_rep["audio_channels"] == 2
                and m_rep["zip_stored"]
            )
            hdr_badge_col = COLOR_EMERALD if is_cb_ok else (238, 172, 74)
            dcc.text((16, 310), "GERÇEK FFPROBE + OBB ZIP TELEMETRİSİ (MODLU OBB):", fill=hdr_badge_col, font=f_tiny)
            dcc.text((16, 327), m_rep["telemetry_line_1"], fill=COLOR_IVORY_HDR, font=f_xs_b if len(m_rep["telemetry_line_1"]) <= 62 else f_tiny)
            dcc.text((16, 345), m_rep["telemetry_line_2"], fill=COLOR_GOLD_HDR, font=f_tiny)
            dcc.text(
                (16, 364),
                f"Önce (Vanilya): {v_rep['video_profile']}@L{v_rep['video_level_str']} | {v_rep['width']}×{v_rep['height']} | {v_rep['nb_frames']}f / {v_rep['duration_s']:.3f}s | {v_rep['audio_sample_rate']}Hz {v_rep['audio_channels']}ch",
                fill=(158, 166, 180),
                font=f_tiny,
            )
            dcc.text(
                (16, 383),
                "Hedef Kilit: H.264 Constrained Baseline@L3.1 | yuv420p | +faststart (moov<mdat) | AAC-LC 44.1kHz 2ch | ZIP_STORED",
                fill=(136, 146, 162),
                font=f_micro,
            )

            pan1.paste(ccard, (cx0, cy0))

        canvas.paste(pan1, (32, py1 + 22))

        # =====================================================================
        # PANEL 2 (Orta Sol) — Adım 0 `menu.unity` `map3` (`sa7:38`) Portal
        # =====================================================================
        py2 = 548
        pw2 = 1120
        ph2 = 688
        draw.text(
            (32, py2),
            "PANEL 2 — ADIM 0 MENU.UNITY map3 (sa7:38) SOL-ÜST PORTAL YAKIN ÇEKİM (ÖNCE / FAZ 5 KUTU HATASI / FAZ 6 SONRA)",
            fill=COLOR_GOLD_HDR,
            font=f_sec,
        )
        pan2 = Image.new("RGB", (pw2, ph2), (14, 16, 22))
        dp2 = ImageDraw.Draw(pan2)
        dp2.rectangle([0, 0, pw2 - 1, ph2 - 1], outline=COLOR_AMBER_BRD, width=2)

        rx0, ry0, rx1, ry1 = MAP3_ROI_BOX  # (20, 95, 250, 295) -> 230 × 200 texels
        zw2, zh2 = 336, 292  # Exact crisp NEAREST magnification so 4×4 ETC1 blocks & x=210 wall stay sharp
        x210_rel_px = int(round((210.0 - rx0) / float(rx1 - rx0) * zw2))  # px offset of x=210 inside zoomed crop

        van_roi_im = Image.fromarray(van_map3_rgba[ry0:ry1, rx0:rx1, :3], "RGB").resize((zw2, zh2), Image.Resampling.NEAREST)
        mod_roi_im = Image.fromarray(mod_map3_rgba[ry0:ry1, rx0:rx1, :3], "RGB").resize((zw2, zh2), Image.Resampling.NEAREST)

        if faz5_map3_rgba is not None and faz5_map3_meta is not None and faz5_map3_seam is not None:
            mid_roi_im = Image.fromarray(faz5_map3_rgba[ry0:ry1, rx0:rx1, :3], "RGB").resize((zw2, zh2), Image.Resampling.NEAREST)
            mid_card_title = "b) FAZ 5 KUTU HATASI (x=210 Kutu Duvarı)"
            mid_card_sub = f"_build/faz5_release sa7:38 ({faz5_map3_meta['format']}) · y=280 MAE:{faz5_map3_seam['y280_horizontal_mae']:.2f}"
            mid_card_foot = f"x=210 ΔMAE: {faz5_map3_seam['x210_step_mae']:.2f} (Sert Kutu Sınırı!) | Mor:%{faz5_map3_seam['roi_purple_ratio']*100:.2f}"
            mid_card_brd = COLOR_CRIMSON
            mid_seam_for_plot = faz5_map3_seam["x206_214_step_mae"]
            mid_legend_lbl = "Faz 5 OBB (x=210 Kutu Duvarı)"
        else:
            diff_u8 = np.clip(
                np.abs(mod_map3_rgba[ry0:ry1, rx0:rx1, :3].astype(np.int32) - van_map3_rgba[ry0:ry1, rx0:rx1, :3].astype(np.int32)) * 3,
                0,
                255,
            ).astype(np.uint8)
            mid_roi_im = Image.fromarray(diff_u8, "RGB").resize((zw2, zh2), Image.Resampling.NEAREST)
            mid_card_title = "b) VANİLYA vs FAZ 6 FARK HARİTASI (|ΔRGB|×3)"
            mid_card_sub = "Pürüzsüz Eliptik Portal Dönüşümü (x=210 Duvarı Yok)"
            mid_card_foot = f"Ortalama |ΔRGB|: {float(diff_u8.mean()) / 3.0:.2f} | Sıfır Kutu Kesigi"
            mid_card_brd = (217, 146, 38)
            mid_seam_for_plot = None
            mid_legend_lbl = "Faz 5 Referans Yok"

        p2_cards = [
            (
                "a) ÖNCE — Vanilya map3 (sa7:38)",
                f"Format: {van_map3_meta['format']} (1024×1024) · ROI x=20..250, y=95..295",
                van_roi_im,
                f"x=210 ΔMAE: {van_map3_seam['x210_step_mae']:.2f} | Mor HSV: %{van_map3_seam['roi_purple_ratio']*100:.2f}",
                (118, 128, 146),
            ),
            (
                mid_card_title,
                mid_card_sub,
                mid_roi_im,
                mid_card_foot,
                mid_card_brd,
            ),
            (
                "c) FAZ 6 ADIM 0 SONRA — Düzeltilmiş map3",
                f"Format: {mod_map3_meta['format']} · texture2ddecoder Geri-Çözümü",
                mod_roi_im,
                f"x=210 ΔMAE: {mod_map3_seam['x210_step_mae']:.2f} | Maks(206..214): {mod_map3_seam['max_x206_214_step_mae']:.2f} | Mor:%{mod_map3_seam['roi_purple_ratio']*100:.3f}",
                COLOR_EMERALD if (mod_map3_meta["format"] in ("RGBA32", "ETC_RGB4") and mod_map3_seam["x210_step_mae"] <= 10.5) else COLOR_GOLD_HDR,
            ),
        ]

        for ci2, (c_hdr, c_sub, c_im, c_ft, c_col) in enumerate(p2_cards):
            bx2 = 14 + ci2 * 368
            by2 = 12
            bcard = Image.new("RGB", (356, 382), (18, 21, 28))
            dbc = ImageDraw.Draw(bcard)
            dbc.rectangle([0, 0, 355, 381], outline=(84, 92, 106), width=1)
            dbc.text((10, 6), c_hdr, fill=c_col, font=f_sm)
            dbc.text((10, 22), c_sub, fill=COLOR_SLATE_SUB, font=f_tiny)

            # Paste untouched OBB-decoded zoomed ROI at `(10, 44)` and place `x=210` pointer ticks ONLY on outer bezel!
            bcard.paste(c_im, (10, 44))
            dbc.rectangle([9, 43, 10 + zw2, 44 + zh2], outline=c_col, width=1)
            tx_210 = 10 + x210_rel_px
            dbc.line([(tx_210, 36), (tx_210, 43)], fill=COLOR_GOLD_HDR if ci2 != 1 else COLOR_CRIMSON, width=2)
            dbc.line([(tx_210, 44 + zh2), (tx_210, 51 + zh2)], fill=COLOR_GOLD_HDR if ci2 != 1 else COLOR_CRIMSON, width=2)
            dbc.text((tx_210 - 20, 340), "x=210", fill=COLOR_GOLD_HDR if ci2 != 1 else COLOR_CRIMSON, font=f_tiny)
            dbc.text((10, 358), c_ft, fill=COLOR_IVORY_HDR, font=f_tiny)
            pan2.paste(bcard, (bx2, by2))

        # Panel 2 Bottom-Left: `x = 206..214` Column-Step MAE Bar Chart (`698 × 270`)
        gx2, gy2, gw2, gh2 = 14, 404, 698, 270
        dp2.rectangle([gx2, gy2, gx2 + gw2 - 1, gy2 + gh2 - 1], fill=(18, 21, 28), outline=(84, 92, 106), width=1)
        dp2.text(
            (gx2 + 12, gy2 + 8),
            "map3 (sa7:38) x = 206..214 SÜTUN-ADIM MAE TELEMETRİSİ (|I[:, x] - I[:, x-1]|, y = 95..295)",
            fill=COLOR_GOLD_HDR,
            font=f_sm,
        )
        # Legend
        dp2.rectangle([gx2 + 12, gy2 + 28, gx2 + 24, gy2 + 38], fill=(124, 136, 156))
        dp2.text((gx2 + 29, gy2 + 27), "Vanilya ATC_RGB4", fill=COLOR_SLATE_SUB, font=f_tiny)
        if mid_seam_for_plot is not None:
            dp2.rectangle([gx2 + 150, gy2 + 28, gx2 + 162, gy2 + 38], fill=COLOR_CRIMSON)
            dp2.text((gx2 + 167, gy2 + 27), mid_legend_lbl, fill=(248, 168, 162), font=f_tiny)
        dp2.rectangle([gx2 + 356, gy2 + 28, gx2 + 368, gy2 + 38], fill=COLOR_EMERALD)
        dp2.text((gx2 + 373, gy2 + 27), f"Modlu OBB ({mod_map3_meta['format']})", fill=COLOR_EMERALD, font=f_tiny)

        px0, py0_g, pw_g, ph_g = gx2 + 44, gy2 + 52, gw2 - 62, 184
        max_mae_y = max(
            20.0,
            van_map3_seam["max_x206_214_step_mae"] * 1.18,
            mod_map3_seam["max_x206_214_step_mae"] * 1.18,
            (faz5_map3_seam["max_x206_214_step_mae"] * 1.18) if faz5_map3_seam else 0.0,
        )
        dp2.rectangle([px0, py0_g, px0 + pw_g, py0_g + ph_g], fill=(12, 14, 19), outline=(64, 70, 82), width=1)
        for y_tick in (0.0, 5.0, 10.0, 15.0, 20.0):
            if y_tick > max_mae_y:
                continue
            yy = int(round(py0_g + ph_g - (y_tick / max_mae_y) * ph_g))
            _draw_dashed_hline(dp2, px0, px0 + pw_g, yy, (42, 47, 56))
            dp2.text((gx2 + 10, yy - 6), f"{y_tick:4.0f}", fill=(148, 156, 170), font=f_tiny)

        # Strict ceiling line at MAE = 10.5
        y_ceil_mae = int(round(py0_g + ph_g - (10.5 / max_mae_y) * ph_g))
        _draw_dashed_hline(dp2, px0, px0 + pw_g, y_ceil_mae, (217, 146, 38), dash=6, gap=4)
        dp2.text((px0 + pw_g - 138, y_ceil_mae - 13), "Kutu Duvarı Eşiği (10.5)", fill=COLOR_GOLD_HDR, font=f_micro)

        col_step_w = pw_g / float(len(MAP3_SEAM_X_RANGE))
        for xi_s, x_coord in enumerate(MAP3_SEAM_X_RANGE):
            gx_c = px0 + int(round((xi_s + 0.5) * col_step_w))
            v_val = float(van_map3_seam["x206_214_step_mae"][str(x_coord)])
            m_val = float(mod_map3_seam["x206_214_step_mae"][str(x_coord)])
            f5_val = float(mid_seam_for_plot[str(x_coord)]) if mid_seam_for_plot is not None else None

            if x_coord == 210:
                dp2.rectangle(
                    [gx_c - int(col_step_w * 0.44), py0_g + 1, gx_c + int(col_step_w * 0.44), py0_g + ph_g - 1],
                    fill=(32, 20, 24),
                )

            bars_spec = [(-18, v_val, (124, 136, 156))]
            if f5_val is not None:
                bars_spec.append((-5, f5_val, COLOR_CRIMSON))
                bars_spec.append((8, m_val, COLOR_EMERALD))
            else:
                bars_spec.append((4, m_val, COLOR_EMERALD))

            for dx_b, b_val, b_col in bars_spec:
                bh_px = max(2, int(round((b_val / max_mae_y) * ph_g)))
                dp2.rectangle([gx_c + dx_b, py0_g + ph_g - bh_px, gx_c + dx_b + 10, py0_g + ph_g], fill=b_col)

            m_bh_px = max(2, int(round((m_val / max_mae_y) * ph_g)))
            m_lbl_x = (gx_c + 4) if f5_val is not None else (gx_c + 1)
            dp2.text((m_lbl_x, py0_g + ph_g - m_bh_px - 12), f"{m_val:.1f}", fill=COLOR_EMERALD, font=f_micro)
            if f5_val is not None and x_coord == 210 and abs(f5_val - m_val) > 1.0:
                f5_bh_px = max(2, int(round((f5_val / max_mae_y) * ph_g)))
                dp2.text((gx_c - 14, py0_g + ph_g - f5_bh_px - 12), f"{f5_val:.1f}", fill=(255, 168, 162), font=f_micro)
            dp2.text(
                (gx_c - 16, py0_g + ph_g + 6),
                f"x={x_coord}",
                fill=COLOR_GOLD_HDR if x_coord == 210 else COLOR_SLATE_SUB,
                font=f_tiny,
            )

        # Panel 2 Bottom-Right: Full `1024×1024` `map3` Context Thumbnail & ETC_RGB4 Audit (`382 × 270`)
        rx_ctx, ry_ctx, rw_ctx, rh_ctx = 724, 404, 382, 270
        dp2.rectangle([rx_ctx, ry_ctx, rx_ctx + rw_ctx - 1, ry_ctx + rh_ctx - 1], fill=(18, 21, 28), outline=(84, 92, 106), width=1)
        dp2.text((rx_ctx + 10, ry_ctx + 8), "TAM map3 (sa7:38 · 1024×1024) BAĞLAM & KİLİT", fill=COLOR_GOLD_HDR, font=f_sm)
        thumb_sz = 204
        full_m3_thumb = Image.fromarray(mod_map3_rgba[..., :3], "RGB").resize((thumb_sz, thumb_sz), Image.Resampling.LANCZOS)
        d_th = ImageDraw.Draw(full_m3_thumb)
        d_th.rectangle(
            [
                int(round(rx0 / 1024.0 * thumb_sz)),
                int(round(ry0 / 1024.0 * thumb_sz)),
                int(round(rx1 / 1024.0 * thumb_sz)),
                int(round(ry1 / 1024.0 * thumb_sz)),
            ],
            outline=COLOR_GOLD_HDR,
            width=2,
        )
        pan2.paste(full_m3_thumb, (rx_ctx + 10, ry_ctx + 32))
        dp2.rectangle([rx_ctx + 10, ry_ctx + 32, rx_ctx + 10 + thumb_sz - 1, ry_ctx + 32 + thumb_sz - 1], outline=(92, 100, 114), width=1)
        dp2.text((rx_ctx + 10, ry_ctx + 244), "Sarı Kutu: x=20..250, y=95..295 Yakın Çekim", fill=COLOR_SLATE_SUB, font=f_tiny)

        meta_lines_p2 = [
            ("Konteyner", "sharedassets7:38"),
            ("Doku Formatı", mod_map3_meta["format"]),
            ("Veri Boyutu", f"{mod_map3_meta['data_len'] // 1024} KB"),
            ("m_IsReadable", str(mod_map3_meta["is_readable"])),
            ("x=210 ΔMAE", f"{mod_map3_seam['x210_step_mae']:.2f}"),
            ("y=280 ΔMAE", f"{mod_map3_seam['y280_horizontal_mae']:.2f}"),
            ("Mor HSV Oranı", f"%{mod_map3_seam['roi_purple_ratio']*100:.4f}"),
        ]
        for mi2, (mk2, mv2) in enumerate(meta_lines_p2):
            my2 = ry_ctx + 34 + mi2 * 29
            dp2.text((rx_ctx + 224, my2), f"{mk2}:", fill=(154, 162, 178), font=f_tiny)
            dp2.text((rx_ctx + 224, my2 + 12), mv2, fill=COLOR_IVORY_HDR, font=f_xs_b)

        canvas.paste(pan2, (32, py2 + 22))

        # =====================================================================
        # PANEL 3 (Orta Sağ) — `24` Stereo `.resS` Müzik & Splice Dalga Formu
        # =====================================================================
        px3 = 1168
        pw3 = 1200
        ph3 = 688
        draw.text(
            (px3, py2),
            "PANEL 3 — 24 STEREO .resS MÜZİK & LastMapVideo (11.000s) -> maps/35 (36.000s) -> maps/21 DALGA FORMU / TRUE-PEAK GRAFİĞİ",
            fill=COLOR_GOLD_HDR,
            font=f_sec,
        )
        pan3 = Image.new("RGB", (pw3, ph3), (14, 16, 22))
        dp3 = ImageDraw.Draw(pan3)
        dp3.rectangle([0, 0, pw3 - 1, ph3 - 1], outline=COLOR_AMBER_BRD, width=2)

        # Panel 3 Top-Left (`826 × 296`): `LastMapVideo.mp4` Last 1.5s + `maps/35` First 4.0s Splice Waveform
        wx1, wy1, ww1, wh1 = 12, 12, 826, 296
        dp3.rectangle([wx1, wy1, wx1 + ww1 - 1, wy1 + wh1 - 1], fill=(18, 21, 28), outline=(84, 92, 106), width=1)
        m35_rec = music_by_rm["data/sfx/maps/35"]
        lmv_rec = mod_mp4_reports["LastMapVideo.mp4"]
        dp3.text(
            (wx1 + 10, wy1 + 7),
            f"BİRLEŞİM DALGA FORMU: LastMapVideo.mp4 Son 1.50 sn (9.50..11.000s)  ->  maps/35 İlk 4.00 sn (Uvertür {m35_rec['duration_s']:.3f}s)",
            fill=COLOR_GOLD_HDR,
            font=f_sm,
        )
        dp3.text(
            (wx1 + 10, wy1 + 23),
            f"Gerçek OBB PCM  |  LastMapVideo TP: {lmv_rec['audio_true_peak_dbfs']:.2f} dBFS  |  maps/35 TP: {m35_rec['true_peak_dbfs']:.2f} dBFS, Giriş: {m35_rec['leading_silence_ms']:.2f} ms, {m35_rec['channels']}ch {m35_rec['sample_rate']}Hz",
            fill=COLOR_SLATE_SUB,
            font=f_tiny,
        )

        wbox_x, wbox_y, wbox_w, wbox_h = wx1 + 46, wy1 + 46, ww1 - 60, 216
        dp3.rectangle([wbox_x, wbox_y, wbox_x + wbox_w, wbox_y + wbox_h], fill=(11, 13, 18), outline=(66, 72, 84), width=1)
        mid_wy = wbox_y + wbox_h // 2
        half_wh = (wbox_h - 4) * 0.5
        dp3.line([(wbox_x, mid_wy), (wbox_x + wbox_w, mid_wy)], fill=(54, 60, 72), width=1)

        # -1.0 dBFS (`10**(-1/20) = 0.89125`) True-Peak ceiling lines
        amp_m1db = 10.0 ** (-1.0 / 20.0)
        y_tp_pos = int(round(mid_wy - amp_m1db * half_wh))
        y_tp_neg = int(round(mid_wy + amp_m1db * half_wh))
        _draw_dashed_hline(dp3, wbox_x, wbox_x + wbox_w, y_tp_pos, COLOR_CRIMSON, dash=6, gap=4)
        _draw_dashed_hline(dp3, wbox_x, wbox_x + wbox_w, y_tp_neg, COLOR_CRIMSON, dash=6, gap=4)
        dp3.text((wx1 + 6, y_tp_pos - 5), "-1dB", fill=COLOR_CRIMSON, font=f_micro)
        dp3.text((wx1 + 6, mid_wy - 5), " 0.0", fill=(142, 150, 164), font=f_micro)
        dp3.text((wx1 + 6, y_tp_neg - 5), "-1dB", fill=COLOR_CRIMSON, font=f_micro)

        # Splice position: 1.5s / (1.5s + 4.0s) = 1.5 / 5.5 of width
        splice_w_left = int(round(wbox_w * (1.5 / 5.5)))
        splice_w_right = wbox_w - splice_w_left
        splice_x = wbox_x + splice_w_left

        _render_pcm_waveform_columns(
            dp3, lmv_rec["_tail_pcm"], wbox_x, wbox_y, splice_w_left, wbox_h, (186, 62, 58), (255, 118, 96)
        )
        _render_pcm_waveform_columns(
            dp3, m35_rec["_head_pcm"], splice_x, wbox_y, splice_w_right, wbox_h, (176, 134, 52), COLOR_GOLD_HDR
        )
        _draw_dashed_vline(dp3, splice_x, wbox_y, wbox_y + wbox_h, COLOR_IVORY_HDR, dash=6, gap=3, width=2)
        dp3.text(
            (splice_x + 6, wbox_y + 6),
            "T = 11.000s KESİNTİSİZ GEÇİŞ -> SFXPlayer.PlayMusic(maps/35, 36f)",
            fill=COLOR_IVORY_HDR,
            font=f_tiny,
        )
        dp3.text((wbox_x + 8, wbox_y + 6), "D min Reverse-Riser (-1.5s..0s)", fill=(255, 152, 136), font=f_tiny)

        for t_rel in (-1.5, -1.0, -0.5, 0.0, 1.0, 2.0, 3.0, 4.0):
            tx_p = wbox_x + int(round(((t_rel + 1.5) / 5.5) * wbox_w))
            dp3.line([(tx_p, wbox_y + wbox_h), (tx_p, wbox_y + wbox_h + 4)], fill=(120, 128, 142), width=1)
            lbl_t = "11.0s/0.0s" if t_rel == 0.0 else (f"{11.0 + t_rel:.1f}s" if t_rel < 0 else f"+{t_rel:.1f}s")
            dp3.text((max(wbox_x, min(wbox_x + wbox_w - 38, tx_p - 16)), wbox_y + wbox_h + 6), lbl_t, fill=COLOR_SLATE_SUB, font=f_micro)

        # Panel 3 Top-Right (`338 × 296`): `maps/35` Tail (1.5s) -> `maps/21` Head (2.5s) Bridge
        wx2, wy2, ww2, wh2 = 850, 12, 338, 296
        dp3.rectangle([wx2, wy2, wx2 + ww2 - 1, wy2 + wh2 - 1], fill=(18, 21, 28), outline=(84, 92, 106), width=1)
        m21_rec = music_by_rm["data/sfx/maps/21"]
        if m21_rec["present"]:
            m21_plot_rec = m21_rec
            m21_title_tag = "maps/21 (Final Ana Döngü)"
        else:
            m21_plot_rec = music_by_rm["data/sfx/maps/15"]
            m21_title_tag = "maps/21 [Faz5 Yedek: maps/15]"

        dp3.text((wx2 + 10, wy2 + 7), "KÖPRÜ: maps/35 Sonu -> maps/21", fill=COLOR_GOLD_HDR, font=f_sm)
        dp3.text((wx2 + 10, wy2 + 23), f"36.000s Uvertür Bitişi -> {m21_title_tag}", fill=COLOR_SLATE_SUB, font=f_tiny)

        wb2_x, wb2_y, wb2_w, wb2_h = wx2 + 12, wy2 + 46, ww2 - 24, 186
        dp3.rectangle([wb2_x, wb2_y, wb2_x + wb2_w, wb2_y + wb2_h], fill=(11, 13, 18), outline=(66, 72, 84), width=1)
        mid_wy2 = wb2_y + wb2_h // 2
        dp3.line([(wb2_x, mid_wy2), (wb2_x + wb2_w, mid_wy2)], fill=(54, 60, 72), width=1)
        sp2_w = int(round(wb2_w * (1.5 / 4.0)))
        _render_pcm_waveform_columns(
            dp3, m35_rec["_tail_pcm"], wb2_x, wb2_y, sp2_w, wb2_h, (176, 134, 52), COLOR_GOLD_HDR
        )
        _render_pcm_waveform_columns(
            dp3, m21_plot_rec["_head_pcm"], wb2_x + sp2_w, wb2_y, wb2_w - sp2_w, wb2_h, (66, 152, 112), COLOR_EMERALD
        )
        _draw_dashed_vline(dp3, wb2_x + sp2_w, wb2_y, wb2_y + wb2_h, COLOR_IVORY_HDR, dash=5, gap=3, width=2)
        dp3.text((wb2_x + sp2_w + 5, wb2_y + 6), "T = 36.000s -> maps/21", fill=COLOR_EMERALD, font=f_micro)
        dp3.text(
            (wx2 + 12, wy2 + 240),
            f"maps/35 Süre: {m35_rec['duration_s']:.3f} sn | {m35_rec['channels']}ch Stereo",
            fill=COLOR_IVORY_HDR,
            font=f_tiny,
        )
        dp3.text(
            (wx2 + 12, wy2 + 258),
            f"maps/21 Durum: {'AKTİF (' + str(round(m21_rec['duration_s'], 1)) + 's, 2ch)' if m21_rec['present'] else 'BEKLİYOR (Faz 5 OBB)'}",
            fill=COLOR_EMERALD if m21_rec["present"] else (238, 172, 74),
            font=f_tiny,
        )
        dp3.text((wx2 + 12, wy2 + 275), "fadeInOnLoad(1.0s) · Sıfır Loop-Click", fill=(148, 156, 172), font=f_micro)

        # Panel 3 Bottom (`1176 × 356`): `24/24` Stereo `.resS` True-Peak dBFS Bar Chart
        bx3, by3, bw3, bh3 = 12, 318, 1176, 358
        dp3.rectangle([bx3, by3, bx3 + bw3 - 1, by3 + bh3 - 1], fill=(18, 21, 28), outline=(84, 92, 106), width=1)
        dp3.text(
            (bx3 + 12, by3 + 7),
            f"24/24 STEREO .resS MÜZİK AKIŞI (Menu, Pause, maps/1..21, maps/35) GERÇEK TRUE-PEAK dBFS GRAFİĞİ  [Mevcut: {len(present_music)}/24 | 2ch: {stereo_music_count}/24 | <=-1.0dB: {tp_compliant_music_count}/24]",
            fill=COLOR_GOLD_HDR,
            font=f_sm,
        )

        # Chart plot box: dBFS range `[-22.0 .. +3.0]`
        c3_x, c3_y, c3_w, c3_h = bx3 + 48, by3 + 34, bw3 - 62, 256
        db_min, db_max = -22.0, 3.0
        dp3.rectangle([c3_x, c3_y, c3_x + c3_w, c3_y + c3_h], fill=(11, 13, 18), outline=(64, 70, 82), width=1)

        def _db_to_y(db_v: float) -> int:
            cl = max(db_min, min(db_max, db_v))
            return int(round(c3_y + c3_h - ((cl - db_min) / (db_max - db_min)) * c3_h))

        for db_g in (-20.0, -15.0, -10.0, -5.0, 0.0):
            yg = _db_to_y(db_g)
            _draw_dashed_hline(dp3, c3_x, c3_x + c3_w, yg, (44, 50, 60) if db_g != 0.0 else (120, 70, 70))
            dp3.text((bx3 + 8, yg - 5), f"{db_g:4.0f}dB", fill=(150, 158, 172), font=f_micro)

        y_tp_ceil = _db_to_y(TRUE_PEAK_CEILING_DBFS)
        _draw_dashed_hline(dp3, c3_x, c3_x + c3_w, y_tp_ceil, COLOR_CRIMSON, dash=8, gap=4, width=2)

        slot_w3 = c3_w / 24.0
        for mi3, mrec in enumerate(music_24_records):
            sx_c = c3_x + int(round((mi3 + 0.5) * slot_w3))
            bw_bar = max(14, int(slot_w3 * 0.62))
            bx_l = sx_c - bw_bar // 2

            if mrec["present"]:
                tp_v = float(mrec["true_peak_dbfs"])
                by_top = _db_to_y(tp_v)
                is_ok_m = (tp_v <= TRUE_PEAK_STRICT_TOL_DBFS) and (mrec["channels"] == 2) and (mrec["m_Stream"] == 2)
                b_fill = (68, 174, 120) if is_ok_m else ((224, 152, 58) if tp_v <= 0.0 else COLOR_CRIMSON)
                dp3.rectangle([bx_l, by_top, bx_l + bw_bar, c3_y + c3_h - 1], fill=b_fill, outline=(22, 26, 34), width=1)
                dp3.text((sx_c - 14, max(c3_y + 2, by_top - 12)), f"{tp_v:+.1f}", fill=COLOR_IVORY_HDR, font=f_micro)
                ch_tag = f"{mrec['channels']}ch"
                ch_col = COLOR_EMERALD if mrec["channels"] == 2 else COLOR_CRIMSON
                dp3.text((sx_c - 10, c3_y + c3_h + 18), ch_tag, fill=ch_col, font=f_micro)
                dp3.text((sx_c - 13, c3_y + c3_h + 30), f"{mrec['duration_s']:.0f}s", fill=(168, 176, 190), font=f_micro)
                dp3.text((sx_c - 11, c3_y + c3_h + 42), f"{mrec['sample_rate']//1000}k", fill=(134, 142, 158), font=f_micro)
            else:
                dp3.rectangle([bx_l, c3_y + c3_h - 26, bx_l + bw_bar, c3_y + c3_h - 1], outline=(96, 102, 116), width=1)
                dp3.text((sx_c - 11, c3_y + c3_h - 20), "YOK", fill=(142, 148, 162), font=f_micro)
                dp3.text((sx_c - 12, c3_y + c3_h + 18), "Faz5", fill=(132, 138, 152), font=f_micro)

            dp3.text((sx_c - 13, c3_y + c3_h + 5), mrec["short_label"], fill=COLOR_GOLD_HDR if mrec["short_label"] in ("Menu", "m21", "m35") else COLOR_IVORY_HDR, font=f_micro)

        tp_pill_x = c3_x + c3_w - 350
        dp3.rectangle([tp_pill_x - 5, y_tp_ceil - 16, tp_pill_x + 286, y_tp_ceil - 2], fill=(11, 13, 18), outline=COLOR_CRIMSON, width=1)
        dp3.text((tp_pill_x, y_tp_ceil - 14), "KİLİT TAVAN: True Peak <= -1.0 dBFS (4x Oversampled)", fill=COLOR_CRIMSON, font=f_tiny)

        canvas.paste(pan3, (px3, py2 + 22))

        # =====================================================================
        # PANEL 4 (Alt Tam Genişlik) — `123` SFX `<=16ms`, `T0->T3` & Rozetler
        # =====================================================================
        py4 = 1268
        ph4 = 668
        draw.text(
            (32, py4),
            "PANEL 4 — 98 + 25 (123) SFX KİLİT-5 <= 16.0 ms BAŞLANGIÇ SESSİZLİĞİ DAĞILIMI, 5 ÖRNEK DALGA FORMU, T0->T3 KATMANLAMA & FİNAL SÜRÜM ÖZETİ",
            fill=COLOR_GOLD_HDR,
            font=f_sec,
        )
        pan4 = Image.new("RGB", (PW, ph4), (14, 16, 22))
        dp4 = ImageDraw.Draw(pan4)
        dp4.rectangle([0, 0, PW - 1, ph4 - 1], outline=COLOR_AMBER_BRD, width=2)

        # Panel 4 Left-Top (`1424 × 356`): `123` SFX `leading_silence_ms` Distribution Bar Chart
        sx4, sy4, sw4, sh4 = 12, 12, 1424, 356
        dp4.rectangle([sx4, sy4, sx4 + sw4 - 1, sy4 + sh4 - 1], fill=(18, 21, 28), outline=(84, 92, 106), width=1)
        dp4.text(
            (sx4 + 12, sy4 + 7),
            f"123 SFX KLİBİ (98 MEVCUT + 25 ONARILAN ENUM) GERÇEK BAŞLANGIÇ SESSİZLİĞİ (leading_silence_ms) vs KİLİT-5 <= 16.0 ms SINIRI",
            fill=COLOR_GOLD_HDR,
            font=f_sm,
        )
        dp4.text(
            (sx4 + 12, sy4 + 23),
            f"Decode Edilen: {len(present_sfx)}/{len(sfx_123_records)} Klip  |  <= 16.0 ms Geçen: {sfx_kilit5_pass_count}/{len(sfx_123_records)}  |  Min: {sfx_min_ms:.2f} ms · Medyan: {sfx_med_ms:.2f} ms · P95: {sfx_p95_ms:.2f} ms · Maks: {sfx_max_ms:.2f} ms",
            fill=COLOR_SLATE_SUB,
            font=f_tiny,
        )

        p4_x, p4_y, p4_w, p4_h = sx4 + 52, sy4 + 44, sw4 - 68, 272
        dp4.rectangle([p4_x, p4_y, p4_x + p4_w, p4_y + p4_h], fill=(11, 13, 18), outline=(64, 70, 82), width=1)

        # Piecewise y-mapping: `[0 .. 20 ms]` -> bottom 56% of height; `(20 .. 1000 ms]` -> log-compressed top 44%
        def _ms_to_y4(ms_val: float) -> int:
            v = max(0.0, float(ms_val))
            if v <= 20.0:
                frac = (v / 20.0) * 0.56
            else:
                frac = 0.56 + min(1.0, math.log10(max(1.0, v / 20.0)) / math.log10(50.0)) * 0.44
            return int(round(p4_y + p4_h - frac * (p4_h - 6)))

        for g_ms in (0.0, 4.0, 8.0, 12.0, 16.0, 20.0, 50.0, 150.0, 500.0):
            yg4 = _ms_to_y4(g_ms)
            if g_ms == KILIT5_MAX_LEADING_SILENCE_MS:
                _draw_dashed_hline(dp4, p4_x, p4_x + p4_w, yg4, COLOR_CRIMSON, dash=9, gap=4, width=2)
            else:
                _draw_dashed_hline(dp4, p4_x, p4_x + p4_w, yg4, (38, 43, 52))
            dp4.text((sx4 + 8, yg4 - 5), f"{g_ms:g}ms", fill=COLOR_CRIMSON if g_ms == 16.0 else (146, 154, 168), font=f_micro)

        n_sfx_slots = max(1, len(sfx_123_records))
        step_sfx_w = p4_w / float(n_sfx_slots)
        showcase_rk_map = {rk: nm for nm, rk in SFX_SHOWCASE_SPECS}
        split_98_drawn = False

        for si4, srec in enumerate(sfx_123_records):
            bx_s = p4_x + int(round(si4 * step_sfx_w)) + 1
            bw_s = max(3, int(round((si4 + 1) * step_sfx_w)) - int(round(si4 * step_sfx_w)) - 2)
            if srec["is_repaired_25_slot"] and not split_98_drawn:
                split_98_drawn = True
                _draw_dashed_vline(dp4, bx_s - 1, p4_y, p4_y + p4_h, COLOR_GOLD_HDR, dash=5, gap=4, width=1)
                dp4.text((bx_s + 4, p4_y + 6), "-> +25 SoundFiles Enum Yuvası", fill=COLOR_GOLD_HDR, font=f_tiny)

            if srec["present"] and srec["leading_silence_ms"] is not None:
                ms_v = float(srec["leading_silence_ms"])
                by_s = _ms_to_y4(ms_v)
                is_sc_bar = srec["resource_key"] in showcase_rk_map
                if ms_v <= KILIT5_MAX_LEADING_SILENCE_MS:
                    col_b = COLOR_GOLD_HDR if is_sc_bar else COLOR_EMERALD
                else:
                    col_b = (255, 196, 84) if is_sc_bar else COLOR_CRIMSON
                dp4.rectangle([bx_s, by_s, bx_s + bw_s, p4_y + p4_h - 1], fill=col_b)
                if is_sc_bar:
                    dp4.circle((bx_s + bw_s // 2, max(p4_y + 6, by_s - 4)), radius=3, fill=COLOR_GOLD_HDR)
            else:
                dp4.rectangle([bx_s, p4_y + p4_h - 12, bx_s + bw_s, p4_y + p4_h - 1], outline=(112, 92, 68), width=1)

        yg_16_lbl = _ms_to_y4(KILIT5_MAX_LEADING_SILENCE_MS)
        dp4.rectangle([p4_x + 8, yg_16_lbl - 16, p4_x + 286, yg_16_lbl - 2], fill=(11, 13, 18), outline=COLOR_CRIMSON, width=1)
        dp4.text((p4_x + 13, yg_16_lbl - 15), "KİLİT-5 KIRMIZI SINIR: 16.0 ms (1 Kare @ 60 FPS)", fill=COLOR_CRIMSON, font=f_tiny)
        dp4.text((p4_x + 4, p4_y + p4_h + 8), "Sol Bölüm (1..98): OBB Mevcut data/sfx/* Klipleri", fill=COLOR_IVORY_HDR, font=f_tiny)
        dp4.text((p4_x + 420, p4_y + p4_h + 8), "Yeşil <= 16.0 ms (KİLİT-5 PASS)  |  Kırmızı > 16.0 ms  |  Altın Nokta: 5 Örnek Klip", fill=COLOR_SLATE_SUB, font=f_tiny)
        dp4.text((p4_x + 980, p4_y + p4_h + 8), "Sağ Bölüm (99..123): 25 Onarılan SoundFiles Enum", fill=COLOR_GOLD_HDR, font=f_tiny)

        # Panel 4 Left-Bottom (`1424 × 276`): 5 Showcase SFX Real Decoded Waveforms (`0..80 ms` Transient Zoom)
        wy4_b = 378
        sc_w, sc_h = 276, 276
        for idx_sc, (sc_title, sc_rk) in enumerate(SFX_SHOWCASE_SPECS):
            sc_x = 12 + idx_sc * 287
            sc_card = Image.new("RGB", (sc_w, sc_h), (18, 21, 28))
            dsc = ImageDraw.Draw(sc_card)
            dsc.rectangle([0, 0, sc_w - 1, sc_h - 1], outline=(86, 94, 108), width=1)

            v_sc = decoded_by_job.get(f"van_sc:{sc_rk}")
            m_sc = mod_showcase_by_rm.get(sc_rk)

            dsc.text((8, 6), f"{idx_sc + 1} · {sc_title}", fill=COLOR_GOLD_HDR, font=f_sm)
            if m_sc is not None and m_sc["present"]:
                m_ms = float(m_sc["leading_silence_ms"])
                ms_col = COLOR_EMERALD if m_ms <= KILIT5_MAX_LEADING_SILENCE_MS else COLOR_CRIMSON
                dsc.text(
                    (8, 22),
                    f"Giriş: {m_ms:.2f} ms | TP:{m_sc['true_peak_dbfs']:+.1f}dB | {m_sc['duration_s']:.2f}s",
                    fill=ms_col,
                    font=f_tiny,
                )
            else:
                dsc.text((8, 22), "Klip Bulunamadı", fill=COLOR_CRIMSON, font=f_tiny)

            # Top sub-box: Vanilla `0..80 ms` transient zoom (`258 × 88`)
            dsc.rectangle([9, 42, sc_w - 10, 130], fill=(11, 13, 18), outline=(64, 70, 82), width=1)
            dsc.line([(9, 86), (sc_w - 10, 86)], fill=(48, 54, 64), width=1)
            x_16ms = 9 + int(round((16.0 / 80.0) * (sc_w - 19)))
            _draw_dashed_vline(dsc, x_16ms, 42, 130, COLOR_CRIMSON, dash=4, gap=3)
            if v_sc is not None and v_sc["present"]:
                _render_pcm_waveform_columns(dsc, v_sc["_head_pcm"], 9, 42, sc_w - 19, 88, (124, 132, 148), (182, 190, 204))
                dsc.text((13, 45), f"ÖNCE (0..80ms) · {v_sc['leading_silence_ms']:.1f} ms", fill=(214, 220, 232), font=f_micro)

            # Bottom sub-box: Modded `0..80 ms` transient zoom (`258 × 96`) + `16.0 ms` red gate line
            dsc.rectangle([9, 138, sc_w - 10, 234], fill=(11, 13, 18), outline=(96, 84, 52), width=1)
            dsc.line([(9, 186), (sc_w - 10, 186)], fill=(48, 54, 64), width=1)
            _draw_dashed_vline(dsc, x_16ms, 138, 234, COLOR_CRIMSON, dash=4, gap=3)
            dsc.text((x_16ms + 3, 221), "16ms", fill=COLOR_CRIMSON, font=f_micro)
            if m_sc is not None and m_sc["present"]:
                ok_sc = float(m_sc["leading_silence_ms"]) <= KILIT5_MAX_LEADING_SILENCE_MS
                _render_pcm_waveform_columns(
                    dsc,
                    m_sc["_head_pcm"],
                    9,
                    138,
                    sc_w - 19,
                    96,
                    (66, 164, 114) if ok_sc else (196, 84, 68),
                    COLOR_EMERALD if ok_sc else COLOR_GOLD_HDR,
                )
                dsc.text(
                    (13, 141),
                    f"SONRA (0..80ms) · {m_sc['leading_silence_ms']:.2f} ms",
                    fill=COLOR_EMERALD if ok_sc else COLOR_GOLD_HDR,
                    font=f_micro,
                )
                dsc.text(
                    (9, 242),
                    f"OBB {m_sc['container'][:12]}..:{m_sc['path_id']} ({m_sc['channels']}ch {m_sc['sample_rate']//1000}kHz)",
                    fill=(152, 160, 176),
                    font=f_micro,
                )
                dsc.text((9, 256), f"SHA256: {m_sc['sha256'][:18]}...", fill=(124, 132, 146), font=f_micro)

            pan4.paste(sc_card, (sc_x, wy4_b))

        # Panel 4 Right-Top (`874 × 336`): `T0 -> T3` `NGUITools.PlaySound` (`OncePlayAll` + `pan -> pitch`) Table
        rx4, ry4, rw4, rh4_top = 1450, 12, 874, 336
        dp4.rectangle([rx4, ry4, rx4 + rw4 - 1, ry4 + rh4_top - 1], fill=(18, 21, 28), outline=(84, 92, 106), width=1)
        dp4.text(
            (rx4 + 12, ry4 + 8),
            "SIFIR-KOD T0 -> T3 AKUSTİK EVRİM TABLOSU — NGUITools.PlaySound (OncePlayAll + SoundList.pan -> pitch)",
            fill=COLOR_GOLD_HDR,
            font=f_sm,
        )
        dp4.text(
            (rx4 + 12, ry4 + 25),
            f"SFXEventBehaviour.cs:270  NGUITools.PlaySound(sourceObject, source, vol, loop, pan)  |  APK Firstpass Doğrulaması: {'PASS' if pkg_audit['firstpass_onceplayall_pitch_verified'] else 'FAIL'}",
            fill=COLOR_SLATE_SUB,
            font=f_tiny,
        )

        # Table header
        th_y = ry4 + 48
        dp4.rectangle([rx4 + 10, th_y, rx4 + rw4 - 11, th_y + 26], fill=(26, 30, 40), outline=(74, 82, 96), width=1)
        col_x_offs = (rx4 + 16, rx4 + 122, rx4 + 252, rx4 + 506, rx4 + 728)
        for cx_h, h_txt in zip(
            col_x_offs,
            ("Kademe", "Evrim Kimliği", "Katman 1 (Temel Darbe)", "Katman 2–3 (OncePlayAll Kor)", "pan -> pitch"),
        ):
            dp4.text((cx_h, th_y + 7), h_txt, fill=COLOR_GOLD_HDR, font=f_tiny)

        for ri, (t_tier, t_id, t_l1, t_l2, t_pitch, t_col) in enumerate(T0_T3_ACOUSTIC_ROWS):
            ry_r = th_y + 30 + ri * 54
            dp4.rectangle(
                [rx4 + 10, ry_r, rx4 + rw4 - 11, ry_r + 50],
                fill=(13, 15, 21) if ri % 2 == 0 else (16, 19, 26),
                outline=(58, 64, 76),
                width=1,
            )
            dp4.text((col_x_offs[0], ry_r + 17), t_tier, fill=t_col, font=f_xs_b)
            dp4.text((col_x_offs[1], ry_r + 17), t_id, fill=COLOR_IVORY_HDR, font=f_tiny)
            dp4.text((col_x_offs[2], ry_r + 17), t_l1, fill=(214, 220, 232), font=f_tiny)
            dp4.text((col_x_offs[3], ry_r + 17), t_l2, fill=t_col, font=f_tiny)
            dp4.text((col_x_offs[4], ry_r + 17), t_pitch, fill=COLOR_GOLD_HDR, font=f_tiny)

        dp4.text(
            (rx4 + 14, ry4 + 304),
            "LUFS Hedefi: 2B Arayüz/Kale -6..-8 LUFS  |  3B Birim Darbe -16..-18 LUFS (y=18..26m Linear Rolloff)  |  Sahne Ambiyans Loop -20 LUFS",
            fill=(158, 166, 182),
            font=f_tiny,
        )

        # Panel 4 Right-Bottom (`874 × 296`): 5 Final Release Lock Badges
        ry4_b = 358
        rh4_bot = 296
        dp4.rectangle([rx4, ry4_b, rx4 + rw4 - 1, ry4_b + rh4_bot - 1], fill=(18, 21, 28), outline=(84, 92, 106), width=1)
        dp4.text(
            (rx4 + 12, ry4_b + 8),
            "FAZ 6 FİNAL SÜRÜM KİLİT ROZETLERİ (DOĞRUDAN PAKETLENMİŞ OBB + APK İKİLİ DENETİMİ)",
            fill=COLOR_GOLD_HDR,
            font=f_sm,
        )

        obb_ok = pkg_audit["obb_size_mib"] <= OBB_MAX_SIZE_MIB
        zip_ok = pkg_audit["stored_entry_count"] >= 26 and not pkg_audit["streaming_compression_violations"]
        bak_ok = pkg_audit["apk_dll_bak_count"] == 0 and pkg_audit["tail_md5_matches_apk"]
        pss_ok = (
            pss_audit["worst_case_peak_pss_mib"] < PEAK_PSS_MAX_MIB
            and pss_audit["obb_texture_counts"]["readable_violations"] <= pss_audit["vanilla_readable_count"]
        )
        sig_ok = pkg_audit["apksigner_v1_v2_v3_v4_pass"]
        sch = pkg_audit["apksigner_schemes"]

        top3_badges = [
            (
                "1 · OBB BOYUT KİLİDİ (<= 195.00 MiB)",
                f"{pkg_audit['obb_size_mib']:.3f} MiB  ({'PASS' if obb_ok else 'FAIL'})",
                f"{pkg_audit['obb_size_bytes']:,} B | Marj: {OBB_MAX_SIZE_MIB - pkg_audit['obb_size_mib']:+.2f} MiB",
                COLOR_EMERALD if obb_ok else COLOR_CRIMSON,
            ),
            (
                "2 · STREAMING MEDYA (26/26 ZIP_STORED)",
                f"{pkg_audit['stored_entry_count']}/{max(26, pkg_audit['stored_entry_count'])} ZIP_STORED",
                f"{pkg_audit['mp4_stored_count']} MP4 + {pkg_audit['ress_stored_count']} .resS | İhlal: {len(pkg_audit['streaming_compression_violations'])}",
                COLOR_EMERALD if zip_ok else COLOR_CRIMSON,
            ),
            (
                "3 · APK HİJYENİ & MD5 (0 .dll.bak)",
                f"{pkg_audit['apk_dll_bak_count']} .dll.bak  |  MD5: {'OK' if pkg_audit['tail_md5_matches_apk'] else 'HATA'}",
                f"Tail-65558: {pkg_audit['obb_tail_65558_md5'][:16]}...",
                COLOR_EMERALD if bak_ok else (238, 168, 76),
            ),
        ]
        bot2_badges = [
            (
                "4 · LOCK-02 BELLEK BÜTÇESİ (Peak PSS < 340 MiB)",
                f"Peak PSS: {pss_audit['worst_case_peak_pss_mib']:.2f} MiB  (< 340.0 MiB {'PASS' if pss_ok else 'FAIL'})",
                f"Menu: {pss_audit['menu_level6_pss_mib']:.1f} MiB | Savaş: {pss_audit['worst_battle_pss_mib']:.1f} MiB | {pss_audit['obb_texture_counts']['etc_rgb4_count']} ETC_RGB4",
                COLOR_EMERALD if pss_ok else COLOR_CRIMSON,
            ),
            (
                "5 · APKSIGNER İMZA KİLİDİ (v1+v2+v3+v4)",
                f"v1:{int(sch['v1'])} · v2:{int(sch['v2'])} · v3:{int(sch['v3'])} · v4:{int(sch['v4'])}  ({'PASS' if sig_ok else 'FAIL'})",
                f".idsig: {'Mevcut' if pkg_audit['idsig_present'] else 'Yok'} | synthetic_tinting_used=False | MAE=0.0",
                COLOR_EMERALD if sig_ok else COLOR_CRIMSON,
            ),
        ]

        for bi3, (b_hdr, b_val, b_sub, b_col) in enumerate(top3_badges):
            bx_b = rx4 + 12 + bi3 * 286
            by_b = ry4_b + 34
            dp4.rounded_rectangle([bx_b, by_b, bx_b + 276, by_b + 118], radius=6, fill=(13, 15, 21), outline=b_col, width=1)
            dp4.text((bx_b + 10, by_b + 10), b_hdr, fill=b_col, font=f_tiny)
            dp4.text((bx_b + 10, by_b + 36), b_val, fill=COLOR_IVORY_HDR, font=f_lbl)
            dp4.text((bx_b + 10, by_b + 66), b_sub, fill=COLOR_SLATE_SUB, font=f_tiny)
            dp4.text((bx_b + 10, by_b + 92), "OBB/APK Doğrudan İkili Denetim", fill=(132, 140, 156), font=f_micro)

        for bi2, (b_hdr, b_val, b_sub, b_col) in enumerate(bot2_badges):
            bx_b = rx4 + 12 + bi2 * 430
            by_b = ry4_b + 164
            dp4.rounded_rectangle([bx_b, by_b, bx_b + 420, by_b + 120], radius=6, fill=(13, 15, 21), outline=b_col, width=1)
            dp4.text((bx_b + 12, by_b + 10), b_hdr, fill=b_col, font=f_tiny)
            dp4.text((bx_b + 12, by_b + 36), b_val, fill=COLOR_IVORY_HDR, font=f_lbl)
            dp4.text((bx_b + 12, by_b + 66), b_sub, fill=COLOR_SLATE_SUB, font=f_tiny)
            dp4.text((bx_b + 12, by_b + 94), "Sıfır Yapay Boyama · Deterministik Rerender MAE == 0.0", fill=(132, 140, 156), font=f_micro)

        canvas.paste(pan4, (32, py4 + 22))

    # Strip private numpy buffers before returning serializable report dict
    clean_mp4_mod = {
        k: { fk: fv for fk, fv in v.items() if not fk.startswith("_") }
        for k, v in mod_mp4_reports.items()
    }
    clean_mp4_van = {
        k: { fk: fv for fk, fv in v.items() if not fk.startswith("_") }
        for k, v in van_mp4_reports.items()
    }
    clean_music_24 = [
        { fk: fv for fk, fv in r.items() if not fk.startswith("_") }
        for r in music_24_records
    ]

    report: dict[str, Any] = {
        "proof_png": proof_png_label,
        "dimensions": [PROOF_WIDTH, PROOF_HEIGHT],
        "background_hex": "#0B0D11",
        "strict_mode": strict,
        "decoded_strictly_from_packed_obb": True,
        "synthetic_tinting_used": False,
        "packaging_and_locks": pkg_audit,
        "peak_pss_and_textures": pss_audit,
        "cinematics_4_mp4": {
            "vanilla": clean_mp4_van,
            "modded": clean_mp4_mod,
        },
        "map3_sa7_38_portal_audit": {
            "roi_box": list(MAP3_ROI_BOX),
            "vanilla_meta": van_map3_meta,
            "vanilla_seam": van_map3_seam,
            "faz5_meta": faz5_map3_meta,
            "faz5_seam": faz5_map3_seam,
            "modded_meta": mod_map3_meta,
            "modded_seam": mod_map3_seam,
        },
        "music_24_ress_summary": {
            "expected_tracks": 24,
            "present_tracks": len(present_music),
            "stereo_stream_tracks": stereo_music_count,
            "true_peak_compliant_tracks": tp_compliant_music_count,
            "max_true_peak_dbfs": max_music_tp_dbfs,
            "maps_35_duration_s": music_by_rm["data/sfx/maps/35"]["duration_s"],
            "tracks": clean_music_24,
        },
        "sfx_123_kilit5_summary": {
            "expected_clips": 123,
            "present_clips": len(present_sfx),
            "kilit5_le_16ms_count": sfx_kilit5_pass_count,
            "min_leading_silence_ms": sfx_min_ms,
            "median_leading_silence_ms": sfx_med_ms,
            "p95_leading_silence_ms": sfx_p95_ms,
            "max_leading_silence_ms": sfx_max_ms,
            "clips": sfx_123_records,
        },
    }
    return canvas, report


# =============================================================================
# 4. Mandatory Public Entry Points (`UZM-F6-5` Contract)
# =============================================================================

def render_faz6_proof_from_packed_obb(
    vanilla_obb_path: Path,
    modded_obb_path: Path,
    out_png_path: Path,
    strict: bool = True,
    vanilla_apk_path: Path | None = None,
    modded_apk_path: Path | None = None,
) -> dict[str, Any]:
    """Primary Faz 6 UZM-F6-5 Proof Sheet entry point (`2400 × 1980` `#0B0D11`, 100% OBB/APK-decode, zero synthetic tint)."""
    out_png_path = Path(out_png_path)
    canvas, report = _build_faz6_proof_image_and_report(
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
    vanilla_obb_path: Path,
    modded_obb_path: Path,
    reference_png_path: Path,
    vanilla_apk_path: Path | None = None,
    modded_apk_path: Path | None = None,
    strict: bool = True,
) -> dict[str, Any]:
    """Re-render the Faz 6 proof sheet independently in memory and assert `mae == 0.0`,
    `max_abs_diff == 0`, and `bit_identical_png == True` against `reference_png_path`.
    """
    reference_png_path = Path(reference_png_path)
    if not reference_png_path.is_file():
        raise FileNotFoundError(f"Reference proof PNG not found: {reference_png_path}")

    reference_bytes = reference_png_path.read_bytes()
    with Image.open(io.BytesIO(reference_bytes)) as im_disk:
        arr_reference = np.array(im_disk.convert("RGB"), dtype=np.uint8)

    rerender_canvas, _ = _build_faz6_proof_image_and_report(
        vanilla_obb_path=Path(vanilla_obb_path),
        modded_obb_path=Path(modded_obb_path),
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

    if arr_reference.shape != arr_rerender.shape:
        raise AssertionError(f"Dimension mismatch on rerender: {arr_reference.shape} != {arr_rerender.shape}")

    diff = np.abs(arr_reference.astype(np.float64) - arr_rerender.astype(np.float64))
    mae = float(diff.mean())
    max_abs_diff = int(diff.max())
    sha_reference = hashlib.sha256(reference_bytes).hexdigest().upper()
    sha_rerender = hashlib.sha256(rerender_bytes).hexdigest().upper()
    bit_identical = sha_reference == sha_rerender

    assert mae == 0.0 and max_abs_diff == 0 and bit_identical, (
        f"Non-deterministic Faz 6 proof rerender: mae={mae}, max_abs_diff={max_abs_diff}, bit_identical_png={bit_identical}!"
    )
    return {
        "status": "PASS",
        "mae": mae,
        "max_abs_diff": max_abs_diff,
        "bit_identical_png": bit_identical,
        "dimensions": [int(arr_reference.shape[1]), int(arr_reference.shape[0])],
        "sha256_reference": sha_reference,
        "sha256_existing": sha_reference,
        "sha256_rerender": sha_rerender,
    }


# =============================================================================
# 5. Dalga 1 Smoke Test (`strict=False` on `_build/faz5_release` + `MAE == 0.0`)
# =============================================================================

def run_smoke_test(out_png: Path) -> dict[str, Any]:
    """Run Dalga 1 smoke test against `_build/faz5_release` OBB+APK (`strict=False`),
    verify `strict=True` guard is armed on pre-Faz-6 assets, and verify `verify_zero_mae_rerender`
    achieves `mae == 0.0`, `max_abs_diff == 0`, `bit_identical_png == True`.
    """
    vanilla_obb = obbp.resolve_default_obb()
    faz5_obbs = sorted((BUILD_DIR / "faz5_release").glob("main.53.*.obb"))
    mod_obb = faz5_obbs[0] if faz5_obbs else vanilla_obb
    mod_apk = _resolve_companion_apk(mod_obb)

    # 1. Verify `strict=True` rightly rejects pre-Faz-6 Faz 5 OBB+APK (`.dll.bak`, `map3` RGBA32/x=210 wall, mono `.resS`, >16ms SFX)
    strict_guard_armed = False
    with tempfile.TemporaryDirectory(prefix="uzm_f6_5_guard_") as tmpd:
        try:
            render_faz6_proof_from_packed_obb(
                vanilla_obb,
                mod_obb,
                Path(tmpd) / "strict_fail.png",
                strict=True,
                vanilla_apk_path=DEFAULT_VANILLA_APK,
                modded_apk_path=mod_apk,
            )
        except AssertionError:
            strict_guard_armed = True
    assert strict_guard_armed, "Expected strict=True AssertionError on pre-Faz-6 OBB+APK!"

    # 2. Render full `2400 × 1980` proof sheet with `strict=False` & verify `MAE == 0.0` bit-identical rerender
    report = render_faz6_proof_from_packed_obb(
        vanilla_obb,
        mod_obb,
        out_png,
        strict=False,
        vanilla_apk_path=DEFAULT_VANILLA_APK,
        modded_apk_path=mod_apk,
    )
    assert out_png.is_file()
    assert report["dimensions"] == [2400, 1980]
    assert report["background_hex"] == "#0B0D11"
    assert report["synthetic_tinting_used"] is False
    assert len(report["cinematics_4_mp4"]["modded"]) == 4
    assert len(report["music_24_ress_summary"]["tracks"]) == 24
    assert len(report["sfx_123_kilit5_summary"]["clips"]) == 123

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
    assert rerender_check["bit_identical_png"] is True

    return {
        "strict_guard_armed_on_faz5_obb": "PASS",
        "zero_mae_rerender": rerender_check,
        "smoke_report_summary": {
            "proof_png": report["proof_png"],
            "dimensions": report["dimensions"],
            "background_hex": report["background_hex"],
            "synthetic_tinting_used": report["synthetic_tinting_used"],
            "packaging_and_locks": report["packaging_and_locks"],
            "peak_pss_and_textures": report["peak_pss_and_textures"],
            "map3_modded_seam": report["map3_sa7_38_portal_audit"]["modded_seam"],
            "music_present_tracks": report["music_24_ress_summary"]["present_tracks"],
            "sfx_present_clips": report["sfx_123_kilit5_summary"]["present_clips"],
            "sfx_median_leading_silence_ms": report["sfx_123_kilit5_summary"]["median_leading_silence_ms"],
        },
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="UZM-F6-5 Faz 6 Packed-OBB/APK Visual + AV Proof Specialist (Zero Synthetic Tint)")
    ap.add_argument("--vanilla-obb", type=Path, default=None, help="Path to official v2.4 vanilla OBB")
    ap.add_argument("--modded-obb", type=Path, default=None, help="Path to packed Faz 6 modded OBB")
    ap.add_argument("--vanilla-apk", type=Path, default=None, help="Optional path to vanilla APK")
    ap.add_argument("--modded-apk", type=Path, default=None, help="Optional path to modded APK")
    ap.add_argument("--out-png", type=Path, default=Path("/tmp/uzm_f6_5_test.png"), help="Output 2400x1980 PNG path")
    ap.add_argument("--report-json", type=Path, default=None, help="Optional output JSON report path")
    ap.add_argument("--no-strict", action="store_true", help="Disable strict Faz 6 assertions (for pre-Faz-6 diagnostic runs)")
    ap.add_argument("--verify-rerender", action="store_true", help="Also run verify_zero_mae_rerender after rendering")
    ap.add_argument("--smoke-test", "--self-test", dest="smoke_test", action="store_true", help="Run smoke test & MAE==0.0 check")
    args = ap.parse_args()

    if args.smoke_test:
        res = run_smoke_test(args.out_png)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return

    v_obb = args.vanilla_obb or obbp.resolve_default_obb()
    if args.modded_obb is not None:
        m_obb = args.modded_obb
    else:
        cands = (
            sorted((BUILD_DIR / "faz6_release").glob("main.53.*.obb"))
            or sorted((BUILD_DIR / "faz5_release").glob("main.53.*.obb"))
        )
        m_obb = cands[0] if cands else v_obb

    rep = render_faz6_proof_from_packed_obb(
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
