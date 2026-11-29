# First Wood War — "Tutulma & İçten Yanma" Görsel Tasarım Rehberi ve Tam Konsept Galerisi

> [!IMPORTANT]
> ### KESİN KURAL — ORİJİNAL İSİMLER, HARİTA VE OYNANIŞ MANTIĞI DEĞİŞMEYECEK
> - **Orijinal İsimler Birebir Korunur:** Oyundaki tüm birlik, kule, yetenek, özel büyü, mermi, harita, başarım, danışman, menü ve buton **isimleri ve yerelleştirme (`Localization`) metinleri orijinal First Wood War v2.4'teki gibi kalacaktır.** Konsept görsellerinde yer alan açıklayıcı örnek başlık/etiketler yalnızca tasarım ve yerleşim gösterimi içindir; uygulama aşamasında oyunun kendi orijinal isimleri değiştirilmeden kullanılacaktır.
> - **Harita ve Oynanış Mantığı Değişmez:** `35` haritanın coğrafyası, yol/köy/kale yerleşimi, savaş kuralları, ekonomi dengesi ve bot kısıtlaması (`calmLevelCappedBot`) aynen korunur.
> - **Görsel Yön Tam Bu Tarzda Uygulanır:** Oyunun tüm ekranları, butonları, ikonları, 3B birlikleri (içten yanma efektleri dahil), kaleleri, kuleleri, köy kütükleri, mancınığı, parçacıkları ve geçiş animasyonları **birebir bu belgedeki "Güneş Tutulması & Yanmış Karbon Ağaç (İçten Yanma)" tasarım diliyle** üretilecektir.
> - **Bağlayıcı Teknik Hakem Kilidi & Üst Düzey Animasyon Anayasası:** Planlama ve uygulama ekipleri için shader/UV/RAM/DLL hakem kararları (`LOCK-01..04`), `T0 → T3` içten yanma hareket dili, UI/savaş/büyü koreografisi ve Katman A (`v2.4`) / Katman B (`ARM64`) uygulama matrisi [ANIMATION_AND_TECH_LOCK.md](ANIMATION_AND_TECH_LOCK.md) dosyasında kilitlenmiştir.
> - **Kodlamaya Hazır Nihai Master Plan Paketi (`%100` Çelişkisiz):**
>   - **Ana Tasarım & Yol Haritası (`3.360 satır`):** [master_plan/MASTER_TASARIM_PLANI.md](master_plan/MASTER_TASARIM_PLANI.md)
>   - **Kökten Tüm Oyun Animasyon, Parlama & Kinetik Planı (`2.684 satır`):** [master_plan/ANIMASYON_VE_KINETIK_PLANI.md](master_plan/ANIMASYON_VE_KINETIK_PLANI.md)
>   - **Görsel İnteraktif HTML Raporu:** [master_plan/MASTER_RAPOR.html](master_plan/MASTER_RAPOR.html)

---

## 1. Ana Referans ve Tasarım Dili (Sanat Yönetimi Özeti)

![Ana Referans — Güneş Tutulması ve Yanmış Karbon Ağaç](images/00_ana_referans_tutulma.jpg)

### Malzeme, Işık ve Renk Sözleşmesi
| Katman / Rol | Malzeme & Görsel Karakter | Renk / Parlama Davranışı |
|---|---|---|
| **Ana Gövde & Arayüz Zemini** | Derin çatlaklı yanmış siyah karbon ağaç (*Shou Sugi Ban*), dumanlı obsidyen cam | `#0D0E11` / `#181617` / `#242120` (sıfır mor neon, sıfır kahverengi taverna tahtası) |
| **Atmosfer & Aydınlatma** | Tam güneş tutulması (*diamond-ring corona*), fırtına-kurşuni gökyüzü, gümüş-kül sisi, çapraz tutulma ışık hüzmeleri | Gümüş-kül sis `#6F7682` / `#2A2F38`, yüzen altın ve kızıl kül kıvılcımları |
| **Oyuncu Tarafı ("İçten Yanma")** | Ahşap Pinokyo-golem askerlerin göğüs/eklem/silah çatlakları, oyuncu kalesi, kütük halkaları ve aktif buton kenar çatlakları | Göz kamaştırıcı **beyaz-altın akkor çekirdek** (`#FFFCE8` -> `#FFD470` kor haleli) |
| **Düşman Tarafı ("İçten Yanma")** | Düşman ahşap birliklerin göğüs/göz/silah çatlakları, düşman kalesi, tehlike/yenilgi vurguları ve düşman harita düğümleri | Erimiş **kızıl magma koru** (`#FF1A24` -> `#9E0B14` derin kızıl parıltı) |
| **Kilitli / Pasif Yüzeyler** | Sönmüş soğuk kül-karbon yanmış ağaç dokusu, mat dövme demir kilit | `#202328` / `#4A5059` (parıltı kapalı) |
| **Tipografi** | Orijinal oyunun zarif **serif** karakteri korunur; metin merkez alanı her zaman koyu ve net kalır (çatlak parıltısı kenar/köşelerde tutulur, yazıyı kapatmaz) | Sıcak fildişi `#F5EFE0` + ince gölge |

### Yükseltme Seviyelerine Göre "İçten Yanma" Dağılımı (`T0 → T3`)
- **`T0` (Başlangıç):** Mat, soğuk, işlenmiş koyu yanmış ağaç gövde — iç parıltı yok.
- **`T1` (1. Kademe):** Göğüs çekirdeğinde ve silah kenarında uyanan ince, tekil beyaz-altın (düşmanda kızıl) kılcal ışık çatlağı.
- **`T2` (2. Kademe):** Gövde, omuz, kalkan ve kask boyunca dallanan, nefes alarak atan akkor kor damarları.
- **`T3` (Zirve / Şampiyon):** Derin kabuk yarıklarından dışarı taşan tam güneş tutulması yoğunluğunda içten yanma + hareket/vuruş sırasında havaya saçılan ince kıvılcım ve kül izi.

---

## 2. Orijinal Ekranlara Birebir Uyarlanmış Tam Konsept Galerisi

### 2.1 Kampanya Haritası (Orijinal Harita Coğrafyası & Menü Çubukları)
- Orijinal haritanın tüm coğrafyası (değirmen, taş köprü, gölet, mezarlık, sol-alt kale, 35 düğüm yolu) aynen korunur.
- Üst menü çubuğu yapraklı yanmış kabuk şeridine, sağdaki 5 yuvarlak buton içten beyaz-altın çatlaklı yanmış ağaç gövde kesitlerine, soldaki dikey tabela yanmış kabuk levhaya dönüşür.
- Fethedilmiş oyuncu düğümleri kütük çatlaklarından **beyaz-altın**, düşman/kilitli cephe düğümleri **kızıl kor** ışıldar; gölette tutulma koronası yansır.

![Kampanya Haritası Konsepti](images/01_kampanya_haritasi.jpg)

---

### 2.2 Maç İçi Savaş Meydanı, İçten Yanan Askerler & Orijinal HUD
- Orijinal oyunun ağırlıksız, kutusuz HUD yerleşimi %100 korunur: sol üst tek yuvarlak duraklatma madalyonu, üst orta ince `kızıl vs beyaz-altın` enerji çatışması çubuğu, sağ üst yüzen odun kapsülü, sol altta kutusuz çeyrek-daire tutulma yayı (`x2` + 3 mermi küresi + mancınık nişangâhı), sağ altta yüzen yuvarlak ahşap-golem birim madalyonları ve sağ kenar kayar yükseltme sekmesi.
- Savaş meydanındaki dev köy kütüğü beyaz-altın tutulma halkasıyla parlar; yolda çarpışan orijinal ahşap Pinokyo-golem askerlerin tamamı gövde içi çatlaklarından **beyaz-altın (oyuncu)** ve **kızıl kor (düşman)** şeklinde yanar.

![Maç İçi HUD ve İçten Yanan Askerler](images/02_mac_ici_hud_ve_savas.jpg)

---

### 2.3 Oyuncu & Düşman Birlikleri, Kaleler, Kule, Köy Kütüğü & Mancınık (Yakın Çekim)
- Orijinal birliklerin (tüm mevcut orijinal isimler korunarak) yanmış siyah ağaç ve içten yanma dağılımı.
- Oyuncu ve Düşman Ana Kaleleri doğrudan ana referanstaki iki dev yanmış ağaç gövdesinden türetilmiştir; savunma kulesi, köy kütüğünün parlayan yaş halkaları ve mancınık gövde çatlakları aynı bütünlüktedir.

![Askerler, Kaleler, Kule, Köy Kütüğü ve Mancınık](images/03_askerler_kaleler_ic_yanma.jpg)

---

### 2.4 Duraklatma & Mermi Dükkanı (`BulletsShop` Sinematik Katmanı)
- Üst yarıda gümüş-kül tutulma ormanı ve 4 dairesel tutulma-halkalı kontrol madalyonu; orta sınırda elmas-halka güneş tutulması ufuk çizgisi; alt yarıda simsiyah obsidyen şerit içinde içten yanan 3 büyük mermi küresi ve kenardan parlayan yanmış ahşap satın alma butonları (tüm orijinal mermi isimleri ve açıklamaları aynen korunur).

![Duraklatma ve Mermi Dükkanı](images/04_duraklatma_ve_mermi_dukkani.jpg)

---

### 2.5 3D Yükseltmeler Podyumu & Özel Yetenekler (`UpgradesMain`)
- Tepeden vuran tam güneş tutulması ışık sütunu altında, çatlaklarından beyaz-altın akkor sızan 3B kütük podyumları; solda 6 birlik dalı, sağda 4 kule dalı, altta 6 özel yetenek yuvası ve sağda dumanlı obsidyen istatistik/yükseltme kartı.

![3D Yükseltmeler Podyumu](images/05_yukseltmeler_3d_podyum.jpg)

---

### 2.6 Yetenekler Ekranı (`21×10`) & Detay Kartı
- Orijinal dikey ahşap duvar derin yanmış siyah sedir kalaslara dönüşür; açılan yetenek totemleri birbirine beyaz-altın ışık çatlaklarıyla bağlanır, açılmamış yetenekler sönmüş kül-karbon hâlinde bekler (tüm 21 orijinal yetenek adı ve etkisi aynen korunur).

![Yetenekler Ekranı](images/06_yetenekler_ve_detay.jpg)

---

### 2.7 Açılış, Orman Bilgesi Diyaloğu, Zafer & Yenilgi Ekranları
- Orijinal `splash.png` Ağaç Kralı ve köprü savaşı tam güneş tutulması altında yeniden yorumlanır; orijinal Orman Bilgesi yanmış kabuk, kızıl kor mantarları ve beyaz-altın gözlerle sinematik diyalog çerçevesinde sunulur.
- `Zafer` beyaz-altın elmas-halka tutulmasıyla, `Yenilgi` ise kızıl kor tutulması ve süzülen kırmızı küllerle ayrışır.

![Açılış, Orman Bilgesi, Zafer ve Yenilgi](images/07_acilis_bilge_zafer_yenilgi.jpg)

---

### 2.8 Tam Buton, Madalyon, Çubuk, Şalter, Köy Halkası, `T0 → T3` & İkon Tasarım Sistemi
- **Buton & Madalyon Durumları:** `Normal` (mat yanmış ağaç + ince gümüş-altın kenar), `Aktif` (kenar/köşe çatlakları beyaz-altın parlar + elmas-halka ışık patlaması; metin alanı daima temiz), `Basılı` (içe çökük sıcak kor halkası), `Kilitli` (soğuk sönmüş kül + koyu demir kilit), `Tehlike` (kızıl kor kenar çatlakları).
- **Çubuk & Şalterler:** Beyaz-altın yarık ilerleme çubuğu, kızıl vs beyaz-altın cephe çatışma çubuğu, sönmüş kül (`KAPALI`) <-> parlayan kara-güneş tutulması (`AÇIK`) şalterleri ve 3 köy kütüğü durumu (`Tarafsız`, `Oyuncu`, `Düşman`).
- **İkon & Evrim Seti:** `T0 → T3` içten yanma zırh evrimi ve oyunun 12 temel ikonu.

![Tam Buton İkon ve Efekt Sistemi](images/08_buton_ikon_efekt_sistemi.jpg)
