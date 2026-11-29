using System;
using System.Collections.Generic;
using UnityEngine;
using FirstWoodWar.Ekol2.Contracts;

namespace FirstWoodWar.Ekol2.Pods.KineticsVfxAudio
{
    /// <summary>
    /// ORGAN III-B (Koltuk 36-A) — İlk 6 Özel Yetenek VFX Oynatıcısı (Crit, HitDamage, RageDamage,
    /// BlockDamage, Healing, HealingRadius). OBB_CONFIG_STATS_GROUND_TRUTH.json içindeki 91 SpecialItemConfig
    /// kaydının ilk 60 saldırı/savunma/destek kaydını (%0 mor neon, izole RNG, havuzlu ParticleSystem + LineRenderer) işler.
    /// </summary>
    [FirstWoodWar.Ekol2.Contracts.Ekol2Module("Pod_IIIB", 36, 51)]
    public sealed class FwwSpecialVfxOffenseAndSupport : MonoBehaviour, IEkol2PresentationModule
    {
        public readonly struct ObbOffenseSupportProfile
        {
            public readonly string TriggerKey;
            public readonly int ObbRecordCount;
            public readonly float DefaultRadiusMeters;
            public readonly float PeakStatPercent;
            public readonly int BurstCount;
            public readonly float DurationSec;
            public readonly Color PrimaryColor;
            public readonly Color SecondaryColor;

            public ObbOffenseSupportProfile(
                string triggerKey, int obbRecordCount, float defaultRadiusMeters,
                float peakStatPercent, int burstCount, float durationSec,
                Color primaryColor, Color secondaryColor)
            {
                TriggerKey = triggerKey;
                ObbRecordCount = obbRecordCount;
                DefaultRadiusMeters = defaultRadiusMeters;
                PeakStatPercent = peakStatPercent;
                BurstCount = burstCount;
                DurationSec = durationSec;
                PrimaryColor = SanitizeZeroPurple(primaryColor);
                SecondaryColor = SanitizeZeroPurple(secondaryColor);
            }
        }

        private sealed class PooledSpecialVfxRig
        {
            public GameObject Root;
            public ParticleSystem Particles;
            public LineRenderer Ribbon;
            public string ActiveKey;
            public Transform FollowTarget;
            public Vector3 SpawnWorldPos;
            public float StartRealtime;
            public float EndRealtime;
            public float BaseRadius;
            public Color StartCol;
            public Color EndCol;
        }

        // OBB_CONFIG_STATS_GROUND_TRUTH.json: Block=27, Hit=21 (Crit=6 + IncreasedDamage=15), Rage=3, Healing=6, HealingFriends=3 -> 60 kayıt
        private static readonly ObbOffenseSupportProfile[] Profiles = new ObbOffenseSupportProfile[]
        {
            new ObbOffenseSupportProfile("Crit", 6, 2.8f, 300.0f, 28, 0.42f, new Color(0.98f, 0.78f, 0.24f, 1.0f), new Color(0.92f, 0.46f, 0.12f, 0.9f)),
            new ObbOffenseSupportProfile("HitDamage", 15, 2.2f, 150.0f, 20, 0.34f, new Color(0.89f, 0.52f, 0.18f, 1.0f), new Color(0.56f, 0.59f, 0.64f, 0.85f)),
            new ObbOffenseSupportProfile("RageDamage", 3, 3.4f, 400.0f, 34, 0.58f, new Color(0.94f, 0.34f, 0.11f, 1.0f), new Color(0.97f, 0.68f, 0.18f, 0.9f)),
            new ObbOffenseSupportProfile("BlockDamage", 27, 2.5f, 100.0f, 18, 0.32f, new Color(0.62f, 0.67f, 0.72f, 1.0f), new Color(0.86f, 0.69f, 0.34f, 0.85f)),
            new ObbOffenseSupportProfile("Healing", 6, 2.1f, 50.0f, 22, 0.65f, new Color(0.58f, 0.82f, 0.36f, 1.0f), new Color(0.92f, 0.79f, 0.35f, 0.85f)),
            new ObbOffenseSupportProfile("HealingRadius", 3, 15.0f, 20.0f, 36, 0.85f, new Color(0.52f, 0.79f, 0.38f, 1.0f), new Color(0.94f, 0.81f, 0.38f, 0.80f))
        };

        private const int InitialPoolSize = 24;
        private const int MaxPoolSize = 64;
        private const int RingSegments = 28;

        private readonly Queue<PooledSpecialVfxRig> _freePool = new Queue<PooledSpecialVfxRig>(InitialPoolSize);
        private readonly List<PooledSpecialVfxRig> _activeRigs = new List<PooledSpecialVfxRig>(InitialPoolSize);
        private readonly Dictionary<string, ObbOffenseSupportProfile> _profileMap = new Dictionary<string, ObbOffenseSupportProfile>(8);
        private Transform _poolContainer;
        private Material _sharedLineMaterial;
        private uint _isolatedRngState = 0x9E3779B9u;
        private bool _initialized;

        public string ModuleName => "Pod_IIIB_SpecialVfxOffenseAndSupport_Seat36A";

        public void InitializeReadOnly()
        {
            if (_initialized) return;
            _initialized = true;
            _profileMap.Clear();
            for (int i = 0; i < Profiles.Length; i++) _profileMap[Profiles[i].TriggerKey] = Profiles[i];

            EnsurePoolInfrastructure();
            FwwEkol2VisualDispatch.OnSpecialTriggered -= OnSpecialDispatched;
            FwwEkol2VisualDispatch.OnSpecialTriggered += OnSpecialDispatched;
        }

        private void Awake() { InitializeReadOnly(); }
        private void OnEnable() { InitializeReadOnly(); }

        private void OnDisable()
        {
            FwwEkol2VisualDispatch.OnSpecialTriggered -= OnSpecialDispatched;
            _initialized = false;
        }

        public static Color SanitizeZeroPurple(Color c)
        {
            float maxWarm = Mathf.Max(c.r, c.g);
            if (c.b > maxWarm * 0.85f && !(c.r > 0.50f && c.g > 0.55f)) c.b = maxWarm * 0.85f;
            return c;
        }

        private void EnsurePoolInfrastructure()
        {
            if (_poolContainer == null)
            {
                GameObject holder = new GameObject("FWW_PodIIIB_OffenseSupportPool");
                holder.transform.parent = transform;
                holder.transform.localPosition = Vector3.zero;
                _poolContainer = holder.transform;
            }
            if (_sharedLineMaterial == null)
            {
                Shader sh = Shader.Find("Particles/Additive") ?? Shader.Find("Sprites/Default") ?? Shader.Find("Diffuse");
                if (sh != null) _sharedLineMaterial = new Material(sh);
            }
            while (_freePool.Count + _activeRigs.Count < InitialPoolSize)
            {
                _freePool.Enqueue(CreatePooledRig(_freePool.Count + _activeRigs.Count));
            }
        }

        private PooledSpecialVfxRig CreatePooledRig(int index)
        {
            GameObject go = new GameObject("OffenseSupportVfx_" + index);
            go.transform.parent = _poolContainer;
            go.transform.localPosition = Vector3.zero;

            ParticleSystem ps = go.AddComponent<ParticleSystem>();
            ps.playOnAwake = false;
            ps.loop = false;
            ps.enableEmission = false;
            ps.simulationSpace = ParticleSystemSimulationSpace.World;
            ps.maxParticles = 64;
            ps.Stop();

            LineRenderer lr = go.AddComponent<LineRenderer>();
            lr.useWorldSpace = true;
            lr.SetVertexCount(0);
            lr.SetWidth(0.18f, 0.04f);
            if (_sharedLineMaterial != null) lr.material = _sharedLineMaterial;
            lr.enabled = false;

            go.SetActive(false);
            return new PooledSpecialVfxRig { Root = go, Particles = ps, Ribbon = lr };
        }

        private void OnSpecialDispatched(string specialName, Transform target)
        {
            if (string.IsNullOrEmpty(specialName) || target == null) return;
            ObbOffenseSupportProfile profile;
            if (!_profileMap.TryGetValue(specialName, out profile)) return;

            PooledSpecialVfxRig rig = RentRig();
            if (rig == null) return;

            float now = Time.realtimeSinceStartup;
            Vector3 origin = target.position + new Vector3(0f, 1.15f, 0f);

            rig.ActiveKey = profile.TriggerKey;
            rig.FollowTarget = target;
            rig.SpawnWorldPos = origin;
            rig.StartRealtime = now;
            rig.EndRealtime = now + profile.DurationSec;
            rig.BaseRadius = profile.DefaultRadiusMeters;
            rig.StartCol = profile.PrimaryColor;
            rig.EndCol = profile.SecondaryColor;

            rig.Root.transform.position = origin;
            rig.Root.SetActive(true);
            rig.Particles.Clear();

            EmitStyledParticles(rig, profile, origin);
            ConfigureInitialRibbon(rig, profile, origin, 0f);
            _activeRigs.Add(rig);
        }

        private PooledSpecialVfxRig RentRig()
        {
            if (_freePool.Count > 0) return _freePool.Dequeue();
            if (_activeRigs.Count < MaxPoolSize) return CreatePooledRig(_activeRigs.Count);
            PooledSpecialVfxRig oldest = _activeRigs[0];
            _activeRigs.RemoveAt(0);
            oldest.Particles.Clear();
            oldest.Ribbon.enabled = false;
            return oldest;
        }

        private void EmitStyledParticles(PooledSpecialVfxRig rig, ObbOffenseSupportProfile profile, Vector3 origin)
        {
            Color32 cPrimary = profile.PrimaryColor;
            Color32 cSecondary = profile.SecondaryColor;

            for (int i = 0; i < profile.BurstCount; i++)
            {
                float angle = NextRange(0f, Mathf.PI * 2f);
                float radial = NextRange(0.25f, 1.0f);
                Vector3 vel;
                Vector3 pos = origin;
                float size = NextRange(0.16f, 0.38f);
                float life = profile.DurationSec * NextRange(0.65f, 1.0f);

                if (profile.TriggerKey == "HealingRadius")
                {
                    float r = Mathf.Sqrt(NextUnitFloat()) * profile.DefaultRadiusMeters;
                    pos = new Vector3(origin.x + Mathf.Cos(angle) * r, origin.y - 0.8f, origin.z + Mathf.Sin(angle) * r);
                    vel = new Vector3(0f, NextRange(2.2f, 4.4f), 0f);
                }
                else if (profile.TriggerKey == "Healing")
                {
                    pos = origin + new Vector3(Mathf.Cos(angle) * 0.9f, NextRange(-0.6f, 0.4f), Mathf.Sin(angle) * 0.9f);
                    vel = new Vector3(-Mathf.Sin(angle) * 1.4f, NextRange(2.8f, 4.8f), Mathf.Cos(angle) * 1.4f);
                }
                else if (profile.TriggerKey == "BlockDamage")
                {
                    pos = origin + new Vector3(Mathf.Cos(angle) * 1.1f, NextRange(-0.2f, 0.6f), Mathf.Sin(angle) * 1.1f);
                    vel = new Vector3(Mathf.Cos(angle) * 5.2f * radial, NextRange(0.5f, 2.4f), Mathf.Sin(angle) * 5.2f * radial);
                }
                else if (profile.TriggerKey == "RageDamage")
                {
                    vel = new Vector3(Mathf.Cos(angle) * 4.5f * radial, NextRange(3.5f, 7.2f), Mathf.Sin(angle) * 4.5f * radial);
                    size *= 1.25f;
                }
                else
                {
                    float speed = profile.TriggerKey == "Crit" ? 8.5f : 6.0f;
                    vel = new Vector3(Mathf.Cos(angle) * speed * radial, NextRange(1.5f, 5.5f), Mathf.Sin(angle) * speed * radial);
                }

                rig.Particles.Emit(pos, vel, size, life, (i & 1) == 0 ? cPrimary : cSecondary);
            }
        }

        private static void ConfigureInitialRibbon(PooledSpecialVfxRig rig, ObbOffenseSupportProfile profile, Vector3 center, float tNorm)
        {
            LineRenderer lr = rig.Ribbon;
            lr.enabled = true;
            float fade = 1.0f - tNorm;
            lr.SetColors(
                new Color(rig.StartCol.r, rig.StartCol.g, rig.StartCol.b, fade),
                new Color(rig.EndCol.r, rig.EndCol.g, rig.EndCol.b, fade * 0.65f));

            if (profile.TriggerKey == "Crit" || profile.TriggerKey == "HitDamage")
            {
                lr.SetVertexCount(9);
                lr.SetWidth(0.28f * fade, 0.04f);
                float sweep = rig.BaseRadius * (0.65f + 0.55f * tNorm);
                for (int i = 0; i < 9; i++)
                {
                    float u = (i / 8.0f) * 2.0f - 1.0f;
                    Vector3 p = center + new Vector3(u * sweep, (1.0f - u * u) * 0.85f, u * sweep * (profile.TriggerKey == "Crit" ? -0.65f : 0.45f));
                    lr.SetPosition(i, p);
                }
            }
            else if (profile.TriggerKey == "BlockDamage")
            {
                lr.SetVertexCount(7);
                lr.SetWidth(0.22f * fade, 0.12f * fade);
                float r = rig.BaseRadius * (0.75f + 0.25f * tNorm);
                for (int i = 0; i < 7; i++)
                {
                    float a = (-0.65f + (i / 6.0f) * 1.30f) * Mathf.PI;
                    lr.SetPosition(i, center + new Vector3(Mathf.Cos(a) * r, 0.25f * Mathf.Sin(i), Mathf.Sin(a) * r));
                }
            }
            else
            {
                int count = RingSegments + 1;
                lr.SetVertexCount(count);
                lr.SetWidth(0.24f * fade, 0.16f * fade);
                float r = profile.TriggerKey == "HealingRadius"
                    ? Mathf.Lerp(1.5f, rig.BaseRadius, Mathf.Sqrt(tNorm))
                    : rig.BaseRadius * (0.5f + 0.7f * tNorm);
                float yOff = profile.TriggerKey == "Healing" ? (tNorm * 1.8f - 0.5f) : -0.75f;

                for (int i = 0; i < count; i++)
                {
                    float a = (i / (float)RingSegments) * Mathf.PI * 2.0f;
                    float lift = profile.TriggerKey == "RageDamage" ? Mathf.Sin(a * 3f + tNorm * 8f) * 0.35f : 0f;
                    lr.SetPosition(i, center + new Vector3(Mathf.Cos(a) * r, yOff + lift, Mathf.Sin(a) * r));
                }
            }
        }

        private void LateUpdate()
        {
            if (!_initialized || _activeRigs.Count == 0) return;
            float now = Time.realtimeSinceStartup;

            for (int i = _activeRigs.Count - 1; i >= 0; i--)
            {
                PooledSpecialVfxRig rig = _activeRigs[i];
                if (now >= rig.EndRealtime)
                {
                    rig.Ribbon.enabled = false;
                    rig.Particles.Clear();
                    rig.Root.SetActive(false);
                    rig.FollowTarget = null;
                    _activeRigs.RemoveAt(i);
                    _freePool.Enqueue(rig);
                    continue;
                }

                if (rig.FollowTarget != null) rig.SpawnWorldPos = rig.FollowTarget.position + new Vector3(0f, 1.15f, 0f);
                ObbOffenseSupportProfile profile;
                if (_profileMap.TryGetValue(rig.ActiveKey, out profile))
                {
                    float tNorm = Mathf.Clamp01((now - rig.StartRealtime) / Mathf.Max(0.05f, rig.EndRealtime - rig.StartRealtime));
                    ConfigureInitialRibbon(rig, profile, rig.SpawnWorldPos, tNorm);
                }
            }
        }

        private float NextUnitFloat()
        {
            uint x = _isolatedRngState; x ^= x << 13; x ^= x >> 17; x ^= x << 5; _isolatedRngState = x;
            return (x & 0xFFFFFFu) / 16777216.0f;
        }

        private float NextRange(float min, float max) => min + (max - min) * NextUnitFloat();
    }
}
