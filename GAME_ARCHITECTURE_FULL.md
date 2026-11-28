# First Wood War v2.4 (vc53) — Tam Mimari & Modlama Referansı

Bu dosya, [FirstWoodWar_2.4_phone.apk](FirstWoodWar_2.4_phone.apk) içindeki 4 oyun DLL'inin tamamının (`decompiled_all/`, 862 C# dosyası) satır satır analizinden üretilmiştir.

## 1. Assembly & Varlık Haritası
- `Assembly-UnityScript.dll` (350 `.cs`): Oyun mantığının %95'i.
- `Assembly-CSharp-firstpass.dll` (428 `.cs`): `PlayerPrefsExt`, `MEService`, `GlobalEventsExt`, `ShopMainBridge`, `NetworkSolution*`, `DownloadObb`, `GoogleIAB`, NGUI, tk2d.
- `Assembly-CSharp.dll` (41 `.cs`): Oyun/ekonomi mantığı yok (FingerGestures, `UILocalize`, `DTConfigurations`, `Lightbeam`).
- `Assembly-UnityScript-firstpass.dll` (43 `.cs`): Oyun mantığı yok (Unity 4 Image Effects).
- `classes.dex`: Özel Java oyun kodu yok (Unity player + Prime31 + Tapjoy + Flurry + Google Ads).
- `main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb` (165 MB): 45 sahne (`level0..44`) + 4 video, Managed DLL yok.

## 2. Para Birimleri (Doğrulanmış)
- `wood` (`__wood`, `ResourcesWood`): **Yalnızca maç içi odun** (meta'da 0).
- `gold` (`_gold`, `ResourcesGold`): **Meta Fındık / Nuts** (mağaza, birim/kule kilidi, özel slot, mancınık mermi 2–3, Hero teklifleri).
- `gems` (`_gems`, `ResourcesGems`): **Toplam XP** (`PlayerLevel` formülü: `45*L + 5*(L-1)*L/2`; `spent(PlayerResources)` düşmez).
- `mana` (`_mana`, `ResourcesMana`): v2.4'te kullanılmayan ölü sistem.
- `level` (`defaultLevel`, `PlayerLevel`): Hesap seviyesi (kilit kapısı).
- `PlayerLevelPoints`: Skill puanı (`+10`/seviye, 21 skill × 30 puan = **max 630 puan**).

## 3. Çift Kayıt & Anti-Tamper
- `PlayerPrefsExt`: `"SaveLoad.currentSlot.<slot><key>"` — `SetIntSecure`/`GetIntSecure` **şifresizdir**.
- `MEService.User.Properties`: `"MEService.list.<slot>.<key>"` (float). `Service.RegisterUser()` yerel 1-frame stub'dır ancak callback'leri (`MainLoader.updateUserResources`, `UpgradesPlatformUnit.onRegisterUser`, `UpgradesSpecial.onRegisterUser`, `Skills.onRegisterUser`, `Trebuchet.onRegisterUser`) `PlayerPrefsExt` ve `PlayerInfo.resources`'ı **`MEService.list.*` değerleriyle ezer**.
- `LoadCounter == 1 || Level1Completed == 0` iken `MainLoader.continueLoadingAfterRegister()` (`MainLoader.cs:961-973`) her açılışta `PlayerInfo.resources`'ı sıfırlar.
- `isHacked`, `saveHacked`, `showJailMessage`, `CHECK_LICENSE`, `User.isBan`: **tümü 0 çağrıcılı ölü koddur**.
- Gerçek PvP yoktur (`sendRPC` boş, Photon kullanılmaz); Multiplayer menüsü `bots.php` üzerinden Skirmish bot maçı başlatır.

## 4. Bot AI & Tutorial Tuzakları
- **Bot `resources.bot` bug'ı:** `Players.initPlayers()` (`Players.cs:676-678`) `array[i].init()` çağrısını `playersList` doldurulmadan önce yaptığı için `resources.bot` **hiç `true` olmaz**.
- **Ortak ekonomi:** Bot ve insan aynı `PlayerResources.spent / canSpent / mining` metodlarını kullanır; korumasız yama botu da güçlendirir.
- **6 Soft-Lock Tuzağı:** (1) `PlayerLevelPoints > 630` veya azalmaması `MenuTutorial7`'yi kilitler; (2) `isBought()=true` + `Unit_0-1=0` `MenuTutorial1`'i kilitler; (3) `Level1Completed==0` boot sıfırlaması; (4) pasif butonlarda `TutorialItem` `FindWithTag` sonsuz döngüsü; (5) `MenuTutorialBuyUnit1` sırasında yetersiz gold/level; (6) statik `Tutorial.instance` temizlenmemesi.

## 5. Orijinal Oyundaki Doğrulanmış Buglar
1. `Skills.OnLevelWin()` (`Skills.cs:268-297`): `miningOnLevel` `Service.user.properties`'e eklenmediği için 1 frame sonra kill XP/Fındık silinir.
2. `Trebuchet.cs:72-95`: `Trebuchet.bullets.3` senkronize edilmez.
3. `UnitMain.cs:1126`: `HealingFriends` dostlar yerine kendini iyileştirir.
4. `UnitMain.cs:653` vs `UnitInstance.cs:164`: `AuraDamage` okunmaz.
5. `UnitMain.cs:1351-1391`: Okçu hasarı/menzili ve birim hızı skilleri çifte uygulanır.
6. `PlayerResources.cs:223`: Copy ctor `defaultLevel = level` (kendi alanı) yazar.
7. `PlayerPrefsExt.cs:218`: `-15` değerini sessizce `15` yapar.
8. `ComputerBotMain` (`MonoBehaviourExtHalf`): Her frame çalışır.
