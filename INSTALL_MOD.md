# Asıl APK (telefon) vs MOD

**Asıl APK = telefondan çekilen** — proje kökünde yalnızca:

| Dosya | Rol |
|------|------|
| **`FirstWoodWar_2.4_phone.apk`** (proje kökü) | Tek kaynak: TECNO KF8 üzerinde kurulu oyun (`adb pull`) |
| `tablet_base.apk` (bu klasör) | Mod/repack scriptleri için aynı baytların kopyası |

MOD APK’lar (`FirstWoodWar_2.4_MOD_unlimited_nuts_v3.apk` vb.) telefonda **kurulu değil**; yalnızca test için. Arşiv: `archive/old_mod/`.

---

# First Wood War 2.4 — Unlimited Nuts MOD — Install

## Output APK
`FirstWoodWar_2.4_MOD_unlimited_nuts_v3.apk` (signed with standard Android **debug** keystore for sideload testing).

**Do not use** old builds (`tablet_live_base.apk` v2, or v3 APK built before 2026-08-13 evening hotfix) — those caused `InvalidProgramException` and launch failure.

## Mod behavior
- **Player (human):** unlimited nuts via `spent` bypass (no resource deduction).
- **AI / competitor:** vanilla spend logic (separate `getBotResources` instance).
- **`canSpent` is vanilla** — affordability UI uses `UpgradesPlatformUnit.canBuy`, patched to always return true so tutorial soldiers spawn.

## Requirements
- Original game data (OBB) from the same XAPK/APK combo — **do not use a different version OBB**.
- Uninstall any Play Store / other-signed install of this package first (signature mismatch).

## OBB from XAPK
1. Open or extract `First+Wood+War_2.4_apkcombo.com.xapk` (or the `xapk` folder).
2. Copy the main OBB file (name like `main.<version>.com.motion.firstwoodwar.strategy.castle.tower.defense.obb`) to the device:
   - `Android/obb/com.motion.firstwoodwar.strategy.castle.tower.defense/`
3. If the folder does not exist, create it exactly with that package name.

## Install modded APK
1. Copy `FirstWoodWar_2.4_MOD_unlimited_nuts_v3.apk` to the phone/tablet.
2. Enable **Install unknown apps** for your file manager / browser.
3. Install: `adb install -r FirstWoodWar_2.4_MOD_unlimited_nuts_v3.apk`
4. Launch the game **after** the OBB is in place.
5. If switching from a broken older mod: `adb shell pm clear com.motion.firstwoodwar.strategy.castle.tower.defense`

## Patches applied (Assembly-UnityScript.dll)
| Method | Strategy | Effect |
|--------|----------|--------|
| `PlayerResources.spent` ×2 | 18-byte null-safe human-only prefix | Human: no spend; AI/null: vanilla |
| `PlayerResources.canSpent` (fat + tiny) | **vanilla** | Avoids `InvalidProgram` at `ceq` |
| `MenuPoints.isNextLevel` | `ldc.i4.1; ret` body (2 bytes) | All map nodes show unlocked |
| `UpgradesPlatformUnit.canBuy` | `ldc.i4.1; ret` (tiny, 2 bytes) | Tutorial soldier spawn / unit buyable |
| `TutorialItem.Update` wait branch | 5× `nop` at offset 74956 | Soldier-arrival wait auto-advances (anti soft-lock) |
| `Assembly-CSharp-firstpass.dll` | **vanilla** | Tutorial/IAP DLL untouched |

Run `python patch_all_mod.py` then `python repack_apk.py` to rebuild.

## Notes
- Repacked without original `META-INF`; re-signed with `jarsigner` + `~/.android/debug.keystore` (alias `androiddebugkey`).
- If install fails with **App not installed**, uninstall the official app and ensure no split/conflicting installs remain.
- Older APK variants in this folder are for reference only — use **v3 hotfix** build only.

