# First Wood War v2.4 (`vc53`) — "Güneş Tutulması & Yanmış Karbon Ağaç" Final Modu + Temiz Orijinal-UI Geri Dönüş

**First Wood War v2.4 (`com.motion.firstwoodwar.strategy.castle.tower.defense`)** için çift-DLL (`Mono.Cecil`) yama, deterministik Unity OBB/APK görsel-kinetik-işitsel dönüşüm hattı ve 5-kapı (`KİLİT-1..5`) doğrulama projesi.

Bu depo iki eksiksiz ve bağımsız sürümü aynı anda destekler:
1. **`v2.4-eclipse-final` (Güncel Final — Faz 0–6 Tam Paket):** Tüm 46 sahneyi, NGUI ekranlarını, 3B birimleri/boss'ları, kaleleri/kuleleri/VFX'leri, 35 haritalı dünya haritasını, 4 Tutulma sinematiğini, 24 stereo `.resS` müzik parçasını ve `98 + 25 = 123` `KİLİT-5` SFX klibini **"Güneş Tutulması & Yanmış Karbon Ağaç"** sanat anayasasına dönüştüren tam sürüm (sınırsız fındık, seviye kilitsiz yükseltme, sakin bot kısıtlaması ve kararlılık düzeltmeleri dahil).
2. **`v2.4-clean-mod` (Korunan Geri Dönüş / Rollback):** Yalnızca oyuncu hilesi, sakin bot kısıtlaması ve kararlılık düzeltmelerini içeren, %100 orijinal oyun görsellerine ve arayüzüne tek tıkla geri dönüş sürümü.

---

## İndirme & ADB Kurulum Rehberi

### 1) `v2.4-eclipse-final` — Güneş Tutulması Final Sürümü (Önerilen)

Hazır imzalı **APK**, **v4 `.idsig`** ve **`162,81 MiB` OBB** dosyaları [v2.4-eclipse-final GitHub Release](https://github.com/djoguzhan1/first-wood-war/releases/tag/v2.4-eclipse-final) sayfasında yayınlanmaktadır:

| Dosya | Boyut | SHA-256 / Notlar |
| :--- | :---: | :--- |
| [FirstWoodWar_2.4_eclipse_final.apk](https://github.com/djoguzhan1/first-wood-war/releases/download/v2.4-eclipse-final/FirstWoodWar_2.4_eclipse_final.apk) | `11,39 MiB` (`11.947.732 B`) | `1C6E63842C668E3330D73FD98930A1554683C02CAAC19BA2C445102BE05811BA` (`zipalign 4`, `v1+v2+v3+v4`, `0 .dll.bak`) |
| [FirstWoodWar_2.4_eclipse_final.apk.idsig](https://github.com/djoguzhan1/first-wood-war/releases/download/v2.4-eclipse-final/FirstWoodWar_2.4_eclipse_final.apk.idsig) | `97,42 KiB` (`99.763 B`) | `E18A438FB2394E908D9D32ED37334E2957903C0E42776F5AA99AD686F9CE77E9` (APK Signature Scheme v4) |
| [main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb](https://github.com/djoguzhan1/first-wood-war/releases/download/v2.4-eclipse-final/main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb) | `162,81 MiB` (`170.716.411 B`) | `F7F9FDCA6831619DB19EAB5101BB19A47E9991D4E05B2A3C982E68616193F881` (`tail_65558_md5: 2cd1eaf16143b6cf376eb94eba225a2b`, `26/26 ZIP_STORED`) |

#### ADB ile Kurulum (`v2.4-eclipse-final`)
> **Önemli:** APK'yı kurduktan sonra **OBB dosyasını kopyalamadan oyunu başlatmayın**; `settings.xml` MD5 eşleşmesi için `v2.4-eclipse-final` APK'sı yalnızca kendi `162,81 MiB` OBB'si ile birlikte kurulmalıdır.

```bash
adb install -r FirstWoodWar_2.4_eclipse_final.apk
adb shell mkdir -p /sdcard/Android/obb/com.motion.firstwoodwar.strategy.castle.tower.defense
adb push main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb /sdcard/Android/obb/com.motion.firstwoodwar.strategy.castle.tower.defense/
```

---

### 2) `v2.4-clean-mod` — Temiz Orijinal-UI Geri Dönüş (Rollback)

Orijinal oyun görsellerine ve arayüzüne dönmek isterseniz [v2.4-clean-mod GitHub Release](https://github.com/djoguzhan1/first-wood-war/releases/tag/v2.4-clean-mod) sürümü (ve depo kökündeki `FirstWoodWar_2.4_phone.apk`) eksiksiz biçimde korunmaktadır:

- **APK (`12,48 MiB`):** [FirstWoodWar_2.4_phone.apk](https://github.com/djoguzhan1/first-wood-war/releases/download/v2.4-clean-mod/FirstWoodWar_2.4_phone.apk) (`SHA-256: 32F0E6B1BEA13F073446662EC74B09B3641F6A8A712F2909820F278D2A4CCC26`)
- **OBB (`165,03 MiB`):** [main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb](https://github.com/djoguzhan1/first-wood-war/releases/download/v2.4-clean-mod/main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb) (`SHA-256: 58E7BABDB441B92C24A4C2A56700E531A8286C8BF4172A906B7063FEEAD747BC`)

#### ADB ile Geri Dönüş (`v2.4-clean-mod`)
```bash
adb install -r FirstWoodWar_2.4_phone.apk
adb shell mkdir -p /sdcard/Android/obb/com.motion.firstwoodwar.strategy.castle.tower.defense
adb push main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb /sdcard/Android/obb/com.motion.firstwoodwar.strategy.castle.tower.defense/
```

---

## Faz 0–6 Final Doğrulama Raporları ve 6 OBB-Decode Kanıt Paftası

Tüm görsel kanıt paftaları doğrudan paketlenmiş nihai OBB/APK ikililerinden yapay boyama olmaksızın (`synthetic_tinting_used = false`, `MAE == 0.0`) geri-çözümlenerek üretilmiştir:

- **Nihai Sonuç Raporu:** [design_concept_eclipse/faz_reports/faz6_final_sonuc_raporu.md](design_concept_eclipse/faz_reports/faz6_final_sonuc_raporu.md)
- **Faz 6 JSON Doğrulama Raporları:**
  - [faz6_gates_kilit1_5_report.json](design_concept_eclipse/faz_reports/faz6_gates_kilit1_5_report.json) (`KİLİT-1..5` kapıları — **PASS**)
  - [faz6_package_report.json](design_concept_eclipse/faz_reports/faz6_package_report.json) (APK + OBB paketleme, `zipalign`, `v1+v2+v3+v4` ve SHA-256)
  - [faz6_proof_report.json](design_concept_eclipse/faz_reports/faz6_proof_report.json) (Deterministik yeniden-render ve ses/video metrikleri)
  - [faz6_transform_summary.json](design_concept_eclipse/faz_reports/faz6_transform_summary.json) (Sinematik, müzik ve `123` SFX katmanlama özeti)
  - [faz6_asset_manifest.json](design_concept_eclipse/faz_reports/faz6_asset_manifest.json) (46 sahne, 66 shader, 532 doku, 311 materyal tam envanteri)
- **6 OBB/APK-Decode Önce/Sonra Kanıt Paftası:**
  1. **Faz 1 (Pilot UI & Font):** [faz1-pilot-onizleme-before-after.png](design_concept_eclipse/faz_reports/faz1-pilot-onizleme-before-after.png)
  2. **Faz 2 (4 Ana Ekran & HUD):** [faz2-4ekran-onizleme-before-after.png](design_concept_eclipse/faz_reports/faz2-4ekran-onizleme-before-after.png)
  3. **Faz 3 (Birimler & Boss'lar):** [faz3-birimler-bosslar-before-after.png](design_concept_eclipse/faz_reports/faz3-birimler-bosslar-before-after.png)
  4. **Faz 4 (Kaleler, Kuleler, Köyler & VFX):** [faz4-kaleler-kuleler-koyler-vfx-before-after.png](design_concept_eclipse/faz_reports/faz4-kaleler-kuleler-koyler-vfx-before-after.png)
  5. **Faz 5 (Dünya Haritası & 35 Harita):** [faz5-dunya-haritasi-35harita-before-after.png](design_concept_eclipse/faz_reports/faz5-dunya-haritasi-35harita-before-after.png)
  6. **Faz 6 (4 Sinematik, 24 Müzik & 123 SFX):** [faz6-sinematik-muzik-98sfx-before-after.png](design_concept_eclipse/faz_reports/faz6-sinematik-muzik-98sfx-before-after.png)

---

## Aktif Oynanış & Yama Modülleri (`mod_src/mod_profile.json`)
- **Ekstra Arayüz Katmanı Yok (`remasteredEnhanced: false`):** Harici `FwwEnhanced.dll` olmadan saf çift-DLL (`Assembly-UnityScript.dll` + `Assembly-CSharp-firstpass.dll`) yama mimarisi.
- **Sınırsız Fındık (`unlimitedNuts: true`):** Oyuncu meta fındığı `999.999` (`PlayerInfo.setupResources`, `MainLoader.updateUserResources`, `PlayerResources.spent`).
- **Seviye Kilitsiz Yükseltme & Harita (`unlockAllGatesNoLevel: true`, `unlockLevelsUpToMax: true`):** Tüm yükseltme ve özel yetenek dalları seviye engeli olmadan açılır; harita erişimi açıktır.
- **Bot Kısıtlaması (`calmLevelCappedBot: true`):** Botların birim/kule yükseltmeleri, saldırı temposu, özel büyü ve bonusları seviyeye göre sakin ve adil biçimde sınırlandırılır (`ComputerBotArmy`, `ComputerBotMain`, `ComputerBotSpecial`).
- **Kararlılık & Uyumluluk Düzeltmeleri (`bugFixes`):** Ölü çevrimiçi sunucu (`MEService`) beklemeleri, kayıt/tercih (`PlayerPrefsExt`), birim havuzu (`UnitsPull`), aura/çatışma ve Google IAB çökme korumaları.
- **Güneş Tutulması Görsel & Kinetik Motoru (`eclipseVisuals: true`):** `EclipseVisualPatches.cs` ile `31/31 VANILLA_GUARD_US` tam izolasyonlu sahne/atmosfer, birim evrimi (`T0 -> T3`), harita düğüm durumu ve ses-hareket senkron kancaları.

## Kök Yapı
- `build_mod.py` — Saf vanilla DLL'lerden yamalama, 4-kapı otomatik doğrulama (`Gate 1–4`), APK paketleme, `zipalign`, `apksigner` ve opsiyonel `adb install -r` hattı.
- `mod_src/mod_profile.json` & `mod_src/eclipse_tokens.json` — Aktif yama profili ve Güneş Tutulması renk/kinetik sabitleri.
- `mod_src/vanilla/` — Saf orijinal `Assembly-UnityScript.dll` ve `Assembly-CSharp-firstpass.dll`.
- `tools/ModPatcher/` — `Mono.Cecil` C# yama motoru (`Program.cs`, `FwwPatches.cs`, `BugfixPatches.cs`, `FirstpassPatches.cs`, `EclipseVisualPatches.cs`).
- `tools/pipeline/` — Faz 0–6 OBB bölme/birleştirme, ETC1 kodlayıcı, 3B/VFX/harita/sinematik/müzik/SFX dönüştürücüleri ve `verify_gates.py` (`KİLİT-1..5`) doğrulama hattı.
- `decompiled_all/` & `decompiled_src/` — Referans geri-derlenmiş UnityScript / C# oyun kaynakları.
- `FirstWoodWar_2.4_phone.apk` — Temiz orijinal-UI `v2.4-clean-mod` geri dönüş APK'sı (`SHA-256: 32F0E6B1BEA13F073446662EC74B09B3641F6A8A712F2909820F278D2A4CCC26`).
- `GAME_ARCHITECTURE_FULL.md`, `MOD_SOURCE.md`, `INSTALL_MOD.md`, `PATCH_LOG.md`, `NUTS_MOD_FINDINGS.md`, `PHONE_APK_SOURCE.md`, `TUTORIAL_ROOT_CAUSE.md` — Teknik analiz ve yama dokümantasyonu.

## Görsel Tasarım Konsepti — "Tutulma & İçten Yanma"
- **Tam Konsept Galerisi & Detaylı Sanat Rehberi:** [design_concept_eclipse/README.md](design_concept_eclipse/README.md) (`1` ana referans + `8` tam ekran/birim/buton/efekt konsept görseli)
- **Teknik Hakem Kilidi & Üst Düzey Animasyon Anayasası (`LOCK-01..04` + `KİLİT-5`):** [design_concept_eclipse/ANIMATION_AND_TECH_LOCK.md](design_concept_eclipse/ANIMATION_AND_TECH_LOCK.md)
- **Kodlamaya Hazır Nihai Master Plan Paketi:**
  - [design_concept_eclipse/master_plan/MASTER_TASARIM_PLANI.md](design_concept_eclipse/master_plan/MASTER_TASARIM_PLANI.md)
  - [design_concept_eclipse/master_plan/ANIMASYON_VE_KINETIK_PLANI.md](design_concept_eclipse/master_plan/ANIMASYON_VE_KINETIK_PLANI.md)
  - [design_concept_eclipse/master_plan/MASTER_RAPOR.html](design_concept_eclipse/master_plan/MASTER_RAPOR.html)
- **Not:** Orijinal oyundaki tüm birim, kule, yetenek, büyü, mermi, harita ve menü **isimleri ile harita/oynanış mantığı değiştirilmemiştir**; yalnızca görsel tasarım, malzeme, içten yanma efektleri, butonlar, animasyonlar, müzik ve ses tasarımı bu anayasa doğrultusunda uygulanmıştır.

### Sıfırdan Derleme ve 4-Kapı Doğrulama
```bash
python build_mod.py --dll-only     # Yalnızca DLL yamalama + 4-kapı statik & ilspycmd doğrulama
python build_mod.py --no-install   # İmzalı APK üret (kurulum yapmadan)
python build_mod.py                # İmzalı APK üret ve bağlı cihaza adb install -r ile kur
```
*(Yerel derleme için `tools/dotnet8sdk/`, `tools/ilspycmd_9.1.0.7988/` ve Android `build-tools` gereklidir.)*
