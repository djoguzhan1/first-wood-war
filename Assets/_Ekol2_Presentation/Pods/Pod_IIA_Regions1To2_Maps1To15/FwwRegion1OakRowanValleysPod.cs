using System;
using System.Collections.Generic;
using UnityEngine;

namespace FirstWoodWar.Ekol2.Pods.Regions1To2
{
    [FirstWoodWar.Ekol2.Contracts.Ekol2Module("Pod_IIA", 11, 10)]
    public sealed class FwwRegion1OakRowanValleysPod : FirstWoodWar.Ekol2.Contracts.IEkol2PresentationModule
    {
        public string ModuleName => "Pod_IIA_Region1_OakAppleRowanValleys_Maps1To8";

        private sealed class FwwSawmillWaterWheelMotor : MonoBehaviour
        {
            public float DegreesPerSecond = 38f;
            private void Update() => transform.Rotate(0f, 0f, DegreesPerSecond * Time.deltaTime, Space.Self);
        }

        public void InitializeReadOnly()
        {
            if (FwwRegions1To2GroundTruthTable.TryResolveActiveMap(1, out FwwObbMapRecord map))
                BuildRegion1PresentationForMap(map);
        }

        public GameObject BuildRegion1PresentationForMap(FwwObbMapRecord map)
        {
            string rootName = "FWW_Ekol2_PodIIA_Region1_" + map.MapName + "_Idx" + map.BuildIndex;
            GameObject existing = GameObject.Find(rootName);
            if (existing != null) return existing;

            List<Vector3> liveAnchors = CollectLiveSceneAnchorsWithTutorialShield();
            GameObject root = new GameObject(rootName) { layer = FwwRegions1To2GroundTruthTable.IgnoreRaycastLayer };

            Color valleyFog = Color.Lerp(new Color(0.74f, 0.83f, 0.72f, 1f), new Color(0.55f, 0.59f, 0.63f, 1f), 0.20f);
            ApplySunlitValleyAtmosphere80To20(valleyFog, map.HasTutorialEntities);

            Material m0 = FwwRegions1To2GroundTruthTable.CreateEkol2Material("R1_OakValley_Layer0", new Color(0.31f, 0.48f, 0.24f, 1f), valleyFog, false, false);
            Material m1 = FwwRegions1To2GroundTruthTable.CreateEkol2Material("R1_OakValley_Layer1", new Color(0.42f, 0.45f, 0.31f, 1f), valleyFog, false, false);
            Material m2 = FwwRegions1To2GroundTruthTable.CreateEkol2Material("R1_OakValley_Layer2", new Color(0.36f, 0.44f, 0.39f, 1f), valleyFog, false, false);
            Material m3 = FwwRegions1To2GroundTruthTable.CreateEkol2Material("R1_OakValley_Layer3", new Color(0.49f, 0.57f, 0.61f, 1f), valleyFog, false, false);

            BuildFourLayer360ValleyRidges(root.transform, map, new Material[] { m0, m1, m2, m3 });
            PopulateOakAppleRowanBotanicalRim(root.transform, map, liveAnchors, valleyFog);
            BuildRiverbankSlateCrags(root.transform, map, liveAnchors, valleyFog);
            IntegrateWaterWheelSawmills(root.transform, map, liveAnchors, valleyFog);
            BuildEkol2CorridorReadabilityAndSunShafts(root.transform, map, liveAnchors, valleyFog);
            return root;
        }

        private static List<Vector3> CollectLiveSceneAnchorsWithTutorialShield()
        {
            List<Vector3> anchors = new List<Vector3>(64);
            UnityEngine.Object[] villages = UnityEngine.Object.FindObjectsOfType(typeof(VillageMain));
            if (villages != null)
                for (int i = 0; i < villages.Length; i++)
                    if (villages[i] is VillageMain vm && vm.gameObject != null) anchors.Add(vm.transform.position);

            UnityEngine.Object[] trees = UnityEngine.Object.FindObjectsOfType(typeof(WorkerTree));
            if (trees != null)
                for (int i = 0; i < trees.Length; i++)
                    if (trees[i] is WorkerTree wt && wt.gameObject != null) anchors.Add(wt.transform.position);

            UnityEngine.Object[] tutorials = UnityEngine.Object.FindObjectsOfType(typeof(TutorialItem));
            if (tutorials != null)
                for (int i = 0; i < tutorials.Length; i++)
                    if (tutorials[i] is TutorialItem ti && ti.gameObject != null && FwwRegions1To2GroundTruthTable.IsProtectedTutorialObject(ti.gameObject))
                        anchors.Add(ti.transform.position);

            return anchors;
        }

        private static void ApplySunlitValleyAtmosphere80To20(Color valleyFog, bool hasTutorial)
        {
            RenderSettings.ambientLight = Color.Lerp(new Color(0.46f, 0.49f, 0.41f, 1f), new Color(0.24f, 0.26f, 0.29f, 1f), 0.20f);
            if (!hasTutorial)
            {
                RenderSettings.fog = true;
                RenderSettings.fogColor = valleyFog;
                RenderSettings.fogDensity = 0.0014f;
            }
        }

        private static void BuildFourLayer360ValleyRidges(Transform root, FwwObbMapRecord map, Material[] mats)
        {
            Vector3 center = map.BoundsCenter;
            float rx = Mathf.Max(40f, 0.5f * map.BoundsSize.x);
            float rz = Mathf.Max(40f, 0.5f * map.BoundsSize.z);
            float baseY = Mathf.Min(0f, map.BoundsMin.y * 0.25f);
            int seed = map.BuildIndex * 17 + map.MapOrdinal * 31;

            float[] padInner = new float[] { 8f, 28f, 62f, 112f };
            float[] padOuter = new float[] { 30f, 66f, 118f, 184f };
            float[] crestHeights = new float[] { 16f, 34f, 62f, 98f };
            Color[] baseCols = new Color[]
            {
                new Color(0.24f, 0.39f, 0.19f, 1f), new Color(0.33f, 0.37f, 0.25f, 1f),
                new Color(0.29f, 0.36f, 0.33f, 1f), new Color(0.43f, 0.51f, 0.56f, 1f)
            };
            Color[] peakCols = new Color[]
            {
                new Color(0.48f, 0.64f, 0.32f, 1f), new Color(0.58f, 0.59f, 0.41f, 1f),
                new Color(0.54f, 0.61f, 0.55f, 1f), new Color(0.68f, 0.74f, 0.77f, 1f)
            };

            for (int layer = 0; layer < 4; layer++)
            {
                Mesh ringMesh = BuildProcedural360RidgeRingMesh(
                    56, rx + padInner[layer], rz + padInner[layer], rx + padOuter[layer], rz + padOuter[layer],
                    baseY - layer * 2.5f, crestHeights[layer], seed + layer * 53, baseCols[layer], peakCols[layer]);
                FwwRegions1To2GroundTruthTable.AttachZeroColliderMesh(
                    root, "R1_ValleyRidge360_L" + layer, ringMesh, mats[layer], new Vector3(center.x, 0f, center.z), Quaternion.identity, Vector3.one);
            }
        }

        private static Mesh BuildProcedural360RidgeRingMesh(
            int segments, float inRx, float inRz, float outRx, float outRz,
            float floorY, float crestH, int seed, Color footColor, Color crestColor)
        {
            Vector3[] verts = new Vector3[(segments + 1) * 3];
            Vector2[] uvs = new Vector2[verts.Length];
            Color[] cols = new Color[verts.Length];
            int[] tris = new int[segments * 12];
            float midRx = 0.5f * (inRx + outRx);
            float midRz = 0.5f * (inRz + outRz);

            for (int i = 0; i <= segments; i++)
            {
                float t = (float)i / segments;
                float ang = t * Mathf.PI * 2f;
                float ca = Mathf.Cos(ang);
                float sa = Mathf.Sin(ang);
                float undulation = 0.58f + 0.24f * Mathf.Sin(ang * 5f + seed * 0.37f) + 0.18f * Mathf.Cos(ang * 9f - seed * 0.21f);
                float peakY = floorY + crestH * Mathf.Clamp(undulation, 0.28f, 1.15f);

                int b0 = i * 3;
                verts[b0] = new Vector3(ca * inRx, floorY, sa * inRz);
                verts[b0 + 1] = new Vector3(ca * midRx, peakY, sa * midRz);
                verts[b0 + 2] = new Vector3(ca * outRx, floorY - 6f, sa * outRz);
                uvs[b0] = new Vector2(t * 8f, 0f); uvs[b0 + 1] = new Vector2(t * 8f, 0.5f); uvs[b0 + 2] = new Vector2(t * 8f, 1f);
                cols[b0] = footColor; cols[b0 + 1] = crestColor; cols[b0 + 2] = Color.Lerp(footColor, crestColor, 0.35f);

                if (i < segments)
                {
                    int n0 = (i + 1) * 3; int ti = i * 12;
                    tris[ti] = b0; tris[ti + 1] = b0 + 1; tris[ti + 2] = n0 + 1;
                    tris[ti + 3] = b0; tris[ti + 4] = n0 + 1; tris[ti + 5] = n0;
                    tris[ti + 6] = b0 + 1; tris[ti + 7] = b0 + 2; tris[ti + 8] = n0 + 2;
                    tris[ti + 9] = b0 + 1; tris[ti + 10] = n0 + 2; tris[ti + 11] = n0 + 1;
                }
            }

            Mesh mesh = new Mesh { name = "FwwR1_Ridge360_" + seed, vertices = verts, uv = uvs, colors = cols, triangles = tris };
            mesh.RecalculateNormals();
            mesh.RecalculateBounds();
            return mesh;
        }

        private static void PopulateOakAppleRowanBotanicalRim(
            Transform root, FwwObbMapRecord map, List<Vector3> liveAnchors, Color valleyFog)
        {
            Mesh oakMesh = BuildProceduralTreeGrovesMesh(new Color(0.25f, 0.49f, 0.19f, 1f), new Color(0.45f, 0.66f, 0.25f, 1f), 5.6f, 3.8f);
            Mesh appleMesh = BuildProceduralTreeGrovesMesh(new Color(0.30f, 0.53f, 0.22f, 1f), new Color(0.84f, 0.33f, 0.29f, 1f), 4.4f, 3.2f);
            Mesh rowanMesh = BuildProceduralTreeGrovesMesh(new Color(0.28f, 0.46f, 0.20f, 1f), new Color(0.89f, 0.39f, 0.16f, 1f), 5.1f, 2.7f);

            Material oakMat = FwwRegions1To2GroundTruthTable.CreateEkol2Material("R1_OakCanopy", new Color(0.34f, 0.56f, 0.24f, 1f), valleyFog, false, false);
            Material appleMat = FwwRegions1To2GroundTruthTable.CreateEkol2Material("R1_AppleCanopy", new Color(0.48f, 0.58f, 0.28f, 1f), valleyFog, false, false);
            Material rowanMat = FwwRegions1To2GroundTruthTable.CreateEkol2Material("R1_RowanCanopy", new Color(0.56f, 0.46f, 0.22f, 1f), valleyFog, false, false);

            Vector3 c = map.BoundsCenter;
            float rx = 0.5f * map.BoundsSize.x + 12f;
            float rz = 0.5f * map.BoundsSize.z + 12f;

            for (int i = 0; i < 36; i++)
            {
                float ang = (i / 36f) * Mathf.PI * 2f + map.MapOrdinal * 0.19f;
                float px = c.x + Mathf.Cos(ang) * (rx + (i % 3) * 4.5f);
                float pz = c.z + Mathf.Sin(ang) * (rz + ((i + 1) % 3) * 4.5f);
                if (FwwRegions1To2GroundTruthTable.ViolatesCourtyardXZ(in map, px, pz, liveAnchors)) continue;

                int sp = i % 3;
                Mesh m = sp == 0 ? oakMesh : (sp == 1 ? appleMesh : rowanMesh);
                Material mat = sp == 0 ? oakMat : (sp == 1 ? appleMat : rowanMat);
                string spName = sp == 0 ? "Oak_" : (sp == 1 ? "Apple_" : "Rowan_");
                float sc = 0.9f + (i % 5) * 0.14f;
                FwwRegions1To2GroundTruthTable.AttachZeroColliderMesh(
                    root, "R1_Grove_" + spName + i, m, mat, new Vector3(px, 0f, pz), Quaternion.Euler(0f, i * 47f, 0f), new Vector3(sc, sc, sc));
            }
        }

        private static Mesh BuildProceduralTreeGrovesMesh(Color leafBase, Color accentCrown, float height, float radius)
        {
            const int sides = 7;
            Vector3[] verts = new Vector3[sides * 3 + 2];
            Vector2[] uvs = new Vector2[verts.Length];
            Color[] cols = new Color[verts.Length];
            List<int> tris = new List<int>(96);
            Color bark = new Color(0.24f, 0.17f, 0.11f, 1f);
            float trunkR = radius * 0.16f;
            float crownBaseY = height * 0.34f;

            for (int i = 0; i < sides; i++)
            {
                float a = (i / (float)sides) * Mathf.PI * 2f;
                float cx = Mathf.Cos(a); float sz = Mathf.Sin(a);
                verts[i] = new Vector3(cx * trunkR, 0f, sz * trunkR);
                verts[sides + i] = new Vector3(cx * trunkR * 0.72f, crownBaseY + 0.4f, sz * trunkR * 0.72f);
                cols[i] = bark; cols[sides + i] = bark;
                uvs[i] = new Vector2(i / (float)sides, 0f); uvs[sides + i] = new Vector2(i / (float)sides, 0.4f);
                int nx = (i + 1) % sides;
                tris.Add(i); tris.Add(sides + i); tris.Add(sides + nx);
                tris.Add(i); tris.Add(sides + nx); tris.Add(nx);
            }

            int cRing = sides * 2; int cBot = cRing + sides; int cTop = cBot + 1;
            verts[cBot] = new Vector3(0f, crownBaseY - 0.2f, 0f);
            verts[cTop] = new Vector3(0f, height, 0f);
            cols[cBot] = leafBase; cols[cTop] = accentCrown;
            uvs[cBot] = new Vector2(0.5f, 0.45f); uvs[cTop] = new Vector2(0.5f, 1f);

            for (int i = 0; i < sides; i++)
            {
                float a = (i / (float)sides) * Mathf.PI * 2f + 0.25f;
                float lobe = 0.88f + 0.16f * Mathf.Sin(a * 3f);
                verts[cRing + i] = new Vector3(Mathf.Cos(a) * radius * lobe, height * 0.64f, Mathf.Sin(a) * radius * lobe);
                cols[cRing + i] = Color.Lerp(leafBase, accentCrown, (i % 2 == 0) ? 0.65f : 0.25f);
                uvs[cRing + i] = new Vector2(i / (float)sides, 0.72f);
                int nx = (i + 1) % sides;
                tris.Add(cBot); tris.Add(cRing + nx); tris.Add(cRing + i);
                tris.Add(cRing + i); tris.Add(cRing + nx); tris.Add(cTop);
            }

            Mesh m = new Mesh { name = "FwwR1_BotanicalTree", vertices = verts, uv = uvs, colors = cols, triangles = tris.ToArray() };
            m.RecalculateNormals();
            m.RecalculateBounds();
            return m;
        }

        private static void BuildRiverbankSlateCrags(
            Transform root, FwwObbMapRecord map, List<Vector3> liveAnchors, Color valleyFog)
        {
            Mesh cragMesh = BuildFacetedCragMesh();
            Material cragMat = FwwRegions1To2GroundTruthTable.CreateEkol2Material("R1_RiverbankCrag", new Color(0.32f, 0.35f, 0.34f, 1f), valleyFog, false, false);

            Vector3 pA = map.CastlesAndBuildings.Length > 0 ? map.CastlesAndBuildings[0] : map.BoundsMin;
            Vector3 pB = map.CastlesAndBuildings.Length > 1 ? map.CastlesAndBuildings[1] : map.BoundsMax;
            Vector3 mid = 0.5f * (pA + pB);
            Vector3 dir = (pB - pA).normalized;
            Vector3 riverAxis = new Vector3(-dir.z, 0f, dir.x);

            for (int i = -9; i <= 9; i++)
            {
                if (i == 0) continue;
                float bankSign = (i % 2 == 0) ? 1f : -1f;
                Vector3 pos = mid + riverAxis * (i * 14.5f) + dir * (bankSign * 9.5f + Mathf.Sin(i * 1.3f) * 3.2f);
                pos.y = -0.35f;
                if (FwwRegions1To2GroundTruthTable.ViolatesCourtyardXZ(in map, pos.x, pos.z, liveAnchors)) continue;

                float sx = 2.1f + Mathf.Abs(i % 3) * 0.85f;
                float sy = 1.4f + Mathf.Abs((i + 1) % 3) * 0.65f;
                FwwRegions1To2GroundTruthTable.AttachZeroColliderMesh(
                    root, "R1_RiverCrag_" + (i + 9), cragMesh, cragMat, pos, Quaternion.Euler(0f, i * 37f, 0f), new Vector3(sx, sy, sx * 0.82f));
            }
        }

        private static Mesh BuildFacetedCragMesh()
        {
            Vector3[] verts = new Vector3[]
            {
                new Vector3(0f, 1.55f, 0f), new Vector3(1.1f, 0.45f, 0.2f), new Vector3(0.35f, 0.55f, 1.05f), new Vector3(-0.95f, 0.48f, 0.65f),
                new Vector3(-1.05f, 0.38f, -0.55f), new Vector3(-0.15f, 0.52f, -1.08f), new Vector3(0.88f, 0.42f, -0.72f), new Vector3(0f, -0.35f, 0f)
            };
            Color wet = new Color(0.16f, 0.18f, 0.19f, 1f);
            Color top = new Color(0.46f, 0.51f, 0.42f, 1f);
            Color[] cols = new Color[] { top, wet, top, wet, wet, top, wet, wet };
            Vector2[] uvs = new Vector2[verts.Length];
            for (int i = 0; i < verts.Length; i++) uvs[i] = new Vector2(verts[i].x * 0.5f + 0.5f, verts[i].z * 0.5f + 0.5f);
            int[] tris = new int[] { 0,2,1, 0,3,2, 0,4,3, 0,5,4, 0,6,5, 0,1,6, 7,1,2, 7,2,3, 7,3,4, 7,4,5, 7,5,6, 7,6,1 };
            Mesh m = new Mesh { name = "FwwR1_FacetedRiverCrag", vertices = verts, uv = uvs, colors = cols, triangles = tris };
            m.RecalculateNormals();
            m.RecalculateBounds();
            return m;
        }

        private static void IntegrateWaterWheelSawmills(
            Transform root, FwwObbMapRecord map, List<Vector3> liveAnchors, Color valleyFog)
        {
            Mesh wheelMesh = BuildWaterWheelAndFlumeMesh(true);
            Mesh flumeMesh = BuildWaterWheelAndFlumeMesh(false);
            Material timberMat = FwwRegions1To2GroundTruthTable.CreateEkol2Material("R1_Sawmill_WaterWheel", new Color(0.42f, 0.29f, 0.17f, 1f), valleyFog, false, false);

            for (int i = 0; i < map.VillagesAndSawmills.Length; i++)
            {
                if (map.IsCastleSlot(i)) continue;
                Vector3 millPos = map.VillagesAndSawmills[i];
                const float safeOffset = 3.75f; // XZ^2 = 14.0625f > 9.0f (3.0m courtyard clear!)
                Vector3 wheelWorld = millPos + new Vector3(safeOffset, 0.85f, 0f);
                if (FwwRegions1To2GroundTruthTable.ViolatesCourtyardXZ(in map, wheelWorld.x, wheelWorld.z, liveAnchors))
                    wheelWorld = millPos + new Vector3(0f, 0.85f, safeOffset);

                FwwRegions1To2GroundTruthTable.AttachZeroColliderMesh(
                    root, "R1_saw_mill_1_Flume_" + i, flumeMesh, timberMat, wheelWorld + new Vector3(0f, 0.55f, 0f), Quaternion.identity, Vector3.one);
                MeshRenderer wheelMr = FwwRegions1To2GroundTruthTable.AttachZeroColliderMesh(
                    root, "R1_saw_mill_1_WaterWheel_" + i, wheelMesh, timberMat, wheelWorld, Quaternion.identity, Vector3.one);
                wheelMr.gameObject.AddComponent<FwwSawmillWaterWheelMotor>();
            }
        }

        private static Mesh BuildWaterWheelAndFlumeMesh(bool isWheel)
        {
            List<Vector3> v = new List<Vector3>(32);
            List<int> t = new List<int>(72);
            if (isWheel)
            {
                for (int i = 0; i < 8; i++)
                {
                    float a0 = (i / 8f) * Mathf.PI * 2f; float a1 = a0 + 0.24f; int b = v.Count;
                    v.Add(new Vector3(Mathf.Cos(a0) * 0.45f, Mathf.Sin(a0) * 0.45f, -0.28f));
                    v.Add(new Vector3(Mathf.Cos(a0) * 1.45f, Mathf.Sin(a0) * 1.45f, -0.28f));
                    v.Add(new Vector3(Mathf.Cos(a1) * 1.45f, Mathf.Sin(a1) * 1.45f, 0.28f));
                    v.Add(new Vector3(Mathf.Cos(a1) * 0.45f, Mathf.Sin(a1) * 0.45f, 0.28f));
                    t.Add(b); t.Add(b + 1); t.Add(b + 2); t.Add(b); t.Add(b + 2); t.Add(b + 3);
                    t.Add(b); t.Add(b + 2); t.Add(b + 1); t.Add(b); t.Add(b + 3); t.Add(b + 2);
                }
            }
            else
            {
                v.Add(new Vector3(-1.8f, 0.6f, -0.35f)); v.Add(new Vector3(1.8f, 0.35f, -0.35f));
                v.Add(new Vector3(1.8f, 0.35f, 0.35f)); v.Add(new Vector3(-1.8f, 0.6f, 0.35f));
                t.Add(0); t.Add(2); t.Add(1); t.Add(0); t.Add(3); t.Add(2);
            }
            Vector2[] uvs = new Vector2[v.Count];
            for (int i = 0; i < uvs.Length; i++) uvs[i] = new Vector2(v[i].x * 0.25f + 0.5f, v[i].y * 0.25f + 0.5f);
            Mesh m = new Mesh { name = isWheel ? "FwwR1_WaterWheel" : "FwwR1_MillFlume", vertices = v.ToArray(), uv = uvs, triangles = t.ToArray() };
            m.RecalculateNormals();
            m.RecalculateBounds();
            return m;
        }

        private static void BuildEkol2CorridorReadabilityAndSunShafts(
            Transform root, FwwObbMapRecord map, List<Vector3> liveAnchors, Color valleyFog)
        {
            Color corridorDark = FwwRegions1To2GroundTruthTable.ClampCorridorLuminance(new Color(0.13f, 0.14f, 0.12f, 1f), 0.18f);
            Material corridorMat = FwwRegions1To2GroundTruthTable.CreateEkol2Material("R1_Ekol2_CorridorFloor", corridorDark, valleyFog, true, false);
            Material shaftMat = FwwRegions1To2GroundTruthTable.CreateEkol2Material("R1_SunRefractionShaft", new Color(0.96f, 0.89f, 0.62f, 0.14f), valleyFog, false, true);

            Mesh stripMesh = BuildQuadRibbonMesh(5.5f, 18f);
            Vector3 c0 = map.CastlesAndBuildings.Length > 0 ? map.CastlesAndBuildings[0] : map.BoundsMin;
            Vector3 c1 = map.CastlesAndBuildings.Length > 1 ? map.CastlesAndBuildings[1] : map.BoundsMax;

            for (int i = 1; i <= 5; i++)
            {
                Vector3 p = Vector3.Lerp(c0, c1, i / 6f);
                if (!FwwRegions1To2GroundTruthTable.ViolatesCourtyardXZ(in map, p.x, p.z, liveAnchors))
                    FwwRegions1To2GroundTruthTable.AttachZeroColliderMesh(
                        root, "R1_CorridorBasaltApron_" + i, stripMesh, corridorMat, new Vector3(p.x, -0.04f, p.z), Quaternion.LookRotation((c1 - c0).normalized, Vector3.up), Vector3.one);

                if (!map.HasTutorialEntities && i % 2 == 1)
                    FwwRegions1To2GroundTruthTable.AttachZeroColliderMesh(
                        root, "R1_SunRefractionBeam_" + i, stripMesh, shaftMat, new Vector3(p.x + 18f, 16f, p.z - 14f), Quaternion.Euler(52f, -32f, 0f), new Vector3(1.6f, 1f, 2.2f));
            }
        }

        private static Mesh BuildQuadRibbonMesh(float halfW, float halfL)
        {
            Vector3[] verts = new Vector3[] { new Vector3(-halfW, 0f, -halfL), new Vector3(halfW, 0f, -halfL), new Vector3(halfW, 0f, halfL), new Vector3(-halfW, 0f, halfL) };
            Vector2[] uvs = new Vector2[] { Vector2.zero, Vector2.right, Vector2.one, Vector2.up };
            Mesh m = new Mesh { name = "FwwR1_QuadRibbon", vertices = verts, uv = uvs, triangles = new int[] { 0, 2, 1, 0, 3, 2 } };
            m.RecalculateNormals();
            m.RecalculateBounds();
            return m;
        }
    }
}
