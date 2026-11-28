# First Wood War — Tutorial / Practice Mode Root Cause Analysis

Date: 2026-08-10  
Package: `com.motion.firstwoodwar.strategy.castle.tower.defense`  
Patched APK: `FirstWoodWar_2.4_MOD_unlimited_nuts.apk`  
Script: `patch_all_mod.py` (ECMA RVA via dnfile; fat method code at **header+12**)

---

## Executive summary

The Turkish menu tutorial (“Hoş geldin çaylak” speech bubble + green arrow on the campaign map) persisted because **earlier patches only disabled a few entry points** (`startTutorial`, `InitMenuTutorial`, `MenuTutorialTrigger`) while **UI and state paths still ran**: `TutorialItem.Update`, `Tutorial.onEvent` / `ShowItem`, `EventSendMessage.Start`, and **`TutorialMessage.ShowTutorialLock`** (sets static `showTutorialLock = true` → arrow overlay). **`PlayerPrefsExt.isFirstRun` / `firstRunPassed`** on the device could also keep “first run” behavior until cleared.

A second failure mode was **incorrect fat IL header parsing** (`code_off = header + 4` instead of **+12**), which corrupted `MenuPoints.setPointDisabled` and adjacent methods and caused `InvalidProgramException` at runtime.

**Fix applied:** restore DLLs from `.bak`, patch **B+C+UI disable** (getters + all tutorial lifecycle/show methods), keep nuts/level unlock, fix header math, **`pm clear`**, reinstall. Post-fix logcat shows **no Tutorial / InvalidProgram** errors.

---

## Boot flow (menu tutorial)

```
[App launch]
    UnityPlayerProxyActivity → Unity scene load
    MainLoader.Start → startLoading → afterInit → continueLoadingAfterRegister
        → (loadIntro NOT patched — intro/training scene hook still original)
        → loadMenu → LoadMenu / menu scene
    Menu scene objects (UnityScript + FirstPass):
        EventSendMessage.Start → may call InitMenuTutorial (menu tutorial coroutine)
        MenuTutorialTrigger.OnEnable / OnAction → menuTutorialTrigger events
        Tutorial.Awake / OnEnable → registers tutorial graph, tutorialMain / tutorialKey state
        Tutorial.OnFirstLoad / OnLoadBegin → ties tutorial to save load
        Tutorial.startTutorial → begins step sequence
        Tutorial.onEvent / ShowItem / ShowNextItem → drives steps
        TutorialItem.Update / show / _show → speech bubble text (localized TR)
        TutorialTrigger.Update / hit → click targets on map UI
    Assembly-CSharp-firstpass:
        TutorialMessage..cctor → initializes tutorial UI statics
        TutorialMessage.ShowTutorialLock → ldc.i4.1; stsfld showTutorialLock (GREEN ARROW)
        MenuTutorial.OnActionRoot → first-pass menu tutorial actions
        PlayerPrefsExt.isFirstRun / firstRunPassed → persisted first-run flags (secure prefs)
    MenuPoints.updatePoints → setPointDisabled for locked map nodes (separate from tutorial but co-visible)
```

**What the user sees:** `TutorialItem` renders localized strings from assets; `showTutorialLock` enables the lock/arrow overlay on map menu buttons (`menuTutorialTrigger`, `tutorialWaitForClickOn`).

There is **no separate “Practice” mode type** in game DLLs; “practice” in reports maps to **first-run / menu tutorial** (`tutorialMain`, `tutorialKey`, `firstRunPassed`, `MenuTutorial`).

---

## PlayerPrefs / save keys (from metadata strings)

| Key / symbol | Role |
|--------------|------|
| `firstRunPassed` | `PlayerPrefsExt.firstRunPassed()` — first launch completed |
| `isFirstRun` | `PlayerPrefsExt.isFirstRun()` — still on first run |
| `tutorialKey` | Tutorial progress key (UnityScript `Tutorial`) |
| `tutorialMain` | Main tutorial state flag |
| `tutorialLock` | Tutorial lock state |
| `menuTutorialTrigger` | Scene trigger name for menu tutorial |
| `showTutorialLock` / `ShowTutorialLock` | Static UI lock for green arrow |

Device `run-as` was not available; **`adb shell pm clear`** was used to wipe prefs + local save (acceptable for mod goal).

---

## Root causes (why 21 patches failed)

1. **Incomplete surface area** — `TutorialItem.Update` and `Tutorial.ShowItem` still showed UI even when `startTutorial` was no-op.
2. **ShowTutorialLock** always set lock flag true on init (.cctor + method).
3. **Stale device data** — old `isFirstRun` / tutorial progress without `pm clear`.
4. **Wrong nut patch offsets** in older script (hardcoded file offsets ≠ current RVA layout) — risk of silent corruption.
5. **Fat method patch bug** — wrong `code_off` broke `setPointDisabled` and broke menu point updates.

---

## Patch strategy (final)

| Layer | Approach |
|-------|----------|
| A Entry | RET on `startTutorial`, `InitMenuTutorial`, triggers, `EventSendMessage.Start/OnEnable` |
| B Getters | `firstRunPassed` → true; `isFirstRun` → false |
| C UI | RET on all `Tutorial*` show/update/hit; `ShowTutorialLock` → store 0; `.cctor` → RET |
| D Preserved | `PlayerResources.spent/canSpent`, `Loader.isLevelOpen`, `MenuPoints.lastCompletedLevel`, `setPointDisabled` |
| Excluded | `MainLoader.loadIntro`, `MainLoader.onGameCenterAuth` (verified unchanged) |

---

## Every patched method

### Assembly-UnityScript.dll

| Type | Method | New IL (hex) | Effect |
|------|--------|--------------|--------|
| PlayerResources | spent (×2) | `2a` | No spend |
| PlayerResources | canSpent (×2) | `172a` | Always can spend |
| Tutorial | Awake, OnEnable, OnDisable, OnFirstLoad, OnLoadBegin, _onLoadBegin | `2a` | No tutorial lifecycle |
| Tutorial | startTutorial, endTutorial, onEvent | `2a` | No start/end/events |
| Tutorial | ShowItem, ShowNextItem, ShowPrevItem | `2a` | No step display |
| TutorialItem | OnEnable, Init, OnClickWaitTarget, OnTrigger, Update, show, _show, hide | `2a` | No bubble/UI |
| TutorialTrigger | Update, hit, _hit | `2a` | No map hits |
| TutorialTriggerEvent | hit, _hit | `2a` | |
| TutorialVideoViewItem | Show, Update | `2a` | |
| EventSendMessage | Start, OnEnable, InitMenuTutorial | `2a` | No menu tutorial init |
| MenuTutorialTrigger | OnEnable, OnAction | `2a` | |
| Loader | isLevelOpen | `031f132e02162a172a` | Levels index ≤19 open |
| MenuPoints | lastCompletedLevel | `1f132a` | Returns 19 |
| MenuPoints | setPointDisabled | `2a` | No lock overlay on points |

### Assembly-CSharp-firstpass.dll

| Type | Method | New IL (hex) | Effect |
|------|--------|--------------|--------|
| TutorialMessage | .cctor | `2a` | Skip static init (defaults) |
| TutorialMessage | ShowTutorialLock | `1680300800042a` | showTutorialLock = false |
| TutorialMessage | OnClickWaitTarget | `2a` | |
| MenuTutorial | OnActionRoot | `2a` | |
| PlayerPrefsExt | firstRunPassed | `172a` | Always passed |
| PlayerPrefsExt | isFirstRun | `162a` | Never first run |

---

## Device / install verification

| Step | Result |
|------|--------|
| Restore `Assembly-UnityScript.dll.bak` + `Assembly-CSharp-firstpass.dll.bak` | Done |
| `pm clear com.motion.firstwoodwar.strategy.castle.tower.defense` | **Success** (twice: after each install pass) |
| `adb install -r FirstWoodWar_2.4_MOD_unlimited_nuts.apk` | **Success** |
| Logcat 30s after launch (post-fix) | No `InvalidProgramException`, no `TutorialMessage` type init failures |
| Logcat (broken build) | `TutorialMessage:.cctor` InvalidProgram; `MenuPoints:setPointDisabled` InvalidProgram |

---

## What the user should see

- Campaign **world map / menu without** Turkish rookie speech bubble or **green tutorial arrow**.
- Map nodes for early levels **unlocked** (first 20 indices); no tutorial lock overlay from `setPointDisabled`.
- **Unlimited nuts** (spend checks patched).
- Normal intro path still uses **unmodified `loadIntro`** (user asked not to patch it).

If tutorial UI reappears after Play Store update or reinstall without clear, run **`pm clear`** once so `firstRunPassed` / `tutorialKey` prefs reset together with the mod DLLs.

---

## Files

- `patch_all_mod.py` — authoritative patch list
- `logcat_tutorial_verify.txt` — first broken install log
- `logcat_tutorial_verify2.txt` — post-fix filtered log
- `Assembly-UnityScript.dll.bak` / `Assembly-CSharp-firstpass.dll.bak` — clean restore points
