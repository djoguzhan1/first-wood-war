using System;
using System.Collections.Generic;
using UnityEngine;

namespace FirstWoodWar.Ekol2.Pods.Regions1To2
{
    [FirstWoodWar.Ekol2.Contracts.Ekol2Module("Pod_IIA", 11, 10)]
    public sealed class FwwRegion2StonehengeMarshPod : FirstWoodWar.Ekol2.Contracts.IEkol2PresentationModule
    {
        public string ModuleName => "Pod_IIA_Region2_StonehengeMarsh_Maps9To15";

        private sealed class FwwBronzeSteamFlywheelMotor : MonoBehaviour
        {
            public float SpinSpeed = 54f;
            private void Update() => transform.Rotate(SpinSpeed * Time.deltaTime, 0f, 0f, Space.Self);
        }

        public void InitializeReadOnly()
        {
            if (FwwRegions1To2GroundTruthTable.TryResolveActiveMap(2, out FwwObbMapRecord map))
                BuildRegion2PresentationForMap(map);
        }

        public GameObject BuildRegion2PresentationForMap(FwwObbMapRecord map)
        {
            string rootName = "FWW_Ekol2_PodIIA_Region2_" + map.MapName + "_Idx" + map.BuildIndex;
            GameObject existing = GameObject.Find(rootName);
            if (existing != null) return existing;

            List<Vector3> liveAnchors = CollectLiveSceneAnchors();
            GameObject root = new GameObject(rootName) { layer = FwwRegions1To2GroundTruthTable.IgnoreRaycastLayer };

            Color coolMarshMist = new Color(0.33f, 0.42f, 0.45f, 1f);
            RenderSettings.fog = true;
            RenderSettings.fogColor = coolMarshMist;
            RenderSettings.fogDensity = map.IsStonehengeMap ? 0.0024f : 0.0021f;
            RenderSettings.ambientLight = new Color(0.22f, 0.27f, 0.30f, 1f);

            BuildFourLayer360PeatBog(root.transform, map, coolMarshMist);
            BuildMegalithicCirclesAndStonehenge(root.transform, map, liveAnchors, coolMarshMist);
            BuildWitheredBogRootArches(root.transform, map, liveAnchors, coolMarshMist);
            IntegrateBasaltMossyBronzeSteamSawmills(root.transform, map, liveAnchors, coolMarshMist);
            BuildAmberEclipseHaloAndPeatCorridors(root.transform, map, liveAnchors, coolMarshMist);
            return root;
        }

        private static List<Vector3> CollectLiveSceneAnchors()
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

            return anchors;
        }

        private static void BuildFourLayer360PeatBog(Transform root, FwwObbMapRecord map, Color mistColor)
        {
            Vector3 center = map.BoundsCenter;
            float rx = Mathf.Max(45f, 0.5f * map.BoundsSize.x);
            float rz = Mathf.Max(45f, 0.5f * map.BoundsSize.z);
            float baseY = Mathf.Min(-0.6f, map.BoundsMin.y * 0.22f);
            int seed = map.BuildIndex * 23 + map.MapOrdinal * 41;

            Color peatShelf = FwwRegions1To2GroundTruthTable.ClampCorridorLuminance(new Color(0.11f, 0.14f, 0.12f, 1f), 0.18f);
            Material[] mats = new Material[]
            {
                FwwRegions1To2GroundTruthTable.CreateEkol2Material("R2_PeatBog_L0", peatShelf, mistColor, true, false),
                FwwRegions1To2GroundTruthTable.CreateEkol2Material("R2_PeatBog_L1", new Color(0.18f, 0.24f, 0.20f, 1f), mistColor, false, false),
                FwwRegions1To2GroundTruthTable.CreateEkol2Material("R2_PeatBog_L2", new Color(0.23f, 0.30f, 0.29f, 1f), mistColor, false, false),
                FwwRegions1To2GroundTruthTable.CreateEkol2Material("R2_PeatBog_L3", new Color(0.28f, 0.36f, 0.39f, 1f), mistColor, false, false)
            };

            float[] inPad = new float[] { 6f, 26f, 58f, 108f };
            float[] outPad = new float[] { 28f, 60f, 112f, 178f };
            float[] heights = new float[] { 7.5f, 19f, 38f, 68f };

            for (int l = 0; l < 4; l++)
            {
                Mesh ring = BuildPeatRingMesh(52, rx + inPad[l], rz + inPad[l], rx + outPad[l], rz + outPad[l], baseY - l * 1.8f, heights[l], seed + l * 37);
                FwwRegions1To2GroundTruthTable.AttachZeroColliderMesh(
                    root, "R2_PeatBog360_L" + l, ring, mats[l], new Vector3(center.x, 0f, center.z), Quaternion.identity, Vector3.one);
            }
        }

        private static Mesh BuildPeatRingMesh(int segs, float inX, float inZ, float outX, float outZ, float floorY, float h, int seed)
        {
            Vector3[] verts = new Vector3[(segs + 1) * 3];
            Vector2[] uvs = new Vector2[verts.Length];
            Color[] cols = new Color[verts.Length];
            int[] tris = new int[segs * 12];
            Color bogLow = new Color(0.09f, 0.12f, 0.11f, 1f);
            Color mossCrest = new Color(0.24f, 0.34f, 0.25f, 1f);

            for (int i = 0; i <= segs; i++)
            {
                float t = i / (float)segs;
                float a = t * Mathf.PI * 2f;
                float ca = Mathf.Cos(a); float sa = Mathf.Sin(a);
                float wave = 0.52f + 0.28f * Mathf.Sin(a * 6f + seed * 0.29f) + 0.20f * Mathf.Cos(a * 11f - seed * 0.17f);
                int b = i * 3;
                verts[b] = new Vector3(ca * inX, floorY, sa * inZ);
                verts[b + 1] = new Vector3(ca * 0.5f * (inX + outX), floorY + h * wave, sa * 0.5f * (inZ + outZ));
                verts[b + 2] = new Vector3(ca * outX, floorY - 4.5f, sa * outZ);
                uvs[b] = new Vector2(t * 6f, 0f); uvs[b + 1] = new Vector2(t * 6f, 0.5f); uvs[b + 2] = new Vector2(t * 6f, 1f);
                cols[b] = bogLow; cols[b + 1] = mossCrest; cols[b + 2] = bogLow;

                if (i < segs)
                {
                    int n = (i + 1) * 3; int ti = i * 12;
                    tris[ti] = b; tris[ti + 1] = b + 1; tris[ti + 2] = n + 1;
                    tris[ti + 3] = b; tris[ti + 4] = n + 1; tris[ti + 5] = n;
                    tris[ti + 6] = b + 1; tris[ti + 7] = b + 2; tris[ti + 8] = n + 2;
                    tris[ti + 9] = b + 1; tris[ti + 10] = n + 2; tris[ti + 11] = n + 1;
                }
            }
            Mesh m = new Mesh { name = "FwwR2_PeatRing_" + seed, vertices = verts, uv = uvs, colors = cols, triangles = tris };
            m.RecalculateNormals();
            m.RecalculateBounds();
            return m;
        }

        private static void BuildMegalithicCirclesAndStonehenge(
            Transform root, FwwObbMapRecord map, List<Vector3> liveAnchors, Color mistColor)
        {
            Mesh menhirMesh = BuildMossySarsenBoxMesh(1.35f, 6.2f, 0.85f, 0.78f);
            Mesh lintelMesh = BuildMossySarsenBoxMesh(3.8f, 0.95f, 1.05f, 0.96f);
            Material sarsenMat = FwwRegions1To2GroundTruthTable.CreateEkol2Material("R2_MossySarsenMegalith", new Color(0.34f, 0.39f, 0.35f, 1f), mistColor, false, false);

            Vector3 center = map.BoundsCenter;
            if (map.IsStonehengeMap)
            {
                float sarsenR = Mathf.Max(52f, 0.32f * Mathf.Min(map.BoundsSize.x, map.BoundsSize.z));
                for (int i = 0; i < 15; i++)
                {
                    float ang = (i / 15f) * Mathf.PI * 2f;
                    Vector3 radial = new Vector3(Mathf.Cos(ang), 0f, Mathf.Sin(ang));
                    Vector3 tangent = new Vector3(-radial.z, 0f, radial.x);
                    Vector3 baseCenter = new Vector3(center.x, 0f, center.z) + radial * sarsenR;
                    Vector3 leftPos = baseCenter - tangent * 1.15f;
                    Vector3 rightPos = baseCenter + tangent * 1.15f;
                    if (FwwRegions1To2GroundTruthTable.ViolatesCourtyardXZ(in map, leftPos.x, leftPos.z, liveAnchors) ||
                        FwwRegions1To2GroundTruthTable.ViolatesCourtyardXZ(in map, rightPos.x, rightPos.z, liveAnchors))
                        continue;

                    Quaternion rot = Quaternion.LookRotation(radial, Vector3.up);
                    FwwRegions1To2GroundTruthTable.AttachZeroColliderMesh(root, "Stonehenge_OrthostatL_" + i, menhirMesh, sarsenMat, leftPos, rot, new Vector3(1.1f, 1.25f, 1.1f));
                    FwwRegions1To2GroundTruthTable.AttachZeroColliderMesh(root, "Stonehenge_OrthostatR_" + i, menhirMesh, sarsenMat, rightPos, rot, new Vector3(1.1f, 1.25f, 1.1f));
                    FwwRegions1To2GroundTruthTable.AttachZeroColliderMesh(root, "Stonehenge_Lintel_" + i, lintelMesh, sarsenMat, baseCenter + new Vector3(0f, 7.55f, 0f), rot, Vector3.one);
                }

                Vector3 heelPos = new Vector3(center.x + sarsenR + 24f, 0f, center.z + 18f);
                if (!FwwRegions1To2GroundTruthTable.ViolatesCourtyardXZ(in map, heelPos.x, heelPos.z, liveAnchors))
                    FwwRegions1To2GroundTruthTable.AttachZeroColliderMesh(root, "Stonehenge_SolsticeHeelStone", menhirMesh, sarsenMat, heelPos, Quaternion.Euler(8f, 34f, -5f), new Vector3(1.5f, 1.45f, 1.4f));
            }
            else
            {
                SpawnStandingStoneRing(root, map, liveAnchors, menhirMesh, sarsenMat, new Vector3(map.BoundsMin.x + 28f, 0f, center.z), 13.5f, 8, "FlankWest");
                SpawnStandingStoneRing(root, map, liveAnchors, menhirMesh, sarsenMat, new Vector3(map.BoundsMax.x - 32f, 0f, center.z), 14.5f, 9, "FlankEast");
            }
        }

        private static void SpawnStandingStoneRing(
            Transform root, FwwObbMapRecord map, List<Vector3> liveAnchors, Mesh mesh, Material mat, Vector3 ringCenter, float radius, int count, string suffix)
        {
            for (int i = 0; i < count; i++)
            {
                float a = (i / (float)count) * Mathf.PI * 2f;
                Vector3 p = ringCenter + new Vector3(Mathf.Cos(a) * radius, -0.25f, Mathf.Sin(a) * radius);
                if (FwwRegions1To2GroundTruthTable.ViolatesCourtyardXZ(in map, p.x, p.z, liveAnchors)) continue;
                FwwRegions1To2GroundTruthTable.AttachZeroColliderMesh(
                    root, "R2_Menhir_" + suffix + "_" + i, mesh, mat, p, Quaternion.Euler((i % 2 == 0) ? 4f : -3f, a * Mathf.Rad2Deg, 0f), new Vector3(1f, 0.78f + (i % 3) * 0.22f, 1f));
            }
        }

        private static Mesh BuildMossySarsenBoxMesh(float w, float h, float d, float topTaper)
        {
            float hw = w * 0.5f; float hd = d * 0.5f; float tw = hw * topTaper; float td = hd * topTaper;
            Vector3[] verts = new Vector3[]
            {
                new Vector3(-hw, 0f, -hd), new Vector3(hw, 0f, -hd), new Vector3(hw, 0f, hd), new Vector3(-hw, 0f, hd),
                new Vector3(-tw, h * 0.45f, -td), new Vector3(tw, h * 0.45f, -td), new Vector3(tw, h * 0.45f, td), new Vector3(-tw, h * 0.45f, td),
                new Vector3(-tw * 0.92f, h, -td * 0.92f), new Vector3(tw * 0.92f, h, -td * 0.92f), new Vector3(tw * 0.92f, h, td * 0.92f), new Vector3(-tw * 0.92f, h, td * 0.92f)
            };
            Color foot = new Color(0.12f, 0.14f, 0.12f, 1f);
            Color moss = new Color(0.22f, 0.42f, 0.23f, 1f);
            Color top = new Color(0.46f, 0.49f, 0.47f, 1f);
            Color[] cols = new Color[] { foot, foot, foot, foot, moss, moss, moss, moss, top, top, top, top };
            Vector2[] uvs = new Vector2[12];
            for (int i = 0; i < 12; i++) uvs[i] = new Vector2((i % 4) / 3f, i / 8f);
            int[] tris = new int[] { 0,4,5, 0,5,1, 1,5,6, 1,6,2, 2,6,7, 2,7,3, 3,7,4, 3,4,0, 4,8,9, 4,9,5, 5,9,10, 5,10,6, 6,10,11, 6,11,7, 7,11,8, 7,8,4, 8,11,10, 8,10,9 };
            Mesh m = new Mesh { name = "FwwR2_MossySarsen", vertices = verts, uv = uvs, colors = cols, triangles = tris };
            m.RecalculateNormals();
            m.RecalculateBounds();
            return m;
        }

        private static void BuildWitheredBogRootArches(Transform root, FwwObbMapRecord map, List<Vector3> liveAnchors, Color mistColor)
        {
            Mesh archMesh = BuildTwistedRootArchMesh(9.5f, 5.4f);
            Material barkMat = FwwRegions1To2GroundTruthTable.CreateEkol2Material("R2_WitheredRootArch", new Color(0.24f, 0.20f, 0.16f, 1f), mistColor, false, false);
            Vector3 c = map.BoundsCenter;
            for (int i = 0; i < 10; i++)
            {
                float a = (i / 10f) * Mathf.PI * 2f + 0.35f;
                Vector3 pos = new Vector3(c.x + Mathf.Cos(a) * (0.42f * map.BoundsSize.x), -0.3f, c.z + Mathf.Sin(a) * (0.42f * map.BoundsSize.z));
                if (!FwwRegions1To2GroundTruthTable.ViolatesCourtyardXZ(in map, pos.x, pos.z, liveAnchors))
                    FwwRegions1To2GroundTruthTable.AttachZeroColliderMesh(root, "R2_WitheredRootArch_" + i, archMesh, barkMat, pos, Quaternion.Euler(0f, a * Mathf.Rad2Deg + 90f, 0f), Vector3.one);
            }
        }

        private static Mesh BuildTwistedRootArchMesh(float span, float archHeight)
        {
            const int steps = 8; const int sides = 5;
            Vector3[] verts = new Vector3[(steps + 1) * sides];
            Vector2[] uvs = new Vector2[verts.Length];
            List<int> tris = new List<int>(steps * sides * 6);
            for (int s = 0; s <= steps; s++)
            {
                float u = s / (float)steps;
                float x = Mathf.Lerp(-span * 0.5f, span * 0.5f, u);
                float y = 4f * archHeight * u * (1f - u);
                float zTwist = Mathf.Sin(u * Mathf.PI * 2f) * 0.55f;
                float r = Mathf.Lerp(0.68f, 0.32f, Mathf.Abs(u - 0.5f) * 1.4f);
                for (int k = 0; k < sides; k++)
                {
                    float ang = (k / (float)sides) * Mathf.PI * 2f + u * 2.2f;
                    int idx = s * sides + k;
                    verts[idx] = new Vector3(x, y + Mathf.Sin(ang) * r, zTwist + Mathf.Cos(ang) * r);
                    uvs[idx] = new Vector2(u * 3f, k / (float)sides);
                    if (s < steps)
                    {
                        int nx = (k + 1) % sides;
                        int c0 = s * sides + k; int c1 = s * sides + nx; int n0 = (s + 1) * sides + k; int n1 = (s + 1) * sides + nx;
                        tris.Add(c0); tris.Add(n0); tris.Add(n1); tris.Add(c0); tris.Add(n1); tris.Add(c1);
                    }
                }
            }
            Mesh m = new Mesh { name = "FwwR2_TwistedRootArch", vertices = verts, uv = uvs, triangles = tris.ToArray() };
            m.RecalculateNormals();
            m.RecalculateBounds();
            return m;
        }

        private static void IntegrateBasaltMossyBronzeSteamSawmills(Transform root, FwwObbMapRecord map, List<Vector3> liveAnchors, Color mistColor)
        {
            Mesh basaltPilingMesh = BuildMossySarsenBoxMesh(0.95f, 2.8f, 0.95f, 0.92f);
            Mesh bronzeBoilerMesh = BuildMossySarsenBoxMesh(1.9f, 2.3f, 1.5f, 0.86f);
            Mesh flywheelMesh = BuildCoronalAnnulusMesh(0.35f, 1.05f, 14, new Color(0.58f, 0.45f, 0.22f, 1f), new Color(0.28f, 0.49f, 0.40f, 1f));

            Material basaltMat = FwwRegions1To2GroundTruthTable.CreateEkol2Material(
                "R2_BasaltPiling", FwwRegions1To2GroundTruthTable.ClampCorridorLuminance(new Color(0.14f, 0.15f, 0.17f, 1f)), mistColor, true, false);
            Material bronzeMat = FwwRegions1To2GroundTruthTable.CreateEkol2Material("R2_MossyBronzeBoiler", new Color(0.42f, 0.44f, 0.27f, 1f), mistColor, false, false);

            for (int i = 0; i < map.VillagesAndSawmills.Length; i++)
            {
                if (map.IsCastleSlot(i)) continue;
                Vector3 vPos = map.VillagesAndSawmills[i];
                const float safeDist = 3.80f; // XZ^2 = 14.44f > 9.0f (3.0m unobstructed courtyard!)
                Vector3 rigPos = vPos + new Vector3(-safeDist, -0.35f, 0f);
                if (FwwRegions1To2GroundTruthTable.ViolatesCourtyardXZ(in map, rigPos.x, rigPos.z, liveAnchors))
                    rigPos = vPos + new Vector3(0f, -0.35f, safeDist);

                FwwRegions1To2GroundTruthTable.AttachZeroColliderMesh(root, "R2_SteamSawmill_BasaltPileA_" + i, basaltPilingMesh, basaltMat, rigPos + new Vector3(-0.6f, 0f, -0.5f), Quaternion.identity, Vector3.one);
                FwwRegions1To2GroundTruthTable.AttachZeroColliderMesh(root, "R2_SteamSawmill_BasaltPileB_" + i, basaltPilingMesh, basaltMat, rigPos + new Vector3(0.6f, 0f, 0.5f), Quaternion.identity, Vector3.one);
                FwwRegions1To2GroundTruthTable.AttachZeroColliderMesh(root, "R2_SteamSawmill_BronzeBoiler_" + i, bronzeBoilerMesh, bronzeMat, rigPos + new Vector3(0f, 1.4f, 0f), Quaternion.identity, Vector3.one);
                MeshRenderer fw = FwwRegions1To2GroundTruthTable.AttachZeroColliderMesh(
                    root, "R2_SteamSawmill_Flywheel_" + i, flywheelMesh, bronzeMat, rigPos + new Vector3(1.05f, 2.35f, 0f), Quaternion.Euler(0f, 0f, 90f), Vector3.one);
                fw.gameObject.AddComponent<FwwBronzeSteamFlywheelMotor>();
            }
        }

        private static void BuildAmberEclipseHaloAndPeatCorridors(Transform root, FwwObbMapRecord map, List<Vector3> liveAnchors, Color mistColor)
        {
            Mesh haloMesh = BuildCoronalAnnulusMesh(9.5f, 22.0f, 40, new Color(0.98f, 0.68f, 0.19f, 0.52f), new Color(0.85f, 0.42f, 0.10f, 0.04f));
            Material haloMat = FwwRegions1To2GroundTruthTable.CreateEkol2Material("R2_AmberEclipseHalo", new Color(0.96f, 0.64f, 0.18f, 0.44f), mistColor, false, true);
            Vector3 c = map.BoundsCenter;
            FwwRegions1To2GroundTruthTable.AttachZeroColliderMesh(
                root, "R2_AmberEclipseCoronalHalo", haloMesh, haloMat, new Vector3(c.x + 88f, 92f, c.z + 110f), Quaternion.Euler(38f, 215f, 0f), Vector3.one);

            Color peatCorridor = FwwRegions1To2GroundTruthTable.ClampCorridorLuminance(new Color(0.11f, 0.13f, 0.12f, 1f), 0.18f);
            Material corridorMat = FwwRegions1To2GroundTruthTable.CreateEkol2Material("R2_PeatCorridorFloor", peatCorridor, mistColor, true, false);
            Mesh corridorDisc = BuildCoronalAnnulusMesh(0.01f, 7.5f, 16, peatCorridor, peatCorridor);

            Vector3 p0 = map.CastlesAndBuildings.Length > 0 ? map.CastlesAndBuildings[0] : map.BoundsMin;
            Vector3 p1 = map.CastlesAndBuildings.Length > 1 ? map.CastlesAndBuildings[1] : map.BoundsMax;
            for (int i = 1; i <= 6; i++)
            {
                Vector3 stepPos = Vector3.Lerp(p0, p1, i / 7f);
                if (!FwwRegions1To2GroundTruthTable.ViolatesCourtyardXZ(in map, stepPos.x, stepPos.z, liveAnchors))
                    FwwRegions1To2GroundTruthTable.AttachZeroColliderMesh(
                        root, "R2_PeatCorridorPatch_" + i, corridorDisc, corridorMat, new Vector3(stepPos.x, -0.05f, stepPos.z), Quaternion.identity, Vector3.one);
            }
        }

        private static Mesh BuildCoronalAnnulusMesh(float innerR, float outerR, int segs, Color innerCol, Color outerCol)
        {
            Vector3[] verts = new Vector3[(segs + 1) * 2];
            Vector2[] uvs = new Vector2[verts.Length];
            Color[] cols = new Color[verts.Length];
            int[] tris = new int[segs * 12];
            for (int i = 0; i <= segs; i++)
            {
                float t = i / (float)segs; float a = t * Mathf.PI * 2f;
                float ca = Mathf.Cos(a); float sa = Mathf.Sin(a); int b = i * 2;
                verts[b] = new Vector3(ca * innerR, 0f, sa * innerR);
                verts[b + 1] = new Vector3(ca * outerR, 0f, sa * outerR);
                uvs[b] = new Vector2(t, 0f); uvs[b + 1] = new Vector2(t, 1f);
                cols[b] = innerCol; cols[b + 1] = outerCol;
                if (i < segs)
                {
                    int n = (i + 1) * 2; int ti = i * 12;
                    tris[ti] = b; tris[ti + 1] = b + 1; tris[ti + 2] = n + 1;
                    tris[ti + 3] = b; tris[ti + 4] = n + 1; tris[ti + 5] = n;
                    tris[ti + 6] = b; tris[ti + 7] = n + 1; tris[ti + 8] = b + 1;
                    tris[ti + 9] = b; tris[ti + 10] = n; tris[ti + 11] = n + 1;
                }
            }
            Mesh m = new Mesh { name = "FwwR2_Annulus", vertices = verts, uv = uvs, colors = cols, triangles = tris };
            m.RecalculateNormals();
            m.RecalculateBounds();
            return m;
        }
    }
}
