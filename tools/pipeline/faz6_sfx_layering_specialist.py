#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — UZM-F6-3: 98 SFX + 25 Null Enum Repair + T0->T3 Layering Specialist.

Implements `MASTER_TASARIM_PLANI.md` BÖLÜM XII §3 & `ANIMASYON_VE_KINETIK_PLANI.md` BÖLÜM X:
  1. Synthesizes & masters 123 unique "Tutulma & İçten Yanma" (Eclipse & Internal Combustion) MP3 SFX clips
     at `48,000 Hz` (`100%` unique SHA-256 across all 123 clips):
       - `98` vanilla SFX slots (`data/sfx/notifications/notification` + `97` `data/sfx/sounds/*`), preserving
         each GUID container (`path_id = 1`), `m_Format = 2`, `m_Type = 13` (MP3), `m_Stream = 1`, original
         `m_3D` flag, and mono/stereo channel topology (`76` mono, `22` stereo), while deduplicating all 3
         vanilla duplicate groups (`TowerAttackFire != MenuMapClick != notification`,
         `MenuBattleButton != MenuMainClick`, `GameUnlockUnit != GameUpgradeUnit`) and building a strictly
         ascending 10-step D-minor/Dorian crystalline-ember scale for `MenuSkillUp1..10`.
       - `25` newly repaired `SoundFiles` enum clips referenced across the `1,013` `SFXEvent` components in
         APK+OBB that previously resolved to `null` (`MenuSwitchDifficulty`, `MenuUnlockUnit`,
         `GameBuildTower`, `GameSellTower`, `GameVillageUpgrade`, `GameTrebuchetReady`, `UnitAttackWood`,
         `UnitAttackFire`, `MenuUnitUpgradeSelect`, `GameAchievementMake`, `UnitAttackSaber1`,
         `UnitAttackWood1`, `UnitAttackWood2`, `UnitSpawnCommon`, `UnitSpawnCommon1..11`), compact
         (`0.32–0.60 s`, `~4–10 KB`), injected into `sharedassets4.assets` at `path_id = 2001..2025`
         (`class_id = 83` `AudioClip`, `m_Stream = 1` embedded MP3 — `.resS` untouched, `0%` collision with
         `UZM-F6-2` `path_id = 1001..1006`) and registered in sorted `mainData` `ResourceManager` (`path_id = 13`).
  2. Enforces `KİLİT-5` Zero-Latency MP3 Frame Alignment (`leading_silence_ms <= 12.0 ms` << `16.0 ms` ceiling)
     and `True Peak <= -1.05 dBFS` (4x polyphase oversampled ITU-R BS.1770 True Peak + sample peak) on every
     single MP3 clip via `libmp3lame -reservoir 0 -write_xing 0` + MPEG-1 Layer III (`0xFFFB`/`0xFFFA`) leading
     silent-frame stripping and closed-loop `ffmpeg` f32le decode verification.
  3. Applies Zero-Code `T0 -> T3` Harmonic Layering (`SFXEvent` `sharedassets0.assets:323`, `NGUITools.PlaySound`
     `pan -> pitch`) across all `54` playable unit prefabs (`prefabs/units/branch0..5/unit0..8`), keeping all
     `delayFromStart <= 0.010 s` (`<= 16 ms`) and preserving original `ambience` (`CurrentObject = 1`) and
     `onEvent = 0 (Events.OnClick)` triggered by `UnitAnimationEvent.hit()` / `UnitMain.hit()`.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import copy
import hashlib
import json
import math
import os
import shutil
import struct
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np
from scipy import signal
import UnityPy

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

CACHE_DIR = REPO_ROOT / "_build" / "faz6_sfx_cache"
MANIFEST_PATH = CACHE_DIR / "sfx_manifest.json"

SAMPLE_RATE = 48000
KILIT5_SILENCE_HARD_LIMIT_MS = 16.0
KILIT5_SILENCE_TARGET_MS = 12.0
TRUE_PEAK_CEILING_DB = -1.05
TRUE_PEAK_TARGET_DB = -1.22

SA4_REPAIRED_PID_START = 2001
SA4_REPAIRED_PID_END = 2025
AUDIOCLIP_CLASS_ID = 83
SFXEVENT_SCRIPT_PID = 323
UNIT_ANIM_EVENT_SCRIPT_PID = 274

# PE-verified `SFXEventBehaviour.SoundList.SoundFiles` enum constants in `Assembly-CSharp-firstpass.dll`
SOUND_ENUM_FIREBALL_ATTACK_2 = 143     # SoundFiles.FireballAttack2
SOUND_ENUM_FLAMETHROWER_ATTACK_1 = 146 # SoundFiles.FlamethrowerAttack1
SOUND_ENUM_GIANT_ATTACK_1 = 150        # SoundFiles.GiantAttack1
SOUND_ENUM_GIANT_ATTACK_2 = 151        # SoundFiles.GiantAttack2
SOUND_ENUM_MAGIC_ATTACK_1 = 169        # SoundFiles.MagicAttack1

# Full 172-entry `SFXEventBehaviour.SoundList.SoundFiles` enum order from `Assembly-CSharp-firstpass.dll`
SOUNDFILES_ENUM_NAMES: tuple[str, ...] = (
    "MenuTopClick", "MenuMainClick", "MenuMapClick", "MenuSwitchDifficulty", "MenuBattleButton",
    "MenuUnlockUnit", "MenuSkillCompleted", "MenuShopBuy", "MenuSkillUp1", "MenuSkillUp2",
    "MenuSkillUp3", "MenuSkillUp4", "MenuSkillUp5", "MenuSkillUp6", "MenuSkillUp7",
    "MenuSkillUp8", "MenuSkillUp9", "MenuSkillUp10", "GameBuildUnit", "GameUpgradeUnit",
    "GameUpgradeTower", "GameBuildTower", "GameSellTower", "GameVillageCatched", "GameVillageUpgrade",
    "GameTrebuchetReady", "GameTrebuchetStartFire", "GameTrebuchetFly", "GameTrebuchetDestroy", "GameCastleUnitIn",
    "GameCastleEnemyIn", "GameWin", "GameDefeat", "UnitAttackWorker", "UnitAttackWood",
    "UnitAttackMetal", "UnitAttackSlingshot", "UnitAttackBow", "UnitAttackArbalet", "UnitAttackGun",
    "UnitAttackTurret", "UnitAttackSaber", "UnitAttackMetalNeck", "UnitAttackFire", "UnitAttackMagic",
    "UnitAttackCapture", "UnitAttackIce", "UnitAttackBox", "UnitDie", "MenuUnitUpgradeSelect",
    "GameAchievementMake", "UnitAttackMushroom", "UnitAttackSaber1", "UnitAttackSaber2", "UnitAttackSaber3",
    "UnitAttackSaber4", "UnitAttackGun1", "UnitAttackWorker1", "UnitAttackWorker2", "UnitAttackWorker3",
    "UnitAttackWood1", "UnitAttackWood2", "UnitAttackMetal1", "UnitAttackMetal2", "UnitAttackMetal3",
    "UnitAttackMetal4", "TowerAttackFire", "UnitSpawnCommon", "UnitSpawnCommon1", "UnitSpawnCommon2",
    "UnitSpawnCommon3", "UnitSpawnCommon4", "UnitSpawnCommon5", "UnitSpawnCommon6", "UnitSpawnCommon7",
    "UnitSpawnCommon8", "UnitSpawnCommon9", "UnitSpawnCommon10", "UnitSpawnCommon11", "UnitSpawnArcher",
    "UnitSpawnArcher1", "UnitSpawnArcher2", "UnitSpawnArcher3", "UnitSpawnArcher4", "UnitSpawnArcher5",
    "UnitSpawnArcher6", "UnitSpawnMagic", "UnitSpawnMagic1", "UnitSpawnMagic2", "UnitSpawnMagic3",
    "UnitSpawnNinja", "UnitSpawnNinja1", "UnitSpawnNinja2", "UnitSpawnNinja3", "UnitSpawnNinja4",
    "UnitSpawnNinja5", "UnitSpawnNinja6", "GameDefeat1", "GameDefeat2", "GameDefeat3",
    "GameDefeat4", "GameDefeat5", "GameDefeat6", "GameDefeat7", "AxeAttack1",
    "AxeAttack2", "AxeAttack3", "AxeAttack4", "Birds1", "Birds2",
    "Birds3", "BowAttack1", "BowAttack2", "BowAttack3", "BowAttack4",
    "BuildGate1", "BuyMoney1", "BuyMoney2", "BuyNuts1", "BuyNuts2",
    "BuyNuts3", "CannonAttack1", "CannonAttack2", "CapturePoint1", "CrashGate1",
    "Crickets1", "Crickets2", "CrossbowAttack1", "CrossbowAttack2", "CrossbowAttack3",
    "CrossbowAttack4", "CudgelAttack1", "CudgelAttack2", "CudgelAttack3", "CudgelAttack4",
    "Dead1", "Dead2", "Dead3", "Dead4", "FellerWork1",
    "FellerWork2", "FellerWork3", "FireballAttack1", "FireballAttack2", "FireballAttack3",
    "FireballAttack4", "FlamethrowerAttack1", "FlamethrowerAttack2", "FlamethrowerAttack3", "FlamethrowerAttack4",
    "GiantAttack1", "GiantAttack2", "GunAttack1", "GunAttack2", "GunAttack3",
    "GunAttack4", "SawmillWork1", "SlingshotAttack1", "SlingshotAttack2", "SlingshotAttack3",
    "SlingshotAttack4", "TrebuchetAttack1", "TrebuchetBoom1", "Wind1", "SwordAttack1",
    "SwordAttack2", "SwordAttack3", "SwordAttack4", "MushroomAttack1", "MagicAttack1",
    "CaptureAttack1", "CastleExplosion",
)
SOUNDFILES_NAME_TO_INDEX: dict[str, int] = {nm: idx for idx, nm in enumerate(SOUNDFILES_ENUM_NAMES)}

# Canonical 98 existing SFX records: (rm_key, guid, m_Name, m_3D, channels, bitrate_kbps, duration_s)
EXISTING_98_SFX_SPECS: tuple[tuple[str, str, str, bool, int, int, float], ...] = (
    ("data/sfx/notifications/notification", "c96d8cf4407444f81a125ba391df8335", "notification", False, 1, 96, 0.862),
    ("data/sfx/sounds/axeattack1", "8c23fa1934966b747ab6ebb4ddb9f80c", "AxeAttack1", True, 1, 96, 0.496),
    ("data/sfx/sounds/axeattack2", "2832a8bd22d4d7540b355959e51b9dc5", "AxeAttack2", True, 1, 96, 0.496),
    ("data/sfx/sounds/axeattack3", "9c59f92dbe6f17f4db73492702227f6a", "AxeAttack3", True, 1, 96, 0.496),
    ("data/sfx/sounds/axeattack4", "84f3b1973f94ef74d8810be95991d691", "AxeAttack4", True, 1, 96, 0.496),
    ("data/sfx/sounds/birds1", "1b4be999f8a82b04d99404966457621b", "Birds1", True, 1, 80, 7.993),
    ("data/sfx/sounds/birds2", "7143c3f74e86b5940aaa27b6450e926b", "Birds2", True, 1, 64, 7.993),
    ("data/sfx/sounds/birds3", "d8f8e2595e1953a43889b4959d56c847", "Birds3", True, 1, 64, 7.993),
    ("data/sfx/sounds/bowattack1", "0bf7ca274579c39469bdae9ca0dbd58d", "BowAttack1", True, 1, 96, 1.202),
    ("data/sfx/sounds/bowattack2", "6ac0562d04e9c8c4083bca778d8af7b4", "BowAttack2", True, 1, 96, 1.437),
    ("data/sfx/sounds/bowattack3", "e608b3ec9a7ebb0428ac0a34a10d2a92", "BowAttack3", True, 1, 96, 1.045),
    ("data/sfx/sounds/bowattack4", "02706d7ab802cc34cb0ec2b916f7d3ac", "BowAttack4", True, 1, 96, 1.176),
    ("data/sfx/sounds/buildgate1", "46eb6da6faf437b46b90a59b665ddf6d", "BuildGate1", True, 1, 80, 2.273),
    ("data/sfx/sounds/buymoney1", "c5e84ac9b5af4f440a18c2d1622a0e4f", "BuyMoney1", True, 1, 96, 0.627),
    ("data/sfx/sounds/buymoney2", "6fb5c35b65110da42bd643aeec56df0f", "BuyMoney2", True, 1, 96, 1.228),
    ("data/sfx/sounds/buynuts1", "ee98a861d5e24394e8297b69553b5230", "BuyNuts1", True, 1, 96, 0.758),
    ("data/sfx/sounds/buynuts2", "95ba5f5f85a123f4cba8bf61b42fd4b8", "BuyNuts2", True, 1, 96, 0.731),
    ("data/sfx/sounds/buynuts3", "341a8cc54c9fd2344972bbcdb837c7ac", "BuyNuts3", True, 1, 96, 0.653),
    ("data/sfx/sounds/cannonattack1", "f1d42c802b7309e42a3175733dea6661", "CannonAttack1", True, 1, 64, 1.829),
    ("data/sfx/sounds/cannonattack2", "8028134be28352a4699ed5bfabb3018e", "CannonAttack2", True, 1, 80, 1.515),
    ("data/sfx/sounds/captureattack1", "5f39c2e2cd8330943928955c4766a0a7", "CaptureAttack1", True, 1, 96, 0.653),
    ("data/sfx/sounds/capturepoint1", "9bc4e05e599d4c6469116c8b9f2495c0", "CapturePoint1", True, 1, 80, 2.952),
    ("data/sfx/sounds/castleexplosion", "61164ccdb3eb14ccbbd2d1db6435bdd3", "CastleExplosion", True, 2, 96, 6.087),
    ("data/sfx/sounds/crashgate1", "a23cb0525dc98134aaaaa440ee9e4275", "CrashGate1", True, 1, 96, 2.064),
    ("data/sfx/sounds/crickets1", "562c3767e71338f43a5439cb9ebf0ec3", "Crickets1", True, 1, 80, 7.993),
    ("data/sfx/sounds/crickets2", "00c76dfff84214746a4a61a7048126a5", "Crickets2", True, 1, 80, 7.993),
    ("data/sfx/sounds/crossbowattack1", "87b35255fd3cc1348a189ac3d0a31166", "CrossbowAttack1", True, 1, 96, 0.575),
    ("data/sfx/sounds/crossbowattack2", "ec6e8c610ce47b64db159d3929deb52e", "CrossbowAttack2", True, 1, 96, 0.575),
    ("data/sfx/sounds/crossbowattack3", "5338c4b709ba14241b5f3b6ab0188556", "CrossbowAttack3", True, 1, 96, 0.575),
    ("data/sfx/sounds/crossbowattack4", "ac1b961a673edee4b98099eb4c3dc6e1", "CrossbowAttack4", True, 1, 96, 0.575),
    ("data/sfx/sounds/cudgelattack1", "744e0adcbd91861458bf123b3164262c", "CudgelAttack1", True, 1, 96, 0.287),
    ("data/sfx/sounds/cudgelattack2", "c54e12a085e79604a9ba55d8688da7ba", "CudgelAttack2", True, 1, 96, 1.045),
    ("data/sfx/sounds/cudgelattack3", "f9551d69028d494418ee073cb696906c", "CudgelAttack3", True, 1, 96, 0.366),
    ("data/sfx/sounds/cudgelattack4", "5a4e06424df66c34a9c36ba1bd891641", "CudgelAttack4", True, 1, 96, 0.366),
    ("data/sfx/sounds/dead1", "eb56fadc86a7e6042bd1892848ab2128", "Dead1", True, 1, 96, 1.411),
    ("data/sfx/sounds/dead2", "cad2c041c046a5946b4f04b3c53d36fe", "Dead2", True, 1, 96, 0.993),
    ("data/sfx/sounds/dead3", "4d62276f9e74d1842b898f2c2215a7dc", "Dead3", True, 1, 96, 1.071),
    ("data/sfx/sounds/dead4", "fabe6b25876ed1e4cb3286c186778a9b", "Dead4", True, 1, 96, 1.045),
    ("data/sfx/sounds/fellerwork1", "672be4d0e3f698e4fb405a79cb3e3aa8", "FellerWork1", True, 1, 96, 0.522),
    ("data/sfx/sounds/fellerwork2", "7193cddec593988428d061ae5ed1d6cc", "FellerWork2", True, 1, 96, 0.653),
    ("data/sfx/sounds/fellerwork3", "2d8cfc185f4e4924fb767c625c8d73e0", "FellerWork3", True, 1, 96, 0.496),
    ("data/sfx/sounds/fireballattack1", "ef81b5dd583fc3a438a88132141d2872", "FireballAttack1", True, 1, 64, 1.698),
    ("data/sfx/sounds/fireballattack2", "a0bf7f99b9e99ce4db23ef9d459dcafc", "FireballAttack2", True, 1, 64, 1.515),
    ("data/sfx/sounds/fireballattack3", "0e8066565835cf5488fa937994a61166", "FireballAttack3", True, 1, 64, 1.646),
    ("data/sfx/sounds/fireballattack4", "a7fa55036e587834780239519ddbf55d", "FireballAttack4", True, 1, 64, 1.672),
    ("data/sfx/sounds/flamethrowerattack1", "268a3b0ba7924ec44a69b2c9baeddf25", "FlamethrowerAttack1", True, 1, 80, 1.907),
    ("data/sfx/sounds/flamethrowerattack2", "65a83e998e6b3394ba07838ab5cb4458", "FlamethrowerAttack2", True, 1, 80, 1.802),
    ("data/sfx/sounds/flamethrowerattack3", "d1b8379b916f02546ab5b1c718abce0a", "FlamethrowerAttack3", True, 1, 80, 2.116),
    ("data/sfx/sounds/flamethrowerattack4", "b34a78e10ef97b94ea4c8763eabc3e66", "FlamethrowerAttack4", True, 1, 80, 1.959),
    ("data/sfx/sounds/gamebuildunit", "cc3b9dcd7d739764790dde64a3061744", "GameBuildUnit", True, 1, 96, 0.220),
    ("data/sfx/sounds/gamedefeat", "9684a421357db4b649be10085386229c", "GameDefeat", True, 2, 64, 4.519),
    ("data/sfx/sounds/gamedefeat1", "2fd568fb7c81c4c44888f9efe6e0de9e", "GameDefeat1", True, 2, 96, 1.541),
    ("data/sfx/sounds/gamedefeat2", "048ec026334d14ebbbd8991a0ff66e0f", "GameDefeat2", True, 2, 64, 4.519),
    ("data/sfx/sounds/gamedefeat3", "103339cc4b59c443bb6dbea1974fc33f", "GameDefeat3", True, 2, 64, 3.030),
    ("data/sfx/sounds/gamedefeat4", "ad180a4b280c44ad78011121695a11f6", "GameDefeat4", True, 2, 64, 3.030),
    ("data/sfx/sounds/gamedefeat5", "fdae8a56923014bcaa7399b8035fdd2c", "GameDefeat5", True, 2, 64, 3.030),
    ("data/sfx/sounds/gamedefeat6", "0381ffaf9b2d34c72988e36806244795", "GameDefeat6", True, 2, 64, 4.519),
    ("data/sfx/sounds/gamedefeat7", "744b544542d3d4750aeef2914e472353", "GameDefeat7", True, 2, 96, 7.497),
    ("data/sfx/sounds/gametrebuchetdestroy", "e000a6112c69f8842999624c6391c6ab", "GameTrebuchetDestroy", True, 1, 80, 2.220),
    ("data/sfx/sounds/gametrebuchetstartfire", "4512afabc7a7f7e4fab425131de233db", "GameTrebuchetStartFire", True, 1, 64, 2.038),
    ("data/sfx/sounds/gameunlockunit", "7474cf5d91f0ef54ea42d9af26844f4d", "GameUnlockUnit", True, 1, 96, 0.280),
    ("data/sfx/sounds/gameupgradeunit", "c9ef5cd5155693d46a288610f50d6e25", "GameUpgradeUnit", True, 1, 96, 0.280),
    ("data/sfx/sounds/gamewin", "9857439f0dc704ec3a0dafb6293a6cfd", "GameWin", True, 2, 96, 7.941),
    ("data/sfx/sounds/giantattack1", "f381e95f2f3688b4787ceca76210d6e6", "GiantAttack1", True, 1, 96, 0.967),
    ("data/sfx/sounds/giantattack2", "2a134d61def75c140860352963c6ef69", "GiantAttack2", True, 1, 96, 0.862),
    ("data/sfx/sounds/gunattack1", "255bf694160a83142904871f3c1a5d4d", "GunAttack1", True, 1, 96, 1.254),
    ("data/sfx/sounds/gunattack2", "df6d35cbd984cc54eb076f0cacceb165", "GunAttack2", True, 1, 96, 1.149),
    ("data/sfx/sounds/gunattack3", "3abcf828cc043334ba26b1482977bebc", "GunAttack3", True, 1, 80, 1.567),
    ("data/sfx/sounds/gunattack4", "36e1244653cf8174e9655d00412b48a3", "GunAttack4", True, 1, 96, 1.437),
    ("data/sfx/sounds/magicattack1", "d7b21ca4e8789004eb9bbab26352d54e", "MagicAttack1", True, 1, 96, 0.679),
    ("data/sfx/sounds/menubattlebutton", "3d5ad6c7fd0798b42964c46deed4d651", "MenuBattleButton", True, 1, 96, 0.240),
    ("data/sfx/sounds/menumainclick", "fbb9dc231ecacb941aaad9205309aab1", "MenuMainClick", True, 1, 96, 0.140),
    ("data/sfx/sounds/menumapclick", "bc779393d816a094c87edb10ac6afbec", "MenuMapClick", True, 1, 96, 0.480),
    ("data/sfx/sounds/menushopbuy", "14ca96491c12e3a429e69a0ff0ccbacd", "MenuShopBuy", True, 2, 64, 1.358),
    ("data/sfx/sounds/menuskillcompleted", "f4aa1c24c48dd9c40933929018795d00", "MenuSkillCompleted", False, 2, 80, 1.384),
    ("data/sfx/sounds/menuskillup1", "3de0f47f797f4c34bb7e2759c153eea3", "MenuSkillUp1", False, 2, 96, 0.340),
    ("data/sfx/sounds/menuskillup10", "4859e1b625e07474b87be5b581b71dd5", "MenuSkillUp10", False, 2, 96, 0.340),
    ("data/sfx/sounds/menuskillup2", "d4578175743db834ea7687178ffcaa72", "MenuSkillUp2", False, 2, 96, 0.340),
    ("data/sfx/sounds/menuskillup3", "1f3a5147f0f4b2a468f302ff65f84675", "MenuSkillUp3", False, 2, 96, 0.340),
    ("data/sfx/sounds/menuskillup4", "b06dfe5265734d74f95ec2dfc6fb61d7", "MenuSkillUp4", False, 2, 96, 0.340),
    ("data/sfx/sounds/menuskillup5", "a6676149f25fb8348803866c012114aa", "MenuSkillUp5", False, 2, 96, 0.340),
    ("data/sfx/sounds/menuskillup6", "e6ffc020297917049bc291d77e758fe2", "MenuSkillUp6", False, 2, 96, 0.340),
    ("data/sfx/sounds/menuskillup7", "eeba079fd4bc8c644adfb5b80dfb103a", "MenuSkillUp7", False, 2, 96, 0.340),
    ("data/sfx/sounds/menuskillup8", "e39dd8a5450cc0b42bb5242e869f85f5", "MenuSkillUp8", False, 2, 96, 0.340),
    ("data/sfx/sounds/menuskillup9", "839cff724a4ec1849897da55b06b3748", "MenuSkillUp9", False, 2, 96, 0.340),
    ("data/sfx/sounds/menutopclick", "25afdd6dd4792e24e87c82c179bb24f8", "MenuTopClick", True, 1, 96, 0.145),
    ("data/sfx/sounds/mushroomattack1", "99422a08c411bc442a90d31a2fb29d02", "MushroomAttack1", True, 1, 64, 3.056),
    ("data/sfx/sounds/sawmillwork1", "1641f560cb89e7b458e92d156d1eda46", "SawmillWork1", True, 1, 64, 7.993),
    ("data/sfx/sounds/slingshotattack1", "3967ba148b65853409f91a282fc23e07", "SlingshotAttack1", True, 1, 96, 0.392),
    ("data/sfx/sounds/slingshotattack2", "2eb3e2bc0ab76c64b88ee7e30448551c", "SlingshotAttack2", True, 1, 96, 0.470),
    ("data/sfx/sounds/slingshotattack3", "13ae0d0ee2794284fbef35f19ad41766", "SlingshotAttack3", True, 1, 96, 0.731),
    ("data/sfx/sounds/slingshotattack4", "78e2c116f5b48e9498ea3c948c6d8b72", "SlingshotAttack4", True, 1, 96, 0.653),
    ("data/sfx/sounds/swordattack1", "c68da7b7c0a5db241a7bc999c637f23b", "SwordAttack1", True, 1, 64, 1.567),
    ("data/sfx/sounds/swordattack2", "a8ba0bab2a8254f4f8f57569620eaf35", "SwordAttack2", True, 1, 96, 0.784),
    ("data/sfx/sounds/swordattack3", "6413405b758edfc4bb7533b53805063e", "SwordAttack3", True, 1, 96, 0.784),
    ("data/sfx/sounds/swordattack4", "416c7f6d1ad129444900a2a539394716", "SwordAttack4", True, 1, 96, 0.784),
    ("data/sfx/sounds/towerattackfire", "b98a151280e56bf4d81742a9e481fbfe", "TowerAttackFire", True, 1, 96, 0.862),
    ("data/sfx/sounds/wind1", "acabffd4f182a744385490f5e09c883f", "Wind1", True, 1, 64, 32.000),
)

# Canonical 25 repaired `null` `SoundFiles` enum specs:
# (sa4_pid, m_Name, m_3D, channels, bitrate_kbps, duration_s)
REPAIRED_25_SFX_SPECS: tuple[tuple[int, str, bool, int, int, float], ...] = (
    (2001, "MenuSwitchDifficulty", False, 1, 96, 0.360),
    (2002, "MenuUnlockUnit", False, 1, 96, 0.540),
    (2003, "GameBuildTower", False, 1, 96, 0.480),
    (2004, "GameSellTower", False, 1, 96, 0.460),
    (2005, "GameVillageUpgrade", False, 1, 96, 0.560),
    (2006, "GameTrebuchetReady", False, 1, 96, 0.500),
    (2007, "UnitAttackWood", True, 1, 96, 0.400),
    (2008, "UnitAttackFire", True, 1, 96, 0.480),
    (2009, "MenuUnitUpgradeSelect", False, 1, 96, 0.360),
    (2010, "GameAchievementMake", False, 1, 96, 0.600),
    (2011, "UnitAttackSaber1", True, 1, 96, 0.420),
    (2012, "UnitAttackWood1", True, 1, 96, 0.400),
    (2013, "UnitAttackWood2", True, 1, 96, 0.380),
    (2014, "UnitSpawnCommon", True, 1, 96, 0.420),
    (2015, "UnitSpawnCommon1", True, 1, 96, 0.430),
    (2016, "UnitSpawnCommon2", True, 1, 96, 0.440),
    (2017, "UnitSpawnCommon3", True, 1, 96, 0.450),
    (2018, "UnitSpawnCommon4", True, 1, 96, 0.410),
    (2019, "UnitSpawnCommon5", True, 1, 96, 0.460),
    (2020, "UnitSpawnCommon6", True, 1, 96, 0.470),
    (2021, "UnitSpawnCommon7", True, 1, 96, 0.425),
    (2022, "UnitSpawnCommon8", True, 1, 96, 0.445),
    (2023, "UnitSpawnCommon9", True, 1, 96, 0.465),
    (2024, "UnitSpawnCommon10", True, 1, 96, 0.485),
    (2025, "UnitSpawnCommon11", True, 1, 96, 0.505),
)

# Canonical 54 playable unit prefab specs:
# (branch, unit, guid, sfx_pid, go_pid, vanilla_sounds, ambience, base_volume)
PLAYABLE_54_UNIT_SFX_SPECS: tuple[tuple[int, int, str, int, int, tuple[int, ...], int, float], ...] = (
    (0, 0, "8ce4e54ef31a5446d982b749be9672ad", 136, 44, (131, 132, 133, 134), 1, 1.0),
    (0, 1, "19dd0e76f8c99d845b5ea2cf97115238", 140, 29, (131, 132, 133, 134), 1, 1.0),
    (0, 2, "11b0a74c16f4e28468e483467219ad51", 140, 47, (131, 132, 133, 134), 1, 1.0),
    (0, 3, "455a35a4d44666c4d86eb62a59d4a9f1", 142, 29, (104, 105, 106, 107), 1, 1.0),
    (0, 4, "fc7d1fdf7ec502c49ab656459a9440ec", 150, 42, (104, 105, 106, 107), 1, 1.0),
    (0, 5, "cbcc68bfdb228244cb099f060235f319", 158, 19, (104, 105, 106, 107), 1, 1.0),
    (0, 6, "4a254b1fb6d90d84d86349e27b287f94", 128, 4, (104, 105, 106, 107), 1, 1.0),
    (0, 7, "375fcab078050bc41bcf47fc1d3c790e", 140, 6, (104, 105, 106, 107), 1, 1.0),
    (0, 8, "2323e3b0c43633f46b72e9c381d50b25", 148, 34, (104, 105, 106, 107), 1, 1.0),
    (1, 0, "8eb99ebf60e4d4a67ad8c277e7965403", 146, 11, (157, 158, 159, 160), 1, 1.0),
    (1, 1, "55cebb0bfea900e459c871b73a149f05", 150, 11, (111, 112, 113, 114), 1, 1.0),
    (1, 2, "316fb12b5956cb3428b76ad9877503bf", 158, 6, (127, 128, 129, 130), 1, 0.8),
    (1, 3, "d627b96c6c5d82b4cbb8c006a4496719", 154, 49, (152, 153, 154, 155), 1, 1.0),
    (1, 4, "96bcf829091a49344836d0b3ea9d1fc8", 154, 25, (152, 153, 154, 155), 1, 1.0),
    (1, 5, "e5a7476d432fc1548aa1c43a5cbbf2f9", 154, 32, (152, 153, 154, 155), 1, 1.0),
    (1, 6, "9255d5ba1664581449c7fdbe0e9dad1e", 160, 53, (146, 147, 148, 149), 1, 1.0),
    (1, 7, "62a8fcb557e8c7747ab5c027b339d128", 164, 53, (146, 147, 148, 149), 1, 1.0),
    (1, 8, "f60cce3a62e2c5c4d8b0db3db08914bb", 172, 55, (146, 147, 148, 149), 1, 1.0),
    (2, 0, "eeb2529dd7ff14b6885993b940703ee7", 142, 28, (164, 165, 166, 167), 1, 0.65),
    (2, 1, "b47d14d62d3b33e46b112a4a69be1838", 158, 3, (164, 165, 166, 167), 1, 0.65),
    (2, 2, "06ec071913ec11a4ba9aeefe85070324", 174, 44, (164, 165, 166, 167), 1, 0.65),
    (2, 3, "75646c7677120e34f84f72a1e950c070", 136, 5, (131, 132, 133, 134), 1, 1.0),
    (2, 4, "3cbcfa78137187f4c831caad09eab05d", 156, 26, (131, 132, 133, 134), 1, 1.0),
    (2, 5, "3cbf2e6ba3e16f24b8001ea61b1c3fa1", 168, 9, (131, 132, 133, 134), 1, 1.0),
    (2, 6, "24059b57059f51640a5967c0efd49e12", 182, 26, (164, 165, 166, 167), 1, 0.65),
    (2, 7, "9586c7ec4e3dc1c4680b4ff29ae70df1", 202, 1, (164, 165, 166, 167), 1, 0.65),
    (2, 8, "00f32428321d9194cb1c3e321d9ea1e0", 238, 37, (164, 165, 166, 167), 1, 0.65),
    (3, 0, "3687cdad10bf3484292d59ba1d80987d", 140, 38, (169,), 1, 1.0),
    (3, 1, "f708711e3aab244498506706a4c43f9b", 156, 12, (169,), 1, 1.0),
    (3, 2, "a5771a546242ecb4ba6a07cad030873f", 172, 51, (169,), 1, 1.0),
    (3, 3, "2ac46ec8d0a42674db3d396a22e59622", 142, 26, (142, 143, 144, 145), 1, 1.0),
    (3, 4, "6d185a82b9021a4439f44a8803409bcd", 166, 18, (142, 143, 144, 145), 1, 1.0),
    (3, 5, "704b1e85c7d81b44eb146a34802dd555", 170, 36, (142, 143, 144, 145), 1, 1.0),
    (3, 6, "5066b562196ba45179b68542f5ff7eb8", 132, 5, (170,), 1, 1.0),
    (3, 7, "4bbc113e76c51ef4ca6e39a489ab024c", 140, 22, (170,), 1, 1.0),
    (3, 8, "6412dc3af79cb78409aaf576ccd49600", 144, 5, (170,), 1, 1.0),
    (4, 0, "623070d93ad8b478484a4de50f9066ea", 230, 22, (164, 165, 166, 167), 1, 0.65),
    (4, 1, "e69a986f50404114ea90776e76baac49", 242, 5, (164, 165, 166, 167), 1, 0.65),
    (4, 2, "1496bb31ecf5d4c48ba4a79b166b8d63", 254, 55, (164, 165, 166, 167), 1, 0.65),
    (4, 3, "272d29927e98fe742b87781326df1c71", 222, 11, (131, 132, 133, 134), 1, 1.0),
    (4, 4, "642896be0fc7d834fa2b1c1d06c6c8b2", 230, 72, (131, 132, 133, 134), 1, 1.0),
    (4, 5, "9dff4a7301cda1d41b0af091abade20e", 246, 52, (131, 132, 133, 134), 1, 1.0),
    (4, 6, "150a0bbb5860d4847ae958ffe31bbbc2", 138, 24, (104, 105, 106, 107), 1, 1.0),
    (4, 7, "1b3a333108835f1418ed7aa7c1782667", 154, 29, (104, 105, 106, 107), 1, 1.0),
    (4, 8, "f80a21b89059d9a48b74ed9cd2e921b3", 162, 36, (104, 105, 106, 107), 1, 1.0),
    (5, 0, "bbd641f6a92f96e478936651179d3291", 189, 42, (121, 122), 1, 1.0),
    (5, 1, "2d944b46ae885d545b1a536c1a582483", 194, 7, (121, 122), 1, 1.0),
    (5, 2, "dd40145f8cb312745999531d148be5ef", 200, 65, (121, 122), 1, 1.0),
    (5, 3, "af13f946b1cfe6441a2d475c17ae16a4", 194, 69, (150, 151), 1, 1.0),
    (5, 4, "bc02c9c290ec21f4b9895ee6038763b7", 211, 72, (150, 151), 1, 1.0),
    (5, 5, "163313a6ca8311b48926afb5749d9955", 225, 75, (150, 151), 1, 1.0),
    (5, 6, "25d09f826a24871499579eca31b7b1e2", 150, 43, (150, 151), 1, 1.0),
    (5, 7, "81e893fdacbe219429d899d9a33cc3bd", 170, 4, (150, 151), 1, 1.0),
    (5, 8, "8de9ad6fae33c4c4a81384a69b8f7b31", 170, 21, (150, 151), 1, 1.0),
)


# -----------------------------------------------------------------------------
# Helper Utilities: Hashing, Paths, DSP Primitives & Acoustic Synthesis
# -----------------------------------------------------------------------------
def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def _seed_from_key(key: str) -> int:
    return int.from_bytes(hashlib.blake2b(key.encode("utf-8"), digest_size=8).digest(), "little")


def _resolve_data_dir(p: Path | str) -> Path:
    path = Path(p)
    sub = path / "assets" / "bin" / "Data"
    if sub.is_dir():
        return sub
    return path


def _ensure_external_file_id(sf: Any, target_file_name: str) -> int:
    for idx, ext in enumerate(sf.externals, start=1):
        ename = ext.path.replace("archive:/", "").split("/")[-1]
        if ename == target_file_name:
            return idx
    if not sf.externals:
        raise RuntimeError(f"Cannot append external '{target_file_name}' on empty externals list")
    proto = copy.copy(sf.externals[0])
    proto.guid = b"\x00" * 16
    proto.type = 0
    proto.temp_empty = ""
    proto.path = target_file_name
    if hasattr(proto, "name"):
        try:
            proto.name = target_file_name
        except Exception:
            pass
    sf.externals.append(proto)
    return len(sf.externals)


def _bandpass(sig: np.ndarray, low_hz: float, high_hz: float, order: int = 2) -> np.ndarray:
    nyq = 0.5 * SAMPLE_RATE
    lo = max(18.0 / nyq, min(0.92, low_hz / nyq))
    hi = max(lo + 0.01, min(0.97, high_hz / nyq))
    sos = signal.butter(order, [lo, hi], btype="bandpass", output="sos")
    return signal.sosfilt(sos, sig).astype(np.float32)


def _lowpass(sig: np.ndarray, cutoff_hz: float, order: int = 2) -> np.ndarray:
    nyq = 0.5 * SAMPLE_RATE
    wn = max(25.0 / nyq, min(0.96, cutoff_hz / nyq))
    sos = signal.butter(order, wn, btype="lowpass", output="sos")
    return signal.sosfilt(sos, sig).astype(np.float32)


def _highpass(sig: np.ndarray, cutoff_hz: float, order: int = 2) -> np.ndarray:
    nyq = 0.5 * SAMPLE_RATE
    wn = max(18.0 / nyq, min(0.92, cutoff_hz / nyq))
    sos = signal.butter(order, wn, btype="highpass", output="sos")
    return signal.sosfilt(sos, sig).astype(np.float32)


def _modal_bank(
    t: np.ndarray,
    freqs: list[float],
    decays: list[float],
    amps: list[float],
    phases: list[float] | None = None,
    pitch_drop: float = 0.0,
    drop_rate: float = 28.0,
) -> np.ndarray:
    out = np.zeros_like(t, dtype=np.float32)
    if phases is None:
        phases = [0.0] * len(freqs)
    for f0, d, a, ph in zip(freqs, decays, amps, phases):
        if pitch_drop != 0.0:
            inst_phase = 2.0 * math.pi * f0 * (
                t + (pitch_drop / drop_rate) * (1.0 - np.exp(-drop_rate * t))
            ) + ph
        else:
            inst_phase = 2.0 * math.pi * f0 * t + ph
        out += (a * np.sin(inst_phase) * np.exp(-d * t)).astype(np.float32)
    return out


def _crackle_train(
    n: int,
    rng: np.random.Generator,
    count: int,
    t_start: float,
    t_end: float,
    band_lo: float,
    band_hi: float,
    amp: float = 1.0,
) -> np.ndarray:
    imp = np.zeros(n, dtype=np.float32)
    i0 = max(0, min(n - 1, int(t_start * SAMPLE_RATE)))
    i1 = max(i0 + 1, min(n, int(t_end * SAMPLE_RATE)))
    positions = rng.integers(i0, i1, size=max(1, count))
    polarities = rng.choice(np.array([-1.0, 1.0], dtype=np.float32), size=len(positions))
    weights = rng.uniform(0.35, 1.0, size=len(positions)).astype(np.float32)
    for pos, pol, w in zip(positions, polarities, weights):
        decay_t = (pos - i0) / max(1, (i1 - i0))
        imp[pos] += pol * w * (1.0 - 0.68 * decay_t)
    # Short resonant grain kernel before bandpass
    grain_len = min(n, int(0.0045 * SAMPLE_RATE))
    gk = np.exp(-np.linspace(0.0, 6.0, grain_len, dtype=np.float32))
    burst = signal.lfilter(gk, [1.0], imp).astype(np.float32)
    return (_bandpass(burst, band_lo, band_hi, order=2) * amp).astype(np.float32)


def _stereo_widen_fdn(mono: np.ndarray, width: float = 0.42, tail_ms: float = 34.0) -> np.ndarray:
    """Decorrelated dual-tap early reflection stereo stage for rich 2ch Eclipse signatures."""
    n = len(mono)
    d_l = max(1, int(0.0113 * SAMPLE_RATE))
    d_r = max(1, int(0.0179 * SAMPLE_RATE))
    d_l2 = max(1, int((tail_ms * 0.001) * SAMPLE_RATE))
    d_r2 = max(1, int((tail_ms * 0.00137) * SAMPLE_RATE))
    side_src = _bandpass(mono, 220.0, 6500.0, order=1)
    left = mono.copy()
    right = mono.copy()
    if d_l < n:
        left[d_l:] += width * 0.55 * side_src[:-d_l]
    if d_r < n:
        right[d_r:] -= width * 0.55 * side_src[:-d_r]
    if d_l2 < n:
        left[d_l2:] -= width * 0.28 * side_src[:-d_l2]
    if d_r2 < n:
        right[d_r2:] += width * 0.28 * side_src[:-d_r2]
    return np.column_stack([left, right]).astype(np.float32)


def _classify_clip(name: str) -> tuple[str, float]:
    """Return `(category, target_lufs)` per `MASTER_TASARIM_PLANI.md` BÖLÜM XII §3."""
    nl = name.lower()
    if nl == "castleexplosion":
        return ("siege_explosion", -7.5)
    if nl in ("gametrebuchetdestroy", "gametrebuchetstartfire", "gametrebuchetready"):
        return ("siege_trebuchet", -8.5)
    if nl == "gamewin":
        return ("result_win", -8.5)
    if nl.startswith("gamedefeat"):
        return ("result_defeat", -8.8)
    if nl.startswith("menuskillup"):
        return ("skill_scale", -8.5)
    if nl == "menuskillcompleted":
        return ("skill_complete", -8.2)
    if nl in ("menushopbuy", "buymoney1", "buymoney2", "buynuts1", "buynuts2", "buynuts3"):
        return ("economy_shop", -8.5)
    if nl in (
        "notification", "menutopclick", "menumainclick", "menumapclick", "menubattlebutton",
        "menuswitchdifficulty", "menuunitupgradeselect", "gameachievementmake",
        "gamebuildunit", "gameunlockunit", "gameupgradeunit", "menuunlockunit",
        "gamebuildtower", "gameselltower", "gamevillageupgrade",
    ):
        return ("ui_seal", -8.8)
    if nl in ("buildgate1", "crashgate1", "captureattack1", "capturepoint1"):
        return ("tactical_gate_capture", -12.0)
    if nl.startswith(("axeattack", "swordattack", "cudgelattack", "unitattackwood", "unitattacksaber")):
        return ("melee_carbon", -16.0)
    if nl.startswith(("bowattack", "crossbowattack", "slingshotattack")):
        return ("ranged_string", -17.0)
    if nl.startswith(("gunattack", "cannonattack")):
        return ("powder_artillery", -16.0)
    if nl.startswith(("fireballattack", "flamethrowerattack", "towerattackfire", "unitattackfire")):
        return ("ember_flame", -16.0)
    if nl.startswith(("giantattack", "magicattack", "mushroomattack")):
        return ("eclipse_heavy_magic", -16.0)
    if nl.startswith("dead"):
        return ("death_quench", -17.0)
    if nl.startswith("unitspawncommon"):
        return ("unit_spawn", -16.5)
    if nl.startswith(("fellerwork", "sawmillwork")):
        return ("worker_economy", -18.0)
    if nl.startswith(("wind", "crickets", "birds")):
        return ("eclipse_ambience", -20.0)
    raise ValueError(f"Unclassified SFX clip name: {name}")


def _extract_variation_index(name: str) -> int:
    digits = ""
    for ch in reversed(name):
        if ch.isdigit():
            digits = ch + digits
        else:
            break
    return int(digits) if digits else 0


def _synthesize_eclipse_waveform(
    name: str,
    channels: int,
    duration_s: float,
) -> tuple[np.ndarray, str, float]:
    """Synthesize a high-density 48 kHz 'Tutulma & İçten Yanma' waveform starting at t=0.000 s."""
    category, target_lufs = _classify_clip(name)
    nl = name.lower()
    var_idx = _extract_variation_index(name)
    rng = np.random.default_rng(_seed_from_key(f"eclipse_faz6_v1::{name}"))

    n = max(int(round(duration_s * SAMPLE_RATE)), int(0.08 * SAMPLE_RATE))
    t = np.arange(n, dtype=np.float32) / float(SAMPLE_RATE)
    detune = 1.0 + float(rng.uniform(-0.045, 0.045)) + 0.028 * ((var_idx % 5) - 2)

    noise_white = rng.standard_normal(n).astype(np.float32)
    mono = np.zeros(n, dtype=np.float32)
    stereo_out: np.ndarray | None = None

    # Immediate t=0 click-free 1.6 ms transient onset + smooth tail fade-out
    onset_samp = max(8, int(0.0016 * SAMPLE_RATE))
    onset_env = np.ones(n, dtype=np.float32)
    onset_env[:onset_samp] = 0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, onset_samp, dtype=np.float32)))

    if category == "melee_carbon":
        # Shou Sugi Ban charred oak impact + fracturing bark + hot ember ring
        if "axe" in nl or nl in ("unitattackwood", "unitattackwood1"):
            f_base = 132.0 * detune
            wood = _modal_bank(
                t,
                [f_base, f_base * 1.63, f_base * 2.41, f_base * 3.85],
                [26.0, 38.0, 52.0, 74.0],
                [0.85, 0.52, 0.34, 0.18],
                pitch_drop=0.45,
                drop_rate=42.0,
            )
            transient = _bandpass(noise_white, 450.0, 3600.0) * np.exp(-68.0 * t) * 0.95
            bark = _crackle_train(n, rng, 14 + var_idx * 2, 0.002, min(0.14, duration_s * 0.6), 1100.0, 4800.0, 0.62)
            ember_ring = _modal_bank(t, [2180.0 * detune, 2890.0 * detune], [14.0, 19.0], [0.11, 0.07])
            mono = np.tanh((wood + transient + bark + ember_ring) * 1.45)
        elif "sword" in nl or "saber" in nl:
            f_blade = (540.0 if "sword" in nl else 660.0) * detune
            wood_core = _modal_bank(t, [165.0 * detune, 290.0 * detune], [34.0, 48.0], [0.58, 0.35], pitch_drop=0.35)
            blade = _modal_bank(
                t,
                [f_blade, f_blade * 1.94, f_blade * 2.87, f_blade * 4.12, f_blade * 5.68],
                [13.0, 16.5, 22.0, 29.0, 38.0],
                [0.42, 0.34, 0.25, 0.16, 0.11],
            )
            whoosh = _bandpass(noise_white, 1400.0, 6800.0) * np.exp(-32.0 * t) * 0.72
            sparks = _crackle_train(n, rng, 12, 0.001, min(0.18, duration_s * 0.55), 2400.0, 7600.0, 0.45)
            mono = np.tanh((wood_core + blade + whoosh + sparks) * 1.35)
        else:
            # Cudgel / UnitAttackWood2 (bone-charcoal / dense charred club)
            f_club = (108.0 if nl != "unitattackwood2" else 185.0) * detune
            club = _modal_bank(
                t,
                [f_club, f_club * 1.52, f_club * 2.18, f_club * 3.14],
                [22.0 if var_idx != 2 else 11.0, 35.0, 50.0, 68.0],
                [0.92, 0.58, 0.36, 0.22],
                pitch_drop=0.52,
                drop_rate=46.0,
            )
            thwack = _bandpass(noise_white, 280.0, 2600.0) * np.exp(-75.0 * t) * 0.90
            shell = _crackle_train(n, rng, 10 + var_idx * 3, 0.002, min(0.22, duration_s * 0.7), 900.0, 4200.0, 0.55)
            mono = np.tanh((club + thwack + shell) * 1.50)

    elif category == "ranged_string":
        # Taut charred bowstring + aerodynamic air rip + brief ember sizzle
        if "crossbow" in nl:
            latch = _bandpass(noise_white, 1800.0, 5800.0) * np.exp(-130.0 * t) * 0.95
            prod = _modal_bank(
                t,
                [245.0 * detune, 492.0 * detune, 748.0 * detune, 1340.0 * detune],
                [26.0, 34.0, 44.0, 38.0],
                [0.68, 0.40, 0.26, 0.22],
                pitch_drop=-0.18,
                drop_rate=30.0,
            )
            bolt_air = _bandpass(noise_white, 1200.0, 5200.0) * np.exp(-19.0 * t) * 0.52
            sizzle = _bandpass(noise_white, 4200.0, 9200.0) * np.exp(-14.0 * t) * 0.24
            mono = np.tanh((latch + prod + bolt_air + sizzle) * 1.38)
        elif "slingshot" in nl:
            snap = _bandpass(noise_white, 600.0, 4200.0) * np.exp(-90.0 * t) * 0.88
            band_twang = _modal_bank(
                t,
                [172.0 * detune, 268.0 * detune, 415.0 * detune],
                [20.0, 28.0, 38.0],
                [0.76, 0.44, 0.25],
                pitch_drop=0.65,
                drop_rate=24.0,
            )
            whip = _bandpass(noise_white, 1600.0, 6400.0) * np.exp(-22.0 * np.maximum(0.0, t - 0.012)) * 0.48
            mono = np.tanh((snap + band_twang + whip) * 1.35)
        else:
            # BowAttack1..4
            f_str = 168.0 * detune
            string_pluck = _modal_bank(
                t,
                [f_str, f_str * 2.01, f_str * 3.03, f_str * 4.08],
                [12.0, 16.0, 22.0, 30.0],
                [0.72, 0.45, 0.28, 0.16],
                pitch_drop=-0.14,
                drop_rate=22.0,
            )
            fletch = _bandpass(noise_white, 950.0, 4600.0) * np.exp(-14.0 * t) * 0.58
            ember_hiss = _bandpass(noise_white, 3800.0, 8800.0) * np.exp(-9.5 * t) * 0.25
            crackle = _crackle_train(n, rng, 9, 0.003, min(0.25, duration_s * 0.45), 2200.0, 6500.0, 0.34)
            mono = np.tanh((string_pluck + fletch + ember_hiss + crackle) * 1.32)

    elif category == "powder_artillery":
        # Cast-iron pressure detonation + 38-65 Hz seismic sub-bass + hot shrapnel
        is_cannon = "cannon" in nl
        sub_f = (44.0 if is_cannon else 68.0) * detune
        sub = _modal_bank(
            t,
            [sub_f, sub_f * 1.48, sub_f * 2.35, 310.0 * detune],
            [6.5 if is_cannon else 11.0, 10.0, 16.0, 24.0],
            [0.98, 0.64, 0.42, 0.30],
            pitch_drop=0.60,
            drop_rate=26.0,
        )
        blast = _bandpass(noise_white, 90.0, 2800.0) * np.exp((-5.2 if is_cannon else -8.5) * t) * 0.92
        crack = _bandpass(noise_white, 1500.0, 7500.0) * np.exp(-55.0 * t) * 0.85
        shrapnel = _crackle_train(n, rng, 22 if is_cannon else 14, 0.010, min(0.85, duration_s * 0.7), 1800.0, 7800.0, 0.46)
        mono = np.tanh((sub + blast + crack + shrapnel) * 1.55)

    elif category == "siege_trebuchet":
        if nl == "gametrebuchetstartfire":
            # Taut Shou Sugi Ban arm release + counterweight drop + sling sweep
            creak = _modal_bank(
                t,
                [92.0, 138.0, 214.0, 342.0],
                [4.2, 5.5, 7.0, 9.5],
                [0.72, 0.50, 0.36, 0.24],
                pitch_drop=0.35,
                drop_rate=10.0,
            )
            drop_sub = _modal_bank(t, [46.0, 72.0], [5.8, 8.2], [0.85, 0.48], pitch_drop=0.45, drop_rate=18.0)
            whoosh_env = np.exp(-((t - 0.16) ** 2) / (2.0 * (0.14 ** 2))).astype(np.float32) + 0.55 * np.exp(-12.0 * t)
            sling = _bandpass(noise_white, 180.0, 2600.0) * whoosh_env * 0.78
            crackle = _crackle_train(n, rng, 24, 0.002, 0.90, 900.0, 4800.0, 0.48)
            mono = np.tanh((creak + drop_sub + sling + crackle) * 1.45)
        elif nl == "gametrebuchetdestroy":
            # Seismic basalt boulder impact + shattering carbon debris + crater sizzle
            seismic = _modal_bank(
                t,
                [39.0, 54.0, 86.0, 142.0],
                [3.8, 5.0, 7.5, 12.0],
                [1.05, 0.75, 0.52, 0.36],
                pitch_drop=0.55,
                drop_rate=20.0,
            )
            shock = _bandpass(noise_white, 80.0, 3400.0) * np.exp(-4.4 * t) * 0.90
            debris = _crackle_train(n, rng, 34, 0.004, min(1.5, duration_s * 0.8), 700.0, 5800.0, 0.62)
            sizzle = _bandpass(noise_white, 3200.0, 8400.0) * np.exp(-2.2 * t) * 0.26
            mono = np.tanh((seismic + shock + debris + sizzle) * 1.55)
        else:
            # GameTrebuchetReady: 260 ms diamond-ring reticle awakening + forged iron lock
            iron_lock = _bandpass(noise_white, 900.0, 4800.0) * np.exp(-65.0 * t) * 0.75
            ring = _modal_bank(
                t,
                [293.66, 587.33, 880.0, 1174.66, 1760.0],
                [7.5, 8.5, 10.0, 12.5, 16.0],
                [0.58, 0.52, 0.36, 0.28, 0.18],
            )
            sub_pulse = _modal_bank(t, [73.42, 146.83], [11.0, 14.0], [0.55, 0.35])
            mono = np.tanh((iron_lock + ring + sub_pulse) * 1.32)

    elif category == "siege_explosion":
        # CastleExplosion (6.087s Stereo -7 LUFS): 35-55 Hz seismic basalt-magma shockwave + fortress collapse
        seismic = _modal_bank(
            t,
            [36.5, 48.0, 68.0, 104.0, 158.0],
            [0.85, 1.15, 1.65, 2.40, 3.50],
            [1.15, 0.92, 0.68, 0.48, 0.34],
            pitch_drop=0.42,
            drop_rate=12.0,
        )
        corona_crack = _bandpass(noise_white, 350.0, 6800.0) * np.exp(-9.0 * t) * 1.05
        rumble_l = _lowpass(rng.standard_normal(n).astype(np.float32), 420.0) * np.exp(-0.58 * t) * 0.95
        rumble_r = _lowpass(rng.standard_normal(n).astype(np.float32), 420.0) * np.exp(-0.58 * t) * 0.95
        timber_l = _crackle_train(n, rng, 65, 0.015, 4.6, 350.0, 4600.0, 0.72)
        timber_r = _crackle_train(n, rng, 65, 0.020, 4.8, 380.0, 4900.0, 0.72)
        ash_hiss = _bandpass(noise_white, 2400.0, 7800.0) * np.exp(-0.72 * t) * 0.28
        left = np.tanh((seismic + corona_crack + rumble_l + timber_l + ash_hiss) * 1.65)
        right = np.tanh((seismic + corona_crack * 0.96 + rumble_r + timber_r + ash_hiss * 0.94) * 1.65)
        stereo_out = np.column_stack([left, right]).astype(np.float32)

    elif category == "ember_flame":
        # Roaring internal-combustion bellows + pressurized plasma-ember burst
        mod_f = (7.5 + 1.8 * var_idx)
        flutter = (0.72 + 0.28 * np.sin(2.0 * math.pi * mod_f * t)).astype(np.float32)
        if "flamethrower" in nl:
            env = (1.0 - 0.55 * (t / max(0.2, duration_s))) * np.exp(-1.15 * t)
            jet_lo = _bandpass(noise_white, 130.0, 820.0) * flutter * env * 0.92
            jet_hi = _bandpass(noise_white, 1100.0, 5600.0) * env * 0.58
            ign = _modal_bank(t, [82.0 * detune, 164.0 * detune], [14.0, 22.0], [0.65, 0.35], pitch_drop=0.4)
            coals = _crackle_train(n, rng, 36, 0.002, duration_s * 0.88, 1600.0, 7200.0, 0.52)
            mono = np.tanh((ign + jet_lo + jet_hi + coals) * 1.42)
        elif nl == "towerattackfire":
            # Distinct turret hearth-cannon plasma launch (unique vs MenuMapClick & notification)
            hearth = _modal_bank(
                t,
                [96.0, 192.0, 318.0, 512.0],
                [8.0, 11.0, 15.0, 22.0],
                [0.88, 0.54, 0.38, 0.24],
                pitch_drop=0.50,
                drop_rate=24.0,
            )
            plasma = _bandpass(noise_white, 260.0, 3800.0) * flutter * np.exp(-4.2 * t) * 0.82
            sparks = _crackle_train(n, rng, 20, 0.003, 0.65, 2100.0, 7500.0, 0.50)
            mono = np.tanh((hearth + plasma + sparks) * 1.48)
        else:
            # FireballAttack1..4 / UnitAttackFire
            bellows = _bandpass(noise_white, 150.0, 1450.0) * flutter * np.exp(-2.8 * t) * 0.90
            flare = _bandpass(noise_white, 1600.0, 6400.0) * np.exp(-5.5 * t) * 0.56
            thump = _modal_bank(t, [74.0 * detune, 138.0 * detune], [10.0, 16.0], [0.78, 0.44], pitch_drop=0.45)
            coals = _crackle_train(n, rng, 24, 0.002, min(1.2, duration_s * 0.8), 1800.0, 7200.0, 0.48)
            mono = np.tanh((thump + bellows + flare + coals) * 1.42)

    elif category == "eclipse_heavy_magic":
        if "giant" in nl:
            # Tectonic basalt-trunk ground slam (38-58 Hz sub-impact + heavy stone-wood crush)
            f_sub = (43.0 if var_idx == 1 else 38.0)
            slam = _modal_bank(
                t,
                [f_sub, f_sub * 1.52, 98.0 * detune, 168.0 * detune],
                [5.2, 7.0, 12.0, 20.0],
                [1.05, 0.72, 0.50, 0.32],
                pitch_drop=0.48,
                drop_rate=22.0,
            )
            basalt = _bandpass(noise_white, 75.0, 1900.0) * np.exp(-9.5 * t) * 0.85
            grit = _crackle_train(n, rng, 18, 0.003, min(0.55, duration_s * 0.75), 550.0, 3600.0, 0.52)
            mono = np.tanh((slam + basalt + grit) * 1.52)
        elif "magic" in nl:
            # Diamond-ring crystalline eclipse resonance (D-minor quartz partials + warm corona shimmer)
            crystal = _modal_bank(
                t,
                [293.66, 440.0, 587.33, 880.0, 1396.91, 2093.0],
                [5.5, 6.2, 7.0, 8.8, 11.5, 15.0],
                [0.52, 0.44, 0.48, 0.36, 0.24, 0.16],
            )
            corona_air = _bandpass(noise_white, 2200.0, 8200.0) * np.exp(-8.5 * t) * 0.38
            sub_anchor = _modal_bank(t, [146.83], [9.0], [0.45])
            mono = np.tanh((crystal + corona_air + sub_anchor) * 1.28)
        else:
            # MushroomAttack1: pressurized dark spore eruption + hollow charred trunk resonance
            hollow = _modal_bank(
                t,
                [78.0, 117.0, 196.0, 312.0],
                [1.8, 2.2, 3.1, 4.5],
                [0.72, 0.56, 0.42, 0.26],
                pitch_drop=0.25,
                drop_rate=8.0,
            )
            puff = _bandpass(noise_white, 190.0, 2400.0) * np.exp(-1.55 * t) * 0.76
            spores = _crackle_train(n, rng, 38, 0.004, duration_s * 0.85, 1400.0, 5800.0, 0.42)
            mono = np.tanh((hollow + puff + spores) * 1.38)

    elif category == "tactical_gate_capture":
        if nl == "buildgate1":
            rumble = _lowpass(noise_white, 360.0) * np.exp(-1.35 * t) * 0.78
            iron_seal = _modal_bank(
                t,
                [82.41, 164.81, 247.0, 494.0, 740.0],
                [3.2, 4.0, 5.2, 7.8, 11.0],
                [0.75, 0.52, 0.40, 0.28, 0.18],
            )
            chains = _crackle_train(n, rng, 28, 0.002, 1.75, 950.0, 5400.0, 0.56)
            mono = np.tanh((rumble + iron_seal + chains) * 1.44)
        elif nl == "crashgate1":
            smash = _modal_bank(t, [52.0, 88.0, 146.0], [3.5, 5.0, 8.0], [0.95, 0.65, 0.45], pitch_drop=0.5)
            blast = _bandpass(noise_white, 110.0, 3200.0) * np.exp(-2.4 * t) * 0.82
            splinters = _crackle_train(n, rng, 36, 0.002, 1.65, 650.0, 5200.0, 0.68)
            mono = np.tanh((smash + blast + splinters) * 1.50)
        elif nl == "captureattack1":
            # 450 ms ascending corona-sweep soul-brand
            sweep_phase = 2.0 * math.pi * (220.0 * t + 320.0 * (t ** 2))
            sweep = (0.58 * np.sin(sweep_phase) + 0.34 * np.sin(1.5 * sweep_phase)) * np.exp(-4.8 * t)
            brand_hit = _bandpass(noise_white, 900.0, 6200.0) * np.exp(-14.0 * t) * 0.62
            mono = np.tanh((sweep + brand_hit) * 1.35).astype(np.float32)
        else:
            # CapturePoint1: village stump concentric hearth seal chord (D3-A3-D4-A4-D5)
            seal = _modal_bank(
                t,
                [146.83, 220.0, 293.66, 440.0, 587.33, 880.0],
                [1.2, 1.4, 1.6, 2.0, 2.5, 3.2],
                [0.62, 0.48, 0.52, 0.38, 0.32, 0.22],
            )
            hearth_roar = _bandpass(noise_white, 140.0, 1800.0) * np.exp(-1.4 * t) * 0.56
            sparks = _crackle_train(n, rng, 26, 0.003, 2.2, 1800.0, 6800.0, 0.40)
            mono = np.tanh((seal + hearth_roar + sparks) * 1.38)

    elif category == "death_quench":
        # 16-piece charred wood fracture + Ember Quench hiss + dry ash fall
        snap_body = _modal_bank(
            t,
            [118.0 * detune, 192.0 * detune, 315.0 * detune],
            [14.0, 20.0, 28.0],
            [0.78, 0.48, 0.32],
            pitch_drop=0.40,
        )
        fractures = _crackle_train(n, rng, 16, 0.001, min(0.32, duration_s * 0.45), 750.0, 4800.0, 0.78)
        quench_env = np.exp(-3.4 * t).astype(np.float32)
        quench_hiss = _bandpass(noise_white, 2200.0, 7600.0) * quench_env * 0.52
        ash = _bandpass(noise_white, 400.0, 1800.0) * np.exp(-5.0 * t) * 0.35
        mono = np.tanh((snap_body + fractures + quench_hiss + ash) * 1.40)

    elif category == "unit_spawn":
        # 12 distinct charred-oak troop muster stamps (UnitSpawnCommon, UnitSpawnCommon1..11)
        f0 = (112.0 + 9.5 * var_idx) * detune
        stamp1 = _modal_bank(
            t,
            [f0, f0 * 1.58, f0 * 2.42],
            [18.0, 26.0, 38.0],
            [0.82, 0.48, 0.28],
            pitch_drop=0.38,
        )
        # Staggered second boot/weapon settle at 75..125 ms
        d2 = int((0.072 + 0.004 * var_idx) * SAMPLE_RATE)
        stamp2 = np.zeros(n, dtype=np.float32)
        if d2 < n:
            t2 = t[: n - d2]
            stamp2[d2:] = _modal_bank(t2, [f0 * 1.18, f0 * 2.05], [22.0, 32.0], [0.54, 0.30])
        armor_click = _crackle_train(n, rng, 8 + (var_idx % 5), 0.001, duration_s * 0.65, 950.0, 4600.0, 0.50)
        ember_breath = _bandpass(noise_white, 300.0, 2200.0) * np.exp(-9.0 * t) * 0.38
        mono = np.tanh((stamp1 + stamp2 + armor_click + ember_breath) * 1.38)

    elif category == "worker_economy":
        if "feller" in nl:
            # Non-fatiguing matte charred-cedar chop (< 4.2 kHz rolloff)
            f_chop = (158.0 + 16.0 * var_idx) * detune
            chop = _modal_bank(
                t,
                [f_chop, f_chop * 1.71, f_chop * 2.58],
                [24.0, 34.0, 48.0],
                [0.86, 0.46, 0.24],
                pitch_drop=0.32,
            )
            chip = _bandpass(noise_white, 320.0, 2900.0) * np.exp(-48.0 * t) * 0.72
            mono = _lowpass(np.tanh((chop + chip) * 1.32), 4100.0)
        else:
            # SawmillWork1 (7.993s rhythmic dark iron-saw & charred-log cadence)
            cadence_hz = 2.0
            phase_c = (t * cadence_hz) % 1.0
            stroke_env = (np.exp(-5.5 * phase_c) * (0.68 + 0.32 * np.sin(2.0 * math.pi * cadence_hz * t))).astype(np.float32)
            saw_teeth = _bandpass(noise_white, 480.0, 3100.0) * stroke_env * 0.65
            mill_hum = _modal_bank(t, [98.0, 196.0], [0.05, 0.08], [0.24, 0.14])
            wood_rasp = _bandpass(noise_white, 180.0, 920.0) * stroke_env * 0.52
            mono = _lowpass(np.tanh((saw_teeth + mill_hum + wood_rasp) * 1.25), 4200.0)

    elif category == "eclipse_ambience":
        if "wind" in nl:
            # Wind1 (32.0s seamless eclipse wind with immediate gentle gust onset at t=0)
            gust1 = (0.58 + 0.42 * np.sin(2.0 * math.pi * (2.0 / duration_s) * t + 0.4)).astype(np.float32)
            gust2 = (0.62 + 0.38 * np.sin(2.0 * math.pi * (5.0 / duration_s) * t + 1.1)).astype(np.float32)
            low_wind = _bandpass(noise_white, 95.0, 420.0) * gust1 * 0.75
            hollow_wind = _bandpass(noise_white, 380.0, 1150.0) * gust2 * 0.42
            initial_leaf = _bandpass(noise_white, 300.0, 1900.0) * np.exp(-16.0 * t) * 0.48
            mono = (low_wind + hollow_wind + initial_leaf).astype(np.float32)
        elif "crickets" in nl:
            # Nocturnal ash-forest ember crickets starting with an immediate pulse at t=0
            f_c = 3820.0 if var_idx == 1 else 4160.0
            pulse_rate = 15.0 if var_idx == 1 else 17.5
            phrase_rate = 1.25 if var_idx == 1 else 1.5
            syllable = np.maximum(0.0, np.cos(math.pi * ((t * pulse_rate) % 1.0 - 0.18))) ** 6
            phrase = (0.35 + 0.65 * np.maximum(0.0, np.cos(math.pi * ((t * phrase_rate) % 1.0 - 0.12))) ** 2).astype(np.float32)
            carrier = (np.sin(2.0 * math.pi * f_c * t) + 0.28 * np.sin(4.0 * math.pi * f_c * t)).astype(np.float32)
            chirp = carrier * syllable * phrase * 0.55
            night_bed = _bandpass(noise_white, 140.0, 900.0) * 0.22
            embers = _crackle_train(n, rng, 28, 0.001, duration_s * 0.96, 1500.0, 5200.0, 0.28)
            mono = (chirp + night_bed + embers).astype(np.float32)
        else:
            # Birds1..3: Distant eclipse ravens & twilight ash breeze starting with wing-call at t=0
            call_times = [0.0, 2.35 + 0.25 * var_idx, 5.15 + 0.20 * var_idx]
            f_rav = 610.0 + 55.0 * var_idx
            calls = np.zeros(n, dtype=np.float32)
            for ct in call_times:
                idx0 = int(ct * SAMPLE_RATE)
                clen = min(n - idx0, int(0.42 * SAMPLE_RATE))
                if clen > 32:
                    tc = np.arange(clen, dtype=np.float32) / float(SAMPLE_RATE)
                    f_inst = f_rav * (1.0 - 0.22 * (tc / 0.42))
                    ph = 2.0 * math.pi * np.cumsum(f_inst) / float(SAMPLE_RATE)
                    rough = 1.0 + 0.38 * np.sin(2.0 * math.pi * 68.0 * tc)
                    c_env = np.exp(-6.2 * tc) * np.minimum(1.0, (tc + 0.002) / 0.012)
                    c_sig = (0.65 * np.sin(ph) + 0.35 * np.sin(2.0 * ph) + 0.18 * np.sin(3.0 * ph)) * rough * c_env
                    calls[idx0 : idx0 + clen] += c_sig.astype(np.float32) * 0.62
            breeze = _bandpass(noise_white, 130.0, 950.0) * 0.26
            mono = _lowpass(calls + breeze, 4200.0)

    elif category == "skill_scale":
        # MenuSkillUp1..10: Strictly ascending 10-step D-minor/Dorian crystalline-resin ember scale!
        scale_hz = [
            293.66,  # 1: D4
            329.63,  # 2: E4
            369.99,  # 3: F#4 / Dorian-Eclipse step
            415.30,  # 4: G#4
            466.16,  # 5: Bb4
            523.25,  # 6: C5
            587.33,  # 7: D5
            659.25,  # 8: E5
            739.99,  # 9: F#5
            880.00,  # 10: A5 (Crowning 10/10 dominant peak)
        ]
        step = max(1, min(10, var_idx))
        f_root = scale_hz[step - 1]
        harm_top = f_root * (2.0 + 0.03 * step)
        chime = _modal_bank(
            t,
            [f_root, f_root * 1.5, harm_top, f_root * 3.0],
            [8.5, 11.0, 13.5, 18.0],
            [0.72, 0.36, 0.28 + 0.015 * step, 0.16 + 0.012 * step],
        )
        resin_tap = _bandpass(noise_white, 750.0 + 140.0 * step, 3200.0 + 340.0 * step) * np.exp(-68.0 * t) * 0.34
        mono = np.tanh((chime + resin_tap) * 1.28)
        if channels == 2:
            stereo_out = _stereo_widen_fdn(mono, width=0.38, tail_ms=26.0)

    elif category == "skill_complete":
        # MenuSkillCompleted (1.384s Stereo): 10/10 octave diamond-ring chord
        chord = _modal_bank(
            t,
            [293.66, 440.0, 587.33, 739.99, 880.0, 1174.66, 1760.0],
            [2.4, 2.6, 2.8, 3.2, 3.6, 4.4, 5.8],
            [0.52, 0.44, 0.50, 0.38, 0.36, 0.30, 0.20],
        )
        vein_sweep = _bandpass(noise_white, 1200.0, 6800.0) * np.exp(-4.5 * t) * 0.36
        seal_tap = _modal_bank(t, [146.83], [8.0], [0.50], pitch_drop=0.25)
        mono = np.tanh((chord + vein_sweep + seal_tap) * 1.32)
        stereo_out = _stereo_widen_fdn(mono, width=0.52, tail_ms=42.0)

    elif category == "economy_shop":
        # Tactile obsidian-gold coin / walnut-acorn clatter + warm solar confirmation
        base_f = 520.0 if "nuts" in nl else 780.0
        clinks = np.zeros(n, dtype=np.float32)
        n_hits = 3 if duration_s < 0.8 else 5
        for h_i in range(n_hits):
            pos = int((0.065 * h_i + 0.008 * (var_idx % 3)) * SAMPLE_RATE) if h_i > 0 else 0
            if pos < n - 32:
                th = t[: n - pos]
                fh = (base_f + 145.0 * h_i + 37.0 * var_idx) * detune
                hit_sig = _modal_bank(th, [fh, fh * 1.62, fh * 2.74], [22.0, 30.0, 42.0], [0.58, 0.36, 0.22])
                shell_sig = _bandpass(noise_white[: n - pos], 900.0, 5600.0) * np.exp(-75.0 * th) * 0.48
                clinks[pos:] += (hit_sig + shell_sig) * (0.88 ** h_i)
        warm_confirm = _modal_bank(t, [293.66, 440.0, 587.33], [4.5, 5.2, 6.5], [0.34, 0.28, 0.24])
        mono = np.tanh((clinks + warm_confirm) * 1.35)
        if channels == 2:
            stereo_out = _stereo_widen_fdn(mono, width=0.46, tail_ms=36.0)

    elif category == "result_win":
        # GameWin (7.941s Stereo): D-major (D3-A3-D4-F#4-A4-D5) diamond-ring dawn choir & resonant brass
        d_maj = [146.83, 220.00, 293.66, 369.99, 440.00, 587.33, 739.99, 880.00]
        amps = [0.58, 0.48, 0.54, 0.44, 0.42, 0.38, 0.26, 0.22]
        swell = (0.45 + 0.55 * (1.0 - np.exp(-2.8 * t))) * np.exp(-0.36 * t)
        choir_l = np.zeros(n, dtype=np.float32)
        choir_r = np.zeros(n, dtype=np.float32)
        for idx_f, (fn, am) in enumerate(zip(d_maj, amps)):
            vib_l = 1.0 + 0.0032 * np.sin(2.0 * math.pi * (4.6 + 0.2 * idx_f) * t)
            vib_r = 1.0 + 0.0032 * np.sin(2.0 * math.pi * (4.8 + 0.2 * idx_f) * t + 1.2)
            ph_l = 2.0 * math.pi * fn * np.cumsum(vib_l) / float(SAMPLE_RATE)
            ph_r = 2.0 * math.pi * (fn * 1.0015) * np.cumsum(vib_r) / float(SAMPLE_RATE)
            choir_l += (am * (np.sin(ph_l) + 0.28 * np.sin(2.0 * ph_l))).astype(np.float32)
            choir_r += (am * (np.sin(ph_r) + 0.28 * np.sin(2.0 * ph_r))).astype(np.float32)
        seal_hit = _modal_bank(t, [73.42, 146.83], [3.5, 5.0], [0.85, 0.55], pitch_drop=0.30)
        corona_burst = _bandpass(noise_white, 1400.0, 7200.0) * np.exp(-5.0 * t) * 0.58
        left = np.tanh((choir_l * swell * 0.48 + seal_hit + corona_burst) * 1.35)
        right = np.tanh((choir_r * swell * 0.48 + seal_hit + corona_burst * 0.94) * 1.35)
        stereo_out = np.column_stack([left, right]).astype(np.float32)

    elif category == "result_defeat":
        # GameDefeat + GameDefeat1..7 (Stereo): Dying crimson-magma & obsidian shield-crack lament (D Phrygian)
        lament_roots = [73.42, 82.41, 77.78, 65.41, 73.42, 69.30, 61.74, 55.00]
        f0 = lament_roots[var_idx % len(lament_roots)]
        glide = (1.0 - 0.08 * (1.0 - np.exp(-0.9 * t))).astype(np.float32)
        ph0 = 2.0 * math.pi * f0 * np.cumsum(glide) / float(SAMPLE_RATE)
        decay_rate = max(0.38, 2.1 / max(1.2, duration_s))
        dirge_env = np.exp(-decay_rate * t).astype(np.float32)
        dirge = (
            0.72 * np.sin(ph0)
            + 0.54 * np.sin(1.5 * ph0 + 0.3)
            + 0.42 * np.sin(2.0 * ph0)
            + 0.30 * np.sin(2.378 * ph0)  # minor/Phrygian dark interval
        ).astype(np.float32) * dirge_env
        shield_hit = _modal_bank(t, [49.0 + 3.0 * var_idx, 112.0 + 7.0 * var_idx], [4.5, 8.0], [0.88, 0.52], pitch_drop=0.42)
        ash_wind_l = _bandpass(noise_white, 150.0, 1600.0) * np.exp(-decay_rate * 0.85 * t) * 0.48
        ash_wind_r = _bandpass(rng.standard_normal(n).astype(np.float32), 160.0, 1750.0) * np.exp(-decay_rate * 0.85 * t) * 0.48
        cracks = _crackle_train(n, rng, 18 + 3 * var_idx, 0.002, min(1.8, duration_s * 0.65), 650.0, 4200.0, 0.46)
        left = np.tanh((dirge + shield_hit + ash_wind_l + cracks) * 1.40)
        right = np.tanh((dirge * 0.97 + shield_hit + ash_wind_r + cracks * 0.92) * 1.40)
        stereo_out = np.column_stack([left, right]).astype(np.float32)

    else:
        # ui_seal: 15 distinct tactile charred-carbon / obsidian / rune-seal UI & tactical triggers
        ui_profiles: dict[str, tuple[list[float], list[float], float, float]] = {
            "menutopclick": ([340.0, 685.0, 1420.0], [38.0, 52.0, 75.0], 1100.0, 5200.0),
            "menumainclick": ([265.0, 535.0, 1180.0], [34.0, 48.0, 68.0], 850.0, 4600.0),
            "menumapclick": ([196.0, 392.0, 784.0, 1176.0], [11.0, 15.0, 22.0, 30.0], 700.0, 3900.0),
            "menubattlebutton": ([98.0, 196.0, 293.66, 587.33], [9.0, 12.0, 16.0, 24.0], 450.0, 4200.0),
            "notification": ([440.0, 659.25, 880.0, 1318.5], [5.2, 6.5, 8.0, 11.5], 1200.0, 5800.0),
            "menuswitchdifficulty": ([220.0, 330.0, 660.0], [16.0, 22.0, 32.0], 650.0, 3800.0),
            "menuunitupgradeselect": ([311.13, 622.25, 932.33], [15.0, 20.0, 28.0], 950.0, 4800.0),
            "gamebuildunit": ([185.0, 370.0, 740.0], [18.0, 25.0, 36.0], 600.0, 3600.0),
            "gameunlockunit": ([146.83, 293.66, 440.0, 880.0], [9.5, 12.0, 15.0, 20.0], 750.0, 5400.0),
            "gameupgradeunit": ([220.0, 329.63, 493.88, 987.77], [10.0, 12.5, 16.0, 22.0], 950.0, 6200.0),
            "menuunlockunit": ([130.81, 261.63, 392.0, 587.33, 1174.66], [6.5, 8.0, 10.5, 13.0, 18.0], 680.0, 5600.0),
            "gamebuildtower": ([110.0, 220.0, 330.0, 550.0], [7.5, 10.0, 14.0, 20.0], 500.0, 3800.0),
            "gameselltower": ([293.66, 220.0, 146.83, 523.25], [8.5, 10.5, 12.5, 18.0], 700.0, 4500.0),
            "gamevillageupgrade": ([146.83, 220.0, 369.99, 587.33, 880.0], [6.0, 7.5, 9.5, 12.0, 16.0], 650.0, 5000.0),
            "gameachievementmake": ([293.66, 440.0, 587.33, 880.0, 1174.66], [5.2, 6.2, 7.5, 9.5, 13.0], 900.0, 6400.0),
        }
        freqs, decs, blo, bhi = ui_profiles[nl]
        amps = [0.72 / (1.0 + 0.38 * idx_f) for idx_f in range(len(freqs))]
        body = _modal_bank(t, freqs, decs, amps, pitch_drop=0.18 if freqs[0] < 200.0 else 0.06)
        click = _bandpass(noise_white, blo, bhi) * np.exp(-58.0 * t) * 0.65
        # Add distinct double-strike accent on upgrade/achievement/unlock
        accent = np.zeros(n, dtype=np.float32)
        if nl in ("gameupgradeunit", "menuunlockunit", "gameachievementmake", "gamevillageupgrade"):
            d_acc = int(0.055 * SAMPLE_RATE)
            if d_acc < n - 32:
                ta = t[: n - d_acc]
                accent[d_acc:] = _modal_bank(ta, [freqs[-1] * 1.25, freqs[-1] * 1.5], [14.0, 19.0], [0.42, 0.26])
        mono = np.tanh((body + click + accent) * 1.35)

    # Apply t=0 click-free onset + tail fade-out (preventing end clicks)
    fade_out_samp = min(max(64, int(0.014 * SAMPLE_RATE)), n // 4)
    tail_env = np.ones(n, dtype=np.float32)
    tail_env[-fade_out_samp:] = 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, fade_out_samp, dtype=np.float32)))
    full_env = onset_env * tail_env

    if stereo_out is not None:
        sig = stereo_out * full_env[:, None]
        if channels == 1:
            sig = np.mean(sig, axis=1).astype(np.float32)
    else:
        sig = (mono * full_env).astype(np.float32)
        if channels == 2:
            sig = _stereo_widen_fdn(sig, width=0.40, tail_ms=30.0) * full_env[:, None]

    # Highpass at 28 Hz to keep sub-DC clean before MP3 encoding
    if sig.ndim == 2:
        sig = np.column_stack([_highpass(sig[:, 0], 28.0, 2), _highpass(sig[:, 1], 28.0, 2)]).astype(np.float32)
        # Re-apply micro-onset after IIR filter so sample 0 is exact 0.0 and sample 1..onset rises cleanly
        sig *= full_env[:, None]
    else:
        sig = (_highpass(sig, 28.0, 2) * full_env).astype(np.float32)

    return sig, category, target_lufs


# -----------------------------------------------------------------------------
# MP3 Frame Parser, Zero-Latency Trim & True-Peak Closed-Loop Mastering
# -----------------------------------------------------------------------------
_MPEG1_L3_BITRATES_KBPS = (0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320, 0)
_MPEG1_SAMPLERATES = (44100, 48000, 32000, 0)


def parse_mpeg1_layer3_frames(mp3_bytes: bytes) -> list[tuple[int, int]]:
    """Parse exact `(offset, frame_len)` boundaries for an MPEG-1 Layer III stream."""
    frames: list[tuple[int, int]] = []
    i = 0
    n = len(mp3_bytes)
    while i + 4 <= n:
        if mp3_bytes[i] == 0xFF and (mp3_bytes[i + 1] & 0xE0) == 0xE0:
            ver = (mp3_bytes[i + 1] >> 3) & 3
            lay = (mp3_bytes[i + 1] >> 1) & 3
            br_idx = (mp3_bytes[i + 2] >> 4) & 0xF
            sr_idx = (mp3_bytes[i + 2] >> 2) & 3
            pad = (mp3_bytes[i + 2] >> 1) & 1
            if ver == 3 and lay == 1 and 1 <= br_idx <= 14 and sr_idx < 3:
                br = _MPEG1_L3_BITRATES_KBPS[br_idx] * 1000
                sr = _MPEG1_SAMPLERATES[sr_idx]
                flen = (144 * br) // sr + pad
                if flen > 4 and i + flen <= n:
                    frames.append((i, flen))
                    i += flen
                    continue
        i += 1
    return frames


def decode_and_measure_mp3(mp3_bytes: bytes, expected_channels: int) -> dict[str, Any]:
    """Decode raw MP3 bytes via `ffmpeg` to float32 PCM and measure KİLİT-5 latency & True Peak."""
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error",
        "-f", "mp3", "-i", "pipe:0",
        "-f", "f32le", "-ac", str(expected_channels), "pipe:1",
    ]
    proc = subprocess.run(cmd, input=mp3_bytes, capture_output=True, check=False)
    if proc.returncode != 0 or proc.stderr:
        raise RuntimeError(
            f"FFmpeg decode error (rc={proc.returncode}): {proc.stderr.decode('utf-8', errors='replace')}"
        )
    pcm = np.frombuffer(proc.stdout, dtype=np.float32)
    if len(pcm) == 0:
        raise RuntimeError("Decoded MP3 produced 0 samples")
    if expected_channels > 1:
        pcm_2d = pcm.reshape(-1, expected_channels)
        env = np.max(np.abs(pcm_2d), axis=1)
    else:
        pcm_2d = pcm[:, None]
        env = np.abs(pcm)

    sample_peak = float(np.max(env))
    sample_peak_db = 20.0 * math.log10(max(sample_peak, 1e-12))

    # 4x polyphase oversampled True Peak (ITU-R BS.1770)
    # Only need to oversample around windows containing high peaks if clip is very long (e.g. 32s Wind1)
    if len(env) > SAMPLE_RATE * 4:
        top_idx = int(np.argmax(env))
        w0 = max(0, top_idx - 4096)
        w1 = min(len(env), top_idx + 4096)
        # Also include top 0.5% regions by scanning 4096-sample blocks
        blk = 4096
        n_blk = (len(env) + blk - 1) // blk
        blk_peaks = [float(np.max(env[b * blk : (b + 1) * blk])) for b in range(n_blk)]
        cand_blocks = [b for b, bp in enumerate(blk_peaks) if bp >= 0.82 * sample_peak]
        tp_lin = sample_peak
        for b in cand_blocks:
            s0 = max(0, b * blk - 64)
            s1 = min(len(env), (b + 1) * blk + 64)
            up = signal.resample_poly(pcm_2d[s0:s1], up=4, down=1, axis=0)
            tp_lin = max(tp_lin, float(np.max(np.abs(up))))
    else:
        up = signal.resample_poly(pcm_2d, up=4, down=1, axis=0)
        tp_lin = max(sample_peak, float(np.max(np.abs(up))))
    true_peak_db = 20.0 * math.log10(max(tp_lin, 1e-12))

    thr_rel = 0.015 * sample_peak
    thr_42db = 10.0 ** (-42.0 / 20.0)
    idx_rel = int(np.argmax(env >= thr_rel)) if np.any(env >= thr_rel) else len(env)
    idx_42db = int(np.argmax(env >= thr_42db)) if np.any(env >= thr_42db) else len(env)
    sil_rel_ms = (idx_rel * 1000.0) / float(SAMPLE_RATE)
    sil_42db_ms = (idx_42db * 1000.0) / float(SAMPLE_RATE)
    leading_silence_ms = max(sil_rel_ms, sil_42db_ms)

    rms = float(np.sqrt(np.mean(pcm_2d.astype(np.float64) ** 2)))
    lufs_approx = -0.691 + 20.0 * math.log10(max(rms, 1e-12))

    # Spectral centroid of first 350 ms for musical scale verification
    seg_n = min(len(env), int(0.35 * SAMPLE_RATE))
    mono_seg = np.mean(pcm_2d[:seg_n], axis=1)
    spec_mag = np.abs(np.fft.rfft(mono_seg * np.hanning(max(2, len(mono_seg)))))
    freqs = np.fft.rfftfreq(max(2, len(mono_seg)), d=1.0 / SAMPLE_RATE)
    centroid_hz = float(np.sum(freqs * spec_mag) / max(float(np.sum(spec_mag)), 1e-12))

    return {
        "n_samples": int(len(env)),
        "duration_s": round(len(env) / float(SAMPLE_RATE), 4),
        "sample_peak_dbfs": round(sample_peak_db, 3),
        "true_peak_dbtp": round(true_peak_db, 3),
        "leading_silence_ms_rel": round(sil_rel_ms, 3),
        "leading_silence_ms_42db": round(sil_42db_ms, 3),
        "leading_silence_ms": round(leading_silence_ms, 3),
        "integrated_lufs_approx": round(lufs_approx, 2),
        "spectral_centroid_hz": round(centroid_hz, 2),
    }


def master_and_encode_eclipse_mp3(
    raw_sig: np.ndarray,
    channels: int,
    bitrate_kbps: int,
    target_lufs: float,
    clip_name: str,
) -> tuple[bytes, dict[str, Any]]:
    """Master to target LUFS within `-1.05 dBTP` ceiling and strip LAME leading frame for `<= 12 ms` onset."""
    sig = raw_sig.astype(np.float32, copy=True)

    # 1. Scale towards target LUFS, then apply soft-knee limiter so pre-encode peak <= -2.35 dBFS
    rms = float(np.sqrt(np.mean(sig.astype(np.float64) ** 2)))
    cur_lufs = -0.691 + 20.0 * math.log10(max(rms, 1e-12))
    gain = 10.0 ** ((target_lufs - cur_lufs) / 20.0)
    sig = sig * float(gain)

    pre_ceiling = 10.0 ** (-2.45 / 20.0)  # ~0.754 linear headroom for MP3 synthesis overshoot
    pk = float(np.max(np.abs(sig)))
    if pk > pre_ceiling:
        # Smooth soft-clip + ceiling normalization so loudness stays full without clipping
        drive = min(2.4, pk / pre_ceiling)
        sig = (np.tanh(sig * drive / max(pk, 1e-9)) / math.tanh(drive)) * pre_ceiling

    # Ensure immediate onset energy in first 6 ms exceeds -30 dBFS even on quiet -20 LUFS ambience clips
    n_early = min(len(sig), int(0.006 * SAMPLE_RATE))
    early_pk = float(np.max(np.abs(sig[:n_early])))
    min_early_pk = max(0.032, 0.065 * float(np.max(np.abs(sig))))
    if early_pk < min_early_pk and early_pk > 1e-7:
        boost_len = min(len(sig), int(0.018 * SAMPLE_RATE))
        boost_curve = np.ones(len(sig), dtype=np.float32)
        ratio = min(4.5, min_early_pk / early_pk)
        boost_curve[:boost_len] = 1.0 + (ratio - 1.0) * np.linspace(1.0, 0.0, boost_len, dtype=np.float32) ** 2
        if sig.ndim == 2:
            sig = np.clip(sig * boost_curve[:, None], -pre_ceiling, pre_ceiling)
        else:
            sig = np.clip(sig * boost_curve, -pre_ceiling, pre_ceiling)

    # Closed-loop MP3 encode + frame-boundary LAME delay strip + True Peak verification
    scale_adj = 1.0
    for attempt in range(5):
        pcm_in = (sig * scale_adj).astype(np.float32)
        cmd_enc = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "f32le", "-ar", str(SAMPLE_RATE), "-ac", str(channels), "-i", "pipe:0",
            "-c:a", "libmp3lame", "-b:a", f"{bitrate_kbps}k",
            "-reservoir", "0", "-write_xing", "0", "-id3v2_version", "0",
            "-f", "mp3", "pipe:1",
        ]
        enc_proc = subprocess.run(cmd_enc, input=pcm_in.tobytes(), capture_output=True, check=True)
        mp3_raw = enc_proc.stdout
        frames = parse_mpeg1_layer3_frames(mp3_raw)
        if len(frames) < 3:
            raise RuntimeError(f"{clip_name}: too few MPEG frames ({len(frames)})")

        # Strip Frame 0 (and Frame 1 only if leading silence still > 11.5 ms) at exact frame sync boundary
        best_mp3 = mp3_raw[frames[1][0] :]
        metrics = decode_and_measure_mp3(best_mp3, channels)
        if metrics["leading_silence_ms"] > 11.5 and len(frames) >= 4:
            cand_mp3 = mp3_raw[frames[2][0] :]
            cand_metrics = decode_and_measure_mp3(cand_mp3, channels)
            if cand_metrics["leading_silence_ms"] < metrics["leading_silence_ms"]:
                best_mp3, metrics = cand_mp3, cand_metrics

        tp_db = metrics["true_peak_dbtp"]
        if tp_db > TRUE_PEAK_CEILING_DB - 0.03:
            # Reduce linear scale by exact excess + 0.20 dB safety margin and re-encode
            excess_db = (tp_db - TRUE_PEAK_TARGET_DB) + 0.15
            scale_adj *= 10.0 ** (-excess_db / 20.0)
            continue

        if metrics["leading_silence_ms"] > KILIT5_SILENCE_TARGET_MS:
            # Boost initial 12 ms transient slightly and retry
            b_len = min(len(sig), int(0.012 * SAMPLE_RATE))
            w = np.ones(len(sig), dtype=np.float32)
            w[:b_len] = 1.65
            sig = sig * (w[:, None] if sig.ndim == 2 else w)
            scale_adj *= 0.88
            continue

        assert best_mp3[0] == 0xFF and (best_mp3[1] & 0xFE) == 0xFA, (
            f"{clip_name}: invalid MPEG1-L3 sync header 0x{best_mp3[:2].hex()}"
        )
        assert metrics["leading_silence_ms"] <= KILIT5_SILENCE_TARGET_MS, (
            f"{clip_name}: leading_silence_ms={metrics['leading_silence_ms']} > {KILIT5_SILENCE_TARGET_MS}"
        )
        assert metrics["true_peak_dbtp"] <= TRUE_PEAK_CEILING_DB, (
            f"{clip_name}: true_peak_dbtp={metrics['true_peak_dbtp']} > {TRUE_PEAK_CEILING_DB}"
        )
        return best_mp3, metrics

    raise RuntimeError(f"{clip_name}: failed to converge KİLİT-5 + True Peak mastering after 5 attempts ({metrics})")


def _build_single_clip_task(task: dict[str, Any]) -> dict[str, Any]:
    name = task["m_Name"]
    channels = task["channels"]
    bitrate_kbps = task["bitrate_kbps"]
    duration_s = task["duration_s"]
    out_mp3_path = Path(task["mp3_path"])

    raw_sig, category, target_lufs = _synthesize_eclipse_waveform(name, channels, duration_s)
    mp3_bytes, metrics = master_and_encode_eclipse_mp3(raw_sig, channels, bitrate_kbps, target_lufs, name)
    out_mp3_path.write_bytes(mp3_bytes)
    sha256 = _sha256_bytes(mp3_bytes)

    return {
        "index": task["index"],
        "stem": out_mp3_path.stem,
        "mp3_file": out_mp3_path.name,
        "m_Name": name,
        "rm_key": task["rm_key"],
        "target_container": task["target_container"],
        "path_id": task["path_id"],
        "is_repaired_null_enum": task["is_repaired_null_enum"],
        "soundfiles_enum_index": SOUNDFILES_NAME_TO_INDEX.get(name, -1),
        "m_3D": task["m_3D"],
        "channels": channels,
        "sample_rate_hz": SAMPLE_RATE,
        "bitrate_kbps": bitrate_kbps,
        "requested_duration_s": duration_s,
        "duration_s": metrics["duration_s"],
        "size_bytes": len(mp3_bytes),
        "sha256": sha256,
        "category": category,
        "target_lufs": target_lufs,
        "integrated_lufs_approx": metrics["integrated_lufs_approx"],
        "sample_peak_dbfs": metrics["sample_peak_dbfs"],
        "true_peak_dbtp": metrics["true_peak_dbtp"],
        "leading_silence_ms_rel": metrics["leading_silence_ms_rel"],
        "leading_silence_ms_42db": metrics["leading_silence_ms_42db"],
        "leading_silence_ms": metrics["leading_silence_ms"],
        "spectral_centroid_hz": metrics["spectral_centroid_hz"],
    }


# -----------------------------------------------------------------------------
# Public Interface 1: `ensure_faz6_sfx_cache`
# -----------------------------------------------------------------------------
def ensure_faz6_sfx_cache(force_rebuild: bool = False) -> dict[str, Any]:
    """Generate or validate all 123 Eclipse SFX MP3 clips + `sfx_manifest.json` in `_build/faz6_sfx_cache/`."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    if not force_rebuild and MANIFEST_PATH.is_file():
        try:
            manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
            clips = manifest.get("clips", [])
            if len(clips) == 123:
                all_valid = True
                seen_hashes: set[str] = set()
                for c in clips:
                    p = CACHE_DIR / c["mp3_file"]
                    if not p.is_file():
                        all_valid = False
                        break
                    b = p.read_bytes()
                    h = _sha256_bytes(b)
                    if (
                        h != c["sha256"]
                        or c["leading_silence_ms"] > KILIT5_SILENCE_TARGET_MS
                        or c["true_peak_dbtp"] > TRUE_PEAK_CEILING_DB
                    ):
                        all_valid = False
                        break
                    seen_hashes.add(h)
                if all_valid and len(seen_hashes) == 123:
                    return manifest
        except Exception:
            pass

    tasks: list[dict[str, Any]] = []
    idx = 0
    for rm_key, guid, m_name, is_3d, ch, kbps, dur in EXISTING_98_SFX_SPECS:
        idx += 1
        stem = rm_key.split("/")[-1]
        tasks.append({
            "index": idx,
            "m_Name": m_name,
            "rm_key": rm_key,
            "target_container": guid,
            "path_id": 1,
            "is_repaired_null_enum": False,
            "m_3D": bool(is_3d),
            "channels": int(ch),
            "bitrate_kbps": int(kbps),
            "duration_s": float(dur),
            "mp3_path": str(CACHE_DIR / f"{stem}.mp3"),
        })

    for sa4_pid, m_name, is_3d, ch, kbps, dur in REPAIRED_25_SFX_SPECS:
        idx += 1
        stem = m_name.lower()
        tasks.append({
            "index": idx,
            "m_Name": m_name,
            "rm_key": f"data/sfx/sounds/{stem}",
            "target_container": "sharedassets4.assets",
            "path_id": int(sa4_pid),
            "is_repaired_null_enum": True,
            "m_3D": bool(is_3d),
            "channels": int(ch),
            "bitrate_kbps": int(kbps),
            "duration_s": float(dur),
            "mp3_path": str(CACHE_DIR / f"{stem}.mp3"),
        })

    assert len(tasks) == 123, f"Expected 123 SFX tasks, built {len(tasks)}"

    workers = min(8, max(2, (os.cpu_count() or 4)))
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as pool:
        clip_records = list(pool.map(_build_single_clip_task, tasks))

    clip_records.sort(key=lambda r: r["index"])

    # Enforce 100% unique SHA-256, KİLİT-5 <= 12 ms, True Peak <= -1.05 dBFS, and ascending MenuSkillUp1..10
    sha_set = {r["sha256"] for r in clip_records}
    assert len(sha_set) == 123, f"Duplicate SHA-256 detected! Unique={len(sha_set)}/123"

    by_name = {r["m_Name"]: r for r in clip_records}
    assert len({by_name["TowerAttackFire"]["sha256"], by_name["MenuMapClick"]["sha256"], by_name["notification"]["sha256"]}) == 3
    assert by_name["MenuBattleButton"]["sha256"] != by_name["MenuMainClick"]["sha256"]
    assert by_name["GameUnlockUnit"]["sha256"] != by_name["GameUpgradeUnit"]["sha256"]

    skill_centroids = [by_name[f"MenuSkillUp{i}"]["spectral_centroid_hz"] for i in range(1, 11)]
    assert skill_centroids[9] > skill_centroids[0] + 400.0, f"MenuSkillUp1..10 scale not ascending: {skill_centroids}"
    for i in range(1, 10):
        assert skill_centroids[i] > skill_centroids[i - 1], (
            f"MenuSkillUp{i} -> MenuSkillUp{i+1} spectral centroid did not ascend: {skill_centroids}"
        )

    for r in clip_records:
        if r["is_repaired_null_enum"]:
            assert 0.20 <= r["duration_s"] <= 0.65, f"Repaired clip {r['m_Name']} duration {r['duration_s']} outside [0.20, 0.65]s"
            assert 3000 <= r["size_bytes"] <= 10500, f"Repaired clip {r['m_Name']} size {r['size_bytes']} outside ~4-10 KB"

    summary = {
        "total_clips": len(clip_records),
        "existing_remastered_clips": 98,
        "repaired_null_enum_clips": 25,
        "unique_sha256_count": len(sha_set),
        "sample_rate_hz": SAMPLE_RATE,
        "total_size_bytes": sum(r["size_bytes"] for r in clip_records),
        "repaired_25_size_bytes": sum(r["size_bytes"] for r in clip_records if r["is_repaired_null_enum"]),
        "max_leading_silence_ms": max(r["leading_silence_ms"] for r in clip_records),
        "min_leading_silence_ms": min(r["leading_silence_ms"] for r in clip_records),
        "max_true_peak_dbtp": max(r["true_peak_dbtp"] for r in clip_records),
        "min_true_peak_dbtp": min(r["true_peak_dbtp"] for r in clip_records),
        "skill_up_1_to_10_centroids_hz": skill_centroids,
    }
    manifest = {
        "specialist": "UZM-F6-3",
        "version": 1,
        "summary": summary,
        "clips": clip_records,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest


# -----------------------------------------------------------------------------
# Unity 4.3.3f1 Binary Builders: `AudioClip` (`class_id=83`) & `SFXEvent` (`:323`)
# -----------------------------------------------------------------------------
def serialize_unity4_audioclip_stream1(name: str, is_3d: bool, mp3_bytes: bytes) -> bytes:
    """Serialize Unity 4.3.3f1 `AudioClip` (`m_Format=2`, `m_Type=13` MP3, `m_Stream=1` embedded)."""
    name_b = name.encode("utf-8")
    name_pad = (4 - (len(name_b) % 4)) % 4
    audio_pad = (4 - (len(mp3_bytes) % 4)) % 4
    return b"".join([
        struct.pack("<I", len(name_b)),
        name_b,
        b"\x00" * name_pad,
        struct.pack("<iiBBBBiI", 2, 13, 1 if is_3d else 0, 0, 0, 0, 1, len(mp3_bytes)),
        mp3_bytes,
        b"\x00" * audio_pad,
    ])


def parse_unity4_audioclip_stream1(raw: bytes) -> dict[str, Any]:
    """Parse raw Unity 4.3.3f1 `AudioClip` (`m_Stream=1`) bytes without triggering StreamFromDisc TypeTree bugs."""
    nlen = struct.unpack_from("<I", raw, 0)[0]
    name = raw[4 : 4 + nlen].decode("utf-8")
    off = 4 + ((nlen + 3) & ~3)
    fmt, typ, is_3d, use_hw, pad1, pad2, stream, ad_size = struct.unpack_from("<iiBBBBiI", raw, off)
    hdr_end = off + 20
    audio_bytes = raw[hdr_end : hdr_end + ad_size]
    aligned_end = hdr_end + ((ad_size + 3) & ~3)
    return {
        "m_Name": name,
        "m_Format": fmt,
        "m_Type": typ,
        "m_3D": bool(is_3d),
        "m_UseHardware": bool(use_hw),
        "m_Stream": stream,
        "m_AudioData": audio_bytes,
        "exact_aligned": len(raw) in (hdr_end + ad_size, aligned_end),
    }


def parse_sfx_event_bytes(rb: bytes) -> dict[str, Any]:
    gfid, gpid, enabled, sfid, spid, nlen = struct.unpack_from("<iiiiii", rb, 0)
    hdr_end = 24 + ((nlen + 3) & ~3)
    on_event, play_style, ps_len = struct.unpack_from("<iii", rb, hdr_end)
    items: list[tuple[float, int, int, float, float]] = []
    off = hdr_end + 12
    for _ in range(ps_len):
        items.append(struct.unpack_from("<fiiff", rb, off))
        off += 20
    return {
        "header_bytes": rb[:hdr_end],
        "m_GameObject_fileID": gfid,
        "m_GameObject_pathID": gpid,
        "m_Enabled": enabled,
        "m_Script_fileID": sfid,
        "m_Script_pathID": spid,
        "onEvent": on_event,
        "playStyle": play_style,
        "playSounds": items,
        "exact_size": off == len(rb),
    }


def serialize_sfx_event_bytes(
    header_bytes: bytes,
    on_event: int,
    play_style: int,
    play_sounds: list[tuple[float, int, int, float, float]],
) -> bytes:
    parts = [header_bytes, struct.pack("<iii", int(on_event), int(play_style), len(play_sounds))]
    for delay_s, sound_enum, ambience, volume, pan_pitch in play_sounds:
        parts.append(struct.pack("<fiiff", float(delay_s), int(sound_enum), int(ambience), float(volume), float(pan_pitch)))
    return b"".join(parts)


def build_unit_tier_harmonic_layers(
    branch: int,
    unit: int,
    vanilla_sounds: tuple[int, ...],
    ambience: int,
    base_volume: float,
) -> tuple[str, list[tuple[float, int, int, float, float]]]:
    """Build deterministic `T0 -> T3` harmonic `SoundList` layers for `prefabs/units/branch{b}/unit{u}`."""
    primary_snd = vanilla_sounds[(branch + unit) % len(vanilla_sounds)]

    if unit == 0:
        # T0 (unit0): 1 layer, dry charred wood, delay=0.0f, pan(pitch)=1.00f
        return ("T0", [(0.0, primary_snd, ambience, base_volume, 1.00)])

    if unit in (1, 2):
        # T1 / T1+ (unit1, unit2): Primary (0.96..0.98) + FireballAttack2 ember crackle
        pri_pitch = 0.96 if unit == 1 else 0.98
        if primary_snd == SOUND_ENUM_FIREBALL_ATTACK_2 and len(vanilla_sounds) > 1:
            primary_snd = vanilla_sounds[0]
        return (
            "T1" if unit == 1 else "T1+",
            [
                (0.0, primary_snd, ambience, base_volume, pri_pitch),
                (0.006, SOUND_ENUM_FIREBALL_ATTACK_2, ambience, 0.28, 1.22),
            ],
        )

    if unit in (3, 4):
        # T2 / T2+ (unit3, unit4): Primary (0.90..0.93) + FlamethrowerAttack1 furnace roar
        pri_pitch = 0.90 if unit == 3 else 0.93
        if primary_snd == SOUND_ENUM_FLAMETHROWER_ATTACK_1 and len(vanilla_sounds) > 1:
            primary_snd = vanilla_sounds[1]
        return (
            "T2" if unit == 3 else "T2+",
            [
                (0.0, primary_snd, ambience, base_volume, pri_pitch),
                (0.008, SOUND_ENUM_FLAMETHROWER_ATTACK_1, ambience, 0.40, 1.08),
            ],
        )

    # T3 (unit5..8): 3 layers: Primary (0.92f) + GiantAttack2 sub-bass (0.82f) + MagicAttack1 diamond-ring (1.18f)
    if primary_snd == SOUND_ENUM_GIANT_ATTACK_2 and SOUND_ENUM_GIANT_ATTACK_1 in vanilla_sounds:
        primary_snd = SOUND_ENUM_GIANT_ATTACK_1
    return (
        "T3",
        [
            (0.0, primary_snd, ambience, base_volume, 0.92),
            (0.0, SOUND_ENUM_GIANT_ATTACK_2, ambience, 0.52, 0.82),
            (0.010, SOUND_ENUM_MAGIC_ATTACK_1, ambience, 0.44, 1.18),
        ],
    )


# -----------------------------------------------------------------------------
# Public Interface 2: `ensure_and_apply_faz6_sfx_and_layering`
# -----------------------------------------------------------------------------
def ensure_and_apply_faz6_sfx_and_layering(
    obb_data_dir: Path,
    apk_data_dir: Path,
    vanilla: Any = None,
    rebuild_cache: bool = False,
) -> dict[str, Any]:
    """Apply all 98 remastered SFX, 25 `sharedassets4:2001..2025` repaired enums, `mainData` RM keys & 54-unit layering."""
    obb_dir = _resolve_data_dir(obb_data_dir)
    apk_dir = _resolve_data_dir(apk_data_dir)

    cache_manifest = ensure_faz6_sfx_cache(force_rebuild=rebuild_cache)
    clips_by_key = {c["rm_key"]: c for c in cache_manifest["clips"]}
    assert len(clips_by_key) == 123

    # 1. Inject 98 existing SFX AudioClips in-place into their individual GUID containers (`path_id = 1`)
    updated_98_containers = 0
    for rm_key, guid, m_name, is_3d, ch, _, _ in EXISTING_98_SFX_SPECS:
        clip_rec = clips_by_key[rm_key]
        mp3_bytes = (CACHE_DIR / clip_rec["mp3_file"]).read_bytes()
        cont_path = obb_dir / guid
        assert cont_path.is_file(), f"Missing SFX GUID container: {cont_path}"
        env_c = UnityPy.load(cont_path.read_bytes())
        sf_c = list(env_c.files.values())[0]
        assert 1 in sf_c.objects, f"Expected path_id=1 in {guid}, found {list(sf_c.objects.keys())}"
        obj_ac = sf_c.objects[1]
        assert obj_ac.class_id == AUDIOCLIP_CLASS_ID
        raw_ac = serialize_unity4_audioclip_stream1(m_name, is_3d, mp3_bytes)
        obj_ac.set_raw_data(raw_ac)
        cont_path.write_bytes(sf_c.save())
        updated_98_containers += 1

    # 2. Inject 25 repaired `SoundFiles` AudioClips into `sharedassets4.assets` (`path_id = 2001..2025`)
    #    Strictly preserves all other PIDs (including 1..140 and UZM-F6-2's 1001..1006) and NEVER touches `.resS`!
    sa4_path = obb_dir / "sharedassets4.assets"
    sa4_ress_path = obb_dir / "sharedassets4.assets.resS"
    ress_sha_before = _sha256_bytes(sa4_ress_path.read_bytes()) if sa4_ress_path.is_file() else None

    env_sa4 = UnityPy.load(sa4_path.read_bytes())
    sf_sa4 = list(env_sa4.files.values())[0]

    non_owned_pids_before = sorted(
        p for p in sf_sa4.objects.keys() if not (SA4_REPAIRED_PID_START <= p <= SA4_REPAIRED_PID_END)
    )
    ac_templates = [
        o for p, o in sf_sa4.objects.items()
        if p < 1000 and o.class_id == AUDIOCLIP_CLASS_ID
    ]
    assert ac_templates, "No AudioClip template (class_id=83) found in sharedassets4.assets!"
    ac_tmpl = ac_templates[0]

    for old_pid in [p for p in list(sf_sa4.objects.keys()) if SA4_REPAIRED_PID_START <= p <= SA4_REPAIRED_PID_END]:
        del sf_sa4.objects[old_pid]

    new_rm_entries: dict[str, int] = {}
    for sa4_pid, m_name, is_3d, _, _, _ in REPAIRED_25_SFX_SPECS:
        assert SA4_REPAIRED_PID_START <= sa4_pid <= SA4_REPAIRED_PID_END
        rm_key = f"data/sfx/sounds/{m_name.lower()}"
        clip_rec = clips_by_key[rm_key]
        mp3_bytes = (CACHE_DIR / clip_rec["mp3_file"]).read_bytes()
        nr = copy.copy(ac_tmpl)
        nr.path_id = sa4_pid
        sf_sa4.objects[sa4_pid] = nr
        nr.set_raw_data(serialize_unity4_audioclip_stream1(m_name, is_3d, mp3_bytes))
        new_rm_entries[rm_key] = sa4_pid

    non_owned_pids_after = sorted(
        p for p in sf_sa4.objects.keys() if not (SA4_REPAIRED_PID_START <= p <= SA4_REPAIRED_PID_END)
    )
    assert non_owned_pids_after == non_owned_pids_before, (
        f"sharedassets4 non-UZM-F6-3 PIDs mutated! {non_owned_pids_before} -> {non_owned_pids_after}"
    )
    sa4_path.write_bytes(sf_sa4.save())

    if ress_sha_before is not None:
        assert _sha256_bytes(sa4_ress_path.read_bytes()) == ress_sha_before, "sharedassets4.assets.resS was modified!"

    # 3. Register all 25 `"data/sfx/sounds/<name_lower>"` keys in `mainData` `ResourceManager` (`path_id = 13`)
    md_path = apk_dir / "mainData"
    env_md = UnityPy.load(md_path.read_bytes())
    sf_md = list(env_md.files.values())[0]
    rm_obj = sf_md.objects[13]
    assert rm_obj.type.name == "ResourceManager", f"Expected ResourceManager at mainData:13, got {rm_obj.type.name}"

    fid_sa4_in_md = _ensure_external_file_id(sf_md, "sharedassets4.assets")
    rm_tt = rm_obj.read_typetree()
    rm_tt["m_Container"] = [(k, v) for k, v in rm_tt["m_Container"] if k not in new_rm_entries]
    for rk, sa4_pid in sorted(new_rm_entries.items()):
        assert rk == rk.lower()
        rm_tt["m_Container"].append((rk, {"m_FileID": fid_sa4_in_md, "m_PathID": sa4_pid}))
    rm_tt["m_Container"].sort(key=lambda item: item[0])
    rm_obj.save_typetree(rm_tt)
    md_path.write_bytes(sf_md.save())

    # 4. Apply Zero-Code `T0 -> T3` Harmonic Layering across all 54 playable unit prefabs
    tier_counts: dict[str, int] = {"T0": 0, "T1": 0, "T1+": 0, "T2": 0, "T2+": 0, "T3": 0}
    layered_units = 0

    for branch, unit, guid, sfx_pid, expected_go_pid, vanilla_sounds, ambience, base_volume in PLAYABLE_54_UNIT_SFX_SPECS:
        prefab_path = obb_dir / guid
        assert prefab_path.is_file(), f"Missing playable unit prefab {guid} (branch{branch}/unit{unit})"
        env_u = UnityPy.load(prefab_path.read_bytes())
        sf_u = list(env_u.files.values())[0]

        obj_sfx = sf_u.objects[sfx_pid]
        parsed = parse_sfx_event_bytes(obj_sfx.get_raw_data())
        assert parsed["exact_size"], f"Corrupt SFXEvent raw layout in branch{branch}/unit{unit}:{sfx_pid}"
        assert parsed["m_Script_pathID"] == SFXEVENT_SCRIPT_PID
        assert parsed["m_GameObject_pathID"] == expected_go_pid

        tier_label, layers = build_unit_tier_harmonic_layers(branch, unit, vanilla_sounds, ambience, base_volume)
        # Preserve original `onEvent = 0 (Events.OnClick)` so `UnitAnimationEvent.hit()` -> `sfx.OnClick()` fires,
        # and set `playStyle = 0 (Style.OncePlayAll)` for multi-layer harmonic playback!
        new_raw = serialize_sfx_event_bytes(parsed["header_bytes"], parsed["onEvent"], 0, layers)
        obj_sfx.set_raw_data(new_raw)

        # Also normalize vestigial silent ManualEvent (`pid=137`) on `branch0/unit0` so zero `pan == 0.0f` remains
        if branch == 0 and unit == 0 and 137 in sf_u.objects:
            p137 = parse_sfx_event_bytes(sf_u.objects[137].get_raw_data())
            if p137["m_Script_pathID"] == SFXEVENT_SCRIPT_PID and p137["onEvent"] == 2:
                norm_items = [(0.0, it[1], it[2], 0.0, 1.0) for it in p137["playSounds"][:1]]
                sf_u.objects[137].set_raw_data(serialize_sfx_event_bytes(p137["header_bytes"], 2, 0, norm_items))

        prefab_path.write_bytes(sf_u.save())
        tier_counts[tier_label] += 1
        layered_units += 1

    return {
        "specialist": "UZM-F6-3",
        "updated_98_sfx_containers": updated_98_containers,
        "injected_sa4_repaired_clips": len(new_rm_entries),
        "sa4_pid_range": [SA4_REPAIRED_PID_START, SA4_REPAIRED_PID_END],
        "sa4_file_id_in_maindata": fid_sa4_in_md,
        "sa4_ress_untouched": True,
        "layered_playable_units": layered_units,
        "tier_distribution": tier_counts,
        "cache_summary": cache_manifest["summary"],
    }


# -----------------------------------------------------------------------------
# Public Interface 3: `verify_faz6_sfx_and_layering`
# -----------------------------------------------------------------------------
def verify_faz6_sfx_and_layering(obb_data_dir: Path, apk_data_dir: Path) -> dict[str, Any]:
    """Comprehensive binary + FFmpeg waveform gate verification for all 123 SFX clips, RM & 54 unit prefabs."""
    obb_dir = _resolve_data_dir(obb_data_dir)
    apk_dir = _resolve_data_dir(apk_data_dir)

    # 1. Verify `mainData` `ResourceManager` (`path_id = 13`) sorted order & all 123 SFX keys
    sf_md = list(UnityPy.load((apk_dir / "mainData").read_bytes()).files.values())[0]
    rm_obj = sf_md.objects[13]
    assert rm_obj.type.name == "ResourceManager"
    rm_tt = rm_obj.read_typetree()
    rm_container = rm_tt["m_Container"]
    rm_keys_ordered = [k for k, _ in rm_container]
    assert rm_keys_ordered == sorted(rm_keys_ordered), "KİLİT-4 FAIL: mainData ResourceManager m_Container is not sorted!"

    rm_lookup: dict[str, tuple[int, int]] = {k: (v["m_FileID"], v["m_PathID"]) for k, v in rm_container}

    # 2. Extract and FFmpeg-decode ALL 123 AudioClips directly from `obb_dir` containers
    expected_all: list[tuple[str, str, int, str, bool, int, bool]] = []
    for rm_key, guid, m_name, is_3d, ch, _, _ in EXISTING_98_SFX_SPECS:
        expected_all.append((rm_key, guid, 1, m_name, is_3d, ch, False))
    for sa4_pid, m_name, is_3d, ch, _, _ in REPAIRED_25_SFX_SPECS:
        expected_all.append((f"data/sfx/sounds/{m_name.lower()}", "sharedassets4.assets", sa4_pid, m_name, is_3d, ch, True))

    assert len(expected_all) == 123

    sf_sa4 = list(UnityPy.load((obb_dir / "sharedassets4.assets").read_bytes()).files.values())[0]
    # Verify existing streaming music AudioClips in sharedassets4 (PIDs 26, 27) remain untouched m_Stream=2
    for music_pid in (26, 27):
        if music_pid in sf_sa4.objects:
            raw_m = sf_sa4.objects[music_pid].get_raw_data()
            nlen_m = struct.unpack_from("<I", raw_m, 0)[0]
            off_m = 4 + ((nlen_m + 3) & ~3)
            stream_m = struct.unpack_from("<i", raw_m, off_m + 12)[0]
            assert stream_m == 2, f"sharedassets4 music PID={music_pid} m_Stream altered to {stream_m}!"

    decoded_hashes: dict[str, str] = {}
    silence_values: dict[str, float] = {}
    true_peaks: dict[str, float] = {}
    centroids: dict[str, float] = {}

    for rm_key, expected_file, expected_pid, m_name, expected_3d, expected_ch, is_rep in expected_all:
        assert rm_key in rm_lookup, f"Missing ResourceManager key: {rm_key}"
        fid, pid = rm_lookup[rm_key]
        ext_file = sf_md.externals[fid - 1].path.replace("archive:/", "").split("/")[-1]
        assert ext_file == expected_file and pid == expected_pid, (
            f"RM pointer mismatch for {rm_key}: got {ext_file}:{pid}, expected {expected_file}:{expected_pid}"
        )

        sf_target = sf_sa4 if expected_file == "sharedassets4.assets" else list(
            UnityPy.load((obb_dir / expected_file).read_bytes()).files.values()
        )[0]
        assert pid in sf_target.objects, f"Missing AudioClip {expected_file}:{pid}"
        obj = sf_target.objects[pid]
        assert obj.class_id == AUDIOCLIP_CLASS_ID, f"{expected_file}:{pid} class_id={obj.class_id} != 83"

        ac = parse_unity4_audioclip_stream1(obj.get_raw_data())
        assert ac["m_Name"] == m_name, f"{rm_key}: m_Name={ac['m_Name']!r} != {m_name!r}"
        assert ac["m_Format"] == 2 and ac["m_Type"] == 13 and ac["m_Stream"] == 1, f"{rm_key}: invalid AudioClip flags {ac}"
        assert ac["m_3D"] == expected_3d, f"{rm_key}: m_3D={ac['m_3D']} != {expected_3d}"
        assert ac["exact_aligned"], f"{rm_key}: raw AudioClip alignment error"

        mp3_bytes = ac["m_AudioData"]
        assert len(mp3_bytes) >= 1000 and mp3_bytes[0] == 0xFF and (mp3_bytes[1] & 0xFE) == 0xFA, (
            f"{rm_key}: invalid MPEG frame header 0x{mp3_bytes[:4].hex()}"
        )
        if is_rep:
            assert 3000 <= len(mp3_bytes) <= 10500, f"Repaired {m_name} byte size {len(mp3_bytes)} out of ~4-10 KB range"

        metrics = decode_and_measure_mp3(mp3_bytes, expected_ch)
        if is_rep:
            assert 0.20 <= metrics["duration_s"] <= 0.65, (
                f"Repaired {m_name} duration {metrics['duration_s']}s out of [0.20, 0.65]s"
            )
        assert metrics["leading_silence_ms"] <= KILIT5_SILENCE_HARD_LIMIT_MS, (
            f"KİLİT-5 FAIL on {m_name}: leading_silence_ms={metrics['leading_silence_ms']} > 16.0 ms"
        )
        assert metrics["true_peak_dbtp"] <= -1.0, (
            f"True Peak FAIL on {m_name}: {metrics['true_peak_dbtp']} dBTP > -1.0 dBFS"
        )
        assert metrics["true_peak_dbtp"] <= TRUE_PEAK_CEILING_DB, (
            f"True Peak strict ceiling FAIL on {m_name}: {metrics['true_peak_dbtp']} dBTP > {TRUE_PEAK_CEILING_DB} dBFS"
        )

        decoded_hashes[m_name] = _sha256_bytes(mp3_bytes)
        silence_values[m_name] = metrics["leading_silence_ms"]
        true_peaks[m_name] = metrics["true_peak_dbtp"]
        centroids[m_name] = metrics["spectral_centroid_hz"]

    assert len(set(decoded_hashes.values())) == 123, (
        f"Expected 123 unique SHA-256 digests in OBB, got {len(set(decoded_hashes.values()))}"
    )
    assert len({decoded_hashes["TowerAttackFire"], decoded_hashes["MenuMapClick"], decoded_hashes["notification"]}) == 3
    assert decoded_hashes["MenuBattleButton"] != decoded_hashes["MenuMainClick"]
    assert decoded_hashes["GameUnlockUnit"] != decoded_hashes["GameUpgradeUnit"]

    for i in range(1, 10):
        assert centroids[f"MenuSkillUp{i+1}"] > centroids[f"MenuSkillUp{i}"], (
            f"MenuSkillUp{i+1} centroid ({centroids[f'MenuSkillUp{i+1}']}) <= MenuSkillUp{i} ({centroids[f'MenuSkillUp{i}']})"
        )

    # 3. Scan ALL `SFXEvent` components across APK + OBB to prove ZERO unresolved `null` SoundFiles references!
    total_sfx_events = 0
    unresolved_refs: list[str] = []
    for fp in sorted(list(apk_dir.iterdir()) + list(obb_dir.iterdir())):
        if not fp.is_file() or fp.suffix in (".resS", ".mp4", ".mov", ".xml", ".png"):
            continue
        try:
            env = UnityPy.load(fp.read_bytes())
        except Exception:
            continue
        for sf in env.files.values():
            if not hasattr(sf, "externals"):
                continue
            if fp.name == "sharedassets0.assets":
                sa0_fids = {0}
            else:
                sa0_fids = {
                    idx + 1
                    for idx, ex in enumerate(sf.externals)
                    if ex.path.replace("archive:/", "").split("/")[-1] == "sharedassets0.assets"
                }
            if not sa0_fids:
                continue
            for o in sf.objects.values():
                if o.type.name == "MonoBehaviour":
                    rb = o.get_raw_data()
                    if len(rb) >= 36:
                        sfid, spid = struct.unpack_from("<ii", rb, 12)
                        if sfid in sa0_fids and spid == SFXEVENT_SCRIPT_PID:
                            total_sfx_events += 1
                            parsed = parse_sfx_event_bytes(rb)
                            for _, snd_idx, _, _, _ in parsed["playSounds"]:
                                ename = SOUNDFILES_ENUM_NAMES[snd_idx]
                                rk = f"data/sfx/sounds/{ename.lower()}"
                                if rk not in rm_lookup:
                                    unresolved_refs.append(f"{fp.name}:{o.path_id}:{ename}")

    assert len(unresolved_refs) == 0, f"Unresolved SoundFiles enum references remain: {unresolved_refs[:10]}"

    # 4. Verify all 54 playable unit prefabs (`prefabs/units/branch0..5/unit0..8`) harmonic layering
    verified_units = 0
    max_unit_delay_s = 0.0
    layer_counts_by_tier: dict[str, set[int]] = {}

    for branch, unit, guid, sfx_pid, expected_go_pid, vanilla_sounds, expected_amb, expected_vol in PLAYABLE_54_UNIT_SFX_SPECS:
        uk = f"prefabs/units/branch{branch}/unit{unit}"
        assert uk in rm_lookup, f"Missing unit RM key {uk}"
        sf_u = list(UnityPy.load((obb_dir / guid).read_bytes()).files.values())[0]
        parsed = parse_sfx_event_bytes(sf_u.objects[sfx_pid].get_raw_data())
        assert parsed["exact_size"], f"{uk}: exact_size failed"
        assert parsed["m_GameObject_pathID"] == expected_go_pid
        assert parsed["onEvent"] == 0, f"{uk}: onEvent={parsed['onEvent']} != 0 (Events.OnClick required by UnitAnimationEvent.hit)"
        assert parsed["playStyle"] == 0, f"{uk}: playStyle={parsed['playStyle']} != 0 (OncePlayAll)"

        items = parsed["playSounds"]
        for d_s, snd_i, amb_i, vol_f, pan_f in items:
            assert 0.0 <= d_s <= 0.01001, f"{uk}: delayFromStart={d_s} > 0.010s (16ms KİLİT-5 violation)"
            max_unit_delay_s = max(max_unit_delay_s, float(d_s))
            assert amb_i == expected_amb, f"{uk}: ambience={amb_i} != {expected_amb}"
            assert 0.80 <= pan_f <= 1.25, f"{uk}: pan/pitch={pan_f} out of harmonic range"
            rk_snd = f"data/sfx/sounds/{SOUNDFILES_ENUM_NAMES[snd_i].lower()}"
            assert rk_snd in rm_lookup, f"{uk}: layer sound {SOUNDFILES_ENUM_NAMES[snd_i]} missing in RM"

        if unit == 0:
            tier = "T0"
            assert len(items) == 1 and abs(items[0][0] - 0.0) < 1e-6 and abs(items[0][4] - 1.00) < 1e-4
        elif unit in (1, 2):
            tier = "T1_T1+"
            assert len(items) == 2
            assert 0.959 <= items[0][4] <= 0.981
            assert items[1][1] == SOUND_ENUM_FIREBALL_ATTACK_2 and abs(items[1][0] - 0.006) < 1e-5
            assert abs(items[1][3] - 0.28) < 1e-4 and abs(items[1][4] - 1.22) < 1e-4
        elif unit in (3, 4):
            tier = "T2_T2+"
            assert len(items) == 2
            assert 0.899 <= items[0][4] <= 0.931
            assert items[1][1] == SOUND_ENUM_FLAMETHROWER_ATTACK_1 and abs(items[1][0] - 0.008) < 1e-5
            assert abs(items[1][3] - 0.40) < 1e-4 and abs(items[1][4] - 1.08) < 1e-4
        else:
            tier = "T3"
            assert len(items) == 3
            assert abs(items[0][4] - 0.92) < 1e-4
            assert items[1][1] == SOUND_ENUM_GIANT_ATTACK_2 and abs(items[1][0] - 0.0) < 1e-6
            assert abs(items[1][3] - 0.52) < 1e-4 and abs(items[1][4] - 0.82) < 1e-4
            assert items[2][1] == SOUND_ENUM_MAGIC_ATTACK_1 and abs(items[2][0] - 0.010) < 1e-5
            assert abs(items[2][3] - 0.44) < 1e-4 and abs(items[2][4] - 1.18) < 1e-4

        layer_counts_by_tier.setdefault(tier, set()).add(len(items))
        verified_units += 1

    worst_sil_clip = max(silence_values, key=lambda k: silence_values[k])
    worst_tp_clip = max(true_peaks, key=lambda k: true_peaks[k])

    return {
        "status": "PASS",
        "verified_total_clips": len(expected_all),
        "verified_existing_98": 98,
        "verified_repaired_25": 25,
        "unique_sha256_count": len(set(decoded_hashes.values())),
        "rm_sorted": True,
        "scanned_sfx_events_total": total_sfx_events,
        "unresolved_null_enum_refs": len(unresolved_refs),
        "verified_playable_units": verified_units,
        "max_unit_layer_delay_ms": round(max_unit_delay_s * 1000.0, 3),
        "layer_counts_by_tier": {k: sorted(v) for k, v in sorted(layer_counts_by_tier.items())},
        "kilit5_max_leading_silence_ms": silence_values[worst_sil_clip],
        "kilit5_worst_silence_clip": worst_sil_clip,
        "kilit5_min_leading_silence_ms": min(silence_values.values()),
        "max_true_peak_dbtp": true_peaks[worst_tp_clip],
        "worst_true_peak_clip": worst_tp_clip,
        "min_true_peak_dbtp": min(true_peaks.values()),
    }


def _run_isolated_tmp_self_test(tmp_root: Path, rebuild_cache: bool = False) -> dict[str, Any]:
    """Copy ONLY required files + `_build` live state into `/tmp/uzm_f6_3_test`, run apply + verify, and clean up."""
    if tmp_root.exists():
        shutil.rmtree(tmp_root)
    try:
        tmp_obb = tmp_root / "obb_merged" / "assets" / "bin" / "Data"
        tmp_apk = tmp_root / "apk_data" / "assets" / "bin" / "Data"
        tmp_obb.mkdir(parents=True, exist_ok=True)
        tmp_apk.mkdir(parents=True, exist_ok=True)

        src_obb = REPO_ROOT / "_build" / "obb_merged" / "assets" / "bin" / "Data"
        src_apk = REPO_ROOT / "_build" / "apk_data" / "assets" / "bin" / "Data"

        shutil.copy2(src_apk / "mainData", tmp_apk / "mainData")
        if (src_apk / "sharedassets0.assets").is_file():
            shutil.copy2(src_apk / "sharedassets0.assets", tmp_apk / "sharedassets0.assets")

        # Copy all OBB data files (excluding large `.mp4`/`.mov`/`.resS` streaming media) for full 1,013 SFXEvent scan
        for fp in src_obb.iterdir():
            if fp.is_file() and fp.suffix not in (".mp4", ".mov", ".resS"):
                shutil.copy2(fp, tmp_obb / fp.name)

        apply_rep = ensure_and_apply_faz6_sfx_and_layering(tmp_obb, tmp_apk, rebuild_cache=rebuild_cache)
        verify_rep = verify_faz6_sfx_and_layering(tmp_obb, tmp_apk)
        # Also test idempotency (second apply on already-modified copy)
        apply_rep_2 = ensure_and_apply_faz6_sfx_and_layering(tmp_obb, tmp_apk, rebuild_cache=False)
        verify_rep_2 = verify_faz6_sfx_and_layering(tmp_obb, tmp_apk)
        return {
            "apply_report": apply_rep,
            "verify_report": verify_rep,
            "idempotent_reapply_status": verify_rep_2["status"],
            "idempotent_unique_sha256": verify_rep_2["unique_sha256_count"],
        }
    finally:
        if tmp_root.exists():
            shutil.rmtree(tmp_root)


def main() -> None:
    parser = argparse.ArgumentParser(description="UZM-F6-3 Eclipse 123 SFX & T0->T3 Layering Specialist")
    parser.add_argument("--build-cache", action="store_true", help="Build/validate 123 MP3 clips in _build/faz6_sfx_cache")
    parser.add_argument("--force-rebuild", action="store_true", help="Force regenerate all 123 MP3 clips")
    parser.add_argument("--self-test-tmp", type=str, default="", help="Run isolated integration test in temporary folder")
    args = parser.parse_args()

    if args.build_cache or args.force_rebuild:
        manifest = ensure_faz6_sfx_cache(force_rebuild=args.force_rebuild)
        print(json.dumps(manifest["summary"], indent=2, ensure_ascii=False))

    if args.self_test_tmp:
        res = _run_isolated_tmp_self_test(Path(args.self_test_tmp), rebuild_cache=False)
        print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
