# First Wood War (v2.4 / vc53) — Teknik Hakem Kilidi & Üst Düzey Animasyon Anayasası

> [!IMPORTANT]
> **BELGE STATÜSÜ: BAĞLAYICI ÜST HAKEM KARARI (LOCKED SPEC v1.0)**
> - Bu belge, [design_concept_eclipse/README.md](README.md) içindeki onaylı **"Tutulma & İçten Yanma" (*Solar Eclipse & Shou Sugi Ban Inner-Fire*)** görsel kimliğini koruyarak; **planlama ve uygulama ekiplerinin** ana tasarım planındaki teknik çelişkileri sıfırlaması ve tasarımla aynı üst düzey (AAA) kalitede **Animasyon & Hareket Yönetimi** bölümünü planlaması için hazırlanmış bağlayıcı şartnamedir.
> - **Değişmez Kural:** Orijinal oyundaki tüm birlik, kule, yetenek, büyü, mermi, harita ve menü **isimleri (`Localization`), `35` harita coğrafyası (`Scene[13]=map6`, `Scene[14]=map5`), kutusuz HUD yerleşimi, ekonomi (`_gold = 999999` meta fındık, `__wood` maç içi odun, `_gems` XP) ve `calmLevelCappedBot` mantığı %100 korunur.**
> - **Terk Edilen Yapılar:** `FwwEnhanced.dll` (`remasteredEnhanced: false`), eski `mod_src/patches/*.patch.json` akışı ve `origin/unity6-ekol2-prototype` dalı kesin olarak kapsam dışıdır.

---

## BÖLÜM I — KESİN TEKNİK HAKEM KARARLARI (4 İÇ ÇELİŞKİNİN KAPATILMASI)

Ana plan taslağında birimler arasında oluşan aşağıdaki **4 teknik çelişki** bu belgeyle kesin olarak karara bağlanmıştır. Planlayıcı ekip yeni revizyonda bu dört kuralı tek otorite olarak uygulayacaktır:

### 1. `LOCK-01` — Shader, UV Atlası ve `Player 5` (Tarafsız Boss) Emisyon Kararı
Önceki taslakta `YÖN-1` (`Self-Illumin/Bumped Specular` + ayrı `_Illum` + `Player 5` gümüş korona) ile `YÖN-3` (`Mobile/VertexLit` üzerine özel `_MainTex.a` shader + `Player 5` %0 emisyon) ve `UZM-3` (`54` iskeletli birimin UV'sini `UnityPy` ile `2048×2048` tek atlasa yeniden açma) birbiriyle çelişiyordu. **Kesin karar:**

| Hedef Katman | Kanonik Shader & Materyal Kuralı | Mesh / UV Politikası |
|---|---|---|
| **Katman A (`v2.4` — Unity `4.3.3f1` OBB/APK)** | Unity `4.3.3f1` Editor olmadan sıfırdan özel GLES2 shader binary derlemek **YASAKTIR**. Yalnızca `unity_builtin_extra` içindeki kanıtlı yerleşik shader'lar kullanılır: maç içi 3B birimler/yapılar için `Self-Illumin/Diffuse` (veya mevcut slotlarda güvenli `Mobile/VertexLit` + bake emisyon), `UpgradesMain` 3B podyum (`bump: true`) için `Self-Illumin/Bumped Specular`, VFX için `Mobile/Particles/Additive` ve `Mobile/Particles/Alpha Blended`. | **Mevcut vanilla mesh UV'lerine dokunulmaz (`in-place` doku dönüşümü).** `54` iskeletli birimi `UnityPy` ile yeniden UV açıp tek zonlu atlasa taşımak Katman A'da yasaktır. `T0 → T3` yükseltmeleri mevcut birim/kademe doku slotları ve `UnitsPull` havuzuyla çakışmayan statik materyaller üzerinden verilir. |
| **Katman B (`Modern 64-bit ARM64` — Unity URP HDR)** | Özel `HLSL / Shader Graph` (`EclipseCharredWood_URP`) zorunludur: `_BaseMap`, `_BumpMap`, `_RoughnessMap`, `_EmissiveCrackMap` ve `MaterialPropertyBlock` parametreleri (`_FactionColor`, `_TierCrackMask`, `_PulsePhase`, `_ChargeFlare`, `_HitFlash`, `_QuenchProgress`, `_CaptureWave`) + HDR ACES Bloom. | İstenirse yüksek çözünürlüklü birleşik `2048×2048` zonlu atlas / yüksek yoğunluklu normal & çatlak maskesi Katman B'de serbestçe uygulanır. |

**`Player 0` vs `Player 5` Taraf Emisyonu Kesin Ayrımı (Her İki Katmanda Geçerli):**
- **`Player 0` (Sahipsiz Köy, Kilitli Düğüm, Boş Kule Yuvası, Pasif UI):** **Kesin `%0` Emisyon** — Soğuk sönmüş kül ve mat dövme demir (`#202328` / `#4A5059`).
- **`Player 5` (`neutralId = 5` — Tarafsız Yol Muhafızları & `28` Kampanya Bossu / `Branch 19` + `LohNess`):** **Aktif Soğuk Gümüş-Kül Korona Emisyonu (`#C8D0DC` çekirdek -> `#6F7682` dış sis, `1.8x–2.5x`)** zorunludur. (`YÖN-3`'teki `Player 5 = %0 emisyon` tanımı iptal edilmiştir.)

---

### 2. `LOCK-02` — Doku Sıkıştırma ve Çalışma Zamanı Bellek (RAM/OBB) Bütçesi
Önceki taslakta `YÖN-3` tüm kritik dokularda `RGBA32` (`450 MiB` tavan) isterken, `YÖN-4` `ETC_RGB4`/`RGBA4444` ve `< 380 MB` şartı koyuyordu. **Kesin hibrit bütçe:**

| Varlık Grubu | Katman A (`v2.4` 32-bit `armeabi-v7a`) | Katman B (`ARM64` URP) |
|---|---|---|
| **Kritik UI Atlasları (`28` Atlas), Serif `BMFont` (`8×7`) & PMA/Korona Glow** | **Kayıpsız `RGBA32`** (`m_IsReadable = false` zorunlu; sahne bazlı *Scene-Scoped Residency* ile sadece aktif sahne atlasları RAM'de tutulur). | **`ASTC 4x4`** (UI, Font, PMA) |
| **3B Birimler, Kaleler, Kuleler & İçten Yanma Maskeleri** | İnce çatlak ve alfa maskesi içerenler **`RGBA32`** (`m_IsReadable = false`), opak difüz tabanlar **`ETC_RGB4` veya `RGB24`** (banding testinden geçmek şartıyla). | **`ASTC 4x4`** (Hero/Unit) / **`ASTC 5x5`** (Yapılar) |
| **Harita Zemini (`T4M`), `nature/fillings` & `Lightmap`** | **`ETC_RGB4`** (opak arazi ve çevre — sıfır gereksiz `RGBA32` şişmesi). | **`ASTC 6x6`** |
| **Parçacık & VFX Dokuları** | Sıkı alfa kırpma (*tight alpha crop*); ince gradyanlı koronalarda `RGBA32`, küçük kıvılcımlarda banding yoksa `RGBA4444`. | **`ASTC 4x4`** + HDR RT (`R11G11B10`) |
| **Kesin Donanım Tavanları** | **Tepe Resident PSS `< 340 MiB`** (`380/450 MiB` altında güvenli tampon) · **Toplam OBB `<= 195 MiB`** · `>= 55 FPS` (hedef `60 FPS`). | **Tepe PSS `< 220 MiB`** · Kilitli `60 FPS`. |

---

### 3. `LOCK-03` — DLL / `ModPatcher` Görsel Yama Politikası
"Faz 0–6'da sıfır DLL değişikliği" ifadesi ile `FxGateA_Add.cs` (`Color.red` ateş kapısı bug'ı) yaması arasındaki çelişki kaldırılmıştır:
- **Yeni Kural:** Oynanış, ekonomi, harita ve bot koduna sıfır ek dokunuş korunur; ancak **yalnızca saf görsel renk/efekt düzeltmeleri** için `tools/ModPatcher/` ve `mod_src/mod_profile.json` içinde kontrollü bir **`eclipseVisualFixes: true`** profil bayrağına izin verilir.
- **İzinli Beyaz Liste (Katman A Görsel IL Yamaları):**
  1. `FxGateA_Add.cs`: Sabit `Color.red` hatasının üst `BuildingMain.playerId`'ye bağlanması (`Player 1` = `#FFFCE8 -> #FFD470`, `Player 2` = `#FF1A24`).
  2. `LinkerVillageCatchColors.cs` & `Players.cs`: Eski kırmızı/mavi sabit çalışma zamanı renk dizilerinin kanonik Tutulma paletine bağlanması.
  3. Yalnızca `VANILLA_GUARD_US` metotlarına **sıfır dokunuşla** ve **`python build_mod.py` Gate 1–4'ün tamamından `PASS`** alarak geçebilen görsel geri bildirim kancaları (örn. `GateButton` kilit rünü durumu).
- **Mutlak Kırmızı Çizgi:** `FwwEnhanced.dll` yasaktır; `mscorlib 2.0.5.0` ve `VANILLA_GUARD` Gate 1–4'ü kıran hiçbir yama kabul edilmez.

---

### 4. `LOCK-04` — `T0 → T3` Çatlak Tavanı ve Plan Hijyeni
- **`T0 → T3` Gövde Çatlak Alan Yüzdesi (`YÖN-1` tavanı kanoniktir):**
  - `T0 (Lv 0)`: **`%0`**
  - `T1 (Lv 1)`: **`%3 – %6`**
  - `T1+ (Lv 2)`: **`%8 – %12`**
  - `T2 (Lv 3)`: **`%16 – %24`**
  - `T2+ (Lv 4)`: **`%26 – %34`**
  - `T3 (Lv 5)`: **`%38 – %48` (Mutlak Tavan: `%50` asla aşılmaz!)** — `YÖN-4` tablosundaki `%40–65` aralığı iptal edilmiştir; `%50` üzeri parlama yanmış karbon ahşap silüetini eritir.
- **Şablon Temizliği:** Plan revizyonunda `{cs('...')}` / `{plate('...')}` gibi çözülmemiş şablon kalıntıları tamamen temizlenecektir.

---

## BÖLÜM II — "TUTULMA & İÇTEN YANMA" ÜST DÜZEY ANİMASYON & HAREKET ANAYASASI

> **SANAT YÖNETİMİ İLKESİ:** Bu oyundaki hiçbir nesne plastik veya çizgi-film gibi zıplamaz. Her hareketin üç fiziksel karakteri vardır:
> 1. **Yanmış Karbon Ağırlığı** (tok, ağır, sekmesiz oturuş),
> 2. **Akkor Kor Çakışı** (anlık keskin parlama + sıcak, yavaş soğuma),
> 3. **Tutulma Külü Süzülüşü** (ağırlıksız, rüzgârla sürüklenen ince partikül akışı).

---

### 1. Kinetik İmza & Standart Hareket Eğrileri (Easing Sözlüğü)

Aşağıdaki **4 standart eğri** dışında rastgele lineer veya yaylı (`Bounce`, `Elastic`, `BackOut > 1.03`) geçişler **kesinlikle yasaktır**:

| Eğri Kodu | Fiziksel Karakter | Cubic-Bezier / Matematiksel Profil | Süre Bandı | Nerede Kullanılır? |
|---|---|---|---|---|
| **`EASE-CARBON-SETTLE`** | Ağır yanmış ahşap / obsidyen kilitlenmesi | `cubic-bezier(0.22, 1.00, 0.36, 1.00)` (hızlı kalkış, sıfır sekme, tok duruş) | `160 – 280 ms` | Modal/panel açılışı, `UpgradeButton` kayması, 3D podyum duruşu, buton bırakılışı |
| **`EASE-EMBER-FLARE`** | Ani kor harlaması + yavaş ısı sönümü | Çıkış: `cubic-bezier(0.08, 0.90, 0.20, 1.00)` (`60–90 ms`) · İniş: `cubic-bezier(0.45, 0.00, 0.75, 1.00)` (`320–500 ms`) | `380 – 590 ms` | Saldırı hazırlık parlaması, vuruş `hit-flash`, `BuyEffect` yükseltme patlaması, düğüm uyanışı |
| **`EASE-CORONA-SWEEP`** | Keskin elmas-halka ışık kesiği | `cubic-bezier(0.65, 0.00, 0.15, 1.00)` (merkezde yüksek ivme, uçlarda keskin süzülüş) | `220 – 400 ms` | `BulletsShop` ufuk çizgisi açılışı, yetenek duvarı sıvı-ateş damar akışı, `Effect0` şok dalgası, `Zafer` korona halkası |
| **`EASE-ASH-DRIFT`** | Ağırlıksız tutulma külü & sis akışı | Yumuşak sinüzoidal yatay salınım + düşük dikey ivme (`linear + 0.3 Hz sine drift`) | `1.5 – 6.0 sn` | Uçuşan kıvılcımlar, `Upgrades` ışık sütunu tozları, `Yenilgi` düşen kızıl külleri, `Lightbeam` sürüklenmesi |

---

### 2. 3B Birimlerde İçten Yanma & Savaş Koreografisi (`54` Birim + Çağrılar + İşçiler + `28` Boss)

#### 2.1 Organik Faz Kaymalı İçten Yanma Nefesi (*Desynchronized Ember Breathing*)
- Askerler orduda yan yana yürürken **asla aynı fazda robot gibi yanıp sönmez**. Her birim örneği doğuşta rastgele faz kayması (`phaseOffset = hash(instanceId) * 2π`) alır.
- Emisyon dalgası göğüs ocağından eklemlere ve silah ucuna doğru yumuşakça akar:
  - **`T0 (Lv 0)`:** `0 Hz` (tamamen sabit soğuk karbon).
  - **`T1 (Lv 1)`:** `0.25 Hz`, `±%8` çok ince çekirdek kıpırtısı.
  - **`T1+ (Lv 2)`:** `0.40 Hz`, `±%14` dingin göğüs nefesi.
  - **`T2 (Lv 3)`:** `0.65 Hz`, `±%22` belirgin damar nabzı (**Alt Dal A:** keskin diyagonal yıldırım nabzı; **Alt Dal B:** ağır eşmerkezli ocak nabzı).
  - **`T2+ (Lv 4)`:** `0.85 Hz`, `±%28` güçlü ocak solunumu + omuz/silah sıcak dumanı.
  - **`T3 (Lv 5)`:** `1.15 Hz`, `±%35` tam güneş tutulması yoğunluğu + yürüyüşte süzülen ince kıvılcım izi.

#### 2.2 Saldırı, Temas ve Vuruş Koreografisi (*Wind-up → Impact → Recoil*)
| Savaş Fazı | Zamanlama | Görsel & Animasyon Tepkisi |
|---|---|---|
| **1. Hazırlık (*Wind-up*)** | Temastan `-180 .. -60 ms` önce | Silah gerilirken birim çatlakları ve silah kesici kenarı **`EASE-EMBER-FLARE`** ile `1.0x -> 1.40x` anlık harlanır; oyuncu yaklaşan ağır darbeyi silüetten okur. |
| **2. Temas Karesi (*Impact — `Frame 0`*)** | `UnitAnimation` `hit` olayı (`t = 0 ms`) | Darbe noktasında **yönlü yanmış ahşap kıymığı + taraf rengi kıvılcım patlaması** (`T0`: kuru is kıymığı; `T2/T3`: yüksek kontrastlı akkor kıvılcım + küçük kor halkası). Vurulan hedefte **`65 ms` mikro `hit-flash`** (Katman B'de ağır/kritik vuruşlarda `30–45 ms` mikro `hit-stop` ve `1.5 px` yönlü mikro kamera titreşimi). |
| **3. Geri Çekiliş (*Follow-through*)** | `+60 .. +350 ms` | Silah çatlakları `1.40x -> 1.0x` yavaşça soğurken havada ince sıcak kül şeridi bırakır. |

#### 2.3 Ölüm = Sönüş (*Ember Quench*) ve `UnitsPull` Havuz Güvenliği
- Birim öldüğünde parlak çatlaklar yapay biçimde yanmaya devam etmez veya tek karede pat diye kaybolmaz:
  - **`0.00 -> 0.20 sn`:** Son darbede kısa bir kıvılcım saçılımı (`ember scatter`).
  - **`0.20 -> 0.70 sn`:** İçten yanma sıcaklığı 3 basamakta söner: **Oyuncu** `#FFFCE8 -> #D99226 -> #202328`; **Düşman** `#FF1A24 -> #5C070D -> #202328`; **Boss** `#C8D0DC -> #4A5059 -> #181617`. İnce dikey siyah kül dumanı yükselir.
  - **Havuz Sıfırlama Kilidi (`UnitsPull`):** Birim nesne havuzuna dönerken (`UnitMain.reset`) tüm materyal/emisyon/parçacık durumları sıfırlanır; yeni doğan birime ölü sönüm veya `hit-flash` durumu **asla sızmaz**.

#### 2.4 Taraf Değiştirme (`UnitMain.capture`), Çağrılar, İşçiler ve `28` Boss
- **Ele Geçirme (`capture`):** `450 ms` içinde eski tarafın koru göğüsten dışa sönerken yeni tarafın kor dalgası ayaktan başa tırmanır + tabanda tekil tutulma halkası parlar.
- **Çağrılar (`18-0..3` / İskeletron):** Yer çatlayıp içten ışık sızdırarak `0.40 sn`'de doğar; `10 sn` süre bitiminde (`Out/In`) korları sönerek kül ve yanmış kemik/dal parçalarına dağılır.
- **Oduncu İşçiler (`20-0` / `VillageWorker`) & `WorkerTree`:** Her balta vuruşunda kuru kömür talaşı + mikro kor sıçraması; kesilen ağaç ağır devrilirken gümüş-kül yaprak/iğne bulutu ve tok zemin tozu kalkar.
- **`28` Kampanya Bossu (`Branch 19` + `LohNess`):**
  - Ağır, heybetli `0.35 Hz` soğuk gümüş-kül korona nefesi.
  - **`NeutralBotTrigger` / `NeutralBotAnimationKill` Pusu & Ezme Telgrafı:** Ölümcül animasyondan **`0.40 sn` önce** `checkPoint` / `radius` çevresinde keskin gümüş-kül rün çemberi tutuşur (`VETO-11` tam uyumlu — adil görsel uyarı).
  - Boss yıkıldığında çok kademeli obsidyen kabuk çatlaması + `0.5 sn` soğuk gümüş korona dağılımı.

---

### 3. UI, Buton, HUD ve Ekran Geçiş Kinetiği

> **`VETO-01` Kinetik Uzantısı:** Hiçbir animasyon, parlama veya efekt dalgası butonların ya da kartların orta metin alanının (`safe_text_rect`) üzerine parlak sis/glow bindirmez; tüm ışık hareketleri dış `16–24 px` çerçeve, kenar yarıkları ve korona halkasında akar.

#### 3.1 Atomik Buton & Madalyon Hareket Sözleşmesi (`5+1` Durum)
| Durum | Kinetik Davranış | Süre & Eğri |
|---|---|---|
| **Normal (Idle)** | Çerçeve kenarında çok yavaş, dingin kenar ışığı gezintisi (ekranı yormayan `%8` kontrast değişimi). | `4.0 sn` döngü |
| **Aktif / Seçili** | Dış kenar yarıklarında nefes alan beyaz-altın kor + köşe elmas-halka noktasında ince nefes alan parıltı. | `1.8 sn` yumuşak sinüs |
| **Basılı (*Press Down*)** | Madalyon/buton `scale: 1.00 -> 0.94` içe çöker; dış korona halkası içe sıkışıp çekirdek ısınır (`1.0x -> 1.35x`). | `70 ms` (`EASE-CARBON-SETTLE`) |
| **Bırakılış (*Release / Click*)** | Tok biçimde `0.94 -> 1.00` yerine kilitlenir + dış kenardan `18 px` dışarı açılıp sönen **ince elmas-halka şok dalgası**. | `140 ms` (`EASE-CARBON-SETTLE` + `EASE-CORONA-SWEEP`) |
| **Kilitli (*Locked*)** | Sıfır parlama, sıfır nabız. Tıklanırsa sadece `±3 px` sönümlü ağır demir reddediş titremesi (`180 ms`). | `180 ms` damped |
| **Tehlike / İptal (*Danger*)** | Yalnızca dış çerçeve yarıklarında `0.8 Hz` derin kızıl magma nabzı; basışta koyu köz parlaması. | `1.25 sn` döngü |

#### 3.2 Ekran Bazlı Üst Düzey Geçiş ve Mikro-Animasyonlar
1. **Maç İçi Kutusuz HUD (`112` Düğüm):**
   - **Üst Orta Cephe Çubuğu (`LinkerCastleIcon`):** Beyaz-altın (Oyuncu) ile Kızıl Magma (Düşman) birleşim sınırında sürekli yaşayan **ince enerji çarpışma kıvılcımı**; kule/birlik kaybında sınır çizgisi `120 ms` harlanır.
   - **Sağ Üst Odun (`__wood`) & Fındık (`_gold`) Kapsülü:** Kaynak artınca kapsül zıplamaz; yalnızca sayı kenarında `220 ms` ince beyaz-altın kor parıltısı geçer.
   - **Sol Alt Tutulma Yayı (`x2`, 3 Mermi Küresi, Mancınık):** `x2` hızı açıldığında halka çevresinde dönen çift elmas-halka yayı uyanır; mermi kürelerinin içinde yavaşça dönen kül/kor çekirdeği bulunur; dolum/soğuma süresi karanlık kül perdesinin saat yönünde açılıp alttaki kor halkasını ortaya çıkarmasıyla okunur.
   - **Sağ Alt Birim Madalyonları & Kayan `UpgradeButton`:** Alt yükseltme yuvaları `35 ms` kademeli gecikmeyle (`stagger`), `180 ms` `EASE-CARBON-SETTLE` eğrisiyle kayarak açılır.
2. **Duraklatma & `BulletsShop` (`InGameSubmenu`):**
   - Duraklatmaya basıldığında üstteki savaş alanı `240 ms` içinde soğuk gümüş-küle çekilir; ekran ortasındaki **elmas-halka ufuk çizgisi merkezden iki yana `220 ms` ışık kesiği (`EASE-CORONA-SWEEP`) gibi çizilir**; alt obsidyen şerit aşağıdan tok biçimde yükselir; sol üstteki 4 kontrol madalyonu `40 ms` aralıkla açılır.
3. **3B Yükseltmeler Podyumu (`UpgradesMain` & `UpgradesPlatformUnit`):**
   - Tepeden inen tutulma ışık sütununda sürekli yavaş süzülen kül tozları (`EASE-ASH-DRIFT`).
   - Sağ/sol kaydırmada (`swipe`) kütük podyumları ağır ahşap ataletiyle (`280 ms`, `EASE-CARBON-SETTLE`) merkeze oturur; merkeze gelen birimin göğüs çatlakları **`260 ms` uyanış parlaması** yapar.
   - **`YÜKSELT` Anı (`BuyEffect`):** Kütük tabanından yukarı dikey beyaz-altın kor sütunu patlar, yeni kademe çatlakları açılır, istatistik çubukları sağa doğru sıvı kor gibi dolar (`320 ms`).
   - **`canDowngrade` (Kademe Düşürme):** Sert hata flaşı yerine `300 ms` kontrollü soğuma (kor -> soğuk kül) efekti oynar.
4. **Yetenek Ağacı Duvarı (`Skills` `21×10` & `SkillWindow`):**
   - Bir yetenek açıldığında veya seviyesi arttığında (`3/10 -> 7/10 -> 10/10`), madalyonun tutulma halkası saat yönünde korla dolar ve yanmış sedir kalaslar arasındaki **yatay/çapraz çatlak damarından bağlı yeteneklere doğru `350 ms` sıvı ateş dalgası (`EASE-CORONA-SWEEP`) yürür**.
   - `10/10` tamamlanan yetenekler kalıcı ince elmas-halka parıltısına kavuşur.
5. **Kampanya Dünya Haritası (`menu.unity`):**
   - Gölet yüzeyinde yavaş nefes alan tutulma koronası yansıması; fethedilen oyuncu düğümlerinden seyrek yükselen altın kıvılcımlar; aktif düşman cephe düğümlerinde ağır kızıl magma nabzı; seçilen düğümün altında `240 ms` yayılan tutulma nişan halkası.
6. **Açılış (`splash.png`), Orman Bilgesi (`HeroWindow`), `Zafer` & `Yenilgi`:**
   - **`HeroWindow`:** Bilge portresi canlı nefes mikro-hareketi, gözlerinde hafif beyaz-altın parıltı ve boynuzdaki kızıl mantarlardan dökülen seyrek spor kıvılcımları taşır; obsidyen konuşma balonu `200 ms` temiz kenar açılışıyla gelir.
   - **`Zafer`:** Ekran merkezinde elmas-halka tutulması `380 ms`'de açılır, yanmış ahşap şerit tok biçimde oturur, alttan yukarı sıcak beyaz-altın kıvılcımlar süzülür.
   - **`Yenilgi`:** Kızıl kor tutulması ağır bir darbeyle açılır, çatlak obsidyen kalkan `260 ms`'de oturur, yukarıdan aşağı ağır kızıl-siyah küller yağar.

---

### 4. Savaş Alanı, Yapılar, Büyüler (`Effect0..2`), Mermiler & Çevre Koreografisi

| Sistem | Üst Düzey Animasyon Koreografisi |
|---|---|
| **Köy Ele Geçirme (`188 VillageMain` / `LinkerVillageCatch`)** | `5 sn` ele geçirme boyunca kütükteki kesit **yaş halkaları dıştan içe sırayla tutuşur**; `%100`'e ulaşıldığında `450 ms` dikey tutulma ışık sütunu vurur, `6` kanallı taraf kıvılcımı açılır ve minimap düğümünde tekil nabız halkası yayılır. |
| **Ana Kaleler (`Castle1` / `Castle2` & `BuildingMainCrashAnimations`)** | Can kademelerine (`%100 / %75 / %50 / %25`) göre gövde yarıkları derinleşir, iç kor nabzı `0.5 Hz -> 1.6 Hz` hızlanır ve koyu kül dumanı yoğunlaşır. Yıkılışta `300 ms` içe çekilme (*implosion*) -> tekil korona şok dalgası -> sönmüş kömür kraterine çöküş. |
| **Kuleler & Kapılar (`21` Kule, `TurretGate`, `TurretFireGate`)** | Otomatik yakınlık kapıları açılırken ince kor izi bırakır; manuel kilitli kapıda (`GateButton`) birleşim çizgisine **parlayan çapraz kor-zincir rünü** `180 ms`'de mühürlenir. Yıkılan kulenin `10 sn` bekleme süresi (`onDestroyYield`) bazalt çemberde içe büzülen dönen siyah kül girdabıyla okunur. |
| **Mancınık & `23` Mermi (`Trebuchet`, `Bullet`)** | Mancınık kolu gerilirken haznedeki kor `1.5x` parlar; atışta yay enerjisiyle kor kıvılcımı fırlatır. `Meteor` mermisi gökyüzünde ateşli kül arkı çizer, çarpma noktasında `4 sn`'de soğuyan yanık zemin izi bırakır. `Standart` mermi tok bazalt/kül tozu kaldırır. |
| **3 Kale Özel Büyüsü (`Effect0..2`)** | **`Effect0` (Tutulma Darbesi):** `350 ms` kısa sahne tutulma kararması -> merkezden `200m` dışa açılan elmas-halka şok dalgası (`FastBloom` anlık sıçraması) -> `2.5 sn` yavaş düşen gümüş/altın küller. **`Effect1`:** Yükselen konsantrik beyaz-altın korona halkaları. **`Effect2` (L16+ Bot/Lanet):** Sahaya inen dönen dişli kızıl magma taç mührü. |
| **`35` Harita Atmosferi & `Map 35` Finali** | Çapraz `Lightbeam` tutulma hüzmeleri yavaş sürüklenir (`0.08 Hz`), su yüzeyleri hafif korona kırılması taşır, rüzgârda seyrek mikro kıvılcımlar süzülür. `Map 35` finalinde `metaballStone` parçalanışı ve `Metaball` `30 sn` kapalı/açık geçişleri `LastMapVideo` (`11 sn`) ve `maps/35` (`36 sn`) ses zaman çizelgesiyle kare hassasiyetinde senkronlanır. |

---

### 5. Ses–Hareket Mikro-Senkron Sözleşmesi (`SFXMain` & `NGUITools.PlaySound`)
- **Temas Senkronu:** Darbe/buton/patlama görseli `Frame 0` (`0 ms`), ses geçişi (*transient*) en geç `+16 ms` (`<= 1 kare @ 60 FPS`) içinde tetiklenir.
- **`NGUITools.PlaySound` Kuralı:** Orijinal koddaki `pan -> pitch` davranışı korunarak tıklama ve kor çakışlarında `±%4` doğal perde (*pitch*) varyasyonu uygulanır (mekanik tekrar hissi yok edilir).
- **`T0 → T3` Harmonik Ses-Hareket Katmanı:** `T0` kuru yanmış ahşap tok vuruşu -> `T1` ince kor çıtırtısı -> `T2` derin ocak uğultusu -> `T3` tutulma alt-bas rezonansı (*sub-boom*).

---

## BÖLÜM III — KATMAN A vs KATMAN B UYGULANABİLİRLİK MATRİSİ

Planlayıcı ve kodlayıcı ekiplerin duvara çarpmaması için her üst düzey animasyonun iki hedefte **tam olarak nasıl uygulanacağı** aşağıda ayrılmıştır:

| Animasyon Özelliği | Katman A (`v2.4` — Unity `4.3.3f1` OBB/APK) | Katman B (`Modern ARM64` — Unity URP HDR) |
|---|---|---|
| **Asker İskelet Klipleri (`.anim`)** | Orijinal `.anim` iskelet klipleri **bozulmadan korunur**; görsel yükseltme kademe dokuları, silah/darbe partikülleri ve vuruş efektleriyle verilir. | Orijinal klipler glTF/Unity'ye birebir alınır + katmanlı `Additive` ikincil sarsıntı, nefes ve `30–45 ms hit-stop` eklenir. |
| **İçten Yanma Nefesi & Çatlak Dalgası** | `Self-Illumin` dokular + omuz/silah `Mobile/Particles` kor partikülleri + `T0..T3` kademe materyal ayrımı (`UnitsPull` güvenli). | Özel `EclipseCharredWood_URP` shader: `MaterialPropertyBlock` ile faz kaymalı organik dalga, `Wind-up 1.4x` harlama ve `65 ms hit-flash`. |
| **Ölüm = Sönüş (*Ember Quench*)** | Ölüm anında taraf kıvılcımı + koyu kül dumanı prefabı ve kademeli sönük enkaz dokusu. | `0.65 sn` gerçek zamanlı shader `Ember Quench` (akkor -> köz -> soğuk kül `#202328`) + GPU kül dağılımı. |
| **UI Buton & Ekran Kinetiği** | NGUI `TweenScale`, `TweenAlpha`, `TweenPosition` eğrilerinin `EASE-CARBON-SETTLE` profiline ayarlanması + `SpriteAnimation` elmas-halka patlaması + `UISprite` 9-slice temiz çerçeveler. | UI Shader'ları: canlı elmas-halka şok dalgası, `BulletsShop` merkezden dışa ışık kesiği, `Skills` duvarında yürüyen sıvı-ateş damar shader'ı. |
| **Köy, Kale, Mancınık & `Effect0..2`** | `LinkerVillageCatch` 6 kanallı renk/hız eğrileri, `BuildingMainCrashAnimations`, `BuyEffect`, yenilenen 23 mermi & 91 VFX partikül prefabları (`FastBloom` uyumlu). | Tam HDR Bloom + dinamik nokta ışık darbeleri + `Effect0` ekran geneli tutulma kararması + yönlü mikro kamera sarsıntısı + volumetrik `Lightbeam`. |
| **`NeutralBotAnimationKill` Pusu Uyarısı** | Görünmez yarıçap üzerine sahne/prefab bazlı gümüş-kül rün çemberi & partikül uyarısı. | Shader tabanlı dolan gümüş-kül rün telgrafı (`0.40 sn` önceden). |

---

## BÖLÜM IV — PLANLAYICI EKİBE ZORUNLU REVİZYON TALİMATI

Bu belge GitHub deposunda yayınlanmıştır. Ana tasarım ve uygulama planını güncelleyecek olan **planlama ekibi**, kodlama aşamasına geçmeden önce planı şu 5 maddeye göre revize edip kilitleyecektir:

1. **4 Çelişkiyi Temizle (`LOCK-01..04`):** `YÖN-1`, `YÖN-3`, `YÖN-4`, `UZM-3` ve `UZM-4` bölümlerindeki shader, `Player 5` gümüş korona emisyonu, hibrit `RGBA32`/`ETC_RGB4` (`< 340 MiB`) bellek bütçesi, whitelisted `eclipseVisualFixes` IL politikası ve `T3 <= %50` çatlak tavanını tek bir tutarlı metne eşitle; `{cs(...)}` / `{plate(...)}` gibi şablon kalıntılarını temizle.
2. **Yeni Bölüm Ekle — `BÖLÜM XIII / MASA-9: Üst Düzey Animasyon, Kinetik & Hareket Yönetimi`:** Bölüm II'deki 4 easing eğrisini, `T0->T3` savaş/sönüş koreografisini, UI/modal/podyum/yetenek duvarı kinetiğini, yapı/köy/kale/`Effect0..2` animasyonlarını ve ses-hareket senkronunu tek tek varlık/prefab listesine bağlayarak planla.
3. **Beşinci Kabul Kapısını Ekle — `KİLİT-5: Kinetik & Animasyon Kilidi`:**
   - Sıfır çizgi-film yaylanması (`Bounce`/`Elastic` yok),
   - `VETO-01` ihlali yok (animasyon sırasında metin merkezine parlama taşmıyor),
   - `UnitsPull` havuzunda ölüm/sönüş/hit-flash sızıntısı sıfır,
   - `Frame 0` görsel <-> `<= 16 ms` ses senkronu,
   - Yoğun `T3` + `Effect0` savaşında kilitli FPS ve bellek tavanı korunuyor.
4. **Katman A & Katman B Ayrımını Net Tut:** Her iş paketinde "Katman A (`v2.4` OBB/APK) karşılığı" ve "Katman B (`ARM64` URP HDR) karşılığı" sütunlarını ayrı tut; Unity `4.3.3f1`'de derlenemeyecek veya `VANILLA_GUARD`'ı kıracak hiçbir adımı Faz 0–6 içine koyma.
5. **Kaynak Hiyerarşisi:** Çatışma durumunda öncelik sırası: `1) design_concept_eclipse/README.md + images/00..08` → `2) design_concept_eclipse/ANIMATION_AND_TECH_LOCK.md` → `3) GAME_ARCHITECTURE_FULL.md + tools/ModPatcher/ + mod_src/mod_profile.json`.
