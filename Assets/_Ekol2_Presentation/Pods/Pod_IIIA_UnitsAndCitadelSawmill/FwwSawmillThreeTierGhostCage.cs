// KOLTUK 34 — saw_mill_1 Kademe 1–3 Hayalet Kafes (VisualShell_NoPhysics), Kapalı Bronz Buhar Kazanı,
// UnitMover.cs:932 (XZ^2 <= 9.0f -> 3.00m) Çıkıntısız Bazalt Teslim Halkası ve 10.0sn Beyaz-Altın Buhar Halkası
using System;
using System.Collections.Generic;
using FirstWoodWar.Ekol2.Contracts;
using UnityEngine;

namespace FirstWoodWar.Ekol2.Pods.UnitsAndStructures
{
    public sealed class FwwSawmillGhostCageRuntimeDriver : MonoBehaviour
    {
        public const float ExactDeliveryRadiusMeters = 3.0f; // UnitMover.cs:932 -> 3.0^2 = 9.0f
        public const float DefaultSteamCycleSeconds = 10.0f; // VillageMain.miningTime = 10.0f

        public VillageMain SawmillVillage;
        public Transform PrimaryWheel;
        public Transform SecondaryWheelTier2;
        public Transform TertiaryWheelTier3;
        public Transform Tier2ArchShell;
        public Transform Tier3CanopyShell;
        public Transform SteamRingTransform;
        public MeshRenderer ApronRenderer;
        public MeshRenderer BoilerRenderer;

        private int _cachedTier = -1;
        private int _cachedOwner = -999;
        private float _steamTimer;

        private void LateUpdate()
        {
            if (SawmillVillage == null) return;

            int tier = Mathf.Clamp(SawmillVillage.level, 1, 3);
            if (tier != _cachedTier || SawmillVillage.playerId != _cachedOwner)
            {
                _cachedTier = tier;
                _cachedOwner = SawmillVillage.playerId;
                ApplyTierAndTeamVisuals(tier, _cachedOwner);
            }

            float dt = Time.deltaTime;
            float baseSpin = (155f + 45f * tier) * dt;
            if (PrimaryWheel != null) PrimaryWheel.Rotate(baseSpin, 0f, 0f, Space.Self);
            if (SecondaryWheelTier2 != null && tier >= 2) SecondaryWheelTier2.Rotate(-baseSpin * 1.18f, 0f, 0f, Space.Self);
            if (TertiaryWheelTier3 != null && tier >= 3) TertiaryWheelTier3.Rotate(baseSpin * 1.35f, 0f, 0f, Space.Self);

            // 10.0sn ritimli beyaz-altın buhar halkası (%0 açık alev, %0 kara duman!)
            float cycle = SawmillVillage.miningTime > 0.2f ? SawmillVillage.miningTime : DefaultSteamCycleSeconds;
            _steamTimer += dt;
            if (_steamTimer >= cycle) _steamTimer -= cycle;

            if (SteamRingTransform != null)
            {
                const float puffDuration = 2.4f;
                if (_steamTimer <= puffDuration)
                {
                    if (!SteamRingTransform.gameObject.activeSelf) SteamRingTransform.gameObject.SetActive(true);
                    float p = _steamTimer / puffDuration;
                    float ringScale = Mathf.Lerp(0.32f, 1.35f + 0.15f * tier, p) * (1f - p * 0.25f);
                    SteamRingTransform.localPosition = new Vector3(1.15f, 2.35f + p * 1.85f, -0.75f);
                    SteamRingTransform.localScale = new Vector3(ringScale, Mathf.Max(0.08f, 1f - p), ringScale);
                }
                else if (SteamRingTransform.gameObject.activeSelf)
                {
                    SteamRingTransform.gameObject.SetActive(false);
                }
            }
        }

        private void ApplyTierAndTeamVisuals(int tier, int ownerId)
        {
            if (SecondaryWheelTier2 != null) SecondaryWheelTier2.gameObject.SetActive(tier >= 2);
            if (Tier2ArchShell != null) Tier2ArchShell.gameObject.SetActive(tier >= 2);
            if (TertiaryWheelTier3 != null) TertiaryWheelTier3.gameObject.SetActive(tier >= 3);
            if (Tier3CanopyShell != null) Tier3CanopyShell.gameObject.SetActive(tier >= 3);

            Color mineral = FwwShouSugiBanMeshForge.ResolveTeamMineral(ownerId);
            if (ApronRenderer != null)
            {
                ApronRenderer.sharedMaterial = FwwShouSugiBanMeshForge.CreateEkol2Material(
                    "FWW_Sawmill_3mBasaltApron_P" + ownerId,
                    FwwShouSugiBanMeshForge.BasaltStone, mineral,
                    FwwShouSugiBanMeshForge.MineralInsigniaRatio, 0.05f + 0.01f * tier);
            }
            if (BoilerRenderer != null)
            {
                BoilerRenderer.sharedMaterial = FwwShouSugiBanMeshForge.CreateEkol2Material(
                    "FWW_Sawmill_SealedBronzeBoiler_T" + tier,
                    FwwShouSugiBanMeshForge.ForgedBronze, mineral, 0.20f, 0.04f);
            }
        }
    }

    [FirstWoodWar.Ekol2.Contracts.Ekol2Module("Pod_IIIA", 34, 43)]
    public sealed class FwwSawmillThreeTierGhostCage : IEkol2PresentationModule
    {
        private const string GhostCageRootName = "FWW_SawmillGhostCage_VisualShell_NoPhysics";

        private static bool _initialized;
        private static Mesh _sawWheelMesh;
        private static Mesh _sealedBoilerMesh;
        private static Mesh _basalt3mApronMesh;
        private static Mesh _whiteGoldSteamRingMesh;
        private static Mesh _tier2ArchMesh;
        private static Mesh _tier3CanopyMesh;

        public string ModuleName => "Pod_IIIA_SawmillThreeTierGhostCage";

        public void InitializeReadOnly()
        {
            if (_initialized) return;
            _initialized = true;
            GlobalEventsExt.OnLateLoad += SweepSawmillsReadOnly;
            GlobalEventsExt.OnVillageAdd += SweepSawmillsReadOnly;
            SweepSawmillsReadOnly();
        }

        public static void SweepSawmillsReadOnly()
        {
            UnityEngine.Object[] villages = UnityEngine.Object.FindObjectsOfType(typeof(VillageMain));
            for (int i = 0; i < villages.Length; i++)
            {
                var vm = villages[i] as VillageMain;
                if (vm != null && IsSawmillVillage(vm))
                {
                    AttachGhostCageIfMissing(vm);
                }
            }
        }

        public static bool IsSawmillVillage(VillageMain vm)
        {
            if (vm == null || vm.type == VillageType.Castle) return false;
            if (vm.workersPoint) return true;
            if (!string.IsNullOrEmpty(vm.villageIconBig) &&
                vm.villageIconBig.IndexOf("Sawmill", StringComparison.OrdinalIgnoreCase) >= 0) return true;
            return vm.gameObject.name.IndexOf("saw_mill", StringComparison.OrdinalIgnoreCase) >= 0;
        }

        public static void AttachGhostCageIfMissing(VillageMain vm)
        {
            if (vm == null) return;
            SuppressOpenFlameAndBlackSmoke(vm.transform);
            FwwShouSugiBanMeshForge.PurgeFakeSelectionRingsAndNeon(vm.transform);

            Transform existing = vm.transform.Find(GhostCageRootName);
            if (existing != null)
            {
                FwwShouSugiBanMeshForge.AssertZeroCollidersOnShell(existing.gameObject);
                return;
            }

            EnsureMeshesBuilt();
            Color mineral = FwwShouSugiBanMeshForge.ResolveTeamMineral(vm.playerId);

            Material bronzeMat = FwwShouSugiBanMeshForge.CreateEkol2Material(
                "FWW_Sawmill_ForgedBronze", FwwShouSugiBanMeshForge.ForgedBronze, mineral, 0.20f, 0.04f);
            Material woodMat = FwwShouSugiBanMeshForge.CreateEkol2Material(
                "FWW_Sawmill_ShouSugiBan", FwwShouSugiBanMeshForge.CharredCedarDark, mineral,
                FwwShouSugiBanMeshForge.MineralInsigniaRatio, 0.065f);
            Material basaltMat = FwwShouSugiBanMeshForge.CreateEkol2Material(
                "FWW_Sawmill_Basalt3mRing", FwwShouSugiBanMeshForge.BasaltStone, mineral,
                FwwShouSugiBanMeshForge.MineralInsigniaRatio, 0.06f);
            Material steamMat = FwwShouSugiBanMeshForge.CreateEkol2Material(
                "FWW_Sawmill_WhiteGoldSteam", FwwShouSugiBanMeshForge.CoronaWhiteGold,
                FwwShouSugiBanMeshForge.CoronaWhiteGold, 0.05f, 0.08f);

            GameObject cageRoot = FwwShouSugiBanMeshForge.CreateVisualShellNode(vm.transform, GhostCageRootName, null, null);

            // 1) UnitMover.cs:932 (XZ^2 <= 9.0f) ile 0.00m sapmayla örtüşen 3.0m çıkıntısız bazalt teslim halkası
            GameObject apronGo = FwwShouSugiBanMeshForge.CreateVisualShellNode(
                cageRoot.transform, "FWW_BasaltDeliveryRing_Exact3m", _basalt3mApronMesh, basaltMat);

            // 2) Kapalı bronz buhar kazanı (%0 açık alev, %0 kara duman)
            GameObject boilerGo = FwwShouSugiBanMeshForge.CreateVisualShellNode(
                cageRoot.transform, "FWW_SealedBronzeSteamBoiler", _sealedBoilerMesh, bronzeMat);
            boilerGo.transform.localPosition = new Vector3(1.15f, 0f, -0.75f);

            // 3) Kademe 1–3 dönen dövme-bronz bıçkı çarkları + Shou Sugi Ban kademe kemerleri
            GameObject wheel1 = FwwShouSugiBanMeshForge.CreateVisualShellNode(
                cageRoot.transform, "FWW_BronzeSawWheel_Tier1", _sawWheelMesh, bronzeMat);
            wheel1.transform.localPosition = new Vector3(-0.35f, 0.95f, 0.15f);

            GameObject wheel2 = FwwShouSugiBanMeshForge.CreateVisualShellNode(
                cageRoot.transform, "FWW_BronzeSawWheel_Tier2", _sawWheelMesh, bronzeMat);
            wheel2.transform.localPosition = new Vector3(-0.82f, 1.05f, 0.15f);
            wheel2.transform.localScale = Vector3.one * 0.88f;

            GameObject wheel3 = FwwShouSugiBanMeshForge.CreateVisualShellNode(
                cageRoot.transform, "FWW_BronzeSawWheel_Tier3", _sawWheelMesh, bronzeMat);
            wheel3.transform.localPosition = new Vector3(0.12f, 1.12f, 0.15f);
            wheel3.transform.localScale = Vector3.one * 0.92f;

            GameObject archT2 = FwwShouSugiBanMeshForge.CreateVisualShellNode(
                cageRoot.transform, "FWW_CedarFrame_Tier2", _tier2ArchMesh, woodMat);
            GameObject canopyT3 = FwwShouSugiBanMeshForge.CreateVisualShellNode(
                cageRoot.transform, "FWW_KintsugiCanopy_Tier3", _tier3CanopyMesh, woodMat);

            // 4) 10.0sn ritimli beyaz-altın buhar halkası
            GameObject steamGo = FwwShouSugiBanMeshForge.CreateVisualShellNode(
                cageRoot.transform, "FWW_WhiteGoldSteamPulseRing_10s", _whiteGoldSteamRingMesh, steamMat);
            steamGo.transform.localPosition = new Vector3(1.15f, 2.35f, -0.75f);

            FwwShouSugiBanMeshForge.AssertZeroCollidersOnShell(cageRoot);

            var driver = cageRoot.AddComponent<FwwSawmillGhostCageRuntimeDriver>();
            driver.SawmillVillage = vm;
            driver.PrimaryWheel = wheel1.transform;
            driver.SecondaryWheelTier2 = wheel2.transform;
            driver.TertiaryWheelTier3 = wheel3.transform;
            driver.Tier2ArchShell = archT2.transform;
            driver.Tier3CanopyShell = canopyT3.transform;
            driver.SteamRingTransform = steamGo.transform;
            driver.ApronRenderer = apronGo.GetComponent(typeof(MeshRenderer)) as MeshRenderer;
            driver.BoilerRenderer = boilerGo.GetComponent(typeof(MeshRenderer)) as MeshRenderer;
        }

        private static void SuppressOpenFlameAndBlackSmoke(Transform root)
        {
            Component[] particles = root.GetComponentsInChildren(typeof(ParticleSystem), true);
            for (int i = 0; i < particles.Length; i++)
            {
                var ps = particles[i] as ParticleSystem;
                if (ps == null) continue;
                string n = ps.gameObject.name;
                if (n.IndexOf("fire", StringComparison.OrdinalIgnoreCase) >= 0 ||
                    n.IndexOf("flame", StringComparison.OrdinalIgnoreCase) >= 0 ||
                    n.IndexOf("smoke", StringComparison.OrdinalIgnoreCase) >= 0 ||
                    n.IndexOf("soot", StringComparison.OrdinalIgnoreCase) >= 0)
                {
                    ps.Stop();
                    if (ps.renderer != null) ps.renderer.enabled = false;
                }
            }
        }

        private static void EnsureMeshesBuilt()
        {
            if (_basalt3mApronMesh == null) _basalt3mApronMesh = BuildExact3mBasaltApronMesh();
            if (_sealedBoilerMesh == null) _sealedBoilerMesh = BuildSealedBronzeBoilerMesh();
            if (_sawWheelMesh == null) _sawWheelMesh = BuildToothedBronzeSawWheelMesh();
            if (_whiteGoldSteamRingMesh == null) _whiteGoldSteamRingMesh = BuildWhiteGoldSteamTorusMesh();
            if (_tier2ArchMesh == null) _tier2ArchMesh = BuildTierFrameMesh(false);
            if (_tier3CanopyMesh == null) _tier3CanopyMesh = BuildTierFrameMesh(true);
        }

        private static Mesh BuildExact3mBasaltApronMesh()
        {
            var v = new List<Vector3>(220);
            var uv = new List<Vector2>(220);
            var col = new List<Color>(220);
            var tri = new List<int>(420);

            // Sıfır çıkıntılı (y = 0.012m) bazalt halka: dış sınır tam R = 3.00m (XZ^2 = 9.00f)
            FwwShouSugiBanMeshForge.AddFlatAnnulus(v, uv, col, tri, 0.012f,
                2.72f, FwwSawmillGhostCageRuntimeDriver.ExactDeliveryRadiusMeters, 48,
                FwwShouSugiBanMeshForge.BasaltStone, FwwShouSugiBanMeshForge.KintsugiGoldSap);
            return FwwShouSugiBanMeshForge.FinalizeMesh("FWW_Sawmill_Exact3mBasaltApron", v, uv, col, tri);
        }

        private static Mesh BuildSealedBronzeBoilerMesh()
        {
            var v = new List<Vector3>(160);
            var uv = new List<Vector2>(160);
            var col = new List<Color>(160);
            var tri = new List<int>(320);

            // Kapalı perçinli bronz kazan gövdesi + kubbe kapak + sızdırmaz tahliye valfi (%0 açık alev)
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, Vector3.zero, Vector3.up,
                1.65f, 0.56f, 0.52f, 12, FwwShouSugiBanMeshForge.BasaltStone, FwwShouSugiBanMeshForge.ForgedBronze);
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0f, 1.65f, 0f), Vector3.up,
                0.38f, 0.52f, 0.16f, 12, FwwShouSugiBanMeshForge.ForgedBronze, FwwShouSugiBanMeshForge.CoronaWhiteGold);
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0f, 2.03f, 0f), Vector3.up,
                0.34f, 0.11f, 0.14f, 8, FwwShouSugiBanMeshForge.ForgedBronze, FwwShouSugiBanMeshForge.CoronaWhiteGold);
            return FwwShouSugiBanMeshForge.FinalizeMesh("FWW_Sawmill_SealedBronzeBoiler", v, uv, col, tri);
        }

        private static Mesh BuildToothedBronzeSawWheelMesh()
        {
            const int teeth = 18;
            var v = new List<Vector3>(260);
            var uv = new List<Vector2>(260);
            var col = new List<Color>(260);
            var tri = new List<int>(520);

            // YZ düzleminde dönen dövme-bronz bıçkı diski (X ekseni etrafında dönüş)
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(-0.045f, 0f, 0f), Vector3.right,
                0.09f, 0.72f, 0.72f, teeth, FwwShouSugiBanMeshForge.ForgedBronze, FwwShouSugiBanMeshForge.ForgedBronze);

            for (int t = 0; t < teeth; t++)
            {
                float a = (t / (float)teeth) * Mathf.PI * 2f;
                Vector3 radial = new Vector3(0f, Mathf.Cos(a), Mathf.Sin(a));
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, radial * 0.68f, radial,
                    0.18f, 0.055f, 0.008f, 4, FwwShouSugiBanMeshForge.ForgedBronze, FwwShouSugiBanMeshForge.CoronaWhiteGold);
            }
            return FwwShouSugiBanMeshForge.FinalizeMesh("FWW_Sawmill_ToothedBronzeWheel", v, uv, col, tri);
        }

        private static Mesh BuildWhiteGoldSteamTorusMesh()
        {
            var v = new List<Vector3>(140);
            var uv = new List<Vector2>(140);
            var col = new List<Color>(140);
            var tri = new List<int>(260);

            FwwShouSugiBanMeshForge.AddFlatAnnulus(v, uv, col, tri, 0f, 0.24f, 0.46f, 24,
                FwwShouSugiBanMeshForge.CoronaWhiteGold, FwwShouSugiBanMeshForge.SilverAshGrain);
            FwwShouSugiBanMeshForge.AddFlatAnnulus(v, uv, col, tri, 0.06f, 0.28f, 0.42f, 24,
                FwwShouSugiBanMeshForge.CoronaWhiteGold, FwwShouSugiBanMeshForge.KintsugiGoldSap);
            return FwwShouSugiBanMeshForge.FinalizeMesh("FWW_Sawmill_WhiteGoldSteamRing", v, uv, col, tri);
        }

        private static Mesh BuildTierFrameMesh(bool tier3Canopy)
        {
            var v = new List<Vector3>(140);
            var uv = new List<Vector2>(140);
            var col = new List<Color>(140);
            var tri = new List<int>(280);

            if (!tier3Canopy)
            {
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(-1.35f, 0f, 0.15f), Vector3.up,
                    2.15f, 0.16f, 0.13f, 6, FwwShouSugiBanMeshForge.CharredCedarDark, FwwShouSugiBanMeshForge.CharredOakWarm);
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0.55f, 0f, 0.15f), Vector3.up,
                    2.15f, 0.16f, 0.13f, 6, FwwShouSugiBanMeshForge.CharredCedarDark, FwwShouSugiBanMeshForge.CharredOakWarm);
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(-1.45f, 2.05f, 0.15f), Vector3.right,
                    2.10f, 0.14f, 0.14f, 6, FwwShouSugiBanMeshForge.CharredOakWarm, FwwShouSugiBanMeshForge.ForgedBronze);
            }
            else
            {
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(-0.40f, 2.18f, 0.15f), Vector3.up,
                    0.72f, 1.55f, 0.25f, 6, FwwShouSugiBanMeshForge.CharredCedarDark, FwwShouSugiBanMeshForge.KintsugiGoldSap);
            }
            return FwwShouSugiBanMeshForge.FinalizeMesh(tier3Canopy ? "FWW_Sawmill_Tier3Canopy" : "FWW_Sawmill_Tier2Frame", v, uv, col, tri);
        }
    }
}
