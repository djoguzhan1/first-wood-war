using System;
using System.Collections.Generic;
using System.Reflection;
using UnityEngine;
using FirstWoodWar.Ekol2.Contracts;

namespace FirstWoodWar.Ekol2.Pods.KineticsVfxAudio
{
    /// <summary>
    /// ORGAN III-B (Koltuk 36-B) — Kalan 6 Özel Yetenek VFX (Teleport, CastUnit, CaptureUnit,
    /// UncaptureUnit, ResourcesOnKill, Freeze kehribar-kırağı kristali) + 3 UnitAura (2.0sn nabız) +
    /// map35 UnitMetaball (Bot07-PathPoint49-METABALL: [38.64, 0.30, 287.48]) 1.0sn açılma/kapanma meridyenleri.
    /// </summary>
    [FirstWoodWar.Ekol2.Contracts.Ekol2Module("Pod_IIIB", 36, 52)]
    public sealed class FwwSpecialVfxControlAuraAndMetaball : MonoBehaviour, IEkol2PresentationModule
    {
        public const float AuraPulsePeriodSeconds = 2.0f;
        public const float MetaballTransitionSeconds = 1.0f;
        public static readonly Vector3 Map35MetaballAnchor = new Vector3(38.64f, 0.30f, 287.48f);

        private sealed class ControlVfxInstance
        {
            public GameObject Root;
            public ParticleSystem Particles;
            public LineRenderer Filament;
            public MeshRenderer CrystalRenderer;
            public Transform Target;
            public Vector3 Origin;
            public string Key;
            public float StartRealtime;
            public float EndRealtime;
        }

        private sealed class AuraVisualState
        {
            public UnitAura Source;
            public LineRenderer Ring;
            public float PhaseStartRealtime;
        }

        private sealed class MetaballMeridianRig
        {
            public UnitMetaball Source;
            public LineRenderer[] Meridians;
            public bool LastOpenedFlag;
            public float TransitionStartRealtime;
            public float CurrentOpenBlend;
        }

        // OBB kalan 31 SpecialItemConfig kaydı: Teleport=4, CreateUnit=8, Capture=5, BlockCapture=1, Resources=1, Freeze=6, AuraSpeed=3, AuraDamage=3
        private static readonly Color SilverAshSlipstream = new Color(0.66f, 0.71f, 0.76f, 1.0f);
        private static readonly Color RootGerminationGold = new Color(0.86f, 0.71f, 0.31f, 1.0f);
        private static readonly Color SovereignAmberCrown = new Color(0.94f, 0.64f, 0.19f, 1.0f);
        private static readonly Color UncaptureCedarEmber = new Color(0.91f, 0.43f, 0.15f, 1.0f);
        private static readonly Color BountyResinGold = new Color(0.96f, 0.81f, 0.28f, 1.0f);
        private static readonly Color AmberFrostCrystalCol = new Color(0.91f, 0.77f, 0.45f, 0.92f);
        private static readonly Color FrostRimeCyanSafe = new Color(0.74f, 0.84f, 0.85f, 0.88f);

        private static readonly Color AuraSpeedOchre = new Color(0.88f, 0.76f, 0.34f, 0.85f);
        private static readonly Color AuraDamageTerracotta = new Color(0.90f, 0.39f, 0.16f, 0.85f);
        private static readonly Color AuraShieldMineralSlate = new Color(0.64f, 0.73f, 0.68f, 0.85f);

        private readonly Queue<ControlVfxInstance> _pool = new Queue<ControlVfxInstance>(20);
        private readonly List<ControlVfxInstance> _active = new List<ControlVfxInstance>(20);
        private readonly Dictionary<int, AuraVisualState> _auraRings = new Dictionary<int, AuraVisualState>(16);
        private readonly Dictionary<int, MetaballMeridianRig> _metaballs = new Dictionary<int, MetaballMeridianRig>(4);
        private readonly List<int> _cleanupIds = new List<int>(8);

        private Transform _container;
        private Mesh _amberCrystalMesh;
        private Material _additiveMat;
        private FieldInfo _metaballOpenedField;
        private float _nextDiscoveryRealtime;
        private uint _rng = 0xC4F1A735u;
        private bool _initialized;

        public string ModuleName => "Pod_IIIB_SpecialVfxControlAuraAndMetaball_Seat36B";

        public void InitializeReadOnly()
        {
            if (_initialized) return;
            _initialized = true;
            _metaballOpenedField = typeof(UnitMetaball).GetField("opened", BindingFlags.Instance | BindingFlags.NonPublic);
            BuildSharedVisualAssets();
            FwwEkol2VisualDispatch.OnSpecialTriggered -= HandleControlSpecial;
            FwwEkol2VisualDispatch.OnSpecialTriggered += HandleControlSpecial;
            DiscoverAurasAndMetaballs();
        }

        private void Awake() { InitializeReadOnly(); }
        private void OnEnable() { InitializeReadOnly(); }

        private void OnDisable()
        {
            FwwEkol2VisualDispatch.OnSpecialTriggered -= HandleControlSpecial;
            _initialized = false;
        }

        private void BuildSharedVisualAssets()
        {
            if (_container == null)
            {
                GameObject root = new GameObject("FWW_PodIIIB_ControlAuraMetaball");
                root.transform.parent = transform;
                root.transform.localPosition = Vector3.zero;
                _container = root.transform;
            }
            if (_additiveMat == null)
            {
                Shader sh = Shader.Find("Particles/Additive") ?? Shader.Find("Sprites/Default") ?? Shader.Find("Diffuse");
                if (sh != null) _additiveMat = new Material(sh);
            }
            if (_amberCrystalMesh == null) _amberCrystalMesh = BuildProceduralBipyramidCrystalMesh();

            while (_pool.Count + _active.Count < 16)
            {
                _pool.Enqueue(AllocateControlInstance(_pool.Count + _active.Count));
            }
        }

        private static Mesh BuildProceduralBipyramidCrystalMesh()
        {
            Mesh m = new Mesh { name = "FWW_AmberFrostCrystalBipyramid" };
            m.vertices = new Vector3[]
            {
                new Vector3(0f, 1.35f, 0f), new Vector3(0.55f, 0.15f, 0f), new Vector3(0f, 0.15f, 0.55f),
                new Vector3(-0.55f, 0.15f, 0f), new Vector3(0f, 0.15f, -0.55f), new Vector3(0f, -0.95f, 0f)
            };
            m.uv = new Vector2[]
            {
                new Vector2(0.5f, 1f), new Vector2(1f, 0.5f), new Vector2(0.5f, 0.5f),
                new Vector2(0f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0f)
            };
            m.triangles = new int[] { 0, 2, 1, 0, 3, 2, 0, 4, 3, 0, 1, 4, 5, 1, 2, 5, 2, 3, 5, 3, 4, 5, 4, 1 };
            m.RecalculateNormals();
            m.RecalculateBounds();
            return m;
        }

        private ControlVfxInstance AllocateControlInstance(int idx)
        {
            GameObject go = new GameObject("ControlVfx_" + idx);
            go.transform.parent = _container;

            ParticleSystem ps = go.AddComponent<ParticleSystem>();
            ps.playOnAwake = false; ps.loop = false; ps.enableEmission = false;
            ps.simulationSpace = ParticleSystemSimulationSpace.World;
            ps.maxParticles = 48;
            ps.Stop();

            LineRenderer lr = go.AddComponent<LineRenderer>();
            lr.useWorldSpace = true; lr.SetVertexCount(0);
            if (_additiveMat != null) lr.material = _additiveMat;
            lr.enabled = false;

            GameObject crystalObj = new GameObject("AmberFrostCrystal");
            crystalObj.transform.parent = go.transform;
            crystalObj.transform.localPosition = Vector3.zero;
            crystalObj.AddComponent<MeshFilter>().sharedMesh = _amberCrystalMesh;
            MeshRenderer mr = crystalObj.AddComponent<MeshRenderer>();
            if (_additiveMat != null) { mr.material = new Material(_additiveMat); mr.material.color = AmberFrostCrystalCol; }
            mr.enabled = false;

            go.SetActive(false);
            return new ControlVfxInstance { Root = go, Particles = ps, Filament = lr, CrystalRenderer = mr };
        }

        private void HandleControlSpecial(string specialName, Transform target)
        {
            if (string.IsNullOrEmpty(specialName) || target == null) return;
            if (specialName != "Teleport" && specialName != "CastUnit" && specialName != "CaptureUnit"
                && specialName != "UncaptureUnit" && specialName != "ResourcesOnKill" && specialName != "Freeze")
                return;

            ControlVfxInstance inst = _pool.Count > 0 ? _pool.Dequeue() : AllocateControlInstance(_active.Count + 16);
            float now = Time.realtimeSinceStartup;
            float dur = specialName == "Freeze" ? 2.0f : 0.68f;
            Vector3 pos = target.position + new Vector3(0f, 1.0f, 0f);

            inst.Key = specialName; inst.Target = target; inst.Origin = pos;
            inst.StartRealtime = now; inst.EndRealtime = now + dur;
            inst.Root.transform.position = pos;
            inst.Root.SetActive(true);
            inst.Particles.Clear();
            inst.CrystalRenderer.enabled = (specialName == "Freeze");

            EmitControlParticles(inst, specialName, pos);
            UpdateControlFilament(inst, 0f);
            _active.Add(inst);
        }

        private void EmitControlParticles(ControlVfxInstance inst, string key, Vector3 pos)
        {
            Color cA = SilverAshSlipstream, cB = RootGerminationGold;
            if (key == "CaptureUnit") { cA = SovereignAmberCrown; cB = RootGerminationGold; }
            else if (key == "UncaptureUnit") { cA = UncaptureCedarEmber; cB = SovereignAmberCrown; }
            else if (key == "ResourcesOnKill") { cA = BountyResinGold; cB = RootGerminationGold; }
            else if (key == "Freeze") { cA = AmberFrostCrystalCol; cB = FrostRimeCyanSafe; }

            for (int i = 0; i < 24; i++)
            {
                float ang = NextUnit() * Mathf.PI * 2f;
                float spd = key == "Freeze" ? 2.4f : 4.8f;
                Vector3 vel = new Vector3(Mathf.Cos(ang) * spd, (key == "ResourcesOnKill" ? 5.6f : 2.6f) * NextUnit(), Mathf.Sin(ang) * spd);
                inst.Particles.Emit(pos, vel, 0.22f + NextUnit() * 0.16f, 0.55f + NextUnit() * 0.35f, (i & 1) == 0 ? (Color32)cA : (Color32)cB);
            }
        }

        private static void UpdateControlFilament(ControlVfxInstance inst, float t)
        {
            LineRenderer lr = inst.Filament;
            lr.enabled = true;
            float alpha = 1.0f - t;
            Color col = inst.Key == "Freeze" ? AmberFrostCrystalCol : (inst.Key == "Teleport" ? SilverAshSlipstream : SovereignAmberCrown);
            lr.SetColors(new Color(col.r, col.g, col.b, alpha), new Color(col.r, col.g, col.b, alpha * 0.3f));
            lr.SetWidth(0.20f * alpha, 0.05f);
            lr.SetVertexCount(18);

            for (int i = 0; i < 18; i++)
            {
                float u = i / 17.0f;
                float a = u * Mathf.PI * 4.0f + t * 6.0f;
                float rad = inst.Key == "Teleport" ? Mathf.Lerp(1.6f, 0.15f, u) : Mathf.Lerp(0.5f, 2.2f, u);
                lr.SetPosition(i, inst.Origin + new Vector3(Mathf.Cos(a) * rad, (u - 0.3f) * 2.4f, Mathf.Sin(a) * rad));
            }

            if (inst.CrystalRenderer.enabled)
            {
                float s = Mathf.Sin(Mathf.Min(1f, t * 4f) * Mathf.PI * 0.5f) * (1.0f - 0.25f * t);
                inst.CrystalRenderer.transform.localScale = new Vector3(1.3f * s, 1.5f * s, 1.3f * s);
                inst.CrystalRenderer.transform.localRotation = Quaternion.Euler(0f, t * 90f, 0f);
            }
        }

        private void DiscoverAurasAndMetaballs()
        {
            float now = Time.realtimeSinceStartup;
            UnitAura[] auras = UnityEngine.Object.FindObjectsOfType<UnitAura>();
            for (int i = 0; i < auras.Length; i++)
            {
                UnitAura ua = auras[i];
                if (ua == null || _auraRings.ContainsKey(ua.GetInstanceID())) continue;
                GameObject go = new GameObject("UnitAuraPulse_" + ua.GetInstanceID());
                go.transform.parent = _container;
                LineRenderer lr = go.AddComponent<LineRenderer>();
                lr.useWorldSpace = true;
                if (_additiveMat != null) lr.material = _additiveMat;
                _auraRings[ua.GetInstanceID()] = new AuraVisualState { Source = ua, Ring = lr, PhaseStartRealtime = now };
            }

            UnitMetaball[] mbs = UnityEngine.Object.FindObjectsOfType<UnitMetaball>();
            for (int i = 0; i < mbs.Length; i++)
            {
                UnitMetaball mb = mbs[i];
                if (mb == null || _metaballs.ContainsKey(mb.GetInstanceID())) continue;
                var meridians = new LineRenderer[3];
                for (int m = 0; m < 3; m++)
                {
                    GameObject mgo = new GameObject("Map35MetaballMeridian_" + m);
                    mgo.transform.parent = _container;
                    LineRenderer mlr = mgo.AddComponent<LineRenderer>();
                    mlr.useWorldSpace = true;
                    if (_additiveMat != null) mlr.material = _additiveMat;
                    meridians[m] = mlr;
                }
                bool isOpen = ReadMetaballOpened(mb);
                _metaballs[mb.GetInstanceID()] = new MetaballMeridianRig
                {
                    Source = mb, Meridians = meridians, LastOpenedFlag = isOpen,
                    TransitionStartRealtime = now - MetaballTransitionSeconds, CurrentOpenBlend = isOpen ? 1f : 0f
                };
            }
        }

        private bool ReadMetaballOpened(UnitMetaball mb) =>
            _metaballOpenedField != null && _metaballOpenedField.GetValue(mb) is bool b && b;

        private void LateUpdate()
        {
            if (!_initialized) InitializeReadOnly();
            float now = Time.realtimeSinceStartup;
            if (now >= _nextDiscoveryRealtime) { _nextDiscoveryRealtime = now + 1.0f; DiscoverAurasAndMetaballs(); }
            StepControlVfx(now);
            StepThreeUnitAuras(now);
            StepMap35MetaballMeridians(now);
        }

        private void StepControlVfx(float now)
        {
            for (int i = _active.Count - 1; i >= 0; i--)
            {
                ControlVfxInstance inst = _active[i];
                if (now >= inst.EndRealtime)
                {
                    inst.Filament.enabled = false; inst.CrystalRenderer.enabled = false;
                    inst.Particles.Clear(); inst.Root.SetActive(false); inst.Target = null;
                    _active.RemoveAt(i); _pool.Enqueue(inst);
                    continue;
                }
                if (inst.Target != null) inst.Origin = inst.Target.position + new Vector3(0f, 1.0f, 0f);
                inst.Root.transform.position = inst.Origin;
                UpdateControlFilament(inst, Mathf.Clamp01((now - inst.StartRealtime) / Mathf.Max(0.05f, inst.EndRealtime - inst.StartRealtime)));
            }
        }

        private void StepThreeUnitAuras(float now)
        {
            _cleanupIds.Clear();
            foreach (KeyValuePair<int, AuraVisualState> kv in _auraRings)
            {
                AuraVisualState st = kv.Value;
                if (st.Source == null || st.Ring == null) { _cleanupIds.Add(kv.Key); continue; }

                float phase = ((now - st.PhaseStartRealtime) % AuraPulsePeriodSeconds) / AuraPulsePeriodSeconds;
                float maxR = st.Source.radius > 0.5f ? Mathf.Min(st.Source.radius, 50.0f) : 12.0f;
                float curR = Mathf.Lerp(1.2f, maxR * 0.35f, phase);
                string auraType = st.Source.type ?? string.Empty;
                Color c = auraType.Contains("Damage") ? AuraDamageTerracotta : (auraType.Contains("Shield") ? AuraShieldMineralSlate : AuraSpeedOchre);
                c.a = Mathf.Sin(phase * Mathf.PI) * 0.78f;

                st.Ring.SetColors(c, c);
                st.Ring.SetWidth(0.22f, 0.22f);
                st.Ring.SetVertexCount(25);
                Vector3 center = st.Source.transform.position + new Vector3(0f, 0.25f, 0f);
                for (int s = 0; s <= 24; s++)
                {
                    float a = (s / 24.0f) * Mathf.PI * 2.0f;
                    st.Ring.SetPosition(s, center + new Vector3(Mathf.Cos(a) * curR, 0f, Mathf.Sin(a) * curR));
                }
            }
            for (int i = 0; i < _cleanupIds.Count; i++) _auraRings.Remove(_cleanupIds[i]);
        }

        private void StepMap35MetaballMeridians(float now)
        {
            _cleanupIds.Clear();
            foreach (KeyValuePair<int, MetaballMeridianRig> kv in _metaballs)
            {
                MetaballMeridianRig rig = kv.Value;
                if (rig.Source == null) { _cleanupIds.Add(kv.Key); continue; }

                bool openedNow = ReadMetaballOpened(rig.Source);
                if (openedNow != rig.LastOpenedFlag) { rig.LastOpenedFlag = openedNow; rig.TransitionStartRealtime = now; }

                float rawT = Mathf.Clamp01((now - rig.TransitionStartRealtime) / MetaballTransitionSeconds);
                float smoothT = rawT * rawT * (3.0f - 2.0f * rawT);
                rig.CurrentOpenBlend = openedNow ? smoothT : (1.0f - smoothT);

                float closedR = Mathf.Max(2.2f, rig.Source.killInRadiusOnClosed > 0.1f ? rig.Source.killInRadiusOnClosed : 3.5f);
                float radius = Mathf.Lerp(closedR, closedR * 1.65f, rig.CurrentOpenBlend);
                Color col = Color.Lerp(UncaptureCedarEmber, SovereignAmberCrown, rig.CurrentOpenBlend);
                Vector3 center = rig.Source.transform.position + new Vector3(0f, 1.4f, 0f);

                for (int m = 0; m < 3; m++)
                {
                    LineRenderer lr = rig.Meridians[m];
                    lr.SetColors(col, col); lr.SetWidth(0.24f, 0.24f); lr.SetVertexCount(25);
                    Quaternion spin = Quaternion.Euler(now * 28f * (m + 1), m * 60f, rig.CurrentOpenBlend * 45f);
                    for (int s = 0; s <= 24; s++)
                    {
                        float a = (s / 24.0f) * Mathf.PI * 2.0f;
                        Vector3 pt = m == 0 ? new Vector3(Mathf.Cos(a) * radius, Mathf.Sin(a) * radius, 0f)
                            : (m == 1 ? new Vector3(0f, Mathf.Cos(a) * radius, Mathf.Sin(a) * radius) : new Vector3(Mathf.Cos(a) * radius, 0f, Mathf.Sin(a) * radius));
                        lr.SetPosition(s, center + (spin * pt));
                    }
                }
            }
            for (int i = 0; i < _cleanupIds.Count; i++) _metaballs.Remove(_cleanupIds[i]);
        }

        private float NextUnit()
        {
            uint x = _rng; x ^= x << 13; x ^= x >> 17; x ^= x << 5; _rng = x;
            return (x & 0xFFFFFFu) / 16777216.0f;
        }
    }
}
