using System;
using System.Collections.Generic;
using FirstWoodWar.Ekol2.Contracts;
using UnityEngine;

namespace FirstWoodWar.Ekol2.Pods.Region3
{
    [FirstWoodWar.Ekol2.Contracts.Ekol2Module("Pod_IIB", 15, 20)]
    public sealed class FwwRegion3aClocktowerGraveyardPod : IEkol2PresentationModule
    {
        private const int LayerIgnoreRaycast = 2;

        private sealed class ClocktowerAndWindwheelDriver : MonoBehaviour
        {
            public readonly List<Transform> RotatingTransforms = new List<Transform>();
            public readonly List<Vector3> AngularDegPerSec = new List<Vector3>();

            private void Update()
            {
                float dt = Time.deltaTime;
                for (int i = 0; i < RotatingTransforms.Count; i++)
                {
                    Transform tr = RotatingTransforms[i];
                    if (tr != null) tr.Rotate(AngularDegPerSec[i] * dt, Space.Self);
                }
            }
        }

        public string ModuleName => "Pod_IIB.Region3aClocktowerGraveyard(Maps16To20)";

        public void InitializeReadOnly()
        {
            FwwRegion3MapRecord record = FwwRegion3GroundTruthTable.ResolveActiveSceneRecord();
            if (record != null && !record.IsFjordSubRegion) ConstructTwilightClocktowerScene(record);
        }

        public GameObject ConstructTwilightClocktowerScene(FwwRegion3MapRecord map)
        {
            if (map == null || map.IsFjordSubRegion) return null;
            string rootName = "FWW_Ekol2_PodIIB_Region3a_" + map.MapName;
            GameObject existing = GameObject.Find(rootName);
            if (existing != null) return existing;

            GameObject root = CreateLayer2Node(rootName, null, Vector3.zero);
            ClocktowerAndWindwheelDriver driver = root.AddComponent<ClocktowerAndWindwheelDriver>();
            ApplyEclipseIndigoLighting(root.transform, map);
            BuildFourLayerGraveyardPanorama(root.transform, map);
            BuildDistantClocktowerGears(root.transform, map, driver);
            BuildNorthernPineWindwheelSawmills(root.transform, map, driver);
            return root;
        }

        private static void ApplyEclipseIndigoLighting(Transform parent, FwwRegion3MapRecord map)
        {
            RenderSettings.ambientLight = FwwRegion3GroundTruthTable.ClampCorridorLuminance(
                new Color(0.085f, 0.110f, 0.195f, 1.0f), 0.12f);
#if UNITY_6000_0_OR_NEWER
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
#endif
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.ExponentialSquared;
            RenderSettings.fogColor = new Color(0.145f, 0.175f, 0.255f, 1.0f);
            RenderSettings.fogDensity = 0.00115f;

            Vector3 center = map.BoundsCenter;
            GameObject coronaObj = CreateLayer2Node("EclipseCoronaKeyLight", parent, center + new Vector3(-120f, 210f, -180f));
            coronaObj.transform.rotation = Quaternion.Euler(34f, 28f, 0f);
            Light coronaLight = coronaObj.AddComponent<Light>();
            coronaLight.type = LightType.Directional;
            coronaLight.color = new Color(1.00f, 0.87f, 0.62f, 1.0f);
            coronaLight.intensity = 0.92f;
            coronaLight.shadows = LightShadows.Soft;

            GameObject indigoFillObj = CreateLayer2Node("TwilightIndigoRimLight", parent, center + new Vector3(140f, 150f, 190f));
            indigoFillObj.transform.rotation = Quaternion.Euler(46f, -152f, 0f);
            Light indigoFill = indigoFillObj.AddComponent<Light>();
            indigoFill.type = LightType.Directional;
            indigoFill.color = new Color(0.24f, 0.34f, 0.58f, 1.0f);
            indigoFill.intensity = 0.38f;
            indigoFill.shadows = LightShadows.None;
        }

        private static void BuildFourLayerGraveyardPanorama(Transform parent, FwwRegion3MapRecord map)
        {
            Vector3 center = new Vector3(map.BoundsCenter.x, 0f, map.BoundsCenter.z);
            float baseR = map.OuterEnvelopeRadius;
            float minY = map.BoundsMin.y - 36f;
            float seed = map.BuildIndex * 1.73f;
            Color coronaRim = new Color(0.98f, 0.82f, 0.52f, 1f);

            AttachProceduralMesh("GraveyardRidge_L0_CryptSkirt360", parent, center,
                BuildAnnularGraveyardRidgeMesh(72, baseR - 6f, baseR + 48f, minY, 22f, 9f, seed + 0.4f, true),
                CreateCharredWoodMaterial("Mat_R3a_L0_Skirt", new Color(0.09f, 0.095f, 0.125f, 1f), coronaRim, true));

            AttachProceduralMesh("GraveyardRidge_L1_IronWoodPalisade360", parent, center,
                BuildAnnularGraveyardRidgeMesh(84, baseR + 40f, baseR + 115f, minY - 6f, 54f, 24f, seed + 1.9f, true),
                CreateCharredWoodMaterial("Mat_R3a_L1_IronWood", new Color(0.11f, 0.10f, 0.13f, 1f), coronaRim, false));

            AttachProceduralMesh("GraveyardRidge_L2_GothicMausoleums360", parent, center,
                BuildAnnularGraveyardRidgeMesh(76, baseR + 105f, baseR + 220f, minY - 14f, 96f, 38f, seed + 3.7f, false),
                CreateCharredWoodMaterial("Mat_R3a_L2_Mausoleum", new Color(0.13f, 0.15f, 0.22f, 1f), coronaRim, false));

            AttachProceduralMesh("GraveyardRidge_L3_CathedralHorizon360", parent, center,
                BuildAnnularGraveyardRidgeMesh(64, baseR + 205f, baseR + 380f, minY - 24f, 168f, 52f, seed + 6.1f, false),
                CreateCharredWoodMaterial("Mat_R3a_L3_Horizon", new Color(0.10f, 0.13f, 0.21f, 1f), coronaRim, false));
        }

        private static void BuildDistantClocktowerGears(
            Transform parent, FwwRegion3MapRecord map, ClocktowerAndWindwheelDriver driver)
        {
            Vector3 towerPos = new Vector3(map.BoundsCenter.x + 28f, Mathf.Max(map.BoundsMin.y * 0.25f, -24f), map.BoundsMin.z - 145f);
            GameObject towerRoot = CreateLayer2Node("DistantGothicClocktower", parent, towerPos);
            Vector3 dir = new Vector3(map.CameraAnchor.x, towerPos.y, map.CameraAnchor.z) - towerPos;
            if (dir.sqrMagnitude > 1f) towerRoot.transform.rotation = Quaternion.LookRotation(dir.normalized, Vector3.up);

            Color coronaGold = new Color(1.00f, 0.85f, 0.54f, 1f);
            AttachProceduralMesh("ClocktowerBelfrySpire", towerRoot.transform, Vector3.zero,
                BuildTaperedTimberTowerMesh(26f, 15f, 148f, 36f),
                CreateCharredWoodMaterial("Mat_R3a_ClockSpire", new Color(0.11f, 0.09f, 0.11f, 1f), coronaGold, false));

            Material gearMat = CreateCharredWoodMaterial("Mat_R3a_ClockGear", new Color(0.20f, 0.16f, 0.13f, 1f), coronaGold, false);
            AddSpinningPart(driver, AttachProceduralMesh("EscapementGear_Main", towerRoot.transform,
                new Vector3(0f, 102f, 11.5f), BuildToothedWoodenGearMesh(28f, 19.5f, 3.6f, 18), gearMat), 9.5f);
            AddSpinningPart(driver, AttachProceduralMesh("EscapementGear_Upper", towerRoot.transform,
                new Vector3(22f, 126f, 13.2f), BuildToothedWoodenGearMesh(17f, 11.2f, 3.0f, 12), gearMat), -15.2f);
            AddSpinningPart(driver, AttachProceduralMesh("EscapementGear_Counter", towerRoot.transform,
                new Vector3(-24f, 82f, 12.8f), BuildToothedWoodenGearMesh(20f, 13.5f, 3.2f, 14), gearMat), -13.0f);
        }

        private static void BuildNorthernPineWindwheelSawmills(
            Transform parent, FwwRegion3MapRecord map, ClocktowerAndWindwheelDriver driver)
        {
            Material cabinMat = CreateCharredWoodMaterial("Mat_R3a_PineSawmill",
                new Color(0.14f, 0.12f, 0.11f, 1f), new Color(0.95f, 0.80f, 0.50f, 1f), false);
            Material wheelMat = CreateCharredWoodMaterial("Mat_R3a_SawmillWindwheel",
                new Color(0.22f, 0.18f, 0.14f, 1f), new Color(1.0f, 0.86f, 0.56f, 1f), false);
            Mesh lodgeMesh = BuildGabledPineSawmillMesh(11.5f, 8.2f, 9.5f);
            Mesh windWheelMesh = BuildWindWheelRotorMesh(7.6f, 6, 0.85f);

            Vector3 mapCenter = map.BoundsCenter;
            for (int i = 0; i < map.VillagesAndSawmills.Length; i++)
            {
                FwwRegion3EntityAnchor anchor = map.VillagesAndSawmills[i];
                if (anchor.IsCastle) continue;
                Vector3 outward = new Vector3(anchor.Position.x - mapCenter.x, 0f, anchor.Position.z - mapCenter.z);
                outward = outward.sqrMagnitude < 0.01f ? Vector3.back : outward.normalized;

                GameObject millNode = CreateLayer2Node("NorthernPineSawmill_" + anchor.Name, parent, anchor.Position + outward * 24f + new Vector3(0f, -0.5f, 0f));
                millNode.transform.rotation = Quaternion.LookRotation(-outward, Vector3.up);
                AttachProceduralMesh("PineSawmillHull", millNode.transform, Vector3.zero, lodgeMesh, cabinMat);
                GameObject rotor = AttachProceduralMesh("WindWheelRotor", millNode.transform, new Vector3(0f, 8.6f, 5.4f), windWheelMesh, wheelMat);
                AddSpinningPart(driver, rotor, 34f + (i % 3) * 7f);
            }
        }

        private static void AddSpinningPart(ClocktowerAndWindwheelDriver driver, GameObject part, float zSpeed)
        {
            driver.RotatingTransforms.Add(part.transform);
            driver.AngularDegPerSec.Add(new Vector3(0f, 0f, zSpeed));
        }

        private static Mesh BuildAnnularGraveyardRidgeMesh(
            int segments, float innerR, float outerR, float baseBottomY,
            float crestBaseY, float toothAmp, float seed, bool addGothicSpikes)
        {
            int stride = segments + 1;
            Vector3[] verts = new Vector3[stride * 3];
            Vector2[] uvs = new Vector2[verts.Length];
            Color[] cols = new Color[verts.Length];
            int[] tris = new int[segments * 12];
            float midR = Mathf.Lerp(innerR, outerR, 0.46f);

            for (int i = 0; i <= segments; i++)
            {
                float u = (float)i / segments;
                float ang = u * Mathf.PI * 2f;
                float c = Mathf.Cos(ang), s = Mathf.Sin(ang);
                float spike = addGothicSpikes && (i % 3 == 0) ? toothAmp * 0.72f : 0f;
                float wave = Mathf.Sin(ang * 7f + seed) * (toothAmp * 0.45f) + Mathf.Cos(ang * 13f - seed * 1.3f) * (toothAmp * 0.30f) + spike;

                verts[i] = new Vector3(c * innerR, baseBottomY, s * innerR);
                verts[stride + i] = new Vector3(c * midR, crestBaseY + wave, s * midR);
                verts[stride * 2 + i] = new Vector3(c * outerR, baseBottomY - 18f, s * outerR);
                uvs[i] = new Vector2(u * 12f, 0f); uvs[stride + i] = new Vector2(u * 12f, 0.6f); uvs[stride * 2 + i] = new Vector2(u * 12f, 1f);
                cols[i] = new Color(0.08f, 0.08f, 0.11f, 1f); cols[stride + i] = new Color(0.24f, 0.25f, 0.33f, 1f); cols[stride * 2 + i] = new Color(0.06f, 0.07f, 0.10f, 1f);
            }

            int ti = 0;
            for (int i = 0; i < segments; i++)
            {
                int a0 = i, a1 = i + 1, b0 = stride + i, b1 = stride + i + 1, c0 = stride * 2 + i, c1 = stride * 2 + i + 1;
                tris[ti++] = a0; tris[ti++] = b0; tris[ti++] = b1; tris[ti++] = a0; tris[ti++] = b1; tris[ti++] = a1;
                tris[ti++] = b0; tris[ti++] = c0; tris[ti++] = c1; tris[ti++] = b0; tris[ti++] = c1; tris[ti++] = b1;
            }
            return FinalizeMesh("Proc_GraveyardRidge360", verts, uvs, tris, cols);
        }

        private static Mesh BuildTaperedTimberTowerMesh(float baseHalf, float topHalf, float bodyH, float spireH)
        {
            Vector3[] v = new Vector3[9]
            {
                new Vector3(-baseHalf, 0f, -baseHalf), new Vector3(baseHalf, 0f, -baseHalf), new Vector3(baseHalf, 0f, baseHalf), new Vector3(-baseHalf, 0f, baseHalf),
                new Vector3(-topHalf, bodyH, -topHalf), new Vector3(topHalf, bodyH, -topHalf), new Vector3(topHalf, bodyH, topHalf), new Vector3(-topHalf, bodyH, topHalf),
                new Vector3(0f, bodyH + spireH, 0f)
            };
            Vector2[] uv = new Vector2[9];
            for (int i = 0; i < 9; i++) uv[i] = new Vector2((i & 1), v[i].y * 0.04f);
            int[] t = { 0,4,5, 0,5,1, 1,5,6, 1,6,2, 2,6,7, 2,7,3, 3,7,4, 3,4,0, 4,8,5, 5,8,6, 6,8,7, 7,8,4 };
            return FinalizeMesh("Proc_GothicClockSpire", v, uv, t, null);
        }

        private static Mesh BuildToothedWoodenGearMesh(float outerToothR, float rimR, float halfThick, int teethCount)
        {
            int steps = teethCount * 2;
            Vector3[] v = new Vector3[steps * 2 + 2];
            Vector2[] uv = new Vector2[v.Length];
            int[] tris = new int[steps * 12];
            v[0] = new Vector3(0f, 0f, halfThick); v[1] = new Vector3(0f, 0f, -halfThick);
            uv[0] = uv[1] = new Vector2(0.5f, 0.5f);

            for (int i = 0; i < steps; i++)
            {
                float ang = (i / (float)steps) * Mathf.PI * 2f;
                float r = (i % 2 == 0) ? outerToothR : rimR;
                float x = Mathf.Cos(ang) * r, y = Mathf.Sin(ang) * r;
                v[2 + i * 2] = new Vector3(x, y, halfThick);
                v[2 + i * 2 + 1] = new Vector3(x, y, -halfThick);
                uv[2 + i * 2] = uv[2 + i * 2 + 1] = new Vector2(x / outerToothR * 0.5f + 0.5f, y / outerToothR * 0.5f + 0.5f);
            }

            int ti = 0;
            for (int i = 0; i < steps; i++)
            {
                int next = (i + 1) % steps, f0 = 2 + i * 2, b0 = f0 + 1, f1 = 2 + next * 2, b1 = f1 + 1;
                tris[ti++] = 0; tris[ti++] = f1; tris[ti++] = f0;
                tris[ti++] = 1; tris[ti++] = b0; tris[ti++] = b1;
                tris[ti++] = f0; tris[ti++] = f1; tris[ti++] = b1;
                tris[ti++] = f0; tris[ti++] = b1; tris[ti++] = b0;
            }
            return FinalizeMesh("Proc_ClocktowerEscapementGear", v, uv, tris, null);
        }

        private static Mesh BuildGabledPineSawmillMesh(float width, float wallH, float depth)
        {
            float hx = width * 0.5f, hz = depth * 0.5f, ridgeH = wallH + 4.4f;
            Vector3[] v = {
                new Vector3(-hx, 0f, -hz), new Vector3(hx, 0f, -hz), new Vector3(hx, 0f, hz), new Vector3(-hx, 0f, hz),
                new Vector3(-hx, wallH, -hz), new Vector3(hx, wallH, -hz), new Vector3(hx, wallH, hz), new Vector3(-hx, wallH, hz),
                new Vector3(0f, ridgeH, -hz - 0.8f), new Vector3(0f, ridgeH, hz + 0.8f)
            };
            Vector2[] uv = new Vector2[10];
            for (int i = 0; i < 10; i++) uv[i] = new Vector2(v[i].x * 0.1f + 0.5f, v[i].y * 0.1f);
            int[] t = { 0,4,5, 0,5,1, 1,5,6, 1,6,2, 2,6,7, 2,7,3, 3,7,4, 3,4,0, 4,8,5, 6,9,7, 4,7,9, 4,9,8, 5,8,9, 5,9,6 };
            return FinalizeMesh("Proc_PineSawmillCabin", v, uv, t, null);
        }

        private static Mesh BuildWindWheelRotorMesh(float radius, int blades, float bladeHalfWidth)
        {
            Vector3[] v = new Vector3[blades * 4];
            Vector2[] uv = new Vector2[v.Length];
            int[] t = new int[blades * 12];
            for (int i = 0; i < blades; i++)
            {
                float ang = (i / (float)blades) * Mathf.PI * 2f;
                Vector3 dir = new Vector3(Mathf.Cos(ang), Mathf.Sin(ang), 0f);
                Vector3 side = new Vector3(-dir.y, dir.x, 0.28f) * bladeHalfWidth;
                int vi = i * 4, ti = i * 12;
                v[vi] = dir * 0.6f - side * 0.4f; v[vi + 1] = dir * 0.6f + side * 0.4f;
                v[vi + 2] = dir * radius + side; v[vi + 3] = dir * radius - side;
                uv[vi] = Vector2.zero; uv[vi + 1] = Vector2.right; uv[vi + 2] = Vector2.one; uv[vi + 3] = Vector2.up;
                t[ti] = vi; t[ti + 1] = vi + 2; t[ti + 2] = vi + 1; t[ti + 3] = vi; t[ti + 4] = vi + 3; t[ti + 5] = vi + 2;
                t[ti + 6] = vi; t[ti + 7] = vi + 1; t[ti + 8] = vi + 2; t[ti + 9] = vi; t[ti + 10] = vi + 2; t[ti + 11] = vi + 3;
            }
            return FinalizeMesh("Proc_SawmillWindWheel", v, uv, t, null);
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

        private static Material CreateCharredWoodMaterial(string name, Color baseColor, Color coronaRim, bool clampCorridor)
        {
            Color safeCol = clampCorridor ? FwwRegion3GroundTruthTable.ClampCorridorLuminance(baseColor, 0.18f) : baseColor;
            Shader sh = Shader.Find("Universal Render Pipeline/Lit") ?? Shader.Find("Diffuse") ?? Shader.Find("VertexLit");
            Material mat = new Material(sh) { name = name, color = safeCol };
            if (mat.HasProperty("_BaseColor")) mat.SetColor("_BaseColor", safeCol);
            if (mat.HasProperty("_CharredWoodColor")) mat.SetColor("_CharredWoodColor", safeCol);
            if (mat.HasProperty("_SilverAshColor")) mat.SetColor("_SilverAshColor", new Color(0.55f, 0.59f, 0.64f, 1f));
            if (mat.HasProperty("_CoronaRimColor")) mat.SetColor("_CoronaRimColor", coronaRim);
            if (mat.HasProperty("_TerrainMasks")) mat.SetVector("_TerrainMasks", new Vector4(clampCorridor ? 1f : 0f, 1f, 0.18f, 0f));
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
