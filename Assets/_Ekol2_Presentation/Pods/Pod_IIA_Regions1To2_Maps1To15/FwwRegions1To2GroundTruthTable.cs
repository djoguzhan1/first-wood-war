using System;
using System.Collections.Generic;
using UnityEngine;

namespace FirstWoodWar.Ekol2.Pods.Regions1To2
{
    public readonly struct FwwObbMapRecord
    {
        public readonly string MapName;
        public readonly int MapOrdinal;
        public readonly int RegionId;
        public readonly int BuildIndex;
        public readonly string LevelFile;
        public readonly Vector3 BoundsMin;
        public readonly Vector3 BoundsMax;
        public readonly int VillageMainCount;
        public readonly int WorkerTreeCount;
        public readonly int CastleMask;
        public readonly bool HasTutorialEntities;
        public readonly bool IsStonehengeMap;
        public readonly Vector3 CameraPathOrigin;
        public readonly Vector3[] VillagesAndSawmills;
        public readonly Vector3[] CastlesAndBuildings;
        public readonly Vector3[] WorkerTreesPositions;

        public FwwObbMapRecord(
            string mapName, int mapOrdinal, int regionId, int buildIndex, string levelFile,
            Vector3 boundsMin, Vector3 boundsMax, int villageMainCount, int workerTreeCount,
            int castleMask, bool hasTutorial, bool isStonehenge, Vector3 cameraOrigin,
            Vector3[] villagesAndSawmills, Vector3[] castlesAndBuildings, Vector3[] workerTreesPositions)
        {
            MapName = mapName; MapOrdinal = mapOrdinal; RegionId = regionId;
            BuildIndex = buildIndex; LevelFile = levelFile;
            BoundsMin = boundsMin; BoundsMax = boundsMax;
            VillageMainCount = villageMainCount; WorkerTreeCount = workerTreeCount;
            CastleMask = castleMask; HasTutorialEntities = hasTutorial; IsStonehengeMap = isStonehenge;
            CameraPathOrigin = cameraOrigin;
            VillagesAndSawmills = villagesAndSawmills;
            CastlesAndBuildings = castlesAndBuildings;
            WorkerTreesPositions = workerTreesPositions;
        }

        public Vector3 BoundsCenter => 0.5f * (BoundsMin + BoundsMax);
        public Vector3 BoundsSize => BoundsMax - BoundsMin;
        public bool IsCastleSlot(int index) => (CastleMask & (1 << index)) != 0;
    }

    [FirstWoodWar.Ekol2.Contracts.Ekol2Module("Pod_IIA", 11, 10)]
    public sealed class FwwRegions1To2GroundTruthTable : FirstWoodWar.Ekol2.Contracts.IEkol2PresentationModule
    {
        public const int IgnoreRaycastLayer = 2;
        public const float SawmillCourtyardRadiusMeters = 3.0f;
        public const float SawmillCourtyardMaxSqXZ = 9.0f;
        public const float MaxCorridorLuminance = 0.18f;

        private static Vector3 V(float x, float y, float z) => new Vector3(x, y, z);

        private static readonly FwwObbMapRecord[] ExactObbMaps = new FwwObbMapRecord[]
        {
            new FwwObbMapRecord("map1", 1, 1, 9, "level8", V(-204.71f,-25.73f,-185.86f), V(263.61f,60.0f,173.55f), 3, 18, 5, true, false, V(-100.0f,20.0f,-136.8f),
                new Vector3[] {
                V(-126.52f,-0.06f,-147.52f), V(-12.68f,6.43f,-35.01f), V(127.86f,0.01f,123.06f) },
                new Vector3[] {
                V(-126.52f,-0.06f,-145.75f), V(127.86f,0.01f,123.06f) },
                new Vector3[] {
                V(6.83f,-1.51f,-106.37f), V(-21.01f,-1.67f,69.45f), V(17.19f,-1.51f,-100.56f), V(10.3f,-1.51f,-107.16f), V(0.94f,-1.51f,-105.43f), V(4.65f,-1.51f,-99.22f), V(-20.14f,-1.51f,62.89f), V(-21.49f,-1.51f,65.88f), V(-17.78f,-1.51f,-142.9f),
                V(22.6f,-1.51f,-105.47f), V(9.71f,-1.51f,-206.82f), V(-24.58f,-1.57f,124.51f), V(12.01f,-1.51f,-104.53f), V(26.93f,-1.51f,-99.42f), V(12.64f,-1.51f,-204.76f), V(-20.5f,-1.51f,-147.25f), V(10.64f,-1.51f,-201.7f), V(-20.21f,-1.51f,72.25f) }),
            new FwwObbMapRecord("map2", 2, 1, 10, "level9", V(-207.61f,-9.09f,-151.74f), V(248.78f,168.03f,164.68f), 4, 30, 3, true, false, V(-97.96f,42.2f,-116.63f),
                new Vector3[] {
                V(126.72f,-0.21f,151.58f), V(-104.46f,0.52f,-82.45f), V(-2.25f,6.78f,-35.07f), V(-68.95f,6.41f,-33.88f) },
                new Vector3[] {
                V(-104.46f,0.52f,-80.67f), V(126.72f,-0.21f,151.58f) },
                new Vector3[] {
                V(-53.36f,-0.46f,-172.28f), V(-78.23f,-0.36f,-127.85f), V(-76.32f,-0.46f,108.53f), V(-29.16f,-0.36f,19.38f), V(-22.97f,-0.36f,-89.82f), V(-78.34f,-2.5f,-121.41f), V(-49.72f,-0.36f,-168.25f), V(-15.67f,-0.36f,-77.85f), V(-74.67f,-0.46f,110.38f),
                V(-77.92f,-0.46f,112.54f), V(-73.93f,-0.46f,113.01f), V(-76.31f,-0.26f,60.15f), V(-28.91f,-0.36f,32.29f), V(-76.14f,-0.46f,117.17f), V(-78.99f,-0.36f,-113.25f), V(-26.07f,-0.36f,-83.74f), V(-24.02f,-0.36f,-77.35f), V(-51.59f,-0.46f,-173.2f),
                V(-79.58f,-0.46f,66.91f), V(-49.5f,-0.36f,-173.42f), V(-32.24f,-0.36f,27.68f), V(-79.42f,-0.36f,-120.72f), V(-77.01f,-0.26f,65.67f), V(-73.21f,-0.46f,116.06f), V(-27.37f,-0.36f,24.91f), V(-78.27f,-0.81f,-124.9f), V(-52.38f,-0.46f,-169.87f),
                V(-79.22f,-0.46f,57.58f), V(-79.6f,-0.36f,-125.36f), V(-19.45f,-0.36f,-82.07f) }),
            new FwwObbMapRecord("map3", 3, 1, 11, "level10", V(-107.21f,-14.55f,-176.07f), V(251.47f,102.07f,174.05f), 5, 33, 9, true, false, V(-107.21f,30.68f,-115.05f),
                new Vector3[] {
                V(110.09f,-0.09f,109.1f), V(-54.92f,0.1f,21.02f), V(-52.95f,6.17f,-65.24f), V(-101.99f,0.1f,-116.01f), V(-15.64f,6.36f,-10.97f) },
                new Vector3[] {
                V(-101.99f,0.1f,-114.24f), V(109.99f,0.53f,106.62f) },
                new Vector3[] {
                V(-45.94f,-1.61f,-17.31f), V(-45.66f,-1.61f,-24.11f), V(-41.6f,0.04f,100.58f), V(-15.38f,-0.17f,-171.47f), V(-25.01f,-1.61f,31.15f), V(-24.72f,-1.61f,24.77f), V(-4.28f,-1.71f,-144.58f), V(1.06f,-1.61f,-40.16f), V(-44.58f,-0.1f,-170.98f),
                V(-4.32f,-1.71f,-137.66f), V(1.31f,-1.61f,-46.5f), V(-37.99f,-1.61f,-103.6f), V(-15.0f,-0.01f,97.11f), V(-58.12f,-1.51f,56.01f), V(-58.44f,-1.51f,51.78f), V(-4.38f,-1.61f,53.87f), V(-43.91f,0.29f,98.92f), V(-0.05f,-1.71f,-137.81f),
                V(2.17f,-1.71f,-145.22f), V(-46.73f,-0.01f,-168.7f), V(-7.48f,-1.51f,-138.62f), V(-13.51f,0.09f,93.63f), V(-18.26f,-0.26f,-172.7f), V(-13.0f,-0.29f,-168.4f), V(-58.4f,-1.71f,-119.06f), V(-46.85f,0.25f,97.65f), V(-21.27f,0.09f,100.58f),
                V(-2.57f,-1.61f,-42.86f), V(-6.91f,-1.51f,-142.4f), V(-38.48f,-1.61f,-97.87f), V(-6.43f,-1.71f,49.24f), V(-42.31f,-0.04f,-173.79f), V(-18.03f,-0.01f,98.92f) }),
            new FwwObbMapRecord("map4", 4, 1, 12, "level11", V(-141.77f,-51.26f,-259.76f), V(270.75f,60.0f,248.38f), 4, 33, 9, false, false, V(-123.06f,33.65f,-99.6f),
                new Vector3[] {
                V(-148.37f,-0.06f,-84.31f), V(22.16f,6.82f,95.83f), V(-92.84f,5.6f,-24.66f), V(154.37f,0.01f,254.44f) },
                new Vector3[] {
                V(154.37f,0.01f,254.44f), V(-148.37f,-0.06f,-82.54f) },
                new Vector3[] {
                V(-137.81f,-0.24f,-148.45f), V(112.46f,-1.63f,186.71f), V(135.22f,-1.63f,160.82f), V(-145.77f,-0.24f,-145.0f), V(53.13f,-1.53f,141.7f), V(136.1f,-1.63f,164.31f), V(121.7f,-1.43f,120.79f), V(114.77f,-1.63f,184.99f), V(69.81f,-1.63f,158.58f),
                V(76.66f,-1.43f,162.02f), V(58.93f,-1.53f,141.94f), V(102.85f,-1.63f,187.71f), V(106.75f,-1.63f,190.59f), V(-129.98f,-1.63f,-99.59f), V(-98.96f,-0.6f,-125.4f), V(-95.52f,-0.6f,-124.8f), V(-142.7f,-0.24f,-146.26f), V(47.99f,-1.53f,138.09f),
                V(-163.02f,-0.28f,-127.11f), V(-125.23f,-1.63f,-90.01f), V(139.08f,-1.63f,162.22f), V(-167.83f,-0.31f,-118.6f), V(-98.61f,-1.63f,-128.75f), V(-102.22f,-0.6f,-127.26f), V(-127.27f,-2.41f,-94.79f), V(-103.66f,-0.6f,-129.57f), V(-105.25f,-1.53f,-57.39f),
                V(-140.13f,-0.24f,-147.34f), V(-109.88f,-1.53f,-64.95f), V(-107.93f,-1.53f,-61.22f), V(136.67f,-1.63f,158.6f), V(102.35f,-1.63f,182.93f), V(125.92f,-1.63f,122.91f) }),
            new FwwObbMapRecord("map5", 5, 1, 14, "level13", V(-236.83f,-39.8f,-211.28f), V(272.17f,152.67f,191.73f), 5, 31, 10, false, false, V(-101.15f,32.64f,-116.28f),
                new Vector3[] {
                V(-28.82f,0.0f,-45.96f), V(97.56f,0.01f,165.9f), V(-28.55f,6.2f,22.13f), V(-167.09f,-0.06f,-148.23f), V(-24.08f,6.25f,-117.17f) },
                new Vector3[] {
                V(97.56f,0.01f,165.9f), V(-167.09f,-0.06f,-146.46f) },
                new Vector3[] {
                V(-13.33f,-1.79f,-233.22f), V(-8.8f,-1.69f,-28.82f), V(-11.9f,-1.79f,-226.09f), V(-19.6f,-1.79f,135.25f), V(-19.15f,-1.69f,132.31f), V(-16.92f,-1.59f,68.77f), V(-8.6f,-1.69f,-78.68f), V(-14.1f,-1.59f,73.11f), V(-9.95f,-1.69f,-232.98f),
                V(-12.29f,-1.79f,-230.76f), V(-15.66f,-1.59f,-149.94f), V(-8.71f,-1.69f,-20.98f), V(6.15f,0.81f,129.55f), V(-11.8f,-1.69f,-149.14f), V(-9.54f,-1.69f,-227.43f), V(-33.8f,-1.69f,-151.79f), V(-19.32f,-1.69f,129.17f), V(-13.06f,-1.79f,68.07f),
                V(-13.66f,-1.69f,-27.19f), V(-14.09f,-1.69f,-235.07f), V(-22.04f,-1.79f,135.59f), V(-15.46f,-1.59f,-152.97f), V(-21.93f,-1.79f,133.53f), V(-22.3f,-1.79f,137.86f), V(-22.54f,-0.65f,129.12f), V(-12.04f,-0.71f,-228.63f), V(-14.73f,-1.69f,-82.52f),
                V(-14.4f,-1.69f,-76.69f), V(-41.54f,-1.79f,64.29f), V(-9.86f,-1.69f,-85.25f), V(-13.23f,-1.69f,-19.86f) }),
            new FwwObbMapRecord("map6", 6, 1, 13, "level12", V(-240.66f,-19.7f,-213.48f), V(285.47f,80.47f,206.66f), 3, 39, 3, false, false, V(-101.15f,45.03f,-159.87f),
                new Vector3[] {
                V(130.11f,0.01f,163.83f), V(-157.16f,-0.06f,-159.16f), V(-7.74f,6.4f,-40.86f) },
                new Vector3[] {
                V(-157.16f,-0.06f,-157.39f), V(130.11f,0.01f,163.83f) },
                new Vector3[] {
                V(-35.86f,0.1f,-79.57f), V(-20.67f,0.11f,157.93f), V(-29.37f,0.1f,-230.51f), V(11.77f,0.1f,-231.77f), V(4.54f,0.1f,13.95f), V(9.11f,0.0f,-228.05f), V(12.35f,0.1f,-226.61f), V(52.91f,0.2f,56.01f), V(6.22f,-0.05f,157.03f),
                V(-77.07f,0.1f,-134.87f), V(-24.85f,-0.29f,155.08f), V(-25.13f,0.1f,-235.01f), V(-30.54f,0.0f,-227.2f), V(-34.56f,0.1f,-68.84f), V(-26.23f,0.2f,154.07f), V(-26.41f,0.0f,-231.3f), V(-78.3f,0.2f,-141.58f), V(9.95f,0.1f,155.73f),
                V(-23.62f,0.1f,155.87f), V(-26.52f,0.1f,152.7f), V(-22.46f,0.0f,-236.25f), V(-2.73f,-0.13f,10.75f), V(12.43f,0.1f,151.97f), V(6.55f,0.0f,156.16f), V(10.5f,0.0f,153.26f), V(0.52f,0.1f,2.88f), V(-2.42f,0.1f,3.81f),
                V(3.63f,0.0f,157.68f), V(0.42f,0.1f,9.65f), V(8.86f,0.0f,-231.11f), V(52.75f,0.2f,62.78f), V(51.77f,0.2f,58.83f), V(-25.82f,0.5f,-233.22f), V(-37.74f,0.1f,-73.81f), V(-75.59f,0.2f,-138.63f), V(-76.98f,0.1f,-146.38f),
                V(52.88f,0.2f,53.1f), V(-33.48f,0.1f,-73.91f), V(8.53f,0.0f,154.04f) }),
            new FwwObbMapRecord("map7", 7, 1, 15, "level14", V(-289.93f,-61.99f,-247.43f), V(292.08f,99.89f,207.04f), 4, 34, 6, false, false, V(-101.15f,45.03f,-137.89f),
                new Vector3[] {
                V(17.14f,6.6f,17.86f), V(-180.75f,-0.06f,-184.28f), V(106.25f,0.01f,151.11f), V(-39.94f,6.89f,-172.1f) },
                new Vector3[] {
                V(-180.75f,-0.06f,-182.5f), V(106.25f,0.01f,151.11f) },
                new Vector3[] {
                V(10.67f,0.0f,-266.07f), V(1.43f,0.1f,123.12f), V(-4.82f,0.1f,132.16f), V(-1.02f,0.68f,125.38f), V(20.67f,0.1f,-19.6f), V(-40.21f,0.1f,128.92f), V(22.45f,0.1f,-24.66f), V(-31.27f,0.06f,-269.49f), V(-33.55f,0.2f,73.75f),
                V(35.61f,0.2f,-232.77f), V(3.74f,0.1f,-270.58f), V(-29.47f,0.0f,-268.85f), V(19.32f,0.1f,-25.6f), V(-33.51f,0.1f,130.22f), V(35.07f,0.2f,-229.05f), V(-36.16f,0.0f,129.37f), V(-43.71f,0.0f,120.68f), V(-50.03f,0.1f,-119.61f),
                V(-54.52f,0.1f,-129.07f), V(33.14f,0.2f,-236.51f), V(-2.86f,0.0f,127.75f), V(-26.9f,-0.93f,-270.69f), V(22.6f,0.1f,-22.19f), V(-27.13f,-0.04f,-270.55f), V(-4.71f,0.0f,129.47f), V(-26.68f,-1.19f,-270.47f), V(-6.65f,0.0f,132.16f),
                V(-49.92f,0.1f,-123.08f), V(8.18f,0.0f,-268.46f), V(-34.63f,0.2f,78.34f), V(-42.26f,0.1f,125.6f), V(1.85f,0.0f,-271.74f), V(-1.41f,0.1f,127.3f), V(-28.19f,-2.26f,-269.64f) }),
            new FwwObbMapRecord("map8", 8, 1, 16, "level15", V(-220.08f,-94.48f,-185.19f), V(283.15f,110.92f,252.84f), 5, 39, 6, false, false, V(-101.15f,42.2f,-130.94f),
                new Vector3[] {
                V(6.38f,6.51f,24.8f), V(139.11f,0.01f,122.98f), V(-121.22f,-0.06f,-181.1f), V(-53.98f,6.73f,-91.1f), V(-19.51f,0.0f,-32.74f) },
                new Vector3[] {
                V(139.11f,0.01f,122.98f), V(-121.22f,-0.06f,-179.32f) },
                new Vector3[] {
                V(-4.36f,0.1f,68.93f), V(-1.67f,0.0f,-206.83f), V(-64.93f,0.1f,-132.06f), V(-38.94f,0.0f,149.39f), V(-44.55f,0.0f,142.12f), V(-57.72f,0.1f,-133.61f), V(-36.92f,0.0f,149.57f), V(-28.59f,0.1f,-209.86f), V(-43.46f,0.0f,144.89f),
                V(1.64f,0.0f,-201.74f), V(-7.75f,0.0f,147.3f), V(-6.08f,0.1f,59.77f), V(-3.74f,0.1f,62.49f), V(-11.73f,0.0f,152.76f), V(-39.88f,-0.05f,147.82f), V(-31.54f,0.0f,-208.25f), V(-60.85f,0.1f,-136.48f), V(-0.86f,0.0f,-210.34f),
                V(-7.86f,0.1f,66.12f), V(-29.08f,0.34f,-205.7f), V(-28.94f,0.32f,-207.56f), V(-8.86f,0.0f,150.29f), V(0.34f,0.0f,-206.22f), V(-61.43f,0.1f,-128.99f), V(-8.29f,0.0f,148.97f), V(-59.72f,0.1f,-126.65f), V(-25.12f,0.0f,-211.89f),
                V(-0.66f,0.0f,-208.29f), V(-42.98f,0.0f,147.1f), V(-26.48f,0.0f,-210.46f), V(-29.46f,0.33f,-204.21f), V(-11.28f,0.0f,150.7f), V(-9.61f,0.0f,147.39f), V(-13.78f,3.68f,147.53f), V(-11.07f,0.0f,149.5f), V(-26.98f,0.0f,-208.55f),
                V(-41.69f,0.0f,148.55f), V(-9.61f,0.0f,151.84f), V(-1.82f,0.0f,-209.46f) }),
            new FwwObbMapRecord("map9", 9, 2, 17, "level16", V(-166.47f,-37.61f,-216.92f), V(359.77f,72.23f,207.94f), 5, 38, 12, false, false, V(-101.15f,42.2f,-146.18f),
                new Vector3[] {
                V(-1.44f,6.07f,34.89f), V(-2.96f,6.67f,-119.96f), V(-148.57f,-0.06f,-196.82f), V(136.74f,0.01f,133.78f), V(-53.14f,0.57f,-41.29f) },
                new Vector3[] {
                V(-148.57f,-0.06f,-195.04f), V(136.74f,0.01f,133.78f) },
                new Vector3[] {
                V(-35.84f,0.0f,-235.95f), V(-4.36f,-0.03f,-237.77f), V(-9.33f,0.0f,158.71f), V(-3.79f,0.0f,-235.38f), V(-6.5f,0.0f,153.18f), V(-14.94f,0.0f,160.94f), V(-31.98f,0.2f,-242.69f), V(-6.57f,0.0f,-238.54f), V(-36.2f,-0.32f,-238.1f),
                V(-4.25f,0.0f,149.2f), V(-9.8f,0.38f,-238.17f), V(-10.37f,0.0f,159.49f), V(13.84f,0.1f,72.95f), V(-16.44f,0.0f,159.88f), V(-8.96f,0.0f,152.68f), V(-12.14f,0.0f,160.09f), V(-6.11f,0.0f,154.42f), V(-6.19f,0.0f,-235.22f),
                V(11.16f,0.1f,-166.15f), V(13.77f,0.1f,-162.96f), V(-7.22f,0.0f,156.04f), V(-10.0f,0.0f,154.64f), V(-13.28f,0.0f,158.51f), V(-3.72f,0.0f,-234.48f), V(-8.65f,0.0f,157.99f), V(-3.71f,0.0f,-236.14f), V(-5.84f,0.0f,152.31f),
                V(10.35f,0.1f,77.18f), V(14.05f,0.1f,68.7f), V(-14.09f,0.0f,157.29f), V(-34.03f,0.2f,-238.87f), V(-4.65f,0.0f,150.95f), V(-11.61f,0.0f,-240.0f), V(-12.86f,1.66f,154.9f), V(12.81f,0.53f,-159.09f), V(-4.17f,0.0f,-236.53f),
                V(-7.06f,0.0f,149.63f), V(-32.81f,0.0f,-239.76f) }),
            new FwwObbMapRecord("map10", 10, 2, 18, "level17", V(-233.79f,-26.59f,-220.69f), V(284.72f,60.0f,198.31f), 6, 41, 48, false, false, V(-101.15f,42.2f,-119.53f),
                new Vector3[] {
                V(-53.25f,7.15f,-52.18f), V(-57.75f,5.21f,54.96f), V(-55.1f,7.28f,-154.55f), V(0.39f,0.0f,-51.01f), V(-172.14f,-0.06f,-180.99f), V(111.11f,0.01f,144.43f) },
                new Vector3[] {
                V(-172.14f,-0.06f,-179.22f), V(111.11f,0.01f,144.43f) },
                new Vector3[] {
                V(-61.4f,0.0f,139.42f), V(-45.74f,0.1f,-12.18f), V(-46.32f,0.1f,27.34f), V(-60.0f,0.0f,-240.81f), V(-61.5f,-1.07f,-242.3f), V(-44.4f,-0.26f,-95.7f), V(-57.69f,3.74f,-237.87f), V(-62.28f,0.0f,141.71f), V(-65.0f,0.1f,139.47f),
                V(-43.66f,-1.36f,-92.13f), V(-57.58f,0.0f,-241.37f), V(-60.51f,0.1f,-235.05f), V(-62.09f,0.0f,144.03f), V(-62.92f,0.0f,145.89f), V(-59.46f,-1.17f,-238.92f), V(-66.11f,0.0f,146.26f), V(-59.92f,0.1f,-233.83f), V(-66.68f,0.1f,144.23f),
                V(-45.12f,0.1f,-19.43f), V(-42.99f,-0.17f,-99.07f), V(-60.89f,0.0f,-238.1f), V(-42.51f,0.1f,-15.67f), V(-41.62f,0.1f,22.23f), V(-43.33f,0.1f,-124.95f), V(-61.26f,0.0f,-240.62f), V(-60.36f,-0.68f,-236.48f), V(-62.22f,0.81f,140.46f),
                V(-58.35f,0.0f,-234.67f), V(-40.35f,0.1f,-114.74f), V(-44.47f,0.1f,-117.42f), V(-60.41f,0.0f,-243.21f), V(-39.74f,0.1f,-120.26f), V(-57.61f,0.0f,-237.88f), V(-65.16f,0.1f,141.13f), V(-62.42f,0.0f,143.96f), V(-65.43f,0.1f,145.24f),
                V(-63.26f,0.0f,138.45f), V(-60.66f,0.0f,-233.97f), V(-66.55f,0.1f,142.68f), V(-60.69f,0.0f,-243.27f), V(-46.17f,0.1f,17.7f) }),
            new FwwObbMapRecord("map11", 11, 2, 19, "level18", V(-222.77f,-29.93f,-204.55f), V(303.07f,65.0f,221.18f), 5, 36, 20, false, false, V(-101.15f,42.2f,-106.58f),
                new Vector3[] {
                V(-16.82f,5.72f,-113.88f), V(-18.59f,5.28f,48.4f), V(-159.12f,-0.06f,-170.25f), V(-77.97f,0.0f,-36.31f), V(127.63f,0.01f,158.99f) },
                new Vector3[] {
                V(127.63f,0.01f,158.99f), V(-159.12f,-0.06f,-168.48f) },
                new Vector3[] {
                V(-76.37f,0.0f,168.44f), V(-34.16f,0.0f,-228.1f), V(-68.75f,0.0f,-224.04f), V(-75.09f,0.0f,169.43f), V(-72.63f,0.0f,174.44f), V(-37.06f,0.0f,168.43f), V(-76.18f,-0.99f,169.62f), V(-72.39f,0.0f,172.55f), V(-38.12f,-2.05f,173.02f),
                V(-28.08f,0.0f,-221.7f), V(-13.11f,0.1f,-155.14f), V(-76.42f,0.0f,167.8f), V(-25.38f,0.0f,-221.53f), V(-74.39f,0.0f,171.55f), V(-38.69f,0.0f,172.13f), V(-70.11f,0.0f,-222.16f), V(-73.21f,-1.03f,172.67f), V(-67.73f,0.0f,-226.78f),
                V(-35.89f,-1.07f,170.97f), V(-32.61f,0.0f,-225.47f), V(-45.35f,0.1f,87.67f), V(-67.55f,0.0f,-227.11f), V(-30.0f,0.0f,-227.45f), V(-27.22f,0.0f,-224.75f), V(-73.43f,0.0f,170.77f), V(-42.03f,0.1f,87.53f), V(-66.48f,0.0f,-228.55f),
                V(-27.25f,0.71f,-219.62f), V(-11.31f,0.37f,-147.93f), V(-38.76f,0.1f,81.75f), V(-69.11f,0.0f,-224.59f), V(-30.22f,0.0f,-223.42f), V(-14.38f,0.1f,-150.84f), V(-70.36f,0.0f,173.49f), V(-37.34f,0.0f,170.02f), V(-33.96f,-1.84f,169.21f) }),
            new FwwObbMapRecord("map12", 12, 2, 20, "level19", V(-242.18f,-29.64f,-225.75f), V(310.33f,60.0f,221.27f), 5, 33, 12, false, false, V(-101.15f,42.2f,-144.98f),
                new Vector3[] {
                V(-20.96f,0.0f,-163.81f), V(-25.11f,0.0f,88.03f), V(148.78f,0.01f,140.62f), V(-154.18f,-0.06f,-204.5f), V(-2.09f,6.06f,-37.57f) },
                new Vector3[] {
                V(-154.18f,-0.06f,-202.72f), V(148.78f,0.01f,140.62f) },
                new Vector3[] {
                V(-39.24f,-0.27f,-246.26f), V(-9.26f,0.0f,-248.99f), V(-38.17f,0.0f,-248.21f), V(-46.08f,1.6f,163.59f), V(-35.42f,0.0f,-249.82f), V(-48.37f,0.0f,162.94f), V(-5.34f,-0.92f,-248.18f), V(-44.64f,0.17f,171.08f), V(14.82f,0.1f,-77.18f),
                V(-3.24f,0.1f,-247.47f), V(12.49f,-0.58f,-73.71f), V(-43.95f,0.0f,168.73f), V(-46.93f,-0.94f,169.48f), V(-46.89f,3.13f,161.57f), V(-46.13f,0.0f,170.53f), V(-47.84f,-1.13f,167.61f), V(-42.06f,0.0f,168.96f), V(-2.75f,0.0f,-245.41f),
                V(-43.26f,-0.22f,172.31f), V(8.6f,-2.03f,-2.77f), V(-38.41f,0.0f,172.17f), V(-44.99f,1.34f,165.83f), V(-41.5f,0.0f,171.48f), V(-6.26f,0.1f,-249.35f), V(-37.97f,-1.22f,-249.47f), V(10.34f,0.1f,1.65f), V(-8.08f,0.0f,-247.66f),
                V(-47.58f,0.0f,168.8f), V(-48.68f,-0.42f,166.05f), V(-4.2f,0.0f,-246.59f), V(-47.63f,-1.13f,164.69f), V(-39.94f,0.0f,-248.5f), V(-35.97f,0.1f,-250.15f) }),
            new FwwObbMapRecord("map13", 13, 2, 21, "level20", V(-247.04f,-46.92f,-224.23f), V(368.21f,60.0f,227.91f), 6, 42, 12, false, false, V(-101.15f,42.2f,-144.98f),
                new Vector3[] {
                V(-69.17f,6.36f,-123.66f), V(-48.1f,0.0f,113.94f), V(139.16f,0.01f,156.43f), V(-170.37f,-0.06f,-188.73f), V(-20.0f,5.22f,54.35f), V(-47.79f,0.0f,-189.87f) },
                new Vector3[] {
                V(139.16f,0.01f,156.43f), V(-170.37f,-0.06f,-186.96f) },
                new Vector3[] {
                V(-21.01f,0.01f,176.98f), V(-25.83f,0.0f,176.42f), V(-8.5f,0.1f,84.89f), V(-23.34f,0.25f,178.46f), V(-20.34f,-0.92f,173.47f), V(-62.13f,0.0f,-249.66f), V(-20.63f,0.0f,-242.53f), V(-55.11f,-1.81f,-158.38f), V(-21.19f,-0.87f,-244.82f),
                V(-7.27f,-2.46f,86.15f), V(-61.36f,0.1f,177.69f), V(-65.8f,0.0f,-245.46f), V(-59.59f,0.26f,178.91f), V(-22.89f,0.35f,-244.54f), V(-51.78f,0.1f,-163.02f), V(-63.58f,0.0f,-250.56f), V(-5.68f,0.1f,90.34f), V(-61.84f,-1.77f,173.7f),
                V(-66.08f,0.0f,-247.11f), V(-24.4f,0.0f,177.41f), V(-23.88f,-0.31f,-245.74f), V(-18.33f,0.0f,171.69f), V(-62.56f,-0.72f,176.05f), V(-25.53f,0.0f,-245.29f), V(-53.97f,0.1f,-166.49f), V(-25.56f,0.0f,178.99f), V(-23.77f,0.0f,174.73f),
                V(-64.07f,-1.15f,-248.82f), V(-52.33f,0.1f,-157.28f), V(-65.32f,0.0f,-242.9f), V(-8.75f,-0.96f,89.0f), V(-21.47f,0.0f,174.75f), V(-63.86f,0.1f,171.63f), V(-61.95f,-1.5f,178.23f), V(-23.79f,0.0f,-245.08f), V(-21.53f,0.0f,-242.78f),
                V(-25.3f,0.0f,-247.39f), V(-22.92f,0.0f,176.13f), V(-21.55f,0.0f,172.65f), V(-66.11f,0.1f,-244.72f), V(-63.71f,0.0f,-247.52f), V(-27.96f,0.0f,-247.77f) }),
            new FwwObbMapRecord("map14", 14, 2, 22, "level21", V(-218.2f,-58.63f,-225.09f), V(311.85f,58.95f,227.54f), 5, 45, 9, false, true, V(-101.15f,47.3f,-125.38f),
                new Vector3[] {
                V(-161.24f,-0.06f,-196.19f), V(-11.38f,0.1f,-35.89f), V(-55.93f,6.58f,-127.2f), V(144.2f,-0.02f,153.24f), V(-62.91f,6.22f,48.45f) },
                new Vector3[] {
                V(144.2f,-0.02f,153.24f), V(-161.24f,-0.06f,-194.42f) },
                new Vector3[] {
                V(-50.37f,-0.81f,-247.68f), V(-25.74f,0.0f,177.32f), V(-51.42f,0.17f,-246.48f), V(-18.43f,0.0f,-244.73f), V(-59.57f,0.0f,176.19f), V(-61.3f,0.18f,171.53f), V(-46.08f,0.0f,-248.69f), V(-26.58f,0.0f,163.28f), V(-63.69f,0.1f,170.48f),
                V(-47.04f,0.1f,-173.69f), V(-25.3f,-0.26f,174.57f), V(-62.15f,0.1f,173.17f), V(-55.56f,0.1f,-241.36f), V(-50.33f,0.1f,93.94f), V(-60.28f,0.0f,176.74f), V(-48.36f,-1.45f,163.71f), V(-45.95f,0.1f,-177.38f), V(-51.22f,0.1f,96.8f),
                V(-19.65f,0.1f,-246.06f), V(-16.49f,-1.75f,-244.95f), V(-46.58f,0.0f,164.42f), V(-21.36f,0.0f,-247.88f), V(-53.05f,0.0f,-242.7f), V(-48.65f,0.0f,-246.2f), V(-23.39f,0.0f,177.19f), V(-50.6f,0.1f,102.53f), V(-25.13f,0.0f,175.81f),
                V(-16.41f,0.26f,-243.21f), V(-50.36f,-0.67f,100.0f), V(-60.89f,0.0f,173.38f), V(-51.68f,0.0f,-242.69f), V(-48.6f,-0.14f,-249.18f), V(-22.67f,0.0f,174.77f), V(-50.73f,0.0f,-244.53f), V(-50.74f,0.1f,164.18f), V(-62.8f,0.1f,171.95f),
                V(-60.95f,0.0f,174.68f), V(-13.83f,-0.86f,-242.74f), V(-48.83f,-0.8f,-172.83f), V(-22.09f,0.0f,174.22f), V(-47.82f,-0.48f,-176.47f), V(-47.33f,0.0f,-247.57f), V(-50.58f,0.0f,164.36f), V(-45.99f,0.1f,164.06f), V(-54.61f,-0.69f,-244.72f) }),
            new FwwObbMapRecord("map15", 15, 2, 23, "level22", V(-192.94f,-21.26f,-227.62f), V(304.39f,50.0f,216.04f), 3, 38, 3, false, false, V(-101.15f,40.88f,-118.73f),
                new Vector3[] {
                V(128.36f,0.01f,151.82f), V(-175.04f,-0.06f,-187.74f), V(-46.36f,6.7f,-43.01f) },
                new Vector3[] {
                V(128.36f,0.01f,151.82f), V(-175.04f,-0.06f,-185.96f) },
                new Vector3[] {
                V(-57.6f,0.0f,165.17f), V(-32.94f,0.0f,-240.01f), V(-58.78f,0.0f,159.78f), V(-58.26f,0.0f,156.48f), V(-56.76f,-1.14f,151.31f), V(-64.19f,0.1f,-90.69f), V(-32.5f,0.52f,-239.23f), V(-58.4f,0.0f,156.76f), V(-26.62f,0.0f,-248.53f),
                V(-29.18f,0.0f,-247.85f), V(-55.49f,0.0f,149.47f), V(-57.84f,0.0f,159.29f), V(-57.51f,-1.16f,6.67f), V(-33.36f,0.0f,-243.03f), V(-57.69f,0.0f,153.85f), V(-56.9f,0.0f,162.03f), V(-30.03f,-0.91f,-241.27f), V(-57.4f,-1.19f,167.42f),
                V(-60.2f,-1.37f,-87.56f), V(-56.76f,0.0f,166.64f), V(-36.49f,0.0f,-236.33f), V(-37.14f,0.0f,-236.45f), V(-29.68f,0.0f,-243.9f), V(-59.09f,0.1f,13.36f), V(-62.91f,0.1f,-83.05f), V(-28.4f,-1.46f,-243.34f), V(-35.12f,0.0f,-241.12f),
                V(-24.3f,0.0f,-248.49f), V(-58.87f,0.0f,163.84f), V(-58.07f,-1.18f,161.74f), V(-56.38f,0.0f,157.11f), V(-57.17f,0.0f,164.46f), V(-57.59f,0.0f,154.37f), V(-55.23f,0.0f,160.78f), V(-35.38f,-1.1f,-237.77f), V(-57.57f,0.1f,20.49f),
                V(-25.96f,0.0f,-246.49f), V(-32.69f,0.0f,-245.08f) })
        };

        public string ModuleName => "Pod_IIA_Regions1To2_ObbGroundTruthTable";
        public static IReadOnlyList<FwwObbMapRecord> AllMaps => ExactObbMaps;

        public void InitializeReadOnly()
        {
            for (int i = 0; i < ExactObbMaps.Length; i++)
            {
                FwwObbMapRecord rec = ExactObbMaps[i];
                if (rec.BoundsMax.x <= rec.BoundsMin.x || rec.BoundsMax.z <= rec.BoundsMin.z)
                    Debug.LogError("[Pod_IIA] Invalid OBB bounds on " + rec.MapName);
            }
        }

        public static bool TryResolveActiveMap(int expectedRegionId, out FwwObbMapRecord record)
        {
#if UNITY_6000_0_OR_NEWER
            var activeScene = UnityEngine.SceneManagement.SceneManager.GetActiveScene();
            return TryResolveMap(activeScene.buildIndex, activeScene.name, expectedRegionId, out record);
#else
            return TryResolveMap(Application.loadedLevel, Application.loadedLevelName, expectedRegionId, out record);
#endif
        }

        public static bool TryResolveMap(int buildIndex, string sceneName, int expectedRegionId, out FwwObbMapRecord record)
        {
            if (!string.IsNullOrEmpty(sceneName))
            {
                for (int i = 0; i < ExactObbMaps.Length; i++)
                {
                    if (string.Equals(ExactObbMaps[i].MapName, sceneName, StringComparison.OrdinalIgnoreCase))
                    {
                        record = ExactObbMaps[i];
                        return expectedRegionId <= 0 || record.RegionId == expectedRegionId;
                    }
                }
            }
            for (int i = 0; i < ExactObbMaps.Length; i++)
            {
                if (ExactObbMaps[i].BuildIndex == buildIndex)
                {
                    record = ExactObbMaps[i];
                    return expectedRegionId <= 0 || record.RegionId == expectedRegionId;
                }
            }
            record = default(FwwObbMapRecord);
            return false;
        }

        public static bool IsProtectedTutorialObject(GameObject go)
        {
            if (go == null) return false;
            Transform cur = go.transform;
            while (cur != null)
            {
                GameObject node = cur.gameObject;
                string t = node.tag;
                if (!string.IsNullOrEmpty(t) && (t.StartsWith("Tutorial", StringComparison.Ordinal) || t == "VideoTags" || t == "NoTag"))
                    return true;
                if (node.GetComponent(typeof(Tutorial)) != null || node.GetComponent(typeof(TutorialItem)) != null ||
                    node.GetComponent(typeof(TutorialTrigger)) != null || node.GetComponent(typeof(TutorialTriggerEvent)) != null ||
                    node.GetComponent(typeof(TutorialVideoViewItem)) != null || node.GetComponent(typeof(TutorialMessage)) != null)
                    return true;
                cur = cur.parent;
            }
            return false;
        }

        public static bool ViolatesCourtyardXZ(in FwwObbMapRecord map, float x, float z, List<Vector3> liveAnchors)
        {
            if (WithinSqXZ(map.VillagesAndSawmills, x, z, SawmillCourtyardMaxSqXZ)) return true;
            if (WithinSqXZ(map.CastlesAndBuildings, x, z, SawmillCourtyardMaxSqXZ)) return true;
            if (WithinSqXZ(map.WorkerTreesPositions, x, z, SawmillCourtyardMaxSqXZ)) return true;
            if (liveAnchors != null)
            {
                for (int i = 0; i < liveAnchors.Count; i++)
                {
                    float dx = x - liveAnchors[i].x;
                    float dz = z - liveAnchors[i].z;
                    if (dx * dx + dz * dz <= SawmillCourtyardMaxSqXZ) return true;
                }
            }
            return false;
        }

        private static bool WithinSqXZ(Vector3[] pts, float x, float z, float maxSq)
        {
            if (pts == null) return false;
            for (int i = 0; i < pts.Length; i++)
            {
                float dx = x - pts[i].x;
                float dz = z - pts[i].z;
                if (dx * dx + dz * dz <= maxSq) return true;
            }
            return false;
        }

        public static Color ClampCorridorLuminance(Color c, float ceiling = MaxCorridorLuminance)
        {
            float lum = 0.2126f * c.r + 0.7152f * c.g + 0.0722f * c.b;
            if (lum > ceiling && lum > 0.0001f)
            {
                float k = ceiling / lum;
                return new Color(c.r * k, c.g * k, c.b * k, c.a);
            }
            return c;
        }

        public static Material CreateEkol2Material(string matName, Color tint, Color fogColor, bool corridorClamp, bool alphaBlend)
        {
            Color safeTint = corridorClamp ? ClampCorridorLuminance(tint) : tint;
            string[] candidates = alphaBlend
                ? new string[] { "Universal Render Pipeline/Particles/Unlit", "Particles/Alpha Blended", "Legacy Shaders/Particles/Alpha Blended", "Mobile/Particles/Alpha Blended" }
                : new string[] { "Universal Render Pipeline/Simple Lit", "Universal Render Pipeline/Lit", "Mobile/VertexLit", "Legacy Shaders/VertexLit", "VertexLit", "Diffuse" };
            Shader sh = null;
            for (int i = 0; i < candidates.Length && sh == null; i++) sh = Shader.Find(candidates[i]);
            Material m = sh != null ? new Material(sh) : new Material(Shader.Find("Diffuse"));
            m.name = matName;
            m.color = safeTint;
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", safeTint);
            if (m.HasProperty("_BiomeGroundColor")) m.SetColor("_BiomeGroundColor", safeTint);
            if (m.HasProperty("_CorridorBasaltColor")) m.SetColor("_CorridorBasaltColor", ClampCorridorLuminance(safeTint));
            if (m.HasProperty("_SilverAshFogColor")) m.SetColor("_SilverAshFogColor", fogColor);
            if (m.HasProperty("_TerrainMasks")) m.SetVector("_TerrainMasks", new Vector4(corridorClamp ? 1f : 0f, 1f, MaxCorridorLuminance, 0f));
            return m;
        }

        public static MeshRenderer AttachZeroColliderMesh(Transform parent, string name, Mesh mesh, Material mat, Vector3 pos, Quaternion rot, Vector3 scale)
        {
            GameObject go = new GameObject(name);
            go.layer = IgnoreRaycastLayer;
            go.transform.parent = parent;
            go.transform.localPosition = pos;
            go.transform.localRotation = rot;
            go.transform.localScale = scale;
            MeshFilter mf = go.AddComponent<MeshFilter>();
            mf.sharedMesh = mesh;
            MeshRenderer mr = go.AddComponent<MeshRenderer>();
            mr.sharedMaterial = mat;
#if UNITY_6000_0_OR_NEWER
            mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            mr.receiveShadows = false;
#else
            mr.castShadows = false;
            mr.receiveShadows = false;
#endif
            return mr;
        }
    }
}
