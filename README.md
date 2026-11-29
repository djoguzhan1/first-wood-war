# First Wood War v2.4 (vc53) — Clean Original-UI Mod (Cheat + Bot Cap)

**First Wood War v2.4 (`com.motion.firstwoodwar.strategy.castle.tower.defense`)** için tamamen **orijinal oyun arayüzünü koruyan**, yalnızca oyuncu hilesi, seviye bazlı sakin bot kısıtlaması ve görünmez kararlılık düzeltmelerini içeren temiz çift-DLL (`Mono.Cecil`) yama ve doğrulama projesi.

## İçerik & Aktif Modüller (`mod_src/mod_profile.json`)
- **Orijinal Arayüz & Oynanış (`remasteredEnhanced: false`):** Ekstra HUD, panel veya özel arayüz katmanı içermez (`FwwEnhanced.dll` yok).
- **Sınırsız Fındık (`unlimitedNuts: true`):** Oyuncu meta fındığı `999.999` (`PlayerInfo.setupResources`, `MainLoader.updateUserResources`, `PlayerResources.spent`).
- **Seviye Kilitsiz Yükseltme & Harita (`unlockAllGatesNoLevel: true`, `unlockLevelsUpToMax: true`):** Tüm yükseltme ve özel yetenek dalları seviye engeli olmadan açılır; harita `10.` seviyeye kadar erişilebilirdir.
- **Bot Kısıtlaması (`calmLevelCappedBot: true`):** Botların birim/kule yükseltmeleri, saldırı temposu, özel büyü ve bonusları seviyeye göre sakin ve adil biçimde sınırlandırılır (`ComputerBotArmy`, `ComputerBotMain`, `ComputerBotSpecial`).
- **Kararlılık & Uyumluluk Düzeltmeleri (`bugFixes`):** Ölü çevrimiçi sunucu (`MEService`) beklemeleri, kayıt/tercih (`PlayerPrefsExt`), birim havuzu (`UnitsPull`), aura/çatışma ve Google IAB çökme korumaları.

## Kök Yapı
- `build_mod.py` — Pure vanilla `.bak` DLL'lerden yamalama, 4-kapı otomatik doğrulama (`Gate 1–4`), APK paketleme, `zipalign`, `apksigner` ve opsiyonel `adb install -r` hattı.
- `mod_src/mod_profile.json` — Aktif profil ayarları (`remasteredEnhanced: false`).
- `mod_src/vanilla/` — Saf orijinal `Assembly-UnityScript.dll` ve `Assembly-CSharp-firstpass.dll`.
- `tools/ModPatcher/` — `Mono.Cecil` C# yama motoru (`Program.cs`, `FwwPatches.cs`, `BugfixPatches.cs`, `FirstpassPatches.cs`).
- `decompiled_all/` & `decompiled_src/` — Referans geri-derlenmiş UnityScript / C# oyun kaynakları.
- `FirstWoodWar_2.4_phone.apk` — 4/4 doğrulama kapısından geçmiş, v1/v2/v3 imzalı hazır temiz APK (`SHA-256: 32F0E6B1BEA13F073446662EC74B09B3641F6A8A712F2909820F278D2A4CCC26`).
- `GAME_ARCHITECTURE_FULL.md`, `MOD_SOURCE.md`, `INSTALL_MOD.md`, `PATCH_LOG.md`, `NUTS_MOD_FINDINGS.md`, `PHONE_APK_SOURCE.md`, `TUTORIAL_ROOT_CAUSE.md` — Teknik analiz ve yama dokümantasyonu.

## Görsel Tasarım Konsepti — "Tutulma & İçten Yanma"
- **Tam Konsept Galerisi & Detaylı Sanat Rehberi:** [design_concept_eclipse/README.md](design_concept_eclipse/README.md) (`1` ana referans + `8` tam ekran/birim/buton/efekt konsept görseli)
- **Teknik Hakem Kilidi & Üst Düzey Animasyon Anayasası (`LOCK-01..04` + `KİLİT-5`):** [design_concept_eclipse/ANIMATION_AND_TECH_LOCK.md](design_concept_eclipse/ANIMATION_AND_TECH_LOCK.md) (Planlama ekipleri için shader/RAM/DLL hakem kararları, üst düzey hareket/easing/kinetik sözlüğü ve Katman A / Katman B matrisi)
- **Kodlamaya Hazır Nihai Master Plan Paketi (`LOCK-01..04` & `KİLİT-5` Doğrulanmış):**
  - [design_concept_eclipse/master_plan/MASTER_TASARIM_PLANI.md](design_concept_eclipse/master_plan/MASTER_TASARIM_PLANI.md) (Tüm ekranlar, birimler, yapılar, 35 harita, sesler ve Faz 0–7 yol haritası)
  - [design_concept_eclipse/master_plan/ANIMASYON_VE_KINETIK_PLANI.md](design_concept_eclipse/master_plan/ANIMASYON_VE_KINETIK_PLANI.md) (Kökten tüm oyun animasyon, parlama, efekt, easing ve ses-hareket senkron planı)
  - [design_concept_eclipse/master_plan/MASTER_RAPOR.html](design_concept_eclipse/master_plan/MASTER_RAPOR.html) (Görsel özet HTML raporu)
- **Not:** Orijinal oyundaki tüm birim, kule, yetenek, büyü, mermi, harita ve menü **isimleri ile harita/oynanış mantığı değiştirilmeyecektir**; yalnızca görsel tasarım, malzeme, içten yanma efektleri, butonlar, animasyonlar ve arayüz dili bu konsept tarzında uygulanacaktır.

## Kurulum & İndirme (APK + OBB)
Hazır **APK** ve **165 MB OBB** dosyaları [v2.4-clean-mod GitHub Release](https://github.com/djoguzhan1/first-wood-war/releases/tag/v2.4-clean-mod) sayfasında herkese açık olarak barındırılmaktadır:
- **APK (`12,48 MB`):** [FirstWoodWar_2.4_phone.apk](https://github.com/djoguzhan1/first-wood-war/releases/download/v2.4-clean-mod/FirstWoodWar_2.4_phone.apk) (`SHA-256: 32F0E6B1BEA13F073446662EC74B09B3641F6A8A712F2909820F278D2A4CCC26`)
- **OBB (`165,03 MB`):** [main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb](https://github.com/djoguzhan1/first-wood-war/releases/download/v2.4-clean-mod/main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb) (`SHA-256: 58E7BABDB441B92C24A4C2A56700E531A8286C8BF4172A906B7063FEEAD747BC`)

### ADB ile Kurulum (Kayıt & OBB Koruyarak)
```bash
adb install -r FirstWoodWar_2.4_phone.apk
adb shell mkdir -p /sdcard/Android/obb/com.motion.firstwoodwar.strategy.castle.tower.defense
adb push main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb /sdcard/Android/obb/com.motion.firstwoodwar.strategy.castle.tower.defense/
```

### Sıfırdan Derleme ve 4-Kapı Doğrulama
```bash
python build_mod.py --dll-only     # Yalnızca DLL yamalama + 4-kapı statik & ilspycmd doğrulama
python build_mod.py --no-install   # İmzalı APK üret (kurulum yapmadan)
python build_mod.py                # İmzalı APK üret ve bağlı cihaza adb install -r ile kur
```
*(Yerel derleme için `tools/dotnet8sdk/`, `tools/ilspycmd_9.1.0.7988/` ve Android `build-tools` gereklidir.)*
