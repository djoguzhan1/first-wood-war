using System;
using System.Collections.Generic;
using FirstWoodWar.Ekol2.Contracts;
using UnityEngine;

namespace FirstWoodWar.Ekol2.Pods.Regions4To8
{
    /// <summary>
    /// ORGAN II-C (Koltuk 19–21): Bölge 4 map26 Karamelize Kehribar Kanyonu (1027.41m gerçek genişlikte
    /// fosil reçine duvarları, NeutralBotPositionChange kehribar köprü görsel kabuğu) ve Bölge 5 map27
    /// Dev Botanik Çayırı (dev yaprak kemerleri, çiy-buharlı hızar). Tamamı prosedürel Mesh ile üretilir.
    /// </summary>
    [FirstWoodWar.Ekol2.Contracts.Ekol2Module("Pod_IIC", 19, 30)]
    public sealed class FwwRegions4To5AmberAndBotanicalPod : IEkol2PresentationModule
    {
        private static bool _subscribed;

        public string ModuleName => "Pod_IIC_Regions4To5_AmberAndBotanical";

        public void InitializeReadOnly()
        {
            if (!_subscribed)
            {
                GlobalEventsExt.OnLateLoad += ApplyActiveSceneIfMatched;
                _subscribed = true;
            }
            ApplyActiveSceneIfMatched();
        }

        public static void ApplyActiveSceneIfMatched()
        {
            string scene = PodIicUnityCompat.GetActiveSceneName();
            if (!FwwRegions4To8GroundTruthTable.TryGetMap(scene, out FwwMapGroundTruthRecord gt)) return;
            if (scene == "map26") BuildMap26AmberCanyon(gt);
            else if (scene == "map27") BuildMap27GiantBotanicalMeadow(gt);
        }

        private static void BuildMap26AmberCanyon(FwwMapGroundTruthRecord gt)
        {
            GameObject root = PodIicUnityCompat.GetOrCreateSceneRoot("Ekol2_PodIIC_Map26_AmberCanyon", out bool existed);
            if (existed) return;

            Material opaqueResinMat = PodIicUnityCompat.CreateSafeMaterial(new Color(0.82f, 0.43f, 0.08f, 1f), false);
            Material translucentAmberMat = PodIicUnityCompat.CreateSafeMaterial(new Color(0.98f, 0.68f, 0.16f, 0.72f), true);

            // 1027.41m gerçek OBB genişliğinde [-717.74 .. 309.67] kuzey ve güney fosil reçine kanyon duvarları
            Mesh northWall = BuildFossilResinCanyonWallMesh("Map26_AmberWall_North", gt.WorldBoundsMin.x, gt.WorldBoundsMax.x, gt.WorldBoundsMax.z - 22f, 68f, 28, true);
            Mesh southWall = BuildFossilResinCanyonWallMesh("Map26_AmberWall_South", gt.WorldBoundsMin.x, gt.WorldBoundsMax.x, gt.WorldBoundsMin.z + 22f, 64f, 28, false);
            PodIicUnityCompat.AttachProceduralMesh(root.transform, "NorthFossilResinStrata", northWall, opaqueResinMat, Vector3.zero, Quaternion.identity, Vector3.one, true);
            PodIicUnityCompat.AttachProceduralMesh(root.transform, "SouthFossilResinStrata", southWall, opaqueResinMat, Vector3.zero, Quaternion.identity, Vector3.one, true);

            // Fosil reçine kristal dikitleri (savaş koridoru dış çeperinde)
            Mesh crystalSpire = BuildAmberInclusionSpireMesh(4.6f, 24f);
            for (int i = 0; i < 8; i++)
            {
                float x = Mathf.Lerp(gt.WorldBoundsMin.x + 85f, gt.WorldBoundsMax.x - 45f, i / 7f);
                float z = (i % 2 == 0) ? (gt.EntityBoundsMax.z + 18f) : (gt.EntityBoundsMin.z + 45f);
                PodIicUnityCompat.AttachProceduralMesh(
                    root.transform, "AmberFossilInclusion_" + i, crystalSpire, translucentAmberMat,
                    new Vector3(x, -2f, z), Quaternion.Euler(0f, i * 47f, (i % 2 == 0) ? -7f : 7f),
                    Vector3.one * (0.85f + (i % 3) * 0.22f));
            }

            // NeutralBotPositionChange (WavesAll1 / WavesAll2) ve NeutralTriggerSwitch için salt-okunur kehribar köprü kabuğu
            Mesh bridgeShellMesh = BuildAmberBridgeShellMesh(18f, 6.2f, 3.1f);
            NeutralBotPositionChange[] movers = PodIicUnityCompat.FindSceneComponents<NeutralBotPositionChange>();
            for (int i = 0; i < movers.Length; i++)
            {
                if (movers[i] == null) continue;
                GameObject shell = PodIicUnityCompat.AttachProceduralMesh(
                    movers[i].transform, "Ekol2_AmberBridgeShell_" + i, bridgeShellMesh, translucentAmberMat,
                    new Vector3(0f, 0.35f, 0f), Quaternion.identity, Vector3.one);
                shell.AddComponent<AmberResinBridgeVisual>().Bind(movers[i], i * 0.65f);
            }

            NeutralTriggerSwitch[] triggers = PodIicUnityCompat.FindSceneComponents<NeutralTriggerSwitch>();
            Mesh pylonMesh = BuildAmberInclusionSpireMesh(2.2f, 9.5f);
            for (int i = 0; i < triggers.Length; i++)
            {
                if (triggers[i] == null) continue;
                PodIicUnityCompat.AttachProceduralMesh(
                    triggers[i].transform, "Ekol2_AmberPlatformSwitchPylon_" + i, pylonMesh, translucentAmberMat,
                    new Vector3(0f, 0.2f, 0f), Quaternion.identity, Vector3.one);
            }

            DecorateMap26AmberSawmills(root.transform, gt, opaqueResinMat, translucentAmberMat);
        }

        private static void DecorateMap26AmberSawmills(Transform root, FwwMapGroundTruthRecord gt, Material woodAmberMat, Material glowAmberMat)
        {
            Mesh bladeMesh = BuildToothedSawbladeMesh(3.4f, 0.38f, 14, new Color(0.95f, 0.62f, 0.14f, 1f));
            Mesh coreMesh = BuildAmberInclusionSpireMesh(0.9f, 2.4f);
            VillageMain[] villages = PodIicUnityCompat.FindSceneComponents<VillageMain>();
            if (villages.Length > 0)
            {
                for (int i = 0; i < villages.Length; i++)
                {
                    VillageMain vm = villages[i];
                    if (vm == null || vm.name.StartsWith("Castle", StringComparison.OrdinalIgnoreCase)) continue;
                    GameObject hub = PodIicUnityCompat.AttachProceduralMesh(
                        vm.transform, "Ekol2_AmberSawmillWheel_" + i, bladeMesh, woodAmberMat,
                        new Vector3(3.6f, 2.8f, 0f), Quaternion.Euler(0f, 0f, 90f), Vector3.one);
                    PodIicUnityCompat.AttachProceduralMesh(hub.transform, "ResinCore", coreMesh, glowAmberMat, Vector3.zero, Quaternion.identity, Vector3.one);
                    hub.AddComponent<BotanicalDewSawmillVisual>().Configure(vm, hub.transform, null, null, 72f);
                }
                return;
            }
            for (int i = 0; i < gt.VillagesAndSawmills.Length; i++)
            {
                FwwEntityAnchor a = gt.VillagesAndSawmills[i];
                if (a.Name.StartsWith("Castle", StringComparison.OrdinalIgnoreCase)) continue;
                PodIicUnityCompat.AttachProceduralMesh(
                    root, "Ekol2_AmberSawmillStatic_" + a.Name, bladeMesh, woodAmberMat,
                    a.Position + new Vector3(3.6f, 2.8f, 0f), Quaternion.Euler(0f, 0f, 90f), Vector3.one);
            }
        }

        private static void BuildMap27GiantBotanicalMeadow(FwwMapGroundTruthRecord gt)
        {
            GameObject root = PodIicUnityCompat.GetOrCreateSceneRoot("Ekol2_PodIIC_Map27_GiantBotanical", out bool existed);
            if (existed) return;

            Material leafCanopyMat = PodIicUnityCompat.CreateSafeMaterial(new Color(0.18f, 0.62f, 0.24f, 1f), false);
            Material dewSteamMat = PodIicUnityCompat.CreateSafeMaterial(new Color(0.76f, 0.98f, 0.88f, 0.46f), true, true);
            Material cedarCopperMat = PodIicUnityCompat.CreateSafeMaterial(new Color(0.58f, 0.41f, 0.22f, 1f), false);

            // Dev yaprak kemerleri: 8 gerçek PathSwitcher kavşağı ve sınır koridorları üzerinde yüksek balistik açıklıklı kemerler
            Mesh giantLeafArch = BuildGiantLeafArchMesh(34f, 22f, 7.5f, 12);
            for (int i = 0; i < gt.PathSwitchers.Length; i++)
            {
                FwwEntityAnchor sw = gt.PathSwitchers[i];
                PodIicUnityCompat.AttachProceduralMesh(
                    root.transform, "GiantLeafArch_" + sw.Name, giantLeafArch, leafCanopyMat,
                    new Vector3(sw.Position.x, sw.Position.y - 0.5f, sw.Position.z),
                    Quaternion.Euler(0f, (i * 37f) % 180f - 90f, 0f), Vector3.one * (0.92f + (i % 3) * 0.14f), true);
            }

            Mesh megaFrond = BuildGiantLeafArchMesh(92f, 54f, 18f, 14);
            for (int i = 0; i < 6; i++)
            {
                float x = Mathf.Lerp(gt.WorldBoundsMin.x + 60f, gt.WorldBoundsMax.x - 60f, i / 5f);
                PodIicUnityCompat.AttachProceduralMesh(root.transform, "BotanicalFrond_N" + i, megaFrond, leafCanopyMat, new Vector3(x, -6f, gt.WorldBoundsMax.z - 55f), Quaternion.Euler(12f, 15f * i, 0f), Vector3.one);
                PodIicUnityCompat.AttachProceduralMesh(root.transform, "BotanicalFrond_S" + i, megaFrond, leafCanopyMat, new Vector3(x, -6f, gt.WorldBoundsMin.z + 55f), Quaternion.Euler(-12f, 180f + 15f * i, 0f), Vector3.one);
            }

            // Çiy-buharlı hızar: VillageMain düğümlerine dişli botanik çark + çiy yoğuşturucu kubbe + yükselen buhar halkaları
            Mesh sawWheelMesh = BuildToothedSawbladeMesh(3.8f, 0.42f, 16, new Color(0.72f, 0.56f, 0.28f, 1f));
            Mesh condenserMesh = BuildDewCondenserDomeMesh(2.3f, 4.4f);
            Mesh steamRingMesh = BuildThinVaporRingMesh(2.1f, 0.24f, 18);

            VillageMain[] liveVillages = PodIicUnityCompat.FindSceneComponents<VillageMain>();
            for (int i = 0; i < liveVillages.Length; i++)
            {
                VillageMain vm = liveVillages[i];
                if (vm == null || vm.name.StartsWith("Castle", StringComparison.OrdinalIgnoreCase)) continue;

                GameObject rig = new GameObject("Ekol2_DewSteamSawmillRig_" + i);
                rig.transform.parent = vm.transform;
                rig.transform.localPosition = new Vector3(4.2f, 0.4f, -2.5f);
                rig.transform.localRotation = Quaternion.identity;
                rig.transform.localScale = Vector3.one;

                PodIicUnityCompat.AttachProceduralMesh(rig.transform, "DewCondenserVat", condenserMesh, cedarCopperMat, Vector3.zero, Quaternion.identity, Vector3.one);
                GameObject wheelObj = PodIicUnityCompat.AttachProceduralMesh(rig.transform, "BotanicalSawWheel", sawWheelMesh, cedarCopperMat, new Vector3(0f, 3.1f, 1.9f), Quaternion.Euler(90f, 0f, 0f), Vector3.one);
                GameObject ringA = PodIicUnityCompat.AttachProceduralMesh(rig.transform, "DewSteamRingA", steamRingMesh, dewSteamMat, new Vector3(0f, 4.6f, 0f), Quaternion.identity, Vector3.one);
                GameObject ringB = PodIicUnityCompat.AttachProceduralMesh(rig.transform, "DewSteamRingB", steamRingMesh, dewSteamMat, new Vector3(0f, 6.4f, 0f), Quaternion.identity, Vector3.one * 0.75f);
                rig.AddComponent<BotanicalDewSawmillVisual>().Configure(vm, wheelObj.transform, ringA.transform, ringB.transform, 95f);
            }
        }

        private static Mesh BuildFossilResinCanyonWallMesh(string name, float minX, float maxX, float zLine, float height, int cols, bool northSide)
        {
            var v = new List<Vector3>(cols * 12); var uv = new List<Vector2>(cols * 12);
            var col = new List<Color>(cols * 12); var tri = new List<int>(cols * 18);
            Color baseDark = new Color(0.36f, 0.14f, 0.03f, 1f);
            Color midAmber = new Color(0.86f, 0.47f, 0.09f, 1f);
            Color crestHoney = new Color(1.00f, 0.76f, 0.25f, 1f);
            float dir = northSide ? -1f : 1f;

            for (int i = 0; i < cols; i++)
            {
                float x0 = Mathf.Lerp(minX, maxX, (float)i / cols);
                float x1 = Mathf.Lerp(minX, maxX, (float)(i + 1) / cols);
                float jag0 = Mathf.Sin(i * 1.7f) * 9.5f, jag1 = Mathf.Sin((i + 1) * 1.7f) * 9.5f;
                float h0 = height * (0.82f + 0.28f * Mathf.Abs(Mathf.Cos(i * 0.9f)));
                float h1 = height * (0.82f + 0.28f * Mathf.Abs(Mathf.Cos((i + 1) * 0.9f)));

                Vector3 b0 = new Vector3(x0, -28f, zLine + jag0), b1 = new Vector3(x1, -28f, zLine + jag1);
                Vector3 m0 = new Vector3(x0, h0 * 0.48f, zLine + jag0 - dir * 8f), m1 = new Vector3(x1, h1 * 0.48f, zLine + jag1 - dir * 8f);
                Vector3 c0 = new Vector3(x0, h0, zLine + jag0 - dir * 18f), c1 = new Vector3(x1, h1, zLine + jag1 - dir * 18f);
                if (northSide)
                {
                    PodIicUnityCompat.AppendQuad(v, uv, col, tri, b0, b1, m1, m0, baseDark, midAmber, true);
                    PodIicUnityCompat.AppendQuad(v, uv, col, tri, m0, m1, c1, c0, midAmber, crestHoney, true);
                }
                else
                {
                    PodIicUnityCompat.AppendQuad(v, uv, col, tri, b1, b0, m0, m1, baseDark, midAmber, true);
                    PodIicUnityCompat.AppendQuad(v, uv, col, tri, m1, m0, c0, c1, midAmber, crestHoney, true);
                }
            }
            return PodIicUnityCompat.FinalizeMesh(name, v, uv, col, tri);
        }

        private static Mesh BuildAmberInclusionSpireMesh(float radius, float height)
        {
            var v = new List<Vector3>(64); var uv = new List<Vector2>(64);
            var col = new List<Color>(64); var tri = new List<int>(96);
            PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, Vector3.zero, new Vector3(0f, height * 0.72f, 0f), radius, radius * 0.58f, 6, new Color(0.68f, 0.28f, 0.04f, 0.85f), new Color(0.99f, 0.74f, 0.20f, 0.78f), false, 0.18f);
            PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, new Vector3(0f, height * 0.72f, 0f), new Vector3(0f, height, 0f), radius * 0.58f, 0.06f, 6, new Color(0.99f, 0.74f, 0.20f, 0.78f), new Color(1f, 0.92f, 0.55f, 0.9f), true, 0.32f);
            return PodIicUnityCompat.FinalizeMesh("PodIIC_AmberSpire", v, uv, col, tri);
        }

        private static Mesh BuildAmberBridgeShellMesh(float spanLength, float deckWidth, float archRise)
        {
            var v = new List<Vector3>(128); var uv = new List<Vector2>(128);
            var col = new List<Color>(128); var tri = new List<int>(192);
            int segs = 8;
            float halfW = deckWidth * 0.5f;
            Color amberEdge = new Color(0.96f, 0.64f, 0.14f, 0.76f), amberCore = new Color(1.00f, 0.84f, 0.36f, 0.84f);

            for (int i = 0; i < segs; i++)
            {
                float u0 = (float)i / segs - 0.5f, u1 = (float)(i + 1) / segs - 0.5f;
                float x0 = u0 * spanLength, x1 = u1 * spanLength;
                float y0 = (1f - 4f * u0 * u0) * archRise, y1 = (1f - 4f * u1 * u1) * archRise;
                Vector3 p0L = new Vector3(x0, y0, -halfW), p1L = new Vector3(x1, y1, -halfW);
                Vector3 p0R = new Vector3(x0, y0, halfW), p1R = new Vector3(x1, y1, halfW);
                PodIicUnityCompat.AppendQuad(v, uv, col, tri, p0L, p1L, p1R, p0R, amberEdge, amberCore, true);
                PodIicUnityCompat.AppendQuad(v, uv, col, tri, p0L + Vector3.down * 1.1f, p1L + Vector3.down * 1.1f, p1L + Vector3.up * 0.9f, p0L + Vector3.up * 0.9f, amberEdge, amberCore, true);
                PodIicUnityCompat.AppendQuad(v, uv, col, tri, p1R + Vector3.down * 1.1f, p0R + Vector3.down * 1.1f, p0R + Vector3.up * 0.9f, p1R + Vector3.up * 0.9f, amberEdge, amberCore, true);
            }
            return PodIicUnityCompat.FinalizeMesh("PodIIC_AmberBridgeShell", v, uv, col, tri);
        }

        private static Mesh BuildGiantLeafArchMesh(float span, float rise, float bladeHalfWidth, int segments)
        {
            var v = new List<Vector3>(segments * 12); var uv = new List<Vector2>(segments * 12);
            var col = new List<Color>(segments * 12); var tri = new List<int>(segments * 18);
            Color stemCol = new Color(0.14f, 0.44f, 0.16f, 1f), tipCol = new Color(0.38f, 0.82f, 0.32f, 1f);

            for (int i = 0; i < segments; i++)
            {
                float t0 = (float)i / segments, t1 = (float)(i + 1) / segments;
                float x0 = (t0 - 0.5f) * span, x1 = (t1 - 0.5f) * span;
                float y0 = Mathf.Sin(t0 * Mathf.PI) * rise, y1 = Mathf.Sin(t1 * Mathf.PI) * rise;
                float w0 = Mathf.Sin(t0 * Mathf.PI) * bladeHalfWidth + 0.6f, w1 = Mathf.Sin(t1 * Mathf.PI) * bladeHalfWidth + 0.6f;
                Vector3 mid0 = new Vector3(x0, y0 + 0.55f, 0f), mid1 = new Vector3(x1, y1 + 0.55f, 0f);
                Color c0 = Color.Lerp(stemCol, tipCol, Mathf.Sin(t0 * Mathf.PI)), c1 = Color.Lerp(stemCol, tipCol, Mathf.Sin(t1 * Mathf.PI));
                PodIicUnityCompat.AppendQuad(v, uv, col, tri, new Vector3(x0, y0 - 0.5f, -w0), new Vector3(x1, y1 - 0.5f, -w1), mid1, mid0, c0, c1, true);
                PodIicUnityCompat.AppendQuad(v, uv, col, tri, mid0, mid1, new Vector3(x1, y1 - 0.5f, w1), new Vector3(x0, y0 - 0.5f, w0), c0, c1, true);
            }
            return PodIicUnityCompat.FinalizeMesh("PodIIC_GiantLeafArch", v, uv, col, tri);
        }

        private static Mesh BuildToothedSawbladeMesh(float radius, float thickness, int teeth, Color bladeTint)
        {
            var v = new List<Vector3>(teeth * 12); var uv = new List<Vector2>(teeth * 12);
            var col = new List<Color>(teeth * 12); var tri = new List<int>(teeth * 18);
            PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, new Vector3(0f, -thickness * 0.5f, 0f), new Vector3(0f, thickness * 0.5f, 0f), radius * 0.78f, radius * 0.78f, teeth, bladeTint * 0.8f, bladeTint, true);
            for (int i = 0; i < teeth; i++)
            {
                float a0 = (i / (float)teeth) * Mathf.PI * 2f, a1 = ((i + 0.55f) / teeth) * Mathf.PI * 2f;
                Vector3 p0 = new Vector3(Mathf.Cos(a0) * radius * 0.76f, 0f, Mathf.Sin(a0) * radius * 0.76f);
                Vector3 p1 = new Vector3(Mathf.Cos(a1) * radius * 0.76f, 0f, Mathf.Sin(a1) * radius * 0.76f);
                Vector3 tip = new Vector3(Mathf.Cos(a0 + 0.12f) * radius, 0f, Mathf.Sin(a0 + 0.12f) * radius);
                PodIicUnityCompat.AppendQuad(v, uv, col, tri, p0, tip, tip + Vector3.up * 0.18f, p1, bladeTint, Color.white, true);
            }
            return PodIicUnityCompat.FinalizeMesh("PodIIC_ToothedSawblade", v, uv, col, tri);
        }

        private static Mesh BuildDewCondenserDomeMesh(float radius, float height)
        {
            var v = new List<Vector3>(64); var uv = new List<Vector2>(64);
            var col = new List<Color>(64); var tri = new List<int>(96);
            PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, Vector3.zero, new Vector3(0f, height * 0.6f, 0f), radius, radius * 0.86f, 10, new Color(0.42f, 0.27f, 0.14f, 1f), new Color(0.62f, 0.44f, 0.22f, 1f), false);
            PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, new Vector3(0f, height * 0.6f, 0f), new Vector3(0f, height, 0f), radius * 0.92f, 0.35f, 10, new Color(0.24f, 0.66f, 0.46f, 1f), new Color(0.55f, 0.92f, 0.74f, 1f), true);
            return PodIicUnityCompat.FinalizeMesh("PodIIC_DewCondenserDome", v, uv, col, tri);
        }

        private static Mesh BuildThinVaporRingMesh(float majorRadius, float bandHeight, int segments)
        {
            var v = new List<Vector3>(segments * 4); var uv = new List<Vector2>(segments * 4);
            var col = new List<Color>(segments * 4); var tri = new List<int>(segments * 6);
            Color bottom = new Color(0.70f, 0.98f, 0.88f, 0.52f), top = new Color(0.92f, 1.00f, 0.96f, 0.08f);
            for (int i = 0; i < segments; i++)
            {
                float a0 = (i / (float)segments) * Mathf.PI * 2f, a1 = ((i + 1) / (float)segments) * Mathf.PI * 2f;
                Vector3 b0 = new Vector3(Mathf.Cos(a0) * majorRadius, 0f, Mathf.Sin(a0) * majorRadius);
                Vector3 b1 = new Vector3(Mathf.Cos(a1) * majorRadius, 0f, Mathf.Sin(a1) * majorRadius);
                PodIicUnityCompat.AppendQuad(v, uv, col, tri, b0, b1, b1 + Vector3.up * bandHeight, b0 + Vector3.up * bandHeight, bottom, top, true);
            }
            return PodIicUnityCompat.FinalizeMesh("PodIIC_DewVaporRing", v, uv, col, tri);
        }
    }

    internal sealed class AmberResinBridgeVisual : MonoBehaviour
    {
        private NeutralBotPositionChange _sourceMover;
        private float _phase;

        public void Bind(NeutralBotPositionChange mover, float phaseOffset) { _sourceMover = mover; _phase = phaseOffset; }

        private void Update()
        {
            float pulse = 1f + 0.035f * Mathf.Sin(Time.time * 2.1f + _phase);
            float spanBoost = (_sourceMover != null && _sourceMover.duration > 0.1f) ? 1f : 0.95f;
            transform.localScale = new Vector3(spanBoost, pulse, 1f);
        }
    }

    internal sealed class BotanicalDewSawmillVisual : MonoBehaviour
    {
        private VillageMain _village;
        private Transform _wheel, _ringA, _ringB;
        private float _degPerSec = 90f;

        public void Configure(VillageMain village, Transform wheel, Transform ringA, Transform ringB, float degPerSec)
        {
            _village = village; _wheel = wheel; _ringA = ringA; _ringB = ringB; _degPerSec = degPerSec;
        }

        private void Update()
        {
            float mult = (_village != null && _village.playerId > 0) ? 1.35f : 0.85f;
            if (_wheel != null) _wheel.Rotate(0f, _degPerSec * mult * Time.deltaTime, 0f, Space.Self);
            AnimateRing(_ringA, 0f);
            AnimateRing(_ringB, 0.5f);
        }

        private static void AnimateRing(Transform ring, float offset)
        {
            if (ring == null) return;
            float cycle = Mathf.Repeat(Time.time * 0.42f + offset, 1f);
            ring.localPosition = new Vector3(0f, 4.2f + cycle * 4.8f, 0f);
            float s = 0.72f + cycle * 0.65f;
            ring.localScale = new Vector3(s, 1f - cycle * 0.4f, s);
        }
    }
}
