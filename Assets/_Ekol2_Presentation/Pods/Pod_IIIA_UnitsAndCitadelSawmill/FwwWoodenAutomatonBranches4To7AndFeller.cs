// KOLTUK 30 — Ağır/Muhafız Dalları (Branch 4..6) ve Feller Ahşap Orman Otomatonu (Branch 7 / Unit 0)
// OBB Ground Truth: Branch4 Hunters (10 düğüm, 2700 HP), Branch5 Siege (9 düğüm, 700 Dmg),
// Branch6 Mobs (28 düğüm, 60..100000 HP), Branch7 Feller (20-0: 50 HP, 9 Dmg, 5 Rng, 6 Spd)
using System;
using System.Collections.Generic;
using FirstWoodWar.Ekol2.Contracts;
using UnityEngine;

namespace FirstWoodWar.Ekol2.Pods.UnitsAndStructures
{
    public sealed class FwwFellerCradleVisualTracker : MonoBehaviour
    {
        public UnitMain OwnerUnit;
        public Transform CradleNode;
        public MeshRenderer CradleRenderer;
        private Material _cradleMat;
        private float _lastLoadRatio = -1f;

        private void LateUpdate()
        {
            if (OwnerUnit == null || CradleNode == null) return;
            float loadRatio = ComputeLoadRatio(OwnerUnit);
            if (Mathf.Abs(loadRatio - _lastLoadRatio) < 0.015f) return;
            _lastLoadRatio = loadRatio;

            float scaleBoost = Mathf.Lerp(0.84f, 1.18f, loadRatio);
            CradleNode.localScale = new Vector3(scaleBoost, scaleBoost, Mathf.Lerp(0.90f, 1.24f, loadRatio));

            if (CradleRenderer != null)
            {
                if (_cradleMat == null)
                {
                    Color mineral = FwwShouSugiBanMeshForge.ResolveTeamMineral(OwnerUnit.playerId, OwnerUnit.neutral);
                    _cradleMat = FwwShouSugiBanMeshForge.CreateEkol2Material(
                        "FWW_FellerKintsugiCradle_Runtime",
                        FwwShouSugiBanMeshForge.CharredOakWarm,
                        mineral,
                        0.22f,
                        Mathf.Lerp(0.015f, FwwShouSugiBanMeshForge.MaxKintsugiSapRatio, loadRatio));
                    CradleRenderer.sharedMaterial = _cradleMat;
                }
                else if (_cradleMat.HasProperty("_Params"))
                {
                    float sap = Mathf.Lerp(0.015f, FwwShouSugiBanMeshForge.MaxKintsugiSapRatio, loadRatio);
                    _cradleMat.SetVector("_Params", new Vector4(0.22f, sap, 1f, 0.68f));
                }
            }
        }

        private static float ComputeLoadRatio(UnitMain u)
        {
            if (u.workerVillage != null && u.workerVillage.workersMaxWood > 0)
            {
                float currentWood = u.workerVillage.getWorkerCurrentWood(u);
                float r = Mathf.Clamp01(currentWood / u.workerVillage.workersMaxWood);
                if (r > 0.001f) return r;
            }
            return (u.workerLog != null && u.workerLog.gameObject.activeSelf) ? 1f : 0f;
        }
    }

    [FirstWoodWar.Ekol2.Contracts.Ekol2Module("Pod_IIIA", 30, 41)]
    public sealed class FwwWoodenAutomatonBranches4To7AndFeller : IEkol2PresentationModule
    {
        private const string HeavyShellTag = "FWW_AutomatonShell_B46_NoPhysics";
        private const string FellerMaskShellTag = "FWW_FellerOwlMask_NoPhysics";
        private const string FellerAxeShellTag = "FWW_FellerBronzePruningAxe_NoPhysics";
        private const string FellerCradleShellTag = "FWW_FellerKintsugiLogCradle_NoPhysics";

        private static bool _initialized;
        private static readonly Dictionary<int, Mesh> _heavyMeshCache = new Dictionary<int, Mesh>();
        private static Mesh _owlMaskBodyMesh;
        private static Mesh _bronzePruningAxeMesh;
        private static Mesh _kintsugiLogCradleMesh;

        public string ModuleName => "Pod_IIIA_Branches4To7_HeavyAndFellerAutomaton";

        public void InitializeReadOnly()
        {
            if (_initialized) return;
            _initialized = true;
            GlobalEventsExt.OnLateLoad += SweepHeavyAndFellerUnits;
            GlobalEventsExt.OnUnitBuild += OnUnitBuiltHook;
            SweepHeavyAndFellerUnits();
        }

        private static void OnUnitBuiltHook(int playerId, Component unitCommon)
        {
            var um = unitCommon as UnitMain;
            if (um != null) TryDressUnit(um);
        }

        public static void SweepHeavyAndFellerUnits()
        {
            if (UnitsPull.instance != null && UnitsPull.instance.items != null)
            {
                UnitsPull.UnitsPullItem[] items = UnitsPull.instance.items;
                for (int i = 0; i < items.Length; i++)
                {
                    if (items[i] == null || items[i].go == null) continue;
                    var pooled = items[i].go.GetComponent(typeof(UnitMain)) as UnitMain;
                    if (pooled != null) TryDressUnit(pooled);
                }
            }

            UnityEngine.Object[] live = UnityEngine.Object.FindObjectsOfType(typeof(UnitMain));
            for (int i = 0; i < live.Length; i++)
            {
                var um = live[i] as UnitMain;
                if (um != null) TryDressUnit(um);
            }
        }

        public static bool TryDressUnit(UnitMain um)
        {
            if (um == null || um.type != UnitMain.Type.Unit) return false;
            int pbi = um.unit != null ? um.unit.prefabBranchIndex : -1;
            if (um.worker || pbi == 7)
            {
                DressFellerAutomaton(um);
                return true;
            }
            if (pbi >= 4 && pbi <= 6)
            {
                DressHeavyOrMobBranch(um, pbi);
                return true;
            }
            return false;
        }

        private static void DressHeavyOrMobBranch(UnitMain um, int pbi)
        {
            FwwShouSugiBanMeshForge.PurgeFakeSelectionRingsAndNeon(um.transform);
            bool isNeutral = um.neutral || pbi == 6 || (um.unit != null && um.unit.envNeutral);
            Color mineral = FwwShouSugiBanMeshForge.ResolveTeamMineral(um.playerId, isNeutral);
            int subIdx = um.unit != null ? Mathf.Clamp(um.unit.prefabUnitIndex, 0, 31) : 0;
            float bossFactor = (pbi == 6 && um.lifesMax >= 5000f) ? 1.45f : 1.0f;

            Material mat = FwwShouSugiBanMeshForge.CreateEkol2Material(
                "FWW_HeavyB" + pbi + "_U" + subIdx,
                pbi == 6 ? FwwShouSugiBanMeshForge.EbonyCarved : FwwShouSugiBanMeshForge.CharredCedarDark,
                mineral,
                FwwShouSugiBanMeshForge.MineralInsigniaRatio,
                0.075f);

            Transform existing = um.transform.Find(HeavyShellTag);
            if (existing != null)
            {
                var mr = existing.GetComponent(typeof(MeshRenderer)) as MeshRenderer;
                if (mr != null) mr.sharedMaterial = mat;
                existing.localScale = Vector3.one * bossFactor;
                FwwShouSugiBanMeshForge.AssertZeroCollidersOnShell(existing.gameObject);
                return;
            }

            Mesh mesh = GetOrBuildHeavyBranchMesh(pbi, subIdx % 6);
            GameObject shell = FwwShouSugiBanMeshForge.CreateVisualShellNode(um.transform, HeavyShellTag, mesh, mat);
            shell.transform.localScale = Vector3.one * bossFactor;
        }

        private static void DressFellerAutomaton(UnitMain um)
        {
            FwwShouSugiBanMeshForge.PurgeFakeSelectionRingsAndNeon(um.transform);
            Color mineral = FwwShouSugiBanMeshForge.ResolveTeamMineral(um.playerId, um.neutral);

            // Sıfır insan eti: eski tüm ten/kumaş materyallerini yanık sedir-abanoz kabuğa çevir
            Material ebonyMaskMat = FwwShouSugiBanMeshForge.CreateEkol2Material(
                "FWW_Feller_EbonyOwlCedar", FwwShouSugiBanMeshForge.EbonyCarved, mineral,
                FwwShouSugiBanMeshForge.MineralInsigniaRatio, 0.06f);
            ReplaceLegacyFleshMaterials(um.transform, ebonyMaskMat);

            if (um.transform.Find(FellerMaskShellTag) == null)
            {
                if (_owlMaskBodyMesh == null) _owlMaskBodyMesh = BuildFellerOwlMaskAndTorsoMesh();
                FwwShouSugiBanMeshForge.CreateVisualShellNode(um.transform, FellerMaskShellTag, _owlMaskBodyMesh, ebonyMaskMat);
            }

            // Dövme bronz budama baltası kakması (workerWeapon üzerinde)
            Transform axeAnchor = um.workerWeapon != null ? um.workerWeapon : um.transform;
            if (axeAnchor.Find(FellerAxeShellTag) == null)
            {
                if (_bronzePruningAxeMesh == null) _bronzePruningAxeMesh = BuildBronzePruningAxeMesh();
                Material bronzeMat = FwwShouSugiBanMeshForge.CreateEkol2Material(
                    "FWW_Feller_ForgedBronzeAxe", FwwShouSugiBanMeshForge.ForgedBronze, mineral, 0.18f, 0.04f);
                FwwShouSugiBanMeshForge.CreateVisualShellNode(axeAnchor, FellerAxeShellTag, _bronzePruningAxeMesh, bronzeMat);
            }

            // workerLog üstünde yük oranına duyarlı Kintsugi kütük beşiği
            if (um.workerLog != null && um.workerLog.Find(FellerCradleShellTag) == null)
            {
                if (_kintsugiLogCradleMesh == null) _kintsugiLogCradleMesh = BuildKintsugiLogCradleMesh();
                Material cradleMat = FwwShouSugiBanMeshForge.CreateEkol2Material(
                    "FWW_Feller_KintsugiCradle", FwwShouSugiBanMeshForge.CharredOakWarm, mineral, 0.22f, 0.08f);
                GameObject cradleGo = FwwShouSugiBanMeshForge.CreateVisualShellNode(
                    um.workerLog, FellerCradleShellTag, _kintsugiLogCradleMesh, cradleMat);

                var tracker = cradleGo.AddComponent<FwwFellerCradleVisualTracker>();
                tracker.OwnerUnit = um;
                tracker.CradleNode = cradleGo.transform;
                tracker.CradleRenderer = cradleGo.GetComponent(typeof(MeshRenderer)) as MeshRenderer;
            }
        }

        private static void ReplaceLegacyFleshMaterials(Transform root, Material woodAutomatonMat)
        {
            Component[] rends = root.GetComponentsInChildren(typeof(Renderer), true);
            for (int i = 0; i < rends.Length; i++)
            {
                var r = rends[i] as Renderer;
                if (r == null || r.gameObject.name.StartsWith("FWW_", StringComparison.Ordinal)) continue;
                r.sharedMaterial = woodAutomatonMat;
            }
        }

        private static Mesh GetOrBuildHeavyBranchMesh(int pbi, int tier)
        {
            int key = pbi * 16 + tier;
            if (_heavyMeshCache.TryGetValue(key, out Mesh cached) && cached != null) return cached;

            float s = 1f + tier * 0.06f;
            var v = new List<Vector3>(180);
            var uv = new List<Vector2>(180);
            var col = new List<Color>(180);
            var tri = new List<int>(400);

            if (pbi == 4) // Branch4 Hunters (12-0..13-5): Dört ayaklı geyik-kurt süvari şasisi + bronz boynuz mızrak
            {
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0f, 0.72f, -0.45f), Vector3.forward,
                    1.15f * s, 0.34f * s, 0.28f * s, 7, FwwShouSugiBanMeshForge.CharredCedarDark, FwwShouSugiBanMeshForge.CharredOakWarm);
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0f, 0.95f, 0.35f), Vector3.up,
                    0.85f * s, 0.24f * s, 0.16f * s, 6, FwwShouSugiBanMeshForge.SapphirePlayer, FwwShouSugiBanMeshForge.KintsugiGoldSap);
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(-0.22f, 1.65f, 0.42f), new Vector3(-0.3f, 0.8f, 0.5f),
                    0.62f * s, 0.06f, 0.012f, 5, FwwShouSugiBanMeshForge.ForgedBronze, FwwShouSugiBanMeshForge.CoronaWhiteGold);
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0.22f, 1.65f, 0.42f), new Vector3(0.3f, 0.8f, 0.5f),
                    0.62f * s, 0.06f, 0.012f, 5, FwwShouSugiBanMeshForge.ForgedBronze, FwwShouSugiBanMeshForge.CoronaWhiteGold);
            }
            else if (pbi == 5) // Branch5 Siege (15-0..16-5): Yürüyen yanık meşe kuşatma koçbaşı/balista şasisi
            {
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0f, 0.35f, -0.85f), Vector3.forward,
                    1.75f * s, 0.52f * s, 0.44f * s, 8, FwwShouSugiBanMeshForge.CharredOakWarm, FwwShouSugiBanMeshForge.CharredCedarDark);
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0f, 0.92f, -0.55f), new Vector3(0f, 0.32f, 0.95f),
                    1.60f * s, 0.14f * s, 0.09f * s, 6, FwwShouSugiBanMeshForge.ForgedBronze, FwwShouSugiBanMeshForge.KintsugiGoldSap);
            }
            else // Branch6 Mobs (19-0..19-27): Kadim kök-gövdeli orman muhafızı totemi
            {
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, Vector3.zero, Vector3.up,
                    2.05f * s, 0.58f * s, 0.36f * s, 8, FwwShouSugiBanMeshForge.EbonyCarved, FwwShouSugiBanMeshForge.MossyAshNeutral);
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0f, 1.85f * s, 0f), Vector3.up,
                    0.55f * s, 0.42f * s, 0.18f * s, 6, FwwShouSugiBanMeshForge.CharredCedarDark, FwwShouSugiBanMeshForge.KintsugiGoldSap);
            }

            Mesh m = FwwShouSugiBanMeshForge.FinalizeMesh("FWW_HeavyAutomaton_B" + pbi + "_T" + tier, v, uv, col, tri);
            _heavyMeshCache[key] = m;
            return m;
        }

        private static Mesh BuildFellerOwlMaskAndTorsoMesh()
        {
            var v = new List<Vector3>(140);
            var uv = new List<Vector2>(140);
            var col = new List<Color>(140);
            var tri = new List<int>(300);

            // Ahşap otomaton gövdesi (sıfır insan eti, boğumlu yanık sedir göğüs kafesi)
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0f, 0.16f, 0f), Vector3.up,
                0.96f, 0.21f, 0.26f, 7, FwwShouSugiBanMeshForge.CharredCedarDark, FwwShouSugiBanMeshForge.CharredOakWarm);

            // Oyma abanoz baykuş-yaprak maskesi + simetrik yaprak kaş kanatları + gaga sırtı
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0f, 1.12f, 0.04f), Vector3.up,
                0.38f, 0.20f, 0.23f, 6, FwwShouSugiBanMeshForge.EbonyCarved, FwwShouSugiBanMeshForge.SilverAshGrain);
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(-0.09f, 1.32f, 0.21f), new Vector3(-0.55f, 0.45f, 0.25f),
                0.26f, 0.07f, 0.012f, 4, FwwShouSugiBanMeshForge.SilverAshGrain, FwwShouSugiBanMeshForge.KintsugiGoldSap);
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0.09f, 1.32f, 0.21f), new Vector3(0.55f, 0.45f, 0.25f),
                0.26f, 0.07f, 0.012f, 4, FwwShouSugiBanMeshForge.SilverAshGrain, FwwShouSugiBanMeshForge.KintsugiGoldSap);
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0f, 1.25f, 0.22f), Vector3.forward,
                0.13f, 0.048f, 0.008f, 4, FwwShouSugiBanMeshForge.ForgedBronze, FwwShouSugiBanMeshForge.EbonyCarved);

            return FwwShouSugiBanMeshForge.FinalizeMesh("FWW_Feller_EbonyOwlLeafMask", v, uv, col, tri);
        }

        private static Mesh BuildBronzePruningAxeMesh()
        {
            var v = new List<Vector3>(96);
            var uv = new List<Vector2>(96);
            var col = new List<Color>(96);
            var tri = new List<int>(192);

            // Yanık dişbudak sap + hilal ağızlı dövme bronz budama baltası kakması
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, Vector3.zero, Vector3.up,
                0.68f, 0.028f, 0.024f, 6, FwwShouSugiBanMeshForge.CharredOakWarm, FwwShouSugiBanMeshForge.EbonyCarved);
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0f, 0.54f, 0f), new Vector3(0f, 0.25f, 0.97f),
                0.28f, 0.095f, 0.014f, 4, FwwShouSugiBanMeshForge.ForgedBronze, FwwShouSugiBanMeshForge.CoronaWhiteGold);
            return FwwShouSugiBanMeshForge.FinalizeMesh("FWW_Feller_BronzePruningAxe", v, uv, col, tri);
        }

        private static Mesh BuildKintsugiLogCradleMesh()
        {
            var v = new List<Vector3>(120);
            var uv = new List<Vector2>(120);
            var col = new List<Color>(120);
            var tri = new List<int>(240);

            // Kintsugi özsu damarlı yanık sedir kütük ve çift bronz beşik çatalı
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(-0.38f, 0.06f, 0f), Vector3.right,
                0.76f, 0.14f, 0.13f, 8, FwwShouSugiBanMeshForge.CharredOakWarm, FwwShouSugiBanMeshForge.KintsugiGoldSap);
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(-0.22f, -0.04f, -0.16f), Vector3.forward,
                0.32f, 0.035f, 0.035f, 5, FwwShouSugiBanMeshForge.ForgedBronze, FwwShouSugiBanMeshForge.ForgedBronze);
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0.22f, -0.04f, -0.16f), Vector3.forward,
                0.32f, 0.035f, 0.035f, 5, FwwShouSugiBanMeshForge.ForgedBronze, FwwShouSugiBanMeshForge.ForgedBronze);
            return FwwShouSugiBanMeshForge.FinalizeMesh("FWW_Feller_KintsugiLogCradle", v, uv, col, tri);
        }
    }
}
