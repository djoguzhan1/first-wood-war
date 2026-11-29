using System;
using System.Collections.Generic;
using FirstWoodWar.Ekol2.Contracts;
using UnityEngine;

namespace FirstWoodWar.Ekol2.Pods.Region3
{
    [FirstWoodWar.Ekol2.Contracts.Ekol2Module("Pod_IIB", 17, 20)]
    public sealed class FwwRegion3bNorthernFjordPod : IEkol2PresentationModule
    {
        private const int LayerIgnoreRaycast = 2;
        private const float BasaltCorridorMaxLum = 0.18f;

        private sealed class FjordMistAndWaterDriver : MonoBehaviour
        {
            public Transform OuterMistRing;
            public Transform InnerMistRing;
            public Material WaterMaterial;
            private float _phase;

            private void Update()
            {
                float dt = Time.deltaTime;
                _phase += dt * 0.35f;
                if (OuterMistRing != null) OuterMistRing.Rotate(0f, dt * 0.65f, 0f, Space.Self);
                if (InnerMistRing != null) InnerMistRing.Rotate(0f, -dt * 0.95f, 0f, Space.Self);
                if (WaterMaterial != null && WaterMaterial.HasProperty("_MainTex"))
                {
                    WaterMaterial.mainTextureOffset = new Vector2(_phase * 0.012f, Mathf.Sin(_phase) * 0.008f);
                }
            }
        }

        public string ModuleName => "Pod_IIB.Region3bNorthernFjord(Maps21To25)";

        public void InitializeReadOnly()
        {
            FwwRegion3MapRecord record = FwwRegion3GroundTruthTable.ResolveActiveSceneRecord();
            if (record != null && record.IsFjordSubRegion) ConstructNorthernFjordScene(record);
        }

        public GameObject ConstructNorthernFjordScene(FwwRegion3MapRecord map)
        {
            if (map == null || !map.IsFjordSubRegion) return null;
            string rootName = "FWW_Ekol2_PodIIB_Region3b_" + map.MapName;
            GameObject existing = GameObject.Find(rootName);
            if (existing != null) return existing;

            GameObject root = CreateLayer2Node(rootName, null, Vector3.zero);
            FjordMistAndWaterDriver driver = root.AddComponent<FjordMistAndWaterDriver>();
            ApplySubArcticFjordLighting(root.transform, map);
            BuildFourLayerFjordCliffsZeroGap(root.transform, map);
            BuildMistyFjordLakeAndLochSilhouettes(root.transform, map, driver);
            BuildWetBasaltCorridorTrim(root.transform, map);
            return root;
        }

        private static void ApplySubArcticFjordLighting(Transform parent, FwwRegion3MapRecord map)
        {
            RenderSettings.ambientLight = FwwRegion3GroundTruthTable.ClampCorridorLuminance(
                new Color(0.075f, 0.105f, 0.135f, 1.0f), 0.11f);
#if UNITY_6000_0_OR_NEWER
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
#endif
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.ExponentialSquared;
            RenderSettings.fogColor = new Color(0.165f, 0.205f, 0.245f, 1.0f);
            RenderSettings.fogDensity = 0.00125f;

            Vector3 center = map.BoundsCenter;
            GameObject sunObj = CreateLayer2Node("FjordLowArcticCoronaLight", parent, center + new Vector3(-160f, 185f, 150f));
            sunObj.transform.rotation = Quaternion.Euler(29f, 138f, 0f);
            Light key = sunObj.AddComponent<Light>();
            key.type = LightType.Directional;
            key.color = new Color(0.92f, 0.90f, 0.80f, 1.0f);
            key.intensity = 0.86f;
            key.shadows = LightShadows.Soft;

            GameObject fillObj = CreateLayer2Node("FjordGlacialBounceLight", parent, center + new Vector3(150f, 120f, -160f));
            fillObj.transform.rotation = Quaternion.Euler(42f, -42f, 0f);
            Light fill = fillObj.AddComponent<Light>();
            fill.type = LightType.Directional;
            fill.color = new Color(0.22f, 0.34f, 0.42f, 1.0f);
            fill.intensity = 0.34f;
            fill.shadows = LightShadows.None;
        }

        private static void BuildFourLayerFjordCliffsZeroGap(Transform parent, FwwRegion3MapRecord map)
        {
            Vector3 center = new Vector3(map.BoundsCenter.x, 0f, map.BoundsCenter.z);
            float baseR = map.OuterEnvelopeRadius;
            float abyssBottomY = map.BoundsMin.y - 54f;
            float seed = map.BuildIndex * 2.17f;

            AttachProceduralMesh("FjordCliff_L0_AbyssalPlinth360", parent, center,
                BuildColumnarFjordWallMesh(80, baseR - 8f, baseR + 46f, abyssBottomY, 16f, 8f, seed + 0.5f, true),
                CreateFjordMaterial("Mat_R3b_L0_AbyssalPlinth", new Color(0.08f, 0.10f, 0.12f, 1f), true));

            AttachProceduralMesh("FjordCliff_L1_ColumnarBasalt360", parent, center,
                BuildColumnarFjordWallMesh(96, baseR + 36f, baseR + 124f, abyssBottomY - 8f, 78f, 34f, seed + 1.8f, true),
                CreateFjordMaterial("Mat_R3b_L1_ColumnarBasalt", new Color(0.10f, 0.12f, 0.15f, 1f), true));

            AttachProceduralMesh("FjordCliff_L2_SeaStacksAndHeadlands360", parent, center,
                BuildColumnarFjordWallMesh(88, baseR + 110f, baseR + 250f, abyssBottomY - 14f, 142f, 56f, seed + 4.1f, false),
                CreateFjordMaterial("Mat_R3b_L2_Headlands", new Color(0.13f, 0.16f, 0.20f, 1f), false));

            AttachProceduralMesh("FjordCliff_L3_ZeroGapHorizonWall360", parent, center,
                BuildZeroGapHorizonCrownMesh(72, baseR + 232f, baseR + 440f, abyssBottomY - 26f, 235f, seed + 7.3f),
                CreateFjordMaterial("Mat_R3b_L3_ZeroGapCrown", new Color(0.15f, 0.19f, 0.24f, 1f), false));
        }

        private static void BuildMistyFjordLakeAndLochSilhouettes(
            Transform parent, FwwRegion3MapRecord map, FjordMistAndWaterDriver driver)
        {
            float waterY = map.NativeWaterCount > 0 ? -9.5f : Mathf.Min(-11.0f, map.BoundsMin.y * 0.14f);
            Vector3 lakeOrigin = new Vector3(map.BoundsCenter.x, waterY, map.BoundsCenter.z);
            float innerWaterR = map.OuterEnvelopeRadius * 0.84f;
            float outerWaterR = map.OuterEnvelopeRadius + 390f;

            Material waterMat = CreateFjordMaterial("Mat_R3b_FjordLakeSilhouette", new Color(0.055f, 0.095f, 0.125f, 1.0f), true);
            driver.WaterMaterial = waterMat;
            AttachProceduralMesh("FjordLochWaterSheet360", parent, lakeOrigin,
                BuildAnnularRibbonMesh("Proc_FjordLakeAnnulus", 80, innerWaterR, outerWaterR, 0f, -1.2f, 0f, 0f), waterMat);

            Material mistMat = CreateFjordMaterial("Mat_R3b_SilverAshMist", new Color(0.14f, 0.17f, 0.19f, 1f), true);
            driver.InnerMistRing = AttachProceduralMesh("FjordMistRibbon_Inner", parent, lakeOrigin + new Vector3(0f, 4.2f, 0f),
                BuildAnnularRibbonMesh("Proc_LochMistInner", 64, innerWaterR + 22f, innerWaterR + 86f, 0f, 5.5f, 5.5f, map.BuildIndex * 0.9f), mistMat).transform;
            driver.OuterMistRing = AttachProceduralMesh("FjordMistRibbon_Outer", parent, lakeOrigin + new Vector3(0f, 9.8f, 0f),
                BuildAnnularRibbonMesh("Proc_LochMistOuter", 64, innerWaterR + 95f, innerWaterR + 205f, 0f, 9.0f, 9.0f, map.BuildIndex * 1.7f), mistMat).transform;
        }

        private static void BuildWetBasaltCorridorTrim(Transform parent, FwwRegion3MapRecord map)
        {
            Color wetBasalt = FwwRegion3GroundTruthTable.ClampCorridorLuminance(new Color(0.105f, 0.120f, 0.138f, 1.0f), BasaltCorridorMaxLum);
            Material basaltMat = CreateFjordMaterial("Mat_R3b_WetBasaltCorridor", wetBasalt, true);
            Mesh kerbSlabMesh = BuildWetBasaltKerbClusterMesh(5.8f, 1.15f, map.BuildIndex);
            GameObject corridorGroup = CreateLayer2Node("WetBasaltCorridorKerbGroup", parent, Vector3.zero);
            Vector3 mapCenter = map.BoundsCenter;

            for (int i = 0; i < map.PathSwitchers.Length; i++)
            {
                Vector3 p = map.PathSwitchers[i].Position;
                Vector3 radial = new Vector3(p.x - mapCenter.x, 0f, p.z - mapCenter.z);
                radial = radial.sqrMagnitude < 0.01f ? Vector3.right : radial.normalized;
                GameObject slab = AttachProceduralMesh("WetBasaltKerb_S" + i, corridorGroup.transform, p + radial * 14.5f + new Vector3(0f, -0.35f, 0f), kerbSlabMesh, basaltMat);
                slab.transform.rotation = Quaternion.LookRotation(radial, Vector3.up);
            }

            for (int i = 0; i < map.VillagesAndSawmills.Length; i++)
            {
                FwwRegion3EntityAnchor v = map.VillagesAndSawmills[i];
                if (v.IsCastle) continue;
                Vector3 radial = new Vector3(v.Position.x - mapCenter.x, 0f, v.Position.z - mapCenter.z);
                radial = radial.sqrMagnitude < 0.01f ? Vector3.forward : radial.normalized;
                GameObject plinth = AttachProceduralMesh("WetBasaltPlinth_V" + i, corridorGroup.transform, v.Position + radial * 19.0f + new Vector3(0f, -0.45f, 0f), kerbSlabMesh, basaltMat);
                plinth.transform.rotation = Quaternion.LookRotation(-radial, Vector3.up);
            }
        }

        private static Mesh BuildColumnarFjordWallMesh(
            int segments, float innerR, float outerR, float abyssY,
            float cliffHeight, float cragAmp, float seed, bool steppedColumns)
        {
            int stride = segments + 1;
            Vector3[] verts = new Vector3[stride * 3];
            Vector2[] uvs = new Vector2[verts.Length];
            Color[] cols = new Color[verts.Length];
            int[] tris = new int[segments * 12];
            float crestR = Mathf.Lerp(innerR, outerR, 0.38f);

            for (int i = 0; i <= segments; i++)
            {
                float u = (float)i / segments, ang = u * Mathf.PI * 2f;
                float qAng = steppedColumns ? Mathf.Floor(ang * 24f) / 24f : ang;
                float ridge = Mathf.Abs(Mathf.Sin(qAng * 6f + seed)) * cragAmp + Mathf.Cos(ang * 11f - seed) * (cragAmp * 0.35f);
                float c = Mathf.Cos(ang), s = Mathf.Sin(ang);

                verts[i] = new Vector3(c * innerR, abyssY, s * innerR);
                verts[stride + i] = new Vector3(c * crestR, cliffHeight + ridge, s * crestR);
                verts[stride * 2 + i] = new Vector3(c * outerR, abyssY - 12f, s * outerR);
                uvs[i] = new Vector2(u * 16f, 0f); uvs[stride + i] = new Vector2(u * 16f, 0.65f); uvs[stride * 2 + i] = new Vector2(u * 16f, 1f);
                cols[i] = new Color(0.06f, 0.08f, 0.10f, 1f); cols[stride + i] = new Color(0.15f, 0.17f, 0.20f, 1f); cols[stride * 2 + i] = new Color(0.05f, 0.07f, 0.09f, 1f);
            }

            int ti = 0;
            for (int i = 0; i < segments; i++)
            {
                int a0 = i, a1 = i + 1, b0 = stride + i, b1 = stride + i + 1, c0 = stride * 2 + i, c1 = stride * 2 + i + 1;
                tris[ti++] = a0; tris[ti++] = b0; tris[ti++] = b1; tris[ti++] = a0; tris[ti++] = b1; tris[ti++] = a1;
                tris[ti++] = b0; tris[ti++] = c0; tris[ti++] = c1; tris[ti++] = b0; tris[ti++] = c1; tris[ti++] = b1;
            }
            return FinalizeMesh("Proc_ColumnarFjordWall360", verts, uvs, tris, cols);
        }

        private static Mesh BuildZeroGapHorizonCrownMesh(
            int segments, float innerR, float outerR, float floorY, float minCrownY, float seed)
        {
            int stride = segments + 1;
            Vector3[] verts = new Vector3[stride * 3];
            Vector2[] uvs = new Vector2[verts.Length];
            int[] tris = new int[segments * 12];
            float midR = Mathf.Lerp(innerR, outerR, 0.52f);

            for (int i = 0; i <= segments; i++)
            {
                float u = (float)i / segments, ang = u * Mathf.PI * 2f;
                float c = Mathf.Cos(ang), s = Mathf.Sin(ang);
                float peakY = minCrownY + 42f * Mathf.Abs(Mathf.Sin(ang * 5f + seed)) + 18f * Mathf.Cos(ang * 9f);
                verts[i] = new Vector3(c * innerR, floorY, s * innerR);
                verts[stride + i] = new Vector3(c * midR, peakY, s * midR);
                verts[stride * 2 + i] = new Vector3(c * outerR, floorY - 30f, s * outerR);
                uvs[i] = new Vector2(u * 10f, 0f); uvs[stride + i] = new Vector2(u * 10f, 0.7f); uvs[stride * 2 + i] = new Vector2(u * 10f, 1f);
            }

            int ti = 0;
            for (int i = 0; i < segments; i++)
            {
                int a0 = i, a1 = i + 1, b0 = stride + i, b1 = stride + i + 1, c0 = stride * 2 + i, c1 = stride * 2 + i + 1;
                tris[ti++] = a0; tris[ti++] = b0; tris[ti++] = b1; tris[ti++] = a0; tris[ti++] = b1; tris[ti++] = a1;
                tris[ti++] = b0; tris[ti++] = c0; tris[ti++] = c1; tris[ti++] = b0; tris[ti++] = c1; tris[ti++] = b1;
            }
            return FinalizeMesh("Proc_ZeroGapFjordHorizon360", verts, uvs, tris, null);
        }

        private static Mesh BuildAnnularRibbonMesh(
            string name, int segments, float r0, float r1, float y0, float y1, float waveAmp, float phase)
        {
            int stride = segments + 1;
            Vector3[] verts = new Vector3[stride * 2];
            Vector2[] uvs = new Vector2[verts.Length];
            int[] tris = new int[segments * 6];
            for (int i = 0; i <= segments; i++)
            {
                float u = (float)i / segments, ang = u * Mathf.PI * 2f;
                float lift = waveAmp > 0f ? Mathf.Sin(ang * 6f + phase) * waveAmp : 0f;
                verts[i] = new Vector3(Mathf.Cos(ang) * r0, y0 + lift * 0.4f, Mathf.Sin(ang) * r0);
                verts[stride + i] = new Vector3(Mathf.Cos(ang) * r1, y1 + lift, Mathf.Sin(ang) * r1);
                uvs[i] = new Vector2(u * 14f, 0f); uvs[stride + i] = new Vector2(u * 14f, 2f);
            }
            int ti = 0;
            for (int i = 0; i < segments; i++)
            {
                int a0 = i, a1 = i + 1, b0 = stride + i, b1 = stride + i + 1;
                tris[ti++] = a0; tris[ti++] = b0; tris[ti++] = b1; tris[ti++] = a0; tris[ti++] = b1; tris[ti++] = a1;
            }
            return FinalizeMesh(name, verts, uvs, tris, null);
        }

        private static Mesh BuildWetBasaltKerbClusterMesh(float radius, float height, int seed)
        {
            const int sides = 6;
            Vector3[] v = new Vector3[sides * 2 + 1];
            Vector2[] uv = new Vector2[v.Length];
            int[] tris = new int[sides * 9];
            v[sides * 2] = new Vector3(0f, height * 1.12f, 0f);
            uv[sides * 2] = new Vector2(0.5f, 0.5f);
            for (int i = 0; i < sides; i++)
            {
                float ang = (i / (float)sides) * Mathf.PI * 2f + seed * 0.13f;
                float r = radius * (i % 2 == 0 ? 1.0f : 0.82f);
                float x = Mathf.Cos(ang) * r, z = Mathf.Sin(ang) * r;
                v[i] = new Vector3(x, 0f, z);
                v[sides + i] = new Vector3(x * 0.86f, height, z * 0.86f);
                uv[i] = uv[sides + i] = new Vector2(x / radius * 0.5f + 0.5f, z / radius * 0.5f + 0.5f);
            }
            int ti = 0;
            for (int i = 0; i < sides; i++)
            {
                int n = (i + 1) % sides;
                tris[ti++] = i; tris[ti++] = sides + i; tris[ti++] = sides + n;
                tris[ti++] = i; tris[ti++] = sides + n; tris[ti++] = n;
                tris[ti++] = sides + i; tris[ti++] = sides * 2; tris[ti++] = sides + n;
            }
            return FinalizeMesh("Proc_WetBasaltHexSlab", v, uv, tris, null);
        }

        private static Mesh FinalizeMesh(string name, Vector3[] v, Vector2[] uv, int[] t, Color[] cols)
        {
            Mesh m = new Mesh { name = name, vertices = v, uv = uv };
            if (cols != null) m.colors = cols;
            m.triangles = t;
            m.RecalculateNormals();
            m.RecalculateBounds();
            return m;
        }

        private static Material CreateFjordMaterial(string name, Color color, bool enforceCorridorCeiling)
        {
            Color safe = enforceCorridorCeiling ? FwwRegion3GroundTruthTable.ClampCorridorLuminance(color, BasaltCorridorMaxLum) : color;
            Shader sh = Shader.Find("Universal Render Pipeline/Lit") ?? Shader.Find("Diffuse") ?? Shader.Find("VertexLit");
            Material mat = new Material(sh) { name = name, color = safe };
            if (mat.HasProperty("_BaseColor")) mat.SetColor("_BaseColor", safe);
            if (mat.HasProperty("_BiomeGroundColor")) mat.SetColor("_BiomeGroundColor", safe);
            if (mat.HasProperty("_CorridorBasaltColor")) mat.SetColor("_CorridorBasaltColor", safe);
            if (mat.HasProperty("_SilverAshFogColor")) mat.SetColor("_SilverAshFogColor", new Color(0.55f, 0.59f, 0.64f, 1f));
            if (mat.HasProperty("_TerrainMasks")) mat.SetVector("_TerrainMasks", new Vector4(enforceCorridorCeiling ? 1f : 0f, 1f, BasaltCorridorMaxLum, 0f));
            return mat;
        }

        private static GameObject CreateLayer2Node(string name, Transform parent, Vector3 localPos)
        {
            GameObject go = new GameObject(name) { layer = LayerIgnoreRaycast };
#if UNITY_6000_0_OR_NEWER
            if (parent != null) go.transform.SetParent(parent, false);
#else
            if (parent != null) go.transform.parent = parent;
#endif
            go.transform.localPosition = localPos;
            go.transform.localRotation = Quaternion.identity;
            go.transform.localScale = Vector3.one;
            return go;
        }

        private static GameObject AttachProceduralMesh(string name, Transform parent, Vector3 localPos, Mesh mesh, Material mat)
        {
            GameObject go = CreateLayer2Node(name, parent, localPos);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            MeshRenderer mr = go.AddComponent<MeshRenderer>();
            mr.sharedMaterial = mat;
#if UNITY_6000_0_OR_NEWER
            mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            mr.receiveShadows = false;
#else
            mr.castShadows = false;
            mr.receiveShadows = false;
#endif
            return go;
        }
    }
}
