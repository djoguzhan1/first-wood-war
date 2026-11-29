using System;
using System.Collections.Generic;
using FirstWoodWar.Ekol2.Contracts;
using UnityEngine;

namespace FirstWoodWar.Ekol2.Pods.UrushiUi
{
    /// <summary>
    /// KOLTUK 39 — 58 UI Prefab Yolu, 29 Pencere (Windows.Type), 6 Danışman Çerçevesi (HeroWindows)
    /// ve 21 Yetenek (Skills.cs, maks 630 puan) Maki-e / Kintsugi Kök-Takımyıldız Sunum Yöneticisi.
    /// OBB Ground Truth: MapItemConfig = 36 kayıt, AchievementConfigItem = 125 kayıt (111 puan, 400 altın, 6560 mücevher).
    /// PlayerResources değerlerine %100 salt-okunur bağlanır; hiçbir ekonomi mutasyonu yapmaz.
    /// </summary>
    [FirstWoodWar.Ekol2.Contracts.Ekol2Module("Pod_IIIC", 39, 61)]
    public sealed class FwwUrushi29Windows6Advisors21Skills : MonoBehaviour, IEkol2PresentationModule
    {
        public readonly struct ReadOnlyEconomySnapshot
        {
            public readonly int Wood;
            public readonly int WoodMax;
            public readonly int Mana;
            public readonly int ManaMax;
            public readonly int Gold;
            public readonly int Gems;
            public readonly int PlayerLevel;
            public readonly int AvailableSkillPoints;
            public readonly int AllocatedSkillPoints;

            public ReadOnlyEconomySnapshot(
                int wood, int woodMax, int mana, int manaMax,
                int gold, int gems, int playerLevel, int availablePts, int allocatedPts)
            {
                Wood = wood;
                WoodMax = woodMax;
                Mana = mana;
                ManaMax = manaMax;
                Gold = gold;
                Gems = gems;
                PlayerLevel = playerLevel;
                AvailableSkillPoints = availablePts;
                AllocatedSkillPoints = allocatedPts;
            }
        }

        public readonly struct AdvisorFrameDescriptor
        {
            public readonly Windows.Type WindowType;
            public readonly HeroWindows.Event Cadence;
            public readonly string AdvisorRoleTitle;
            public readonly Color LacquerCrestTint;

            public AdvisorFrameDescriptor(Windows.Type type, HeroWindows.Event cadence, string title, Color tint)
            {
                WindowType = type;
                Cadence = cadence;
                AdvisorRoleTitle = title;
                LacquerCrestTint = tint;
            }
        }

        public const int TotalUiPrefabPathsCount = 58;
        public const int TotalWindowsTypeCount = 29;
        public const int TotalAdvisorFramesCount = 6;
        public const int TotalSkillsCount = 21;
        public const int MaxStepsPerSkill = 10;
        public const int MaxPointsPerSkill = 30; // 1+1+2+2+3+3+4+4+5+5 = 30
        public const int MaxTotalSkillPoints = 630; // 21 * 30 = 630

        // OBB_CONFIG_STATS_GROUND_TRUTH.json doğrulanmış sabitleri
        public const int ObbMapItemConfigCount = 36;          // Maps (0) + Map1..Map35 (1..35)
        public const int ObbAchievementConfigItemCount = 125; // 112 aktif + 6 ayırıcı + 7 başlık
        public const int ObbAchievementBonusSkillPoints = 111;
        public const int ObbHeroMapDependenciesCount = 23;

        private static readonly Color KintsugiGoldVeinColor = new Color(0.992f, 0.847f, 0.443f, 1.0f);
        private static readonly Color MakieActiveAmberColor = new Color(0.945f, 0.875f, 0.647f, 1.0f);
        private static readonly Color CharredRootDormantColor = new Color(0.380f, 0.325f, 0.275f, 0.88f);
        private static readonly Color UrushiModalLacquerColor = new Color(0.067f, 0.051f, 0.039f, 0.96f);

        // mainData ikilisinden çıkarılan tam 58 prefabs/ui/* yolu
        public static readonly string[] Canonical58UiPrefabPaths = new string[TotalUiPrefabPathsCount]
        {
            "prefabs/ui/achievementitem",
            "prefabs/ui/achievementitembig",
            "prefabs/ui/achievementitemheader",
            "prefabs/ui/achievementtable",
            "prefabs/ui/editor/achievementitem",
            "prefabs/ui/saveslot",
            "prefabs/ui/skillsupgradecompleted",
            "prefabs/ui/skillsupgradeview",
            "prefabs/ui/unitsicons/tower",
            "prefabs/ui/unitsicons/unit",
            "prefabs/ui/upgrades/button",
            "prefabs/ui/upgrades/buyeffect",
            "prefabs/ui/upgrades/menubranch",
            "prefabs/ui/upgrades/specialitem",
            "prefabs/ui/upgrades/specialitemshop",
            "prefabs/ui/upgrades/unitplatform",
            "prefabs/ui/upgrades/upgradesplatformtower",
            "prefabs/ui/upgrades/upgradesplatformunit",
            "prefabs/ui/upgradesbranchseparator",
            "prefabs/ui/upgradesbranchtitle",
            "prefabs/ui/upgradesitem",
            "prefabs/ui/upgradesitemconnector",
            "prefabs/ui/upgradeswindow",
            "prefabs/ui/windows/achievement",
            "prefabs/ui/windows/bulletsshop",
            "prefabs/ui/windows/buttons/green",
            "prefabs/ui/windows/buttons/greenconfirm",
            "prefabs/ui/windows/buttons/red",
            "prefabs/ui/windows/defeat",
            "prefabs/ui/windows/earnednuts",
            "prefabs/ui/windows/herofreenuts",
            "prefabs/ui/windows/heromap",
            "prefabs/ui/windows/herosales",
            "prefabs/ui/windows/herosalesunit",
            "prefabs/ui/windows/heroskills",
            "prefabs/ui/windows/heroupgrades",
            "prefabs/ui/windows/language",
            "prefabs/ui/windows/levelachievements",
            "prefabs/ui/windows/levelschooser",
            "prefabs/ui/windows/messagebox",
            "prefabs/ui/windows/messageboxtimed",
            "prefabs/ui/windows/multiplayermatching",
            "prefabs/ui/windows/multiplayerscores",
            "prefabs/ui/windows/multiplayerscoresitem",
            "prefabs/ui/windows/multiplayervoice",
            "prefabs/ui/windows/savedgames",
            "prefabs/ui/windows/settings",
            "prefabs/ui/windows/shop",
            "prefabs/ui/windows/shopexp",
            "prefabs/ui/windows/tutorial",
            "prefabs/ui/windows/tutoriallevel2",
            "prefabs/ui/windows/tutoriallevel3",
            "prefabs/ui/windows/upgradesspecialitem",
            "prefabs/ui/windows/upgradesspecialitems",
            "prefabs/ui/windows/upgradesunit",
            "prefabs/ui/windows/waiting",
            "prefabs/ui/windows/waitingcancel",
            "prefabs/ui/windows/win"
        };

        // Windows.Type altındaki 29 pencerenin tamamı (0..28)
        public static readonly Windows.Type[] All29WindowTypes = new Windows.Type[TotalWindowsTypeCount]
        {
            Windows.Type.MessageBox, Windows.Type.Shop, Windows.Type.LevelsChooser,
            Windows.Type.Settings, Windows.Type.Win, Windows.Type.Defeat,
            Windows.Type.LevelAchievements, Windows.Type.HeroSkills, Windows.Type.HeroUpgrades,
            Windows.Type.HeroFreeNuts, Windows.Type.Language, Windows.Type.Achievement,
            Windows.Type.MessageBoxTimed, Windows.Type.Tutorial, Windows.Type.TutorialLevel2,
            Windows.Type.HeroMap, Windows.Type.Waiting, Windows.Type.SavedGames,
            Windows.Type.UpgradesUnit, Windows.Type.UpgradesSpecialItem, Windows.Type.MultiplayerMatching,
            Windows.Type.WaitingCancel, Windows.Type.ShopExp, Windows.Type.HeroSales,
            Windows.Type.EarnedNuts, Windows.Type.UpgradesSpecialItems, Windows.Type.HeroSalesUnit,
            Windows.Type.MultiplayerScores, Windows.Type.TutorialLevel3
        };

        // HeroWindows altındaki 6 danışman çerçevesi
        public static readonly AdvisorFrameDescriptor[] SixAdvisorFrames = new AdvisorFrameDescriptor[TotalAdvisorFramesCount]
        {
            new AdvisorFrameDescriptor(Windows.Type.HeroSkills, HeroWindows.Event.EveryDay, "Kintsugi Master of Roots", new Color(0.88f, 0.72f, 0.32f, 1f)),
            new AdvisorFrameDescriptor(Windows.Type.HeroUpgrades, HeroWindows.Event.EveryDay, "Grand Timber Armorer", new Color(0.78f, 0.56f, 0.28f, 1f)),
            new AdvisorFrameDescriptor(Windows.Type.HeroFreeNuts, HeroWindows.Event.EveryDay, "Acorn Treasury Steward", new Color(0.84f, 0.68f, 0.30f, 1f)),
            new AdvisorFrameDescriptor(Windows.Type.HeroMap, HeroWindows.Event.Always, "Imperial Cartographer", new Color(0.68f, 0.76f, 0.52f, 1f)),
            new AdvisorFrameDescriptor(Windows.Type.HeroSales, HeroWindows.Event.EveryDay, "Caravan Guild Envoy", new Color(0.86f, 0.48f, 0.32f, 1f)),
            new AdvisorFrameDescriptor(Windows.Type.HeroSalesUnit, HeroWindows.Event.EveryDay, "Mercenary Banner Lord", new Color(0.80f, 0.42f, 0.34f, 1f))
        };

        // Skills.cs içindeki tam 21 yetenek anahtarı (units.cost .. workers.attack.damage)
        public static readonly string[] All21SkillKeys = new string[TotalSkillsCount]
        {
            "units.cost", "units.upgrade.cost", "units.health.lifes",
            "units.damage.range", "units.movement.speed", "units.attack.range",
            "units.movement.slowSpeed", "units.special.value", "units.special.chance",
            "towers.cost", "towers.upgrade.cost", "towers.health.lifes",
            "towers.attack.range", "towers.damage.range",
            "trebuchet.reload.time", "trebuchet.fire.destroyRadius", "trebuchet.fire.speed", "trebuchet.fire.damage",
            "resources.woodMax", "workers.movement.speed", "workers.attack.damage"
        };

        private readonly HashSet<string> _uiPrefabLookup = new HashSet<string>(Canonical58UiPrefabPaths, StringComparer.OrdinalIgnoreCase);
        private readonly Dictionary<Windows.Type, string> _windowResourcePaths = new Dictionary<Windows.Type, string>(TotalWindowsTypeCount);
        private UILabel _constellationSummaryLabel;

        public string ModuleName => "Pod_IIIC_Seat39_Urushi29Windows6Advisors21Skills";
        public ReadOnlyEconomySnapshot LatestEconomySnapshot { get; private set; }

        public void InitializeReadOnly()
        {
            BuildWindowResourceMap();
            LatestEconomySnapshot = CaptureReadOnlyEconomySnapshot();
            StyleActiveWindowsAndAdvisors();
            Refresh21SkillConstellationPresentation();
        }

        private void Start() => InitializeReadOnly();

        private void LateUpdate()
        {
            LatestEconomySnapshot = CaptureReadOnlyEconomySnapshot();
            Refresh21SkillConstellationPresentation();
        }

        public bool IsValidUiPrefabPath(string resourcePath)
        {
            return !string.IsNullOrEmpty(resourcePath) && _uiPrefabLookup.Contains(resourcePath.Replace('\\', '/'));
        }

        public string ResolveWindowPrefabPath(Windows.Type type)
        {
            if (_windowResourcePaths.Count == 0) BuildWindowResourceMap();
            return _windowResourcePaths.TryGetValue(type, out string path) ? path : "Prefabs/UI/Windows/" + type;
        }

        public static int ComputeCumulativePointsForStep(int clampedStep)
        {
            int step = Mathf.Clamp(clampedStep, 0, MaxStepsPerSkill);
            int sum = 0;
            for (int s = 1; s <= step; s++)
            {
                sum += (s % 2 != 0) ? ((s + 1) / 2) : (s / 2);
            }
            return sum;
        }

        public static int ComputeTotalAllocatedPointsReadOnly()
        {
            int total = 0;
            for (int i = 0; i < All21SkillKeys.Length; i++)
            {
                int step = Mathf.Clamp(PlayerPrefsExt.GetInt(All21SkillKeys[i] + ".currentValue", 0), 0, MaxStepsPerSkill);
                total += ComputeCumulativePointsForStep(step);
            }
            return Mathf.Clamp(total, 0, MaxTotalSkillPoints);
        }

        public static ReadOnlyEconomySnapshot CaptureReadOnlyEconomySnapshot()
        {
            int wood = 0, woodMax = 0, mana = 0, manaMax = 0, gold = 0, gems = 0, level = 0;
            PlayerResources shared = PlayerInfo.resources;
            if (shared != null && shared.inited())
            {
                wood = shared.wood;
                woodMax = shared.woodMax;
                mana = shared.mana;
                manaMax = shared.manaMax;
                gold = shared.gold;
                gems = shared.gems;
                level = shared.level;
            }
            else
            {
                wood = PlayerPrefsExt.GetInt("ResourcesWood", 0);
                gold = PlayerPrefsExt.GetInt("ResourcesGold", 0);
                gems = PlayerPrefsExt.GetInt("ResourcesGems", 0);
                mana = PlayerPrefsExt.GetInt("ResourcesMana", 0);
                level = PlayerPrefsExt.GetInt("ResourcesLevel", 0);
            }

            int availablePts = PlayerPrefsExt.GetIntSecure("PlayerLevelPoints", 0);
            int allocatedPts = ComputeTotalAllocatedPointsReadOnly();
            return new ReadOnlyEconomySnapshot(wood, woodMax, mana, manaMax, gold, gems, level, availablePts, allocatedPts);
        }

        public void StyleActiveWindowsAndAdvisors()
        {
            UnityEngine.Object[] windows = UnityEngine.Object.FindObjectsOfType(typeof(Window));
            for (int i = 0; i < windows.Length; i++)
            {
                Window win = windows[i] as Window;
                if (win == null) continue;
                if (win.mainSprite != null) win.mainSprite.color = UrushiModalLacquerColor;
                if (win.headerTextLabel != null)
                {
                    win.headerTextLabel.color = KintsugiGoldVeinColor;
                    win.headerTextLabel.effectStyle = UILabel.Effect.Outline;
                    win.headerTextLabel.effectColor = FwwUrushi20x9SafeAreaAndZeroVoidCamera.UrushiOutlineInkColor;
                }
                if (win.contentTextLabel != null)
                {
                    win.contentTextLabel.color = FwwUrushi20x9SafeAreaAndZeroVoidCamera.MakieIvoryTextColor;
                }
            }

            UnityEngine.Object[] advisors = UnityEngine.Object.FindObjectsOfType(typeof(HeroWindows));
            for (int i = 0; i < advisors.Length; i++)
            {
                HeroWindows hw = advisors[i] as HeroWindows;
                if (hw == null || hw.window == null) continue;
                for (int a = 0; a < SixAdvisorFrames.Length; a++)
                {
                    if (SixAdvisorFrames[a].WindowType == hw.windowType && hw.window.icon != null)
                    {
                        hw.window.icon.color = SixAdvisorFrames[a].LacquerCrestTint;
                        break;
                    }
                }
            }
        }

        public void Refresh21SkillConstellationPresentation()
        {
            UnityEngine.Object[] items = UnityEngine.Object.FindObjectsOfType(typeof(SkillItem));
            for (int i = 0; i < items.Length; i++)
            {
                SkillItem item = items[i] as SkillItem;
                if (item == null || string.IsNullOrEmpty(item.key)) continue;

                int step = Mathf.Clamp(PlayerPrefsExt.GetInt(item.key + ".currentValue", 0), 0, MaxStepsPerSkill);
                float ratio = (float)step / MaxStepsPerSkill;
                Color nodeColor = step >= MaxStepsPerSkill
                    ? KintsugiGoldVeinColor
                    : (step > 0 ? Color.Lerp(MakieActiveAmberColor, KintsugiGoldVeinColor, ratio) : CharredRootDormantColor);

                if (item.backAll != null) item.backAll.color = UrushiModalLacquerColor;
                if (item.iconSprite != null)
                {
                    item.iconSprite.fillAmount = ratio;
                    item.iconSprite.color = nodeColor;
                }
                if (item.headerLabel != null) item.headerLabel.color = nodeColor;
                if (item.descrLabel != null) item.descrLabel.color = FwwUrushi20x9SafeAreaAndZeroVoidCamera.MakieIvoryTextColor;
                if (item.progressLabel != null) item.progressLabel.color = KintsugiGoldVeinColor;

                // Takımyıldız kök açısı: 4 ana dal üzerinde radyal altın damar vurgu
                int branchIdx = ResolveSkillBranchIndex(item.key);
                if (item.progressSprite != null)
                {
                    item.progressSprite.color = branchIdx == 0 ? KintsugiGoldVeinColor : MakieActiveAmberColor;
                }
            }

            if (_constellationSummaryLabel != null)
            {
                ReadOnlyEconomySnapshot snap = LatestEconomySnapshot;
                _constellationSummaryLabel.text = string.Format(
                    "Kintsugi {0}/{1} | Gold:{2} Gems:{3}",
                    snap.AllocatedSkillPoints, MaxTotalSkillPoints, snap.Gold, snap.Gems);
            }
        }

        public void BindConstellationSummaryLabel(UILabel summaryLabel)
        {
            _constellationSummaryLabel = summaryLabel;
            if (_constellationSummaryLabel != null)
            {
                _constellationSummaryLabel.color = KintsugiGoldVeinColor;
                _constellationSummaryLabel.effectStyle = UILabel.Effect.Outline;
                _constellationSummaryLabel.effectColor = FwwUrushi20x9SafeAreaAndZeroVoidCamera.UrushiOutlineInkColor;
            }
        }

        private void BuildWindowResourceMap()
        {
            _windowResourcePaths.Clear();
            for (int i = 0; i < All29WindowTypes.Length; i++)
            {
                Windows.Type t = All29WindowTypes[i];
                _windowResourcePaths[t] = "Prefabs/UI/Windows/" + t.ToString();
            }
        }

        private static int ResolveSkillBranchIndex(string key)
        {
            if (key.StartsWith("units.", StringComparison.Ordinal)) return 0;
            if (key.StartsWith("towers.", StringComparison.Ordinal)) return 1;
            if (key.StartsWith("trebuchet.", StringComparison.Ordinal)) return 2;
            return 3; // resources.woodMax & workers.*
        }
    }
}
