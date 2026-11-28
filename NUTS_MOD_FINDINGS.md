# First Wood War v2.4 — Unlimited Nuts (Fındık) Mod Findings

## Executive summary

In this Unity **Mono** build, player "nuts" (UI: nuts / fındık) are implemented as **`PlayerResources.wood`** with enum **`ResourceType.Wood`**. Game logic lives mainly in **`Assembly-UnityScript.dll`** inside the APK, not in `Assembly-CSharp.dll` (minimal) and not in the OBB (no Managed DLLs there).

**Recommended mod:** patch `Assembly-UnityScript.dll` so spending never deducts and affordability checks always pass. OBB/assets changes are not useful for balances (strings/achievements only).

---

## 1. DLL string / metadata scan

| DLL | Nut-related content |
|-----|---------------------|
| `Assembly-UnityScript.dll` | **Main game logic**: `earnNuts`, `freeNuts`, `OnGetNuts`, `EarnedNuts`, `HeroFreeNuts`, `WoodValue`, `NutsValue`, `PlayerResources`, `ResourceType.Wood` |
| `Assembly-CSharp-firstpass.dll` | `BuyNuts1/2/3` (Play IAP ids), `PlayerPrefsExt` (`SetIntSecure`, `saveHacked`, `isHacked`), `NutsPlayAnimation`, Tapjoy/shop bridge |
| `Assembly-CSharp.dll` | `itemsTree`, `PlayerPrefs` only |
| System/mscorlib | noise (Currency, nut substring) |

**ResourceType enum:** `Wood`, `Mana`, `Gold`, `Gems` — no separate `Nuts` type; nuts are **wood** in code.

---

## 2. Key classes & methods

### PlayerResources (`Assembly-UnityScript.dll`)
- Properties: `wood`, `gold`, `gems`, `mana`, `woodMax`
- Fields: `__wood`, `defaultWood`, `mainResources`
- **`spent`** — deducts resources when buying/upgrading
- **`canSpent`** — checks if player can afford cost
- **`mining`**, **`save`**, **`update`**

### Shop / economy hooks
- **`Shop.freeNuts`** — free nut grants
- **`MainLoader.earnNuts`** — earning nuts (ads/rewards)
- **`ShopMain.showJailMessage`** — jailbreak blocks nut shop (see localization `JailBrake.*`)
- **`ShopMain.NoMoney`**, **`showNoMoneyWindow`**

### Achievements / events
- **`AchievementsConfigEvents.OnGetNuts`**, **`GlobalEvents.OnGetNuts`**

### Save / anti-tamper (`Assembly-CSharp-firstpass.dll`)
- **`PlayerPrefsExt`**: `SetIntSecure`, `GetIntSecure`, `saveHacked`, `isHacked`
- Saves are not plain PlayerPrefs; editing saves is harder than IL patch.

### IAP
- Product ids: **`BuyNuts1`**, **`BuyNuts2`**, **`BuyNuts3`** (+ `BuyMoney1/2`)

---

## 3. OBB search

- **2300** entries under `assets/bin/Data/`; **no** Managed DLLs in OBB.
- Nut strings in localization (`sharedassets4.assets.split10`): `Menu32 = Nuts Spent`, `HeroFreeNuts*`, `config.achievements.Get10nuts`, Turkish `fındık`, shop texts, **`JailBrake`** jailbreak message.
- Files with `BuyNuts` / `HeroFreeNuts`: small Unity asset blobs (UI/config), not numeric economy tables.
- **`itemsTree`** appears only as a string in `Assembly-CSharp.dll` (item tree UI), not nut balance.

---

## 4. Recommended modification approach (ranked)

1. **Patch `Assembly-UnityScript.dll` in the APK** (best)  
   - `PlayerResources.canSpent` → always `true`  
   - `PlayerResources.spent` → no-op (`ret`)  
   - Optional: `get_wood` return large constant; `ShopMain.showJailMessage` no-op on jailbroken devices.

2. **Memory editor / GameGuardian** — freeze `wood` at runtime (no repack).

3. **Save editing** — discouraged; `PlayerPrefsExt` + secure ints.

4. **OBB / config edits** — **not recommended**; no authoritative nut balances found.

---

## 5. Applied patches (verified offsets)

Script: `patch_nuts_apply.py`  
Backup: `Assembly-UnityScript.dll.bak`

| Method | File offset (IL body) | Header offset | Old IL size | New IL (hex) | Effect |
|--------|----------------------|---------------|-------------|--------------|--------|
| `PlayerResources.spent` | **151452** | 151444 | 249 | `2a` | Skip deduction |
| `PlayerResources.canSpent` | **152114** | 152106 | 39 | `172a` | Always affordable (`ldc.i4.1; ret`) |

**Restore:** copy `.bak` over `Assembly-UnityScript.dll`.

---

## 6. Repack steps (Android)

1. Replace `assets/bin/Data/Managed/Assembly-UnityScript.dll` inside the APK (from `apk_extracted` or re-unzip XAPK).
2. Re-sign APK (apksigner / uber-apk-signer). Install over same signature or uninstall first.
3. OBB (`main.53.*.obb`) unchanged.
4. Package: `com.motion.firstwoodwar.strategy.castle.tower.defense`

---

## 7. Tools created

| File | Purpose |
|------|---------|
| `nut_currency_analysis.py` | Metadata + offset discovery |
| `patch_nuts_apply.py` | Apply/verify binary IL patches |
| `disasm_nut_methods.py` | IL dump helper |

Install **.NET SDK + ilspycmd** for full decompile: `PlayerResources`, `Shop`, `MainLoader`.

---

## 8. Caveats

- Two `spent` / `canSpent` metadata entries exist; only one `spent` IL body matched in the binary; patched overload used in practice.
- IAP still goes through Play Store.
- Jailbreak shop block is separate; patch `showJailMessage` if shop stays closed on rooted devices.
