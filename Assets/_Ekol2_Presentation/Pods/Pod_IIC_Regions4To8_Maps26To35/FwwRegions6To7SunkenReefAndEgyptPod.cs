using System;
using System.Collections.Generic;
using FirstWoodWar.Ekol2.Contracts;
using UnityEngine;

namespace FirstWoodWar.Ekol2.Pods.Regions4To8
{
    /// <summary>
    /// ORGAN II-C (Koltuk 22–25): Bölge 6 map28–29 Batık Kalyon Resifi / Kraken Çukuru (ahşap kalyon omurga
    /// kaburgaları, switch_cosmo29 usturlap kavşağı, akıntı türbinli batık gemi hızarı + ince kabarcık halkası)
    /// ve Bölge 7 map30–32 Mısır Tutulma Vahası (Nil kanalı Sakiye su çarklı Lübnan sediri fabrika, dikilitaşlar,
    /// piramitler, kumul ve tapınak sütunları). Tamamı prosedürel Mesh ile üretilir.
    /// </summary>
    [FirstWoodWar.Ekol2.Contracts.Ekol2Module("Pod_IIC", 22, 30)]
    public sealed class FwwRegions6To7SunkenReefAndEgyptPod : IEkol2PresentationModule
    {
        private static bool _subscribed;

        public string ModuleName => "Pod_IIC_Regions6To7_SunkenReefAndEgypt";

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
            if (scene == "map28" || scene == "map29") BuildRegion6SunkenReefAndKraken(gt, scene == "map29");
            else if (scene == "map30" || scene == "map31" || scene == "map32") BuildRegion7EgyptSaqiyaOasis(gt);
        }

        private static void BuildRegion6SunkenReefAndKraken(FwwMapGroundTruthRecord gt, bool isKrakenCosmo29)
        {
            GameObject root = PodIicUnityCompat.GetOrCreateSceneRoot("Ekol2_PodIIC_" + gt.SceneName + "_SunkenReef", out bool existed);
            if (existed) return;

            Material oakHullMat = PodIicUnityCompat.CreateSafeMaterial(new Color(0.27f, 0.19f, 0.12f, 1f), false);
            Material brassAstrolabeMat = PodIicUnityCompat.CreateSafeMaterial(new Color(0.76f, 0.64f, 0.26f, 1f), false);
            Material bubbleRingMat = PodIicUnityCompat.CreateSafeMaterial(new Color(0.56f, 0.92f, 1.00f, 0.54f), true, true);

            // Ahşap kalyon omurga kaburgaları: resif ve Kraken çukuru sınırlarında batık kalyon iskeletleri
            Mesh galleonHullMesh = BuildGalleonKeelAndRibsMesh(76f, 22f, 26f, 9);
            PodIicUnityCompat.AttachProceduralMesh(root.transform, "SunkenGalleonWreck_Port", galleonHullMesh, oakHullMat, new Vector3(gt.WorldBoundsMin.x + 88f, -6f, 65f), Quaternion.Euler(8f, 28f, -14f), Vector3.one, true);
            PodIicUnityCompat.AttachProceduralMesh(root.transform, "SunkenGalleonWreck_Starboard", galleonHullMesh, oakHullMat, new Vector3(gt.WorldBoundsMax.x - 68f, -7f, -45f), Quaternion.Euler(-6f, -142f, 12f), Vector3.one * 0.92f, true);

            if (isKrakenCosmo29)
            {
                Mesh krakenTrenchRim = BuildThinTorusRingMesh(44f, 3.2f, 24);
                PodIicUnityCompat.AttachProceduralMesh(root.transform, "KrakenAbyssPitRim_Map29", krakenTrenchRim, oakHullMat, new Vector3(28.38f, -3.5f, 0.07f), Quaternion.identity, Vector3.one);
            }

            // switch_cosmo29 usturlap kavşağı: PathSwitcher düğümlerine eşmerkezli usturlap halkaları bağlar
            Mesh outerGimbal = BuildThinTorusRingMesh(3.4f, 0.24f, 20);
            Mesh innerGimbal = BuildThinTorusRingMesh(2.35f, 0.18f, 18);
            PathSwitcher[] switchers = PodIicUnityCompat.FindSceneComponents<PathSwitcher>();
            for (int i = 0; i < switchers.Length; i++)
            {
                PathSwitcher sw = switchers[i];
                if (sw == null) continue;
                string tag = isKrakenCosmo29 ? ("switch_cosmo29_" + i) : ("switch_reef28_" + i);
                GameObject rig = new GameObject("Ekol2_" + tag);
                rig.transform.parent = sw.transform;
                rig.transform.localPosition = new Vector3(0f, 0.42f, 0f);
                rig.transform.localRotation = Quaternion.identity;
                rig.transform.localScale = Vector3.one;

                GameObject gOut = PodIicUnityCompat.AttachProceduralMesh(rig.transform, "AstrolabeOuterRing", outerGimbal, brassAstrolabeMat, Vector3.zero, Quaternion.identity, Vector3.one);
                GameObject gIn = PodIicUnityCompat.AttachProceduralMesh(rig.transform, "AstrolabeInnerRing", innerGimbal, brassAstrolabeMat, new Vector3(0f, 0.22f, 0f), Quaternion.Euler(14f, 0f, 0f), Vector3.one);
                rig.AddComponent<Cosmo29AstrolabeJunctionVisual>().Bind(sw, gOut.transform, gIn.transform);
            }

            // Akıntı türbinli batık gemi hızarı + ince kabarcık halkası (VillageMain)
            Mesh turbineMesh = BuildCurrentTurbineRotorMesh(3.5f, 6);
            Mesh thinBubbleMesh = BuildThinTorusRingMesh(2.6f, 0.11f, 24);
            VillageMain[] villages = PodIicUnityCompat.FindSceneComponents<VillageMain>();
            for (int i = 0; i < villages.Length; i++)
            {
                VillageMain vm = villages[i];
                if (vm == null || vm.name.StartsWith("Castle", StringComparison.OrdinalIgnoreCase)) continue;

                GameObject mill = new GameObject("Ekol2_SunkenTurbineSawmill_" + i);
                mill.transform.parent = vm.transform;
                mill.transform.localPosition = new Vector3(-3.8f, 1.2f, 2.6f);
                mill.transform.localRotation = Quaternion.identity;
                mill.transform.localScale = Vector3.one;

                GameObject rotor = PodIicUnityCompat.AttachProceduralMesh(mill.transform, "CurrentTurbineRotor", turbineMesh, brassAstrolabeMat, new Vector3(0f, 1.8f, 0f), Quaternion.identity, Vector3.one);
                GameObject bubble = PodIicUnityCompat.AttachProceduralMesh(mill.transform, "ThinBubbleRing", thinBubbleMesh, bubbleRingMat, new Vector3(0f, 2.8f, 0f), Quaternion.identity, Vector3.one);
                mill.AddComponent<SunkenTurbineSawmillVisual>().Configure(vm, rotor.transform, bubble.transform);
            }
        }

        private static void BuildRegion7EgyptSaqiyaOasis(FwwMapGroundTruthRecord gt)
        {
            GameObject root = PodIicUnityCompat.GetOrCreateSceneRoot("Ekol2_PodIIC_" + gt.SceneName + "_EgyptSaqiyaOasis", out bool existed);
            if (existed) return;

            Material sandstoneMat = PodIicUnityCompat.CreateSafeMaterial(new Color(0.84f, 0.69f, 0.42f, 1f), false);
            Material cedarWoodMat = PodIicUnityCompat.CreateSafeMaterial(new Color(0.49f, 0.28f, 0.14f, 1f), false);
            Material nileWaterMat = PodIicUnityCompat.CreateSafeMaterial(new Color(0.12f, 0.52f, 0.68f, 0.74f), true);

            // Kumul kemerleri (map30 [-395.42..588.03], map31, map32 ufuk hattı boyunca sinüzoidal kumullar)
            Mesh northDune = BuildDesertDuneBeltMesh(gt.WorldBoundsMin.x, gt.WorldBoundsMax.x, gt.WorldBoundsMax.z - 65f, 58f, 26f, 22);
            Mesh southDune = BuildDesertDuneBeltMesh(gt.WorldBoundsMin.x, gt.WorldBoundsMax.x, gt.WorldBoundsMin.z + 45f, 52f, 22f, 22);
            PodIicUnityCompat.AttachProceduralMesh(root.transform, "SaharaDuneRidge_North", northDune, sandstoneMat, Vector3.zero, Quaternion.identity, Vector3.one, true);
            PodIicUnityCompat.AttachProceduralMesh(root.transform, "SaharaDuneRidge_South", southDune, sandstoneMat, Vector3.zero, Quaternion.identity, Vector3.one, true);

            // Gerçek prosedürel Mısır piramitleri, dikilitaşlar ve papirüs/lotus tapınak sütunları
            Mesh pyramidMesh = BuildTruePyramidMesh(52f, 68f);
            PodIicUnityCompat.AttachProceduralMesh(root.transform, "EclipsePyramid_West", pyramidMesh, sandstoneMat, new Vector3(gt.WorldBoundsMin.x + 75f, -4f, gt.WorldBoundsMax.z - 120f), Quaternion.Euler(0f, 18f, 0f), Vector3.one, true);
            PodIicUnityCompat.AttachProceduralMesh(root.transform, "EclipsePyramid_East", pyramidMesh, sandstoneMat, new Vector3(gt.WorldBoundsMax.x - 65f, -4f, gt.WorldBoundsMax.z - 135f), Quaternion.Euler(0f, -12f, 0f), Vector3.one * 0.82f, true);

            Mesh obeliskMesh = BuildEgyptianObeliskMesh(1.9f, 21f, 3.4f);
            Mesh lotusColumnMesh = BuildLotusTempleColumnMesh(1.45f, 14.5f, 10);
            for (int i = 0; i < gt.VillagesAndSawmills.Length; i++)
            {
                FwwEntityAnchor anchor = gt.VillagesAndSawmills[i];
                if (!anchor.Name.StartsWith("Castle", StringComparison.OrdinalIgnoreCase)) continue;
                PodIicUnityCompat.AttachProceduralMesh(root.transform, "Obelisk_" + anchor.Name + "_L", obeliskMesh, sandstoneMat, anchor.Position + new Vector3(-14f, 0f, 12f), Quaternion.identity, Vector3.one, true);
                PodIicUnityCompat.AttachProceduralMesh(root.transform, "Obelisk_" + anchor.Name + "_R", obeliskMesh, sandstoneMat, anchor.Position + new Vector3(14f, 0f, -12f), Quaternion.identity, Vector3.one, true);
            }

            int colStride = Mathf.Max(1, gt.PathSwitchers.Length / 6);
            for (int i = 0; i < gt.PathSwitchers.Length; i += colStride)
            {
                Vector3 p = gt.PathSwitchers[i].Position;
                PodIicUnityCompat.AttachProceduralMesh(root.transform, "TempleLotusColumn_" + i, lotusColumnMesh, sandstoneMat, p + new Vector3(7.5f, -0.3f, 7.5f), Quaternion.identity, Vector3.one, true);
            }

            // Nil kanalı Sakiye su çarklı Lübnan sediri fabrika (VillageMain düğümlerinde)
            Mesh canalTroughMesh = BuildNileCanalAndCedarFrameMesh(11f, 3.2f);
            Mesh saqiyaWheelMesh = BuildSaqiyaWaterwheelMesh(4.1f, 12);
            Mesh waterStripMesh = BuildCanalWaterRibbonMesh(10.6f, 2.2f);
            VillageMain[] villages = PodIicUnityCompat.FindSceneComponents<VillageMain>();
            for (int i = 0; i < villages.Length; i++)
            {
                VillageMain vm = villages[i];
                if (vm == null || vm.name.StartsWith("Castle", StringComparison.OrdinalIgnoreCase)) continue;

                GameObject fac = new GameObject("Ekol2_EgyptSaqiyaCedarFactory_" + i);
                fac.transform.parent = vm.transform;
                fac.transform.localPosition = new Vector3(4.6f, 0.1f, -3.4f);
                fac.transform.localRotation = Quaternion.Euler(0f, 32f, 0f);
                fac.transform.localScale = Vector3.one;

                PodIicUnityCompat.AttachProceduralMesh(fac.transform, "CedarFrameAndStoneCanal", canalTroughMesh, sandstoneMat, Vector3.zero, Quaternion.identity, Vector3.one, true);
                PodIicUnityCompat.AttachProceduralMesh(fac.transform, "NileCanalStream", waterStripMesh, nileWaterMat, new Vector3(0f, 0.55f, 0f), Quaternion.identity, Vector3.one);
                GameObject wheel = PodIicUnityCompat.AttachProceduralMesh(fac.transform, "LebaneseCedarSaqiyaWheel", saqiyaWheelMesh, cedarWoodMat, new Vector3(0f, 4.2f, 0f), Quaternion.identity, Vector3.one);
                fac.AddComponent<EgyptSaqiyaMillVisual>().Configure(vm, wheel.transform);
            }
        }

        private static Mesh BuildGalleonKeelAndRibsMesh(float keelLen, float halfBeam, float ribHeight, int ribPairs)
        {
            var v = new List<Vector3>(512); var uv = new List<Vector2>(512);
            var col = new List<Color>(512); var tri = new List<int>(768);
            Color darkOak = new Color(0.19f, 0.13f, 0.08f, 1f), barnacleOak = new Color(0.32f, 0.36f, 0.28f, 1f);

            PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, new Vector3(0f, 0f, -keelLen * 0.5f), new Vector3(0f, 2.5f, keelLen * 0.5f), 1.6f, 1.3f, 6, darkOak, barnacleOak, true);
            for (int r = 0; r < ribPairs; r++)
            {
                float t = (r + 0.5f) / ribPairs;
                float z = Mathf.Lerp(-keelLen * 0.44f, keelLen * 0.44f, t);
                float hs = Mathf.Sin(t * Mathf.PI) * 0.75f + 0.25f;
                for (int side = -1; side <= 1; side += 2)
                {
                    Vector3 p0 = new Vector3(side * 1.1f, 0.4f, z);
                    Vector3 p1 = new Vector3(side * halfBeam * hs, ribHeight * 0.42f * hs, z);
                    Vector3 p2 = new Vector3(side * halfBeam * 0.86f * hs, ribHeight * hs, z + 1.4f);
                    PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, p0, p1, 0.95f, 0.78f, 5, darkOak, barnacleOak, false);
                    PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, p1, p2, 0.78f, 0.42f, 5, barnacleOak, darkOak, true);
                }
            }
            return PodIicUnityCompat.FinalizeMesh("PodIIC_SunkenGalleonKeelRibs", v, uv, col, tri);
        }

        private static Mesh BuildThinTorusRingMesh(float majorRadius, float minorRadius, int majorSegs)
        {
            var v = new List<Vector3>(majorSegs * 16); var uv = new List<Vector2>(majorSegs * 16);
            var col = new List<Color>(majorSegs * 16); var tri = new List<int>(majorSegs * 24);
            Color cA = new Color(0.72f, 0.88f, 0.96f, 0.75f), cB = new Color(0.95f, 0.86f, 0.48f, 0.85f);
            for (int i = 0; i < majorSegs; i++)
            {
                float a0 = (i / (float)majorSegs) * Mathf.PI * 2f, a1 = ((i + 1) / (float)majorSegs) * Mathf.PI * 2f;
                Vector3 p0 = new Vector3(Mathf.Cos(a0) * majorRadius, 0f, Mathf.Sin(a0) * majorRadius);
                Vector3 p1 = new Vector3(Mathf.Cos(a1) * majorRadius, 0f, Mathf.Sin(a1) * majorRadius);
                PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, p0, p1, minorRadius, minorRadius, 4, cA, cB, false);
            }
            return PodIicUnityCompat.FinalizeMesh("PodIIC_ThinTorusRing", v, uv, col, tri);
        }

        private static Mesh BuildCurrentTurbineRotorMesh(float radius, int blades)
        {
            var v = new List<Vector3>(160); var uv = new List<Vector2>(160);
            var col = new List<Color>(160); var tri = new List<int>(240);
            Color hubCol = new Color(0.28f, 0.46f, 0.42f, 1f), tipCol = new Color(0.62f, 0.84f, 0.74f, 1f);
            PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, new Vector3(0f, -0.6f, 0f), new Vector3(0f, 0.6f, 0f), 0.75f, 0.65f, 8, hubCol, tipCol, true);
            for (int i = 0; i < blades; i++)
            {
                float a = (i / (float)blades) * Mathf.PI * 2f;
                Vector3 dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                Vector3 side = new Vector3(-dir.z, 0.38f, dir.x) * 0.65f;
                PodIicUnityCompat.AppendQuad(v, uv, col, tri, dir * 0.6f - side, dir * radius - side * 0.6f, dir * radius + side, dir * 0.6f + side * 0.5f, hubCol, tipCol, true);
            }
            return PodIicUnityCompat.FinalizeMesh("PodIIC_CurrentTurbineRotor", v, uv, col, tri);
        }

        private static Mesh BuildDesertDuneBeltMesh(float minX, float maxX, float zCenter, float halfDepth, float crestH, int segs)
        {
            var v = new List<Vector3>(segs * 8); var uv = new List<Vector2>(segs * 8);
            var col = new List<Color>(segs * 8); var tri = new List<int>(segs * 12);
            Color shadowSand = new Color(0.68f, 0.50f, 0.28f, 1f), sunCrest = new Color(0.95f, 0.82f, 0.52f, 1f);
            for (int i = 0; i < segs; i++)
            {
                float x0 = Mathf.Lerp(minX, maxX, (float)i / segs), x1 = Mathf.Lerp(minX, maxX, (float)(i + 1) / segs);
                float h0 = crestH * (0.65f + 0.35f * Mathf.Sin(i * 0.85f)), h1 = crestH * (0.65f + 0.35f * Mathf.Sin((i + 1) * 0.85f));
                Vector3 c0 = new Vector3(x0, h0, zCenter + Mathf.Cos(i * 0.6f) * 14f);
                Vector3 c1 = new Vector3(x1, h1, zCenter + Mathf.Cos((i + 1) * 0.6f) * 14f);
                PodIicUnityCompat.AppendQuad(v, uv, col, tri, new Vector3(x0, -8f, zCenter - halfDepth), new Vector3(x1, -8f, zCenter - halfDepth), c1, c0, shadowSand, sunCrest, true);
                PodIicUnityCompat.AppendQuad(v, uv, col, tri, c0, c1, new Vector3(x1, -10f, zCenter + halfDepth), new Vector3(x0, -10f, zCenter + halfDepth), sunCrest, shadowSand, true);
            }
            return PodIicUnityCompat.FinalizeMesh("PodIIC_DesertDuneBelt", v, uv, col, tri);
        }

        private static Mesh BuildTruePyramidMesh(float baseRadius, float height)
        {
            var v = new List<Vector3>(32); var uv = new List<Vector2>(32);
            var col = new List<Color>(32); var tri = new List<int>(48);
            PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, Vector3.zero, new Vector3(0f, height * 0.84f, 0f), baseRadius, baseRadius * 0.16f, 4, new Color(0.72f, 0.56f, 0.32f, 1f), new Color(0.92f, 0.78f, 0.48f, 1f), false);
            PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, new Vector3(0f, height * 0.84f, 0f), new Vector3(0f, height, 0f), baseRadius * 0.16f, 0.05f, 4, new Color(0.98f, 0.84f, 0.28f, 1f), new Color(1f, 0.95f, 0.62f, 1f), true);
            return PodIicUnityCompat.FinalizeMesh("PodIIC_EgyptPyramid", v, uv, col, tri);
        }

        private static Mesh BuildEgyptianObeliskMesh(float baseRadius, float shaftHeight, float pyramidionH)
        {
            var v = new List<Vector3>(48); var uv = new List<Vector2>(48);
            var col = new List<Color>(48); var tri = new List<int>(72);
            PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, Vector3.zero, new Vector3(0f, 1.8f, 0f), baseRadius * 1.35f, baseRadius * 1.15f, 4, new Color(0.56f, 0.44f, 0.28f, 1f), new Color(0.68f, 0.54f, 0.34f, 1f), false);
            PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, new Vector3(0f, 1.8f, 0f), new Vector3(0f, shaftHeight, 0f), baseRadius, baseRadius * 0.62f, 4, new Color(0.78f, 0.62f, 0.38f, 1f), new Color(0.88f, 0.72f, 0.46f, 1f), false);
            PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, new Vector3(0f, shaftHeight, 0f), new Vector3(0f, shaftHeight + pyramidionH, 0f), baseRadius * 0.62f, 0.04f, 4, new Color(0.98f, 0.82f, 0.24f, 1f), new Color(1f, 0.96f, 0.68f, 1f), true);
            return PodIicUnityCompat.FinalizeMesh("PodIIC_EgyptObelisk", v, uv, col, tri);
        }

        private static Mesh BuildLotusTempleColumnMesh(float radius, float height, int flutes)
        {
            var v = new List<Vector3>(128); var uv = new List<Vector2>(128);
            var col = new List<Color>(128); var tri = new List<int>(192);
            Color stoneBase = new Color(0.74f, 0.58f, 0.36f, 1f), lotusCap = new Color(0.32f, 0.68f, 0.58f, 1f);
            PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, Vector3.zero, new Vector3(0f, height * 0.8f, 0f), radius, radius * 0.84f, flutes, stoneBase, stoneBase * 1.12f, false);
            PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, new Vector3(0f, height * 0.8f, 0f), new Vector3(0f, height, 0f), radius * 0.84f, radius * 1.48f, flutes, stoneBase, lotusCap, true);
            return PodIicUnityCompat.FinalizeMesh("PodIIC_LotusTempleColumn", v, uv, col, tri);
        }

        private static Mesh BuildNileCanalAndCedarFrameMesh(float length, float width)
        {
            var v = new List<Vector3>(96); var uv = new List<Vector2>(96);
            var col = new List<Color>(96); var tri = new List<int>(144);
            Color stone = new Color(0.76f, 0.63f, 0.42f, 1f), cedar = new Color(0.46f, 0.26f, 0.12f, 1f);
            float hw = width * 0.5f, hl = length * 0.5f;
            PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, new Vector3(-hl, 0f, -hw), new Vector3(hl, 0f, -hw), 0.55f, 0.55f, 4, stone, stone, true);
            PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, new Vector3(-hl, 0f, hw), new Vector3(hl, 0f, hw), 0.55f, 0.55f, 4, stone, stone, true);
            PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, new Vector3(0f, 0f, -hw), new Vector3(0f, 5.2f, -hw), 0.38f, 0.32f, 6, cedar, cedar, true);
            PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, new Vector3(0f, 0f, hw), new Vector3(0f, 5.2f, hw), 0.38f, 0.32f, 6, cedar, cedar, true);
            return PodIicUnityCompat.FinalizeMesh("PodIIC_NileCanalCedarFrame", v, uv, col, tri);
        }

        private static Mesh BuildCanalWaterRibbonMesh(float length, float width)
        {
            var v = new List<Vector3>(4); var uv = new List<Vector2>(4);
            var col = new List<Color>(4); var tri = new List<int>(6);
            float hl = length * 0.5f, hw = width * 0.5f;
            PodIicUnityCompat.AppendQuad(v, uv, col, tri, new Vector3(-hl, 0f, -hw), new Vector3(hl, 0f, -hw), new Vector3(hl, 0f, hw), new Vector3(-hl, 0f, hw), new Color(0.10f, 0.48f, 0.66f, 0.8f), new Color(0.28f, 0.76f, 0.88f, 0.8f), true);
            return PodIicUnityCompat.FinalizeMesh("PodIIC_NileWaterRibbon", v, uv, col, tri);
        }

        private static Mesh BuildSaqiyaWaterwheelMesh(float radius, int pots)
        {
            var v = new List<Vector3>(256); var uv = new List<Vector2>(256);
            var col = new List<Color>(256); var tri = new List<int>(384);
            Color cedar = new Color(0.52f, 0.29f, 0.14f, 1f), clayPot = new Color(0.76f, 0.42f, 0.24f, 1f);
            for (int i = 0; i < pots; i++)
            {
                float a0 = (i / (float)pots) * Mathf.PI * 2f, a1 = ((i + 1) / (float)pots) * Mathf.PI * 2f;
                Vector3 r0 = new Vector3(Mathf.Cos(a0) * radius, Mathf.Sin(a0) * radius, 0f);
                Vector3 r1 = new Vector3(Mathf.Cos(a1) * radius, Mathf.Sin(a1) * radius, 0f);
                PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, r0, r1, 0.22f, 0.22f, 4, cedar, cedar, false);
                if (i % 2 == 0) PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, Vector3.zero, r0, 0.16f, 0.14f, 4, cedar, cedar, false);
                PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, r0 + new Vector3(0f, 0f, -0.35f), r0 + new Vector3(0f, 0f, 0.35f), 0.32f, 0.22f, 6, clayPot, clayPot * 1.15f, true);
            }
            return PodIicUnityCompat.FinalizeMesh("PodIIC_CedarSaqiyaWheel", v, uv, col, tri);
        }
    }

    internal sealed class Cosmo29AstrolabeJunctionVisual : MonoBehaviour
    {
        private PathSwitcher _switcher;
        private Transform _outerRing, _innerRing;

        public void Bind(PathSwitcher switcher, Transform outerRing, Transform innerRing) { _switcher = switcher; _outerRing = outerRing; _innerRing = innerRing; }

        private void Update()
        {
            int state = (_switcher != null && _switcher.switcherValue >= 0) ? _switcher.switcherValue : 0;
            if (_outerRing != null) _outerRing.localRotation = Quaternion.Slerp(_outerRing.localRotation, Quaternion.Euler(0f, state * 72f, 0f), Time.deltaTime * 4.5f);
            if (_innerRing != null) _innerRing.Rotate(18f * Time.deltaTime, 42f * Time.deltaTime, 0f, Space.Self);
        }
    }

    internal sealed class SunkenTurbineSawmillVisual : MonoBehaviour
    {
        private VillageMain _village;
        private Transform _rotor, _bubbleRing;

        public void Configure(VillageMain village, Transform rotor, Transform bubbleRing) { _village = village; _rotor = rotor; _bubbleRing = bubbleRing; }

        private void Update()
        {
            float speed = (_village != null && _village.playerId > 0) ? 115f : 65f;
            if (_rotor != null) _rotor.Rotate(0f, speed * Time.deltaTime, 0f, Space.Self);
            if (_bubbleRing != null)
            {
                float t = Mathf.Repeat(Time.time * 0.48f, 1f);
                _bubbleRing.localPosition = new Vector3(0f, 2.2f + t * 5.6f, 0f);
                float scale = 0.78f + t * 0.52f;
                _bubbleRing.localScale = new Vector3(scale, 1f, scale);
            }
        }
    }

    internal sealed class EgyptSaqiyaMillVisual : MonoBehaviour
    {
        private VillageMain _village;
        private Transform _wheel;

        public void Configure(VillageMain village, Transform wheel) { _village = village; _wheel = wheel; }

        private void Update()
        {
            if (_wheel == null) return;
            float rpm = (_village != null && _village.playerId > 0) ? 48f : 26f;
            _wheel.Rotate(0f, 0f, -rpm * Time.deltaTime, Space.Self);
        }
    }
}
