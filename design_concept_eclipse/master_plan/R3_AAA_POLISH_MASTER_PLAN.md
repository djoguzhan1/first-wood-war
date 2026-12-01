# First Wood War v2.4 (`vc53`) — R3 Üst Düzey (AAA) Yükseltme & Cila Master Planı

**Tema:** *Tutulma & İçten Yanma (Total Solar Eclipse & Shou Sugi Ban)*  
**Taban Yapı (Repo `main`):** Çalışan, canlı MatePad doğrulamalı **R2 (`bac9efd` — patch `13/13`, canlı doğrulamalı `173164e` eşdeğeri)** `main` dalı üzerinde doğrudan uygulanır (`FirstWoodWar_2.4_eclipse_final_R2_ALL_IN_ONE.apk` tabanı).  
**Hedef:** Sıfır yapay/AI süslemesi, sıfır uydurma motor özelliği ve sıfır regresyon ile mevcut Unity `4.3.3f1` yapısının **her santimini** (animasyon, efekt, görsel, yerleşim, ses-kinetik ve marka özelleştirmesi) en üst zanaat seviyesine yükseltmek.

> [!IMPORTANT]
> Bu doküman uzaktan çalışacak AI kodlama ekibi için **%100 kendi kendine yeten (self-contained)** kanonik uygulama şartnamesidir. Plandaki her satır numarası, `PathID`, prefab dosya hash'i, koordinat, piksel ölçümü, shader adı ve C# kancası doğrudan `main` üzerindeki R2 (`bac9efd` == `173164e`) dosyalarından, `decompiled_all/` kaynaklarından ve R2 APK/OBB ikili doğrulamasından doğrulanmıştır. **Dokunulmaması gereken temiz katmanlara** (ör. tüm `35/35` 3D savaş arazileri `_Splat0..4`, `31/31 VANILLA_GUARD_US`, `Window.lockProcedure` `#0D0E11 a=200 @ 0.24s`) gereksiz müdahale yapılmaz.

---

## Kilitli Yönetişim Kararları (R3 Kesinleştirilmiş Onaylar)

1. **Orijinal 8-Dil Yerelleştirme Metinleri Aynen Korunur (`0` Kelime Değişikliği):** Oyunun tüm 8 dildeki orijinal sekme/menü/öğe adları — **orijinal Vanilla `tr:upgrades` (`"Yetenekler"`) ve `tr:skills` (`"Yükseltmeler"`) dahil** — **OLDUĞU GİBİ KORUNUR**. Yerelleştirme katmanında **yalnızca** birebir aynı bayt uzunluğundaki satır içi hex renk etiketleri (`[8abc3e]` → `[ffd470]`, `[99db34]` → `[ffe8a3]`, `[07335e]` → `[ffb84d]`, `559` yerelleştirme etiketi + `11` `level6` yedek etiketi) ve `charSize >= 23` olan `40` BMFont'taki glyph `38` (`&` → Meşe Palamudu ikonu) yamalanır; **`0` yerelleştirilmiş kelime değiştirilmez**.
2. **Uygulama Modeli (Remote Cloud Team Execution):** Bu doküman doğrudan `djoguzhan1/first-wood-war` `main` dalındaki R2 (`bac9efd`) üzerine kilitlenmiştir. Uzak ekip `main` dalını klonlayıp ek yama aramadan doğrudan **WP-1 → WP-5** sırasıyla uygulayıp `KİLİT-2` + `R3-GATE-1..6` doğrulamasından geçirir.
3. **Geri Dönüş & Yayın Koruması:** Mevcut `v2.4-clean-mod` etiketi/sürümü ve kök `FirstWoodWar_2.4_phone.apk` kesinlikle dokunulmaz kalır.

---

## Bölüm 0 — Mimari Anayasa, Unity 4.3.3f1 Tavanı ve Bütçe Kilidi

### 0.1 Değişmez Kırmızı Çizgiler (Sıfır Regresyon)
1. **Taban Senkronu (Tamamlandı):** `main` dalı zaten R2 (`bac9efd`, patch `13/13` / `173164e`) ile senkronludur. Bu plandaki tüm pipeline satır numaraları doğrudan disk üzerindeki R2 dosyalarına karşı doğrulanmıştır (tam eşleme tablosu: **Ek G**).
2. **Motor & İkili Bütünlük:** Unity `4.3.3f1`, `armeabi-v7a`, derli **`66` shader** (tüm NGUI `Unlit - Premultiplied/Transparent Colored (AlphaClip/HardClip/SoftClip)` + `Illumin-Diffuse` + `Mobile-Particle-Add/Alpha` + `Particle Premultiply Blend` mevcut; yeni GLES2 shader binary eklenmez).
3. **`MonoBehaviour` & Oynanış Kilidi:** `24,982/24,982` `m_Script` değişmezliği (`AssetRipper + _normalize_assetripper_nodes_for_unity4`), `31/31 VANILLA_GUARD_US` `0 B` kayma, `35` harita coğrafyası (`0.000f` Transform/Mesh/NavMesh kayması, `Scene[13]=level12=map6.unity`, `Scene[14]=level13=map5.unity`), `6` öğretici (Tutorial) akışı ve `999999` meta fındık (`PlayerResources.set_gold`) korunur.
4. **Doku Sıkıştırma & Shader Sözleşmesi:** `etcpak`'a **DAİMA `RGBA`** bayt sırası verilir (asla `BGRA` değil). `sa4:16` / `sa4:17` üzerinde asla `Material.SetColor` çağrılmaz (`KİLİT-3`).
5. **Canlı Cihaz Güvenliği:** Tablet testlerinde asla `pm clear` / `adb uninstall` yapılmaz; yalnızca `adb install -r` ile kayıtlar korunur. `v2.4-clean-mod` geri dönüş sürümü korunur.

### 0.2 Sert Bellek & Paket Bütçesi Matematiği
R2 canlı MatePad (`3GKUN24517G01082`) ölçümünde **gerçek boşluk çok dardır (`4.5 MiB` PSS)**; bu nedenle R3 bellek disiplini milimetriktir:

| Bütçe Kalemi | R2 Ölçülen | Tavan | R3 Net Değişim | R3 Hedef / Kalan Marj |
|---|---:|---:|---:|---|
| **OBB Boyutu** | `163.92 MiB` | `195.00 MiB` | `+0.30 MiB` | **`~164.2 MiB`** (`30.8 MiB` boşluk) |
| **Canlı PSS (Savaş / Map 1)** | `335.5 MiB` | `340.0 MiB` | **`+0.28 MiB`** | **`<= 336.0 MiB`** (`> 4.0 MiB` boşluk) |
| **Yeni VRAM Dökümü** | — | `<= +0.50 MiB` | `CatapultP2` (`256² RGBA32`, `m_IsReadable=False`) `+0.25 MiB` + `sa4:14 fire4` (`32²→64²`) `+0.015 MiB` + 24-ses LRU havuz `+0.01 MiB` | **Tüm diğer 2D/3D doku ve atlaslar %100 aynı boyutta yerinde değişir (`+0.00 MiB`)** |
| **Okunabilir Doku (`m_IsReadable`)** | `1` (`sa17:9 Brush0`) | `<= 1` | `0` | **`<= 1`** (artış yasak) |

---

## Bölüm 1 — 5 Katmanlı Görsel & Malzeme Anayasası (Sıfır "AI Sarı Boyası")

R2'de göze batan "basit/ucuz" hissin ana kaynağı tekdüze sarı-bej `icon_solar` boyaması, `1px` neon tel-kafes çizgiler ve içi doldurulmuş siyah halkalardır. R3'te oyunun **her pikseli** şu 5 katmanlı gerçek malzeme hiyerarşisine oturur:

| Katman | Malzeme Ruhu | Kesin Renk Bandı | Kullanım Alanı |
|---|---|---|---|
| **1. Zemin / Gövde** | *Shou Sugi Ban* kömürleşmiş sedir & bazalt obsidyen | `#0B0D11 → #1C1F27` (ahşap lif kontrastı canlı, asla düz siyah `#000` değil) | Pencereler, üst bar, kart gövdeleri, okunur zeminler, kale/mancınık ana ahşabı (`#262422 → #4A443D`) |
| **2. Atmosfer & Biyom** | Ay ışığı alan gece çamı, arduvaz su, kül keten | `#131F1C → #263832` (çam), `#121B24 → #20303E` (su), `#2E3440` (taş) | Dünya haritası `map1..map6`, yel değirmeni yelkenleri, gece sisi |
| **3. Dövme Metal Çerçeve** | Eskitilmiş bronz & şampanya altını | `#7A5E34 → #C6A46A` (`1–2px` net kenar ışığı) | Pencere çerçeveleri, ayırıcı çizgiler (`separator`), düğme bordürleri, kalkan çerçeveleri |
| **4. Oyuncu 1 (Güneş Tacı)** | İçten yanan akkor altın (yalnızca ince damar/odak) | `#FFD470 → #FFFCE8` (yüzeyin `%5–15`'i, asla geniş düz sarı blok değil) | P1 birimler/kuleler/mancınık çatlakları, aktif sekme alt çizgisi, P1 kalkan/bayrak |
| **5. Oyuncu 2 (Kor Kızılı)** | **Sıcak çekirdekli** akkor kızıl (`Illumin-Diffuse` düzeltmesi) | Dış hale `#9E141C → #FF2E2E`, **en sıcak `%15` çekirdek `#FF6B3D → #FFD8B0`** | P2 birimler/kuleler/kale ocağı/mancınık (`CatapultP2`)/kalkan/halka — P1 ile eşit algısal parlaklık! |

> [!CAUTION]
> **R3 Kesin Yasakları:** Büyük yüzeylere `icon_solar` uygulamak · İçi boş halkaları (`skills:btn`, `shield_border`) dolu disk yapmak · İllüstrasyonları düz `plank` kaplamayla ezmek (`salesBack`, `freeNutsBack`, `shop1`) · Düz PIL çizgisi çizmek (`splash.png`) · `Premultiply Blend` shader'ına düz RGBA (`R>A`) doku vermek (`sa7:40`) · `Additive` shader'a kara duman vermek (`sa7:5`) · Orijinal 8-dil metin kelimelerini değiştirmek.

---

## Bölüm 2 — Ekran Ekran, Santim Santim Master Yükseltme Planı

### 2.1 Açılış (`splash.png`) & Yükleme Ekranı (`level3`)

| Hedef Varlık / PathID | Mevcut R2 Kusuru | Kesin R3 Yükseltmesi (Santim Santim) | Ölçülebilir Kabul |
|---|---|---|---|
| `APK:assets/bin/Data/splash.png` (`1280×720`) | `faz2_hud_windows_builder.py:L747-752` (`titan_and_army_hot`) zırh üzerinde sarı renk taşması üretiyor; `faz2_hud_windows_builder.py:L783-785` (`dv.line`) 3 yapay düz PIL çizgisi basıyor; `FIRST WOOD WAR` başlığı üst kenara yapışık. | `L783-785`'teki düz PIL `dv.line(...)` çağrılarını kaldır; `L747-752` zırh sarı boyamasını kaldırıp yalnızca ince yüksek-geçişli (high-pass) çatlak parıltısı uygula; başlığa üstte `>= 18px` nefes boşluğu ve metalik altın dikey degrade (`#FFFCE8 → #C6A46A`) ver. | `0` düz yapay çizgi; başlık üst boşluğu `>= 18px`; `0%` neon mavi/yeşil. |
| `level3` `StaticLoader/.../Back` (`GO:2`, `loader:b`, `sc=[688,688]`) | `2800×1840` (16:10) ekranda `%58.9`, `1920×1080` (16:9) ekranda `%50.4` genişlik kaplayıp yanlarda sert siyah bant (`whiteDot`) bırakıyor; `loader:b` üzerinde sert dikey altın şeritler var. | `loader:b` (`sharedassets4.assets:128`) ahşap dokusundaki sert sarı dikey çizgileri kömürleşmiş sedir + ince bronz damara çek; dış `48px` kenarı yumuşak `#000000` radyal vinyet ile eriterek `whiteDot` yan bantlarla dikişsiz birleştir (kırpılma/taşma olmadan). | Kenar geçiş gradyanı `<= 4/255` basamak; yan dikiş görünmez. |
| `level3` `PS:111 (FireRed)` & `PS:113 (FireBlue)` (`PS:112, 114` bar) | `sa4:14 fire4` (`32×32 ATC_RGB4`, fmt=`35`) `bMaxA=255, bMaxRGB=31` yüzünden additive shader'da kare blok haleler üretiyor. | `sa4:14 fire4` dokusunu `64×64 RGBA32` (`+0.015 MiB`, `m_MipMap=False`, `m_IsReadable=False`) yumuşak radyal kor kıvılcımına yükselt; dış `3px` çerçeveyi kesin `RGB=0, A=0` sıfırla. | `bMaxRGB == 0`, `bMaxA == 0`. |
| `level3` `TweenPosition:131, 132` (`Once`) | Ham doğrusal giriş (`[[0,0,0,1],[1,1,1,0]]`). | `EASE-CARBON-SETTLE` 4-anahtarlı ağır sedir yerleşimine yükselt. *(Not: `TweenRotation:124, 148, 155` `Loop` rotasyonları zaten matematiksel sabit hız `h(t)≡t` — korunur!)* | `Once` = 4-kf settle; `Loop` = 2-kf sabit hız. |

---

### 2.2 Ana Ekran & Sefer Dünya Haritası (`level6` / `menu.unity`) — EN YOĞUN CİLA ODAĞI

#### A. 6 Biyom Dünya Haritası (`map1..map6`, `sa7:33, 30, 38, 32, 39, 46`)
- **`map1` (`sa7:33`) & `map2` (`sa7:30`) — Düz Gri Kömürden Canlı Gece Ormanına:** `faz5_worldmap_classic_specialist.py:L528-545` içindeki aşırı soluk `v_base [0.095..0.235]` ve gri-mavi orman tonlamasını yükselt: çam tepeleri derin gece yeşili-arduvaz (`#131F1C → #263832`), bazalt yollar ay ışığında net okunan taş dokusu (`+18%` yerel kontrast), köy/kale pencerelerinde sıcak `#FFD470` lamba ışığı, mezarlık çevresinde hafif `#4A1416` kızıl sis.
- **`map1` Merkez Göleti (`faz5_worldmap_classic_specialist.py:L692-790`):** Sert siyah daire + kaba beyaz oval mühür yerine ay ışığı yansıtan gece arduvaz suyu (`#121B24 → #20303E`), kıyı kenarlarında yumuşak sis geçişi ve yatay dalga kırılımlı gümüş-altın tutulma hilali yansıması; doğrulama eşiğini **`L789`** (`pond_obsidian_p10_v <= 0.09` → **`<= 0.16`**) olarak güncelle.
- **`map3..map6` (`sa7:38, 32, 39, 46`) Biyom Uyumu:** `map5` alt okyanusundaki ani çelik-mavi kırılmasını derin tutulma lacivertine yumuşat; `map6` içindeki ham `#FF0000` lav çatlaklarını organik kor-amber (`#8C1418 → #FF5C28 → #FFD08A`) tonuna çek ve zifiri siyah üstündeki parlak beyaz mantarları ay ışığı fildişine dengele. Mevcut `24px` kosinüs sınır dikişleri (`MAE 1.01..2.64`) **kesin korunur**.

#### B. Dünya Haritası Hareketli Simgeleri (`sa7:45 MenuMapIcons`, atlas `sharedassets7.assets:84`)
- **Yel Değirmeni (`GO:7 Mill`, `millwings`, `TweenRotation:2192`):** `faz5_worldmap_classic_specialist.py:L880-898` kaynaklı siyah üstü neon-turuncu tel kafes görüntüsünü kaldır → kömürleşmiş sedir ahşap çıtalar (`#24201E → #3E3630`) + ay ışığı alan kül-keten yelken bezi; dönüş süresini oyuncak fırıldak hızından (`5.00s` = 12 RPM) ağır gotik değirmen ritmine (**`14.00s`**, sabit doğrusal `Loop`) çek.
- **Bölüm Bayrakları (`flag1player1`, `flag1player2`, `flag2player1`, `flag3player1`) & Kütük Ocakları (`fire1player1`, `fire1player2`):** `1px` neon-kırmızı tel kafes bayrağı zengin dokuma kömür-kızıl sancağa (`#1A0E10 → #4D1216`) + dövme demir direk + kabartma kor baltalara (`#FF3B24 → #FF7A48`) çevir. İki küçük kırmızı/sarı noktadan ibaret ocakları organik kütük içi kor parıltısı + 2 dövme demir fener ışığına yükselt; `MenuPoints.showPointNew` `TweenScale` açılışını `EaseInOut` yap.

#### C. `level6` Tüm `55` Parçacık Sisteminin Kusursuzlaştırılması
| PS Grubu & Kesin PathID | Mevcut R2 Hatası | Kesin R3 Çözümü |
|---|---|---|
| **Kale Kıvılcımları (`2089, 2094, 2099`)** | `sa7:3` (`Particle Premultiply Blend`) üzerinde `sa7:40` düz RGBA (`rgb>a = %97.6`, `bMaxRGB=236`) → **sol alt kalede dev sarı KARE bloklar!** | `sa7:40` dokusunu gerçek PMA (`RGB *= A`) olarak yeniden üret, dış `4px` çerçeveyi `0` yap, ince dairesel kor kıvılcımlarına dönüştür. |
| **Kapı/Pack3/UFO Kara Duman (`8` PS: `2091, 2108, 2075, 2102, 2107, 2114, 2110, 2124`)** | `sa7:5 FireDarkSmoke` (doku `sa7:50`, `RGB 15..32`, `bMaxA=5, bMaxRGB=32`) **Additive (`sa4:17`)** shader kullanıyor → neredeyse görünmez/çamurlu + hafif kenar sızıntısı! | `sa7:5` materyalinin shader'ını **`Mobile-Particle-Alpha` (`sa7:54`)** yap; `sa7:50` dış `2px` çerçevesini `RGB=0, A=0` tüy kenar ile sıfırla (`bMaxRGB<=4, bMaxA<=4`); temiz duman silueti elde et. |
| **Alt Kenar Dev Ateş Topları (`2084, 2113`)** | `ShapeModule.type=6` + `placementMode=0` (köşe noktaları) + `max=200, rate=200, sz=0.7` → alt kenarda iki dev sarı top + yüksek overdraw! | `placementMode=2` (üçgen yüzey dağılımı), `max=32`, `rate=24`, soft gece sisi paleti (`#262C36 → #4C5666`, `a <= 42`). |
| **Fırtına Şimşekleri (`2104, 2105, 2112, 2127`)** | `sa7:37 lightning1` sol/sağ kenarda sert kesiliyor (`bMaxA=40, bMaxRGB=255`). | Dış `4px` yatay kenar tüyü (`bMaxRGB=0, bMaxA=0`) + ince kılcal kor-gümüş şimşek. |
| **Alev Dilleri (`7` PS: `2097, 2126, 2080, 2088, 2093, 2123, 2079`)** | `sa7:47 flameD` içinde belirgin sert dairesel halka izi + `PS:2097` kaba kuyruk (`sz=0.10, a=255`). | `sa7:47` pürüzsüz radyal düşüş (`r=0.92`'de `0`); `PS:2097` `startSize: 0.10 → 0.045`, `a: 255 → 145`. |
| **Kara Sis (`2122, 2116, 2109`)** | `sa7:43 DarknessSmoke` kenar sızıntısı (`bMaxA=12`) + `PS:2122` ortada kara simit (`rate=50`). | `sa7:43` dış `2px` sıfır + `a_max <= 115`; `PS:2122` `rate: 50 → 16`, `a: 49 → 28`. |
| **Biyom Sisi, XP & `+` Yıldızı (`2085, 2121, 2117, 2076, 2119`)** | `PS:2085` saf `#FF0000`; `PS:2121` XP ucunda şişkin leke (`sz=1.5`); `PS:2117` kaba yıldız (`sz=0.05`). | `PS:2085` → `#CC1A22` Tutulma Magması; `PS:2121` `sz: 1.5 → 0.18`; `PS:2117` `sz: 0.05 → 0.028` + temiz `sa7:44 Star02` kenarı. |

#### D. `PanelTop`, Sağ 5 Madalyon & Sol Çevrimiçi Çekmecesi
- **`inmenu:menu_bg` (`sharedassets4.assets:129` / `sa4:11`, `5000×84`):** R2'deki yarı şeffaf (`a=0.65`) ve üstten patlayan sarı bandı (`rgb=[95.7,80.5,47.2]`) kaldır → **`a=0.98` derin obsidyen (`#0B0D11 → #16181F`)** + alt kenarda ince `2px` `#C6A46A` şampanya-altın çizgi (böylece `Content4` Yetenekler listesi üst barın arkasından asla taşmaz!).
- **`inmenu:separator` (`sa4:11`, `4×66`):** R2'de kara inversiyon (`corr=-1.00`, `rgb=[15,13,9]`) olup görünmezleşmişti → sıcak dövme bronz (`#7A6440 → #B8985E`, `a=0.72`) ince ayırıcı olarak geri getir.
- **`interface:action` (`sharedassets4.assets:130` / `sa4:12`, aktif sekme vurgusu):** Patlak sarı blok yerine koyu obsidyen cam (`#1C1E26, a=0.55`) + altta `5px` akkor tutulma çizgisi (`#FFD470 → #FFFCE8`).
- **Sağ 5 Madalyon (`btn_mail..btn_gamecenter`), `shop_button`, `FreeNutsTJ` & Sol `Multiplayer`:** Aşırı sarı `icon_solar` yerine kömürleşmiş sedir kesiti + ince altın çatlak çerçeve + oyma fildişi/altın ikon; `FreeNutsTJ` (`UISprite:3328`) üzerindeki çift karartmayı dengeli soğuk bronza çek; `level6` `Multiplayer/.../Item0/ActivePlayers (UILabel:3411)` **`#CDFF00` → `#FFD470`**.

---

### 2.3 Seviye Seçici (`LevelsChooser`), Profil (`Content2`), Mağaza (`Content5`), `OneDayHeroes` & Tüm `38` UI Prefab + `PanelButton` Dock

| Ekran / Prefab | Kesin R2 Kusuru | Santim Santim R3 Çözümü |
|---|---|---|
| **`LevelsChooser` (`f8587fd15ae284baa91a306902eafc00`)** | 1. `ComputerUnits/Slider (GO:25)` `pos.x=320.0`'de park ettiği için `16:10`/`16:9` geniş ekranlarda ekranı `x ≈ %66`'dan dikey sarı lazer çizgisiyle ikiye bölüyor!<br>2. `inmenu:levels_window` (`510×648`) sert dikey sarı çizgili; portre camında beyaz örümcek ağı parlaması var; `levels_arrows`/`closeCorner`/`levels_complexity` aşırı sarı. | 1. `ComputerUnits/Slider` (`GO:25`) kapalı park konumunu **`pos.x = 760.0`** (tam ekran dışı) yap.<br>2. `inmenu:levels_window`, `levels_arrows`, `closeCorner`, `close` ve `levels_complexity` sprite'larını kömürleşmiş sedir + ince bronz çerçeveye çevir; portre camındaki yapay parlamayı temizle. |
| **`Content2` (`Profil` & `AchievementsAll`)** | `Profile` (`ScaleDeviceRestrictions:2965` telefonlarda `1.2x, deltaY=-60`) dikey sığması sıkışık; istatistik etiketlerinde `[07335e]` koyu lacivert yerelleştirme renkleri okunmuyor. *(Not: `AchievementsAll/DragPanel` `UIDraggablePanel:2205` çalışma zamanında `ScreenExt.width × 537.6` dinamik açılıyor — yatay kırpma YOK!)* | `559` yerelleştirme etiketi yamasıyla tüm istatistik vurguları okunur `#FFB84D`/`#FFD470` olur; canlı cihaz doğrulamasında `Profile` `1.2x` dikey boşluğu (alt/üst `>= 12px`) doğrulanır; `HeroMap` (`bcbd309b5528949e2ba7e118c4cd2ada`) `inmenu:cloud` (`UISlicedSprite:34`) dumanlı obsidyene çevrilir. |
| **`Content5` (`Shop`) & `OneDayHeroes`** | `faz2_hud_windows_builder.py:L1039-1046` ve `L1074-1080` tüm el çizimi illüstrasyonları silip düz tahta (`shape="plank"`) bastı: `salesBack` (`corr=-0.04`), `freeNutsBack` (`corr=+0.33`), `shop:shop1` (`corr=+0.40`)! `shop:left/right` sert beyaz-altın patlamalı. | Düz `plank` ezmesini kaldır; orijinal Vanilla illüstrasyon çizgisini koruyan **Tutulma Tonlama & Kabuk Dokusu** (`corr >= 0.75`) uygula; `shop:left/right` parlamasını yumuşak bronz kenara indir. (Ölü IAP butonları `b1..b5` kasıtlı soğuk kül kalır.) |
| **Tüm `38` UI Prefab (`35` pencere + `3` `upgrades*`) & `PanelButton` Dock: `14+2 = 16` Neon `mColor` + `13` UI PS Sızıntısı** | 1. `faz2_hud_windows_builder.py:L1535-1575` yalnızca `UISprite`/`UISlicedSprite` tarayıp **`UILabel` ve `UIFilledSprite`'ı atladı!** (`L1524-1533` `UILabel` dalı yalnızca `skills/.../progress/header` `mDepth` değiştiriyor.)<br>2. **`faz2_hud_windows_builder.py:L1392-1395`** (`scene_and_ui_files`) yalnızca `prefabs/ui/` önekini eklediği için **`interface/prefabs/panelbutton` (`cb17c446307764313af2f76cb2241d38`) döngüye HİÇ GİRMİYOR!** Kaçan `14+2` bileşen ve `13` gökkuşağı/neon UI PS'in tamamı **Ek A**'da listelenmiştir (`Win:207`, `Settings:218,254,291`, `UpgradesUnit:189,191`, `MultiplayerScores:184`, `MultiplayerMatching:224,227`, `Waiting:36,38`, `WaitingCancel:44,48`, `level6:3411`, `PanelButton:81,98`; PS: `Win 152,153,158,159,160`, `Settings 183..187`, `HeroSales 58,59,60`). | **`faz2_hud_windows_builder.py:L1392-1395`** `scene_and_ui_files` kümesine `cb17c446307764313af2f76cb2241d38` (veya `interface/prefabs/` önekini) ekle; `L1535-1575` renk süpürgesini `UILabel` ve `UIFilledSprite` bileşenlerini kapsayacak şekilde genişlet (tüm neon yeşiller → `#FFD470` / `#C6A46A`); tüm `13` UI pencere parçacık sistemini Tutulma altın-kor paletine (`#FFFCE8 → #FFD470 → #FF6B2B`) geçir. |

---

### 2.4 3D Yükseltmeler Podyumu (`Content3`)

| Bileşen / PathID | Mevcut R2 Kusuru | Kesin R3 Yükseltmesi |
|---|---|---|
| **Üst Kategori Şeridi (`Table1-Units` / `Table2-Towers`)** | Üst kenar `+289` ile `PanelTop` arası tablette yalnızca `21.1px`, telefonda `11.0px`; arkada 3D podyumla görsel çakışma oluşuyor. | `Table1/Table2` arkasına tam genişlikli koyu obsidyen alt bant (`#0C0E13, a=0.92`, alt kenar `1px #C6A46A`) koyarak 3D podyumdan jilet gibi ayır; kategoriler açıldığında üst barla çakışmayı sıfırla. |
| **3D Sahne Işık & Kamera (`level6`: `3DCamera:1944`, `Light:2069`, `RenderSettings:2068`)** | Tek düz ışık (`intensity=0.60`), karanlık düz arka plan ve `fov=60°` perspektif distorsiyonu 3D modelleri sönük ve küçük gösteriyor. | `3DCamera:1944` `bg = #10151D`, `fov: 60° → 50°` (daha heybetli kahraman kadrajı); `Light:2069` `intensity: 0.60 → 1.15` (`#FFF2D6`); `RenderSettings:2068` ambient `(0.36, 0.39, 0.45)` ile zırh/ahşap kabartmalarını ortaya çıkar. |
| **İstatistik Çubuğu & Kilidi Açma (`UpgradesUnit` `1e9c08589eb754098ae9a7effb19e13f`, `UpgradesItem.cs:L465`)** | 1. Artış çubuğu `interface:xp_border_blue`, **`faz1_ui_font_builder.py:L1842-1845`** `"blue"` kuralına (`L1860`'tan önce!) yakalanıp **Kızıl Tehlike (`icon_magma`/`plank_danger`)** boyanmış!<br>2. `UpgradesItem.cs:L465` (`new Color32(188, 255, 0, 255)`) neon yeşil `#BCFF00` metin basıyor.<br>3. `UpgradesUnit` `Unlock/Disabled/Value (PID:189 #7C8D36)` & `Unlock/Button/Value (PID:191 #E0ECAF)` yeşil sızıntı.<br>4. `Content3/Top/Center/ArrowFirst` `TweenColor:2242, 3075` `a=0.47` aşırı parlak. | 1. **`faz1_ui_font_builder.py:L1842` öncesinde** `xp_border_blue` için istisna ekle → parlak **Solar Altın `#FFD470`** artış çubuğu!<br>2. `EclipseVisualPatches.cs` ile `UpgradesItem..ctor` (`UpgradesItem.cs:L465`) `activeColor` `(188, 255, 0, 255) → (255, 212, 112, 255)` (`#FFD470`).<br>3. `UpgradesUnit` `PID:189 → #8C929E` (soğuk kül), `PID:191 → #F2E5C4` (fildişi-altın).<br>4. `ArrowFirst` `TweenColor:2242, 3075` hedef alfası `0.47 → 0.16`. |

---

### 2.5 Yetenekler Duvarı (`Content4`, `21×10` Kart Sistemi) — 2 ADET P0 DÜZELTME

1. **P0-1 (`skills:btn` İçi Boş Halka Kurtarması — `faz2_hud_windows_builder.py:L1089-1090`):**
   - **Sorun:** `BackIcon` (`skills:btn`, `sharedassets7.assets:96`, `144×144`, `mDepth=10`) `Icon` (`mDepth=1`) üzerine biniyor; R2 onu içi dolu kara disk (`ctr_a=255`, `IoU=0.101`) yaptığı için **21 yetenek ikonunun tamamı görünmez!**
   - **Çözüm:** `skills:btn` merkezini (`r < 0.78 R`) kesin **`alpha = 0`** (içi boş dövme bronz-altın halka, `ctr_a == 0`) olarak yeniden üret; alttaki 21 ikon çiftinin (`*_0` / `*_1`) de `r <= 0.80 R` dairesel maskesini ve kontrastını netleştir.
2. **P0-3 (7 Dilde Aktif Buton Yazısı Kurtarması — `faz1_ui_font_builder.py:L1850-1851`):**
   - **Sorun:** `buttonactiveone` ve `buttonactivemany` `classify_sprite_role` içinde (`L1850-1851`) yanlışlıkla `medallion_active` sınıfına sokulup yerelleştirilmiş yazıları silinmiş (`corr = -0.05`); üstelik Rusçada `ru:buttonActive` (2–4 adet) yazılı kalırken `One`/`Many` boş kalmış!
   - **Çözüm:** `buttonactiveone` ve `buttonactivemany`'yi `L1850-1851` `medallion_active` listesinden çıkar; her 3 aktif formu (`buttonActiveOne`, `buttonActive`, `buttonActiveMany`) orijinal yerelleştirilmiş metni koruyan tutarlı kömürleşmiş obsidyen + altın kenar stiline al (`corr >= 0.70`).
3. **Tonlama & Kinetik:** Aşırı karanlık `skills:bg` (`rgb=[8.5,8.2,8.7]`) ve `_0` kilitli ikonları okunur koyu barut grisine (`#1A1D24` / `%38` görünürlük) yükselt; `level6` `Content4` `TweenPosition:3281` açılış gecikmesini `0.50s → 0.15s` ve `Content4/Bottom/Bottom` `TweenPosition:3111` değerini `dur=0.28s, del=0.18s` çek. *(Not: `UIPanel:3529` çalışma zamanında `ScreenExt.width` ile genişlediği için 16:9/16:10 cihazlarda yatay kırpma YOKTUR; telefonlarda `-17.5px` sol kayma ortalanır.)*

---

### 2.6 Savaş Dünyası, 3D Birimler, Kaleler, Mancınıklar, Köyler, `127` Savaş PS'i & `53` Işık (`level8..level42`)

#### A. P0 Savaş Kalkanları Kurtarması (`units` `sa8:18` & `villages` `sa8:19` Atlasları)
- **P0-1 (`shield_border` Siyah Örtme Hatası — `faz1_ui_font_builder.py:L1826-1827`, `faz2_hud_windows_builder.py:L1007-1008`, `faz4_castles_towers_villages_specialist.py:L1761-1767`):** `TurretIcon` ve `VillageIcon` içinde `ProgressBack` (`shield_border`, `mDepth=0`, `#000000` siyah) `Player1/Player2/PlayerNeutral` (`depth=-1/-2/-3`) **üzerine** çiziliyor. R2 `shield_border`'ı içi dolu disk (`ctr_a=251.5`) yaptığı için **savaştaki her kule ve köy kalkanı %100 siyahla kapanıyor!** Her iki atlasta (ve `faz1`/`faz2`/`faz4` tüm kollarda) `shield_border` Vanilla içi boş çerçeve maskesine (`ctr_a == 0`, ince dış halka) döndürülecek.
- **P0-2 (`villages` Taraf Rengi Tersliği — `faz4_castles_towers_villages_specialist.py:L1745-1760`):** Doğrulanan gerçek: **`Player1 = shield_red` (Solar Altın)**, **`Player2 = shield_blue` (Kor Kızılı)**. `faz4:L1745-1760` tam tersini boyamıştı (`shield_blue=solar, shield_red=magma`)! `faz4` derhal `faz1`/`faz2` ile eşitlenecek (`shield_red` → Solar Altın, `shield_blue` → Kor Kızılı).

#### B. 3D Birimler, Mancınık (`CatapultP2`) & Kaleler — Taraf Eşitliği ve Zanaat Dokusu
*(Tam Material:PID ve Texture:PID tablosu: **Ek E**)*

| 3D Varlık / PathID | Mevcut R2 Kusuru | Kesin R3 Yükseltmesi |
|---|---|---|
| **Mancınık (`sa9:Mat:15`, `sa9:Tex:17`) + YENİ `Materials/CatapultP2`** | 1. Ana ahşap zifiri siyah (`mean=[29.7,28.6,29.7]`) + `%12.2` aşırı sarı çizgi → mancınık "uçan sarı tel spagetti" gibi görünüyor.<br>2. Düşman `Castle2/Trebuchet` ve mermileri Oyuncu 1 altın materyalini paylaşıyor! | 1. `sa9:17`: koyu oyma meşe (`#262422 → #4A443D`) + dövme bronz aksam + yalnızca ince sling/kol kor damarı (`a>128 <= %5`).<br>2. **Yeni `Materials/CatapultP2`** (`sharedassets9.assets`, `256² RGBA32`, `m_IsReadable=False`, **`+0.25 MiB`**, `mainData` `ResourceManager` kayıtlı): `Trebuchet.init()` (`Trebuchet.cs:L158`) içinde `playerId == 2` için tüm `MeshRenderer.sharedMaterial = CatapultP2`; `Trebuchet.reload()` (`Trebuchet.cs:L185`) içinde `fx_fireball_center` için **`playerId == 2 → CatapultP2` VE `playerId != 2 → Catapult` (çift yönlü geri yükleme zorunlu, çünkü `UnitsPull` mermileri geri dönüştürür!)**. `0` runtime materyal klonu! |
| **Oyuncu 2 Algısal Parlaklık Eşitsizliği (`Player2_R0..R2` `sa9:503/507/511`, `TurretP2_L0..L4` `sa9:552/556/560/564/568`, `CastleHearthP2` `sa9:572`, `StumpRingsP2` `sa9:594`, `EclipseCrownTexP2` `sa9:598`, `EclipseAuraAtlasP2` `sa9:600`)** | Saf kırmızı `(255,0,0)` düşük algısal parlaklık (`0.2126`) nedeniyle P2 birimleri (`lum 52.6→53.9`) ve P2 kale/köy halkaları (`lum 20.8–26.2`) P1'den `2.4–3.1×` daha sönük kalıyor. | Dış halede derin Tutulma Kızılı (`#9E141C → #FF2E2E`) korunurken en sıcak `%15` çatlak/ocak çekirdeği akkor turuncu-fildişine (`#FF6B3D → #FFD8B0`) yükseltilir: **`Player2_R2 lum >= 64`**, **`CastleHearthP2 lum >= 48`**, **`StumpRingsP2 lum >= 42`**. |
| **`CastleHearthP1/P2` (`sa9:570/572`), `Pack1MainAtlas` (`sa9:18`), `BossAtlas_*` (`sa9:517..527`)** | `CastleHearth` kaba eşmerkezli fırça çizgileri ve şeritlenme gösteriyor; `Pack1MainAtlas` düz (`lum 48.5`); Boss göz/silah parıltısı zayıf (`%1.87–3.68`). | `CastleHearthP1/P2`: blue-noise dithered ısı dağılımı + organik meşe kabuğu çatlağı; `Pack1MainAtlas`: taş/tahta mikro-kontrast (`std +%25`, `lum <= 56`); `BossAtlas_*`: göz/silah/mühür damarları `%6–9` soğuk gümüş-kor (`#DCE6F5`/`#FF9B42`). |
| **35 Savaş Arazisi (`sa9..sa43`) & `mapsimages/1..35`** | Tüm `35/35` 3D arazi (`5TexturesUnlit`) adli testte **%100 temiz** (`_Splat0=0.192..0.193`, `_Splat1..4=0.125..0.153`) — dokunmaya gerek yok! Yalnızca UI küçük resimleri `mapsimages/28` (`d98c3dd8943c843dd8563b351418e9c3:1`), `29` (`8cc3177e5d3d74426a6b190c8ec0e3fe:1`), `34` (`b305e27185edc4643b21ab04ce1e1a73:1`) mavi sızıntılı (`sat=0.34–0.37`). | 3D arazilere **DOKUNULMAZ**; yalnızca UI önizleme `mapsimages/28,29,34` Tutulma gece paletine dengelenir. |

#### C. `35` Savaş Sahnesi (`level8..level42`): `127` Legacy Parçacık Sistemi & `53` Legacy Işık
*(Tam PathID dökümü: **Ek D**)*
- **`127` Savaş Parçacık Sistemi (Toplam `535` PS içinde):**
  - `CastleIn` (`69/69`, `35` harita, mat `sa9:3 LightningBigSpark`): `#A2FF00/#CDFF00` neon yeşil + sert disk (`sa9:20`) → yumuşak radyal kor dokusu + `Castle1` `#FFD470`, `Castle2` `#FF3B2F`.
  - `Teleport` (`26/27`, `level14,22,23,24`, mat `sa15:2`, `sa7:10`, `sa7:6`): mavi/mor/yeşil + `sa7:40` PMA kare hatası → gerçek PMA + gümüş-altın `#FFFCE8 → #C8D4E3`.
  - `Lights` (`8/14`, `level8:3386, 9:2946, 10:3314, 12:6123, 13:6104, 16:3686, 17:7099, 19:4460`): neon ateşböcekleri → sıcak fener amberi `#FFD470` / ay gümüşü `#DCE6F5`.
  - `Space` (`6/25`, `level25:3882, 28:5427, 28:5438, 34:4846, 35:4494, 36:4569`): neon + **`sa30:11 lightning2` kenar kesilmesi (`edgeRGBmax=249, edgeAmax=255`)** → `4px` tüy kenar + altın/kor.
  - `SmokeB` (`6/6`, `level37:4256, 38:3869/3873/3874/3876, 42:2947` + prefab `0caa280135215f944a8a13399c1e2bbe:3`): elektrik mavisi → volkanik is/kor `#FF5A2E → #5C2820`.
  - `Buddles` (`5/5`, `level35:4485/4489/4490/4498, 36:4570`): neon yeşil/mavi → soluk sis `#B8C8DC` / amber `#D9B472`.
  - `Emitter` (`4/4`, `level29:4659/4665/4667/4670`): `#0074FF` → erimiş pirinç `#FFC25C`.
  - `SparkleBlue/Purple/Red` (`3/3`, `level10:3307, 19:4447, 20:7503`): `#00C8FF` + **`sa21:13` kenar kesilmesi (`edgeRGBmax=250`)** → `sa21:13` kenar tüyü + `#FFD470`/`#FFE8B0`/`#FF3B2F`.
  - *(Ön-Adım Taraması: R3 başlangıcında `prefabs/animation/*` ve `prefabs/bullets/*` içindeki dinamik parçacık prefabları da aynı sıfır-neon süpürgesinden geçirilir.)*
- **`53` Savaş Sahnesi Işığı:**
  - **`7` Legacy Yönlü `Sun` Işığı (`type=1`):** `level16:3653` (`map9`, `#B7F3FF`), `level24:3631` (`map17`, `#574AE1`), `level25:3842` (`map18`, `#423758`), `level34:4814` (`map27`, `#45EFFF`), `level35:4458` (`map28`, `#44967E`), `level36:4538` (`map29`, `#8C83EA`), `level41:3094` (`map34`, `#83ACFF`) → biyom uyumlu sıcak ay ışığı / gümüş-amber / kül-kızıl; ortalama `Sun` yoğunluğu `0.39 → 0.52..0.62` yükseltilerek (koyu `#363B46..#444852` ambient korunarak) 3D birim siluetlerine keskin kenar modellemesi kazandırılır.
  - **`46` Gizli Neon Spotlight (`type=2`):** `level23` (`map16`, `23` adet `#CA8DFB` neon mor, `PID: 3251..3254, 3256..3274`) + `level24` (`map17`, `23` adet `#4B43E6` elektrik mavisi, `PID: 3609..3630, 3632`) → sıcak tutulma meşale amberi `#FFB866` (`int=0.9..1.1`) / soğuk ay gümüşü `#C8D4E8`.

---

### 2.7 Maç İçi Kutusuz HUD (`level7`), Orman Bilgesi (`Tutorial`) & Duraklatma (`BulletsShop`)

| Yüzey / Dosya | Kesin R2 Kusuru | Santim Santim R3 Çözümü |
|---|---|---|
| **`units` (`8` sprite) & `villages` (`13` sprite) Yanlış Yönlendirme (`faz2_hud_windows_builder.py:L1001-1025`)** | Portre olmayan UI parçaları (`units`: `b-resources`, `b-unit`, `UnitBack`, `UnitCost`, `UnitLevel`, `buildLock`, `wooden`, `empty`; `villages`: `b-resources`, `woodBig`, `villageDamage`, `villageMoney`, `villageBonus25`, `villageSlow`, `villageLifes`, `villageSpeed`, `villageDistribution` + `shield_red/blue/gray/border`) `render_portrait_medallion_pma`'ya gönderilip parlak bej/sarı patlamış! *(Tam tablo: **Ek B**)* | `b-resources`, `b-unit`, `UnitBack`, `UnitCost`, `UnitLevel` → 9-slice koruyan `render_eclipse_widget_pma` (koyu obsidyen + ince bronz kenar); `empty` → tam şeffaf `(0,0,0,0)`; `wooden`, `woodBig`, `buildLock`, `village*` ikonları → `transform_icon_sprite_eclipse_pma`; kalkanlar → `shield_red`=Solar, `shield_blue`=Magma, `shield_gray`=Locked, `shield_border`=İçi Boş Halka (`ctr_a==0`). |
| **`TopRight` `ResourcesNuts` (`level7` `GO:120`) vs `Resources` (`GO:137`) — `18px` Çakışma!** | Duraklatmada `ResourcesNuts` (`[-518,-362]`) `Resources` (`[-380,-244]`) ile `18px` çakışıyor! Çünkü **`PlayerMain.cs:L912, L917`** `-440f` değerini koda gömmüş (`level7` tek başına değiştirilse bile oyun üstüne yazıyor!). Ayrıca **`faz2_hud_windows_builder.py:L1453-1456`** her derlemede `ResourcesNuts/Label` (`GO:49`, `UILabel:511`) konumunu **`x = +14.0`** olarak ezip sağa taşırıyor (ve `L1443-1465` kapsülleri `156px`/`136px` genişletiyor). | `EclipseVisualPatches.cs` ile **`PlayerMain.OnPlayGame` (`L910-912`) & `OnPauseGame` (`L915-917`) içinde `-440f → -478f`** yamala (`20px` temiz boşluk: `[-556,-400]` vs `[-380,-244]`); **`faz2_hud_windows_builder.py:L1453-1456`** içinde `level7` `ResourcesNuts/Label` (`GO:49`) konumunu `+14.0 → -22.0` yap (ve `level7` `GO:120` `x=-478`, `TweenPosition:620` `from.x=-478` hizala). |
| **Üst Savaş Çubuğu & Alt HUD (`level7`, `ingame` `sa7:87`, `PanelButton` `cb17c446307764313af2f76cb2241d38`)** | `ingame:b-resources` neredeyse görünmez siyah leke (`meanRGB=11`); `ingame:topPanel-road` düz sarı; `Castle1/2 Label` (`UILabel:661 / 585`) `scl=30` sıkışık; `ingame:target` parlak; `UpgradeButton/Label` (`UILabel:639`) `#00308C` mavi gölgeli; `PanelButton` `UILabel:81, 98` `#CDFF00`. | `ingame:b-resources` → okunur obsidyen-bronz kapsül (`meanRGB ~55`); `topPanel-road` → P1 Altın / P2 Kızıl gerçek çarpışma çubuğu; `Castle1/2 Label` (`661/585`) `scl: 30 → 24`; `ingame:target` koyu obsidyen nişangâh; `UILabel:639` gölge `#000000(a=0.75)`; `PanelButton:81,98` → `#FFD470`. |
| **`BulletsShop` / Duraklatma (`level7` `GO:11`, `Cam:371 depth=97` + standalone prefab `8a0c4f237ad974f659c380367bdbeac7`)** | 1. `Header/Label` (`level7:644`, prefab `8a0c...:157`) ("Duraklat") `#000000(a=0.37)` hayalet siyah!<br>2. `3-Description` (`level7:519, 622, 679` & prefab `8a0c...:133, 141, 154`) `maxW=300, maxL=2` (`0px` sütun arası boşluk, metin kesiliyor).<br>3. `trebuchetBullet1Big..3Big` dış çerçevesi soluk sarı.<br>4. Duraklatma açılınca `Tutorial` (`depth=96`) üstten sızıyor. | 1. Hem `level7:644` hem prefab `8a0c...:157` `Header/Label` → **`#FFE6A8 (a=1.00)` + siyah gölge**.<br>2. Hem `level7:519,622,679` hem prefab `8a0c...:133,141,154` `3-Description` → **`maxW=264, maxL=3`** (`36px` sütun aralığı).<br>3. `trebuchetBullet1Big..3Big` koyu obsidyen anahtar deliği çerçevesi + kor detay.<br>4. **GÜVENLİK KURALI: ASLA `BulletsShop (depth=97)` içine tam ekran scrim koyma** (aksi halde `UICamera depth=20`'deki devam/ev/ayar/yenile butonlarını örter ve kilitler!). Bunun yerine `EclipseVisualPatches.cs` ile `InGameSubmenu.submenu` (`InGameSubmenu.cs:L167, L237, L259`) veya `Settings` açıkken `Tutorial.mainWindow` (`Tutorial.cs:L169`) kamerasını geçici kapatıp kapanışta geri aç; ekstra karartma gerekirse yalnızca `UICamera (depth=20)` arka katmanına collider'sız hafif perde ekle. |
| **Orman Bilgesi & Diyalog Balonu (`Tutorial` `022a...`, `TutorialLevel2` `21ba...`, `TutorialLevel3` `7885...`, `WinDefeat:master/cloud`)** | `WinDefeat:master` (`sa7:86`) omuz yakalarında orijinal kırmızı şerit sızıntısı; `WinDefeat:cloud` parlak krem `#FFFDE0` + `#00FFFF` camgöbeği efekt yazısı; `inmenu:cloud` gürültülü parlak sarı leke üstünde beyaz yazı. | `WinDefeat:master` yaka uçlarını eskitilmiş bronz-altına boya; hem `WinDefeat:cloud` hem `inmenu:cloud` balonlarını dumanlı obsidyen parşömen (`#111319, a=0.95`) + `#C6A46A` telkari çerçeveye dönüştür; `Tutorial:92`, `TutorialLevel2:77`, `TutorialLevel3:71` `UILabel` → `#F5EFE0 (a=1.00)` + siyah gölge (`>12:1` kontrast). |

---

### 2.8 Zafer/Yenilgi (`WinDefeat`), 56 BMFont + 559 Yerelleştirme Etiketi & 24-Ses LRU Audio

1. **`WinDefeat` Başlık Armaları (`Win` `e7fbc77dde49849679d081fef310d348`, `Defeat` `6fe475f5a1ec24a3d9dca942e938177c`):** Zayıf siyah şerit halindeki `WinDefeat:victory_img` ve `WinDefeat:defeat_img` (`784×266`, atlas `sa7:86`) yeniden tasarlanır: Zafer = *Güneş Tacı Arması* (dövme altın defne + tutulma tacı), Yenilgi = *Çatlak Obsidyen-Kızıl Mühür*. `Win` `Exp/Label (PID:207)` `#A6DD19 → #FFD470`; `Win` scrollbar `Foreground (PID:213)` & `Defeat` scrollbar `Foreground (PID:172)` `#000000 → #C6A46A(a=0.85)`. (`Window.lockProcedure` zaten R2'de `#0D0E11 a=200 @ 0.24s` — tekrar yamalanmaz!)
2. **56 BMFont: Meşe Palamudu (`&`) İkonu + Jilet Gibi Kontur (`faz1_ui_font_builder.py:L1276-1297, L1336-1350`):**
   - `charSize >= 23` olan **`40` fontta** (`size ∈ {23, 24, 25, 30, 35, 40}` — dikkat: `7` adet `*25` fontu [`25, de25, en25, fr25, pt25, ru25, sp25`] serileştirmede `charSize=24`, yalnızca `tr25` `charSize=25`; bu yüzden eşik kesinlikle **`>= 23`** olmalı!) `build_font_sheet_pma` (`L1336-1350`) içinde glyph `38` (`&`) yerine 4× supersampled fildişi-altın **Meşe Palamudu ikonu** basılır (`"3& 50 tecr"` hatası biter; `charSize <= 20` olan **`16` fontta** (`18, 20`) literal `&` korunur).
   - Küçük harfleri (`h <= 20`) ve Türkçe `Ğ/Ş/İ/Ü/Ö` aksanlarını boğan çift `MaxFilter(3)` (`L1280`) ve `MaxFilter(5)` (`L1288`) kaldırılır; `L1297` `stroke_m * 1.12 → stroke_m * 0.85` çekilerek şık, okunaklı serif harfler sağlanır.
3. **`559` Yerelleştirme Etiketi + `11` `level6` Sahne Yedeği (KESİN `0` KELİME DEĞİŞİKLİĞİ — Tam Liste: Ek C):**
   - Orijinal 8 dildeki tüm kelimeler/sekme adları (**Vanilla `tr:upgrades` / `tr:skills` dahil**) **aynen korunur**.
   - 7 aktif dil (`sharedassets4.assets:19..25`, `7 × 71 = 497` etiket) + 8. `ResourceManager` varlığı (`Brazil` `4a3dff79b5d5a9144aaa6b8b6e732ca6:1`, `62` etiket) + `level6`'daki `11` yedek `UILabel` (`2 × [8abc3e]` + `9 × [07335e]`) birebir aynı bayt uzunluğunda dönüştürülür:
     - `[8abc3e]` → **`[ffd470]`** (Solar Altın)
     - `[99db34]` → **`[ffe8a3]`** (Fildişi Altın)
     - `[07335e]` → **`[ffb84d]`** (Sıcak Amber — karanlık üstünde okunmayan laciverti çözer)
4. **Ses-Kinetik Senkronu (`tools/ModPatcher/FirstpassPatches.cs` — `NGUITools.PlaySound` & `SFXMain.Play`):**
   - **Sorun:** Tek ortak `AudioSource` üzerinde `source.volume = volume; source.pitch = pitch; source.PlayOneShot(clip, volume);` (`NGUITools.cs:L102`) çağrısı hem T1–T3 `OncePlayAll` saldırılarının 6–10 ms içinde perde/sesini eziyor (`+4.1` yarım ton atlama, `-9.6 dB` çökme) hem de sesi `(volume * systemVolume)²` olarak karesini alıyor.
   - **Kesin R3 Çözümü (20+4 Statik LRU Havuzu):**
     - `SFXMain.Play(AudioClip, float, bool)` (`SFXMain.cs:L66-70`, `!loop`): `gameSource.volume = 1f` sabit tut, `gameSource.PlayOneShot(clip, volume * 0.25f)`.
     - `NGUITools.PlaySound(AudioSource, AudioClip, float, bool, float)` (`NGUITools.cs:L102`): `SFXMain.instance` altında **`20` sesli 3D statik LRU havuzu** (`DontDestroyOnLoad`, `<10 KiB` RAM, FMOD 32-ses Android tavanı içinde). Her ses için `endTime[i] = AudioSettings.dspTime + clip.length / Mathf.Max(0.1f, Mathf.Abs(pitch))` tutulur; boş ses yoksa en erken bitecek ses seçilir (asla 8-sesli kör halka kullanılmaz!). `v.volume = 1f`, `v.pitch = pitch`, `v.PlayOneShot(clip, Mathf.Clamp01(volume * 0.72f))` (çevrimdışı 20-birim T3 çarpışma dalga formu testiyle `<= -0.95 dBFS` tepe kalibrasyonu doğrulanır).
     - `NGUITools.PlaySound(AudioClip, float, float)` (`NGUITools.cs:L66`): `mListener` üzerinde **`4` sesli 2D statik LRU havuzu** ile hızlı UI tıklama/yükseltme çınlamaları sıfır perde bozulmasıyla çalar.

---

## Bölüm 3 — Kinetik Hareket & Çarpışma Hissi ("Impact Juice") İncili

### 3.1 Tüm `UITweener` Hareket Kuralları (`level3` 5 + `level6` 27 + `level7` 3 + Prefablar `8` PingPong & `3` Loop — Tam Liste: Ek F)
| Hareket Tipi | Sayı | R3 Kuralı & Eğri |
|---|---|---|
| **`Loop` (Sürekli Dönüş)** | `level3` (`3`: `124, 148, 155`) + `level6` `Mill` (`1`: `2192`) + Prefab (`3`: `MultiplayerMatching:225`, `Waiting:37`, `WaitingCancel:49`) = **`7`** | **Tam Doğrusal (`[[0,0,0,1],[1,1,1,0]]` / `[[0,0,1,1],[1,1,1,1]]`):** Matematiksel sabit açısal hız (`h(t)≡t`). `Mill:2192` süresi `5.0s → 14.0s`. |
| **`PingPong` (Nefes / Salınım)** | `level6` (**`10`**: `3391`, `3270, 3276, 2820`, `3016, 2649, 3179`, `2588, 3048, 2612`) + Prefab (**`8`**: `LevelsChooser 178, 224, 283`, `HeroUpgrades:56`, `HeroSkills:57`, **`Tutorial:95`, `TutorialLevel2:99`, `TutorialLevel3:85`**) = **`18`** | **Simetrik Sinüzoidal S-Eğrisi (`k0=[0,0,0,0]..kN=[1,1,0,0]`):** **`faz2_hud_windows_builder.py:L904`** (`patch_serialized_uitweener_bytes`, çağrı `L1488-1506`) içine `style == 2` dalı eklenerek R2'deki asimetrik `EASE-CARBON-SETTLE` (`k0_outSlope=3.45`) kaynaklı `t=0` sıçrama/tekme hatası tüm **`18`** `PingPong` tweener'ında %100 bitirilir. `Button6-BackButton (3391)` `±15°/2.0s → ±5.5°/3.2s` ağır fener salınımı. |
| **`Once` (Sekme / Panel Açılış)** | `level3` (`2`: `131, 132`) + `level6` (`16`) + `level7` (`3`: `482, 688, 620`) + Prefab (`26`) | **`EASE-CARBON-SETTLE` (4-kf):** `0.24–0.32s` seri ama tok yerleşim. `Content4 (3281)` gecikmesi `0.50s → 0.15s`; `Content4/Bottom (3111)` `dur=0.28s, del=0.18s`; `Content3/ArrowFirst` `TweenColor:2242, 3075` hedef alfa `0.47 → 0.16`. |

### 3.2 Sıfır Riskli 3D Savaş Çarpışma Hissi (`tools/ModPatcher/EclipseVisualPatches.cs`, `0` `VANILLA_GUARD_US` Dokunuşu)
1. **Mancınık Fırlatma & İsabet Mikro-Sarsıntısı (`Trebuchet.hit` `Trebuchet.cs:L231` & `Trebuchet.OnHit` `Trebuchet.cs:L372`):** `CameraRoot` üzerinde kameraya mesafeye göre zayıflayan sönümlü kosinüs darbesi (`±0.22` birim, `140 ms`, sıfır taşma). *(Uyarı: `Trebuchet.fire` `VANILLA_GUARD_US` kapsamındadır — `0 B` dokunulur!)*
2. **Kale İhlali Darbesi (`BuildingMain.unitInside` `BuildingMain.cs:L483`):** Düşman birimi kaleye çarptığında `±0.18` birim, `120 ms` `CameraRoot` mikro-sarsıntısı + taraf-renkli `CastleIn` kor patlaması.
3. **Birim Darbe Kıvılcımı & Ölüm Koru (`UnitMain.OnHit` `UnitMain.cs:L1017` — KESİN `hitDamage > 0f` Korumalı! + `UnitMain.destroyRPC` `UnitMain.cs:L1181`):** *(Uyarı: `UnitCommon.OnHit` boş stub'dır, şifa çağrıları negatif `hitDamage` yollar, animasyonlu kemik `localScale`'ine asla dokunulmaz!)* Sadece gerçek hasarda (`hitDamage > 0f`) havuzlu taraf-renkli kor kıvılcımı, ölümde sönen kül-kor patlaması.
4. **Köy Halka Nefesi (`StumpRings`):** Sabit görsel `StumpRings` alt-quad'ı üzerinde sıfır-allocation `0.25 Hz` (`1.00 → 1.04`) dingin ritim.

---

## Bölüm 4 — Sertleştirilmiş Doğrulama Kapıları ve Uygulama Yol Haritası

### 4.1 `tools/pipeline/verify_gates.py` (`KİLİT-2` Açığının Kapatılması + Yeni `R3-GATE-1..6`)
- **`KİLİT-2` Zırhlaması (`verify_gates.py:L5145-5345`, özellikle `L5297-5299` & `L5333-5334`):** `skills:btn` ve `shield_border` felaketini kaçıran `best_overlap = max(iou, recall) >= 0.55` formülü kaldırılır → **gerçek `IoU >= 0.65`** + **içi boş merkez koruması (`van_ctr_a < 10 ⇒ mod_ctr_a < 15`)** + **illüstrasyon/metin yapısal korelasyon kilidi (`corr >= 0.45`, `salesBack/freeNutsBack/shop1/buttonActive* >= 0.70`)**.
- **`R3-GATE-1` (Sıfır Neon Sızıntı):** `535` savaş PS (`127 → 0`), `55` `level6` PS, `4` `level3` PS, `38` UI prefab (`35` `prefabs/ui/windows/*` + `3` `prefabs/ui/upgrades*`) + `PanelButton` dock (`13 → 0` PS, `14+2 = 16 → 0` `UILabel`/`UIFilledSprite`/`UISlicedSprite` `mColor`), `35` Güneş ışığı (`7 → 0`), `46` Spotlight (`46 → 0`), `559+11 = 570` yerelleştirme etiketi (`0` legacy hex, **`0` kelime değişikliği — 8 dil kelime hash'i birebir korunur**).
- **`R3-GATE-2` (PS PMA & 0-Kare Kenar):** Tüm `21` savaş + `level3/level6` yumuşak parçacık dokusunda (`sa4:14`, `sa7:37`, `sa7:40`, `sa7:43`, `sa7:44`, `sa7:47`, **`sa7:50`**, `sa9:20`, `sa21:13`, `sa30:11` dahil; *yalnızca geometrik kare hediye kutusu ikonu `sa7:29 multiplayer-box` [`level6 PS:2078, 2098`] yumuşak kenar kuralından açıkça muaftır*) `edgeRGBmax <= 4, edgeAmax <= 4`; tüm `Particle Premultiply Blend` dokularında (`sa7:40`) `nonPMA <= 1.0%`; `sa7:5` shader == `Mobile-Particle-Alpha` (`sa7:54`).
- **`R3-GATE-3` (Atlas, Kalkan, BMFont & HUD Yerleşim):** `units` (`8`) + `villages` (`13`) doğru yönlendirmeli; `villages:shield_red` = Solar Gold & `shield_blue` = Crimson; `skills:btn` & `shield_border` `ctr_a == 0`; `40` BMFont (`charSize >= 23`) glyph `38` = Meşe Palamudu (`16` küçük font literal `&`); `WinDefeat:master` yaka kırmızı piksel `== 0`; `BulletsShop` (`level7:644` & prefab `8a0c...:157`) `Header/Label a >= 0.95` & `3-Description maxW <= 270`; `PlayerMain.OnPlayGame`/`OnPauseGame` `ResourcesNuts.x <= -470`; `LevelsChooser` `Slider` (`GO:25`) `x >= 720`.
- **`R3-GATE-4` (3D P2 Eşitliği & `CatapultP2`):** `Materials/CatapultP2` `ResourceManager`'da (`m_IsReadable=False`); `Player2_R2 lum >= 64`, `CastleHearthP2 >= 48`, `StumpRingsP2 >= 42`; `Trebuchet.reload` çift yönlü `sharedMaterial` geri yüklemeli (`0` klon); `UnitMain.OnHit` `hitDamage > 0f` korumalı; `35/35` 3D arazi dokunulmamış.
- **`R3-GATE-5` (Kinetik & 24-Ses LRU Audio):** Tüm **`18`** `PingPong` tweener'ı (`level6` 10 + Prefab 8) simetrik S-eğrisi; `Mill:2192` `duration == 14.0` doğrusal `Loop`; `NGUITools.PlaySound` `20+4` LRU havuzu (`0` `source.volume = volume` öncesi ezilme); 20-birim T3 çarpışma tepe `<= -0.95 dBFS`.
- **`R3-GATE-6` (Tavan & Canlı Tablet Kabulü):** `24,982/24,982 m_Script`, `31/31 VANILLA_GUARD_US`, `readable_textures <= 1`, `OBB <= 195 MiB`, net VRAM `<= +0.50 MiB`; USB bağlı MatePad (`3GKUN24517G01082`) üzerinde `adb install -r` sonrası **16 ekranlık canlı görsel + `logcat` (`0` hata) + `dumpsys meminfo` (`< 340 MiB`)** doğrulaması.

### 4.2 5 İş Paketli Uygulama Sırası
1. **WP-1 (P0 Kurtarma & Sıfır-Neon UI/Font/Yerelleştirme):** `skills:btn` + `shield_border` içi boş halka → `villages` taraf tersliği (`faz4:L1745-1760`) → `buttonActiveOne/Many` 7 dil yazıları (`faz1:L1850-1851`) → `xp_border_blue` (`faz1:L1842` öncesi) → `40` BMFont Meşe Palamudu & kontur (`faz1:L1280, L1288, L1297, L1336-1350`) → `559+11` yerelleştirme etiketi (`0` kelime değişikliği!) → `14+2 = 16` UI `mColor` + `13` UI PS (`faz2:L1392-1395` `PanelButton` dahil + `L1535-1575` genişletmesi).
2. **WP-2 (Ana Ekran / Dünya Haritası & Kinetik Zirve):** `splash.png` (`faz2:L747-752, L783-785`), `loader:b`, `sa4:14 fire4` (`64×64`), `map1..map6` biyom/gölet cila (`faz5:L528-545, L692-790`), `Mill` (`14s`, `faz5:L880-898`) + bayrak + ocak, `level6` `55` PS + `sa7:40`/`sa7:5→sa7:54`+`sa7:50`/`sa7:37`/`sa7:43`/`sa7:44`/`sa7:47`, `PanelTop`/`inmenu` (`menu_bg`, `separator`, `interface:action`, `cloud`, `levels_window`, madalyonlar), `LevelsChooser` `Slider x=760`, `salesBack`/`freeNutsBack`/`shop1` illüstrasyon kurtarması (`faz2:L1039-1046, L1074-1080`), `Content3` 3D podyum (`3DCamera:1944, Light:2069, RenderSettings:2068`) & şerit, `UpgradesItem.cs:L465` `#BCFF00 → #FFD470`, tüm `UITweener` kinetik eğrileri (`faz2:L885-910`, `L1488-1506` — `18` `PingPong` + `7` `Loop` dahil).
3. **WP-3 (Savaş Dünyası, 3D P2 Eşitliği, `127` PS & `53` Işık):** `Catapult` (`sa9:15/17`) + `Materials/CatapultP2` (`Trebuchet.init`/`reload` çift yönlü), P2 `Illumin-Diffuse` sıcak çekirdekli parlaklık artışı (`Player2_R0..R2`, `TurretP2_L0..L4`, `CastleHearthP2`, `StumpRingsP2`, `Aura/Crown P2`), `CastleHearthP1`/`Pack1MainAtlas`/`BossAtlas_*` dokuları, `mapsimages/28,29,34`, `127` savaş PS + `sa9:20`/`sa21:13`/`sa30:11` + `7` Güneş + `46` Spotlight (`level23/24`).
4. **WP-4 (`level7` HUD, Bilge, `BulletsShop`, `WinDefeat`, 24-Ses LRU Audio & Juice):** `units` (`8`) / `villages` (`13`) ayrıştırma (`faz2:L1001-1025`), `PlayerMain` `ResourcesNuts -478f` (`PlayerMain.cs:L912, L917` + `faz2:L1453-1456` `Label x=-22` + `level7:GO120/GO49`), `BulletsShop` (`level7` + prefab `8a0c...`) + güvenli `Tutorial.mainWindow` kamera susturma (sıfır `depth=97` scrim!), `WinDefeat` armaları + `master` yaka + `cloud` balonları + `Tutorial` `UILabel:92/77/71`, `FirstpassPatches` `20+4` LRU audio, 4 güvenli 3D impact juice hook'u.
5. **WP-5 (Kapılar, All-in-One APK & Canlı Doğrulama):** `verify_gates.py` `KİLİT-2` (`L5297-5334`) + `R3-GATE-1..6` tam geçiş → All-in-One APK derleme → USB bağlı MatePad üzerinde Splash, Loader, Harita `map1..map6`, Profil, Yükseltmeler, Yetenekler, Mağaza, Seçenekler, Seviye Seçici, Savaş (`Map 1`, `Map 16/17` spotlight sahnesi, kule/köy kalkanları, `CatapultP2`, Orman Bilgesi, Duraklatma/`BulletsShop`, Zafer/Yenilgi) 16-ekran canlı test & sürüm doğrulaması.

---

## Ekler — %100 Eksiksiz Uygulama Envanterleri (Sıfır Eksik PathID)

### Ek A — Tüm `14 + 2 = 16` Neon UI `mColor` Sızıntısı & Tüm `13` UI Pencere Parçacık Sistemi

#### A.1 `14 + 2 = 16` Neon UI `mColor` Bileşenleri
| # | Kaynak / Prefab Dosyası | PathID | Sınıf | GameObject Yolu | R2 Hex | R3 Hedef Hex |
|---:|---|---:|---|---|---|---|
| 1 | `prefabs/ui/windows/win` (`e7fbc77dde49849679d081fef310d348`) | `207` | `UILabel` | `Win/.../Experience/Label` | `#A6DD19` | `#FFD470` |
| 2 | `prefabs/ui/windows/settings` (`03e3628065f784d07b68c1d53c25d279`) | `218` | `UISlicedSprite` | `Settings/.../5-Effects/Camera/Checkbox/Foreground` | `#82FF00` | `#FFD470` |
| 3 | `prefabs/ui/windows/settings` (`03e3628065f784d07b68c1d53c25d279`) | `254` | `UILabel` | `Settings/.../4-Quality/Quality/Recommended/Label` | `#B8FF00` | `#FFD470` |
| 4 | `prefabs/ui/windows/settings` (`03e3628065f784d07b68c1d53c25d279`) | `291` | `UISlicedSprite` | `Settings/.../7-CameraMovement/Camera/Checkbox/Foreground` | `#82FF00` | `#FFD470` |
| 5 | `prefabs/ui/windows/upgradesunit` (`1e9c08589eb754098ae9a7effb19e13f`) | `189` | `UILabel` | `UpgradesUnit/.../Unlock/Disabled/Value` | `#7C8D36` | `#8C929E` |
| 6 | `prefabs/ui/windows/upgradesunit` (`1e9c08589eb754098ae9a7effb19e13f`) | `191` | `UILabel` | `UpgradesUnit/.../Unlock/Button/Value` | `#E0ECAF` | `#F2E5C4` |
| 7 | `prefabs/ui/windows/multiplayerscores` (`6468d388ba58545b2aed13eb4cae08d1`) | `184` | `UILabel` | `MultiplayerScores/.../BestPlayerToday/Title` | `#D8FF00` | `#FFD470` |
| 8 | `prefabs/ui/windows/multiplayermatching` (`a79359854b38646339a1229b80429082`) | `224` | `UIFilledSprite` | `MultiplayerMatching/.../LoaderBack/Loader` | `#D8FF00` | `#FFD470` |
| 9 | `prefabs/ui/windows/multiplayermatching` (`a79359854b38646339a1229b80429082`) | `227` | `UIFilledSprite` | `MultiplayerMatching/.../LoaderBack/LoaderBack` | `#CDFF00` | `#C6A46A` |
| 10 | `prefabs/ui/windows/waiting` (`f29f82954e0da4d4ca47d28d08346f2b`) | `38` | `UIFilledSprite` | `Waiting/.../LoaderBack/Loader` | `#D8FF00` | `#FFD470` |
| 11 | `prefabs/ui/windows/waiting` (`f29f82954e0da4d4ca47d28d08346f2b`) | `36` | `UIFilledSprite` | `Waiting/.../LoaderBack/LoaderBack` | `#CDFF00` | `#C6A46A` |
| 12 | `prefabs/ui/windows/waitingcancel` (`aa2416419fdf0482c8c72851c21073c8`) | `48` | `UIFilledSprite` | `WaitingCancel/.../LoaderBack/Loader` | `#D8FF00` | `#FFD470` |
| 13 | `prefabs/ui/windows/waitingcancel` (`aa2416419fdf0482c8c72851c21073c8`) | `44` | `UIFilledSprite` | `WaitingCancel/.../LoaderBack/LoaderBack` | `#CDFF00` | `#C6A46A` |
| 14 | `level6` (`menu.unity`) | `3411` | `UILabel` | `Menu/.../Multiplayer/.../Item0/ActivePlayers` | `#CDFF00` | `#FFD470` |
| 15 | `PanelButton` (`cb17c446307764313af2f76cb2241d38`) | `81` | `UILabel` | `PanelButton/Upgrades/Upgrade0/Cost` | `#CDFF00` | `#FFD470` |
| 16 | `PanelButton` (`cb17c446307764313af2f76cb2241d38`) | `98` | `UILabel` | `PanelButton/Upgrades/Upgrade1/Cost` | `#CDFF00` | `#FFD470` |

#### A.2 `13` UI Pencere Parçacık Sistemi (Tümü `#FFFCE8 → #FFD470 → #FF6B2B`)
- **`Win` (`e7fbc77dde49849679d081fef310d348`, `5` adet):**
  - `PID: 153` (`Experience/ExpBlock/Progress/Back`), `PID: 160` (`Experience/ExpBlock/Progress/End`)
  - `PID: 152, 158, 159` (`Fireworks/Fireworks` ×3)
- **`Settings` (`03e3628065f784d07b68c1d53c25d279`, `5` adet):**
  - `PID: 183` (`4-Quality/.../Slider/Foreground/Back` #2), `PID: 184` (`8-Contrast/.../Slider/Foreground/Back`), `PID: 185` (`2-Sound/Slider/Foreground/Back`), `PID: 186` (`1-Music/Slider/Foreground/Back`), `PID: 187` (`4-Quality/.../Slider/Foreground/Back` #1)
- **`HeroSales` (`7f8c72ac7d91642f2832cf085d676d7f`, `3` adet):**
  - `PID: 58, 59, 60` (`Fireworks/Fireworks` ×3)

---

### Ek B — `units` (`8`) & `villages` (`13`) Sprite Yönlendirme & Anahtar UIAtlas Referansları

| Atlas | Container:PID | `mCoordinates` | Sprite Sayısı | R3 Yönlendirme Kuralı |
|---|---|---:|---:|---|
| `units` | `sharedassets8.assets:18` | `1` | `92` | **`8` portre-dışı UI sprite:** `b-resources`, `b-unit`, `UnitBack`, `UnitCost`, `UnitLevel` → `render_eclipse_widget_pma` (9-slice obsidyen + bronz); `empty` → `(0,0,0,0)`; `wooden`, `buildLock` → `transform_icon_sprite_eclipse_pma`. **`4` kalkan:** `shield_red` → Solar, `shield_blue` → Magma, `shield_gray` → Locked, `shield_border` → **İçi Boş Halka (`ctr_a==0`)**. Kalan `80` `unit*`/`tower*` → `render_portrait_medallion_pma(..., style="unit")`. |
| `villages` | `sharedassets8.assets:19` | `1` | `54` | **`13` portre-dışı UI/kalkan sprite:** `b-resources` → `render_eclipse_widget_pma`; `woodBig`, `villageDamage`, `villageMoney`, `villageBonus25`, `villageSlow`, `villageLifes`, `villageSpeed`, `villageDistribution` → `transform_icon_sprite_eclipse_pma`; `shield_red` → **Solar (P1!)**, `shield_blue` → **Magma (P2!)**, `shield_gray` → Locked, `shield_border` → **İçi Boş Halka (`ctr_a==0`)**. (`VillageInfoWindow` → plank, `VillageInfoLine` → solar_gold; kalan `39` `VI-*`/`NEW-*`/`2NEW-*` → `render_portrait_medallion_pma(..., style="village")`.) |
| `skills` | `sharedassets7.assets:96` | `1` | `44` | `btn` → **İçi Boş Dövme Bronz-Altın Halka (`r < 0.78 R` `alpha==0`, `ctr_a==0`)**; `bg` → okunur barut-obsidyen (`#1A1D24`); `42` yetenek ikonu (`21 × _0/_1`) → `r <= 0.80 R` net maske, `_0` `%38` görünürlük. |
| `onedayheroes` | `sharedassets7.assets:85` | `1` | `3` | `salesBack`, `freeNutsBack` → düz `plank` **YASAK**, Vanilla illüstrasyon korumalı Tutulma Tonlama (`corr >= 0.75`); `master` → `render_elder_sage_portrait_pma`. |
| `shop` | `sharedassets7.assets:95` | `0` | `8` | `shop1` → düz `plank` **YASAK**, Vanilla illüstrasyon korumalı Tutulma Tonlama (`corr >= 0.75`); `left`/`right` → yumuşak bronz kenar; `b1..b5` → soğuk kül (ölü IAP). |
| `windefeat` | `sharedassets7.assets:86` | `1` | `17` | `victory_img` → Güneş Tacı Arması; `defeat_img` → Çatlak Obsidyen-Kızıl Mühür; `master` → yaka kırmızı şeritleri eskitilmiş bronz-altın (`0` kırmızı piksel); `cloud` → `#111319(a=0.95)` + `#C6A46A` çerçeve. |
| `inmenu` | `sharedassets4.assets:129` | `0` | `44` | `menu_bg` → `a=0.98` `#0B0D11→#16181F` + alt `2px #C6A46A`; `separator` → `#7A6440→#B8985E(a=0.72)`; `cloud` → `#111319(a=0.95)` + `#C6A46A`; `levels_window`, `levels_arrows`, `levels_complexity`, `btn_mail..btn_gamecenter`, `shop_button` → kömürleşmiş sedir + ince bronz çerçeve. |
| `interface` | `sharedassets4.assets:130` | `0` | `24` | `action` → `#1C1E26(a=0.55)` + alt `5px` akkor çizgi; `xp_border_blue` → Solar Altın `#FFD470` (`faz1:L1842` öncesi istisna!); `closeCorner`, `close` → sedir + bronz. |
| `ingame` | `sharedassets7.assets:87` | `0` | `58` | `b-resources` → okunur obsidyen-bronz kapsül (`meanRGB ~55`); `topPanel-road` → P1 Altın / P2 Kızıl çarpışma çubuğu; `target` → koyu obsidyen nişangâh; `trebuchetBullet1Big..3Big` → obsidyen anahtar deliği çerçevesi. |
| `loader` | `sharedassets4.assets:128` | `1` | `5` | `b` → kömürleşmiş sedir + ince bronz damar + dış `48px` `#000000` radyal vinyet (`<= 4/255` basamak). |
| `menumapicons` | `sharedassets7.assets:84` | `1` | `9` | `millwings` → sedir çıta + kül-keten yelken; `flag*` → dokuma kömür-kızıl/altın sancak + dövme demir direk; `fire*` → organik kütük içi kor + 2 fener ışığı. |

---

### Ek C — `8` Yerelleştirme Varlığı (`559` Etiket), `11` `level6` Yedek Etiketi & `56` BMFont Kuralı

#### C.1 `8` Yerelleştirme `TextAsset` (`559` Etiket — `0` Kelime Değişikliği!)
| Dil (`ResourceManager` Anahtarı) | Dosya | PathID | `[8abc3e]` → `[ffd470]` | `[99db34]` → `[ffe8a3]` | `[07335e]` → `[ffb84d]` | Toplam |
|---|---|---:|---:|---:|---:|---:|
| `data/languages/english` | `sharedassets4.assets` | `19` | `1` | `24` | `46` | `71` |
| `data/languages/spanish` | `sharedassets4.assets` | `20` | `1` | `24` | `46` | `71` |
| `data/languages/portuguese` | `sharedassets4.assets` | `21` | `1` | `24` | `46` | `71` |
| `data/languages/russian` | `sharedassets4.assets` | `22` | `1` | `24` | `46` | `71` |
| `data/languages/french` | `sharedassets4.assets` | `23` | `1` | `24` | `46` | `71` |
| `data/languages/german` | `sharedassets4.assets` | `24` | `1` | `24` | `46` | `71` |
| `data/languages/turkish` *(orijinal `upgrades`/`skills` korunur!)* | `sharedassets4.assets` | `25` | `1` | `24` | `46` | `71` |
| `data/languages/brazil` | `4a3dff79b5d5a9144aaa6b8b6e732ca6` | `1` | `1` | `24` | `37` | `62` |
| **TOPLAM** | **8 `TextAsset`** | — | **`8`** | **`192`** | **`359`** | **`559`** |

#### C.2 `level6` (`menu.unity`) `11` Yedek `UILabel` PathID Listesi
- **`[8abc3e]` → `[ffd470]` (`2` adet):**
  - `PID: 2718` (`PanelTop/Buttons/Table/Button5/Label`)
  - `PID: 2587` (`Content4/Bottom/Bottom/Content/Label`)
- **`[07335e]` → `[ffb84d]` (`9` adet — sahne içi varsayılan Bilge metin yedekleri):**
  - `PID: 3408` (`Content1/ArrowFirst-3/Anchor/Content/Label`)
  - `PID: 3003, 3118, 3184` (`Content1/ArrowFirst/Anchor/Content/Label` ×3)
  - `PID: 2291` (`Content3/Top/3D/ArrowFirst/Anchor/Content/Label`)
  - `PID: 3019` (`Content3/Top/ArrowFirst/Anchor/Content/Label`)
  - `PID: 2854` (`Content4/Master8/Anchor/Content/Label`)
  - `PID: 2506` (`Master6-1/Anchor/Content/Label`)
  - `PID: 3334` (`Master7/Anchor/Content/Label`)

#### C.3 `56` BMFont Eşik Kuralı
- **`charSize >= 23` (`40` font — `8` dil × `{23, 24/25, 30, 35, 40}`):** `glyph 38` (`&`) → 4× supersampled fildişi-altın **Meşe Palamudu ikonu** (`7` `*25` fontu [`25, de25, en25, fr25, pt25, ru25, sp25`] serileştirmede `charSize=24`, yalnızca `tr25` `charSize=25`; bu yüzden eşik kesin **`>= 23`**).
- **`charSize <= 20` (`16` font — `8` dil × `{18, 20}`):** `glyph 38` literal `&` korunur.
- **Tüm `56` font:** Çift `MaxFilter(3)` (`L1280`) ve `MaxFilter(5)` (`L1288`) kaldırılır; `L1297` `stroke_m: 1.12 → 0.85`.

---

### Ek D — `53` Savaş Sahnesi Işığı (`7` Sun + `46` Spotlight) & `127` Legacy Savaş PS + Parçacık Dokuları

#### D.1 `7` Legacy Yönlü `Sun` Işığı (`type=1`)
| Sahne | Harita | Light PathID | R2 Renk & Yoğunluk | R3 Hedef |
|---|---|---:|---|---|
| `level16` | `map9.unity` | `3653` | `#B7F3FF`, `int=0.50` | Sıcak ay ışığı / gümüş-amber, `int=0.54..0.60` |
| `level24` | `map17.unity` | `3631` | `#574AE1`, `int=0.40` | Soğuk tutulma ay ışığı `#C8D4E8`, `int=0.54` |
| `level25` | `map18.unity` | `3842` | `#423758`, `int=0.40` | Kül-amber gece ışığı `#D9C4A0`, `int=0.54` |
| `level34` | `map27.unity` | `4814` | `#45EFFF`, `int=0.40` | Buz-gümüş ay ışığı `#D4DCE8`, `int=0.56` |
| `level35` | `map28.unity` | `4458` | `#44967E`, `int=0.40` | Kül-amber sis ışığı `#C8B898`, `int=0.55` |
| `level36` | `map29.unity` | `4538` | `#8C83EA`, `int=0.40` | Gümüş-kül korona `#CCD6E4`, `int=0.56` |
| `level41` | `map34.unity` | `3094` | `#83ACFF`, `int=0.40` | Kül-kızıl/amber `#E0BA8E`, `int=0.56` |

*(Not: Tüm `35` savaş sahnesindeki `Sun` yoğunluğu ortalaması `0.39 → 0.52..0.62` bandına dengelenirken koyu `#363B46..#444852` ambient korunur.)*

#### D.2 `46` Gizli Neon Spotlight (`type=2`) — Kesin PathID Listesi
- **`level23` (`map16.unity`, `23` adet, R2 `#CA8DFB`, `int=1.0..1.2`) → Sıcak tutulma meşale amberi `#FFB866` (`int=0.9..1.1`):**
  - `PID`: `3251, 3252, 3253, 3254, 3256, 3257, 3258, 3259, 3260, 3261, 3262, 3263, 3264, 3265, 3266, 3267, 3268, 3269, 3270, 3271, 3272, 3273, 3274`
- **`level24` (`map17.unity`, `23` adet, R2 `#4B43E6`, `int=1.4`) → Soğuk ay gümüşü `#C8D4E8` (`int=0.9..1.1`):**
  - `PID`: `3609, 3610, 3611, 3612, 3613, 3614, 3615, 3616, 3617, 3618, 3619, 3620, 3621, 3622, 3623, 3624, 3625, 3626, 3627, 3628, 3629, 3630, 3632`

#### D.3 `127` Legacy Savaş Parçacık Sistemi & Kritik Parçacık Dokuları (Tam `127/127` PathID Dökümü)
| Grup | Adet | Sahne / Kesin PathID Özeti | Materyal / Doku | R3 Hedef Palet & Düzeltme |
|---|---:|---|---|---|
| `CastleIn` | `69` | `level8..level42` (`35` haritanın tamamı — `34` haritada `Castle1(P1)`+`Castle2(P2)`, `level32`'de tek `Castle1(P1)`; tam `69` PID aşağıda) | `sa9:3 (LightningBigSpark)` / doku `sa9:20` | `sa9:20` yumuşak radyal kor + `Castle1` `#FFD470`, `Castle2` `#FF3B2F` |
| `Teleport` | `26` | `level14` (`2`), `level22` (`8`), `level23` (`8`), `level24` (`8`) — tam `26` PID aşağıda | `sa15:2`, `sa7:10`, `sa7:6` + `sa7:40` | `sa7:40` gerçek PMA (`RGB<=A`, `4px` kenar `0`) + `#FFFCE8 → #C8D4E3` |
| `Lights` | `8` | `level8:3386, level9:2946, level10:3314, level12:6123, level13:6104, level16:3686, level17:7099, level19:4460` | `sa4:2`, `sa14:2` | Sıcak fener amberi `#FFD470` / ay gümüşü `#DCE6F5` |
| `Space` | `6` | `level25:3882, level28:5427, level28:5438, level34:4846, level35:4494, level36:4569` | `sa7:2`, `sa4:2`, `sa35:2`, `sa32:3` + **`sa30:11 (lightning2)`** | **`sa30:11`** `4px` tüy kenar (`edgeRGBmax=0, edgeAmax=0`) + altın/kor |
| `SmokeB` | `6` | `level37:4256, level38:3869, 3873, 3874, 3876, level42:2947` (+ prefab `0caa280135215f944a8a13399c1e2bbe:3`) | `sa38:3 (FlameE)` | Volkanik is/kor `#FF5A2E → #5C2820` |
| `Buddles` | `5` | `level35:4485, 4489, 4490, 4498, level36:4570` | `sa36:4 (SoapBubble)` | Soluk sis `#B8C8DC` / amber `#D9B472` |
| `Emitter` | `4` | `level29:4659, 4665, 4667, 4670` | `sa30:2 (BPFlash)` | Erimiş pirinç `#FFC25C` |
| `Sparkle*` | `3` | `level10:3307 (Blue), level19:4447 (Purple), level20:7503 (Red)` | `sa4:2`, `sa21:2 (LargeStar)` / **`sa21:13`** | **`sa21:13`** `4px` tüy kenar + `#FFD470` / `#FFE8B0` / `#FF3B2F` |

- **Tam `69` `CastleIn` Per-Scene PathID Listesi (`P1` = `Castle1` → `#FFD470`, `P2` = `Castle2` → `#FF3B2F`):**
  - `level8`: `3385(P1), 3381(P2)` · `level9`: `2944(P1), 2943(P2)` · `level10`: `3316(P1), 3300(P2)` · `level11`: `3652(P1), 3645(P2)` · `level12`: `6132(P1), 6128(P2)` · `level13`: `6101(P1), 6098(P2)` · `level14`: `4635(P1), 4637(P2)`
  - `level15`: `4995(P1), 5006(P2)` · `level16`: `3682(P1), 3683(P2)` · `level17`: `7101(P1), 7085(P2)` · `level18`: `4715(P1), 4707(P2)` · `level19`: `4458(P1), 4448(P2)` · `level20`: `7505(P1), 7512(P2)` · `level21`: `4084(P1), 4091(P2)`
  - `level22`: `3859(P1), 3865(P2)` · `level23`: `3304(P1), 3306(P2)` · `level24`: `3675(P1), 3664(P2)` · `level25`: `3886(P1), 3885(P2)` · `level26`: `4393(P1), 4394(P2)` · `level27`: `4364(P1), 4360(P2)` · `level28`: `5435(P1), 5434(P2)`
  - `level29`: `4672(P1), 4668(P2)` · `level30`: `7828(P1), 7822(P2)` · `level31`: `7792(P1), 7782(P2)` · `level32`: **`7910(P1)`** *(yalnızca `Castle1`)* · `level33`: `5321(P1), 5318(P2)` · `level34`: `4845(P1), 4842(P2)` · `level35`: `4496(P1), 4493(P2)`
  - `level36`: `4567(P1), 4571(P2)` · `level37`: `4252(P1), 4259(P2)` · `level38`: `3862(P1), 3866(P2)` · `level39`: `3350(P1), 3351(P2)` · `level40`: `4328(P1), 4322(P2)` · `level41`: `3119(P1), 3115(P2)` · `level42`: `2946(P1), 2934(P2)`
- **Tam `26` `Teleport` Per-Scene PathID Listesi (`#FFFCE8 → #C8D4E3`):**
  - `level14` (`2`): `4623, 4628`
  - `level22` (`8`): `3849, 3856, 3857, 3858, 3860, 3864, 3867, 3868`
  - `level23` (`8`): `3294, 3300, 3303, 3305, 3307, 3309, 3310, 3311`
  - `level24` (`8`): `3659, 3662, 3663, 3665, 3667, 3668, 3669, 3670`

---

### Ek E — 3D Materyal / Doku (`sharedassets9.assets`), `mapsimages` & 3D Podyum PathID Listesi

| Varlık Adı | Materyal (`sharedassets9.assets`) | Doku (`sharedassets9.assets`) | Shader | R3 Hedef / Kural |
|---|---|---|---|---|
| `Catapult` (P1) | `sa9:15` | `sa9:17` | `Illumin-Diffuse` | Koyu oyma meşe (`#262422→#4A443D`) + bronz + ince kor damarı (`a>128 <= %5`) |
| **`CatapultP2` (YENİ)** | Yeni Mat (`sa9`, `mainData` `ResourceManager`: `Materials/CatapultP2`) | Yeni `256² RGBA32` (`m_IsReadable=False`, `+0.25 MiB`) | `Illumin-Diffuse` | Sıcak çekirdekli kor kızılı (`#9E141C→#FF2E2E`, çekirdek `#FF6B3D→#FFD8B0`); `Trebuchet.init/reload` çift yönlü `sharedMaterial` |
| `Player2_R0 / R1 / R2` | `sa9:504 / 508 / 512` | `sa9:503 / 507 / 511` | `Illumin-Diffuse` | Sıcak `%15` çekirdek `#FF6B3D→#FFD8B0`; **`Player2_R2 lum >= 64`** |
| `TurretP2_L0..L4` | `sa9:553, 557, 561, 565, 569` | `sa9:552, 556, 560, 564, 568` | `L0`: VertexLit; `L1..L4`: `Illumin-Diffuse` | P2 sıcak çekirdekli parlaklık artışı (`L1..L4`) |
| `CastleHearthP1 / P2` | `sa9:571 / 573` | `sa9:570 / 572` | `Mobile-Particle-Add` | Blue-noise dithered ısı dağılımı + organik çatlak; **`CastleHearthP2 lum >= 48`** |
| `StumpRingsP0 / P1 / P2 / P5` | `sa9:591 / 593 / 595 / 597` (`Decal`: `575`) | `sa9:590 / 592 / 594 / 596` (`Decal`: `574`) | `P0`: Alpha; `P1/P2/P5`: Add | **`StumpRingsP2 lum >= 42`** + sabit quad üzerinde `0.25 Hz` (`1.00→1.04`) nefes |
| `Aura*P2` & `EclipseCrownMatP2` | `sa9:601, 602, 603, 599` | `sa9:600 (EclipseAuraAtlasP2)`, `sa9:598 (EclipseCrownTexP2)` | Add / Premultiply Blend | Sıcak çekirdekli P2 kızıl görünürlük artışı |
| `Pack1MainAtlas` | `sa9:9` | `sa9:18` | `Mobile-VertexLit-OnlyDirectionalLights` | Taş/tahta mikro-kontrast (`std +%25`, `lum <= 56`) |
| `BossAtlas_*` (`6` atlas) | `sa9:518, 520, 522, 524, 526, 528` | `sa9:517, 519, 521, 523, 525, 527` | `Illumin-Diffuse` | Göz/silah/mühür damarları `%6–9` soğuk gümüş-kor (`#DCE6F5`/`#FF9B42`) |
| `mapsimages/28, 29, 34` | — | `d98c3dd8943c843dd8563b351418e9c3:1`, `8cc3177e5d3d74426a6b190c8ec0e3fe:1`, `b305e27185edc4643b21ab04ce1e1a73:1` | UI Texture (`256×102`) | Tutulma gece paletine dengeleme (`sat <= 0.22`) |
| `Content3` 3D Podyum | `level6`: `3DCamera:1944`, `Light:2069`, `RenderSettings:2068` | — | — | `bg=#10151D`, `fov=50°`, `Light int=1.15 (#FFF2D6)`, `ambient=(0.36, 0.39, 0.45)` |

---

### Ek F — Tam `UITweener` Kinetik Tablosu (`level3` 5 + `level6` 27 + `level7` 3 + Prefab `8` `PingPong` & `3` `Loop`)

1. **`Loop` (`7` adet — Tam Doğrusal `[[0,0,0,1],[1,1,1,0]]` / `[[0,0,1,1],[1,1,1,1]]`):**
   - `level3` (`3` adet): `TweenRotation:124` (`S1`, `1.7s`), `TweenRotation:148` (`S2`, `13.76s`), `TweenRotation:155` (`Loader`, `1.0s`) — korunur.
   - `level6` (`1` adet): `TweenRotation:2192` (`Mill`) — **`duration: 5.0 → 14.0`**, sabit doğrusal `Loop`.
   - UI Window Prefabları (`3` adet — `style == 1` doğrusal yükleyici halkaları, korunur):
     - `MultiplayerMatching` (`a79359854b38646339a1229b80429082`): `TweenRotation:225` (`1.0s`)
     - `Waiting` (`f29f82954e0da4d4ca47d28d08346f2b`): `TweenRotation:37` (`1.0s`)
     - `WaitingCancel` (`aa2416419fdf0482c8c72851c21073c8`): `TweenRotation:49` (`1.0s`)
2. **`PingPong` (`18` adet — Simetrik Sinüzoidal S-Eğrisi `k0=[0,0,0,0]..kN=[1,1,0,0]`, `faz2_hud_windows_builder.py:L904` `style == 2` dalı):**
   - `level6` (`10` adet):
     - `TweenRotation:3391` (`Button6-BackButton`) — **`±15°/2.0s → ±5.5°/3.2s`** + simetrik S-eğrisi
     - `TweenScale:3270, 3276, 2820` (`PanelTop/Buttons/Table/Button1,3,4/ArrowFirst`)
     - `TweenScale:3016, 2649, 3179` (`MenuPoints/Point1,2,3/ArrowFirst`)
     - `TweenScale:2588, 3048, 2612` (`Content3/Top/.../ArrowFirst`)
   - UI Window Prefabları (`8` adet — R2'de hepsi `faz2:L904` nedeniyle asimetrik `k0_outSlope=3.45` içerir!):
     - `LevelsChooser` (`f8587fd15ae284baa91a306902eafc00`): `TweenScale:178, 224, 283`
     - `HeroUpgrades` (`d22e0a77c3c5240f7adb23bd427e3c64`): `TweenPosition:56`
     - `HeroSkills` (`6fc55d56a00e8445b9f85940c6a4a4c2`): `TweenPosition:57`
     - `Tutorial` (`022a3136f3c1245cbb562f59b4936171`): `TweenPosition:95`
     - `TutorialLevel2` (`21ba06b7839bc4f27b18fe1ac24a9977`): `TweenPosition:99`
     - `TutorialLevel3` (`7885305b8654c4d6cbc06bce54f39796`): `TweenPosition:85`
3. **`Once` (`level3` 2 + `level6` 16 + `level7` 3 + Prefab 26 — `EASE-CARBON-SETTLE` 4-kf):**
   - `level3` (`2`): `TweenPosition:131, 132` → `EASE-CARBON-SETTLE`.
   - `level6` (`16`) özel süre/alfa ayarları: `TweenPosition:3281` (`Content4`) `delay: 0.50 → 0.15`; `TweenPosition:3111` (`Content4/Bottom/Bottom`) `dur=0.28, del=0.18`; `TweenColor:2242, 3075` (`Content3/Top/Center/ArrowFirst`) hedef alfa `0.47 → 0.16`. (Diğer `Once` tweener'ları: `2776, 3410, 2474, 2393, 3161, 2860, 3130, 2194, 2324, 2217, 3455, 2813`.)
   - `level7` (`3`): `TweenPosition:482, 688` (yan paneller), `TweenPosition:620` (`ResourcesNuts`, `from.x: -440 → -478`).

---

### Ek G — Disk Üzerinde Doğrulanmış R2 (`bac9efd`) Satır Numaraları & `level7`/Prefab PathID Haritası

#### G.1 Pipeline & ModPatcher / Decompiled C# Doğrulanmış Satır Haritası
| Dosya (`main` @ `bac9efd`) | Doğrulanmış Satır | İşlev / Kusur |
|---|---|---|
| `tools/pipeline/faz1_ui_font_builder.py` | `L1280, L1288, L1297` | `render_carved_serif_glyph_uniform_pma`: `MaxFilter(3)`, `MaxFilter(5)`, `stroke_m * 1.12` |
| `tools/pipeline/faz1_ui_font_builder.py` | `L1336-1350` | `build_font_sheet_pma`: `glyph 38` (`&`) Meşe Palamudu kancası (`charSize >= 23`) |
| `tools/pipeline/faz1_ui_font_builder.py` | `L1826-1827` | `classify_sprite_role`: `shield_border` → `"sculpted_shield_locked"` (içi boş halkaya ayrılır) |
| `tools/pipeline/faz1_ui_font_builder.py` | `L1842-1845` | `classify_sprite_role`: `"blue"` kuralı `xp_border_blue`'yu (`L1860`'tan önce) yakalıyor |
| `tools/pipeline/faz1_ui_font_builder.py` | `L1850-1851` | `classify_sprite_role`: `buttonactiveone`/`buttonactivemany` → `"medallion_active"` (P0-3 metin silme!) |
| `tools/pipeline/faz2_hud_windows_builder.py` | `L747-752`, `L783-785` | `render_eclipse_splash_screen_rgb`: zırh sarı taşması (`titan_and_army_hot`) + 3 yapay `dv.line(...)` |
| `tools/pipeline/faz2_hud_windows_builder.py` | `L885-910` (`L904`), `L1488-1506` | `patch_serialized_uitweener_bytes`: yalnızca `style == 1` doğrusal ayrılıyor; `style == 2` (`PingPong`) simetrik S-eğrisi eklenir |
| `tools/pipeline/faz2_hud_windows_builder.py` | `L1001-1025` | `units` (`L1007-1008` `shield_border` + `8` portre-dışı) & `villages` (`13` portre-dışı) yönlendirmesi |
| `tools/pipeline/faz2_hud_windows_builder.py` | `L1039-1046`, `L1074-1080` | `onedayheroes` (`salesBack`/`freeNutsBack`) & `shop:shop1` `shape="plank"` illüstrasyon ezmesi |
| `tools/pipeline/faz2_hud_windows_builder.py` | `L1089-1090` | `skills:btn` → dolu `medallion` (P0-1: 21 yetenek ikonunu kapatıyor!) |
| `tools/pipeline/faz2_hud_windows_builder.py` | `L1392-1395` | `scene_and_ui_files`: yalnızca `prefabs/ui/` tarar — `interface/prefabs/panelbutton` (`cb17c446307764313af2f76cb2241d38`) eklenmeli! |
| `tools/pipeline/faz2_hud_windows_builder.py` | `L1443-1465` (`L1453-1456`) | `ResourcesNuts/Back` (`156px`), `Resources/Back` (`136px`) & `ResourcesNuts/Label` `x = 14.0` (`-22.0` yapılmalı!) |
| `tools/pipeline/faz2_hud_windows_builder.py` | `L1535-1575` | UI `mColor` süpürgesi yalnızca `UISprite`/`UISlicedSprite` kapsıyor (`UILabel`/`UIFilledSprite` eksik) |
| `tools/pipeline/faz4_castles_towers_villages_specialist.py` | `L1745-1767` | `villages`: `shield_blue=solar`/`shield_red=magma` taraf tersliği (`L1745-1760`) + `shield_border` dolu disk (`L1761-1767`) |
| `tools/pipeline/faz5_scene_atmosphere_clr_specialist.py` | `L935`, `L1144` | `apply_level3_and_sa0_loading_screen_eclipse` & `verify_level3_and_sa0_loading_screen_eclipse` (`level3` yama yeri) |
| `tools/pipeline/faz5_worldmap_classic_specialist.py` | `L528-545` | `map1`/`map2` aşırı soluk `v_base [0.095..0.235]` zarfı |
| `tools/pipeline/faz5_worldmap_classic_specialist.py` | `L692-790` (`L789`) | `_apply_map1_pafta01_centerpieces` gölet + `pond_obsidian_p10_v <= 0.09` assert'i |
| `tools/pipeline/faz5_worldmap_classic_specialist.py` | `L880-898` | `_render_menumapicons_sprite_pma` `millwings` neon tel-kafes çizimi |
| `tools/pipeline/verify_gates.py` | `L5145`, `L5297-5299`, `L5333-5334` | `verify_24_ui_atlases_sprite_alpha_iou_gate`: `max(iou, recall) < 0.55` zayıf `KİLİT-2` kapısı |
| `decompiled_all/Assembly-UnityScript/UpgradesItem.cs` | `L465` | `activeColor = new Color32(188, 255, 0, 255)` (`#BCFF00` → `#FFD470`) |
| `decompiled_all/Assembly-UnityScript/Trebuchet.cs` | `L158, L185, L231, L372` | `init()`, `reload()`, `hit()`, `OnHit(int, Vector3)` (`CatapultP2` + sarsıntı) |
| `decompiled_all/Assembly-UnityScript/PlayerMain.cs` | `L910-912`, `L915-917` | `OnPlayGame()` & `OnPauseGame()`: `resourcesPanelNuts` `-440f → -478f` |
| `decompiled_all/Assembly-UnityScript/UnitMain.cs` | `L1017`, `L1181` | `OnHit(..., float hitDamage, ...)` (`hitDamage > 0f` korumalı!) & `destroyRPC(bool)` |
| `decompiled_all/Assembly-UnityScript/BuildingMain.cs` | `L483` | `unitInside(int, int, int)` kale ihlali darbesi |
| `decompiled_all/Assembly-UnityScript/InGameSubmenu.cs` | `L160, L167, L237, L259` | `shown`, `submenu`, `hide()`, `show()` (güvenli `Tutorial` kamera susturma kancası) |
| `decompiled_all/Assembly-UnityScript/Tutorial.cs` | `L169` | `public static Window mainWindow` |
| `decompiled_all/Assembly-CSharp-firstpass/NGUITools.cs` | `L66`, `L102` | `PlaySound(AudioClip, float, float)` (4-ses 2D LRU) & `PlaySound(AudioSource, AudioClip, float, bool, float)` (20-ses 3D LRU) |
| `decompiled_all/Assembly-CSharp-firstpass/SFXMain.cs` | `L9`, `L66-70` | `gameSource`, `Play(AudioClip, float, bool)` (`volume=1f`, `PlayOneShot(clip, volume * 0.25f)`) |

#### G.2 `level7` & Kritik Pencere PathID Hızlı Başvuru
- **`level7` HUD & `BulletsShop`:**
  - `ResourcesNuts`: `GO:120` (`pos.x: -440 → -478`), `TweenPosition:620`, `Label` `GO:49` (`pos.x: +14 → -22`, `UILabel:511`)
  - `Castle1/Label`: `UILabel:661` (`scl: 30 → 24`), `Castle2/Label`: `UILabel:585` (`scl: 30 → 24`)
  - `UpgradeButton/Label`: `UILabel:639` (gölge `#00308C → #000000(a=0.75)`)
  - `BulletsShop` (`GO:11`, `Camera:371 depth=97`): `Header/Label` `UILabel:644` (`#FFE6A8 a=1.00` + gölge), `3-Description` `UILabel:519, 622, 679` (`maxW=264, maxL=3`)
- **Standalone `BulletsShop` Prefab (`8a0c4f237ad974f659c380367bdbeac7`):**
  - `Header/Label`: `UILabel:157` (`#FFE6A8 a=1.00` + gölge), `3-Description`: `UILabel:133, 141, 154` (`maxW=264, maxL=3`)
- **`Tutorial` / `TutorialLevel2` / `TutorialLevel3` Diyalog Yazıları:**
  - `022a3136f3c1245cbb562f59b4936171`: `UILabel:92` → `#F5EFE0(a=1.00)` + siyah gölge
  - `21ba06b7839bc4f27b18fe1ac24a9977`: `UILabel:77` → `#F5EFE0(a=1.00)` + siyah gölge
  - `7885305b8654c4d6cbc06bce54f39796`: `UILabel:71` → `#F5EFE0(a=1.00)` + siyah gölge
- **`Win` / `Defeat` Scrollbar:**
  - `Win` (`e7fbc77dde49849679d081fef310d348`): `UISlicedSprite:213` (`#000000 → #C6A46A a=0.85`)
  - `Defeat` (`6fe475f5a1ec24a3d9dca942e938177c`): `UISlicedSprite:172` (`#000000 → #C6A46A a=0.85`)
- **`LevelsChooser` (`f8587fd15ae284baa91a306902eafc00`):**
  - `ComputerUnits/Slider`: `GO:25` (`pos.x: 320.0 → 760.0`)
