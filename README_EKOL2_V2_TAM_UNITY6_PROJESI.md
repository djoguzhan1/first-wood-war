# First Wood War — EKOL 2 V2 Darphane Tam Doğrulanmış Unity 6000.0 LTS Projesi (`Kapı G0..G5 ONAY`)

- **Kaynak Depo:** [First Wood War (`f502698`)](https://github.com/djoguzhan1/first-wood-war)
- **Resmî `.obb` İkili Kaynağı:** [`main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb`](https://github.com/djoguzhan1/first-wood-war/releases/download/v2.4-clean-mod/main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb) (`173.049.039` bayt, MD5 `aef3ac8b0dfd915f5e2d661fb4126705`)
- **İkili Varlık Çözümleyici:** [K0lb3/UnityPy](https://github.com/K0lb3/UnityPy) + Mono.Cecil TypeTree Şema Çıkarıcısı (`445/445` `config.unity` + `16.515` harita `MonoBehaviour` kaydı)
- **Hedef Motor & Render:** [Unity 6000.0 LTS URP RenderGraph](https://docs.unity3d.com/6000.0/Documentation/Manual/urp/render-graph.html) (`17.0.3`)

## Paket İçeriği Özeti
1. **`Assets/Scenes/` (`46` Fiziksel `.unity` Sahnesi):** `downloader`, `config`, `menu`, `mapPreloader`, ters dizilimli `[13]=map6` & `[14]=map5` dahil `map1..map35` (gerçek `.obb` `VillageMain`, `BuildingMain`, `PathSwitcher`, `Layer 26 WorkerTree` ve `Layer 31 Trebuchet` koordinatlarıyla) ve kapanış video sahneleri.
2. **`Assets/Scripts/` & `Assets/Plugins/` (`858` Dondurulmuş Çekirdek C# 9.0 + `10` ManagedLegacy DLL):** Orijinal oynanış ve `saw_mill_1` saat düzeni (`5` işçi, `10.0sn` döngü, `3.0m` avlu, `0.07s` Fixed Timestep) `%100` korunmuş çekirdek.
3. **`Assets/_Ekol2_Presentation/` (`21` Dikey Hücre Modülü + `Bootstrapper` + `RenderGraph` + PBR/GLB/WAV/Shader):** Alt hücrelerin yazdığı ve tek satır kırpılmadan Microsoft Roslyn (`csc.exe 4.2.0`) ile `0 Error` derlenen `Pod_IIA..Pod_IIIC` modülleri, `6` PBR doku, `4` ikili `.glb` model, `4` `44.1 kHz` Piro-Akustik `.wav` ses ve `3` URP Shader.
4. **`Assets/_OBB_Extracted_OriginalAssets/` & `Assets/StreamingAssets/Ekol2_OBB_GroundTruth/`:** Doğrudan `.obb` arşivinden çıkarılan `28` gerçek `.obj` 3B ağ, `20` gerçek `.png` atlas dokusu ve tam `config.unity` / `35` harita JSON dökümleri.
5. **`Darphane_Compiled_Proof_Binaries~/`:** Unity Editör derlemesiyle çakışmaması için `~` dizininde sunulan gerçek Roslyn `.dll`/`.exe` ikilileri, `glslangValidator` `.spv` ikilileri ve `Kapı G0..G5` Kırmızı Veto kanıt dosyaları (`1055` deterministik `.meta` dosyası, `0` kayıp GUID).
