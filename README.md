# First Wood War — EKOL 2 V2 Tam Doğrulanmış Unity 6000.0 LTS Projesi

> ### 1 Tıkla Sürüm Geçişi
> | Sürüm | Dal / Etiket | Açıklama | 1 Tıkla Erişim |
> |---|---|---|---|
> | **Güncel (Unity 6000.0 LTS URP)** | `main` (`v3.0-unity6-ekol2-v2`) | EKOL 2 V2 tam doğrulanmış Unity 6 projesi (`46` sahne, `858` çekirdek C# + `21` sunum modülü + OBB çıkarılmış varlıklar) | [Güncel Kodlar (`main`)](https://github.com/djoguzhan1/first-wood-war/tree/main) |
> | **Eski Sürüm (v2.4 Orijinal Arayüz + Hile + Bot Kısıtlaması)** | `legacy-v2.4-clean-mod` | Saf orijinal Unity 4 v2.4 arayüzü + `999.999` fındık + seviye kilitsiz yükseltme + sakin bot kısıtlaması (`build_mod.py` & `ModPatcher`) | [Eski Sürüm Kodları (`legacy-v2.4-clean-mod`)](https://github.com/djoguzhan1/first-wood-war/tree/legacy-v2.4-clean-mod) |
> | **Hazır v2.4 APK + 165 MB OBB** | `v2.4-clean-mod` Release | Tek tıkla indirilebilir v1/v2/v3 imzalı temiz APK (`12,48 MB`) ve resmî OBB (`165,03 MB`) | [v2.4 APK + OBB İndir](https://github.com/djoguzhan1/first-wood-war/releases/tag/v2.4-clean-mod) |
>
> **Yerel bilgisayarda 1 komutla geçiş:**
> ```bash
> git checkout legacy-v2.4-clean-mod   # Eski v2.4 hile + bot kısıtlamalı sürüme dön
> git checkout main                    # Güncel Unity 6 EKOL 2 V2 projesine dön
> ```

---

## Güncel Unity 6000.0 LTS Proje Özeti (`main`)
- **Detaylı Teknik Belge:** [README_EKOL2_V2_TAM_UNITY6_PROJESI.md](README_EKOL2_V2_TAM_UNITY6_PROJESI.md)
- **Hedef Motor & Render:** Unity `6000.0 LTS` + URP RenderGraph (`17.0.3`)
- **Resmî `.obb` İkili Kaynağı:** [`main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb`](https://github.com/djoguzhan1/first-wood-war/releases/download/v2.4-clean-mod/main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb) (`173.049.039` bayt, `SHA-256: 58E7BABDB441B92C24A4C2A56700E531A8286C8BF4172A906B7063FEEAD747BC`)

### Kök Yapı
1. **`Assets/Scenes/` (`46` `.unity` sahnesi):** `downloader`, `config`, `menu`, `mapPreloader`, `map1..map35` ve kapanış video sahneleri.
2. **`Assets/Scripts/` & `Assets/Plugins/`:** Dondurulmuş çekirdek C# 9.0 kaynakları + `ManagedLegacy` DLL'ler.
3. **`Assets/_Ekol2_Presentation/`:** `21` dikey sunum hücre modülü (`Pod_IIA..Pod_IIIC`), `Bootstrapper`, `RenderGraph`, PBR dokular, `.glb` modeller, `.wav` sesler ve URP Shader'lar.
4. **`Assets/_OBB_Extracted_OriginalAssets/` & `Assets/StreamingAssets/Ekol2_OBB_GroundTruth/`:** Doğrudan `.obb` arşivinden çıkarılan `.obj` 3B ağlar, `.png` atlas dokuları ve `config.unity` / `35` harita JSON verileri.
5. **`Darphane_Compiled_Proof_Binaries~/`:** Unity Editör derlemesiyle çakışmayan `~` dizinindeki Roslyn `.dll`/`.exe` ikilileri, SPIR-V `.spv` shader ikilileri ve `Kapı G0..G5` doğrulama kanıtları.
6. **`Packages/` & `ProjectSettings/`:** Unity `6000.0 LTS` paket bildirimi ve proje ayarları.
