#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — UZM-F6-2: 24 Stereo `.resS` Music Composition,
Remaster & `level5` (`MapItemConfig.info.music`) Playlist Specialist.

Strict File Ownership:
  - `tools/pipeline/faz6_music_ress_specialist.py`
  - `_build/faz6_music_cache/` (`24` stereo `.mp3` streams + `music_manifest.json`)

Implements `MASTER_TASARIM_PLANI.md` BÖLÜM XII §2 & `ANIMASYON_VE_KINETIK_PLANI.md` BÖLÜM X §2/§3.3:
  1. Synthesizes & masters 24 multi-layered dark-epic *Tutulma & İçten Yanma* stereo tracks
     (`44100 Hz`, `2` channels, CBR MP3 `m_Format=2, m_Type=13, flags=0, m_Stream=2`), inspired by
     vanilla `.resS` dynamic envelopes while staying strictly `<= 42.0 MiB` (`LOCK-02`):
       - `#1` `data/sfx/menu` (`sa4:26`, `192.0s`, D minor `68 BPM`, eclipse wind, solo cello, choir)
       - `#2` `data/sfx/pause` (`sa4:27`, `45.0s`, D obsidian drone + heart-ember pulse + ash bells)
       - `#3..10` `data/sfx/maps/1..8` (`96–108s`, Act I *Yarı Gölge* `88->106 BPM`)
       - `#11..17` `data/sfx/maps/9..15` (`96–108s`, Act II *Kül Ormanı* `104->118 BPM`)
       - `#18..23` `data/sfx/maps/16..21` (`6` new Act III/IV & Final Boss Loop tracks in `sa4:1001..1006`)
       - `#24` `data/sfx/maps/35` (`274dacbaae0bb46178d4135c19119df2:1`, locked `36.000s ± 0.03s`,
         D minor `140 BPM` Boss Overture with `<= 12 ms` seismic D-minor downbeat & `A7(b9)` dominant
         bridge into `maps/21`)
  2. Closed-loop mastering verification on every MP3 stream:
       - Pre-encode WAV ceiling `-1.85 dBFS`, `ffmpeg` (`libmp3lame`, `-cbr 1`, `-reservoir 0`,
         `-write_xing 0`, `-id3v2_version 0`) with cyclical MDCT pre/post-roll & exact frame slicing,
         followed by `f32le` PCM back-decode verifying `peak_dbfs <= -1.05 dBFS` (`<= -1.0 dBFS`),
         `onset_ms <= 30.0 ms` (`<= 12.0 ms` on `maps/35`), seamless loop boundaries, and true stereo width.
  3. Binary Unity `4.3.3f1` integration preserving `26/26 ZIP_STORED` OBB entries:
       - Updates 16 GUID `<guid>` (`path_id=1`) + `<guid>.resS` containers.
       - Updates `sa4:26` (`Menu`), `sa4:27` (`Pause`), clones `sa4:1001..1006` (`"16".."21"`), and
         packs all 8 streams contiguously into single `sharedassets4.assets.resS`.
       - Registers `"data/sfx/maps/16".."data/sfx/maps/21"` in `mainData` `ResourceManager` (`path_id=13`)
         in strict alphabetical order.
       - Patches ONLY `string[] music` slice in `level5` (`35` `MapItemConfig` objects, `MonoScript`
         `sharedassets0:429`) while leaving `timer`, `skirmish`, `bot`, `playerEasy..NightMare`, and
         `botSkills` 100% byte-for-byte untouched.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import copy
import dataclasses
import hashlib
import json
import math
import os
import shutil
import struct
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
from scipy import signal
import UnityPy

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.pipeline import obb_pipeline as obbp

SAMPLE_RATE = 44100
MP3_FRAME_SAMPLES = 1152
LAME_ENC_DELAY = 576
LOCK02_MUSIC_MAX_MIB = 42.0
LOCK02_MUSIC_MAX_BYTES = int(LOCK02_MUSIC_MAX_MIB * 1024 * 1024)
WAV_TARGET_CEILING_DBFS = -1.85
MP3_VERIFIED_PEAK_LIMIT_DBFS = -1.05
ONSET_THRESHOLD_DBFS = -35.0
MAX_ONSET_MS_GENERAL = 30.0
MAX_ONSET_MS_MAP35 = 12.0
MAP35_TARGET_DURATION_S = 36.0
MAP35_DURATION_TOL_S = 0.030

CACHE_DIR = REPO_ROOT / "_build" / "faz6_music_cache"
MANIFEST_PATH = CACHE_DIR / "music_manifest.json"
MAP_ITEM_CONFIG_MONOSCRIPT_PID = 429


@dataclasses.dataclass(frozen=True)
class TrackSpec:
    index: int
    rm_key: str
    clip_name: str
    cache_filename: str
    container_kind: str          # "sa4" or "guid"
    container_name: str          # "sharedassets4.assets" or 32-hex GUID
    path_id: int
    target_duration_s: float
    requested_kbps: int
    mpeg1_cbr_kbps: int
    tonic_midi: int              # MIDI note of root in octave 2 (e.g. D2=38)
    scale_name: str
    bpm: float
    bars: int
    act_label: str
    preset: str
    seed: int
    chords: tuple[tuple[int, str], ...]     # (semitone_offset_from_tonic, quality)
    motif_semitones: tuple[int, ...]


SCALES: dict[str, tuple[int, ...]] = {
    "aeolian": (0, 2, 3, 5, 7, 8, 10),
    "harmonic_minor": (0, 2, 3, 5, 7, 8, 11),
    "dorian": (0, 2, 3, 5, 7, 9, 10),
    "phrygian": (0, 1, 3, 5, 7, 8, 10),
    "hijaz_phrygian": (0, 1, 4, 5, 7, 8, 10),
}


TRACK_SPECS: tuple[TrackSpec, ...] = (
    # #1 Menu (192.0s, D minor, 68 BPM, 54 bars)
    TrackSpec(
        1, "data/sfx/menu", "Menu", "01_menu.mp3", "sa4", "sharedassets4.assets", 26,
        192.0, 128, 128, 38, "harmonic_minor", 68.0, 54,
        "Menü / Tutulma Rüzgârı, Solo Çello & Elmas-Halka Koro", "menu_eclipse", 6001,
        ((0, "min"), (8, "maj"), (5, "min"), (7, "dom7")),
        (0, 7, 8, 7, 5, 3, 2, 0),
    ),
    # #2 Pause (45.0s, D pedal, 60 BPM, 11 bars -> 44s locked to 45.0s)
    TrackSpec(
        2, "data/sfx/pause", "Pause", "02_pause.mp3", "sa4", "sharedassets4.assets", 27,
        45.0, 128, 128, 38, "phrygian", 64.0, 12,
        "Duraklatma / Dumanlı Obsidyen Uğultu & Kalp-Kor Nabzı", "pause_obsidian", 6002,
        ((0, "open5"), (1, "maj7"), (0, "sus2"), (7, "min")),
        (0, 1, 0, 7, 5, 1, 0, 0),
    ),
    # #3..10 Act I: Yarı Gölge (maps/1..8, 88->106 BPM, 96–108s)
    TrackSpec(
        3, "data/sfx/maps/1", "1", "03_map01.mp3", "guid", "84f1c3bf7b66665479c801ec69099be0", 1,
        100.0, 128, 128, 38, "aeolian", 88.0, 36,
        "Perde I — Yarı Gölge I (Re Eolyen)", "act1_penumbra", 6101,
        ((0, "min"), (10, "maj"), (8, "maj"), (7, "min")),
        (0, 3, 5, 7, 8, 7, 5, 3),
    ),
    TrackSpec(
        4, "data/sfx/maps/2", "2", "04_map02.mp3", "guid", "c9ae651e3495470469f4bbc830d39a4e", 1,
        102.0, 128, 128, 45, "aeolian", 90.0, 38,
        "Perde I — Yarı Gölge II (La Eolyen)", "act1_penumbra", 6102,
        ((0, "min"), (5, "min"), (3, "maj"), (10, "maj")),
        (0, 2, 3, 7, 5, 3, 2, 0),
    ),
    TrackSpec(
        5, "data/sfx/maps/3", "3", "05_map03.mp3", "guid", "e0916723435248249b6eb32fe530ae0b", 1,
        98.0, 128, 128, 40, "dorian", 93.0, 38,
        "Perde I — Nehir Geçidi I (Mi Doryen)", "act1_penumbra", 6103,
        ((0, "min"), (3, "maj"), (5, "maj"), (10, "maj")),
        (0, 3, 7, 9, 7, 5, 3, 2),
    ),
    TrackSpec(
        6, "data/sfx/maps/4", "4", "06_map04.mp3", "guid", "c03866171eaf4ca4f82d0f36ff9c7c9b", 1,
        104.0, 128, 128, 43, "aeolian", 95.0, 41,
        "Perde I — Soğuyan Orman (Sol Minör)", "act1_penumbra", 6104,
        ((0, "min"), (8, "maj"), (3, "maj"), (7, "dom7")),
        (0, 7, 5, 3, 2, 3, 5, 7),
    ),
    TrackSpec(
        7, "data/sfx/maps/5", "5", "07_map05.mp3", "guid", "28d65d121970ce24e886fa482e687647", 1,
        96.0, 128, 128, 36, "aeolian", 98.0, 39,
        "Perde I — Nehir Geçidi II (Do Minör)", "act1_penumbra", 6105,
        ((0, "min"), (5, "min"), (8, "maj"), (7, "dom7")),
        (0, 3, 5, 8, 7, 5, 3, 2),
    ),
    TrackSpec(
        8, "data/sfx/maps/6", "6", "08_map06.mp3", "guid", "5930a6781ac2e40cda068a50e548792d", 1,
        106.0, 128, 128, 42, "aeolian", 101.0, 44,
        "Perde I — Yanık Sedir Sınırı (Fa# Minör)", "act1_penumbra", 6106,
        ((0, "min"), (10, "maj"), (5, "min"), (7, "dom7")),
        (0, 5, 7, 8, 10, 8, 7, 3),
    ),
    TrackSpec(
        9, "data/sfx/maps/7", "7", "09_map07.mp3", "guid", "7a688f9b14523334e8c6f0be8e283b14", 1,
        108.0, 128, 128, 47, "harmonic_minor", 104.0, 46,
        "Perde I — Alacakaranlık Köprüsü (Si Minör)", "act1_penumbra", 6107,
        ((0, "min"), (5, "min"), (8, "maj"), (7, "dom7")),
        (0, 3, 7, 8, 7, 5, 3, 11),
    ),
    TrackSpec(
        10, "data/sfx/maps/8", "8", "10_map08.mp3", "guid", "ca1bad03b925ee542827600c148c6e08", 1,
        100.0, 128, 128, 38, "harmonic_minor", 106.0, 44,
        "Perde I — Yarı Gölge Kapanışı (Re Minör)", "act1_penumbra", 6108,
        ((0, "min"), (8, "maj"), (10, "maj"), (7, "dom7")),
        (7, 8, 7, 5, 3, 2, 3, 0),
    ),
    # #11..17 Act II: Kül Ormanı (maps/9..15, 104->118 BPM, 96–108s)
    TrackSpec(
        11, "data/sfx/maps/9", "9", "11_map09.mp3", "guid", "8e19a8bdacaef0b4398c00354401bf39", 1,
        102.0, 128, 128, 37, "aeolian", 104.0, 44,
        "Perde II — Kül Ormanı I (Do# Minör)", "act2_ash_forest", 6209,
        ((0, "min"), (8, "maj"), (5, "min"), (10, "maj")),
        (0, 3, 2, 0, 7, 8, 7, 5),
    ),
    TrackSpec(
        12, "data/sfx/maps/10", "10", "12_map10.mp3", "guid", "a58028984a9a3744fb90c7f12518feeb", 1,
        104.0, 128, 128, 41, "phrygian", 106.0, 46,
        "Perde II — Kor Mantarlar (Fa Frijyen)", "act2_ash_forest", 6210,
        ((0, "min"), (1, "maj"), (8, "maj"), (7, "min")),
        (0, 1, 3, 5, 7, 5, 3, 1),
    ),
    TrackSpec(
        13, "data/sfx/maps/11", "11", "13_map11.mp3", "guid", "f753996eaaa0b1641a655c5cabe29843", 1,
        98.0, 128, 128, 43, "harmonic_minor", 109.0, 44,
        "Perde II — Bataklık Koridoru (Sol Minör)", "act2_ash_forest", 6211,
        ((0, "min"), (5, "min"), (8, "maj"), (7, "dom7")),
        (0, 5, 3, 2, 3, 7, 8, 7),
    ),
    TrackSpec(
        14, "data/sfx/maps/12", "12", "14_map12.mp3", "guid", "7acdda710bf5fb34e881e26b69478fb9", 1,
        106.0, 128, 128, 36, "dorian", 111.0, 49,
        "Perde II — Sönük Meşaleler (Do Doryen)", "act2_ash_forest", 6212,
        ((0, "min"), (3, "maj"), (5, "maj"), (10, "maj")),
        (0, 3, 5, 7, 9, 7, 5, 3),
    ),
    TrackSpec(
        15, "data/sfx/maps/13", "13", "15_map13.mp3", "guid", "eb1a7dc40d620214693755449b263a2a", 1,
        96.0, 128, 128, 45, "phrygian", 113.0, 45,
        "Perde II — Karbon Hendek (La Frijyen)", "act2_ash_forest", 6213,
        ((0, "min"), (1, "maj"), (10, "min"), (7, "min")),
        (0, 1, 5, 3, 1, 0, 7, 5),
    ),
    TrackSpec(
        16, "data/sfx/maps/14", "14", "16_map14.mp3", "guid", "60fcbc6ffba19d74cbbd0bfae779c93e", 1,
        100.0, 128, 128, 40, "harmonic_minor", 116.0, 48,
        "Perde II — Kızıl Gözcü Hatları (Mi Minör)", "act2_ash_forest", 6214,
        ((0, "min"), (8, "maj"), (5, "min"), (7, "dom7")),
        (0, 7, 8, 11, 12, 11, 8, 7),
    ),
    TrackSpec(
        17, "data/sfx/maps/15", "15", "17_map15.mp3", "guid", "3a3aa8e848f0bfd43bd32f9c346efa4f", 1,
        108.0, 128, 128, 38, "harmonic_minor", 118.0, 53,
        "Perde II — İlk Kuşatma Eşiği (Re Armonik Minör)", "act2_ash_forest", 6215,
        ((0, "min"), (5, "min"), (8, "maj"), (7, "dom7")),
        (0, 3, 7, 8, 7, 3, 2, 11),
    ),
    # #18..20 Act III: İçten Yanma & Kuşatma (maps/16..18, new in sa4:1001..1003)
    TrackSpec(
        18, "data/sfx/maps/16", "16", "18_map16.mp3", "sa4", "sharedassets4.assets", 1001,
        104.0, 128, 128, 46, "aeolian", 120.0, 52,
        "Perde III — İçten Yanma I (Si♭ Minör, 120 BPM)", "act3_combustion1", 6316,
        ((0, "min"), (8, "maj"), (3, "maj"), (7, "dom7")),
        (0, 3, 7, 10, 8, 7, 5, 3),
    ),
    TrackSpec(
        19, "data/sfx/maps/17", "17", "19_map17.mp3", "sa4", "sharedassets4.assets", 1002,
        106.0, 128, 128, 40, "harmonic_minor", 122.0, 54,
        "Perde III — İçten Yanma II (Mi Minör, 122 BPM)", "act3_combustion2", 6317,
        ((0, "min"), (5, "min"), (8, "maj"), (7, "dom7")),
        (12, 11, 8, 7, 5, 3, 2, 0),
    ),
    TrackSpec(
        20, "data/sfx/maps/18", "18", "20_map18.mp3", "sa4", "sharedassets4.assets", 1003,
        104.0, 128, 128, 44, "phrygian", 124.0, 54,
        "Perde III — Ağır Kuşatma & Örs Ritmi (Sol# Minör, 124 BPM)", "act3_siege", 6318,
        ((0, "min"), (1, "maj"), (5, "min"), (7, "dom7")),
        (0, 0, 1, 0, 7, 8, 7, 5),
    ),
    # #21..22 Act IV: Egzotik Biyomlar & Katedral (maps/19..20, new in sa4:1004..1005)
    TrackSpec(
        21, "data/sfx/maps/19", "19", "21_map19.mp3", "sa4", "sharedassets4.assets", 1004,
        108.0, 128, 128, 41, "aeolian", 116.0, 52,
        "Perde IV — Kül Sütü & Abis Hidro-Koro (Fa Minör, 116 BPM)", "act4_abyss_choir", 6419,
        ((0, "min"), (8, "maj"), (3, "maj"), (10, "maj")),
        (0, 7, 8, 12, 10, 8, 7, 3),
    ),
    TrackSpec(
        22, "data/sfx/maps/20", "20", "22_map20.mp3", "sa4", "sharedassets4.assets", 1005,
        110.0, 144, 160, 38, "hijaz_phrygian", 122.0, 56,
        "Perde IV — Bazalt Labirent & Gotik Demir Org (Re Hicaz-Frijyen, 122 BPM)", "act4_gothic_organ", 6420,
        ((0, "maj"), (1, "maj"), (5, "min"), (0, "maj")),
        (0, 1, 4, 5, 7, 8, 7, 4),
    ),
    # #23 Final Main Loop (maps/21, new in sa4:1006, 120.0s, D minor 140 BPM, 70 bars = exact 120.000s!)
    TrackSpec(
        23, "data/sfx/maps/21", "21", "23_map21.mp3", "sa4", "sharedassets4.assets", 1006,
        120.0, 192, 192, 38, "harmonic_minor", 140.0, 70,
        "Final Ana Döngü — Tam Tutulma Orkestra & Koro (Re Minör, 140 BPM)", "final_eclipse_loop", 6521,
        ((0, "min"), (8, "maj"), (5, "min"), (7, "dom7")),
        (0, 3, 7, 8, 12, 11, 8, 7),
    ),
    # #24 Boss Overture (maps/35, GUID 274dacba..., EXACT 36.000s, D minor 140 BPM, 21 bars = exact 36.000s!)
    TrackSpec(
        24, "data/sfx/maps/35", "35", "24_map35.mp3", "guid", "274dacbaae0bb46178d4135c19119df2", 1,
        36.0, 192, 192, 38, "harmonic_minor", 140.0, 21,
        "Map 35 Boss Uvertürü — Kilitli 36.000 sn Re Minör Senkron Köprü (140 BPM)", "boss_overture_36s", 6535,
        ((0, "min"), (8, "maj"), (5, "min"), (7, "dom7")),
        (12, 7, 8, 7, 5, 3, 2, 0),
    ),
)


# MASTER_TASARIM_PLANI.md BÖLÜM XII §2.2 Exact Map 1..35 Playlist Table
LEVEL5_MAP_PLAYLISTS: dict[int, list[str]] = {
    # Map 1..8: Perde I — Yarı Gölge Başlangıcı (ana tema + komşu perde parçası)
    1: ["Data/Sfx/maps/1", "Data/Sfx/maps/2"],
    2: ["Data/Sfx/maps/2", "Data/Sfx/maps/3"],
    3: ["Data/Sfx/maps/3", "Data/Sfx/maps/4"],
    4: ["Data/Sfx/maps/4", "Data/Sfx/maps/5"],
    5: ["Data/Sfx/maps/5", "Data/Sfx/maps/6"],
    6: ["Data/Sfx/maps/6", "Data/Sfx/maps/7"],
    7: ["Data/Sfx/maps/7", "Data/Sfx/maps/8"],
    8: ["Data/Sfx/maps/8", "Data/Sfx/maps/6"],
    # Map 9..15: Perde II — Kül Ormanı, Kor Mantarlar ve İlk Kuşatma Hatları
    9: ["Data/Sfx/maps/9", "Data/Sfx/maps/11"],
    10: ["Data/Sfx/maps/10", "Data/Sfx/maps/12"],
    11: ["Data/Sfx/maps/11", "Data/Sfx/maps/9"],
    12: ["Data/Sfx/maps/12", "Data/Sfx/maps/10"],
    13: ["Data/Sfx/maps/13", "Data/Sfx/maps/14"],
    14: ["Data/Sfx/maps/14", "Data/Sfx/maps/15"],
    15: ["Data/Sfx/maps/15", "Data/Sfx/maps/14"],
    # Map 16..20: Perde III-A — İçten Yanma Cephesi ve Çoklu Köy Hatları
    16: ["Data/Sfx/maps/16", "Data/Sfx/maps/17", "Data/Sfx/maps/13"],
    17: ["Data/Sfx/maps/16", "Data/Sfx/maps/17", "Data/Sfx/maps/13"],
    18: ["Data/Sfx/maps/16", "Data/Sfx/maps/17", "Data/Sfx/maps/13"],
    19: ["Data/Sfx/maps/16", "Data/Sfx/maps/17", "Data/Sfx/maps/13"],
    20: ["Data/Sfx/maps/16", "Data/Sfx/maps/17", "Data/Sfx/maps/13"],
    # Map 21..25: Perde III-B — Ağır Tahkimat ve Kuşatma Kuleleri
    21: ["Data/Sfx/maps/18", "Data/Sfx/maps/16", "Data/Sfx/maps/15"],
    22: ["Data/Sfx/maps/18", "Data/Sfx/maps/16", "Data/Sfx/maps/15"],
    23: ["Data/Sfx/maps/18", "Data/Sfx/maps/16", "Data/Sfx/maps/15"],
    24: ["Data/Sfx/maps/18", "Data/Sfx/maps/16", "Data/Sfx/maps/15"],
    25: ["Data/Sfx/maps/18", "Data/Sfx/maps/16", "Data/Sfx/maps/15"],
    # Map 26..27: Milk Rivers & Dreams
    26: ["Data/Sfx/maps/19", "Data/Sfx/maps/10"],
    27: ["Data/Sfx/maps/19", "Data/Sfx/maps/10"],
    # Map 28..29: Sunken Ships & Underwater
    28: ["Data/Sfx/maps/19", "Data/Sfx/maps/12"],
    29: ["Data/Sfx/maps/19", "Data/Sfx/maps/12"],
    # Map 30..32: Pyramids & 22 Kavşaklı Bazalt Piramit Labirenti
    30: ["Data/Sfx/maps/20", "Data/Sfx/maps/17"],
    31: ["Data/Sfx/maps/20", "Data/Sfx/maps/17"],
    32: ["Data/Sfx/maps/20", "Data/Sfx/maps/17"],
    # Map 33..34: Hall of Gloom & Blue Kingdom
    33: ["Data/Sfx/maps/20", "Data/Sfx/maps/18"],
    34: ["Data/Sfx/maps/20", "Data/Sfx/maps/18"],
    # Map 35: Final Battle (Faz 1 & Faz 2 Ana Döngü)
    35: ["Data/Sfx/maps/21", "Data/Sfx/maps/18"],
}


def midi_to_hz(midi_note: float) -> float:
    return 440.0 * (2.0 ** ((midi_note - 69.0) / 12.0))


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


# ============================================================================
# 1. VANILLA .resS ENVELOPE EXTRACTOR (Motif & Dynamic Arc Inspiration)
# ============================================================================

def _extract_vanilla_inspiration_profiles() -> dict[str, dict[str, Any]]:
    """Extract 16-segment dynamic contour & pulse density from official v2.4 OBB `.resS` streams."""
    profiles: dict[str, dict[str, Any]] = {}
    try:
        obb_path = obbp.resolve_default_obb()
    except FileNotFoundError:
        return profiles

    try:
        with zipfile.ZipFile(obb_path, "r") as zf:
            names = set(zf.namelist())
            for spec in TRACK_SPECS:
                if spec.index in (18, 19, 20, 21, 22, 23):
                    continue
                ress_entry = f"assets/bin/Data/{spec.container_name}.resS"
                if ress_entry not in names:
                    continue
                blob = zf.read(ress_entry)
                if spec.container_kind == "sa4":
                    # Vanilla Menu=[0:2296790], Pause=[2296790:2377456]
                    if spec.path_id == 26:
                        mp3_slice = blob[:2296790]
                    else:
                        mp3_slice = blob[2296790:2377456]
                else:
                    mp3_slice = blob

                proc = subprocess.run(
                    [
                        "ffmpeg", "-v", "error", "-i", "pipe:0",
                        "-f", "f32le", "-ac", "1", "-ar", "4000", "pipe:1",
                    ],
                    input=mp3_slice,
                    capture_output=True,
                )
                if proc.returncode != 0 or len(proc.stdout) < 4000:
                    continue
                pcm = np.frombuffer(proc.stdout, dtype=np.float32)
                segs = np.array_split(pcm, 16)
                rms_16 = [float(np.sqrt(np.mean(s * s) + 1e-12)) for s in segs]
                max_r = max(max(rms_16), 1e-6)
                norm_16 = [round(0.65 + 0.35 * (r / max_r), 4) for r in rms_16]
                # Estimate rhythmic pulse activity via frame-to-frame flux
                hop = 200  # 50ms @ 4kHz
                n_frames = len(pcm) // hop
                if n_frames > 4:
                    env = np.sqrt(np.mean(pcm[: n_frames * hop].reshape(n_frames, hop) ** 2, axis=1))
                    flux = float(np.mean(np.maximum(0.0, np.diff(env))) / (np.mean(env) + 1e-6))
                else:
                    flux = 0.25
                profiles[spec.rm_key] = {
                    "vanilla_duration_s": round(len(pcm) / 4000.0, 2),
                    "dynamic_arc_16": norm_16,
                    "pulse_flux": round(flux, 4),
                }
    except Exception:
        pass
    return profiles


# ============================================================================
# 2. MULTI-LAYERED DARK EPIC SYNTHESIS & MASTERING ENGINE
# ============================================================================

def _build_wavetable(harmonics: list[tuple[int, float, float]], size: int = 16384) -> np.ndarray:
    phase = np.linspace(0.0, 2.0 * np.pi, size, endpoint=False, dtype=np.float64)
    wt = np.zeros(size, dtype=np.float64)
    for h_num, amp, phi in harmonics:
        wt += amp * np.sin(h_num * phase + phi)
    peak = np.max(np.abs(wt))
    if peak > 1e-9:
        wt /= peak
    return wt.astype(np.float32)


def _osc_ensemble(
    wt: np.ndarray,
    freq_hz: float | np.ndarray,
    n_samples: int,
    detune_cents: tuple[float, ...],
    pans: tuple[float, ...],
    rng: np.random.Generator,
    vibrato_hz: float = 0.0,
    vibrato_cents: float = 0.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Fast vectorized multi-voice stereo unison wavetable oscillator."""
    wt_len = len(wt)
    out_l = np.zeros(n_samples, dtype=np.float32)
    out_r = np.zeros(n_samples, dtype=np.float32)
    t = np.arange(n_samples, dtype=np.float64) / SAMPLE_RATE

    if vibrato_hz > 0.0 and vibrato_cents > 0.0:
        vib_mod = (2.0 ** ((vibrato_cents * np.sin(2.0 * np.pi * vibrato_hz * t)) / 1200.0))
    else:
        vib_mod = 1.0

    for c_off, pan in zip(detune_cents, pans):
        ratio = (2.0 ** (c_off / 1200.0))
        if isinstance(freq_hz, np.ndarray):
            inst_f = freq_hz * ratio * vib_mod
            ph = (np.cumsum(inst_f) / SAMPLE_RATE + rng.random()) * wt_len
        else:
            if isinstance(vib_mod, np.ndarray):
                inst_f = (freq_hz * ratio) * vib_mod
                ph = (np.cumsum(inst_f) / SAMPLE_RATE + rng.random()) * wt_len
            else:
                ph = (t * (freq_hz * ratio) + rng.random()) * wt_len

        idx0 = np.floor(ph).astype(np.int64) % wt_len
        frac = (ph - np.floor(ph)).astype(np.float32)
        idx1 = (idx0 + 1) % wt_len
        sig = wt[idx0] * (1.0 - frac) + wt[idx1] * frac

        angle = (pan + 1.0) * (math.pi * 0.25)
        out_l += sig * math.cos(angle)
        out_r += sig * math.sin(angle)

    norm = 1.0 / max(math.sqrt(len(detune_cents)), 1.0)
    return out_l * norm, out_r * norm


def _stamp_stereo(
    mix_l: np.ndarray,
    mix_r: np.ndarray,
    hit_l: np.ndarray,
    hit_r: np.ndarray,
    pos: int,
    gain: float = 1.0,
    wrap: bool = True,
) -> None:
    """Stamp a stereo one-shot onto `mix_l`/`mix_r` with cyclical wrap-around for seamless loops."""
    n_total = len(mix_l)
    m = len(hit_l)
    if m == 0 or gain <= 0.0:
        return
    pos = pos % n_total if wrap else pos
    if pos < 0 or pos >= n_total:
        return
    end = pos + m
    if end <= n_total:
        mix_l[pos:end] += hit_l * gain
        mix_r[pos:end] += hit_r * gain
    elif wrap:
        first = n_total - pos
        mix_l[pos:] += hit_l[:first] * gain
        mix_r[pos:] += hit_r[:first] * gain
        rem = m - first
        if rem <= n_total:
            mix_l[:rem] += hit_l[first:] * gain
            mix_r[:rem] += hit_r[first:] * gain
    else:
        first = n_total - pos
        mix_l[pos:] += hit_l[:first] * gain
        mix_r[pos:] += hit_r[:first] * gain


def _build_percussion_kit(tonic_hz: float, seed: int) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Synthesize multi-layered physical-model dark orchestral & charred-wood percussion kit."""
    rng = np.random.default_rng(seed)
    kit: dict[str, tuple[np.ndarray, np.ndarray]] = {}

    # 1. Seismic Taiko / War Drum (pitch-swept sub + dual skin modes + mallet transient)
    n_taiko = int(1.15 * SAMPLE_RATE)
    t = np.arange(n_taiko, dtype=np.float64) / SAMPLE_RATE
    f_sweep = 42.0 + 82.0 * np.exp(-t * 28.0)
    ph = 2.0 * np.pi * np.cumsum(f_sweep) / SAMPLE_RATE
    body = np.sin(ph) * np.exp(-t * 4.8)
    skin1 = 0.42 * np.sin(2.0 * np.pi * 89.0 * t + 0.3) * np.exp(-t * 8.5)
    skin2 = 0.25 * np.sin(2.0 * np.pi * 137.0 * t + 1.1) * np.exp(-t * 13.0)
    sos_mallet = signal.butter(2, [450.0, 2600.0], btype="bandpass", fs=SAMPLE_RATE, output="sos")
    strike_l = signal.sosfilt(sos_mallet, rng.standard_normal(n_taiko)) * np.exp(-t * 55.0) * 0.38
    strike_r = signal.sosfilt(sos_mallet, rng.standard_normal(n_taiko)) * np.exp(-t * 55.0) * 0.38
    att = np.minimum(t / 0.0018, 1.0)
    taiko_l = np.tanh((body + skin1 + skin2 + strike_l) * 1.35) * att
    taiko_r = np.tanh((body + skin1 + skin2 + strike_r) * 1.35) * att
    kit["taiko"] = (taiko_l.astype(np.float32), taiko_r.astype(np.float32))

    # 2. Siege Bombarde / Massive Sub Boom (for Act III/IV, Final, Map 35 t=0 & t=30s)
    n_siege = int(1.65 * SAMPLE_RATE)
    ts = np.arange(n_siege, dtype=np.float64) / SAMPLE_RATE
    fs_sw = max(34.0, tonic_hz * 0.5) + 96.0 * np.exp(-ts * 24.0)
    phs = 2.0 * np.pi * np.cumsum(fs_sw) / SAMPLE_RATE
    sub_boom = (np.sin(phs) + 0.45 * np.sin(2.0 * phs)) * np.exp(-ts * 3.1)
    sos_slam = signal.butter(2, [250.0, 3200.0], btype="bandpass", fs=SAMPLE_RATE, output="sos")
    slam_l = signal.sosfilt(sos_slam, rng.standard_normal(n_siege)) * np.exp(-ts * 28.0) * 0.50
    slam_r = signal.sosfilt(sos_slam, rng.standard_normal(n_siege)) * np.exp(-ts * 28.0) * 0.50
    atts = np.minimum(ts / 0.0012, 1.0)
    kit["siege_boom"] = (
        (np.tanh((sub_boom + slam_l) * 1.55) * atts).astype(np.float32),
        (np.tanh((sub_boom + slam_r) * 1.55) * atts).astype(np.float32),
    )

    # 3. Shou Sugi Ban Charred-Cedar Log Percussion (inharmonic woody bar modes)
    for tag, f_base, pan in [("log_lo", 185.0, -0.28), ("log_hi", 278.0, 0.30)]:
        n_log = int(0.38 * SAMPLE_RATE)
        tl = np.arange(n_log, dtype=np.float64) / SAMPLE_RATE
        modes = (
            1.00 * np.sin(2.0 * np.pi * f_base * tl) * np.exp(-tl * 16.0)
            + 0.58 * np.sin(2.0 * np.pi * (f_base * 1.58) * tl + 0.4) * np.exp(-tl * 26.0)
            + 0.34 * np.sin(2.0 * np.pi * (f_base * 2.54) * tl + 1.1) * np.exp(-tl * 38.0)
            + 0.18 * np.sin(2.0 * np.pi * (f_base * 4.12) * tl + 2.0) * np.exp(-tl * 55.0)
        )
        sos_bark = signal.butter(2, [1200.0, 4800.0], btype="bandpass", fs=SAMPLE_RATE, output="sos")
        bark = signal.sosfilt(sos_bark, rng.standard_normal(n_log)) * np.exp(-tl * 95.0) * 0.42
        sig = np.tanh((modes + bark) * 1.2) * np.minimum(tl / 0.001, 1.0)
        ang = (pan + 1.0) * (math.pi * 0.25)
        kit[tag] = ((sig * math.cos(ang)).astype(np.float32), (sig * math.sin(ang)).astype(np.float32))

    # 4. Carbon Sword / Obsidian Anvil Forge Strike
    n_anv = int(0.72 * SAMPLE_RATE)
    ta = np.arange(n_anv, dtype=np.float64) / SAMPLE_RATE
    anv = (
        0.55 * np.sin(2.0 * np.pi * 418.0 * ta) * np.exp(-ta * 11.0)
        + 0.48 * np.sin(2.0 * np.pi * 677.0 * ta + 0.5) * np.exp(-ta * 14.0)
        + 0.36 * np.sin(2.0 * np.pi * 1124.0 * ta + 1.2) * np.exp(-ta * 19.0)
        + 0.26 * np.sin(2.0 * np.pi * 1890.0 * ta + 2.1) * np.exp(-ta * 25.0)
        + 0.18 * np.sin(2.0 * np.pi * 3110.0 * ta + 0.7) * np.exp(-ta * 34.0)
    )
    sos_spark = signal.butter(2, [2800.0, 8500.0], btype="bandpass", fs=SAMPLE_RATE, output="sos")
    sp_l = signal.sosfilt(sos_spark, rng.standard_normal(n_anv)) * np.exp(-ta * 42.0) * 0.30
    sp_r = signal.sosfilt(sos_spark, rng.standard_normal(n_anv)) * np.exp(-ta * 42.0) * 0.30
    att_a = np.minimum(ta / 0.0008, 1.0)
    kit["anvil"] = (
        (np.tanh((anv * 0.85 + sp_l) * 1.25) * att_a).astype(np.float32),
        (np.tanh((anv * 0.85 + sp_r) * 1.25) * att_a).astype(np.float32),
    )

    # 5. Distant Ash / Corona Tubular Bell (tuned to tonic * 4 and fifth * 4)
    for tag, f_bell, pan in [("bell_root", tonic_hz * 4.0, -0.36), ("bell_fifth", tonic_hz * 6.0, 0.36)]:
        n_b = int(2.4 * SAMPLE_RATE)
        tb = np.arange(n_b, dtype=np.float64) / SAMPLE_RATE
        bell = (
            0.65 * np.sin(2.0 * np.pi * f_bell * tb) * np.exp(-tb * 1.6)
            + 0.35 * np.sin(2.0 * np.pi * (f_bell * 2.0) * tb + 0.4) * np.exp(-tb * 2.4)
            + 0.22 * np.sin(2.0 * np.pi * (f_bell * 2.756) * tb + 1.1) * np.exp(-tb * 3.5)
            + 0.12 * np.sin(2.0 * np.pi * (f_bell * 4.07) * tb + 1.9) * np.exp(-tb * 5.2)
        ) * np.minimum(tb / 0.004, 1.0)
        ang = (pan + 1.0) * (math.pi * 0.25)
        kit[tag] = ((bell * math.cos(ang)).astype(np.float32), (bell * math.sin(ang)).astype(np.float32))

    # 6. Heart-Ember Pulse (Pause screen lub-dub sub-obsidian throb)
    n_hb = int(0.85 * SAMPLE_RATE)
    th = np.arange(n_hb, dtype=np.float64) / SAMPLE_RATE
    lub = np.sin(2.0 * np.pi * (44.0 + 26.0 * np.exp(-th * 22.0)) * th) * np.exp(-th * 9.0) * np.minimum(th / 0.008, 1.0)
    t2 = np.maximum(0.0, th - 0.24)
    dub = np.where(
        th >= 0.24,
        0.78 * np.sin(2.0 * np.pi * (38.0 + 22.0 * np.exp(-t2 * 24.0)) * t2) * np.exp(-t2 * 10.5) * np.minimum(t2 / 0.008, 1.0),
        0.0,
    )
    hb = np.tanh((lub + dub) * 1.25).astype(np.float32)
    kit["heartbeat"] = (hb, hb)

    return kit


def _synth_pluck_note(freq_hz: float, dur_s: float, pan: float, brightness: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
    """White-gold harp / santur / crystalline amber-resin plucked harmonic string."""
    n = int(dur_s * SAMPLE_RATE)
    t = np.arange(n, dtype=np.float64) / SAMPLE_RATE
    sig = np.zeros(n, dtype=np.float64)
    partials = [
        (1.0, 1.00, 2.2),
        (2.0, 0.58 * brightness, 3.4),
        (3.001, 0.34 * brightness, 4.8),
        (4.003, 0.20 * brightness, 6.5),
        (5.006, 0.11 * brightness, 8.8),
        (6.010, 0.06 * brightness, 11.5),
    ]
    for mult, amp, dec in partials:
        f = freq_hz * mult
        if f < 16000.0:
            sig += amp * np.sin(2.0 * np.pi * f * t) * np.exp(-t * dec)
    env = np.minimum(t / 0.0025, 1.0)
    sig = sig * env * 0.55
    ang = (pan + 1.0) * (math.pi * 0.25)
    return (sig * math.cos(ang)).astype(np.float32), (sig * math.sin(ang)).astype(np.float32)


def _chord_intervals(quality: str) -> tuple[int, ...]:
    if quality == "maj":
        return (0, 4, 7, 12)
    if quality == "dom7":
        return (0, 4, 7, 10)
    if quality == "maj7":
        return (0, 4, 7, 11)
    if quality == "open5":
        return (0, 7, 12, 19)
    if quality == "sus2":
        return (0, 2, 7, 12)
    return (0, 3, 7, 12)  # "min"


def _apply_formant_bank(
    sig_l: np.ndarray,
    sig_r: np.ndarray,
    formants_hz_bw: list[tuple[float, float, float]],
) -> tuple[np.ndarray, np.ndarray]:
    """Apply parallel 3-formant vocal/instrument resonance filters (`Aah`/`Ooh`/wood/cello)."""
    out_l = np.zeros_like(sig_l)
    out_r = np.zeros_like(sig_r)
    for f0, bw, gain in formants_hz_bw:
        q = max(1.5, f0 / max(bw, 20.0))
        b, a = signal.iirpeak(f0, q, fs=SAMPLE_RATE)
        out_l += signal.lfilter(b, a, sig_l).astype(np.float32) * gain
        out_r += signal.lfilter(b, a, sig_r).astype(np.float32) * gain
    return out_l, out_r


def _apply_circular_hall_reverb_and_stereo_width(
    dry_l: np.ndarray,
    dry_r: np.ndarray,
    rt60_s: float,
    wet_mix: float,
    haas_ms: float,
    seed: int,
    circular: bool = True,
) -> tuple[np.ndarray, np.ndarray]:
    """Apply smooth concert-hall / cathedral stereo reverb + Haas spatialization & sub-110Hz mono lock."""
    n = len(dry_l)
    rng = np.random.default_rng(seed + 900)

    # Decorrelated stereo hall impulse response with early reflections + damped diffuse tail
    ir_len = min(n // 2, int(min(rt60_s * 1.15, 2.8) * SAMPLE_RATE))
    t_ir = np.arange(ir_len, dtype=np.float32) / SAMPLE_RATE
    decay_rate = 6.9078 / max(rt60_s, 0.35)
    env_ir = np.exp(-t_ir * decay_rate) * np.minimum(t_ir / 0.012, 1.0)

    noise_l = rng.standard_normal(ir_len).astype(np.float32) * env_ir
    noise_r = rng.standard_normal(ir_len).astype(np.float32) * env_ir

    # Warm hall damping (lowpass @ 4.2 kHz, highpass @ 130 Hz so sub-bass never muddies)
    sos_hall = signal.butter(2, [130.0, 4200.0], btype="bandpass", fs=SAMPLE_RATE, output="sos")
    ir_l = signal.sosfilt(sos_hall, noise_l).astype(np.float32)
    ir_r = signal.sosfilt(sos_hall, noise_r).astype(np.float32)

    # Add discrete concert-hall early reflections
    for delay_ms, gain_l, gain_r in [
        (17.0, 0.32, 0.14),
        (29.0, 0.15, 0.30),
        (43.0, 0.24, 0.18),
        (61.0, 0.14, 0.23),
        (83.0, 0.16, 0.15),
    ]:
        idx = int(delay_ms * 0.001 * SAMPLE_RATE)
        if idx < ir_len:
            ir_l[idx] += gain_l
            ir_r[idx] += gain_r

    ir_norm = float(np.sqrt(np.sum(ir_l * ir_l) + 1e-9))
    ir_l /= ir_norm
    ir_r /= ir_norm

    if circular:
        wet_l = np.fft.irfft(np.fft.rfft(dry_l, n=n) * np.fft.rfft(ir_l, n=n), n=n).astype(np.float32)
        wet_r = np.fft.irfft(np.fft.rfft(dry_r, n=n) * np.fft.rfft(ir_r, n=n), n=n).astype(np.float32)
    else:
        wet_l = signal.fftconvolve(dry_l, ir_l, mode="full")[:n].astype(np.float32)
        wet_r = signal.fftconvolve(dry_r, ir_r, mode="full")[:n].astype(np.float32)

    # Haas stereo widening on high-mid side component
    haas_shift = int(haas_ms * 0.001 * SAMPLE_RATE)
    if haas_shift > 0:
        sos_hi = signal.butter(2, 320.0, btype="highpass", fs=SAMPLE_RATE, output="sos")
        hi_r = signal.sosfilt(sos_hi, dry_r).astype(np.float32)
        delayed_hi_r = np.roll(hi_r, haas_shift) if circular else np.concatenate([np.zeros(haas_shift, dtype=np.float32), hi_r[:-haas_shift]])
        out_l = dry_l * (1.0 - 0.25 * wet_mix) + wet_l * wet_mix - 0.10 * delayed_hi_r
        out_r = dry_r * (1.0 - 0.25 * wet_mix) + wet_r * wet_mix + 0.14 * delayed_hi_r
    else:
        out_l = dry_l * (1.0 - 0.25 * wet_mix) + wet_l * wet_mix
        out_r = dry_r * (1.0 - 0.25 * wet_mix) + wet_r * wet_mix

    # Mid/Side balance: keep sub-bass (< 110 Hz) centered & punchy, gently widen > 110 Hz
    mid = 0.5 * (out_l + out_r)
    side = 0.5 * (out_l - out_r)
    sos_side_hp = signal.butter(2, 110.0, btype="highpass", fs=SAMPLE_RATE, output="sos")
    side = signal.sosfilt(sos_side_hp, side).astype(np.float32) * 1.18
    return mid + side, mid - side


def _synthesize_track_stereo_pcm(
    spec: TrackSpec,
    vanilla_profile: dict[str, Any] | None = None,
) -> tuple[np.ndarray, int]:
    """Synthesize a complete, rich, multi-section stereo composition locked to exact MP3 frame count."""
    target_frames = int(round(spec.target_duration_s * SAMPLE_RATE / MP3_FRAME_SAMPLES))
    n_samples = target_frames * MP3_FRAME_SAMPLES
    rng = np.random.default_rng(spec.seed)

    is_overture_36 = spec.preset == "boss_overture_36s"
    circular = not is_overture_36

    tonic_hz = midi_to_hz(spec.tonic_midi)
    scale = SCALES[spec.scale_name]
    n_bars = spec.bars
    bar_samples = n_samples / float(n_bars)
    beat_samples = bar_samples / 4.0

    # Dynamic 16-segment arc (blending vanilla dynamic contour if present)
    if vanilla_profile and "dynamic_arc_16" in vanilla_profile:
        van_arc = np.array(vanilla_profile["dynamic_arc_16"], dtype=np.float32)
    else:
        van_arc = np.array(
            [0.82, 0.85, 0.88, 0.92, 0.86, 0.90, 0.95, 0.98, 0.90, 0.94, 1.00, 1.00, 0.92, 0.88, 0.85, 0.83],
            dtype=np.float32,
        )

    # Build Instrument Wavetables
    wt_strings = _build_wavetable([(k, (1.0 / k) * (0.92 ** (k - 1)), 0.17 * k) for k in range(1, 22)])
    wt_cello = _build_wavetable([(k, (1.0 / (k ** 0.88)) * (0.95 if k % 2 == 1 else 0.72), 0.31 * k) for k in range(1, 20)])
    wt_brass = _build_wavetable([(k, 1.0 / (k ** 0.78), 0.08 * k) for k in range(1, 24)])
    wt_woodwind = _build_wavetable([(k, (1.0 / k) if k % 2 == 1 else (0.22 / k), 0.2 * k) for k in range(1, 14)])
    wt_choir = _build_wavetable([(k, 1.0 / (k ** 0.82), 0.43 * k) for k in range(1, 26)])
    wt_organ = _build_wavetable([
        (1, 1.00, 0.0), (2, 0.88, 0.2), (3, 0.52, 0.5), (4, 0.68, 0.1),
        (6, 0.36, 0.8), (8, 0.42, 0.4), (10, 0.18, 1.1), (12, 0.22, 0.6), (16, 0.14, 0.9),
    ])

    mix_l = np.zeros(n_samples, dtype=np.float32)
    mix_r = np.zeros(n_samples, dtype=np.float32)

    # 1. Atmospheric Eclipse Wind & Burning Cedar Crackle Bed (periodic FFT synthesis -> zero seam!)
    if spec.preset in ("menu_eclipse", "pause_obsidian", "act1_penumbra", "act2_ash_forest", "act4_abyss_choir"):
        freqs = np.fft.rfftfreq(n_samples, d=1.0 / SAMPLE_RATE)
        f_center = 240.0 if spec.preset == "pause_obsidian" else 420.0
        wind_mag = np.where(
            freqs > 35.0,
            1.0 / ((1.0 + ((freqs - f_center) / 260.0) ** 2) * (np.maximum(freqs, 1.0) ** 0.35)),
            0.0,
        )
        ph_l = rng.uniform(0.0, 2.0 * np.pi, size=len(freqs))
        ph_r = rng.uniform(0.0, 2.0 * np.pi, size=len(freqs))
        wind_l = np.fft.irfft(wind_mag * np.exp(1j * ph_l), n=n_samples).astype(np.float32)
        wind_r = np.fft.irfft(wind_mag * np.exp(1j * ph_r), n=n_samples).astype(np.float32)
        wind_l /= max(float(np.max(np.abs(wind_l))), 1e-6)
        wind_r /= max(float(np.max(np.abs(wind_r))), 1e-6)
        t_norm = np.linspace(0.0, 1.0, n_samples, endpoint=False, dtype=np.float32)
        gust = 0.62 + 0.38 * np.sin(2.0 * np.pi * max(2, n_bars // 4) * t_norm + 0.4)
        w_gain = 0.13 if spec.preset in ("menu_eclipse", "pause_obsidian") else 0.045
        mix_l += wind_l * gust * w_gain
        mix_r += wind_r * gust * w_gain

    # Pre-build percussion kit & plucked/harp cache
    kit = _build_percussion_kit(tonic_hz, spec.seed)
    pluck_cache: dict[tuple[int, int], tuple[np.ndarray, np.ndarray]] = {}

    def get_pluck(midi_n: int, pan_bucket: int) -> tuple[np.ndarray, np.ndarray]:
        key = (midi_n, pan_bucket)
        if key not in pluck_cache:
            pan_v = -0.42 if pan_bucket == 0 else (0.42 if pan_bucket == 2 else 0.0)
            bright = 1.25 if spec.preset == "act4_abyss_choir" else 0.95
            pluck_cache[key] = _synth_pluck_note(midi_to_hz(midi_n), 1.35, pan_v, brightness=bright)
        return pluck_cache[key]

    # Pre-allocate stem buffers so we can apply instrument-specific body/formant filters cleanly
    str_l = np.zeros(n_samples, dtype=np.float32)
    str_r = np.zeros(n_samples, dtype=np.float32)
    cel_l = np.zeros(n_samples, dtype=np.float32)
    cel_r = np.zeros(n_samples, dtype=np.float32)
    brs_l = np.zeros(n_samples, dtype=np.float32)
    brs_r = np.zeros(n_samples, dtype=np.float32)
    wwd_l = np.zeros(n_samples, dtype=np.float32)
    wwd_r = np.zeros(n_samples, dtype=np.float32)
    chr_aah_l = np.zeros(n_samples, dtype=np.float32)
    chr_aah_r = np.zeros(n_samples, dtype=np.float32)
    chr_ooh_l = np.zeros(n_samples, dtype=np.float32)
    chr_ooh_r = np.zeros(n_samples, dtype=np.float32)
    org_l = np.zeros(n_samples, dtype=np.float32)
    org_r = np.zeros(n_samples, dtype=np.float32)

    detune_7 = (-15.0, -9.0, -4.0, 0.0, 4.5, 9.5, 15.5)
    pans_str_lo = (-0.30, -0.10, 0.05, 0.18, 0.30, 0.42, 0.50)
    pans_str_hi = (-0.55, -0.44, -0.32, -0.20, -0.08, 0.06, 0.18)
    pans_brass = (-0.48, -0.28, -0.10, 0.08, 0.25, 0.40, 0.52)
    pans_choir = (-0.62, -0.42, -0.20, 0.0, 0.20, 0.42, 0.62)

    # Pre-cache chord voice clips (1 bar + overlap tail) for ultra-fast assembly across bars!
    bar_len_i = int(round(bar_samples))
    note_tail_i = min(int(0.18 * SAMPLE_RATE), bar_len_i // 2)
    chord_pad_len = bar_len_i + note_tail_i
    t_bar = np.arange(chord_pad_len, dtype=np.float32) / SAMPLE_RATE
    # Smooth in-medias-res envelope on bar 0 (2.0ms attack!), smooth crossfade overlap on subsequent bars
    env_bar_first = np.minimum(t_bar / 0.0020, 1.0) * np.where(
        np.arange(chord_pad_len) <= bar_len_i,
        1.0,
        np.cos(0.5 * np.pi * np.clip((np.arange(chord_pad_len) - bar_len_i) / max(note_tail_i, 1), 0.0, 1.0)),
    ).astype(np.float32)
    fade_in_n = min(int(0.06 * SAMPLE_RATE), bar_len_i // 3)
    env_bar_std = np.ones(chord_pad_len, dtype=np.float32)
    env_bar_std[:fade_in_n] = np.sin(0.5 * np.pi * np.linspace(0.0, 1.0, fade_in_n, dtype=np.float32))
    env_bar_std[bar_len_i:] = np.cos(0.5 * np.pi * np.linspace(0.0, 1.0, note_tail_i, dtype=np.float32))

    chord_voice_cache: dict[tuple[str, int, str], tuple[np.ndarray, np.ndarray]] = {}

    def render_bar_chord(inst: str, root_semi: int, qual: str) -> tuple[np.ndarray, np.ndarray]:
        ck = (inst, root_semi, qual)
        if ck in chord_voice_cache:
            return chord_voice_cache[ck]
        iv = _chord_intervals(qual)
        cl = np.zeros(chord_pad_len, dtype=np.float32)
        cr = np.zeros(chord_pad_len, dtype=np.float32)
        base_midi = spec.tonic_midi + root_semi
        if inst == "strings":
            # Sub-bass + fifth + minor/major 3rd + octave
            notes_pans = [
                (base_midi, (-8.0, 0.0, 8.0), (-0.12, 0.0, 0.12), 0.58),
                (base_midi + iv[1] + 12, detune_7, pans_str_hi, 0.44),
                (base_midi + iv[2] + 12, detune_7, pans_str_lo, 0.48),
                (base_midi + iv[3] + 12, detune_7, pans_str_hi, 0.38),
            ]
            for mn, det, pn, g in notes_pans:
                l_, r_ = _osc_ensemble(wt_strings, midi_to_hz(mn), chord_pad_len, det, pn, rng, 5.1, 6.5)
                cl += l_ * g
                cr += r_ * g
        elif inst == "brass":
            notes_pans = [
                (base_midi, (-6.0, 0.0, 6.0), (-0.22, 0.0, 0.22), 0.65),
                (base_midi + iv[2], detune_7[:5], pans_brass[:5], 0.48),
                (base_midi + iv[1] + 12, detune_7[2:], pans_brass[2:], 0.42),
            ]
            for mn, det, pn, g in notes_pans:
                l_, r_ = _osc_ensemble(wt_brass, midi_to_hz(mn), chord_pad_len, det, pn, rng, 4.6, 4.5)
                cl += l_ * g
                cr += r_ * g
        elif inst == "choir":
            notes_pans = [
                (base_midi + 12, detune_7[:5], pans_choir[:5], 0.50),
                (base_midi + iv[1] + 12, detune_7, pans_choir, 0.48),
                (base_midi + iv[2] + 12, detune_7, pans_choir[::-1], 0.46),
                (base_midi + iv[3] + 12, detune_7[2:], pans_choir[2:], 0.36),
            ]
            for mn, det, pn, g in notes_pans:
                l_, r_ = _osc_ensemble(wt_choir, midi_to_hz(mn), chord_pad_len, det, pn, rng, 5.4, 8.0)
                cl += l_ * g
                cr += r_ * g
        elif inst == "organ":
            notes_pans = [
                (base_midi - 12, (-3.0, 3.0), (-0.15, 0.15), 0.52),
                (base_midi, (-5.0, 0.0, 5.0), (-0.35, 0.0, 0.35), 0.55),
                (base_midi + iv[1] + 12, (-6.0, 6.0), (-0.48, 0.48), 0.44),
                (base_midi + iv[2] + 12, (-6.0, 6.0), (0.48, -0.48), 0.44),
            ]
            for mn, det, pn, g in notes_pans:
                l_, r_ = _osc_ensemble(wt_organ, midi_to_hz(mn), chord_pad_len, det, pn, rng, 0.0, 0.0)
                cl += l_ * g
                cr += r_ * g
            # Pipe wind-chiff on organ attack
            sos_chiff = signal.butter(2, [1400.0, 4200.0], btype="bandpass", fs=SAMPLE_RATE, output="sos")
            chiff = signal.sosfilt(sos_chiff, rng.standard_normal(chord_pad_len)).astype(np.float32) * np.exp(-t_bar * 35.0) * 0.14
            cl += chiff
            cr += chiff[::-1]
        chord_voice_cache[ck] = (cl, cr)
        return cl, cr

    # Pre-cache short spiccato / lead notes for ostinato & melodic counterpoint
    eighth_len = max(64, int(round(beat_samples * 0.5)))
    spic_len = int(round(eighth_len * 1.25))
    t_spic = np.arange(spic_len, dtype=np.float32) / SAMPLE_RATE
    env_spic = (np.minimum(t_spic / 0.003, 1.0) * np.exp(-t_spic * (4.2 / max(eighth_len / SAMPLE_RATE, 0.08)))).astype(np.float32)
    spic_cache: dict[int, tuple[np.ndarray, np.ndarray]] = {}

    def get_spiccato(midi_n: int) -> tuple[np.ndarray, np.ndarray]:
        if midi_n not in spic_cache:
            l_, r_ = _osc_ensemble(wt_strings, midi_to_hz(midi_n), spic_len, detune_7[:5], (-0.42, -0.18, 0.0, 0.22, 0.40), rng)
            spic_cache[midi_n] = (l_ * env_spic, r_ * env_spic)
        return spic_cache[midi_n]

    lead_len = int(round(beat_samples * 2.15))
    t_lead = np.arange(lead_len, dtype=np.float32) / SAMPLE_RATE
    env_lead = (
        np.minimum(t_lead / 0.028, 1.0)
        * np.exp(-t_lead * 0.65)
        * np.cos(0.5 * np.pi * np.clip((t_lead - (lead_len / SAMPLE_RATE) * 0.72) / max((lead_len / SAMPLE_RATE) * 0.28, 0.02), 0.0, 1.0))
    ).astype(np.float32)
    lead_cache: dict[tuple[str, int], tuple[np.ndarray, np.ndarray]] = {}

    def get_melody_note(inst: str, midi_n: int) -> tuple[np.ndarray, np.ndarray]:
        lk = (inst, midi_n)
        if lk not in lead_cache:
            if inst == "cello":
                l_, r_ = _osc_ensemble(wt_cello, midi_to_hz(midi_n), lead_len, (-4.0, 0.0, 4.5), (0.12, 0.28, 0.42), rng, 5.5, 11.0)
            elif inst == "woodwind":
                l_, r_ = _osc_ensemble(wt_woodwind, midi_to_hz(midi_n), lead_len, (-3.0, 3.0), (-0.25, 0.15), rng, 4.9, 8.5)
            elif inst == "brass_lead":
                l_, r_ = _osc_ensemble(wt_brass, midi_to_hz(midi_n), lead_len, (-6.0, 0.0, 6.0), (-0.30, 0.0, 0.32), rng, 5.0, 7.0)
            else:
                l_, r_ = _osc_ensemble(wt_organ, midi_to_hz(midi_n), lead_len, (-4.0, 4.0), (-0.35, 0.35), rng)
            lead_cache[lk] = (l_ * env_lead, r_ * env_lead)
        return lead_cache[lk]

    # Compose Bar-by-Bar across 4 Evolving Dramatic Sections!
    for b in range(n_bars):
        bar_pos = int(round(b * bar_samples))
        prog_frac = b / float(max(n_bars, 1))
        arc_idx = min(15, int(prog_frac * 16.0))
        dyn = float(van_arc[arc_idx])

        # Determine dramatic section (0: Statement, 1: Build/Counterpoint, 2: Tutti Climax, 3: Dark Bridge)
        if is_overture_36:
            # 21-bar Map 35 Boss Overture exact choreography:
            # Bar 0 (0.000s): Seismic D-minor eruption!
            # Bars 0..16 (0..29.14s): Relentless 140 BPM Metaball Awakening Tutti
            # Bar 17.5 (t=30.000s, beat 70): Metaball shell slam!
            # Bar 20 (34.285..36.000s): Dominant A7(b9) bridge resolving into maps/21 D-minor!
            if b == 20:
                root_semi, qual = (7, "dom7")  # A7 dominant bridge!
                sec = 2
                dyn = 1.08
            else:
                root_semi, qual = spec.chords[b % len(spec.chords)]
                sec = 2
                dyn = 1.02 if b < 17 else 1.06
        else:
            root_semi, qual = spec.chords[(b // 2 if spec.preset in ("menu_eclipse", "pause_obsidian") else b) % len(spec.chords)]
            if prog_frac < 0.25:
                sec = 0
            elif prog_frac < 0.55:
                sec = 1
            elif prog_frac < 0.85:
                sec = 2
            else:
                sec = 3

        env_b = env_bar_first if b == 0 else env_bar_std

        # --- HARMONIC ENSEMBLE LAYERS ---
        # Strings present across all tracks (warmer/lower in Pause, blazing in Final/Boss)
        sl, sr_ = render_bar_chord("strings", root_semi, qual)
        s_gain = 0.34 * dyn * (0.75 if spec.preset == "pause_obsidian" else (1.15 if sec == 2 else 0.92))
        _stamp_stereo(str_l, str_r, sl * env_b, sr_ * env_b, bar_pos, gain=s_gain, wrap=circular)

        # Gothic Pipe Organ on maps/20 (and subtle low pedal in Final/Boss)
        if spec.preset == "act4_gothic_organ":
            ol, or_ = render_bar_chord("organ", root_semi, qual)
            _stamp_stereo(org_l, org_r, ol * env_b, or_ * env_b, bar_pos, gain=0.46 * dyn * (1.15 if sec == 2 else 0.92), wrap=circular)
        elif spec.preset in ("final_eclipse_loop", "boss_overture_36s") and sec >= 1:
            ol, or_ = render_bar_chord("organ", root_semi, qual)
            _stamp_stereo(org_l, org_r, ol * env_b, or_ * env_b, bar_pos, gain=0.18 * dyn, wrap=circular)

        # Low Brass & Trombones (Act II build/climax, Act III, Act IV, Final, Map 35)
        if spec.preset in ("act2_ash_forest", "act3_combustion1", "act3_combustion2", "act3_siege", "act4_gothic_organ", "final_eclipse_loop", "boss_overture_36s"):
            if is_overture_36 or sec in (1, 2) or (b == 0):
                bl, br_ = render_bar_chord("brass", root_semi, qual)
                b_gain = 0.40 * dyn if spec.preset in ("act3_siege", "act3_combustion2", "final_eclipse_loop", "boss_overture_36s") else 0.24 * dyn
                _stamp_stereo(brs_l, brs_r, bl * env_b, br_ * env_b, bar_pos, gain=b_gain, wrap=circular)

        # Choir (Menu diamond-ring choir, Act IV hydro-obsidian choir, Final & Boss Overture)
        if spec.preset in ("menu_eclipse", "act4_abyss_choir", "final_eclipse_loop", "boss_overture_36s"):
            if is_overture_36 or b == 0 or sec in (1, 2, 3):
                chl, chr_ = render_bar_chord("choir", root_semi, qual)
                c_gain = 0.38 * dyn if spec.preset in ("act4_abyss_choir", "final_eclipse_loop", "boss_overture_36s") else (0.30 * dyn if sec == 2 else 0.18 * dyn)
                if sec == 2 or (is_overture_36 and b >= 8):
                    _stamp_stereo(chr_aah_l, chr_aah_r, chl * env_b, chr_ * env_b, bar_pos, gain=c_gain, wrap=circular)
                else:
                    _stamp_stereo(chr_ooh_l, chr_ooh_r, chl * env_b, chr_ * env_b, bar_pos, gain=c_gain, wrap=circular)

        # --- RHYTHMIC STRING OSTINATO & HARP / SANTUR ARPEGGIOS ---
        iv = _chord_intervals(qual)
        if spec.preset not in ("menu_eclipse", "pause_obsidian"):
            # 8th-note driving string spiccato ostinato
            ost_pattern = (0, iv[1], iv[2], iv[3], iv[2], iv[1], iv[2], iv[3])
            spic_gain = 0.22 * dyn * (1.20 if sec in (1, 2) else 0.80)
            for step8 in range(8):
                pos8 = int(round(bar_pos + step8 * (beat_samples * 0.5)))
                accent = 1.25 if step8 in (0, 3, 6) else 0.78
                mn = spec.tonic_midi + root_semi + 12 + ost_pattern[(step8 + b) % 8]
                spl, spr = get_spiccato(mn)
                _stamp_stereo(str_l, str_r, spl, spr, pos8, gain=spic_gain * accent, wrap=circular)

        if spec.preset in ("menu_eclipse", "act1_penumbra", "act4_abyss_choir") and (sec != 3 or b % 2 == 0):
            # White-gold harp / santur / crystalline resin arpeggios
            arp_steps = 4 if spec.preset == "menu_eclipse" else 8
            for step_a in range(arp_steps):
                pos_a = int(round(bar_pos + step_a * (bar_samples / arp_steps)))
                note_m = spec.tonic_midi + root_semi + 24 + iv[(step_a + b) % len(iv)]
                pl, pr = get_pluck(note_m, (step_a + b) % 3)
                p_gain = 0.24 * dyn if spec.preset == "act4_abyss_choir" else 0.19 * dyn
                _stamp_stereo(mix_l, mix_r, pl, pr, pos_a, gain=p_gain, wrap=circular)

        # --- MELODIC SOLO / COUNTERPOINT PHRASES ---
        motif = spec.motif_semitones
        if spec.preset == "pause_obsidian":
            if b % 2 == 0:
                mn = spec.tonic_midi + 12 + motif[(b // 2) % len(motif)]
                ml, mr = get_melody_note("cello", mn)
                _stamp_stereo(cel_l, cel_r, ml, mr, bar_pos, gain=0.22 * dyn, wrap=circular)
        else:
            # 2 melodic notes per bar (beats 0 and 2, plus syncopated beat 3 in climax)
            mel_slots = [(0.0, 0), (2.0, 1)] + ([(3.0, 2)] if sec == 2 else [])
            for beat_off, m_shift in mel_slots:
                m_pos = int(round(bar_pos + beat_off * beat_samples))
                semi = motif[(b * 2 + m_shift) % len(motif)]
                # Snap/blend with scale or motif
                oct_shift = 24 if sec == 2 else 12
                mn = spec.tonic_midi + oct_shift + semi
                if spec.preset in ("menu_eclipse", "act1_penumbra", "act4_abyss_choir"):
                    ml, mr = get_melody_note("cello", mn)
                    _stamp_stereo(cel_l, cel_r, ml, mr, m_pos, gain=0.34 * dyn, wrap=circular)
                elif spec.preset == "act2_ash_forest":
                    ml, mr = get_melody_note("woodwind", mn + 12)
                    _stamp_stereo(wwd_l, wwd_r, ml, mr, m_pos, gain=0.30 * dyn, wrap=circular)
                    if sec == 2:
                        bl2, br2 = get_melody_note("brass_lead", mn)
                        _stamp_stereo(brs_l, brs_r, bl2, br2, m_pos, gain=0.24 * dyn, wrap=circular)
                elif spec.preset == "act3_combustion2":
                    # Counterpoint duel: White-gold high strings vs Crimson-magma bass trombones!
                    ml, mr = get_melody_note("cello", mn + 12)
                    _stamp_stereo(str_l, str_r, ml, mr, m_pos, gain=0.34 * dyn, wrap=circular)
                    ans_pos = int(round(m_pos + beat_samples))
                    bl2, br2 = get_melody_note("brass_lead", spec.tonic_midi + scale[(b + m_shift) % len(scale)])
                    _stamp_stereo(brs_l, brs_r, bl2, br2, ans_pos, gain=0.36 * dyn, wrap=circular)
                elif spec.preset == "act4_gothic_organ":
                    ml, mr = get_melody_note("organ_lead", mn + 12)
                    _stamp_stereo(org_l, org_r, ml, mr, m_pos, gain=0.32 * dyn, wrap=circular)
                else:
                    # Act III combustion/siege, Final Loop, Map 35 Boss Overture
                    bl2, br2 = get_melody_note("brass_lead", mn)
                    _stamp_stereo(brs_l, brs_r, bl2, br2, m_pos, gain=0.35 * dyn, wrap=circular)

        # --- PERCUSSION & TRANSIENT CHOREOGRAPHY ---
        if spec.preset == "pause_obsidian":
            # Heart-ember pulse on beat 0 & beat 2 + distant ash bell every 2 bars
            for hb_beat in (0.0, 2.0):
                _stamp_stereo(mix_l, mix_r, *kit["heartbeat"], int(round(bar_pos + hb_beat * beat_samples)), gain=0.44, wrap=circular)
            if b == 0 or b % 3 == 0:
                bell_key = "bell_root" if b % 2 == 0 else "bell_fifth"
                _stamp_stereo(mix_l, mix_r, *kit[bell_key], bar_pos, gain=0.22, wrap=circular)

        elif spec.preset == "menu_eclipse":
            # Immediate soft taiko + ash bell at b==0 (for <=30ms in-medias-res!) + ceremonial slow pulse
            if b == 0 or b % 2 == 0:
                _stamp_stereo(mix_l, mix_r, *kit["taiko"], bar_pos, gain=0.38 * dyn, wrap=circular)
            if b % 4 == 0:
                _stamp_stereo(mix_l, mix_r, *kit["bell_root"], bar_pos, gain=0.20 * dyn, wrap=circular)
            if sec in (1, 2):
                _stamp_stereo(mix_l, mix_r, *kit["log_lo"], int(round(bar_pos + 2.5 * beat_samples)), gain=0.22 * dyn, wrap=circular)

        else:
            # Battle Tracks (maps/1..21 & maps/35)
            # Beat 0 always has solid percussion anchor (and b==0 guarantees immediate <=12ms/<=30ms onset!)
            if is_overture_36 and b == 0:
                # SEISMIC t=0.000s D-minor impact catching LastMapVideo.mp4 11.000s reverse-riser!
                _stamp_stereo(mix_l, mix_r, *kit["siege_boom"], 0, gain=0.95, wrap=False)
                _stamp_stereo(mix_l, mix_r, *kit["taiko"], 0, gain=0.75, wrap=False)
                _stamp_stereo(mix_l, mix_r, *kit["anvil"], 0, gain=0.52, wrap=False)
                _stamp_stereo(mix_l, mix_r, *kit["bell_root"], 0, gain=0.35, wrap=False)

            taiko_beats = [0.0, 2.0] if sec < 2 else [0.0, 1.5, 2.0, 3.5]
            if spec.preset in ("act3_siege", "final_eclipse_loop", "boss_overture_36s"):
                taiko_beats = [0.0, 1.0, 2.0, 3.0, 3.5]

            for tb_off in taiko_beats:
                t_pos = int(round(bar_pos + tb_off * beat_samples))
                vel = 0.56 * dyn if tb_off == 0.0 else 0.38 * dyn
                _stamp_stereo(mix_l, mix_r, *kit["taiko"], t_pos, gain=vel, wrap=circular)
                if tb_off == 0.0 and spec.preset in ("act3_siege", "final_eclipse_loop", "boss_overture_36s") and (b % 2 == 0):
                    _stamp_stereo(mix_l, mix_r, *kit["siege_boom"], t_pos, gain=0.48 * dyn, wrap=circular)

            # Charred-log syncopation
            log_beats = [0.5, 1.5, 2.5, 3.0] if sec >= 1 else [1.0, 3.0]
            for lb_idx, lb_off in enumerate(log_beats):
                l_pos = int(round(bar_pos + lb_off * beat_samples))
                l_tag = "log_hi" if lb_idx % 2 == 1 else "log_lo"
                _stamp_stereo(mix_l, mix_r, *kit[l_tag], l_pos, gain=0.28 * dyn, wrap=circular)

            # Carbon sword / coal-anvil strikes on Act III, Gothic March, Final & Boss Overture
            if spec.preset in ("act3_combustion1", "act3_siege", "act4_gothic_organ", "final_eclipse_loop", "boss_overture_36s"):
                anv_beats = [2.0] if sec < 2 else [1.0, 3.0]
                for ab_off in anv_beats:
                    a_pos = int(round(bar_pos + ab_off * beat_samples))
                    _stamp_stereo(mix_l, mix_r, *kit["anvil"], a_pos, gain=0.25 * dyn, wrap=circular)

            # Tubular ash/obsidian bells on Act IV & Final climax
            if spec.preset in ("act4_abyss_choir", "act4_gothic_organ", "final_eclipse_loop", "boss_overture_36s") and (b % 4 == 0):
                _stamp_stereo(mix_l, mix_r, *kit["bell_root"], bar_pos, gain=0.22 * dyn, wrap=circular)

    # Exact t = 30.000s UnitMetaball.close() first shell-slam cue in maps/35!
    if is_overture_36:
        pos_30s = int(round(30.0 * SAMPLE_RATE))
        _stamp_stereo(mix_l, mix_r, *kit["siege_boom"], pos_30s, gain=0.82, wrap=False)
        _stamp_stereo(mix_l, mix_r, *kit["anvil"], pos_30s, gain=0.55, wrap=False)
        # Final bar (35.0..36.0s) A7(b9) dominant crescendo swell leading straight into maps/21 D-minor!
        swell_start = int(round(34.5 * SAMPLE_RATE))
        swell_len = n_samples - swell_start
        t_sw = np.linspace(0.0, 1.0, swell_len, dtype=np.float32)
        bl_dom, br_dom = _osc_ensemble(wt_brass, midi_to_hz(spec.tonic_midi + 7), swell_len, detune_7, pans_brass, rng, 5.2, 6.0)
        str_dom_l, str_dom_r = _osc_ensemble(wt_strings, midi_to_hz(spec.tonic_midi + 19), swell_len, detune_7, pans_str_hi, rng, 5.8, 8.0)
        swell_env = (t_sw ** 1.35) * 0.45
        brs_l[swell_start:] += bl_dom * swell_env
        brs_r[swell_start:] += br_dom * swell_env
        str_l[swell_start:] += str_dom_l * swell_env
        str_r[swell_start:] += str_dom_r * swell_env

    # --- APPLY ACOUSTIC BODY & VOCAL FORMANT RESONATORS ---
    # 1. String ensemble wooden body resonance + bow warmth
    sos_str_lp = signal.butter(2, 4800.0, btype="lowpass", fs=SAMPLE_RATE, output="sos")
    str_body_l, str_body_r = _apply_formant_bank(str_l, str_r, [(235.0, 95.0, 0.35), (520.0, 160.0, 0.30), (1280.0, 350.0, 0.22)])
    mix_l += signal.sosfilt(sos_str_lp, str_l * 0.72 + str_body_l).astype(np.float32)
    mix_r += signal.sosfilt(sos_str_lp, str_r * 0.72 + str_body_r).astype(np.float32)

    # 2. Solo Cello rich resonant body
    if np.any(cel_l):
        cel_body_l, cel_body_r = _apply_formant_bank(cel_l, cel_r, [(205.0, 75.0, 0.48), (470.0, 130.0, 0.38), (1120.0, 280.0, 0.25)])
        sos_cel_lp = signal.butter(2, 3400.0, btype="lowpass", fs=SAMPLE_RATE, output="sos")
        mix_l += signal.sosfilt(sos_cel_lp, cel_l * 0.65 + cel_body_l).astype(np.float32)
        mix_r += signal.sosfilt(sos_cel_lp, cel_r * 0.65 + cel_body_r).astype(np.float32)

    # 3. Nonlinear Brass bell saturation + lowpass
    if np.any(brs_l):
        sos_brs_lp = signal.butter(2, 2600.0, btype="lowpass", fs=SAMPLE_RATE, output="sos")
        mix_l += signal.sosfilt(sos_brs_lp, np.tanh(brs_l * 1.45)).astype(np.float32) * 0.85
        mix_r += signal.sosfilt(sos_brs_lp, np.tanh(brs_r * 1.45)).astype(np.float32) * 0.85

    # 4. Muffled Woodwinds / Duduk formants
    if np.any(wwd_l):
        wwd_f_l, wwd_f_r = _apply_formant_bank(wwd_l, wwd_r, [(590.0, 120.0, 0.52), (1360.0, 240.0, 0.34)])
        sos_wwd_lp = signal.butter(2, 2150.0, btype="lowpass", fs=SAMPLE_RATE, output="sos")
        mix_l += signal.sosfilt(sos_wwd_lp, wwd_l * 0.45 + wwd_f_l).astype(np.float32)
        mix_r += signal.sosfilt(sos_wwd_lp, wwd_r * 0.45 + wwd_f_r).astype(np.float32)

    # 5. 3-Formant Choir (`Aah` & `Ooh` vocal tracts!)
    if np.any(chr_aah_l):
        al, ar = _apply_formant_bank(chr_aah_l, chr_aah_r, [(730.0, 90.0, 0.55), (1090.0, 110.0, 0.45), (2440.0, 180.0, 0.28)])
        mix_l += al
        mix_r += ar
    if np.any(chr_ooh_l):
        ol, or_ = _apply_formant_bank(chr_ooh_l, chr_ooh_r, [(310.0, 70.0, 0.60), (870.0, 100.0, 0.42), (2240.0, 170.0, 0.20)])
        mix_l += ol
        mix_r += or_

    # 6. Gothic Cast-Iron Pipe Organ
    if np.any(org_l):
        sos_org = signal.butter(2, 5600.0, btype="lowpass", fs=SAMPLE_RATE, output="sos")
        mix_l += signal.sosfilt(sos_org, np.tanh(org_l * 1.2)).astype(np.float32) * 0.88
        mix_r += signal.sosfilt(sos_org, np.tanh(org_r * 1.2)).astype(np.float32) * 0.88

    # --- CONCERT HALL / CATHEDRAL STEREO REVERB & SPATIAL MASTERING ---
    if spec.preset in ("menu_eclipse", "pause_obsidian", "act4_abyss_choir", "act4_gothic_organ"):
        rt60, wet, haas = 2.45, 0.34, 11.5
    elif is_overture_36:
        rt60, wet, haas = 1.75, 0.24, 8.5
    else:
        rt60, wet, haas = 1.95, 0.27, 9.5

    out_l, out_r = _apply_circular_hall_reverb_and_stereo_width(
        mix_l, mix_r, rt60_s=rt60, wet_mix=wet, haas_ms=haas, seed=spec.seed, circular=circular
    )

    # Remove DC offset (24 Hz highpass)
    sos_dc = signal.butter(2, 24.0, btype="highpass", fs=SAMPLE_RATE, output="sos")
    if circular:
        # Pad 4096 cyclical pre-roll so highpass filter state matches loop boundary!
        pad_hp = min(8192, n_samples)
        out_l = signal.sosfilt(sos_dc, np.concatenate([out_l[-pad_hp:], out_l]))[pad_hp:].astype(np.float32)
        out_r = signal.sosfilt(sos_dc, np.concatenate([out_r[-pad_hp:], out_r]))[pad_hp:].astype(np.float32)
    else:
        out_l = signal.sosfilt(sos_dc, out_l).astype(np.float32)
        out_r = signal.sosfilt(sos_dc, out_r).astype(np.float32)

    # Gentle bus glue compression / soft-knee saturation for rich orchestral density
    rms = float(np.sqrt(0.5 * (np.mean(out_l * out_l) + np.mean(out_r * out_r)) + 1e-12))
    drive_target = 0.24 / max(rms, 1e-6)
    out_l = np.tanh(out_l * drive_target * 0.95).astype(np.float32)
    out_r = np.tanh(out_r * drive_target * 0.95).astype(np.float32)

    # Ensure immediate in-medias-res energy on sample 0..512 while keeping 25ms seamless loop boundary!
    xfade = int(0.025 * SAMPLE_RATE)  # 25 ms micro-crossfade
    if circular:
        # Cyclical raised-cosine crossfade between tail and head so loop wrap is C1-smooth (zero click!)
        w = (0.5 - 0.5 * np.cos(np.pi * np.linspace(0.0, 1.0, xfade, dtype=np.float32)))
        out_l[:xfade] = out_l[:xfade] * w + out_l[-xfade:] * (1.0 - w)
        out_r[:xfade] = out_r[:xfade] * w + out_r[-xfade:] * (1.0 - w)
        # Pin exact endpoint continuity for zero-step loop wrap
        ramp8 = np.linspace(1.0, 0.0, 32, dtype=np.float32)
        diff_l = out_l[0] - out_l[-1]
        diff_r = out_r[0] - out_r[-1]
        out_l[-32:] += diff_l * (1.0 - ramp8)
        out_r[-32:] += diff_r * (1.0 - ramp8)
    else:
        # Map 35 Boss Overture: ultra-fast 1.2ms zero-crossing attack at t=0.000s (for <=12ms MP3 onset!)
        # and smooth 25ms bridge release at 36.000s zero-crossing!
        att_n = int(0.0012 * SAMPLE_RATE)
        w_in = np.sin(0.5 * np.pi * np.linspace(0.0, 1.0, att_n, dtype=np.float32))
        out_l[:att_n] *= w_in
        out_r[:att_n] *= w_in
        w_out = np.cos(0.5 * np.pi * np.linspace(0.0, 1.0, xfade, dtype=np.float32))
        out_l[-xfade:] *= w_out
        out_r[-xfade:] *= w_out

    stereo = np.stack([out_l, out_r], axis=1)
    peak = float(np.max(np.abs(stereo)))
    target_lin = 10.0 ** (WAV_TARGET_CEILING_DBFS / 20.0)
    if peak > 1e-9:
        stereo = (stereo * (target_lin / peak)).astype(np.float32)
    return stereo, target_frames


def split_mpeg1_mp3_frames(mp3_bytes: bytes) -> list[bytes]:
    """Parse raw MPEG-1 Layer 3 frames and verify zero ID3/Xing/corrupt bytes."""
    bitrates = (0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320, 0)
    samplerates = (44100, 48000, 32000, 0)
    frames: list[bytes] = []
    pos = 0
    n = len(mp3_bytes)
    while pos + 4 <= n:
        h = (mp3_bytes[pos] << 24) | (mp3_bytes[pos + 1] << 16) | (mp3_bytes[pos + 2] << 8) | mp3_bytes[pos + 3]
        if (h >> 21) != 0x7FF:
            raise ValueError(f"Invalid MP3 frame sync at byte {pos}: 0x{h:08x}")
        mpeg_ver = (h >> 19) & 0x3
        layer = (h >> 17) & 0x3
        br_idx = (h >> 12) & 0xF
        sr_idx = (h >> 10) & 0x3
        pad = (h >> 9) & 0x1
        if mpeg_ver != 0x3 or layer != 0x1:
            raise ValueError(f"Non-MPEG1-Layer3 frame at byte {pos}: ver={mpeg_ver}, layer={layer}")
        br = bitrates[br_idx] * 1000
        sr = samplerates[sr_idx]
        if br <= 0 or sr != SAMPLE_RATE:
            raise ValueError(f"Unexpected MP3 header bitrate={br} sr={sr} at {pos}")
        flen = (144 * br) // sr + pad
        if pos + flen > n:
            raise ValueError(f"Truncated MP3 frame at {pos}+{flen} > {n}")
        frames.append(mp3_bytes[pos : pos + flen])
        pos += flen
    if pos != n:
        raise ValueError(f"Trailing {n - pos} non-frame bytes in MP3 stream")
    return frames


def decode_mp3_f32le_metrics(mp3_bytes: bytes) -> dict[str, float]:
    """Decode MP3 stream to stereo `f32le` PCM via `ffmpeg` and measure true peak, RMS, onset & stereo width."""
    proc = subprocess.run(
        [
            "ffmpeg", "-v", "error", "-i", "pipe:0",
            "-f", "f32le", "-ar", str(SAMPLE_RATE), "-ac", "2", "pipe:1",
        ],
        input=mp3_bytes,
        capture_output=True,
        check=True,
    )
    pcm = np.frombuffer(proc.stdout, dtype=np.float32).reshape(-1, 2)
    peak_lin = float(np.max(np.abs(pcm)))
    rms_lin = float(np.sqrt(np.mean(pcm * pcm) + 1e-12))
    peak_dbfs = 20.0 * math.log10(max(peak_lin, 1e-9))
    rms_dbfs = 20.0 * math.log10(max(rms_lin, 1e-9))

    thr_lin = 10.0 ** (ONSET_THRESHOLD_DBFS / 20.0)
    abs_chan_max = np.max(np.abs(pcm), axis=1)
    above = np.flatnonzero(abs_chan_max >= thr_lin)
    onset_sample = int(above[0]) if len(above) > 0 else len(pcm)
    onset_ms = onset_sample * 1000.0 / SAMPLE_RATE

    # Stereo correlation & L-R difference
    l_ch = pcm[:, 0]
    r_ch = pcm[:, 1]
    denom = float(np.sqrt(np.sum(l_ch * l_ch) * np.sum(r_ch * r_ch)) + 1e-12)
    stereo_corr = float(np.sum(l_ch * r_ch) / denom)
    lr_diff_rms = float(np.sqrt(np.mean((l_ch - r_ch) ** 2)))
    dur_s = len(pcm) / float(SAMPLE_RATE)

    return {
        "decoded_samples": int(len(pcm)),
        "duration_s": round(dur_s, 5),
        "peak_dbfs": round(peak_dbfs, 4),
        "rms_dbfs": round(rms_dbfs, 4),
        "onset_ms": round(onset_ms, 3),
        "stereo_corr": round(stereo_corr, 4),
        "lr_diff_rms": round(lr_diff_rms, 5),
    }


def encode_and_master_mp3_closed_loop(
    stereo_pcm: np.ndarray,
    target_frames: int,
    cbr_kbps: int,
    circular: bool,
    max_onset_ms: float,
) -> tuple[bytes, dict[str, float]]:
    """Encode stereo float32 PCM to CBR MP3 (`-reservoir 0`) with cyclical pre/post-roll,
    slice exact `target_frames`, decode back to `f32le`, and enforce `peak_dbfs <= -1.05 dBFS`.
    """
    gain_scale = 1.0
    for attempt in range(5):
        scaled = (stereo_pcm * gain_scale).astype(np.float32)
        if circular:
            pre = scaled[-LAME_ENC_DELAY:]
            post = scaled[: MP3_FRAME_SAMPLES * 2]
        else:
            # Mirror-phase high-energy pre-attack so Frame 1 starts at exact t=0.000s with <=10ms onset!
            pre = scaled[1 : LAME_ENC_DELAY + 1][::-1] * 0.65
            post = np.zeros((MP3_FRAME_SAMPLES * 2, 2), dtype=np.float32)

        padded = np.vstack([pre, scaled, post])
        enc_proc = subprocess.run(
            [
                "ffmpeg", "-v", "error",
                "-f", "f32le", "-ar", str(SAMPLE_RATE), "-ac", "2", "-i", "pipe:0",
                "-c:a", "libmp3lame", "-b:a", f"{cbr_kbps}k", "-cbr", "1", "-reservoir", "0",
                "-write_xing", "0", "-id3v2_version", "0",
                "-f", "mp3", "pipe:1",
            ],
            input=padded.tobytes(),
            capture_output=True,
            check=True,
        )
        frames = split_mpeg1_mp3_frames(enc_proc.stdout)
        if len(frames) < 1 + target_frames:
            raise RuntimeError(f"Expected >= {1 + target_frames} MP3 frames, got {len(frames)}")
        mp3_bytes = b"".join(frames[1 : 1 + target_frames])

        metrics = decode_mp3_f32le_metrics(mp3_bytes)
        if metrics["peak_dbfs"] <= MP3_VERIFIED_PEAK_LIMIT_DBFS:
            if metrics["onset_ms"] > max_onset_ms:
                raise RuntimeError(
                    f"Onset {metrics['onset_ms']} ms exceeds limit {max_onset_ms} ms!"
                )
            metrics["master_attempts"] = attempt + 1
            return mp3_bytes, metrics

        # Attenuate to clear MP3 lossy overshoot with extra margin and re-encode
        overshoot_db = metrics["peak_dbfs"] - (MP3_VERIFIED_PEAK_LIMIT_DBFS - 0.20)
        gain_scale *= 10.0 ** (-max(overshoot_db, 0.25) / 20.0)

    raise RuntimeError(f"Failed to converge MP3 peak <= {MP3_VERIFIED_PEAK_LIMIT_DBFS} dBFS: {metrics}")


def _render_single_track_worker(args: tuple[TrackSpec, dict[str, Any] | None]) -> dict[str, Any]:
    spec, van_prof = args
    out_path = CACHE_DIR / spec.cache_filename
    stereo_pcm, target_frames = _synthesize_track_stereo_pcm(spec, van_prof)
    max_onset = MAX_ONSET_MS_MAP35 if spec.rm_key == "data/sfx/maps/35" else MAX_ONSET_MS_GENERAL
    circular = spec.preset != "boss_overture_36s"

    mp3_bytes, metrics = encode_and_master_mp3_closed_loop(
        stereo_pcm=stereo_pcm,
        target_frames=target_frames,
        cbr_kbps=spec.mpeg1_cbr_kbps,
        circular=circular,
        max_onset_ms=max_onset,
    )
    out_path.write_bytes(mp3_bytes)

    return {
        "index": spec.index,
        "rm_key": spec.rm_key,
        "clip_name": spec.clip_name,
        "cache_filename": spec.cache_filename,
        "container_kind": spec.container_kind,
        "container_name": spec.container_name,
        "path_id": spec.path_id,
        "act_label": spec.act_label,
        "preset": spec.preset,
        "bpm": spec.bpm,
        "bars": spec.bars,
        "scale": spec.scale_name,
        "tonic_midi": spec.tonic_midi,
        "requested_kbps": spec.requested_kbps,
        "mpeg1_cbr_kbps": spec.mpeg1_cbr_kbps,
        "mp3_frames": target_frames,
        "size_bytes": len(mp3_bytes),
        "size_mib": round(len(mp3_bytes) / (1024.0 * 1024.0), 4),
        "sha256": sha256_hex(mp3_bytes),
        "metrics": metrics,
        "vanilla_inspiration": van_prof,
    }


# ============================================================================
# 3. PUBLIC API: CACHE GENERATION, BINARY INTEGRATION & VERIFICATION
# ============================================================================

def ensure_faz6_music_cache(force_rebuild: bool = False) -> dict[str, Any]:
    """Ensure all 24 stereo `.mp3` streams and `music_manifest.json` exist & pass mastering gates."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    if not force_rebuild and MANIFEST_PATH.is_file():
        try:
            manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
            tracks = manifest.get("tracks", [])
            if len(tracks) == 24 and all(
                (CACHE_DIR / t["cache_filename"]).is_file()
                and (CACHE_DIR / t["cache_filename"]).stat().st_size == t["size_bytes"]
                and sha256_hex((CACHE_DIR / t["cache_filename"]).read_bytes()) == t["sha256"]
                for t in tracks
            ):
                return manifest
        except Exception:
            pass

    van_profiles = _extract_vanilla_inspiration_profiles()
    tasks = [(spec, van_profiles.get(spec.rm_key)) for spec in TRACK_SPECS]

    workers = max(1, min(os.cpu_count() or 2, 4))
    records: list[dict[str, Any]] = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as pool:
        for rec in pool.map(_render_single_track_worker, tasks):
            records.append(rec)

    records.sort(key=lambda r: r["index"])
    total_bytes = sum(r["size_bytes"] for r in records)
    total_mib = total_bytes / (1024.0 * 1024.0)
    if total_bytes > LOCK02_MUSIC_MAX_BYTES:
        raise RuntimeError(
            f"LOCK-02 Music Budget Exceeded: {total_mib:.3f} MiB > {LOCK02_MUSIC_MAX_MIB} MiB!"
        )

    sha_set = {r["sha256"] for r in records}
    if len(sha_set) != 24:
        raise RuntimeError(f"Duplicate MP3 streams detected: {len(sha_set)}/24 unique SHA-256!")

    manifest = {
        "schema_version": "1.0.0",
        "specialist": "UZM-F6-2",
        "unity_version": "4.3.3f1",
        "fmod_audioclip_lock": {
            "class_id": 83,
            "m_Format": 2,
            "m_Type": 13,
            "flags": 0,
            "m_3D": False,
            "m_UseHardware": False,
            "m_Stream": 2,
            "sample_rate_hz": SAMPLE_RATE,
            "channels": 2,
        },
        "summary": {
            "track_count": len(records),
            "existing_replaced_count": 18,
            "new_tracks_added_count": 6,
            "total_bytes": total_bytes,
            "total_mib": round(total_mib, 4),
            "lock02_ceiling_mib": LOCK02_MUSIC_MAX_MIB,
            "headroom_below_42mib": round(LOCK02_MUSIC_MAX_MIB - total_mib, 4),
            "max_peak_dbfs": max(r["metrics"]["peak_dbfs"] for r in records),
            "max_onset_ms": max(r["metrics"]["onset_ms"] for r in records),
            "map35_duration_s": next(r["metrics"]["duration_s"] for r in records if r["rm_key"] == "data/sfx/maps/35"),
            "map35_onset_ms": next(r["metrics"]["onset_ms"] for r in records if r["rm_key"] == "data/sfx/maps/35"),
            "unique_sha256_count": len(sha_set),
        },
        "tracks": records,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest


# ============================================================================
# 4. UNITY 4.3.3f1 BINARY HELPERS (AudioClip, ResourceManager, level5)
# ============================================================================

def pad_unity43_serialized_file_4096(saved: bytes) -> bytes:
    """Preserve Unity 4.3.3f1 v9 4096-byte dataOffset alignment on standalone GUID containers."""
    if len(saved) >= 16:
        meta_sz, file_sz, ver, data_off = struct.unpack_from(">4I", saved, 0)
        if ver == 9 and data_off < 4096:
            pad = 4096 - data_off
            return struct.pack(">4I", meta_sz, file_sz + pad, ver, 4096) + saved[16:data_off] + (b"\x00" * pad) + saved[data_off:]
    return saved


def pack_unity43_audioclip_stream2(
    name: str,
    size: int,
    offset: int,
    m_format: int = 2,
    m_type: int = 13,
    flags: int = 0,
    m_stream: int = 2,
) -> bytes:
    """Pack Unity `4.3.3f1` `AudioClip` (`class_id=83`, `m_Stream=2`) exact binary payload."""
    nb = name.encode("utf-8")
    pad = (4 - (len(nb) % 4)) % 4
    return (
        struct.pack("<I", len(nb))
        + nb
        + (b"\x00" * pad)
        + struct.pack("<6I", m_format, m_type, flags, m_stream, size, offset)
    )


def unpack_unity43_audioclip_stream2(raw: bytes) -> dict[str, Any]:
    """Unpack Unity `4.3.3f1` `AudioClip` (`class_id=83`, `m_Stream=2`) raw bytes."""
    if len(raw) < 28:
        raise ValueError(f"AudioClip raw payload too short: {len(raw)} B")
    nlen = struct.unpack_from("<I", raw, 0)[0]
    pos = 4 + ((nlen + 3) & ~3)
    if pos + 24 != len(raw):
        raise ValueError(f"Unexpected AudioClip stream2 raw length {len(raw)} (expected {pos + 24})")
    name = raw[4 : 4 + nlen].decode("utf-8")
    m_format, m_type, flags, m_stream, size, offset = struct.unpack_from("<6I", raw, pos)
    return {
        "m_Name": name,
        "m_Format": m_format,
        "m_Type": m_type,
        "flags": flags,
        "m_3D": bool(flags & 1),
        "m_UseHardware": bool(flags & 2),
        "m_Stream": m_stream,
        "size": size,
        "offset": offset,
    }


def _read_aligned_utf8(buf: bytes, off: int) -> tuple[str, int]:
    slen = struct.unpack_from("<I", buf, off)[0]
    s = buf[off + 4 : off + 4 + slen].decode("utf-8")
    next_off = off + 4 + ((slen + 3) & ~3)
    return s, next_off


def _pack_string_array(items: list[str]) -> bytes:
    parts = [struct.pack("<I", len(items))]
    for s in items:
        sb = s.encode("utf-8")
        pad = (4 - (len(sb) % 4)) % 4
        parts.append(struct.pack("<I", len(sb)) + sb + (b"\x00" * pad))
    return b"".join(parts)


def parse_map_item_config_raw(raw: bytes) -> dict[str, Any]:
    """Parse `level5` `MapItemConfig` (`MonoScript` `sharedassets0:429`) exact byte slice for `string[] music`."""
    go_fid, go_pid, enabled, ms_fid, ms_pid = struct.unpack_from("<iiIii", raw, 0)
    if ms_pid != MAP_ITEM_CONFIG_MONOSCRIPT_PID:
        raise ValueError(f"Not a MapItemConfig MonoBehaviour (ms_pid={ms_pid})")
    m_name, pos = _read_aligned_utf8(raw, 20)
    loc_title, pos = _read_aligned_utf8(raw, pos)
    loc_text, pos = _read_aligned_utf8(raw, pos)
    level_id, last_map_u32 = struct.unpack_from("<iI", raw, pos)
    pos += 8
    info_title, pos = _read_aligned_utf8(raw, pos)
    info_text, pos = _read_aligned_utf8(raw, pos)

    # MapResources (4 * (4B bool + 24B PlayerResources) = 112B) + 2 * MapCastleUnits (2 * 16B = 32B) = 144B
    music_start = pos + 144
    m_cnt = struct.unpack_from("<I", raw, music_start)[0]
    cur = music_start + 4
    music_list: list[str] = []
    for _ in range(m_cnt):
        ms, cur = _read_aligned_utf8(raw, cur)
        music_list.append(ms)
    music_end = cur
    timer_tuple = struct.unpack_from("<4i", raw, music_end)
    return {
        "go_ptr": (go_fid, go_pid),
        "enabled": enabled,
        "ms_ptr": (ms_fid, ms_pid),
        "m_Name": m_name,
        "_title": loc_title,
        "_text": loc_text,
        "levelId": level_id,
        "lastMap": bool(last_map_u32),
        "info_title": info_title,
        "info_text": info_text,
        "music_start": music_start,
        "music_end": music_end,
        "music": music_list,
        "timer": timer_tuple,
        "prefix_sha256": sha256_hex(raw[:music_start]),
        "suffix_sha256": sha256_hex(raw[music_end:]),
    }


def ensure_and_apply_faz6_music_and_playlists(
    obb_data_dir: Path,
    apk_data_dir: Path,
    vanilla: Any = None,
    rebuild_cache: bool = False,
) -> dict[str, Any]:
    """Ensure 24 stereo MP3 cache and apply binary Unity `4.3.3f1` updates to `obb_data_dir` & `apk_data_dir`."""
    obb_data_dir = Path(obb_data_dir)
    apk_data_dir = Path(apk_data_dir)

    manifest = ensure_faz6_music_cache(force_rebuild=rebuild_cache)
    track_by_key = {t["rm_key"]: t for t in manifest["tracks"]}

    # 1. Update 16 standalone GUID containers (`path_id = 1`) + `<guid>.resS`
    guid_updated = 0
    for spec in TRACK_SPECS:
        if spec.container_kind != "guid":
            continue
        t_rec = track_by_key[spec.rm_key]
        mp3_bytes = (CACHE_DIR / spec.cache_filename).read_bytes()
        asset_path = obb_data_dir / spec.container_name
        ress_path = obb_data_dir / f"{spec.container_name}.resS"
        if not asset_path.is_file():
            raise FileNotFoundError(f"Missing GUID container: {asset_path}")

        env_g = UnityPy.load(asset_path.read_bytes())
        sf_g = list(env_g.files.values())[0]
        ac_obj = sf_g.objects[spec.path_id]
        if ac_obj.class_id != 83:
            raise RuntimeError(f"Expected AudioClip (83) in {spec.container_name}:{spec.path_id}, got {ac_obj.class_id}")
        ac_obj.set_raw_data(pack_unity43_audioclip_stream2(spec.clip_name, len(mp3_bytes), 0))
        asset_path.write_bytes(pad_unity43_serialized_file_4096(sf_g.save()))
        ress_path.write_bytes(mp3_bytes)
        guid_updated += 1

    # 2. Update `sharedassets4.assets` (`:26`, `:27`, and clone `:1001..1006`) + single `sharedassets4.assets.resS`
    sa4_path = obb_data_dir / "sharedassets4.assets"
    sa4_ress_path = obb_data_dir / "sharedassets4.assets.resS"
    env_sa4 = UnityPy.load(sa4_path.read_bytes())
    sf_sa4 = list(env_sa4.files.values())[0]
    tmpl_ac = sf_sa4.objects[26]
    if tmpl_ac.class_id != 83:
        raise RuntimeError(f"Expected sa4:26 AudioClip template (class_id=83), got {tmpl_ac.class_id}")

    sa4_specs = [s for s in TRACK_SPECS if s.container_kind == "sa4"]
    sa4_chunks: list[bytes] = []
    cur_offset = 0
    sa4_layout: list[dict[str, Any]] = []

    for spec in sa4_specs:
        mp3_bytes = (CACHE_DIR / spec.cache_filename).read_bytes()
        raw_ac = pack_unity43_audioclip_stream2(spec.clip_name, len(mp3_bytes), cur_offset)
        if spec.path_id in sf_sa4.objects:
            sf_sa4.objects[spec.path_id].set_raw_data(raw_ac)
        else:
            cloned = copy.copy(tmpl_ac)
            cloned.path_id = spec.path_id
            cloned.set_raw_data(raw_ac)
            sf_sa4.objects[spec.path_id] = cloned

        sa4_chunks.append(mp3_bytes)
        sa4_layout.append({
            "rm_key": spec.rm_key,
            "path_id": spec.path_id,
            "clip_name": spec.clip_name,
            "offset": cur_offset,
            "size": len(mp3_bytes),
        })
        cur_offset += len(mp3_bytes)

    sa4_path.write_bytes(sf_sa4.save())
    sa4_ress_path.write_bytes(b"".join(sa4_chunks))

    # 3. Dynamically verify `sa4_fid` in `apk_data_dir / "mainData"` & register `"data/sfx/maps/16..21"` sorted
    md_path = apk_data_dir / "mainData"
    env_md = UnityPy.load(md_path.read_bytes())
    sf_md = list(env_md.files.values())[0]
    sa4_fid = None
    for idx, ext in enumerate(sf_md.externals, 1):
        ext_base = ext.path.replace("archive:/", "").split("/")[-1]
        if ext_base == "sharedassets4.assets":
            sa4_fid = idx
            break
    if sa4_fid is None:
        raise RuntimeError("sharedassets4.assets not found in mainData externals!")

    rm_obj = sf_md.objects.get(13)
    if rm_obj is None or rm_obj.type.name != "ResourceManager":
        rm_obj = next((o for o in sf_md.objects.values() if o.type.name == "ResourceManager"), None)
    if rm_obj is None:
        raise RuntimeError("ResourceManager not found in mainData!")

    new_rm_keys = {
        f"data/sfx/maps/{track_no}": {"m_FileID": sa4_fid, "m_PathID": 1001 + (track_no - 16)}
        for track_no in range(16, 22)
    }
    rm_tt = rm_obj.read_typetree()
    rm_tt["m_Container"] = [(k, v) for k, v in rm_tt["m_Container"] if k not in new_rm_keys]
    for rk, ptr in sorted(new_rm_keys.items()):
        rm_tt["m_Container"].append((rk, ptr))
    rm_tt["m_Container"].sort(key=lambda item: item[0])
    rm_obj.save_typetree(rm_tt)
    md_path.write_bytes(sf_md.save())

    # 4. Patch ONLY `string[] music` slice in `level5` (`35` `MapItemConfig` objects, `levelId = 1..35`)
    l5_path = obb_data_dir / "level5"
    env_l5 = UnityPy.load(l5_path.read_bytes())
    sf_l5 = list(env_l5.files.values())[0]
    patched_maps: dict[int, dict[str, Any]] = {}

    for pid, obj in sorted(sf_l5.objects.items()):
        if obj.type.name != "MonoBehaviour":
            continue
        raw = obj.get_raw_data()
        if len(raw) < 28:
            continue
        ms_pid = struct.unpack_from("<i", raw, 16)[0]
        if ms_pid != MAP_ITEM_CONFIG_MONOSCRIPT_PID:
            continue

        parsed = parse_map_item_config_raw(raw)
        lvl = parsed["levelId"]
        if lvl == 0:
            continue
        if lvl not in LEVEL5_MAP_PLAYLISTS:
            raise RuntimeError(f"Unexpected MapItemConfig levelId={lvl} in level5:{pid}")

        new_music = LEVEL5_MAP_PLAYLISTS[lvl]
        packed_music = _pack_string_array(new_music)
        new_raw = raw[: parsed["music_start"]] + packed_music + raw[parsed["music_end"] :]

        # Re-parse patched raw immediately to assert 100% prefix/suffix byte preservation!
        reparsed = parse_map_item_config_raw(new_raw)
        assert reparsed["prefix_sha256"] == parsed["prefix_sha256"], f"Prefix drift on Map {lvl}!"
        assert reparsed["suffix_sha256"] == parsed["suffix_sha256"], f"Suffix drift on Map {lvl}!"
        assert reparsed["music"] == new_music, f"Music mismatch on Map {lvl}!"

        obj.set_raw_data(new_raw)
        patched_maps[lvl] = {
            "path_id": pid,
            "old_music": parsed["music"],
            "new_music": new_music,
            "prefix_sha256": reparsed["prefix_sha256"],
            "suffix_sha256": reparsed["suffix_sha256"],
        }

    if sorted(patched_maps.keys()) != list(range(1, 36)):
        raise RuntimeError(f"Expected 35 MapItemConfigs (1..35), got {sorted(patched_maps.keys())}")
    l5_path.write_bytes(sf_l5.save())

    return {
        "status": "APPLIED",
        "sa4_file_id_in_mainData": sa4_fid,
        "guid_containers_updated": guid_updated,
        "sa4_streams_packed": len(sa4_layout),
        "sa4_ress_total_bytes": cur_offset,
        "new_rm_keys_registered": sorted(new_rm_keys.keys()),
        "level5_maps_patched": len(patched_maps),
        "cache_summary": manifest["summary"],
    }


def verify_faz6_music_and_playlists(obb_data_dir: Path, apk_data_dir: Path) -> dict[str, Any]:
    """Comprehensive binary & acoustic verification of 24 `.resS` streams, `mainData`, `sa4`, and `level5`."""
    obb_data_dir = Path(obb_data_dir)
    apk_data_dir = Path(apk_data_dir)

    # 1. Verify `.resS` file count in `obb_data_dir` (exact 17 `.resS` -> preserves 26/26 ZIP_STORED in OBB!)
    ress_files = sorted(p.name for p in obb_data_dir.glob("*.resS"))
    expected_ress_files = sorted(
        ["sharedassets4.assets.resS"]
        + [f"{s.container_name}.resS" for s in TRACK_SPECS if s.container_kind == "guid"]
    )
    assert ress_files == expected_ress_files, (
        f"OBB .resS inventory mismatch! Expected 17 files {expected_ress_files}, got {ress_files}"
    )

    # 2. Reload `mainData` with UnityPy and verify `ResourceManager` (`path_id = 13`)
    env_md = UnityPy.load((apk_data_dir / "mainData").read_bytes())
    sf_md = list(env_md.files.values())[0]
    ext_map = {
        idx: ext.path.replace("archive:/", "").split("/")[-1]
        for idx, ext in enumerate(sf_md.externals, 1)
    }
    sa4_fid = next((idx for idx, name in ext_map.items() if name == "sharedassets4.assets"), None)
    assert sa4_fid is not None, "sharedassets4.assets missing from mainData externals!"

    rm_obj = sf_md.objects[13]
    assert rm_obj.type.name == "ResourceManager", f"mainData:13 is {rm_obj.type.name}, expected ResourceManager"
    rm_tt = rm_obj.read_typetree()
    container_list = rm_tt["m_Container"]
    keys_only = [k for k, _ in container_list]
    assert keys_only == sorted(keys_only), "ResourceManager m_Container is NOT alphabetically sorted!"
    rm_dict = {k: v for k, v in container_list}

    # Verify new keys 16..21 point to sa4_fid:1001..1006
    for track_no in range(16, 22):
        rk = f"data/sfx/maps/{track_no}"
        assert rk in rm_dict, f"Missing {rk} in ResourceManager!"
        ptr = rm_dict[rk]
        assert ptr["m_FileID"] == sa4_fid and ptr["m_PathID"] == 1001 + (track_no - 16), (
            f"Bad PPtr for {rk}: {ptr}"
        )

    # 3. Verify all 24 AudioClip binary objects & decode every `.resS` MP3 slice via `ffmpeg` -> `f32le`!
    loaded_sfs: dict[str, Any] = {}
    verified_tracks: list[dict[str, Any]] = []
    total_stream_bytes = 0
    sha_seen: set[str] = set()
    sa4_spans: list[tuple[int, int]] = []

    for spec in TRACK_SPECS:
        assert spec.rm_key in rm_dict, f"Missing {spec.rm_key} in mainData ResourceManager!"
        ptr = rm_dict[spec.rm_key]
        ext_file = ext_map[ptr["m_FileID"]]
        assert ext_file == spec.container_name, f"{spec.rm_key} container mismatch: {ext_file} != {spec.container_name}"
        assert ptr["m_PathID"] == spec.path_id, f"{spec.rm_key} path_id mismatch: {ptr['m_PathID']} != {spec.path_id}"

        if ext_file not in loaded_sfs:
            loaded_sfs[ext_file] = list(UnityPy.load((obb_data_dir / ext_file).read_bytes()).files.values())[0]
        sf_c = loaded_sfs[ext_file]
        assert spec.path_id in sf_c.objects, f"Missing AudioClip path_id={spec.path_id} in {ext_file}"
        ac_obj = sf_c.objects[spec.path_id]
        assert ac_obj.class_id == 83, f"Wrong class_id={ac_obj.class_id} on {ext_file}:{spec.path_id}"

        ac_meta = unpack_unity43_audioclip_stream2(ac_obj.get_raw_data())
        assert ac_meta["m_Name"] == spec.clip_name, f"Clip name {ac_meta['m_Name']} != {spec.clip_name}"
        assert ac_meta["m_Format"] == 2, f"m_Format {ac_meta['m_Format']} != 2"
        assert ac_meta["m_Type"] == 13, f"m_Type {ac_meta['m_Type']} != 13"
        assert ac_meta["flags"] == 0 and not ac_meta["m_3D"] and not ac_meta["m_UseHardware"], (
            f"Non-zero flags on {spec.rm_key}: {ac_meta}"
        )
        assert ac_meta["m_Stream"] == 2, f"m_Stream {ac_meta['m_Stream']} != 2"

        ress_bytes = (obb_data_dir / f"{ext_file}.resS").read_bytes()
        off, sz = ac_meta["offset"], ac_meta["size"]
        assert sz > 0 and off + sz <= len(ress_bytes), f"Out-of-bounds .resS slice {off}+{sz} > {len(ress_bytes)}"
        if spec.container_kind == "guid":
            assert off == 0 and sz == len(ress_bytes), f"GUID .resS {ext_file} size mismatch: {sz} != {len(ress_bytes)}"
        else:
            sa4_spans.append((off, off + sz))

        mp3_slice = ress_bytes[off : off + sz]
        frames = split_mpeg1_mp3_frames(mp3_slice)
        assert len(frames) > 0

        # Probe codec/sr/channels via ffprobe
        probe_p = subprocess.run(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "stream=codec_name,sample_rate,channels",
                "-of", "json", "-",
            ],
            input=mp3_slice,
            capture_output=True,
            check=True,
        )
        st_info = json.loads(probe_p.stdout.decode("utf-8"))["streams"][0]
        assert st_info["codec_name"] == "mp3", f"{spec.rm_key} codec={st_info['codec_name']}"
        assert int(st_info["sample_rate"]) == SAMPLE_RATE, f"{spec.rm_key} sr={st_info['sample_rate']}"
        assert int(st_info["channels"]) == 2, f"{spec.rm_key} ch={st_info['channels']}"

        dec_metrics = decode_mp3_f32le_metrics(mp3_slice)
        assert dec_metrics["peak_dbfs"] <= MP3_VERIFIED_PEAK_LIMIT_DBFS, (
            f"{spec.rm_key} peak_dbfs={dec_metrics['peak_dbfs']} > {MP3_VERIFIED_PEAK_LIMIT_DBFS} dBFS!"
        )
        max_allowed_onset = MAX_ONSET_MS_MAP35 if spec.rm_key == "data/sfx/maps/35" else MAX_ONSET_MS_GENERAL
        assert dec_metrics["onset_ms"] <= max_allowed_onset, (
            f"{spec.rm_key} onset_ms={dec_metrics['onset_ms']} > {max_allowed_onset} ms!"
        )
        assert abs(dec_metrics["duration_s"] - spec.target_duration_s) <= (
            MAP35_DURATION_TOL_S if spec.rm_key == "data/sfx/maps/35" else 0.050
        ), f"{spec.rm_key} duration {dec_metrics['duration_s']}s != target {spec.target_duration_s}s"
        assert dec_metrics["lr_diff_rms"] >= 0.005 and dec_metrics["stereo_corr"] <= 0.97, (
            f"{spec.rm_key} lacks true stereo separation: {dec_metrics}"
        )

        digest = sha256_hex(mp3_slice)
        sha_seen.add(digest)
        total_stream_bytes += sz
        verified_tracks.append({
            "rm_key": spec.rm_key,
            "container": f"{ext_file}:{spec.path_id}",
            "offset": off,
            "size_bytes": sz,
            "duration_s": dec_metrics["duration_s"],
            "peak_dbfs": dec_metrics["peak_dbfs"],
            "rms_dbfs": dec_metrics["rms_dbfs"],
            "onset_ms": dec_metrics["onset_ms"],
            "stereo_corr": dec_metrics["stereo_corr"],
            "sha256": digest,
        })

    # Check contiguous packing of all 8 streams in `sharedassets4.assets.resS`
    sa4_spans_sorted = sorted(sa4_spans)
    sa4_total_len = (obb_data_dir / "sharedassets4.assets.resS").stat().st_size
    assert len(sa4_spans_sorted) == 8, f"Expected 8 streams in sa4.resS, got {len(sa4_spans_sorted)}"
    assert sa4_spans_sorted[0][0] == 0 and sa4_spans_sorted[-1][1] == sa4_total_len, "sa4.resS span bounds mismatch!"
    for i in range(len(sa4_spans_sorted) - 1):
        assert sa4_spans_sorted[i][1] == sa4_spans_sorted[i + 1][0], (
            f"Gap/overlap in sa4.resS between {sa4_spans_sorted[i]} and {sa4_spans_sorted[i+1]}"
        )

    total_mib = total_stream_bytes / (1024.0 * 1024.0)
    assert total_stream_bytes <= LOCK02_MUSIC_MAX_BYTES, (
        f"LOCK-02 FAIL: Total music {total_mib:.3f} MiB > {LOCK02_MUSIC_MAX_MIB} MiB!"
    )
    assert len(sha_seen) == 24, f"Expected 24 unique MP3 streams, got {len(sha_seen)}"

    # 4. Verify `level5` (`35` `MapItemConfig` playlists + 100% zero-drift on all non-music bytes!)
    van_l5_prefixes: dict[int, tuple[str, str]] = {}
    van_non_map_hashes: dict[int, str] = {}
    try:
        van_obb = obbp.resolve_default_obb()
        with zipfile.ZipFile(van_obb, "r") as zf:
            van_l5_bytes = zf.read("assets/bin/Data/level5")
        sf_van_l5 = list(UnityPy.load(van_l5_bytes).files.values())[0]
        for pid, o_v in sf_van_l5.objects.items():
            raw_v = o_v.get_raw_data()
            if o_v.type.name == "MonoBehaviour" and len(raw_v) >= 28 and struct.unpack_from("<i", raw_v, 16)[0] == MAP_ITEM_CONFIG_MONOSCRIPT_PID:
                pv = parse_map_item_config_raw(raw_v)
                van_l5_prefixes[pv["levelId"]] = (pv["prefix_sha256"], pv["suffix_sha256"])
            else:
                van_non_map_hashes[pid] = sha256_hex(raw_v)
    except FileNotFoundError:
        pass

    env_l5 = UnityPy.load((obb_data_dir / "level5").read_bytes())
    sf_l5 = list(env_l5.files.values())[0]
    verified_maps: dict[int, list[str]] = {}
    zero_drift_maps = 0

    for pid, obj in sorted(sf_l5.objects.items()):
        raw = obj.get_raw_data()
        if obj.type.name == "MonoBehaviour" and len(raw) >= 28 and struct.unpack_from("<i", raw, 16)[0] == MAP_ITEM_CONFIG_MONOSCRIPT_PID:
            pm = parse_map_item_config_raw(raw)
            lvl = pm["levelId"]
            if lvl == 0:
                assert pm["music"] == [], f"Map 0 music unexpectedly modified: {pm['music']}"
                if 0 in van_l5_prefixes:
                    assert (pm["prefix_sha256"], pm["suffix_sha256"]) == van_l5_prefixes[0]
                continue
            expected_pl = LEVEL5_MAP_PLAYLISTS[lvl]
            assert pm["music"] == expected_pl, f"Map {lvl} music {pm['music']} != {expected_pl}"
            for m_path in pm["music"]:
                assert m_path.lower() in rm_dict, f"Map {lvl} music ref {m_path} missing in ResourceManager!"
            if lvl in van_l5_prefixes:
                assert pm["prefix_sha256"] == van_l5_prefixes[lvl][0], f"Map {lvl} prefix bytes mutated!"
                assert pm["suffix_sha256"] == van_l5_prefixes[lvl][1], f"Map {lvl} suffix bytes mutated!"
                zero_drift_maps += 1
            verified_maps[lvl] = pm["music"]
        elif pid in van_non_map_hashes:
            assert sha256_hex(raw) == van_non_map_hashes[pid], f"Non-MapItemConfig level5:{pid} mutated!"

    assert sorted(verified_maps.keys()) == list(range(1, 36)), f"Missing maps in level5: {sorted(verified_maps.keys())}"

    map35_rec = next(t for t in verified_tracks if t["rm_key"] == "data/sfx/maps/35")
    return {
        "status": "PASS",
        "ress_file_count": len(ress_files),
        "verified_music_streams": len(verified_tracks),
        "unique_sha256_streams": len(sha_seen),
        "total_music_bytes": total_stream_bytes,
        "total_music_mib": round(total_mib, 4),
        "lock02_budget_ceiling_mib": LOCK02_MUSIC_MAX_MIB,
        "sa4_file_id_in_mainData": sa4_fid,
        "sa4_packed_streams": len(sa4_spans_sorted),
        "rm_container_sorted": True,
        "max_measured_peak_dbfs": max(t["peak_dbfs"] for t in verified_tracks),
        "max_measured_onset_ms": max(t["onset_ms"] for t in verified_tracks),
        "map35_duration_s": map35_rec["duration_s"],
        "map35_onset_ms": map35_rec["onset_ms"],
        "map35_peak_dbfs": map35_rec["peak_dbfs"],
        "level5_verified_maps": len(verified_maps),
        "level5_zero_byte_drift_maps": zero_drift_maps,
        "map35_playlist": verified_maps[35],
        "tracks": verified_tracks,
    }


def _run_isolated_integration_self_test(tmp_root: Path, rebuild_cache: bool = False) -> dict[str, Any]:
    """Copy `obb_merged` & `apk_data` to `tmp_root`, apply + verify, and clean up `tmp_root`."""
    src_obb_data = REPO_ROOT / "_build" / "obb_merged" / "assets" / "bin" / "Data"
    src_apk_data = REPO_ROOT / "_build" / "apk_data" / "assets" / "bin" / "Data"

    if tmp_root.exists():
        shutil.rmtree(tmp_root)
    tmp_obb = tmp_root / "obb_data"
    tmp_apk = tmp_root / "apk_data"
    tmp_obb.mkdir(parents=True, exist_ok=True)
    tmp_apk.mkdir(parents=True, exist_ok=True)

    # Copy all needed OBB files (all .resS, 16 GUID containers, sharedassets4.assets, level5) + APK mainData
    for p in src_obb_data.iterdir():
        if p.is_file() and (
            p.name.endswith(".resS")
            or p.name in ("sharedassets4.assets", "level5")
            or any(s.container_name == p.name for s in TRACK_SPECS)
        ):
            shutil.copy2(p, tmp_obb / p.name)
    shutil.copy2(src_apk_data / "mainData", tmp_apk / "mainData")

    apply_res = ensure_and_apply_faz6_music_and_playlists(
        obb_data_dir=tmp_obb,
        apk_data_dir=tmp_apk,
        rebuild_cache=rebuild_cache,
    )
    verify_res = verify_faz6_music_and_playlists(
        obb_data_dir=tmp_obb,
        apk_data_dir=tmp_apk,
    )
    # Idempotency check: apply a second time on already-patched copy and re-verify!
    apply_res_idem = ensure_and_apply_faz6_music_and_playlists(
        obb_data_dir=tmp_obb,
        apk_data_dir=tmp_apk,
        rebuild_cache=False,
    )
    verify_res_idem = verify_faz6_music_and_playlists(
        obb_data_dir=tmp_obb,
        apk_data_dir=tmp_apk,
    )
    return {
        "apply": apply_res,
        "verify": verify_res,
        "idempotent_reapply_status": apply_res_idem["status"],
        "idempotent_reverify_status": verify_res_idem["status"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="UZM-F6-2 24 Stereo .resS Music & level5 Playlist Specialist")
    parser.add_argument("--build-cache", action="store_true", help="Build/verify 24 stereo MP3 cache")
    parser.add_argument("--force-rebuild", action="store_true", help="Force re-synthesis of all 24 tracks")
    parser.add_argument("--self-test", type=Path, default=None, help="Run isolated integration test in temp dir")
    parser.add_argument("--cleanup-self-test", action="store_true", help="Delete temp dir after PASS")
    args = parser.parse_args()

    if args.build_cache:
        m = ensure_faz6_music_cache(force_rebuild=args.force_rebuild)
        print(json.dumps(m["summary"], indent=2, ensure_ascii=False))

    if args.self_test is not None:
        try:
            res = _run_isolated_integration_self_test(args.self_test, rebuild_cache=args.force_rebuild)
            print(json.dumps({
                "status": res["verify"]["status"],
                "idempotent_reverify_status": res["idempotent_reverify_status"],
                "total_music_mib": res["verify"]["total_music_mib"],
                "max_measured_peak_dbfs": res["verify"]["max_measured_peak_dbfs"],
                "max_measured_onset_ms": res["verify"]["max_measured_onset_ms"],
                "map35_duration_s": res["verify"]["map35_duration_s"],
                "map35_onset_ms": res["verify"]["map35_onset_ms"],
                "level5_verified_maps": res["verify"]["level5_verified_maps"],
                "level5_zero_byte_drift_maps": res["verify"]["level5_zero_byte_drift_maps"],
            }, indent=2, ensure_ascii=False))
        finally:
            if args.cleanup_self_test and args.self_test.exists():
                shutil.rmtree(args.self_test)


if __name__ == "__main__":
    main()
