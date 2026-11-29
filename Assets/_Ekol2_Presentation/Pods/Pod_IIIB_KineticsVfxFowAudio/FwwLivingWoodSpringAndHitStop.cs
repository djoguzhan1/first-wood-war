using System;
using System.Collections.Generic;
using UnityEngine;
using FirstWoodWar.Ekol2.Contracts;

namespace FirstWoodWar.Ekol2.Pods.KineticsVfxAudio
{
    /// <summary>
    /// ORGAN III-B (Koltuk 35) — Yay-Sönümleyici LivingWoodRig İkincil Dal/Kalkan Salınımı,
    /// Render-Uzayı 3-Kare (50ms) Hit-Stop ve BuildingMain (Sadece Ağaç Kale, saw_mill_1 hariç) %75/%50/%25 Sızma Koru Denetçisi.
    /// </summary>
    [FirstWoodWar.Ekol2.Contracts.Ekol2Module("Pod_IIIB", 35, 50)]
    public sealed class FwwLivingWoodSpringAndHitStop : MonoBehaviour, IEkol2PresentationModule
    {
        public const int RenderHitStopFrames = 3;
        public const float RenderHitStopMaxSeconds = 0.050f;
        public const float MaxKintsugiResinCoverage = 0.08f;

        private sealed class LivingWoodRigState
        {
            public UnitMain Owner;
            public Transform SimRoot;
            public Transform VisualRoot;
            public Transform[] SecondaryLimbs;
            public Quaternion[] RestLocalRotations;
            public Vector3[] AngularDisplacement;
            public Vector3[] AngularVelocity;
            public float NaturalFreqRad;
            public float DampingRatio;
            public Vector3 PrevRootWorldPos;
            public float LastObservedHp;
            public int HitStopFramesLeft;
            public float HitStopEndRealtime;
            public Vector3 FrozenVisualWorldPos;
            public Quaternion FrozenVisualWorldRot;
            public Vector3 VisualRestLocalPos;
            public Quaternion VisualRestLocalRot;
        }

        private sealed class CitadelSeepageState
        {
            public BuildingMain Citadel;
            public Renderer[] Renderers;
            public int CurrentSeepageTier;
            public float SmoothedHealthRatio;
        }

        private readonly Dictionary<int, LivingWoodRigState> _unitRigs = new Dictionary<int, LivingWoodRigState>(128);
        private readonly List<int> _staleUnitIds = new List<int>(32);
        private readonly List<CitadelSeepageState> _citadels = new List<CitadelSeepageState>(8);
        private MaterialPropertyBlock _mpb;
        private float _lastRealtime;
        private float _nextScanRealtime;
        private uint _shudderSeed = 0x5A17C3D9u;
        private bool _initialized;

        private static readonly Color Tier75SapAmber = new Color(0.85f, 0.48f, 0.17f, 1.0f);
        private static readonly Color Tier50CharredEmber = new Color(0.91f, 0.36f, 0.10f, 1.0f);
        private static readonly Color Tier25HeartwoodCorona = new Color(0.96f, 0.62f, 0.14f, 1.0f);

        public string ModuleName => "Pod_IIIB_LivingWoodSpringAndHitStop_Seat35";

        public void InitializeReadOnly()
        {
            if (_initialized) return;
            _initialized = true;
            _mpb = new MaterialPropertyBlock();
            _lastRealtime = Time.realtimeSinceStartup;
            FwwEkol2VisualDispatch.OnSpecialTriggered -= HandleSpecialImpact;
            FwwEkol2VisualDispatch.OnSpecialTriggered += HandleSpecialImpact;
            RefreshSceneBindings();
        }

        private void Awake() { InitializeReadOnly(); }
        private void OnEnable() { InitializeReadOnly(); }

        private void OnDisable()
        {
            FwwEkol2VisualDispatch.OnSpecialTriggered -= HandleSpecialImpact;
            _initialized = false;
        }

        private void LateUpdate()
        {
            if (!_initialized) InitializeReadOnly();
            float now = Time.realtimeSinceStartup;
            float dt = Mathf.Clamp(now - _lastRealtime, 0.0005f, 0.050f);
            _lastRealtime = now;

            if (now >= _nextScanRealtime)
            {
                _nextScanRealtime = now + 0.75f;
                RefreshSceneBindings();
            }

            StepLivingWoodRigsAndHitStop(now, dt);
            StepCitadelEmberSeepage(dt);
        }

        private void HandleSpecialImpact(string specialName, Transform target)
        {
            if (target == null || string.IsNullOrEmpty(specialName)) return;
            if (specialName != "Crit" && specialName != "HitDamage" && specialName != "RageDamage" && specialName != "BlockDamage")
                return;

            UnitMain unit = target.GetComponent<UnitMain>();
            if (unit == null && target.parent != null) unit = target.parent.GetComponent<UnitMain>();
            if (unit == null) return;

            int id = unit.GetInstanceID();
            LivingWoodRigState rig;
            if (!_unitRigs.TryGetValue(id, out rig))
            {
                rig = TryBuildUnitRig(unit);
                if (rig != null) _unitRigs[id] = rig;
            }
            if (rig != null)
            {
                float impulse = specialName == "Crit" ? 26.0f : (specialName == "RageDamage" ? 22.0f : 15.5f);
                TriggerRenderSpaceHitStop(rig, Time.realtimeSinceStartup, impulse);
            }
        }

        private void RefreshSceneBindings()
        {
            UnitMain[] units = UnityEngine.Object.FindObjectsOfType<UnitMain>();
            for (int i = 0; i < units.Length; i++)
            {
                UnitMain u = units[i];
                if (u == null) continue;
                int id = u.GetInstanceID();
                if (!_unitRigs.ContainsKey(id))
                {
                    LivingWoodRigState built = TryBuildUnitRig(u);
                    if (built != null) _unitRigs[id] = built;
                }
            }

            _citadels.Clear();
            BuildingMain[] buildings = UnityEngine.Object.FindObjectsOfType<BuildingMain>();
            for (int i = 0; i < buildings.Length; i++)
            {
                BuildingMain b = buildings[i];
                if (b == null || b.buildingType != BuildingType.Castle || IsSawmillExcludedHierarchy(b.transform))
                    continue;

                float ratio = b.lifesMax > 0.01f ? Mathf.Clamp01(b.lifes / b.lifesMax) : 1.0f;
                _citadels.Add(new CitadelSeepageState
                {
                    Citadel = b,
                    Renderers = b.GetComponentsInChildren<Renderer>(true),
                    CurrentSeepageTier = ComputeSeepageTier(ratio),
                    SmoothedHealthRatio = ratio
                });
            }
        }

        public static bool IsSawmillExcludedHierarchy(Transform root)
        {
            for (Transform cur = root; cur != null; cur = cur.parent)
            {
                string n = cur.name != null ? cur.name.ToLowerInvariant() : string.Empty;
                if (n.Contains("saw_mill_1") || n.Contains("saw_mill") || n.Contains("sawmill")) return true;
                VillageMain vm = cur.GetComponent<VillageMain>();
                if (vm != null && vm.type == VillageType.Village) return true;
            }
            return false;
        }

        private LivingWoodRigState TryBuildUnitRig(UnitMain unit)
        {
            Transform simRoot = unit.transform;
            if (simRoot.childCount == 0) return null;

            Transform visualRoot = null;
            for (int i = 0; i < simRoot.childCount; i++)
            {
                Transform child = simRoot.GetChild(i);
                if (child == null) continue;
                string cn = child.name != null ? child.name.ToLowerInvariant() : string.Empty;
                if (cn == "fow" || child.GetComponent<FOWScan>() != null || child.GetComponent<UnitAura>() != null) continue;
                visualRoot = child;
                break;
            }
            if (visualRoot == null) return null;

            var limbs = new List<Transform>(6);
            CollectSecondaryWoodLimbs(visualRoot, limbs, 6);
            int count = limbs.Count;
            var restRots = new Quaternion[count];
            for (int i = 0; i < count; i++) restRots[i] = limbs[i].localRotation;

            float hp = (unit.unit != null && unit.unit.health != null) ? unit.unit.health.lifes : unit.lifesMax;
            bool isTower = unit.type == UnitMain.Type.Tower;

            return new LivingWoodRigState
            {
                Owner = unit, SimRoot = simRoot, VisualRoot = visualRoot,
                SecondaryLimbs = limbs.ToArray(), RestLocalRotations = restRots,
                AngularDisplacement = new Vector3[count], AngularVelocity = new Vector3[count],
                NaturalFreqRad = isTower ? 15.0f : 19.5f, DampingRatio = isTower ? 0.52f : 0.42f,
                PrevRootWorldPos = simRoot.position, LastObservedHp = hp,
                FrozenVisualWorldPos = visualRoot.position, FrozenVisualWorldRot = visualRoot.rotation,
                VisualRestLocalPos = visualRoot.localPosition, VisualRestLocalRot = visualRoot.localRotation
            };
        }

        private static void CollectSecondaryWoodLimbs(Transform parent, List<Transform> results, int cap)
        {
            for (int i = 0; i < parent.childCount && results.Count < cap; i++)
            {
                Transform c = parent.GetChild(i);
                if (c == null) continue;
                string lower = c.name != null ? c.name.ToLowerInvariant() : string.Empty;
                if (lower.Contains("shield") || lower.Contains("branch") || lower.Contains("arm")
                    || lower.Contains("leaf") || lower.Contains("shoulder") || lower.Contains("weapon") || c.childCount > 0)
                {
                    results.Add(c);
                }
                if (results.Count < cap && c.childCount > 0) CollectSecondaryWoodLimbs(c, results, cap);
            }
        }

        private void TriggerRenderSpaceHitStop(LivingWoodRigState rig, float nowRealtime, float impulseDegPerSec)
        {
            if (rig.VisualRoot == null) return;
            rig.HitStopFramesLeft = RenderHitStopFrames;
            rig.HitStopEndRealtime = nowRealtime + RenderHitStopMaxSeconds;
            rig.FrozenVisualWorldPos = rig.VisualRoot.position;
            rig.FrozenVisualWorldRot = rig.VisualRoot.rotation;

            for (int i = 0; i < rig.AngularVelocity.Length; i++)
            {
                float sign = (i & 1) == 0 ? 1.0f : -0.85f;
                rig.AngularVelocity[i] += new Vector3(impulseDegPerSec * 0.7f, impulseDegPerSec * 0.35f * sign, -impulseDegPerSec * sign);
            }
        }

        private void StepLivingWoodRigsAndHitStop(float nowRealtime, float dt)
        {
            _staleUnitIds.Clear();
            foreach (KeyValuePair<int, LivingWoodRigState> kv in _unitRigs)
            {
                LivingWoodRigState rig = kv.Value;
                if (rig.Owner == null || rig.SimRoot == null || rig.VisualRoot == null)
                {
                    _staleUnitIds.Add(kv.Key);
                    continue;
                }

                float currentHp = (rig.Owner.unit != null && rig.Owner.unit.health != null)
                    ? rig.Owner.unit.health.lifes : rig.LastObservedHp;
                if (currentHp < rig.LastObservedHp - 0.5f) TriggerRenderSpaceHitStop(rig, nowRealtime, 16.0f);
                rig.LastObservedHp = currentHp;

                if (rig.HitStopFramesLeft > 0 && nowRealtime <= rig.HitStopEndRealtime)
                {
                    rig.HitStopFramesLeft--;
                    rig.VisualRoot.position = rig.FrozenVisualWorldPos + new Vector3(NextSignedFloat() * 0.028f, 0f, NextSignedFloat() * 0.028f);
                    rig.VisualRoot.rotation = rig.FrozenVisualWorldRot;
                    rig.PrevRootWorldPos = rig.SimRoot.position;
                    continue;
                }

                rig.HitStopFramesLeft = 0;
                rig.VisualRoot.localPosition = Vector3.Lerp(rig.VisualRoot.localPosition, rig.VisualRestLocalPos, Mathf.Clamp01(dt * 24f));
                rig.VisualRoot.localRotation = Quaternion.Slerp(rig.VisualRoot.localRotation, rig.VisualRestLocalRot, Mathf.Clamp01(dt * 24f));

                Vector3 worldVel = (rig.SimRoot.position - rig.PrevRootWorldPos) / dt;
                rig.PrevRootWorldPos = rig.SimRoot.position;
                Vector3 localVel = rig.SimRoot.InverseTransformDirection(Vector3.ClampMagnitude(worldVel, 18f));

                float wnSq = rig.NaturalFreqRad * rig.NaturalFreqRad;
                float twoZetaWn = 2.0f * rig.DampingRatio * rig.NaturalFreqRad;

                for (int i = 0; i < rig.SecondaryLimbs.Length; i++)
                {
                    Transform limb = rig.SecondaryLimbs[i];
                    if (limb == null) continue;
                    float s = 1.0f + i * 0.14f;
                    Vector3 targetAngles = new Vector3(
                        Mathf.Clamp(-localVel.z * 1.45f * s, -16f, 16f),
                        Mathf.Clamp(localVel.x * 0.85f, -10f, 10f),
                        Mathf.Clamp(localVel.x * 1.35f * s, -14f, 14f));

                    Vector3 disp = rig.AngularDisplacement[i];
                    Vector3 vel = rig.AngularVelocity[i] + (-wnSq * (disp - targetAngles) - twoZetaWn * rig.AngularVelocity[i]) * dt;
                    disp = Vector3.ClampMagnitude(disp + vel * dt, 22.0f);
                    rig.AngularVelocity[i] = vel;
                    rig.AngularDisplacement[i] = disp;
                    limb.localRotation = rig.RestLocalRotations[i] * Quaternion.Euler(disp);
                }
            }
            for (int i = 0; i < _staleUnitIds.Count; i++) _unitRigs.Remove(_staleUnitIds[i]);
        }

        private static int ComputeSeepageTier(float r) => r <= 0.25f ? 3 : (r <= 0.50f ? 2 : (r <= 0.75f ? 1 : 0));

        private void StepCitadelEmberSeepage(float dt)
        {
            for (int i = 0; i < _citadels.Count; i++)
            {
                CitadelSeepageState st = _citadels[i];
                BuildingMain b = st.Citadel;
                if (b == null || b.buildingType != BuildingType.Castle) continue;

                float targetRatio = b.lifesMax > 0.01f ? Mathf.Clamp01(b.lifes / b.lifesMax) : 1.0f;
                st.SmoothedHealthRatio = Mathf.MoveTowards(st.SmoothedHealthRatio, targetRatio, dt * 1.8f);
                st.CurrentSeepageTier = ComputeSeepageTier(targetRatio);

                float resinMask = 0.01f;
                Color ember = Tier75SapAmber;
                if (st.CurrentSeepageTier == 1) { resinMask = 0.032f; ember = Tier75SapAmber; ModulateEmitter(b.fire75, ember, 14f); }
                else if (st.CurrentSeepageTier == 2) { resinMask = 0.056f; ember = Tier50CharredEmber; ModulateEmitter(b.fire50, ember, 24f); }
                else if (st.CurrentSeepageTier >= 3) { resinMask = MaxKintsugiResinCoverage; ember = Tier25HeartwoodCorona; ModulateEmitter(b.fire25, ember, 38f); }

                ember.b = Mathf.Min(ember.b, Mathf.Max(ember.r, ember.g) * 0.85f);
                Vector4 p = new Vector4(0.28f, Mathf.Clamp(resinMask, 0f, MaxKintsugiResinCoverage), st.SmoothedHealthRatio, 0.72f);

                for (int r = 0; r < st.Renderers.Length; r++)
                {
                    Renderer rend = st.Renderers[r];
                    if (rend == null) continue;
                    _mpb.Clear();
                    _mpb.AddVector("_Params", p);
                    _mpb.AddColor("_KintsugiSapEmission", ember);
                    rend.SetPropertyBlock(_mpb);
                }
            }
        }

        private static void ModulateEmitter(ParticleSystem ps, Color c, float rate)
        {
            if (ps == null) return;
            c.b = Mathf.Min(c.b, Mathf.Max(c.r, c.g) * 0.85f);
            ps.startColor = c;
            ps.emissionRate = rate;
        }

        private float NextSignedFloat()
        {
            uint x = _shudderSeed; x ^= x << 13; x ^= x >> 17; x ^= x << 5; _shudderSeed = x;
            return ((x & 0xFFFFu) / 32767.5f) - 1.0f;
        }
    }
}
