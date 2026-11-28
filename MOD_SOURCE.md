# First Wood War — Mod Kaynak Pipeline (Türkçe)

**Tarih:** 2026-08-15  
**Taban APK:** `FirstWoodWar_2.4_phone.apk` (telefon pull, vanilla `.bak` DLL)  
**Cihaz:** `3GKUN24517G01082`

## Özet

Bu mod artık **ham bayt yaması değil**, okunabilir patch tanımları + **Mono.Cecil** ile method body değiştirme kullanır.

| Özellik | Açıklama |
|---------|----------|
| Meta fındık (mağaza) | Sınırsız — `PlayerInfo.resources` havuzu |
| Maç odunu | Vanilla — `spent` overload 0 dokunulmadı |
| Bot / AI | Vanilla — `ComputerBot*` değişmedi |
| Tutorial asker | `Awake` başlangıç bakiyesi + `canBuy` zinciri çalışır |

## Dizin yapısı

```
apk_analysis_temp/first-wood-war/
├── build_mod.py                 ← TEK GİRİŞ NOKTASI (build + kurulum)
├── mod_src/
│   ├── vanilla/                 ← APK .bak DLL kopyası
│   ├── decompiled/              ← ilspycmd C# çıktısı (referans)
│   └── patches/
│       ├── PlayerInfo.Awake.patch.json          ← Cecil yama tanımı
│       ├── PlayerInfo.Awake.patch.cs            ← okunabilir C# referans
│       ├── PlayerResources.spent_overload1.patch.json
│       └── PlayerResources.spent_overload1.patch.cs
├── tools/
│   ├── ModPatcher/              ← C# Cecil patcher (dotnet build)
│   ├── dotnet8sdk/              ← taşınabilir .NET 8 SDK
│   ├── dotnet8/                 ← taşınabilir .NET 8 runtime
│   └── ilspycmd_9.1.0.7988/     ← decompiler
└── _build/                      ← üretilen DLL / ara APK
```

## Değişen dosyalar (oyun mantığı)

### 1. `PlayerInfo.Awake` (patch: `mod_src/patches/PlayerInfo.Awake.patch.json`)

**Vanilla:**
```csharp
resources = new PlayerResources();
resources.start();
```

**Mod:**
```csharp
resources = new PlayerResources();
resources.set_wood(0x7FFFFFFF);  // meta fındık = __wood
```

**Neden:** Tutorial `UpgradesPlatformUnit.canBuy` → `PlayerInfo.resources.canSpent` bakiyesine bakar. `spent2` harcamayı atlasa bile bakiye 0 ise asker spawn olmaz.

### 2. `PlayerResources.spent(PlayerResources)` — overload 1

**Vanilla:** wood/gold/mana düşer.

**Mod (prefix):**
```csharp
if (this == PlayerInfo.resources) return;
// ... vanilla gövde
```

**Neden:** Mağaza/meta harcaması bu overload üzerinden. Maç havuzu `spent(int, ResourceType)` = overload 0 → **dokunulmadı**.

### Dokunulmayanlar

- `Players.initPlayer` (pool merge)
- `ComputerBot*` tüm metodlar
- `PlayerResources.canSpent` (global)
- `MenuPoints.isNextLevel`
- `ShopMain.buy*`
- `PlayerResources.spent` overload 0 (maç odunu)

## Yeniden derleme

```powershell
cd c:\Users\salat\Downloads\sohbet\apk_analysis_temp\first-wood-war
python build_mod.py
```

| Bayrak | Anlam |
|--------|-------|
| `--dll-only` | Yalnızca patched DLL üret |
| `--decompile` | Vanilla C# kaynaklarını `mod_src/decompiled/` altına dök |
| `--no-install` | APK imzala ama adb kurma |

Script sırası: yedek al → `.bak` çıkar → patch JSON uygula → doğrula → APK repack → imzala → `adb install -r` + `pm clear`.

## Patch düzenleme

1. `mod_src/patches/*.patch.cs` dosyasında mantığı C# olarak yazın (referans).
2. Aynı mantığı `*.patch.json` içinde IL op listesi olarak güncelleyin.
3. `tools/ModPatcher/Program.cs` yeni IL op kodları gerektiriyorsa genişletin.
4. `python build_mod.py --dll-only` ile test edin.

Desteklenen JSON `op` değerleri: `ldarg.0`, `dup`, `ret`, `ldc.i4`, `newobj`, `callvirt`, `stsfld`, `ldsfld`, `beq.s`, `br.s`.

## Neden tam C# recompile yok?

`Assembly-UnityScript.dll` UnityScript (Boo) derlemesidir; Unity 4.x toolchain ve tüm referanslar olmadan `csc` ile yeniden derlemek pratik değildir. **Mono.Cecil ile method body replacement** endüstri standardıdır; patch tanımları okunabilir JSON/C# referans dosyalarında tutulur — ham hex offset yok.

## Eski scriptler

`apply_findik_phone.py`, `_apply_findik_*`, `patch_all_mod.py` → **DEPRECATED**. `build_mod.py` kullanın.

## Son build

| | |
|--|--|
| Script | `build_mod.py` |
| Yedek | `archive/FirstWoodWar_2.4_phone_pre_mod_20260815_030418.apk` |
| SHA-256 | `0A07A7F67F932F704EBB19726C8B1FFE259AD4A6D54EFEF29DEF6FD51D1657FD` |
| Kurulum | `adb install -r` → Success (`3GKUN24517G01082`) |

## Doğrulama checklist

- [ ] Oyun açılıyor (loading takılması yok)
- [ ] Tutorial askerler geliyor
- [ ] Mağazada fındık sınırsız
- [ ] Maçta odun harcaması normal
- [ ] Bot ekonomisi vanilla (mavi taraf hileli değil)
