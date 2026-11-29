using System;
using System.Collections.Generic;
using FirstWoodWar.Ekol2.Contracts;
using UnityEngine;

namespace FirstWoodWar.Ekol2.Pods.Regions4To8
{
    /// <summary>
    /// ORGAN II-C (Koltuk 26–28): Bölge 8 map33 Karaçalı/Org Katedrali, map34 Biyolüminesans Mantar Mağarası
    /// ve map35 Taht Salonu (381.19m gerçek OBB tavan yüksekliğine uyumlu, Trebuchet balistik yayını kesmeyen
    /// sıfır-Collider prosedürel gotik kaburgalı tonoz + 4 sızdırmaz perde duvar + taban etekliği + vitray korona
    /// huzmeleri + %0 uçurum/gökyüzü boşluğu).
    /// </summary>
    [FirstWoodWar.Ekol2.Contracts.Ekol2Module("Pod_IIC", 25, 30)]
    public sealed class FwwRegion8VaultedCathedralThronePod : IEkol2PresentationModule
    {
        private static bool _subscribed;

        public string ModuleName => "Pod_IIC_Region8_VaultedCathedralThrone";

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
            if (!FwwRegions4To8GroundTruthTable.TryGetMap(scene, out FwwMapGroundTruthRecord gt))
            {
                return;
            }
            if (scene == "map33" || scene == "map34" || scene == "map35")
            {
                BuildVaultedRegion8Interior(gt);
            }
        }

        private static void BuildVaultedRegion8Interior(FwwMapGroundTruthRecord gt)
        {
            GameObject root = PodIicUnityCompat.GetOrCreateSceneRoot("Ekol2_PodIIC_" + gt.SceneName + "_VaultedEnclosure", out bool existed);
            if (existed)
            {
                return;
            }

            bool isOrganCathedral = gt.SceneName == "map33";
            bool isMushroomCavern = gt.SceneName == "map34";
            bool isThroneHall = gt.SceneName == "map35";

            // Trebuchet balistik yayını kesmeyen tavan yüksekliği (map35'te gerçek OBB yüksekliği 381.19m!)
            float safeBallisticApex = ComputeSafeBallisticClearance(gt);
            float crownHeight = isThroneHall
                ? Mathf.Max(gt.WorldBoundsMax.y, 381.19f)
                : Mathf.Max(safeBallisticApex + 65f, isOrganCathedral ? 186f : 164f);
            float wallSpringY = crownHeight * 0.62f;
            float basalSkirtY = Mathf.Min(gt.WorldBoundsMin.y, gt.EntityBoundsMin.y) - 42f;

            // %0 uçurum/gökyüzü boşluğu için 36m taşma paylı tam kapalı 4 duvar + sivri tonoz + alt mahzen etekliği
            float minX = Mathf.Min(gt.WorldBoundsMin.x, gt.EntityBoundsMin.x) - 36f;
            float maxX = Mathf.Max(gt.WorldBoundsMax.x, gt.EntityBoundsMax.x) + 36f;
            float minZ = Mathf.Min(gt.WorldBoundsMin.z, gt.EntityBoundsMin.z) - 36f;
            float maxZ = Mathf.Max(gt.WorldBoundsMax.z, gt.EntityBoundsMax.z) + 36f;

            Color stoneBase = isMushroomCavern
                ? new Color(0.11f, 0.14f, 0.20f, 1f)
                : (isThroneHall ? new Color(0.20f, 0.15f, 0.14f, 1f) : new Color(0.16f, 0.15f, 0.18f, 1f));
            Color crownTint = isMushroomCavern
                ? new Color(0.08f, 0.28f, 0.34f, 1f)
                : (isThroneHall ? new Color(0.36f, 0.24f, 0.16f, 1f) : new Color(0.26f, 0.20f, 0.28f, 1f));

            Material masonryMat = PodIicUnityCompat.CreateSafeMaterial(Color.white, false);
            Material coronaMat = PodIicUnityCompat.CreateSafeMaterial(
                isMushroomCavern ? new Color(0.22f, 0.96f, 0.84f, 0.38f) : new Color(1.00f, 0.78f, 0.32f, 0.30f),
                true, true);

            // 1) 4 Duvar + Taban Mahzen Etekliği + Gotik Sivri Kemerli Tonoz Zarfı (%0 Gökyüzü Boşluğu)
            Mesh shellMesh = BuildSealedGothicVaultShellMesh(minX, maxX, minZ, maxZ, basalSkirtY, wallSpringY, crownHeight, 8, stoneBase, crownTint);
            PodIicUnityCompat.AttachProceduralMesh(root.transform, "SealedCathedralEnclosure_ZeroSkyGap", shellMesh, masonryMat, Vector3.zero, Quaternion.identity, Vector3.one, true);

            // 2) Kaburgalı Gotik Tonoz Kemerleri ve Demet Sütunlar (Collider = 0, Trebuchet yayına sıfır müdahale)
            Mesh ribAndPiersMesh = BuildGothicVaultRibsAndClusteredPiersMesh(minX + 28f, maxX - 28f, minZ + 28f, maxZ - 28f, -12f, wallSpringY, crownHeight - 1.5f, 7, stoneBase * 1.25f, crownTint * 1.2f);
            PodIicUnityCompat.AttachProceduralMesh(root.transform, "GothicRibsAndClusteredPiers", ribAndPiersMesh, masonryMat, Vector3.zero, Quaternion.identity, Vector3.one, true);

            GameObject pulseTarget = null;
            if (isOrganCathedral || isThroneHall)
            {
                // 3) Anıtsal Org Boruları Cephesi (map33 Karaçalı/Org Katedrali ve map35 Kraliyet Apsisi)
                int pipeCount = isThroneHall ? 22 : 18;
                float organWidth = isThroneHall ? 148f : 116f;
                float organMaxH = isThroneHall ? 132f : 78f;
                Mesh organMesh = BuildCathedralPipeOrganMesh(pipeCount, organWidth, organMaxH);
                PodIicUnityCompat.AttachProceduralMesh(
                    root.transform, "CathedralPipeOrganRank", organMesh, masonryMat,
                    new Vector3((minX + maxX) * 0.5f, -4f, maxZ - 42f), Quaternion.Euler(0f, 180f, 0f), Vector3.one, true);

                // 4) Vitray Korona Huzmeleri (yüksek kemer pencerelerinden savaş sahnesine süzülen hacimsel ışık konileri)
                Mesh coronaMesh = BuildStainedGlassCoronaShaftsMesh(minX + 95f, maxX - 95f, maxZ - 48f, wallSpringY * 0.88f, 6, isThroneHall);
                pulseTarget = PodIicUnityCompat.AttachProceduralMesh(
                    root.transform, "StainedGlassCoronaShafts", coronaMesh, coronaMat, Vector3.zero, Quaternion.identity, Vector3.one);

                if (isThroneHall)
                {
                    // 5) map35 Kraliyet Taht Kürsüsü ve Gotik Baldaken (Castle2 / METABALL ekseninin arkasında)
                    Mesh throneMesh = BuildImperialThroneDaisMesh(46f, 68f);
                    PodIicUnityCompat.AttachProceduralMesh(
                        root.transform, "ImperialWoodThroneDais_381mHall", throneMesh, masonryMat,
                        new Vector3(252f, -2f, 182f), Quaternion.Euler(0f, -135f, 0f), Vector3.one, true);
                }
            }
            else if (isMushroomCavern)
            {
                // map34 Biyolüminesans Mantar Mağarası: lamelli dev biyolüminesans mantar kolonileri + spor haleleri
                Mesh shroomCluster = BuildBioluminescentMushroomClusterMesh(9.5f, 26f);
                for (int i = 0; i < gt.PathSwitchers.Length; i++)
                {
                    Vector3 p = gt.PathSwitchers[i].Position;
                    PodIicUnityCompat.AttachProceduralMesh(
                        root.transform, "BiolumMushroomColony_" + i, shroomCluster, masonryMat,
                        new Vector3(p.x + ((i % 2 == 0) ? -18f : 18f), -1.5f, p.z + 16f),
                        Quaternion.Euler(0f, i * 58f, 0f), Vector3.one * (0.85f + (i % 3) * 0.2f));
                }
                Mesh sporeCanopy = BuildStainedGlassCoronaShaftsMesh(minX + 85f, maxX - 85f, maxZ - 55f, wallSpringY * 0.78f, 5, false);
                pulseTarget = PodIicUnityCompat.AttachProceduralMesh(
                    root.transform, "BiolumSporeVeilShafts", sporeCanopy, coronaMat, Vector3.zero, Quaternion.identity, Vector3.one);
            }

            CathedralCoronaAndBallisticGuard guard = root.AddComponent<CathedralCoronaAndBallisticGuard>();
            guard.Configure(pulseTarget != null ? pulseTarget.transform : null, crownHeight, gt.TrebuchetPlace);
        }

        private static float ComputeSafeBallisticClearance(FwwMapGroundTruthRecord gt)
        {
            float maxChord = Vector3.Distance(gt.WorldBoundsMin, gt.WorldBoundsMax);
            float estimatedParabolaApex = Mathf.Clamp(maxChord * 0.11f, 68f, 145f);
            Trebuchet[] trebs = PodIicUnityCompat.FindSceneComponents<Trebuchet>();
            for (int i = 0; i < trebs.Length; i++)
            {
                if (trebs[i] != null && trebs[i].bulletPoint != null)
                {
                    estimatedParabolaApex = Mathf.Max(estimatedParabolaApex, trebs[i].bulletPoint.position.y + 75f);
                }
            }
            return estimatedParabolaApex;
        }

        private static Mesh BuildSealedGothicVaultShellMesh(
            float minX, float maxX, float minZ, float maxZ,
            float floorSkirtY, float springY, float crownY, int bays, Color wallColor, Color crownColor)
        {
            List<Vector3> v = new List<Vector3>(bays * 48);
            List<Vector2> uv = new List<Vector2>(bays * 48);
            List<Color> col = new List<Color>(bays * 48);
            List<int> tri = new List<int>(bays * 72);

            Color abyssFloorCol = wallColor * 0.45f;
            abyssFloorCol.a = 1f;

            // Alt mahzen taban düzlemi (kamera aşağı baksa bile %0 boşluk)
            PodIicUnityCompat.AppendQuad(
                v, uv, col, tri,
                new Vector3(minX, floorSkirtY, minZ), new Vector3(maxX, floorSkirtY, minZ),
                new Vector3(maxX, floorSkirtY, maxZ), new Vector3(minX, floorSkirtY, maxZ),
                abyssFloorCol, abyssFloorCol, true);

            // Kuzey ve Güney uç alınlık (gable) perde duvarları (tabandan tonoz zirvesine kadar kesintisiz)
            float midZ = (minZ + maxZ) * 0.5f;
            Vector3 wSW = new Vector3(minX, floorSkirtY, minZ), wNW = new Vector3(minX, floorSkirtY, maxZ);
            Vector3 wSE = new Vector3(maxX, floorSkirtY, minZ), wNE = new Vector3(maxX, floorSkirtY, maxZ);
            Vector3 sSW = new Vector3(minX, springY, minZ), sNW = new Vector3(minX, springY, maxZ);
            Vector3 sSE = new Vector3(maxX, springY, minZ), sNE = new Vector3(maxX, springY, maxZ);
            Vector3 cW = new Vector3(minX, crownY, midZ), cE = new Vector3(maxX, crownY, midZ);

            PodIicUnityCompat.AppendQuad(v, uv, col, tri, wSW, wNW, sNW, sSW, abyssFloorCol, wallColor, true);
            PodIicUnityCompat.AppendQuad(v, uv, col, tri, sSW, sNW, cW, cW, wallColor, crownColor, true);
            PodIicUnityCompat.AppendQuad(v, uv, col, tri, wNE, wSE, sSE, sNE, abyssFloorCol, wallColor, true);
            PodIicUnityCompat.AppendQuad(v, uv, col, tri, sNE, sSE, cE, cE, wallColor, crownColor, true);

            // Uzunlamasına (X ekseni boyunca) 2 yan perde duvar + çok-dilimli sivri gotik tonoz kabuğu
            int archSlices = 6;
            for (int b = 0; b < bays; b++)
            {
                float x0 = Mathf.Lerp(minX, maxX, (float)b / bays);
                float x1 = Mathf.Lerp(minX, maxX, (float)(b + 1) / bays);

                PodIicUnityCompat.AppendQuad(v, uv, col, tri, new Vector3(x0, floorSkirtY, minZ), new Vector3(x1, floorSkirtY, minZ), new Vector3(x1, springY, minZ), new Vector3(x0, springY, minZ), abyssFloorCol, wallColor, true);
                PodIicUnityCompat.AppendQuad(v, uv, col, tri, new Vector3(x1, floorSkirtY, maxZ), new Vector3(x0, floorSkirtY, maxZ), new Vector3(x0, springY, maxZ), new Vector3(x1, springY, maxZ), abyssFloorCol, wallColor, true);

                for (int s = 0; s < archSlices; s++)
                {
                    float u0 = (float)s / archSlices;
                    float u1 = (float)(s + 1) / archSlices;
                    Vector3 a0 = EvalPointedVaultProfile(x0, minZ, maxZ, springY, crownY, u0);
                    Vector3 a1 = EvalPointedVaultProfile(x0, minZ, maxZ, springY, crownY, u1);
                    Vector3 b0 = EvalPointedVaultProfile(x1, minZ, maxZ, springY, crownY, u0);
                    Vector3 b1 = EvalPointedVaultProfile(x1, minZ, maxZ, springY, crownY, u1);
                    Color c0 = Color.Lerp(wallColor, crownColor, 1f - Mathf.Abs(u0 * 2f - 1f));
                    Color c1 = Color.Lerp(wallColor, crownColor, 1f - Mathf.Abs(u1 * 2f - 1f));
                    PodIicUnityCompat.AppendQuad(v, uv, col, tri, a0, b0, b1, a1, c0, c1, true);
                }
            }
            return PodIicUnityCompat.FinalizeMesh("PodIIC_SealedGothicVaultShell", v, uv, col, tri);
        }

        private static Vector3 EvalPointedVaultProfile(float x, float minZ, float maxZ, float springY, float crownY, float u)
        {
            float z = Mathf.Lerp(minZ, maxZ, u);
            float distFromCenter = Mathf.Abs(u * 2f - 1f);
            float pointedFactor = Mathf.Sin((1f - distFromCenter) * Mathf.PI * 0.5f);
            float y = Mathf.Lerp(springY, crownY, pointedFactor);
            return new Vector3(x, y, z);
        }

        private static Mesh BuildGothicVaultRibsAndClusteredPiersMesh(
            float minX, float maxX, float minZ, float maxZ,
            float baseY, float springY, float crownY, int bays, Color pierCol, Color ribCol)
        {
            List<Vector3> v = new List<Vector3>(bays * 120);
            List<Vector2> uv = new List<Vector2>(bays * 120);
            List<Color> col = new List<Color>(bays * 120);
            List<int> tri = new List<int>(bays * 180);

            for (int b = 0; b <= bays; b++)
            {
                float x = Mathf.Lerp(minX, maxX, (float)b / bays);
                // Kuzey ve Güney demet gotik sütunlar (Clustered Piers)
                PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, new Vector3(x, baseY, minZ), new Vector3(x, springY, minZ), 4.8f, 3.4f, 8, pierCol * 0.8f, pierCol, true);
                PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, new Vector3(x, baseY, maxZ), new Vector3(x, springY, maxZ), 4.8f, 3.4f, 8, pierCol * 0.8f, pierCol, true);

                // Enine (Transverse) sivri gotik kaburga kemeri
                for (int s = 0; s < 6; s++)
                {
                    Vector3 p0 = EvalPointedVaultProfile(x, minZ, maxZ, springY, crownY, s / 6f);
                    Vector3 p1 = EvalPointedVaultProfile(x, minZ, maxZ, springY, crownY, (s + 1) / 6f);
                    PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, p0, p1, 1.9f, 1.6f, 4, pierCol, ribCol, false);
                }

                // Çapraz (Quadripartite Diagonal) kaburga kemerleri
                if (b < bays)
                {
                    float nextX = Mathf.Lerp(minX, maxX, (float)(b + 1) / bays);
                    Vector3 apex = new Vector3((x + nextX) * 0.5f, crownY, (minZ + maxZ) * 0.5f);
                    PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, new Vector3(x, springY, minZ), apex, 1.4f, 1.1f, 4, pierCol, ribCol, false);
                    PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, new Vector3(nextX, springY, maxZ), apex, 1.4f, 1.1f, 4, pierCol, ribCol, false);
                    PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, new Vector3(x, springY, maxZ), apex, 1.4f, 1.1f, 4, pierCol, ribCol, false);
                    PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, new Vector3(nextX, springY, minZ), apex, 1.4f, 1.1f, 4, pierCol, ribCol, false);
                }
            }
            return PodIicUnityCompat.FinalizeMesh("PodIIC_GothicRibsAndPiers", v, uv, col, tri);
        }

        private static Mesh BuildCathedralPipeOrganMesh(int pipeCount, float totalWidth, float maxPipeH)
        {
            List<Vector3> v = new List<Vector3>(pipeCount * 36);
            List<Vector2> uv = new List<Vector2>(pipeCount * 36);
            List<Color> col = new List<Color>(pipeCount * 36);
            List<int> tri = new List<int>(pipeCount * 54);

            Color walnut = new Color(0.26f, 0.14f, 0.08f, 1f);
            Color brassPipe = new Color(0.84f, 0.68f, 0.34f, 1f);
            Color pewterCrown = new Color(0.92f, 0.88f, 0.78f, 1f);

            PodIicUnityCompat.AppendTaperedPrism(
                v, uv, col, tri, new Vector3(-totalWidth * 0.52f, 0f, 0f), new Vector3(totalWidth * 0.52f, 0f, 0f),
                6.5f, 6.5f, 4, walnut, walnut * 1.2f, true);

            for (int i = 0; i < pipeCount; i++)
            {
                float u = (pipeCount == 1) ? 0.5f : (float)i / (pipeCount - 1);
                float x = (u - 0.5f) * totalWidth;
                float sym = 1f - Mathf.Abs(u * 2f - 1f);
                float h = maxPipeH * (0.38f + 0.62f * sym);
                float r = Mathf.Lerp(1.25f, 2.85f, sym);
                Vector3 foot = new Vector3(x, 6f, 0f);
                Vector3 mouth = new Vector3(x, 12f, 0f);
                Vector3 top = new Vector3(x, 12f + h, 0f);
                PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, foot, mouth, r * 0.38f, r, 8, walnut, brassPipe, false);
                PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, mouth, top, r, r * 0.94f, 8, brassPipe, pewterCrown, true);
            }
            return PodIicUnityCompat.FinalizeMesh("PodIIC_CathedralPipeOrgan", v, uv, col, tri);
        }

        private static Mesh BuildStainedGlassCoronaShaftsMesh(float minX, float maxX, float sourceZ, float sourceY, int count, bool royalPalette)
        {
            List<Vector3> v = new List<Vector3>(count * 16);
            List<Vector2> uv = new List<Vector2>(count * 16);
            List<Color> col = new List<Color>(count * 16);
            List<int> tri = new List<int>(count * 24);

            for (int i = 0; i < count; i++)
            {
                float u = (count <= 1) ? 0.5f : (float)i / (count - 1);
                float x = Mathf.Lerp(minX, maxX, u);
                Color roseTop = royalPalette
                    ? ((i % 2 == 0) ? new Color(1f, 0.78f, 0.24f, 0.42f) : new Color(0.95f, 0.26f, 0.34f, 0.36f))
                    : ((i % 2 == 0) ? new Color(0.24f, 0.95f, 0.86f, 0.38f) : new Color(0.58f, 0.38f, 0.98f, 0.34f));
                Color fadeFloor = new Color(roseTop.r, roseTop.g, roseTop.b, 0.0f);

                Vector3 src = new Vector3(x, sourceY, sourceZ);
                Vector3 dst = new Vector3(x - 24f, 1.5f, sourceZ - 145f);
                PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, src, dst, 7.5f, 26f, 6, roseTop, fadeFloor, false);
            }
            return PodIicUnityCompat.FinalizeMesh("PodIIC_StainedGlassCoronaShafts", v, uv, col, tri);
        }

        private static Mesh BuildBioluminescentMushroomClusterMesh(float capRadius, float stalkHeight)
        {
            List<Vector3> v = new List<Vector3>(160);
            List<Vector2> uv = new List<Vector2>(160);
            List<Color> col = new List<Color>(160);
            List<int> tri = new List<int>(240);

            Color stalkCol = new Color(0.18f, 0.28f, 0.38f, 1f);
            Color gillGlow = new Color(0.18f, 0.98f, 0.86f, 1f);
            Color capTop = new Color(0.32f, 0.22f, 0.68f, 1f);

            for (int m = 0; m < 3; m++)
            {
                float s = (m == 0) ? 1f : (0.55f + m * 0.12f);
                Vector3 off = (m == 0) ? Vector3.zero : new Vector3((m == 1 ? -1f : 1f) * capRadius * 0.95f, 0f, m * 3.2f);
                Vector3 neck = off + new Vector3(0f, stalkHeight * s, 0f);
                PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, off, neck, capRadius * 0.22f * s, capRadius * 0.15f * s, 8, stalkCol, gillGlow, false);
                PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, neck + Vector3.down * 1.1f, neck + Vector3.up * (capRadius * 0.45f * s), capRadius * s, capRadius * 0.18f * s, 10, gillGlow, capTop, true);
            }
            return PodIicUnityCompat.FinalizeMesh("PodIIC_BiolumMushroomCluster", v, uv, col, tri);
        }

        private static Mesh BuildImperialThroneDaisMesh(float radius, float baldachinHeight)
        {
            List<Vector3> v = new List<Vector3>(192);
            List<Vector2> uv = new List<Vector2>(192);
            List<Color> col = new List<Color>(192);
            List<int> tri = new List<int>(288);

            Color obsidian = new Color(0.16f, 0.12f, 0.14f, 1f);
            Color gildedOak = new Color(0.86f, 0.64f, 0.22f, 1f);
            PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, Vector3.zero, new Vector3(0f, 6.5f, 0f), radius, radius * 0.78f, 8, obsidian, gildedOak * 0.7f, true);
            PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, new Vector3(0f, 6.5f, 0f), new Vector3(0f, 12f, 0f), radius * 0.56f, radius * 0.44f, 8, obsidian, gildedOak, true);
            PodIicUnityCompat.AppendTaperedPrism(v, uv, col, tri, new Vector3(0f, 12f, -6f), new Vector3(0f, baldachinHeight, -8f), 8.5f, 2.2f, 6, gildedOak * 0.85f, gildedOak, true);
            return PodIicUnityCompat.FinalizeMesh("PodIIC_ImperialThroneDais", v, uv, col, tri);
        }
    }

    internal sealed class CathedralCoronaAndBallisticGuard : MonoBehaviour
    {
        private Transform _coronaTransform;
        private float _verifiedCrownHeight;
        private Vector3 _trebuchetAnchor;

        public float VerifiedCrownHeight => _verifiedCrownHeight;
        public Vector3 TrebuchetAnchor => _trebuchetAnchor;

        public void Configure(Transform coronaTransform, float crownHeight, Vector3 trebuchetAnchor)
        {
            _coronaTransform = coronaTransform;
            _verifiedCrownHeight = crownHeight;
            _trebuchetAnchor = trebuchetAnchor;
        }

        private void Update()
        {
            if (_coronaTransform == null) return;
            float breathe = 1f + 0.025f * Mathf.Sin(Time.time * 1.15f);
            _coronaTransform.localScale = new Vector3(1f, breathe, 1f);
        }
    }
}
