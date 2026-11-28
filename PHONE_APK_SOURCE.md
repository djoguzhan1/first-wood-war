# First Wood War — Asıl APK (telefon)

**Asıl APK = telefondan çekilen kurulu sürüm.** MOD veya eski tablet kopyaları asıl APK değildir.

**Tarih:** 2026-08-14  
**Cihaz:** TECNO KF8 (`adb` bağlı)  
**Paket:** `com.motion.firstwoodwar.strategy.castle.tower.defense`  
**Sürüm:** 2.4 (versionCode 53)

## Proje kökündeki tek dosya

| Dosya | Açıklama |
|-------|----------|
| **`FirstWoodWar_2.4_phone.apk`** | Telefondan `adb pull` ile alınan kurulu APK — **projedeki asıl / tek kaynak** |

Boyut: 13 084 772 bayt (düzeltme + debug imza)  
SHA-256 (önceki pull): ``97FB904AE22CCE404C2C19E5C5F20E845A8D2FC6DCD2AF5B95ECBB9DA53532B4``; güncel: ``254B32EAD0C3B27EEF7D8772CD6985F233971A887682AA9786AA84BF7C22D07A``

## Mod / analiz kopyası (aynı baytlar)

| Dosya | Açıklama |
|-------|----------|
| `apk_analysis_temp/first-wood-war/tablet_base.apk` | `repack_apk.py` için çalışma kopyası; telefon APK ile aynı içerik |

Yeniden mod üretmeden önce telefon APK değiştiyse kök dosyayı buraya kopyalayın:
`Copy-Item FirstWoodWar_2.4_phone.apk apk_analysis_temp\first-wood-war\tablet_base.apk -Force`

## Arşiv (asıl APK değil)

- `archive/old_mod/FirstWoodWar_2.4_MOD_unlimited_nuts_v3.apk` — MOD (~13.7 MB); telefonda **yok**
- `apk_analysis_temp/first-wood-war/archive/old_mod/` — eski MOD / tablet kopyaları

MOD v3 farklı imza ve boyut; telefon kurulumu ile **eşleşmez**.

## Telefondan yeniden çekmek

```powershell
adb shell pm path com.motion.firstwoodwar.strategy.castle.tower.defense
adb pull "<base.apk yolu>" FirstWoodWar_2.4_phone.apk
Copy-Item FirstWoodWar_2.4_phone.apk apk_analysis_temp\first-wood-war\tablet_base.apk -Force
```

## 2026-08-14 — ekonomi yamaları geri alındı (mavi bot)

Kurulu APK DLL'inde **367 bayt** MOD kalmıştı: `PlayerResources.spent` (2 overload), `canSpent` (2), `MenuPoints.isNextLevel`. Bot vanilla `ComputerBot*` koduyla aynı ekonomi API'sini kullandığı için mavi taraf hileli görünüyordu.

| | |
|--|--|
| **Düzeltme** | APK içi `Assembly-UnityScript.dll.bak` ile yalnızca 367 bayt geri yüklendi; `ComputerBot*` / `canBuy` değişmedi |
| **Yedek** | `archive/FirstWoodWar_2.4_phone_pre_economy_fix_20260814_191802.apk` |
| **Güncel SHA-256** | `254B32EAD0C3B27EEF7D8772CD6985F233971A887682AA9786AA84BF7C22D07A` (debug imzalı repack) |
| **Kurulum** | `adb shell pm install -r` → Success (3GKUN24517G01082) |
| **Script** | `apk_analysis_temp/first-wood-war/_revert_economy_phone.py` |

## 2026-08-14 - oyuncu fındık hilesi geri (bot vanilla)

| | |
|--|--|
| **Amaç** | MOD v3 ile aynı **18 bayt** PlayerResources.spent öneki: yalnızca App.playerMain.resources (insan) harcamayı atlar; bot/AI vanilla spent gövdesine düşer |
| **Dokunulmayan** | canSpent (vanilla), ComputerBot*, canBuy, MenuPoints.isNextLevel |
| **Yedek** | `archive/FirstWoodWar_2.4_phone_pre_human_spent_20260814_193357.apk` (önceki vanilla-ekonomi sürümü) |
| **Güncel SHA-256** | `254B32EAD0C3B27EEF7D8772CD6985F233971A887682AA9786AA84BF7C22D07A` |
| **Script** | `apk_analysis_temp/first-wood-war/_apply_human_spent_phone.py` |
| **Doğrulama** | `_mavi_phone_patch_check.py`: spent farklı, canSpent+bot identical; spent öneki MOD v3 ile birebir |

## 2026-08-14 — fındık hilesi düzeltildi (PlayerInfo.resources)

| | |
|--|--|
| **Kök neden** | Mağaza/meta `PlayerInfo.resources` kullanıyor; önceki yama `App.playerMain.resources` ile eşleştiriyordu (maç havuzu — farklı nesne). `PlayerInfo.spentResources` → `spent` **overload 2** (sadece spent1 yamalanmıştı). `canSpent` vanilla kaldığı için `ShopMain.buy*` satın almayı reddediyordu. |
| **Fındık kodda** | Ayrı `Nuts` enum yok; meta fındık = `PlayerInfo.resources.__wood` / `ResourceType.Wood`. Maç odunu = `playerMain.resources` (ayrı `PlayerResources` örneği). |
| **Yama** | `spent` ×2 + `canSpent` (fat): `this == PlayerInfo.resources` → harcama yok / her zaman alınabilir; bot ve maç odunu vanilla |
| **Script** | `apk_analysis_temp/first-wood-war/_apply_findik_fix_phone.py` |
| **Yedek** | `archive/FirstWoodWar_2.4_phone_pre_findik_fix_20260814_203441.apk` |
| **SHA-256** | `83E255CD3BEEAC1C31BE19A7A06D31972C815BA6E7B8E44BF93BB68250815E57` |
| **Kurulum** | `adb install -r` → Success (`3GKUN24517G01082`) |

## 2026-08-14 — animasyon düzeltmesi v2 (wood-only skip)

| | |
|--|--|
| **Kök neden** | Önceki yama `br.s` ile doğrudan `update()` epiloguna atlıyordu; tüm kaynak düşümleri (gold tween dahil) atlanınca mağaza `waitingWin` / `addValue` animasyonları tamamlanmıyordu. |
| **Yama** | MOD v3 mantığı: `spent1` → yalnızca Wood/fındık bloğunu atla (`br.s +28` → IL+38); gold+update vanilla akışı devam eder. `spent2` → PlayerInfo için `ret`. `canSpent` fat + `isNextLevel` aynı. Bot/`canBuy` vanilla. |
| **Taban** | `FirstWoodWar_2.4_phone.apk` içindeki `.bak` (vanilla telefon DLL); MOD v3 APK tabanı **değil**. |
| **Script** | `apk_analysis_temp/first-wood-war/_apply_findik_fix_phone.py` |
| **Yedek** | `archive/FirstWoodWar_2.4_phone_pre_findik_fix_20260814_204914.apk` |
| **SHA-256** | `5736B9F814413D5B5C227088D79E8C58FE3DA9893EF4310C08BB73B0883BBBE0` |
| **Kurulum** | `adb install -r` → Success (`3GKUN24517G01082`) |

## 2026-08-14 — animasyon düzeltmesi v3 (vanilla spent + canSpent top-up)

| | |
|--|--|
| **Kök neden** | Fındık harcamasını atlatan `spent` yamaları kaynak değerini değiştirmiyordu; `waitingWin` / `doContentTween` tween'leri başlangıç≠bitiş bekliyor. `spentResources` zaten `update()` çağırıyordu. |
| **Yama** | `spent` ×2 **vanilla**. `canSpent` fat: `PlayerInfo.resources` → `set_wood(0x7FFFFFFF)` sonra `true`. `isNextLevel` → `172a`. Bot/`canBuy` vanilla. |
| **Taban** | `FirstWoodWar_2.4_phone.apk` + iç `.bak` (telefon pull); MOD v3 tabanı değil. |
| **Script** | `apk_analysis_temp/first-wood-war/_apply_findik_fix_phone.py` |
| **Yedek** | `archive/FirstWoodWar_2.4_phone_pre_findik_fix_20260814_205908.apk` |
| **SHA-256** | `195614DD846C24CB10CC263C3DFE2620F95DC7886E97EB6F7FB707F2E708F653` |
| **Kurulum** | `adb install -r` → Success (`3GKUN24517G01082`; cihaz pull hash eşleşti) |

## 2026-08-14 — KRİTİK: yükleme ekranı takılması düzeltildi (minimal fındık v4)

| | |
|--|--|
| **Semptom** | Splash/loading ekranında maske logosu, progress bar ilerlemiyor |
| **OBB** | Cihazda mevcut: `main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb` (173 MB) — sorun OBB eksikliği **değil** |
| **Kök neden** | Önceki yamalar: (1) `canSpent` fat IL boyutu +2 bayt taşması → `InvalidProgramException`; (2) `MenuPoints.isNextLevel` → `172a` yükleme akışını bozuyordu; (3) `playerMain.resources` / bot yamaları istenmeyen yan etki |
| **Geri alınan** | Tam vanilla `.bak` tabanı; `spent`×2, `canSpent`×2, `isNextLevel`, `ComputerBot*`, `canBuy` = %100 vanilla |
| **Minimal yama (21 bayt)** | `spent` overload 2: `this == PlayerInfo.resources` → erken `ret` (meta fındık düşülmez). `ShopMain.buySpecialItem` + `buyBullet`: `callvirt canSpent` → `pop;pop;ldc.i4.1` (yalnızca mağaza) |
| **Dokunulmayan** | Maç odunu (`spent1` / `playerMain.resources`), bot (`getBotResources` → `spent2` vanilla yolu), `isNextLevel`, global `canSpent` |
| **Script** | `apk_analysis_temp/first-wood-war/_apply_minimal_findik_phone.py` |
| **Yedek (bozuk)** | `archive/FirstWoodWar_2.4_phone_pre_minimal_findik_20260814_211943.apk` (önceki canSpent/isNextLevel denemeleri) |
| **SHA-256** | `B6C5F50C1EF47BE13B152FA45CBCFC5092C38CBDF0A09F1AAC22626E4844339F` |
| **Kurulum** | `adb install -r` → Success (`3GKUN24517G01082`); `pm clear` sonrası logcat'te **InvalidProgram yok**, process ayakta |

## 2026-08-15 — Kök mod pipeline (Cecil + okunabilir patch)

| | |
|--|--|
| **Değişiklik** | Ham bayt offset yamaları kaldırıldı; `build_mod.py` + `mod_src/patches/*.patch.json` + Mono.Cecil `ModPatcher` |
| **Yamalar** | `PlayerInfo.Awake` (set_wood max) + `PlayerResources.spent` overload 1 (PlayerInfo.resources → ret) |
| **Dokunulmayan** | initPlayer, ComputerBot*, spent1, canSpent, ShopMain, isNextLevel |
| **Script** | `apk_analysis_temp/first-wood-war/build_mod.py` |
| **Dokümantasyon** | `apk_analysis_temp/first-wood-war/MOD_SOURCE.md` |
| **Yedek** | `archive/FirstWoodWar_2.4_phone_pre_mod_20260815_030418.apk` |
| **SHA-256** | `0A07A7F67F932F704EBB19726C8B1FFE259AD4A6D54EFEF29DEF6FD51D1657FD` |
| **Kurulum** | `adb install -r` → Success (`3GKUN24517G01082`) |

```powershell
cd apk_analysis_temp\first-wood-war
python build_mod.py
```

`apply_findik_phone.py` → DEPRECATED (build_mod.py'ye yönlendirir).

## 2026-08-15 — Tutorial asker + SADECE fındık (tek script, doğru IL) — ESKİ BYTE PATCH

| | |
|--|--|
| **Şikâyet** | Tutorial askerler gelmiyor; önceki scriptler sürekli bozuluyor |
| **Kök neden (script hataları)** | `_apply_findik_safe_phone.py` / `patch_all_mod.py`: `initPlayer` içinde `dup+stsfld PlayerInfo.resources` + NOP silme → **133 bayt IL kayması**, `InvalidProgram`. `_apply_findik_spent2_only_phone.py`: yalnızca 13–18 bayt `spent2` → mağaza harcaması atlanır ama **`PlayerInfo.resources.__wood` hâlâ 0** → `UpgradesPlatformUnit.canBuy` → `canSpent` false → asker spawn yok. `_apply_findik_fix_phone.py` / `_apply_minimal_findik_phone.py`: `canSpent` fat / `isNextLevel` / ShopMain bypass → yükleme ve tutorial kırılması. |
| **Doğru yama (31 bayt)** | **1)** `PlayerInfo.Awake`: `newobj` → `dup` → `stsfld resources` → `ldc.i4 0x7FFFFFFF` → `callvirt set_wood` → `ret` (tiny 21→22 bayt; yalnızca 1 padding baytı; **sonraki method RVA kaymaz**). **2)** `spent` overload 2: 18 bayt önek — `this == PlayerInfo.resources` → `ret` (meta fındık düşülmez). |
| **Dokunulmayan** | `initPlayer`, `ComputerBot*`, `spent1` (maç odunu), `canSpent`, `canBuy`, `ShopMain`, `isNextLevel`, `TutorialItem`, firstpass |
| **Tek script** | `apk_analysis_temp/first-wood-war/apply_findik_phone.py` |
| **Eski scriptler** | `_apply_findik_*`, `patch_all_mod.py`, `repack_apk.py` → **DEPRECATED** (çalıştırınca çıkar) |
| **Taban** | APK içi `Assembly-UnityScript.dll.bak` (her seferinde sıfırdan) |
| **Doğrulama** | Kurulum öncesi disasm: Awake + spent2 prefix; `initPlayer` / bot / `spent1` vanilla byte-identical |
| **Yedek** | `archive/FirstWoodWar_2.4_phone_pre_findik_20260815_024617.apk` |
| **SHA-256** | `EDC985217287EF83AAC4874989100602D820A08F47ED7CADE7AFFAD5FE88A916` |
| **Kurulum** | `adb install -r` → Success (`3GKUN24517G01082`); `pm clear` yapıldı |

### Kurulum (tek komut)

```powershell
cd c:\Users\salat\Downloads\sohbet\apk_analysis_temp\first-wood-war
python apply_findik_phone.py
```

Script: yedek alır → `.bak` DLL yamalar → IL disasm doğrular → repack + imza → `FirstWoodWar_2.4_phone.apk` → adb install + `pm clear`.

## 2026-08-14 — Tutorial asker + SADECE fındık (spent2-only, 13 bayt) — ESKİ / YETERSİZ

| | |
|--|--|
| **Şikâyet** | Tutorial: *"Askerlerin bu kereste fabrikasına gelinceye kadar bekle"* — askerler gelmiyor |
| **Tutorial kök neden (analiz)** | Asker üretimi `UpgradesPlatformUnit.canBuy` → `createUnit` → `initUnits` zinciri. **Önceki `canSpent` fat yamaları** `InvalidProgramException` üretiyordu (`tutorial_soldier_click_filtered.txt`). Bu zinciri kırıyor → asker spawn olmuyor. **21 baytlık minimal yama** `canSpent`/`canBuy`/`TutorialItem.Update` vanilla bırakıyordu; ShopMain `buyBullet`/`buySpecialItem` bypass içeriyordu (tutorial ile ilgisi yok). Muhtemel ek faktör: cihazda eski bozuk DLL + `pm clear` yapılmamış kayıt. |
| **Tutorial hangi havuz?** | Maç harcaması: `playerMain.resources` + `spent` overload 1 (`buildUnitRPC`). **Ama** `UpgradesPlatformUnit.canBuy` → `PlayerInfo.resources.canSpent` (meta singleton). İkisi vanilla'da **farklı nesne**; `initPlayer` `PlayerInfo.resources` sync yapmıyor. `spent2` öneki yalnızca `this == PlayerInfo.resources` iken `ret` — maç havuzuna dokunmaz. |
| **Vanilla geri yükleme** | `_revert_economy_phone.py`: 21 bayt → `.bak` (0 yama). Yedek: `archive/FirstWoodWar_2.4_phone_pre_economy_fix_20260814_212341.apk`. `pm clear` + kurulum. Logcat: **InvalidProgram yok**. |
| **Yeni yama (13 bayt)** | Yalnızca `spent` overload 2 öneki (18 bayt yerinde; 13 bayt farklı): `this == PlayerInfo.resources` → harcama yok (`PlayerInfo.spentResources` → mağaza fındık). **ShopMain, spent1, canSpent, isNextLevel, bot, initPlayer, canBuy — DOKUNULMADI.** |
| **Script** | `apk_analysis_temp/first-wood-war/_apply_findik_spent2_only_phone.py` |
| **Yedek** | `archive/FirstWoodWar_2.4_phone_pre_spent2_only_20260814_212820.apk` |
| **SHA-256** | `0FA047E96A595276794336C33B175B985C25BE36180B94B180A8C5F7A26F8ECD` |
| **Kurulum** | `adb install -r` → Success (`3GKUN24517G01082`); `pm clear` yapıldı |
| **Not** | Mağazada `canSpent` hâlâ vanilla — bakiye 0 ise satın alma reddedilir; harcama yapılırsa fındık düşülmez. Tam sınırsız mağaza için `ShopMain` bypass gerekir (tutorial riski düşük ama kullanıcı istemedi). |


1. XAPK içinden `main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb` alın
2. Hedef: `/sdcard/Android/obb/com.motion.firstwoodwar.strategy.castle.tower.defense/`
3. Dosya adı tam olarak `main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb` olmalı
4. APK kurulumundan **önce** veya sonra OBB yerinde olmalı; `settings.xml` içinde `useObb=True`

## 2026-08-15 - Tutorial asker + findik (canonical patch_phone_mod.py)

| | |
|--|--|
| **Durum** | Agent 0f1f42d7 tamamlanmadi; onceki kurulum yalnizca spent2-only (13 bayt, initPlayer vanilla, Awake yok) idi |
| **Canonical script** | pk_analysis_temp/first-wood-war/patch_phone_mod.py (taban: APK icindeki .bak, MOD v3 degil) |
| **PlayerInfo.Awake** | start() sonrasi set_wood(0x7FFFFFFF); fat IL .text bosluguna tasindi (RVA 0x2081), komşu metoda yazilmadi |
| **Findik** | Yalnizca spent overload 2 on eki (PlayerInfo.resources -> ret) |
| **Vanilla** | initPlayer, spent1, canSpent, canBuy, ShopMain, isNextLevel, ComputerBot*, TutorialItem |
| **DLL diff** | 50 bayt vs embedded .bak |
| **SHA-256** | DC2E587041E07B029782DEFEBF1EE082E7A12C7CCDFF9DFBB280A2CF4636C276 |
| **Yedek** | rchive/FirstWoodWar_2.4_phone_pre_canonical_20260815_025501.apk |
| **Kurulum** | db install -r Success (3GKUN24517G01082); pm clear Success |

