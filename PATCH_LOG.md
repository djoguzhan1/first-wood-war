# First Wood War v2.4 — Tablet Mod Patch Log

Date: 2026-08-13 (evening hotfix)  
Package: `com.motion.firstwoodwar.strategy.castle.tower.defense`  
Target device: Huawei TGR-W09 tablet (`3GKUN24517G01082`)  
Script: `patch_all_mod.py` → `repack_apk.py`

## Active patches (Assembly-UnityScript.dll only)

| Method | Strategy | Effect |
|--------|----------|--------|
| `PlayerResources.spent` ×2 | 18-byte null-safe human-only prefix (`App.playerMain.resources` ceq) | Human: no spend; AI/null: vanilla IL from byte 18 |
| `PlayerResources.canSpent` (fat) | **vanilla** | Prefix removed — 18-byte `ceq` caused `InvalidProgramException` |
| `PlayerResources.canSpent` (tiny) | **vanilla** | Wrapper delegates to fat overload |
| `MenuPoints.isNextLevel` | Body replaced: `ldc.i4.1; ret` (`172a`, code size 2) | All map nodes show unlocked |
| `UpgradesPlatformUnit.canBuy` | Tiny body replaced: `ldc.i4.1; ret` (`172a`, header `0x0a` size 2) | Tutorial soldier spawn / unit buyable |
| `TutorialItem.Update` wait branch | `brfalse +38` → 5× `nop` at file offset `74956` | Auto-advance soldier-arrival wait (soft-lock safety) |
| `Assembly-CSharp-firstpass.dll` | **vanilla** | Tutorial/menu scripts untouched |

### spent prefix (18 bytes)

```
027e970000042c0a7be6060004fe012c012a
ldarg.0; ldsfld App.playerMain; brfalse.s +10; ldfld resources; ceq; brfalse.s +1; ret
```

| Path | IL flow |
|------|---------|
| `playerMain == null` (loading/animation) | `brfalse.s +10` → byte 18 vanilla (no `ldfld` NRE) |
| Human (`this == App.playerMain.resources`) | `ceq` true → `ret` (free spend) |
| AI (separate `getBotResources` instance) | `ceq` false → `brfalse.s +1` → byte 18 vanilla IL |

Unlimited nuts: **human `spent` bypass only**. `canSpent` is vanilla — UI may still show affordability checks.

## Root cause: tutorial soldiers never spawn (2026-08-13)

Call chain: `UpgradesPlatform.init` → `UpgradesPlatformUnit.init` → `createUnit` → `updateStates` → `canBuy` → `PlayerResources.canSpent`.

| Issue | Cause | Fix |
|-------|-------|-----|
| Soldiers don't arrive (v3) | `canBuy` calls vanilla `canSpent`; player lacks nuts in tutorial → returns false | Patch `UpgradesPlatformUnit.canBuy` → `172a` (always true) |
| Prior crash | Broken human-only `canSpent` prefix caused `InvalidProgramException` at `ceq` | Keep `canSpent` vanilla (no prefix overlay) |

Scope: `canBuy` patch is tutorial/unit-spawn scoped — does not alter global `canSpent` IL.

After spawn, tutorial waits on `TutorialMessage.waitTargetCompleted` (set when soldiers hit lumber-mill trigger via `EventSendMessage` → `OnClickWaitTarget`). Fixing `canBuy` unblocks unit creation so soldiers can path to the trigger. **Safety net:** `TutorialItem.Update` wait `brfalse` NOP'd so the step auto-advances even if trigger/pathing fails on tablet.

## Root cause: launch failure (CRITICAL — 2026-08-13 evening hotfix)

Tablet would not open menu; Unity logged:

```
InvalidProgramException: Invalid IL code in MenuPoints:isNextLevel: IL_0025: stloc.3
InvalidProgramException: Invalid IL code in PlayerResources:canSpent: IL_000d: ceq
```

| Issue | Cause | Fix |
|-------|-------|-----|
| `isNextLevel` crash | 9-byte in-place inject left invalid trailing IL; wrong opcode `0x0D` (`stloc.3`) in inject | Replace entire body with `172a` (always true), trim code size to 2 |
| `canSpent` crash | 18-byte prefix starts with `ldarg.0`; vanilla resumes at byte 18 with `ldarg.1` on empty stack — verifier rejects `ceq` | Revert fat `canSpent` to vanilla |
| Animation freeze (v2) | null `playerMain` NRE | `brfalse.s +10` null-safe prefix on `spent` (kept) |

After fix: `adb install -r` + `pm clear` → game opens, no `InvalidProgram` in logcat.

## Root cause: mainResources guard is wrong (v2)

| Finding | Evidence |
|---------|----------|
| `mainResources` only written in `PlayerResources.setMain()` | Only `stfld 0x55` site in entire DLL |
| `setupResources` has **zero IL callers** | Never invoked from compiled game code |
| Gameplay resources are **separate instances** | `initPlayer` → `getPlayerResources`, `initBot` → `getBotResources` |
| Correct discriminator | **Reference equality** with `App.playerMain.resources` |

## Build

```powershell
python patch_all_mod.py
python repack_apk.py
```

Output: `FirstWoodWar_2.4_MOD_unlimited_nuts_v3.apk`

## Install (tablet)

1. OBB: `xapk/Android/obb/.../main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb`
2. `adb install -r FirstWoodWar_2.4_MOD_unlimited_nuts_v3.apk`
3. After switching from broken build: `adb shell pm clear com.motion.firstwoodwar.strategy.castle.tower.defense`

## Verification (post hotfix)

On device DLL:
- `spent@159136` / `159268`: `027e970000042c0a7be6060004fe012c012a` ✓
- `canSpent@159800`: vanilla (`0314285301000a…`) ✓
- `isNextLevel@299928`: `172a` (code size 2) ✓
- `canBuy@268461`: `172a` with tiny header `@268460` = `0x0a` (code size 2) ✓
- `TutorialItem.Update` wait `@74956`: `0000000000` (5× NOP) ✓

Restore vanilla: copy `Assembly-UnityScript.dll.bak` over `Assembly-UnityScript.dll`, repack.
