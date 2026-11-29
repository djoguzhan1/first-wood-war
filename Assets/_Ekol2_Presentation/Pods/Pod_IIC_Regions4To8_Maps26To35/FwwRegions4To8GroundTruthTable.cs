using System;
using System.Collections.Generic;
using FirstWoodWar.Ekol2.Contracts;
using UnityEngine;

namespace FirstWoodWar.Ekol2.Pods.Regions4To8
{
    public readonly struct FwwEntityAnchor
    {
        public readonly string Name;
        public readonly string ClassName;
        public readonly Vector3 Position;

        public FwwEntityAnchor(string name, float x, float y, float z, string className = "")
        {
            Name = name;
            ClassName = className;
            Position = new Vector3(x, y, z);
        }
    }

    public sealed class FwwMapGroundTruthRecord
    {
        public string SceneName { get; }
        public int BuildIndex { get; }
        public string LevelFile { get; }
        public int RegionNumber { get; }
        public string BiomeKey { get; }
        public int GameObjectCount { get; }
        public int WorkerTreesCount { get; }
        public Vector3 WorldBoundsMin { get; }
        public Vector3 WorldBoundsMax { get; }
        public Vector3 EntityBoundsMin { get; }
        public Vector3 EntityBoundsMax { get; }
        public Vector3 TrebuchetPlace { get; }
        public FwwEntityAnchor[] VillagesAndSawmills { get; }
        public FwwEntityAnchor[] PathSwitchers { get; }
        public FwwEntityAnchor[] NeutralMechanics { get; }
        public Vector3 WorldSpan => WorldBoundsMax - WorldBoundsMin;

        public FwwMapGroundTruthRecord(
            string sceneName, int buildIndex, string levelFile, int regionNumber, string biomeKey,
            int gameObjectCount, int workerTreesCount, Vector3 worldBoundsMin, Vector3 worldBoundsMax,
            Vector3 entityBoundsMin, Vector3 entityBoundsMax, Vector3 trebuchetPlace,
            FwwEntityAnchor[] villages, FwwEntityAnchor[] switchers, FwwEntityAnchor[] neutrals)
        {
            SceneName = sceneName; BuildIndex = buildIndex; LevelFile = levelFile;
            RegionNumber = regionNumber; BiomeKey = biomeKey; GameObjectCount = gameObjectCount;
            WorkerTreesCount = workerTreesCount; WorldBoundsMin = worldBoundsMin; WorldBoundsMax = worldBoundsMax;
            EntityBoundsMin = entityBoundsMin; EntityBoundsMax = entityBoundsMax; TrebuchetPlace = trebuchetPlace;
            VillagesAndSawmills = villages; PathSwitchers = switchers; NeutralMechanics = neutrals;
        }
    }

    [FirstWoodWar.Ekol2.Contracts.Ekol2Module("Pod_IIC", 28, 30)]
    public sealed class FwwRegions4To8GroundTruthTable : IEkol2PresentationModule
    {
        private static readonly Dictionary<string, FwwMapGroundTruthRecord> ByScene = new Dictionary<string, FwwMapGroundTruthRecord>(StringComparer.OrdinalIgnoreCase);

        private static readonly FwwMapGroundTruthRecord[] MapsArray = new FwwMapGroundTruthRecord[]
        {
            new FwwMapGroundTruthRecord(
                "map26", 34, "level33", 4, "CaramelizedAmberCanyon", 1452, 36,
                new Vector3(-717.74f, -35.66f, -332.18f), new Vector3(309.67f, 114.09f, 384.54f), new Vector3(-411.67f, -116.64f, -431.38f), new Vector3(381.02f, 88.66f, 198.87f), new Vector3(-1.17f, 0.3f, 9.67f),
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("Castle1", -217.5f, -1.43f, -153.23f), new FwwEntityAnchor("Village04-PathPoint34", -53.88f, 0.3f, -29.84f), new FwwEntityAnchor("Village02-PathPoint74", 199.68f, 6.51f, -32.34f),
                    new FwwEntityAnchor("Village00-PathPoint06", -142.69f, 6.74f, -2.83f), new FwwEntityAnchor("Village01-PathPoint56", -126.12f, 6.47f, -92.79f), new FwwEntityAnchor("Castle2", 197.63f, 0.88f, 132.25f),
                    new FwwEntityAnchor("Village05-PathPoint42", 107.96f, 0.3f, -0.95f), new FwwEntityAnchor("Village03-PathPoint23", 183.0f, 6.52f, 58.46f) },
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("Switcher01-PathPoint08", -102.77f, 0.3f, 2.91f), new FwwEntityAnchor("Switcher00-PathPoint01", -193.87f, 1.75f, -61.15f), new FwwEntityAnchor("Switcher09-PathPoint21", 154.11f, 0.3f, 51.87f),
                    new FwwEntityAnchor("Switcher10-PathPoint63", -6.73f, 0.3f, -67.9f), new FwwEntityAnchor("Switcher05-PathPoint28", 262.69f, 0.0f, 25.41f), new FwwEntityAnchor("Switcher06-PathPoint67", 83.43f, 0.3f, -53.36f),
                    new FwwEntityAnchor("Switcher12-PathPoint33", -60.64f, 0.3f, -34.49f), new FwwEntityAnchor("Switcher02-PathPoint34", -56.02f, 0.3f, -32.74f), new FwwEntityAnchor("Switcher03-PathPoint44", 123.86f, 2.79f, 0.86f),
                    new FwwEntityAnchor("Switcher11-PathPoint13", 0.84f, 0.3f, 14.89f), new FwwEntityAnchor("Switcher07-PathPoint43", 121.64f, 1.02f, -0.93f), new FwwEntityAnchor("Switcher04-PathPoint16", 54.84f, 0.3f, 30.52f) },
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("Bot00-PathPoint38", 43.47f, 0.3f, 319.27f, "NeutralBotRadius"), new FwwEntityAnchor("WavesAll1", 34.24f, -1.63f, 158.89f, "NeutralBotPositionChange"),
                    new FwwEntityAnchor("WavesAll2", -38.89f, -1.63f, 175.53f, "NeutralBotPositionChange"), new FwwEntityAnchor("Collider", 37.4f, 5.78f, 143.11f, "NeutralTriggerEvent"),
                    new FwwEntityAnchor("WavesAll2", -10.95f, -1.63f, 174.74f, "NeutralBotPositionChange"), new FwwEntityAnchor("Collider-Unit1", 65.99f, 5.78f, 38.53f, "NeutralTriggerEvent"),
                    new FwwEntityAnchor("WavesAll2", 97.71f, 1.69f, 170.85f, "NeutralBotPositionChange"), new FwwEntityAnchor("Collider", 80.94f, 5.78f, 53.94f, "NeutralTriggerEvent"),
                    new FwwEntityAnchor("WavesAll2", 112.33f, -1.63f, 156.45f, "NeutralBotPositionChange"), new FwwEntityAnchor("Bot01-PathPoint40", 79.19f, 0.3f, 320.57f, "NeutralBotRadius"),
                    new FwwEntityAnchor("WavesAll2", 166.06f, -1.63f, 175.53f, "NeutralBotPositionChange"), new FwwEntityAnchor("PlatformController", 57.37f, 0.0f, 54.13f, "NeutralTriggerSwitch"),
                    new FwwEntityAnchor("WavesAll1", -19.29f, -1.63f, 175.2f, "NeutralBotPositionChange"), new FwwEntityAnchor("WavesAll1", 23.12f, -1.63f, 175.12f, "NeutralBotPositionChange"),
                    new FwwEntityAnchor("PlatformController", 57.43f, 0.0f, 143.24f, "NeutralTriggerSwitch"), new FwwEntityAnchor("WavesAll2", 143.22f, 1.69f, 162.04f, "NeutralBotPositionChange"),
                    new FwwEntityAnchor("WavesAll1", 132.13f, -1.63f, 191.65f, "NeutralBotPositionChange"), new FwwEntityAnchor("Collider", 35.1f, 5.78f, 53.99f, "NeutralTriggerEvent"),
                    new FwwEntityAnchor("Collider", 81.2f, 5.78f, 143.05f, "NeutralTriggerEvent"), new FwwEntityAnchor("Collider-Unit2", 65.61f, 5.78f, 68.8f, "NeutralTriggerEvent"),
                    new FwwEntityAnchor("Collider-Unit1", 65.98f, 5.78f, 127.65f, "NeutralTriggerEvent"), new FwwEntityAnchor("WavesAll2", -84.8f, -1.63f, 194.13f, "NeutralBotPositionChange"),
                    new FwwEntityAnchor("Collider-Unit2", 65.61f, 5.78f, 157.91f, "NeutralTriggerEvent") }),
            new FwwMapGroundTruthRecord(
                "map27", 35, "level34", 5, "GiantBotanicalMeadow", 1322, 38,
                new Vector3(-410.02f, -71.54f, -343.6f), new Vector3(371.68f, 115.46f, 387.1f), new Vector3(-333.64f, -85.01f, -408.6f), new Vector3(331.71f, 115.46f, 322.11f), new Vector3(8.44f, 0.3f, 9.67f),
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("Village00-PathPoint44", -95.34f, 6.61f, -40.26f), new FwwEntityAnchor("Village02-PathPoint87", 26.2f, 5.79f, -57.3f), new FwwEntityAnchor("Village01-PathPoint20", 11.43f, 5.88f, 24.78f),
                    new FwwEntityAnchor("Castle1", -229.77f, -1.43f, -159.11f), new FwwEntityAnchor("Castle2", 191.06f, 0.88f, 135.69f), new FwwEntityAnchor("Village03-PathPoint60", 137.37f, 7.42f, 7.58f) },
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("Switcher04-PathPoint34", 260.6f, 0.0f, 31.72f), new FwwEntityAnchor("Switcher00-PathPoint02", -210.52f, 0.0f, -63.11f), new FwwEntityAnchor("Switcher03-PathPoint89", 59.07f, 0.3f, -52.29f),
                    new FwwEntityAnchor("Switcher06-PathPoint85", 2.63f, 0.3f, -63.21f), new FwwEntityAnchor("Switcher02-PathPoint22", 50.67f, 0.3f, 30.63f), new FwwEntityAnchor("Switcher05-PathPoint58", 109.58f, 0.3f, 0.02f),
                    new FwwEntityAnchor("Switcher07-PathPoint18", -15.5f, 0.3f, 17.29f), new FwwEntityAnchor("Switcher01-PathPoint46", -63.52f, 0.3f, -33.33f) },
                Array.Empty<FwwEntityAnchor>()),
            new FwwMapGroundTruthRecord(
                "map28", 36, "level35", 6, "SunkenGalleonReef", 1223, 28,
                new Vector3(-390.87f, -68.98f, -186.42f), new Vector3(274.72f, 114.09f, 463.83f), new Vector3(-301.55f, -67.1f, -238.59f), new Vector3(325.4f, 92.95f, 394.31f), new Vector3(2.24f, 0.3f, -7.95f),
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("Castle1", -237.46f, -1.43f, -146.43f), new FwwEntityAnchor("Village03-PathPoint73", -11.68f, 0.3f, -60.8f), new FwwEntityAnchor("Village01-PathPoint53", 129.36f, 6.19f, 17.87f),
                    new FwwEntityAnchor("Village00-PathPoint42", -63.48f, 6.63f, -21.94f), new FwwEntityAnchor("Village04-PathPoint78", 92.55f, 0.3f, -37.26f), new FwwEntityAnchor("Village02-PathPoint14", -26.86f, 0.3f, 35.37f),
                    new FwwEntityAnchor("Castle2", 189.41f, 0.88f, 146.44f), new FwwEntityAnchor("Village05-PathPoint19", 75.97f, 0.3f, 53.12f) },
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("Switcher00-PathPoint01", -215.79f, 0.0f, -48.5f), new FwwEntityAnchor("Switcher05-PathPoint46", 3.81f, 0.3f, -12.09f), new FwwEntityAnchor("Switcher03-PathPoint13", -40.38f, 0.3f, 24.84f),
                    new FwwEntityAnchor("Switcher04-PathPoint31", 264.38f, 0.0f, 40.75f), new FwwEntityAnchor("Switcher02-PathPoint72", -25.51f, 0.3f, -62.81f), new FwwEntityAnchor("Switcher06-PathPoint79", 110.21f, 0.3f, -35.04f),
                    new FwwEntityAnchor("Switcher07-PathPoint20", 88.55f, 0.3f, 51.31f), new FwwEntityAnchor("Switcher01-PathPoint49", 57.2f, 0.3f, -0.52f) },
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("sphireb 1", 51.96f, 10.71f, 300.98f, "NeutralBotPositionChange"), new FwwEntityAnchor("sphireb 1", 55.89f, 11.35f, 102.21f, "NeutralBotPositionChange") }),
            new FwwMapGroundTruthRecord(
                "map29", 37, "level36", 6, "KrakenAbyssCosmo29", 1253, 36,
                new Vector3(-390.87f, -28.89f, -265.61f), new Vector3(275.93f, 114.09f, 551.0f), new Vector3(-283.84f, -35.86f, -229.33f), new Vector3(328.95f, 64.09f, 395.02f), new Vector3(-1.17f, 0.3f, -9.39f),
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("Castle2", 190.62f, 0.88f, 151.98f), new FwwEntityAnchor("Village01-PathPoint11", -75.79f, 6.53f, 21.59f), new FwwEntityAnchor("Castle1", -234.04f, -1.43f, -142.26f),
                    new FwwEntityAnchor("Village03-PathPoint87", 210.85f, 6.49f, -2.48f), new FwwEntityAnchor("Village04-PathPoint48", 28.38f, 0.09f, 0.07f), new FwwEntityAnchor("Village00-PathPoint66", -139.98f, 6.62f, -70.83f),
                    new FwwEntityAnchor("Village02-PathPoint20", 106.17f, 6.73f, 59.26f) },
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("Switcher03-PathPoint54", 138.61f, 0.3f, 21.75f), new FwwEntityAnchor("Switcher06-PathPoint23", 164.39f, 0.3f, 61.74f), new FwwEntityAnchor("Switcher00-PathPoint01", -209.09f, 0.0f, -46.84f),
                    new FwwEntityAnchor("Switcher07-PathPoint57", 186.96f, 0.3f, 30.77f), new FwwEntityAnchor("Switcher04-PathPoint83", 153.14f, 0.3f, -16.47f), new FwwEntityAnchor("Switcher05-PathPoint32", 269.16f, 0.0f, 45.27f),
                    new FwwEntityAnchor("Switcher01-PathPoint08", -125.63f, 0.3f, 3.11f), new FwwEntityAnchor("Switcher02-PathPoint38", -120.03f, 0.3f, -29.69f), new FwwEntityAnchor("Switcher09-PathPoint70", -81.37f, 0.3f, -59.91f),
                    new FwwEntityAnchor("Switcher08-PathPoint40", -91.37f, 0.8f, -24.25f) },
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("sphireb", -5.2f, 11.51f, 93.35f, "NeutralBotPositionChange"), new FwwEntityAnchor("sphireb", -7.92f, 11.06f, 277.25f, "NeutralBotPositionChange"),
                    new FwwEntityAnchor("sphireb 1", 72.71f, 12.54f, 14.52f, "NeutralBotPositionChange"), new FwwEntityAnchor("Bot06-PathPoint76", 43.09f, 0.3f, 373.82f, "NeutralBotRadius"),
                    new FwwEntityAnchor("sphireb 1", 71.47f, 12.26f, 371.32f, "NeutralBotPositionChange") }),
            new FwwMapGroundTruthRecord(
                "map30", 38, "level37", 7, "EgyptSaqiyaOasisI", 1230, 44,
                new Vector3(-395.42f, -18.39f, -224.23f), new Vector3(298.23f, 142.63f, 588.03f), new Vector3(-283.84f, -142.3f, -231.43f), new Vector3(443.49f, 142.63f, 415.68f), new Vector3(1.26f, 0.3f, -14.15f),
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("Village00-PathPoint38", -107.61f, 6.48f, -26.4f), new FwwEntityAnchor("Village03-PathPoint52", 163.47f, 6.0f, 31.96f), new FwwEntityAnchor("Village02-PathPoint73", 34.62f, 6.27f, -37.19f),
                    new FwwEntityAnchor("Castle2", 190.56f, 0.88f, 151.59f), new FwwEntityAnchor("Village01-PathPoint18", 19.79f, 6.31f, 36.77f), new FwwEntityAnchor("Castle1", -235.42f, -1.43f, -144.82f) },
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("Switcher09-PathPoint28", 230.63f, 0.5f, 73.74f), new FwwEntityAnchor("Switcher10-PathPoint50", 126.76f, 0.3f, 17.31f), new FwwEntityAnchor("Switcher01-PathPoint05", -186.91f, 0.5f, -6.32f),
                    new FwwEntityAnchor("Switcher02-PathPoint60", -174.76f, 0.5f, -76.64f), new FwwEntityAnchor("Switcher08-PathPoint81", 242.76f, 0.5f, 3.08f), new FwwEntityAnchor("Switcher06-PathPoint53", 199.12f, 0.3f, 31.63f),
                    new FwwEntityAnchor("Switcher03-PathPoint40", -70.92f, 0.3f, -21.34f), new FwwEntityAnchor("Switcher12-PathPoint15", -25.43f, 0.3f, 24.67f), new FwwEntityAnchor("Switcher05-PathPoint75", 70.79f, 0.3f, -28.85f),
                    new FwwEntityAnchor("Switcher04-PathPoint20", 75.33f, 0.3f, 42.02f), new FwwEntityAnchor("Switcher07-PathPoint31", 264.92f, 0.0f, 44.53f), new FwwEntityAnchor("Switcher00-PathPoint01", -213.97f, 0.0f, -45.99f),
                    new FwwEntityAnchor("Switcher11-PathPoint71", -2.52f, 0.3f, -44.49f), new FwwEntityAnchor("Switcher13-PathPoint36", -145.47f, 0.3f, -36.94f) },
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("Bot02-PathPoint31", 295.54f, 0.95f, 339.3f, "NeutralBotRadius"), new FwwEntityAnchor("Bot00-PathPoint78", 170.8f, 0.3f, 301.71f, "NeutralBotRadius"),
                    new FwwEntityAnchor("Bot06-PathPoint45-Trigger", 58.22f, 0.3f, 336.05f, "NeutralBotTrigger"), new FwwEntityAnchor("Camel1", 105.55f, 0.08f, 374.75f, "NeutralBotPositionChange"),
                    new FwwEntityAnchor("Bot02-PathPoint31-Trigger", 295.44f, 0.95f, 339.3f, "NeutralBotTrigger"), new FwwEntityAnchor("Camel2", 110.66f, 0.11f, 160.72f, "NeutralBotPositionChange"),
                    new FwwEntityAnchor("Bot01-PathPoint66", -71.64f, 0.3f, 297.63f, "NeutralBotRadius"), new FwwEntityAnchor("Bot06-PathPoint45", 51.65f, 0.3f, 339.45f, "NeutralBotRadius"),
                    new FwwEntityAnchor("Camel2", 110.5f, 0.11f, 401.38f, "NeutralBotPositionChange"), new FwwEntityAnchor("Camel1", 113.8f, 0.08f, 239.81f, "NeutralBotPositionChange") }),
            new FwwMapGroundTruthRecord(
                "map31", 39, "level38", 7, "EgyptSaqiyaOasisII", 1092, 16,
                new Vector3(-424.48f, -22.93f, -188.49f), new Vector3(275.11f, 138.55f, 608.51f), new Vector3(-312.9f, -30.05f, -257.43f), new Vector3(336.34f, 88.55f, 476.18f), new Vector3(1.24f, 0.3f, 5.42f),
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("Castle1", -240.6f, -1.43f, -149.35f), new FwwEntityAnchor("Village00-PathPoint98", -117.71f, 0.3f, 39.2f), new FwwEntityAnchor("Village02-PathPoint53", 163.39f, 0.3f, -1.66f),
                    new FwwEntityAnchor("Castle2", 188.88f, 0.88f, 157.33f), new FwwEntityAnchor("Village03-PathPoint104", 147.32f, 0.3f, 86.46f), new FwwEntityAnchor("Village01-PathPoint38", -100.62f, 0.3f, -53.44f) },
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("Switcher11-PathPoint67", -99.07f, 0.8f, -1.03f), new FwwEntityAnchor("Switcher10-PathPoint39", -84.85f, 0.8f, -50.7f), new FwwEntityAnchor("Switcher08-PathPoint54", 176.39f, 0.3f, 4.18f),
                    new FwwEntityAnchor("Switcher05-PathPoint52", 151.9f, 0.3f, -2.99f), new FwwEntityAnchor("Switcher02-PathPoint37", -114.94f, 0.3f, -56.29f), new FwwEntityAnchor("Switcher03-PathPoint48", 40.05f, 0.3f, -24.07f),
                    new FwwEntityAnchor("Switcher07-PathPoint82", 164.45f, 0.8f, 47.56f), new FwwEntityAnchor("Switcher04-PathPoint81", 143.29f, 0.3f, 44.37f), new FwwEntityAnchor("Switcher00-PathPoint01", -220.05f, 0.0f, -48.8f),
                    new FwwEntityAnchor("Switcher09-PathPoint46", 28.96f, 0.3f, -27.92f), new FwwEntityAnchor("Switcher06-PathPoint30", 267.54f, 0.0f, 51.16f), new FwwEntityAnchor("Switcher01-PathPoint65", -119.45f, 0.3f, -4.35f) },
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("Bot06-PathPoint47", 55.84f, 0.3f, 310.66f, "NeutralBotRadius") }),
            new FwwMapGroundTruthRecord(
                "map32", 40, "level39", 7, "EgyptTempleColonnade", 940, 37,
                new Vector3(-556.09f, -47.53f, -193.25f), new Vector3(278.69f, 114.09f, 621.69f), new Vector3(-511.13f, -47.53f, -233.05f), new Vector3(328.95f, 72.39f, 459.98f), new Vector3(-1.17f, 0.3f, 3.08f),
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("Village04-PathPoint95", 95.05f, 0.3f, 9.52f), new FwwEntityAnchor("Castle1", -241.9f, -1.43f, -154.11f), new FwwEntityAnchor("Village01-PathPoint84", 20.15f, 6.65f, -7.47f),
                    new FwwEntityAnchor("Castle2", 194.18f, 0.88f, 149.37f), new FwwEntityAnchor("Village00-PathPoint62", -128.81f, 6.4f, -35.71f), new FwwEntityAnchor("Village03-PathPoint76", -54.21f, 0.3f, -24.0f),
                    new FwwEntityAnchor("Village02-PathPoint104", 169.02f, 6.82f, 24.74f) },
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("Switcher03-PathPoint10", -73.76f, 0.3f, 7.91f), new FwwEntityAnchor("Switcher12-PathPoint54", 186.66f, 0.8f, -8.66f), new FwwEntityAnchor("Switcher10-PathPoint22", 152.39f, 0.3f, 52.61f),
                    new FwwEntityAnchor("Switcher18-PathPoint41", -41.81f, 0.8f, -53.28f), new FwwEntityAnchor("Switcher09-PathPoint52", 167.39f, 0.3f, -11.89f), new FwwEntityAnchor("Switcher02-PathPoint36", -134.84f, 0.3f, -72.34f),
                    new FwwEntityAnchor("Switcher01-PathPoint07", -144.14f, 0.3f, -5.75f), new FwwEntityAnchor("Switcher17-PathPoint16", 33.48f, 0.3f, 26.47f), new FwwEntityAnchor("Switcher21-PathPoint09", -123.11f, 0.8f, -2.57f),
                    new FwwEntityAnchor("Switcher16-PathPoint45", 35.37f, 0.8f, -40.88f), new FwwEntityAnchor("Switcher14-PathPoint20", 100.83f, 0.8f, 40.61f), new FwwEntityAnchor("Switcher08-PathPoint48", 93.53f, 0.3f, -27.0f),
                    new FwwEntityAnchor("Switcher05-PathPoint44", 13.05f, 0.3f, -43.67f), new FwwEntityAnchor("Switcher06-PathPoint14", -0.85f, 0.3f, 20.58f), new FwwEntityAnchor("Switcher15-PathPoint50", 113.72f, 0.8f, -24.0f),
                    new FwwEntityAnchor("Switcher11-PathPoint29", 270.17f, 0.0f, 42.44f), new FwwEntityAnchor("Switcher13-PathPoint23", 170.88f, 0.8f, 56.96f), new FwwEntityAnchor("Switcher20-PathPoint37", -116.27f, 0.8f, -68.15f),
                    new FwwEntityAnchor("Switcher19-PathPoint12", -40.93f, 0.8f, 13.41f), new FwwEntityAnchor("Switcher07-PathPoint18", 77.7f, 0.3f, 35.79f), new FwwEntityAnchor("Switcher04-PathPoint40", -58.09f, 0.3f, -55.56f),
                    new FwwEntityAnchor("Switcher00-PathPoint01", -223.26f, 0.0f, -52.22f) },
                Array.Empty<FwwEntityAnchor>()),
            new FwwMapGroundTruthRecord(
                "map33", 41, "level40", 8, "BlackthornOrganCathedral", 1188, 45,
                new Vector3(-399.8f, -42.77f, -307.65f), new Vector3(487.93f, 114.09f, 388.46f), new Vector3(-355.5f, -84.62f, -252.09f), new Vector3(481.0f, 68.56f, 275.74f), new Vector3(-1.17f, 0.3f, -0.24f),
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("Castle1", -242.39f, -1.43f, -160.96f), new FwwEntityAnchor("Village07-PathPoint90", 29.98f, 0.3f, -42.94f), new FwwEntityAnchor("Castle2", 210.39f, 0.88f, 147.56f),
                    new FwwEntityAnchor("Village05-PathPoint26", 165.51f, 6.44f, 47.31f), new FwwEntityAnchor("Village00-PathPoint10", -142.13f, 6.12f, -8.0f), new FwwEntityAnchor("Village06-PathPoint19", 17.31f, 0.3f, 30.7f),
                    new FwwEntityAnchor("Village03-PathPoint98", 178.31f, 6.28f, -17.73f), new FwwEntityAnchor("Village02-PathPoint78", -131.24f, 6.44f, -72.87f), new FwwEntityAnchor("Village04-PathPoint64", 172.12f, 6.56f, 14.72f),
                    new FwwEntityAnchor("Village01-PathPoint42", -137.31f, 6.4f, -39.61f) },
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("Switcher03-PathPoint56", 45.82f, 0.3f, -7.97f), new FwwEntityAnchor("Switcher06-PathPoint22", 77.42f, 0.3f, 28.17f), new FwwEntityAnchor("Switcher05-PathPoint93", 86.52f, 0.3f, -33.26f),
                    new FwwEntityAnchor("Switcher00-PathPoint01", -224.94f, 0.0f, -57.8f), new FwwEntityAnchor("Switcher02-PathPoint16", -48.3f, 0.3f, 7.32f), new FwwEntityAnchor("Switcher07-PathPoint53", 2.69f, 0.3f, -16.23f),
                    new FwwEntityAnchor("Switcher04-PathPoint34", 284.01f, 0.0f, 35.29f), new FwwEntityAnchor("Switcher01-PathPoint86", -26.72f, 0.3f, -51.27f) },
                Array.Empty<FwwEntityAnchor>()),
            new FwwMapGroundTruthRecord(
                "map34", 42, "level41", 8, "BioluminescentMushroomCavern", 853, 42,
                new Vector3(-381.43f, -25.66f, -275.44f), new Vector3(282.57f, 114.09f, 395.93f), new Vector3(-458.43f, -31.01f, -485.4f), new Vector3(346.95f, 64.09f, 215.5f), new Vector3(-1.17f, 0.3f, -49.21f),
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("Castle1", -267.38f, -1.43f, -116.43f), new FwwEntityAnchor("Castle2", 180.41f, 0.88f, 191.29f), new FwwEntityAnchor("Village02-PathPoint78", 21.77f, 5.98f, 7.43f),
                    new FwwEntityAnchor("Village00-PathPoint16", 11.51f, 6.56f, 73.44f), new FwwEntityAnchor("Village01-PathPoint48", 17.51f, 6.38f, 40.86f) },
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("Switcher04-PathPoint25", 176.67f, 0.3f, 99.31f), new FwwEntityAnchor("Switcher05-PathPoint13", -46.74f, 0.3f, 59.16f), new FwwEntityAnchor("Switcher03-PathPoint32", 272.47f, 0.0f, 83.98f),
                    new FwwEntityAnchor("Switcher00-PathPoint01", -232.06f, 0.0f, -7.58f), new FwwEntityAnchor("Switcher02-PathPoint81", 69.08f, 0.3f, 15.02f), new FwwEntityAnchor("Switcher01-PathPoint67", -146.45f, 0.3f, -28.78f) },
                Array.Empty<FwwEntityAnchor>()),
            new FwwMapGroundTruthRecord(
                "map35", 43, "level42", 8, "VaultedImperialThroneHall", 848, 38,
                new Vector3(-437.6f, -68.62f, -226.33f), new Vector3(393.19f, 381.19f, 439.59f), new Vector3(-338.21f, -50.96f, -269.3f), new Vector3(470.27f, 419.37f, 353.39f), new Vector3(-1.17f, 0.3f, 25.78f),
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("Village00-PathPoint40", -124.49f, 6.34f, -74.24f), new FwwEntityAnchor("Castle1", -213.01f, -1.43f, -185.77f), new FwwEntityAnchor("Village02-PathPoint56", 176.65f, 6.4f, -13.32f),
                    new FwwEntityAnchor("Castle2", 226.05f, 0.88f, 120.44f), new FwwEntityAnchor("Village01-PathPoint22", 123.63f, 6.46f, 8.09f), new FwwEntityAnchor("Village03-PathPoint94", 224.35f, 6.56f, -35.73f) },
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("Switcher00-PathPoint01", -207.89f, 0.0f, -92.64f), new FwwEntityAnchor("Switcher01-PathPoint33", 285.82f, 0.0f, 3.66f) },
                new FwwEntityAnchor[] {
                    new FwwEntityAnchor("Bot01-PathPoint98", 291.06f, 0.0f, 261.96f, "NeutralBotRadius"), new FwwEntityAnchor("Bot07-PathPoint49-METABALL", 38.64f, 0.3f, 287.48f, "NeutralBotTrigger"),
                    new FwwEntityAnchor("Bot07-PathPoint49-METABALL", 38.64f, 0.3f, 287.48f, "NeutralBotRadius"), new FwwEntityAnchor("Bot00-PathPoint30", 291.83f, 0.0f, 323.33f, "NeutralBotRadius") })
        };

        static FwwRegions4To8GroundTruthTable()
        {
            for (int i = 0; i < MapsArray.Length; i++) ByScene[MapsArray[i].SceneName] = MapsArray[i];
        }

        public string ModuleName => "Pod_IIC_Regions4To8_GroundTruthTable";
        public static IReadOnlyList<FwwMapGroundTruthRecord> AllMaps => MapsArray;
        public static bool TryGetMap(string sceneName, out FwwMapGroundTruthRecord record) => ByScene.TryGetValue(sceneName ?? string.Empty, out record);
        public void InitializeReadOnly() { _ = MapsArray.Length; }
    }

    internal static class PodIicUnityCompat
    {
        public static string GetActiveSceneName()
        {
#if UNITY_6000_0_OR_NEWER
            return UnityEngine.SceneManagement.SceneManager.GetActiveScene().name ?? string.Empty;
#else
            return Application.loadedLevelName ?? string.Empty;
#endif
        }

        public static T[] FindSceneComponents<T>() where T : Component
        {
#if UNITY_6000_0_OR_NEWER
            return UnityEngine.Object.FindObjectsByType<T>(FindObjectsSortMode.None);
#else
            UnityEngine.Object[] raw = UnityEngine.Object.FindObjectsOfType(typeof(T));
            if (raw == null || raw.Length == 0) return Array.Empty<T>();
            T[] result = new T[raw.Length];
            for (int i = 0; i < raw.Length; i++) result[i] = (T)raw[i];
            return result;
#endif
        }

        public static GameObject GetOrCreateSceneRoot(string rootName, out bool alreadyExisted)
        {
            GameObject existing = GameObject.Find(rootName);
            if (existing != null) { alreadyExisted = true; return existing; }
            alreadyExisted = false;
            return new GameObject(rootName);
        }

        public static Material CreateSafeMaterial(Color color, bool transparent, bool additive = false)
        {
            Shader sh = null;
            if (transparent)
                sh = Shader.Find(additive ? "Particles/Additive" : "Particles/Alpha Blended") ?? Shader.Find("Sprites/Default");
            sh = sh ?? Shader.Find("Universal Render Pipeline/Lit") ?? Shader.Find("Diffuse") ?? Shader.Find("VertexLit");
            Material mat = sh != null ? new Material(sh) : new Material(Shader.Find("Sprites/Default"));
            mat.color = color;
            return mat;
        }

        public static GameObject AttachProceduralMesh(
            Transform parent, string name, Mesh mesh, Material mat,
            Vector3 localPos, Quaternion localRot, Vector3 localScale, bool receiveShadows = false)
        {
            GameObject go = new GameObject(name);
            go.transform.parent = parent;
            go.transform.localPosition = localPos;
            go.transform.localRotation = localRot;
            go.transform.localScale = localScale;
            MeshFilter mf = go.AddComponent<MeshFilter>();
            mf.sharedMesh = mesh;
            MeshRenderer mr = go.AddComponent<MeshRenderer>();
            mr.sharedMaterial = mat;
#if UNITY_6000_0_OR_NEWER
            mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            mr.receiveShadows = receiveShadows;
#else
            mr.castShadows = false;
            mr.receiveShadows = receiveShadows;
#endif
            return go;
        }

        public static void AppendQuad(
            List<Vector3> v, List<Vector2> uv, List<Color> col, List<int> tri,
            Vector3 p0, Vector3 p1, Vector3 p2, Vector3 p3, Color cBottom, Color cTop, bool doubleSided = false)
        {
            int idx = v.Count;
            v.Add(p0); v.Add(p1); v.Add(p2); v.Add(p3);
            uv.Add(new Vector2(0f, 0f)); uv.Add(new Vector2(1f, 0f)); uv.Add(new Vector2(1f, 1f)); uv.Add(new Vector2(0f, 1f));
            col.Add(cBottom); col.Add(cBottom); col.Add(cTop); col.Add(cTop);
            tri.Add(idx); tri.Add(idx + 2); tri.Add(idx + 1);
            tri.Add(idx); tri.Add(idx + 3); tri.Add(idx + 2);
            if (doubleSided)
            {
                int b = v.Count;
                v.Add(p0); v.Add(p1); v.Add(p2); v.Add(p3);
                uv.Add(new Vector2(0f, 0f)); uv.Add(new Vector2(1f, 0f)); uv.Add(new Vector2(1f, 1f)); uv.Add(new Vector2(0f, 1f));
                col.Add(cBottom); col.Add(cBottom); col.Add(cTop); col.Add(cTop);
                tri.Add(b); tri.Add(b + 1); tri.Add(b + 2);
                tri.Add(b); tri.Add(b + 2); tri.Add(b + 3);
            }
        }

        public static void AppendTaperedPrism(
            List<Vector3> v, List<Vector2> uv, List<Color> col, List<int> tri,
            Vector3 baseCenter, Vector3 topCenter, float baseRadius, float topRadius,
            int sides, Color baseColor, Color topColor, bool capEnds = true, float twistRad = 0f)
        {
            Vector3 axis = topCenter - baseCenter;
            Vector3 up = axis.sqrMagnitude > 0.0001f ? axis.normalized : Vector3.up;
            Vector3 refVec = Mathf.Abs(Vector3.Dot(up, Vector3.up)) > 0.92f ? Vector3.right : Vector3.up;
            Vector3 right = Vector3.Cross(refVec, up).normalized;
            Vector3 fwd = Vector3.Cross(up, right).normalized;
            for (int i = 0; i < sides; i++)
            {
                float a0 = (i / (float)sides) * Mathf.PI * 2f;
                float a1 = ((i + 1) / (float)sides) * Mathf.PI * 2f;
                Vector3 b0 = baseCenter + (right * Mathf.Cos(a0) + fwd * Mathf.Sin(a0)) * baseRadius;
                Vector3 b1 = baseCenter + (right * Mathf.Cos(a1) + fwd * Mathf.Sin(a1)) * baseRadius;
                Vector3 t0 = topCenter + (right * Mathf.Cos(a0 + twistRad) + fwd * Mathf.Sin(a0 + twistRad)) * topRadius;
                Vector3 t1 = topCenter + (right * Mathf.Cos(a1 + twistRad) + fwd * Mathf.Sin(a1 + twistRad)) * topRadius;
                AppendQuad(v, uv, col, tri, b0, b1, t1, t0, baseColor, topColor, false);
                if (capEnds && topRadius > 0.02f)
                {
                    int cIdx = v.Count;
                    v.Add(topCenter); v.Add(t0); v.Add(t1);
                    uv.Add(new Vector2(0.5f, 0.5f)); uv.Add(new Vector2(0f, 1f)); uv.Add(new Vector2(1f, 1f));
                    col.Add(topColor); col.Add(topColor); col.Add(topColor);
                    tri.Add(cIdx); tri.Add(cIdx + 2); tri.Add(cIdx + 1);
                }
            }
        }

        public static Mesh FinalizeMesh(string meshName, List<Vector3> v, List<Vector2> uv, List<Color> col, List<int> tri)
        {
            Mesh m = new Mesh();
            m.name = meshName;
            m.vertices = v.ToArray();
            m.uv = uv.ToArray();
            m.colors = col.ToArray();
            m.triangles = tri.ToArray();
            m.RecalculateNormals();
            m.RecalculateBounds();
            return m;
        }
    }
}
