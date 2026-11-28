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

## Kurulum & Derleme
### Hazır APK Kurulumu (Kayıt & OBB Koruyarak)
```bash
adb install -r FirstWoodWar_2.4_phone.apk
```
*(Oyunun 165 MB'lık `main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb` dosyası cihazda `/sdcard/Android/obb/com.motion.firstwoodwar.strategy.castle.tower.defense/` altında mevcut olmalıdır.)*

### Sıfırdan Derleme ve 4-Kapı Doğrulama
```bash
python build_mod.py --dll-only     # Yalnızca DLL yamalama + 4-kapı statik & ilspycmd doğrulama
python build_mod.py --no-install   # İmzalı APK üret (kurulum yapmadan)
python build_mod.py                # İmzalı APK üret ve bağlı cihaza adb install -r ile kur
```
*(Yerel derleme için `tools/dotnet8sdk/`, `tools/ilspycmd_9.1.0.7988/` ve Android `build-tools` gereklidir.)*
