using System;
using System.Collections.Generic;
using FirstWoodWar.Ekol2.Contracts;
using UnityEngine;

namespace FirstWoodWar.Ekol2.Pods.Region3
{
    public readonly struct FwwRegion3EntityAnchor
    {
        public string Name { get; }
        public Vector3 Position { get; }
        public bool IsCastle { get; }

        public FwwRegion3EntityAnchor(string name, float x, float y, float z)
        {
            Name = name;
            Position = new Vector3(x, y, z);
            IsCastle = name != null && name.StartsWith("Castle", StringComparison.Ordinal);
        }
    }

    public sealed class FwwRegion3MapRecord
    {
        public string MapName { get; }
        public string LevelFile { get; }
        public int BuildIndex { get; }
        public int GameObjectCount { get; }
        public bool IsFjordSubRegion { get; }
        public Vector3 BoundsMin { get; }
        public Vector3 BoundsMax { get; }
        public Vector3 CameraAnchor { get; }
        public int VillageMainCount { get; }
        public int PathSwitcherCount { get; }
        public int WorkerTreeCount { get; }
        public int PathPointCount { get; }
        public int NativeWaterCount { get; }
        public FwwRegion3EntityAnchor[] VillagesAndSawmills { get; }
        public FwwRegion3EntityAnchor[] PathSwitchers { get; }

        public Vector3 BoundsCenter => (BoundsMin + BoundsMax) * 0.5f;
        public Vector3 BoundsSize => BoundsMax - BoundsMin;

        public float OuterEnvelopeRadius
        {
            get
            {
                Vector3 ext = BoundsSize * 0.5f;
                return Mathf.Sqrt(ext.x * ext.x + ext.z * ext.z) + 18f;
            }
        }

        public FwwRegion3MapRecord(
            string mapName, string levelFile, int buildIndex, int gameObjectCount, bool isFjordSubRegion,
            Vector3 boundsMin, Vector3 boundsMax, Vector3 cameraAnchor,
            int villageMainCount, int pathSwitcherCount, int workerTreeCount, int pathPointCount, int nativeWaterCount,
            FwwRegion3EntityAnchor[] villagesAndSawmills, FwwRegion3EntityAnchor[] pathSwitchers)
        {
            MapName = mapName; LevelFile = levelFile; BuildIndex = buildIndex;
            GameObjectCount = gameObjectCount; IsFjordSubRegion = isFjordSubRegion;
            BoundsMin = boundsMin; BoundsMax = boundsMax; CameraAnchor = cameraAnchor;
            VillageMainCount = villageMainCount; PathSwitcherCount = pathSwitcherCount;
            WorkerTreeCount = workerTreeCount; PathPointCount = pathPointCount; NativeWaterCount = nativeWaterCount;
            VillagesAndSawmills = villagesAndSawmills; PathSwitchers = pathSwitchers;
        }
    }

    [FirstWoodWar.Ekol2.Contracts.Ekol2Module("Pod_IIB", 16, 15)]
    public sealed class FwwRegion3GroundTruthTable : IEkol2PresentationModule
    {
        public const int IgnoreRaycastLayer = 2;
        public const float MaxWalkableCorridorLuminance = 0.18f;
        public const int Region3TotalMaps = 10;
        public const int Region3TotalVillageMain = 51;
        public const int Region3TotalPathSwitchers = 49;
        public const int Region3TotalWorkerTrees = 283;

        private static FwwRegion3EntityAnchor A(string name, float x, float y, float z) => new FwwRegion3EntityAnchor(name, x, y, z);

        private static readonly FwwRegion3MapRecord[] Maps = new FwwRegion3MapRecord[]
        {
            new FwwRegion3MapRecord("map16", "level23", 24, 936, false,
                new Vector3(-285.50f, -90.58f, -460.27f), new Vector3(334.02f, 90.00f, 278.75f), new Vector3(-101.15f, 40.88f, -118.73f),
                3, 2, 24, 69, 0,
                new[] { A("Village00-PathPoint43", 75.22f, 5.67f, -54.33f), A("Castle2", 233.15f, 28.63f, 56.19f), A("Castle1", -203.31f, 26.44f, -204.61f) },
                new[] { A("Switcher00-PathPoint13", 15.89f, 28.85f, -151.23f), A("Switcher01-PathPoint25", 77.57f, 28.33f, 64.76f) }),

            new FwwRegion3MapRecord("map17", "level24", 25, 1026, false,
                new Vector3(-281.91f, -144.64f, -430.03f), new Vector3(326.64f, 103.82f, 460.73f), new Vector3(-90.01f, 40.88f, -150.56f),
                5, 6, 32, 71, 0,
                new[] {
                    A("Village00-PathPoint49", -70.88f, 7.21f, -460.99f), A("Village01-PathPoint37", 51.80f, 7.18f, -436.34f),
                    A("Village02-PathPoint66", -29.30f, 0.31f, -352.32f), A("Castle2", 270.10f, 1.29f, 73.01f), A("Castle1", -137.07f, -1.37f, -222.58f)
                },
                new[] {
                    A("Switcher03-PathPoint25", -260.33f, 0.31f, -417.37f), A("Switcher02-PathPoint12", 20.33f, 0.31f, -385.73f),
                    A("Switcher05-PathPoint17", -73.82f, 0.31f, -403.04f), A("Switcher04-PathPoint19", -131.72f, 0.31f, -416.67f),
                    A("Switcher00-PathPoint01", 209.77f, 0.31f, -330.90f), A("Switcher01-PathPoint09", 102.05f, 0.49f, -369.37f)
                }),

            new FwwRegion3MapRecord("map18", "level25", 26, 1096, false,
                new Vector3(-472.12f, -74.84f, -420.32f), new Vector3(371.39f, 70.52f, 208.76f), new Vector3(-145.62f, 40.88f, -118.73f),
                6, 4, 31, 81, 0,
                new[] {
                    A("Village03-PathPoint64", -28.58f, 0.00f, -343.40f), A("Castle1", -218.99f, -1.51f, -210.94f),
                    A("Village01-PathPoint48", -105.84f, 6.64f, -411.77f), A("Village02-PathPoint17", -6.83f, 0.07f, -455.65f),
                    A("Castle2", 211.75f, 0.68f, 45.77f), A("Village00-PathPoint40", 71.20f, 10.07f, -381.80f)
                },
                new[] {
                    A("Switcher03-PathPoint31", -253.58f, 0.00f, -413.90f), A("Switcher01-PathPoint37", 138.99f, 0.00f, -367.51f),
                    A("Switcher02-PathPoint27", -197.91f, 0.00f, -426.40f), A("Switcher00-PathPoint01", 221.46f, 0.00f, -359.23f)
                }),

            new FwwRegion3MapRecord("map19", "level26", 27, 1212, false,
                new Vector3(-431.96f, -188.57f, -417.02f), new Vector3(311.85f, 99.75f, 208.76f), new Vector3(-101.15f, 47.30f, -106.20f),
                4, 6, 28, 87, 0,
                new[] {
                    A("Castle1", -224.44f, -1.51f, -179.62f), A("Castle2", 165.67f, 0.68f, 79.86f),
                    A("Village00-PathPoint42", 112.74f, 6.69f, -379.39f), A("Village01-PathPoint61", -137.29f, 7.16f, -426.31f)
                },
                new[] {
                    A("Switcher01-PathPoint07", 147.49f, 0.00f, -438.12f), A("Switcher00-PathPoint02", 208.04f, 0.00f, -393.66f),
                    A("Switcher05-PathPoint59", -109.24f, 0.00f, -418.94f), A("Switcher03-PathPoint34", -226.48f, 0.00f, -462.80f),
                    A("Switcher04-PathPoint29", -158.18f, 0.00f, -484.72f), A("Switcher02-PathPoint45", 79.13f, 0.00f, -382.61f)
                }),

            new FwwRegion3MapRecord("map20", "level27", 28, 1202, false,
                new Vector3(-437.22f, -109.10f, -418.11f), new Vector3(510.68f, 69.40f, 218.72f), new Vector3(-101.15f, 47.30f, -124.91f),
                5, 2, 41, 98, 0,
                new[] {
                    A("Castle2", 202.37f, 0.88f, 76.71f), A("Castle1", -215.08f, -1.22f, -210.60f),
                    A("Village02-PathPoint87", -119.85f, 6.59f, -372.22f), A("Village00-PathPoint12", 79.53f, 6.56f, -436.90f),
                    A("Village01-PathPoint51", -17.66f, 5.43f, -404.27f)
                },
                new[] { A("Switcher00-PathPoint01", 212.32f, 0.00f, -359.75f), A("Switcher01-PathPoint37", -256.93f, 0.00f, -447.29f) }),

            new FwwRegion3MapRecord("map21", "level28", 29, 1539, true,
                new Vector3(-395.60f, -134.55f, -346.81f), new Vector3(339.36f, 81.26f, 251.55f), new Vector3(-101.15f, 47.30f, -93.58f),
                5, 8, 28, 165, 0,
                new[] {
                    A("Castle2", 185.04f, 0.88f, 102.61f), A("Castle1", -235.83f, -1.43f, -188.22f),
                    A("Village02-PathPoint79", -30.43f, 0.00f, -314.91f), A("Village00-PathPoint38", 98.83f, 6.70f, -337.88f),
                    A("Village01-PathPoint54", -137.81f, 5.35f, -383.08f)
                },
                new[] {
                    A("Switcher05-PathPoint85", -122.27f, 0.00f, -329.92f), A("Switcher07-PathPoint73", 66.20f, 0.00f, -293.59f),
                    A("Switcher03-PathPoint11", 64.19f, 0.00f, -395.66f), A("Switcher02-PathPoint19", -93.96f, 0.00f, -425.80f),
                    A("Switcher06-PathPoint45", 7.27f, 0.00f, -356.51f), A("Switcher00-PathPoint01", 169.07f, 0.00f, -326.20f),
                    A("Switcher04-PathPoint47", -40.57f, 0.00f, -364.54f), A("Switcher01-PathPoint29", -256.45f, 0.00f, -404.98f)
                }),

            new FwwRegion3MapRecord("map22", "level29", 30, 1283, true,
                new Vector3(-517.67f, -86.51f, -303.73f), new Vector3(354.32f, 111.44f, 241.99f), new Vector3(-101.15f, 50.00f, -74.61f),
                3, 8, 30, 118, 0,
                new[] { A("Castle2", 196.85f, 0.88f, 122.30f), A("Village00-PathPoint48", -13.00f, 5.21f, -366.53f), A("Castle1", -258.39f, -1.43f, -193.59f) },
                new[] {
                    A("Switcher05-PathPoint57", -215.26f, 0.93f, -401.64f), A("Switcher07-PathPoint24", -121.21f, 0.93f, -303.99f),
                    A("Switcher02-PathPoint11", 105.35f, 0.93f, -263.43f), A("Switcher03-PathPoint13", 58.44f, 0.93f, -271.33f),
                    A("Switcher04-PathPoint34", -273.43f, 0.00f, -376.08f), A("Switcher01-PathPoint38", 188.64f, 0.93f, -323.71f),
                    A("Switcher00-PathPoint01", 231.33f, 0.00f, -279.09f), A("Switcher06-PathPoint27", -174.01f, 0.93f, -314.15f)
                }),

            new FwwRegion3MapRecord("map23", "level30", 31, 2178, true,
                new Vector3(-371.90f, -50.51f, -303.08f), new Vector3(325.40f, 64.09f, 248.82f), new Vector3(-101.15f, 50.00f, -125.38f),
                6, 2, 30, 99, 0,
                new[] {
                    A("Castle2", 189.20f, 0.88f, 143.48f), A("Village04-PathPoint67", 73.50f, 0.00f, -35.47f),
                    A("Village00-PathPoint44", 123.04f, 6.06f, -29.95f), A("Village02-PathPoint28", 187.83f, 0.00f, -313.22f),
                    A("Village01-PathPoint57", 123.31f, 6.04f, -313.91f), A("Castle1", -232.36f, -1.43f, -148.02f)
                },
                new[] { A("Switcher00-PathPoint01", 120.96f, 0.00f, 66.87f), A("Switcher01-PathPoint36", 124.74f, 0.00f, -370.71f) }),

            new FwwRegion3MapRecord("map24", "level31", 32, 2164, true,
                new Vector3(-295.65f, -217.14f, -249.87f), new Vector3(332.32f, 164.58f, 355.74f), new Vector3(-268.81f, 50.00f, 227.76f),
                7, 6, 28, 121, 0,
                new[] {
                    A("Village04-PathPoint75", -79.23f, 0.00f, -18.34f), A("Castle1", -212.11f, -1.43f, -117.92f),
                    A("Village00-PathPoint14", -46.27f, 5.00f, 41.94f), A("Village03-PathPoint88", 122.86f, 2.06f, 23.62f),
                    A("Village01-PathPoint51", 88.61f, 5.57f, -48.72f), A("Castle2", 218.02f, 0.88f, 175.92f),
                    A("Village02-PathPoint82", 22.77f, 0.00f, -0.92f)
                },
                new[] {
                    A("Switcher03-PathPoint30", 267.37f, 0.00f, 38.43f), A("Switcher05-PathPoint74", -96.61f, 0.93f, -29.42f),
                    A("Switcher02-PathPoint90", 144.86f, 0.93f, 17.64f), A("Switcher00-PathPoint01", -215.91f, 0.00f, -54.43f),
                    A("Switcher01-PathPoint06", -170.99f, 0.00f, -42.99f), A("Switcher04-PathPoint27", 221.09f, 0.93f, 30.20f)
                }),

            new FwwRegion3MapRecord("map25", "level32", 33, 2242, true,
                new Vector3(-397.93f, -70.03f, -399.47f), new Vector3(448.60f, 101.76f, 374.69f), new Vector3(-268.81f, 50.00f, 227.76f),
                7, 5, 11, 95, 2,
                new[] {
                    A("Village01-PathPoint09", -132.17f, 0.30f, -26.08f), A("Village04-PathPoint112", 158.92f, 0.30f, 33.00f),
                    A("Village02-PathPoint68", 1.87f, 0.30f, -43.75f), A("Village00-PathPoint101", 117.74f, 0.30f, -7.27f),
                    A("Village03-PathPoint46", -75.72f, 0.30f, -41.15f), A("Castle1", 62.47f, -1.26f, -37.70f), A("Castle2", 74.91f, 0.88f, 390.87f)
                },
                new[] {
                    A("Switcher02-PathPoint54", -2.50f, 0.50f, 27.08f), A("Switcher00-PathPoint02", 9.11f, 0.00f, 60.72f),
                    A("Switcher01-PathPoint04", -31.99f, 0.00f, 32.66f), A("Switcher03-PathPoint76", 29.84f, 0.50f, 30.32f),
                    A("Switcher04-PathPoint96", 79.86f, 0.26f, 40.96f)
                })
        };

        public static IReadOnlyList<FwwRegion3MapRecord> AllMaps => Maps;
        public string ModuleName => "Pod_IIB.Region3GroundTruthTable(Maps16To25)";

        public void InitializeReadOnly()
        {
            FwwRegion3MapRecord active = ResolveActiveSceneRecord();
            if (active != null) VerifySceneReadOnlyCounts(active);
        }

        public static FwwRegion3MapRecord TryGetByMapOrLevel(string nameOrLevel)
        {
            if (string.IsNullOrEmpty(nameOrLevel)) return null;
            for (int i = 0; i < Maps.Length; i++)
            {
                if (string.Equals(Maps[i].MapName, nameOrLevel, StringComparison.OrdinalIgnoreCase) ||
                    string.Equals(Maps[i].LevelFile, nameOrLevel, StringComparison.OrdinalIgnoreCase)) return Maps[i];
            }
            return null;
        }

        public static FwwRegion3MapRecord TryGetByBuildIndex(int buildIndex)
        {
            for (int i = 0; i < Maps.Length; i++)
            {
                if (Maps[i].BuildIndex == buildIndex) return Maps[i];
            }
            return null;
        }

        public static FwwRegion3MapRecord ResolveActiveSceneRecord()
        {
#if UNITY_6000_0_OR_NEWER
            var scene = UnityEngine.SceneManagement.SceneManager.GetActiveScene();
            return TryGetByBuildIndex(scene.buildIndex) ?? TryGetByMapOrLevel(scene.name);
#else
            return TryGetByBuildIndex(Application.loadedLevel) ?? TryGetByMapOrLevel(Application.loadedLevelName);
#endif
        }

        public static float ComputeLuminance(Color c) => 0.2126f * c.r + 0.7152f * c.g + 0.0722f * c.b;

        public static Color ClampCorridorLuminance(Color color, float ceiling = MaxWalkableCorridorLuminance)
        {
            float lum = ComputeLuminance(color);
            if (lum <= ceiling || lum <= 0.0001f) return color;
            float s = ceiling / lum;
            return new Color(color.r * s, color.g * s, color.b * s, color.a);
        }

        private static void VerifySceneReadOnlyCounts(FwwRegion3MapRecord expected)
        {
#if UNITY_6000_0_OR_NEWER
            int villages = UnityEngine.Object.FindObjectsByType<VillageMain>(FindObjectsSortMode.None).Length;
            int switchers = UnityEngine.Object.FindObjectsByType<PathSwitcher>(FindObjectsSortMode.None).Length;
            int trees = UnityEngine.Object.FindObjectsByType<WorkerTree>(FindObjectsSortMode.None).Length;
#else
            int villages = UnityEngine.Object.FindObjectsOfType(typeof(VillageMain)).Length;
            int switchers = UnityEngine.Object.FindObjectsOfType(typeof(PathSwitcher)).Length;
            int trees = UnityEngine.Object.FindObjectsOfType(typeof(WorkerTree)).Length;
#endif
            if (villages != expected.VillageMainCount || switchers != expected.PathSwitcherCount || trees != expected.WorkerTreeCount)
            {
                Debug.LogWarning(string.Format("[Pod_IIB][GroundTruth] {0} OBB=({1},{2},{3}) Scene=({4},{5},{6})",
                    expected.MapName, expected.VillageMainCount, expected.PathSwitcherCount, expected.WorkerTreeCount,
                    villages, switchers, trees));
            }
        }
    }
}
