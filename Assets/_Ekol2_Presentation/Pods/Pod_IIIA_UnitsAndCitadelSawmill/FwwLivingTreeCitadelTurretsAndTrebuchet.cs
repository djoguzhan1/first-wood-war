// KOLTUK 31–33 — Yaşayan Ağaç Kale (7 Payanda Kökü, 0 Taş Sur), 4 Kule Dalı, TurretGate ve Sabit Tekerleksiz -X Trebuchet
// OBB Ground Truth: Tower Branch 0..3 (20 düğüm: 0-0..3-4) + Branch 4 (4-0: 15000 HP) + FRZ-04 (-X Trebuchet)
using System;
using System.Collections.Generic;
using FirstWoodWar.Ekol2.Contracts;
using UnityEngine;

namespace FirstWoodWar.Ekol2.Pods.UnitsAndStructures
{
    public sealed class FwwCitadelGateTrebuchetTracker : MonoBehaviour
    {
        public BuildingMain Citadel;
        public TurretGate Gate;
        public MeshRenderer PrimaryShellRenderer;
        private int _lastOwner = -999;
        private float _lastHpRatio = -1f;
        private TurretGateState _lastGateState = (TurretGateState)(-1);

        private void LateUpdate()
        {
            if (Citadel != null && PrimaryShellRenderer != null)
            {
                float hp = Citadel.lifesMax > 0.01f ? Mathf.Clamp01(Citadel.lifes / Citadel.lifesMax) : 1f;
                if (Citadel.playerId != _lastOwner || Mathf.Abs(hp - _lastHpRatio) > 0.02f)
                {
                    _lastOwner = Citadel.playerId; _lastHpRatio = hp;
                    Color mineral = FwwShouSugiBanMeshForge.ResolveTeamMineral(Citadel.playerId);
                    float sap = Mathf.Lerp(FwwShouSugiBanMeshForge.MaxKintsugiSapRatio, 0.025f, hp);
                    PrimaryShellRenderer.sharedMaterial = FwwShouSugiBanMeshForge.CreateEkol2Material(
                        "FWW_Citadel_LiveState_P" + Citadel.playerId,
                        FwwShouSugiBanMeshForge.CharredCedarDark, mineral,
                        FwwShouSugiBanMeshForge.MineralInsigniaRatio, sap, hp);
                }
            }

            if (Gate != null && PrimaryShellRenderer != null && Gate.state != _lastGateState)
            {
                _lastGateState = Gate.state;
                int owner = Gate.buildingMain != null ? Gate.buildingMain.playerId : 0;
                Color mineral = FwwShouSugiBanMeshForge.ResolveTeamMineral(owner);
                float gateSap = (_lastGateState == TurretGateState.Closed) ? 0.075f : 0.025f;
                PrimaryShellRenderer.sharedMaterial = FwwShouSugiBanMeshForge.CreateEkol2Material(
                    "FWW_TurretGate_State_" + _lastGateState,
                    FwwShouSugiBanMeshForge.CharredOakWarm, mineral,
                    FwwShouSugiBanMeshForge.MineralInsigniaRatio, gateSap);
            }
        }
    }

    [FirstWoodWar.Ekol2.Contracts.Ekol2Module("Pod_IIIA", 31, 42)]
    public sealed class FwwLivingTreeCitadelTurretsAndTrebuchet : IEkol2PresentationModule
    {
        public const int ButtressRootCount = 7;
        private const string CitadelShellTag = "FWW_LivingTreeCitadel_7Roots_NoPhysics";
        private const string TurretShellTag = "FWW_TurretBranchShell_NoPhysics";
        private const string GateShellTag = "FWW_CharredOakBronzeGate_NoPhysics";
        private const string GateLeafShellTag = "FWW_GateBronzeLeaf_NoPhysics";
        private const string TrebuchetShellTag = "FWW_WheellessNegXAstrolabeTrebuchet_NoPhysics";

        private static bool _initialized;
        private static Mesh _citadelMesh, _gateArchMesh, _gateLeafMesh, _trebuchetAstrolabeMesh;
        private static readonly Dictionary<int, Mesh> _turretMeshCache = new Dictionary<int, Mesh>();

        public string ModuleName => "Pod_IIIA_CitadelTurretsGateAndNegXTrebuchet";

        public void InitializeReadOnly()
        {
            if (_initialized) return;
            _initialized = true;
            GlobalEventsExt.OnLateLoad += SweepStructuresAndSiege;
            GlobalEventsExt.OnUnitBuild += OnUnitOrTowerBuilt;
            SweepStructuresAndSiege();
        }

        private static void OnUnitOrTowerBuilt(int playerId, Component unitCommon)
        {
            if (unitCommon == null) return;
            var bm = unitCommon as BuildingMain ?? (unitCommon.GetComponent(typeof(BuildingMain)) as BuildingMain);
            if (bm != null) DressBuildingMain(bm);
            var tb = unitCommon.GetComponent(typeof(TurretBuilding)) as TurretBuilding;
            if (tb != null) DressTurretBuilding(tb);
        }

        public static void SweepStructuresAndSiege()
        {
            UnityEngine.Object[] buildings = UnityEngine.Object.FindObjectsOfType(typeof(BuildingMain));
            for (int i = 0; i < buildings.Length; i++) if (buildings[i] is BuildingMain bm) DressBuildingMain(bm);

            UnityEngine.Object[] turrets = UnityEngine.Object.FindObjectsOfType(typeof(TurretBuilding));
            for (int i = 0; i < turrets.Length; i++) if (turrets[i] is TurretBuilding tb) DressTurretBuilding(tb);

            UnityEngine.Object[] gates = UnityEngine.Object.FindObjectsOfType(typeof(TurretGate));
            for (int i = 0; i < gates.Length; i++) if (gates[i] is TurretGate gate) DressTurretGate(gate);

            UnityEngine.Object[] trebuchets = UnityEngine.Object.FindObjectsOfType(typeof(Trebuchet));
            for (int i = 0; i < trebuchets.Length; i++) if (trebuchets[i] is Trebuchet treb) DressWheellessNegXTrebuchet(treb);
        }

        public static void DressBuildingMain(BuildingMain bm)
        {
            if (bm == null || bm.buildingType != BuildingType.Castle) return;
            FwwShouSugiBanMeshForge.PurgeFakeSelectionRingsAndNeon(bm.transform);

            Color mineral = FwwShouSugiBanMeshForge.ResolveTeamMineral(bm.playerId);
            Material barkMat = FwwShouSugiBanMeshForge.CreateEkol2Material(
                "FWW_LivingCitadel_CedarBark", FwwShouSugiBanMeshForge.CharredCedarDark, mineral,
                FwwShouSugiBanMeshForge.MineralInsigniaRatio, 0.06f);

            // Sıfır taş sur: eski taş kale yüzeylerini yaşayan yanık sedir kabuğuna dönüştür
            Component[] rends = bm.GetComponentsInChildren(typeof(Renderer), true);
            for (int i = 0; i < rends.Length; i++)
            {
                var r = rends[i] as Renderer;
                if (r == null || r.gameObject.name.StartsWith("FWW_", StringComparison.Ordinal)) continue;
                string n = r.gameObject.name;
                if (n.IndexOf("stone", StringComparison.OrdinalIgnoreCase) >= 0 ||
                    n.IndexOf("wall", StringComparison.OrdinalIgnoreCase) >= 0 ||
                    n.IndexOf("castle", StringComparison.OrdinalIgnoreCase) >= 0)
                {
                    r.sharedMaterial = barkMat;
                }
            }

            if (bm.transform.Find(CitadelShellTag) == null)
            {
                if (_citadelMesh == null) _citadelMesh = BuildLivingCitadelWith7ButtressRootsMesh();
                GameObject shell = FwwShouSugiBanMeshForge.CreateVisualShellNode(bm.transform, CitadelShellTag, _citadelMesh, barkMat);
                var tracker = shell.AddComponent<FwwCitadelGateTrebuchetTracker>();
                tracker.Citadel = bm;
                tracker.PrimaryShellRenderer = shell.GetComponent(typeof(MeshRenderer)) as MeshRenderer;
            }
            if (bm.trebuchet != null) DressWheellessNegXTrebuchet(bm.trebuchet);
        }

        public static void DressTurretBuilding(TurretBuilding tb)
        {
            if (tb == null) return;
            int branch = tb.turretInfo != null ? Mathf.Clamp(tb.turretInfo.branch, 0, 4) : 0;
            int level = tb.turretInfo != null ? Mathf.Clamp(tb.turretInfo.level, 0, 4) : 0;
            int owner = tb.turretInfo != null ? tb.turretInfo.playerId : 0;

            Color mineral = FwwShouSugiBanMeshForge.ResolveTeamMineral(owner);
            Material mat = FwwShouSugiBanMeshForge.CreateEkol2Material(
                "FWW_Turret_B" + branch + "_L" + level, FwwShouSugiBanMeshForge.CharredOakWarm, mineral,
                FwwShouSugiBanMeshForge.MineralInsigniaRatio, 0.07f);

            Transform existing = tb.transform.Find(TurretShellTag);
            if (existing != null)
            {
                if (existing.GetComponent(typeof(MeshRenderer)) is MeshRenderer mr) mr.sharedMaterial = mat;
                FwwShouSugiBanMeshForge.AssertZeroCollidersOnShell(existing.gameObject);
                return;
            }
            FwwShouSugiBanMeshForge.CreateVisualShellNode(tb.transform, TurretShellTag, GetOrBuildTurretBranchMesh(branch, level), mat);
        }

        public static void DressTurretGate(TurretGate gate)
        {
            if (gate == null) return;
            int owner = gate.buildingMain != null ? gate.buildingMain.playerId : 0;
            Color mineral = FwwShouSugiBanMeshForge.ResolveTeamMineral(owner);
            Material gateMat = FwwShouSugiBanMeshForge.CreateEkol2Material(
                "FWW_TurretGate_OakBronze", FwwShouSugiBanMeshForge.CharredOakWarm, mineral,
                FwwShouSugiBanMeshForge.MineralInsigniaRatio, 0.07f);

            if (gate.transform.Find(GateShellTag) == null)
            {
                if (_gateArchMesh == null) _gateArchMesh = BuildGateOakBronzeArchMesh();
                GameObject arch = FwwShouSugiBanMeshForge.CreateVisualShellNode(gate.transform, GateShellTag, _gateArchMesh, gateMat);
                var tracker = arch.AddComponent<FwwCitadelGateTrebuchetTracker>();
                tracker.Gate = gate;
                tracker.PrimaryShellRenderer = arch.GetComponent(typeof(MeshRenderer)) as MeshRenderer;
            }

            if (gate.objects != null)
            {
                if (_gateLeafMesh == null) _gateLeafMesh = BuildGateBronzeLeafMesh();
                for (int i = 0; i < gate.objects.Length; i++)
                {
                    Transform leaf = gate.objects[i];
                    if (leaf != null && leaf.Find(GateLeafShellTag) == null)
                        FwwShouSugiBanMeshForge.CreateVisualShellNode(leaf, GateLeafShellTag, _gateLeafMesh, gateMat);
                }
            }
        }

        public static void DressWheellessNegXTrebuchet(Trebuchet treb)
        {
            if (treb == null) return;

            // Sabit kaide kuralı: eski modeldeki her türlü tekerlek (wheel) mesh'ini salt-görsel gizle
            Component[] rends = treb.GetComponentsInChildren(typeof(Renderer), true);
            for (int i = 0; i < rends.Length; i++)
            {
                if (rends[i] is Renderer r && r.gameObject.name.IndexOf("wheel", StringComparison.OrdinalIgnoreCase) >= 0)
                    r.enabled = false;
            }

            Color mineral = FwwShouSugiBanMeshForge.ResolveTeamMineral(treb.playerId);
            Material trebMat = FwwShouSugiBanMeshForge.CreateEkol2Material(
                "FWW_Trebuchet_AstrolabeBronze", FwwShouSugiBanMeshForge.ForgedBronze, mineral,
                FwwShouSugiBanMeshForge.MineralInsigniaRatio, 0.06f);

            Transform pivot = treb.objectAnimation != null ? treb.objectAnimation.transform : treb.transform;
            Transform existing = pivot.Find(TrebuchetShellTag);
            if (existing != null)
            {
                if (existing.GetComponent(typeof(MeshRenderer)) is MeshRenderer mr) mr.sharedMaterial = trebMat;
                FwwShouSugiBanMeshForge.AssertZeroCollidersOnShell(existing.gameObject);
                return;
            }

            if (_trebuchetAstrolabeMesh == null) _trebuchetAstrolabeMesh = BuildWheellessNegXAstrolabeTrebuchetMesh();
            FwwShouSugiBanMeshForge.CreateVisualShellNode(pivot, TrebuchetShellTag, _trebuchetAstrolabeMesh, trebMat);
        }

        private static Mesh BuildLivingCitadelWith7ButtressRootsMesh()
        {
            var v = new List<Vector3>(320); var uv = new List<Vector2>(320);
            var col = new List<Color>(320); var tri = new List<int>(680);

            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, Vector3.zero, Vector3.up,
                6.4f, 3.1f, 2.35f, 12, FwwShouSugiBanMeshForge.CharredCedarDark, FwwShouSugiBanMeshForge.CharredOakWarm);
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0f, 6.1f, 0f), Vector3.up,
                1.35f, 2.55f, 3.05f, 12, FwwShouSugiBanMeshForge.CharredOakWarm, FwwShouSugiBanMeshForge.KintsugiGoldSap);

            for (int k = 0; k < ButtressRootCount; k++)
            {
                float ang = (k / (float)ButtressRootCount) * Mathf.PI * 2f;
                Vector3 radial = new Vector3(Mathf.Cos(ang), 0f, Mathf.Sin(ang));
                Vector3 rootStart = radial * 2.15f + new Vector3(0f, 2.85f, 0f);
                Vector3 rootDir = (radial * 2.75f + new Vector3(0f, -2.85f, 0f)).normalized;
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, rootStart, rootDir,
                    4.15f, 0.68f, 0.24f, 6, FwwShouSugiBanMeshForge.CharredCedarDark, FwwShouSugiBanMeshForge.SilverAshGrain);
            }
            return FwwShouSugiBanMeshForge.FinalizeMesh("FWW_LivingTreeCitadel_7Roots", v, uv, col, tri);
        }

        private static Mesh GetOrBuildTurretBranchMesh(int branch, int level)
        {
            int key = branch * 8 + level;
            if (_turretMeshCache.TryGetValue(key, out Mesh cached) && cached != null) return cached;

            float s = 1f + level * 0.08f;
            var v = new List<Vector3>(180); var uv = new List<Vector2>(180);
            var col = new List<Color>(180); var tri = new List<int>(380);

            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, Vector3.zero, Vector3.up,
                2.3f * s, 1.05f, 0.78f * s, 8, FwwShouSugiBanMeshForge.CharredCedarDark, FwwShouSugiBanMeshForge.CharredOakWarm);

            if (branch == 0) // Dal 0: Güneş Prizması (oktahedral altın-kehribar odak)
            {
                float apexY = 2.45f * s;
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0f, apexY, 0f), Vector3.up,
                    0.65f * s, 0.42f * s, 0.02f, 6, FwwShouSugiBanMeshForge.KintsugiGoldSap, FwwShouSugiBanMeshForge.CoronaWhiteGold);
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0f, apexY, 0f), Vector3.down,
                    0.45f * s, 0.42f * s, 0.02f, 6, FwwShouSugiBanMeshForge.ForgedBronze, FwwShouSugiBanMeshForge.KintsugiGoldSap);
            }
            else if (branch == 1) // Dal 1: Kök Kapanı (6 kıvrımlı yanık kök pençesi + bronz kapan çemberi)
            {
                FwwShouSugiBanMeshForge.AddFlatAnnulus(v, uv, col, tri, 0.08f, 1.05f, 1.48f * s, 16,
                    FwwShouSugiBanMeshForge.ForgedBronze, FwwShouSugiBanMeshForge.CharredCedarDark);
                for (int c = 0; c < 6; c++)
                {
                    float a = (c / 6f) * Mathf.PI * 2f;
                    Vector3 p = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, p * 1.25f + Vector3.up * 0.1f,
                        (-p * 0.45f + Vector3.up).normalized, 1.35f * s, 0.18f, 0.02f, 5,
                        FwwShouSugiBanMeshForge.EbonyCarved, FwwShouSugiBanMeshForge.ForgedBronze);
                }
            }
            else if (branch == 2) // Dal 2: Kor Havanı (eğimli dövme bronz havan namlusu + <= %8 kor-kehribar yatak)
            {
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0f, 2.25f * s, -0.15f),
                    new Vector3(0f, 0.82f, 0.57f).normalized, 1.28f * s, 0.46f * s, 0.54f * s, 10,
                    FwwShouSugiBanMeshForge.ForgedBronze, FwwShouSugiBanMeshForge.KintsugiGoldSap);
            }
            else // Dal 3 (ve Dal 4): Balista Çatalı (çift porsukağacı yay kanadı + dövme bronz sürgü rayı)
            {
                float topY = 2.35f * s;
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0f, topY, -0.65f), Vector3.forward,
                    1.55f * s, 0.14f, 0.10f, 6, FwwShouSugiBanMeshForge.ForgedBronze, FwwShouSugiBanMeshForge.CoronaWhiteGold);
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(-0.12f, topY, 0.45f), new Vector3(-0.92f, 0f, -0.38f),
                    1.05f * s, 0.11f, 0.03f, 5, FwwShouSugiBanMeshForge.CharredOakWarm, FwwShouSugiBanMeshForge.ForgedBronze);
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0.12f, topY, 0.45f), new Vector3(0.92f, 0f, -0.38f),
                    1.05f * s, 0.11f, 0.03f, 5, FwwShouSugiBanMeshForge.CharredOakWarm, FwwShouSugiBanMeshForge.ForgedBronze);
            }

            Mesh m = FwwShouSugiBanMeshForge.FinalizeMesh("FWW_Turret_B" + branch + "_L" + level, v, uv, col, tri);
            _turretMeshCache[key] = m;
            return m;
        }

        private static Mesh BuildGateOakBronzeArchMesh()
        {
            var v = new List<Vector3>(120); var uv = new List<Vector2>(120);
            var col = new List<Color>(120); var tri = new List<int>(240);
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(-1.85f, 0f, 0f), Vector3.up, 3.4f, 0.36f, 0.28f, 6, FwwShouSugiBanMeshForge.CharredOakWarm, FwwShouSugiBanMeshForge.ForgedBronze);
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(1.85f, 0f, 0f), Vector3.up, 3.4f, 0.36f, 0.28f, 6, FwwShouSugiBanMeshForge.CharredOakWarm, FwwShouSugiBanMeshForge.ForgedBronze);
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(-2.05f, 3.25f, 0f), Vector3.right, 4.10f, 0.30f, 0.30f, 6, FwwShouSugiBanMeshForge.ForgedBronze, FwwShouSugiBanMeshForge.KintsugiGoldSap);
            return FwwShouSugiBanMeshForge.FinalizeMesh("FWW_TurretGate_OakBronzeArch", v, uv, col, tri);
        }

        private static Mesh BuildGateBronzeLeafMesh()
        {
            var v = new List<Vector3>(64); var uv = new List<Vector2>(64);
            var col = new List<Color>(64); var tri = new List<int>(120);
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, Vector3.zero, Vector3.up, 2.85f, 0.42f, 0.38f, 4, FwwShouSugiBanMeshForge.CharredOakWarm, FwwShouSugiBanMeshForge.ForgedBronze);
            return FwwShouSugiBanMeshForge.FinalizeMesh("FWW_TurretGate_BronzeLeaf", v, uv, col, tri);
        }

        private static Mesh BuildWheellessNegXAstrolabeTrebuchetMesh()
        {
            var v = new List<Vector3>(200); var uv = new List<Vector2>(200);
            var col = new List<Color>(200); var tri = new List<int>(420);

            // Sabit tekerleksiz bronz usturlap azimut halkası (0 tekerlek!) + yerel -X fırlatma kolu (FRZ-04)
            FwwShouSugiBanMeshForge.AddFlatAnnulus(v, uv, col, tri, 0.04f, 0.92f, 1.45f, 24, FwwShouSugiBanMeshForge.ForgedBronze, FwwShouSugiBanMeshForge.CoronaWhiteGold);
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0f, 0.05f, -0.78f), new Vector3(0f, 1f, 0.36f).normalized, 1.95f, 0.16f, 0.11f, 6, FwwShouSugiBanMeshForge.CharredCedarDark, FwwShouSugiBanMeshForge.ForgedBronze);
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0f, 0.05f, 0.78f), new Vector3(0f, 1f, -0.36f).normalized, 1.95f, 0.16f, 0.11f, 6, FwwShouSugiBanMeshForge.CharredCedarDark, FwwShouSugiBanMeshForge.ForgedBronze);
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0.75f, 1.55f, 0f), new Vector3(-1f, 0.28f, 0f).normalized, 2.85f, 0.15f, 0.075f, 6, FwwShouSugiBanMeshForge.CharredOakWarm, FwwShouSugiBanMeshForge.ForgedBronze);
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0.72f, 1.05f, 0f), Vector3.up, 0.56f, 0.32f, 0.26f, 6, FwwShouSugiBanMeshForge.ForgedBronze, FwwShouSugiBanMeshForge.KintsugiGoldSap);
            return FwwShouSugiBanMeshForge.FinalizeMesh("FWW_Trebuchet_WheellessNegXAstrolabe", v, uv, col, tri);
        }
    }
}
