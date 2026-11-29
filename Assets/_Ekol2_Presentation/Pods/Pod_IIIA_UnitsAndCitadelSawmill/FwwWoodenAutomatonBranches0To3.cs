// KOLTUK 29 — Muharip Ahşap Otomaton Dalları (Branch 0..3: Melee, Archers, Special, Magician/Cast)
// OBB Ground Truth: prefabBranchIndex 0 (9 düğüm), 1 (9 düğüm), 2 (9 düğüm), 3 (12 düğüm) — 121 Otomaton Havuzu
using System;
using System.Collections.Generic;
using FirstWoodWar.Ekol2.Contracts;
using UnityEngine;

namespace FirstWoodWar.Ekol2.Pods.UnitsAndStructures
{
    internal readonly struct FwwBranchGroundTruthSpec
    {
        public readonly int PrefabBranch, MaxLifes, MaxDamage, MaxRange;
        public readonly string ArchetypeKey;
        public readonly float TorsoHeight, ShoulderSpan;

        public FwwBranchGroundTruthSpec(int pb, string key, int lifes, int dmg, int rng, float h, float span)
        {
            PrefabBranch = pb; ArchetypeKey = key; MaxLifes = lifes;
            MaxDamage = dmg; MaxRange = rng; TorsoHeight = h; ShoulderSpan = span;
        }
    }

    internal static class FwwShouSugiBanMeshForge
    {
        public const int IgnoreRaycastLayer = 2;
        public const float MineralInsigniaRatio = 0.30f;
        public const float MaxKintsugiSapRatio = 0.08f;

        public static readonly Color CharredCedarDark = new Color(0.086f, 0.078f, 0.094f, 1f);   // #161418
        public static readonly Color CharredOakWarm = new Color(0.141f, 0.118f, 0.133f, 1f);     // #241E22
        public static readonly Color EbonyCarved = new Color(0.055f, 0.051f, 0.063f, 1f);        // #0E0D10
        public static readonly Color SilverAshGrain = new Color(0.557f, 0.592f, 0.643f, 1f);     // #8E97A4
        public static readonly Color SapphirePlayer = new Color(0.122f, 0.373f, 0.659f, 1f);     // %30 Oyuncu Safir
        public static readonly Color RubyEnemy = new Color(0.620f, 0.141f, 0.169f, 1f);          // %30 Düşman Yakut
        public static readonly Color MossyAshNeutral = new Color(0.416f, 0.463f, 0.408f, 1f);    // %30 Tarafsız Yosunlu-Kül
        public static readonly Color KintsugiGoldSap = new Color(0.851f, 0.643f, 0.255f, 1f);    // <= %8 Altın Özsu
        public static readonly Color ForgedBronze = new Color(0.545f, 0.392f, 0.224f, 1f);       // Dövme Bronz
        public static readonly Color BasaltStone = new Color(0.118f, 0.125f, 0.141f, 1f);        // Bazalt Halka
        public static readonly Color CoronaWhiteGold = new Color(0.965f, 0.906f, 0.745f, 1f);    // Beyaz-Altın Korona/Buhar

        private static Shader _cachedShader;

        public static Color ResolveTeamMineral(int playerId, bool forceNeutral = false)
        {
            if (forceNeutral || playerId <= 0) return MossyAshNeutral;
            bool isLocal = Application.isPlaying ? App.isMe(playerId) : (playerId == 1);
            return isLocal ? SapphirePlayer : RubyEnemy;
        }

        public static Color ClampNoMagenta(Color c)
        {
            float maxWarm = Mathf.Max(c.r, c.g);
            if (c.b > maxWarm * 0.85f) c.b = maxWarm * 0.85f;
            return c;
        }

        public static Material CreateEkol2Material(string matName, Color baseTint, Color teamMineral, float mineralRatio, float sapRatio, float healthRatio = 1f)
        {
            if (_cachedShader == null)
            {
                _cachedShader = Shader.Find("FirstWoodWar/Ekol2/EclipseCharredWood")
                    ?? Shader.Find("Mobile/VertexLit") ?? Shader.Find("Diffuse");
            }

            float clampedMineral = Mathf.Clamp(mineralRatio, 0f, MineralInsigniaRatio);
            float clampedSap = Mathf.Clamp(sapRatio, 0f, MaxKintsugiSapRatio);
            Color safeSap = ClampNoMagenta(KintsugiGoldSap);

            var mat = new Material(_cachedShader != null ? _cachedShader : Shader.Find("VertexLit")) { name = matName };
            mat.color = Color.Lerp(baseTint, teamMineral, clampedMineral * 0.55f);

            if (mat.HasProperty("_CharredWoodColor")) mat.SetColor("_CharredWoodColor", baseTint);
            if (mat.HasProperty("_SilverAshColor")) mat.SetColor("_SilverAshColor", SilverAshGrain);
            if (mat.HasProperty("_TeamMineralColor")) mat.SetColor("_TeamMineralColor", teamMineral);
            if (mat.HasProperty("_CoronaRimColor")) mat.SetColor("_CoronaRimColor", CoronaWhiteGold);
            if (mat.HasProperty("_KintsugiSapEmission")) mat.SetColor("_KintsugiSapEmission", safeSap);
            if (mat.HasProperty("_Params")) mat.SetVector("_Params", new Vector4(clampedMineral, clampedSap, Mathf.Clamp01(healthRatio), 0.72f));
            return mat;
        }

        public static GameObject CreateVisualShellNode(Transform parent, string shellName, Mesh mesh, Material material)
        {
            var go = new GameObject(shellName) { layer = IgnoreRaycastLayer };
            go.transform.parent = parent;
            go.transform.localPosition = Vector3.zero;
            go.transform.localRotation = Quaternion.identity;
            go.transform.localScale = Vector3.one;

            if (mesh != null)
            {
                go.AddComponent<MeshFilter>().sharedMesh = mesh;
                var mr = go.AddComponent<MeshRenderer>();
                mr.sharedMaterial = material;
                mr.castShadows = true;
                mr.receiveShadows = true;
            }
            AssertZeroCollidersOnShell(go);
            return go;
        }

        public static void AssertZeroCollidersOnShell(GameObject shellRoot)
        {
            if (shellRoot == null) return;
            shellRoot.layer = IgnoreRaycastLayer;
            Component[] cols = shellRoot.GetComponentsInChildren(typeof(Collider), true);
            for (int i = 0; i < cols.Length; i++)
            {
                if (cols[i] != null) UnityEngine.Object.DestroyImmediate(cols[i]);
            }
        }

        public static int PurgeFakeSelectionRingsAndNeon(Transform root)
        {
            if (root == null) return 0;
            int purged = 0;
            Component[] renderers = root.GetComponentsInChildren(typeof(Renderer), true);
            for (int i = 0; i < renderers.Length; i++)
            {
                var r = renderers[i] as Renderer;
                if (r == null) continue;
                string n = r.gameObject.name;
                if (n.IndexOf("selection_ring", StringComparison.OrdinalIgnoreCase) >= 0 ||
                    n.IndexOf("selectionring", StringComparison.OrdinalIgnoreCase) >= 0 ||
                    n.IndexOf("select_ring", StringComparison.OrdinalIgnoreCase) >= 0)
                {
                    r.enabled = false;
                    purged++;
                    continue;
                }
                Material sm = r.sharedMaterial;
                if (sm != null && sm.HasProperty("_Color"))
                {
                    Color c = sm.color;
                    if (c.r > 0.45f && c.b > 0.45f && c.g < 0.25f)
                    {
                        r.sharedMaterial = CreateEkol2Material("FWW_PurgedNeon_Mat", CharredCedarDark, MossyAshNeutral, 0.15f, 0.04f);
                        purged++;
                    }
                }
            }
            return purged;
        }

        public static void AddFrustum(
            List<Vector3> v, List<Vector2> uv, List<Color> col, List<int> tri,
            Vector3 baseCenter, Vector3 axisUp, float height, float rBottom, float rTop, int sides, Color cBottom, Color cTop)
        {
            if (sides < 3) sides = 3;
            Vector3 up = axisUp.normalized;
            Vector3 refAxis = Mathf.Abs(up.y) < 0.9f ? Vector3.up : Vector3.right;
            Vector3 right = Vector3.Cross(refAxis, up).normalized;
            Vector3 fwd = Vector3.Cross(up, right).normalized;

            int start = v.Count;
            for (int ring = 0; ring <= 1; ring++)
            {
                float t = ring;
                float r = Mathf.Lerp(rBottom, rTop, t);
                Vector3 center = baseCenter + up * (height * t);
                Color rc = Color.Lerp(cBottom, cTop, t);
                for (int s = 0; s <= sides; s++)
                {
                    float ang = (s / (float)sides) * Mathf.PI * 2f;
                    v.Add(center + (right * Mathf.Cos(ang) + fwd * Mathf.Sin(ang)) * r);
                    uv.Add(new Vector2(s / (float)sides, t));
                    col.Add(rc);
                }
            }

            int stride = sides + 1;
            for (int s = 0; s < sides; s++)
            {
                int i0 = start + s, i1 = i0 + 1, i2 = i0 + stride, i3 = i2 + 1;
                tri.Add(i0); tri.Add(i2); tri.Add(i1);
                tri.Add(i1); tri.Add(i2); tri.Add(i3);
            }

            int capBot = v.Count; v.Add(baseCenter); uv.Add(new Vector2(0.5f, 0.5f)); col.Add(cBottom);
            int capTop = v.Count; v.Add(baseCenter + up * height); uv.Add(new Vector2(0.5f, 0.5f)); col.Add(cTop);
            for (int s = 0; s < sides; s++)
            {
                tri.Add(capBot); tri.Add(start + s); tri.Add(start + s + 1);
                int t0 = start + stride + s;
                tri.Add(capTop); tri.Add(t0 + 1); tri.Add(t0);
            }
        }

        public static void AddFlatAnnulus(
            List<Vector3> v, List<Vector2> uv, List<Color> col, List<int> tri,
            float yOffset, float innerRadius, float outerRadius, int segments, Color innerCol, Color outerCol)
        {
            int start = v.Count;
            for (int s = 0; s <= segments; s++)
            {
                float u = s / (float)segments;
                float cs = Mathf.Cos(u * Mathf.PI * 2f), sn = Mathf.Sin(u * Mathf.PI * 2f);
                v.Add(new Vector3(cs * innerRadius, yOffset, sn * innerRadius)); uv.Add(new Vector2(u, 0f)); col.Add(innerCol);
                v.Add(new Vector3(cs * outerRadius, yOffset, sn * outerRadius)); uv.Add(new Vector2(u, 1f)); col.Add(outerCol);
            }
            for (int s = 0; s < segments; s++)
            {
                int b = start + s * 2;
                tri.Add(b); tri.Add(b + 1); tri.Add(b + 2);
                tri.Add(b + 2); tri.Add(b + 1); tri.Add(b + 3);
            }
        }

        public static Mesh FinalizeMesh(string meshName, List<Vector3> v, List<Vector2> uv, List<Color> col, List<int> tri)
        {
            var mesh = new Mesh { name = meshName, vertices = v.ToArray(), uv = uv.ToArray(), colors = col.ToArray(), triangles = tri.ToArray() };
            mesh.RecalculateNormals();
            mesh.RecalculateBounds();
            return mesh;
        }
    }

    [FirstWoodWar.Ekol2.Contracts.Ekol2Module("Pod_IIIA", 29, 40)]
    public sealed class FwwWoodenAutomatonBranches0To3 : IEkol2PresentationModule
    {
        private const string ShellTag = "FWW_AutomatonShell_B03_NoPhysics";

        // OBB_CONFIG_STATS_GROUND_TRUTH.json gerçek dal tavanları
        private static readonly FwwBranchGroundTruthSpec[] Specs0To3 = new[]
        {
            new FwwBranchGroundTruthSpec(0, "Melee_CedarInfantry",   500,  60, 10, 1.35f, 0.56f),
            new FwwBranchGroundTruthSpec(1, "Archers_YewLongbow",    250, 100, 50, 1.28f, 0.46f),
            new FwwBranchGroundTruthSpec(2, "Special_MantisStalker", 650,  80,  8, 1.22f, 0.64f),
            new FwwBranchGroundTruthSpec(3, "Magician_AmberDruid",   650, 200, 30, 1.48f, 0.50f)
        };

        private static bool _initialized;
        private static readonly Dictionary<int, Mesh> _meshCache = new Dictionary<int, Mesh>();

        public string ModuleName => "Pod_IIIA_Branches0To3_WoodenAutomatons";

        public void InitializeReadOnly()
        {
            if (_initialized) return;
            _initialized = true;
            GlobalEventsExt.OnLateLoad += SweepSceneAndPools;
            GlobalEventsExt.OnUnitBuild += OnUnitBuiltHook;
            SweepSceneAndPools();
        }

        private static void OnUnitBuiltHook(int playerId, Component unitCommon)
        {
            var unitMain = unitCommon as UnitMain;
            if (unitMain != null) TryDressBranch0To3(unitMain);
        }

        public static void SweepSceneAndPools()
        {
            if (UnitsPull.instance != null && UnitsPull.instance.items != null)
            {
                UnitsPull.UnitsPullItem[] poolItems = UnitsPull.instance.items;
                for (int i = 0; i < poolItems.Length; i++)
                {
                    if (poolItems[i] == null || poolItems[i].go == null) continue;
                    FwwShouSugiBanMeshForge.PurgeFakeSelectionRingsAndNeon(poolItems[i].go.transform);
                    var pooledUnit = poolItems[i].go.GetComponent(typeof(UnitMain)) as UnitMain;
                    if (pooledUnit != null) TryDressBranch0To3(pooledUnit);
                }
            }

            if (UnitsPull.tr != null)
            {
                Component[] pooledChildren = UnitsPull.tr.GetComponentsInChildren(typeof(UnitMain), true);
                for (int i = 0; i < pooledChildren.Length; i++)
                {
                    var pu = pooledChildren[i] as UnitMain;
                    if (pu != null) TryDressBranch0To3(pu);
                }
            }

            UnityEngine.Object[] liveUnits = UnityEngine.Object.FindObjectsOfType(typeof(UnitMain));
            for (int i = 0; i < liveUnits.Length; i++)
            {
                var um = liveUnits[i] as UnitMain;
                if (um != null) TryDressBranch0To3(um);
            }
        }

        public static bool TryDressBranch0To3(UnitMain um)
        {
            if (um == null || um.type != UnitMain.Type.Unit || um.worker) return false;
            int pbi = um.unit != null ? um.unit.prefabBranchIndex : -1;
            if (pbi < 0 || pbi > 3) return false;

            FwwShouSugiBanMeshForge.PurgeFakeSelectionRingsAndNeon(um.transform);
            bool neutral = um.neutral || (um.unit != null && um.unit.envNeutral);
            Color mineral = FwwShouSugiBanMeshForge.ResolveTeamMineral(um.playerId, neutral);
            float hpRatio = um.lifesMax > 0.01f && um.unit != null ? Mathf.Clamp01(um.unit.health.lifes / um.lifesMax) : 1f;
            int level = um.unit != null ? Mathf.Clamp(um.unit.level, 0, 5) : 0;

            Material shellMat = FwwShouSugiBanMeshForge.CreateEkol2Material(
                "FWW_B" + pbi + "_L" + level + "_P" + um.playerId,
                FwwShouSugiBanMeshForge.CharredCedarDark, mineral,
                FwwShouSugiBanMeshForge.MineralInsigniaRatio, 0.065f, hpRatio);

            Transform existing = um.transform.Find(ShellTag);
            if (existing != null)
            {
                var mr = existing.GetComponent(typeof(MeshRenderer)) as MeshRenderer;
                if (mr != null) mr.sharedMaterial = shellMat;
                FwwShouSugiBanMeshForge.AssertZeroCollidersOnShell(existing.gameObject);
                return true;
            }

            Mesh branchMesh = GetOrBuildCombatAutomatonMesh(pbi, level);
            FwwShouSugiBanMeshForge.CreateVisualShellNode(um.transform, ShellTag, branchMesh, shellMat);
            return true;
        }

        private static Mesh GetOrBuildCombatAutomatonMesh(int pbi, int level)
        {
            int key = pbi * 16 + level;
            if (_meshCache.TryGetValue(key, out Mesh cached) && cached != null) return cached;

            FwwBranchGroundTruthSpec spec = Specs0To3[Mathf.Clamp(pbi, 0, 3)];
            float tierScale = 1f + level * 0.055f;
            var v = new List<Vector3>(160); var uv = new List<Vector2>(160);
            var col = new List<Color>(160); var tri = new List<int>(360);

            // Shou Sugi Ban yanık sedir gövde + oyma abanoz baş + <= %8 Kintsugi özsu bileziği
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0f, 0.18f, 0f), Vector3.up,
                spec.TorsoHeight * tierScale, 0.24f * tierScale, 0.31f * tierScale, 7,
                FwwShouSugiBanMeshForge.CharredCedarDark, FwwShouSugiBanMeshForge.SilverAshGrain);

            float headBaseY = 0.20f + spec.TorsoHeight * tierScale;
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0f, headBaseY, 0f), Vector3.up,
                0.34f * tierScale, 0.19f * tierScale, 0.13f * tierScale, 6,
                FwwShouSugiBanMeshForge.EbonyCarved, FwwShouSugiBanMeshForge.KintsugiGoldSap);

            // %30 Takım mineral omuz nişan plakaları
            float shY = headBaseY - 0.16f, span = spec.ShoulderSpan * tierScale;
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(-span, shY, 0f), Vector3.left,
                0.22f * tierScale, 0.16f, 0.07f, 5, FwwShouSugiBanMeshForge.SapphirePlayer, FwwShouSugiBanMeshForge.SilverAshGrain);
            FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(span, shY, 0f), Vector3.right,
                0.22f * tierScale, 0.16f, 0.07f, 5, FwwShouSugiBanMeshForge.SapphirePlayer, FwwShouSugiBanMeshForge.SilverAshGrain);

            if (pbi == 0) // Melee: Yanık sedir kalkan + dövme bronz pala
            {
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(-span - 0.08f, 0.55f, 0.18f), Vector3.forward,
                    0.08f, 0.34f * tierScale, 0.30f * tierScale, 6, FwwShouSugiBanMeshForge.CharredOakWarm, FwwShouSugiBanMeshForge.ForgedBronze);
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(span + 0.06f, 0.65f, 0.12f), Vector3.forward,
                    0.78f * tierScale, 0.06f, 0.015f, 4, FwwShouSugiBanMeshForge.ForgedBronze, FwwShouSugiBanMeshForge.CoronaWhiteGold);
            }
            else if (pbi == 1) // Archers: Gergili porsukağacı yay kanatları
            {
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0f, 0.85f, 0.32f), Vector3.up,
                    0.58f * tierScale, 0.045f, 0.018f, 5, FwwShouSugiBanMeshForge.CharredOakWarm, FwwShouSugiBanMeshForge.ForgedBronze);
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(0f, 0.85f, 0.32f), Vector3.down,
                    0.58f * tierScale, 0.045f, 0.018f, 5, FwwShouSugiBanMeshForge.CharredOakWarm, FwwShouSugiBanMeshForge.ForgedBronze);
            }
            else if (pbi == 2) // Special: Çift dövme bronz akıncı pençesi
            {
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(-span, 0.62f, 0.14f), Vector3.forward,
                    0.62f * tierScale, 0.055f, 0.01f, 4, FwwShouSugiBanMeshForge.ForgedBronze, FwwShouSugiBanMeshForge.SilverAshGrain);
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(span, 0.62f, 0.14f), Vector3.forward,
                    0.62f * tierScale, 0.055f, 0.01f, 4, FwwShouSugiBanMeshForge.ForgedBronze, FwwShouSugiBanMeshForge.SilverAshGrain);
            }
            else // Magician / Cast: Altın-kehribar yıldız özsuyu asası (%0 mor neon!)
            {
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(span * 0.85f, 0.15f, 0.16f), Vector3.up,
                    1.62f * tierScale, 0.045f, 0.032f, 6, FwwShouSugiBanMeshForge.CharredCedarDark, FwwShouSugiBanMeshForge.ForgedBronze);
                FwwShouSugiBanMeshForge.AddFrustum(v, uv, col, tri, new Vector3(span * 0.85f, 0.15f + 1.62f * tierScale, 0.16f), Vector3.up,
                    0.24f, 0.11f, 0.02f, 6, FwwShouSugiBanMeshForge.KintsugiGoldSap, FwwShouSugiBanMeshForge.CoronaWhiteGold);
            }

            Mesh built = FwwShouSugiBanMeshForge.FinalizeMesh("FWW_Automaton_B" + pbi + "_L" + level, v, uv, col, tri);
            _meshCache[key] = built;
            return built;
        }
    }
}
