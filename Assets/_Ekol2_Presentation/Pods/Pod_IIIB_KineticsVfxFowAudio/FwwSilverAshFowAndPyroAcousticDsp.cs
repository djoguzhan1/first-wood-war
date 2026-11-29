using System;
using System.Collections.Generic;
using System.Reflection;
using UnityEngine;
using FirstWoodWar.Ekol2.Contracts;
#if UNITY_6000_0_OR_NEWER
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.Universal;
#endif

namespace FirstWoodWar.Ekol2.Pods.KineticsVfxAudio
{
    /// <summary>
    /// ORGAN III-B (Koltuk 37) — OBB 35 Savaş Haritası Sınırlarına Oturan Çift Tamponlu GPU Savaş Sisi
    /// (_FwwSilverAshFowTex, FOWScan + FOWUnit lastUpdate + 3.0f gecikmesi, Unity 6 URP RenderGraph uyumlu) ve
    /// AudioClip.Create Piro-Akustik DSP Sentezi (Yanık Sedir Formantı, saw_mill_1 Bronz Kazan Buharı, -X Trebuchet Bas Darbesi).
    /// </summary>
    [FirstWoodWar.Ekol2.Contracts.Ekol2Module("Pod_IIIB", 37, 53)]
    public sealed class FwwSilverAshFowAndPyroAcousticDsp : MonoBehaviour, IEkol2PresentationModule
    {
        public const string GlobalFowTexProperty = "_FwwSilverAshFowTex";
        public const string GlobalFowBoundsProperty = "_FwwSilverAshFowWorldBounds";
        public const float FowHideDelaySeconds = 3.0f;
        public const int FowGridResolution = 128;
        public const int DspSampleRate = 22050;

        public readonly struct FwwObbMapEnvelope
        {
            public readonly string MapKey, LevelFile;
            public readonly int BuildIndex;
            public readonly float MinX, MinZ, MaxX, MaxZ;
            public FwwObbMapEnvelope(string k, string l, int idx, float x0, float z0, float x1, float z1)
            { MapKey = k; LevelFile = l; BuildIndex = idx; MinX = x0; MinZ = z0; MaxX = x1; MaxZ = z1; }
        }

        // OBB_35_MAPS_EXACT_ENTITIES_GROUND_TRUTH.json 35 gerçek sahne sınırı ([13]=map6, [14]=map5, [43]=map35)
        private static readonly FwwObbMapEnvelope[] Obb35MapBounds = new FwwObbMapEnvelope[]
        {
            new FwwObbMapEnvelope("map1", "level8", 9, -204.71f, -185.86f, 263.61f, 173.55f), new FwwObbMapEnvelope("map2", "level9", 10, -207.61f, -151.74f, 248.78f, 164.68f),
            new FwwObbMapEnvelope("map3", "level10", 11, -107.21f, -176.07f, 251.47f, 174.05f), new FwwObbMapEnvelope("map4", "level11", 12, -141.77f, -259.76f, 270.75f, 248.38f),
            new FwwObbMapEnvelope("map6", "level12", 13, -240.66f, -213.48f, 285.47f, 206.66f), new FwwObbMapEnvelope("map5", "level13", 14, -236.83f, -211.28f, 272.17f, 191.73f),
            new FwwObbMapEnvelope("map7", "level14", 15, -289.93f, -247.43f, 292.08f, 207.04f), new FwwObbMapEnvelope("map8", "level15", 16, -220.08f, -185.19f, 283.15f, 252.84f),
            new FwwObbMapEnvelope("map9", "level16", 17, -166.47f, -216.92f, 359.77f, 207.94f), new FwwObbMapEnvelope("map10", "level17", 18, -233.79f, -220.69f, 284.72f, 198.31f),
            new FwwObbMapEnvelope("map11", "level18", 19, -222.77f, -204.55f, 303.07f, 221.18f), new FwwObbMapEnvelope("map12", "level19", 20, -242.18f, -225.75f, 310.33f, 221.27f),
            new FwwObbMapEnvelope("map13", "level20", 21, -247.04f, -224.23f, 368.21f, 227.91f), new FwwObbMapEnvelope("map14", "level21", 22, -218.20f, -225.09f, 311.85f, 227.54f),
            new FwwObbMapEnvelope("map15", "level22", 23, -192.94f, -227.62f, 304.39f, 216.04f), new FwwObbMapEnvelope("map16", "level23", 24, -285.50f, -460.27f, 334.02f, 278.75f),
            new FwwObbMapEnvelope("map17", "level24", 25, -281.91f, -430.03f, 326.64f, 460.73f), new FwwObbMapEnvelope("map18", "level25", 26, -472.12f, -420.32f, 371.39f, 208.76f),
            new FwwObbMapEnvelope("map19", "level26", 27, -431.96f, -417.02f, 311.85f, 208.76f), new FwwObbMapEnvelope("map20", "level27", 28, -437.22f, -418.11f, 510.68f, 218.72f),
            new FwwObbMapEnvelope("map21", "level28", 29, -395.60f, -346.81f, 339.36f, 251.55f), new FwwObbMapEnvelope("map22", "level29", 30, -517.67f, -303.73f, 354.32f, 241.99f),
            new FwwObbMapEnvelope("map23", "level30", 31, -371.90f, -303.08f, 325.40f, 248.82f), new FwwObbMapEnvelope("map24", "level31", 32, -295.65f, -249.87f, 332.32f, 355.74f),
            new FwwObbMapEnvelope("map25", "level32", 33, -397.93f, -399.47f, 448.60f, 374.69f), new FwwObbMapEnvelope("map26", "level33", 34, -411.67f, -431.38f, 381.02f, 198.87f),
            new FwwObbMapEnvelope("map27", "level34", 35, -333.64f, -408.60f, 331.71f, 322.11f), new FwwObbMapEnvelope("map28", "level35", 36, -301.55f, -238.59f, 325.40f, 394.31f),
            new FwwObbMapEnvelope("map29", "level36", 37, -283.84f, -229.33f, 328.95f, 395.02f), new FwwObbMapEnvelope("map30", "level37", 38, -283.84f, -231.43f, 443.49f, 415.68f),
            new FwwObbMapEnvelope("map31", "level38", 39, -312.90f, -257.43f, 336.34f, 476.18f), new FwwObbMapEnvelope("map32", "level39", 40, -511.13f, -233.05f, 328.95f, 459.98f),
            new FwwObbMapEnvelope("map33", "level40", 41, -355.50f, -252.09f, 481.00f, 275.74f), new FwwObbMapEnvelope("map34", "level41", 42, -458.43f, -485.40f, 346.95f, 215.50f),
            new FwwObbMapEnvelope("map35", "level42", 43, -338.21f, -269.30f, 470.27f, 353.39f)
        };

        private static readonly FwwObbMapEnvelope GlobalFallback =
            new FwwObbMapEnvelope("global35", "all", -1, -517.67f, -485.40f, 510.68f, 476.18f);

        private RenderTexture _fowFrontRt, _fowBackRt;
        private Texture2D _fowStagingTex;
        private Color32[] _fowPixels;
        private bool _pingPongFlip;
        private FwwObbMapEnvelope _activeEnvelope;

        private FieldInfo _fowLastUpdateField, _fowIsEnemyField, _fowHiddenField, _trebuchetReadyField;
        private AudioClip _charredCedarImpactClip, _sawmillBronzeBoilerClip, _trebuchetDiamondBassClip;
        private AudioSource _combatOneShotSource;
        private readonly Dictionary<int, AudioSource> _sawmillBoilerSources = new Dictionary<int, AudioSource>(8);
        private readonly Dictionary<int, bool> _trebuchetWasReady = new Dictionary<int, bool>(4);
        private float _nextFowStepRealtime, _nextSceneBindRealtime;
        private uint _dspNoiseSeed = 0x7F4A7C15u;
        private bool _initialized;

        public string ModuleName => "Pod_IIIB_SilverAshFowAndPyroAcousticDsp_Seat37";
        public RenderTexture ActiveSilverAshFowTexture => _pingPongFlip ? _fowBackRt : _fowFrontRt;

        public void InitializeReadOnly()
        {
            if (_initialized) return;
            _initialized = true;
            _fowLastUpdateField = typeof(FOWUnit).GetField("lastUpdate", BindingFlags.Instance | BindingFlags.NonPublic);
            _fowIsEnemyField = typeof(FOWUnit).GetField("isEnemy", BindingFlags.Instance | BindingFlags.NonPublic);
            _fowHiddenField = typeof(FOWUnit).GetField("hidden", BindingFlags.Instance | BindingFlags.NonPublic);
            _trebuchetReadyField = typeof(Trebuchet).GetField("ready", BindingFlags.Instance | BindingFlags.NonPublic);

            _activeEnvelope = ResolveCurrentMapEnvelope();
            InitializeDoubleBufferedFowTextures();
            SynthesizePyroAcousticClips();

            FwwEkol2VisualDispatch.OnSpecialTriggered -= HandleCombatAcousticTrigger;
            FwwEkol2VisualDispatch.OnSpecialTriggered += HandleCombatAcousticTrigger;
        }

        private void Awake() { InitializeReadOnly(); }
        private void OnEnable() { InitializeReadOnly(); }

        private void OnDisable()
        {
            FwwEkol2VisualDispatch.OnSpecialTriggered -= HandleCombatAcousticTrigger;
            _initialized = false;
        }

        private void OnDestroy()
        {
            if (_fowFrontRt != null) { _fowFrontRt.Release(); UnityEngine.Object.Destroy(_fowFrontRt); }
            if (_fowBackRt != null) { _fowBackRt.Release(); UnityEngine.Object.Destroy(_fowBackRt); }
            if (_fowStagingTex != null) UnityEngine.Object.Destroy(_fowStagingTex);
        }

        public static FwwObbMapEnvelope ResolveCurrentMapEnvelope()
        {
            int buildIdx = Application.loadedLevel;
            string lvlName = Application.loadedLevelName ?? string.Empty;
            for (int i = 0; i < Obb35MapBounds.Length; i++)
            {
                FwwObbMapEnvelope e = Obb35MapBounds[i];
                if (e.BuildIndex == buildIdx || e.MapKey == lvlName || e.LevelFile == lvlName) return e;
            }
            return GlobalFallback;
        }

        private void InitializeDoubleBufferedFowTextures()
        {
            if (_fowStagingTex == null)
            {
                _fowStagingTex = new Texture2D(FowGridResolution, FowGridResolution, TextureFormat.ARGB32, false)
                { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
                _fowPixels = new Color32[FowGridResolution * FowGridResolution];
            }
            if (_fowFrontRt == null) _fowFrontRt = CreateFowRt();
            if (_fowBackRt == null) _fowBackRt = CreateFowRt();
            PublishFowGlobals(_fowFrontRt);
        }

        private static RenderTexture CreateFowRt()
        {
            RenderTexture rt = new RenderTexture(FowGridResolution, FowGridResolution, 0, RenderTextureFormat.ARGB32)
            { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            rt.Create();
            return rt;
        }

        private void PublishFowGlobals(RenderTexture currentRt)
        {
            Shader.SetGlobalTexture(GlobalFowTexProperty, currentRt);
            Shader.SetGlobalVector(GlobalFowBoundsProperty, new Vector4(
                _activeEnvelope.MinX, _activeEnvelope.MinZ,
                Mathf.Max(1f, _activeEnvelope.MaxX - _activeEnvelope.MinX),
                Mathf.Max(1f, _activeEnvelope.MaxZ - _activeEnvelope.MinZ)));
        }

        private void SynthesizePyroAcousticClips()
        {
            if (_combatOneShotSource == null)
            {
                _combatOneShotSource = gameObject.AddComponent<AudioSource>();
                _combatOneShotSource.playOnAwake = false; _combatOneShotSource.loop = false; _combatOneShotSource.volume = 0.72f;
            }

            int impN = (int)(DspSampleRate * 0.22f);
            float[] impPcm = new float[impN];
            for (int i = 0; i < impN; i++)
            {
                float t = i / (float)DspSampleRate, env = Mathf.Exp(-t * 26f), clk = Mathf.Exp(-t * 95f);
                float modal = 0.58f * Mathf.Sin(2f * Mathf.PI * 185f * t) + 0.30f * Mathf.Sin(2f * Mathf.PI * 470f * t)
                            + 0.18f * Mathf.Sin(2f * Mathf.PI * 1120f * t) * clk;
                impPcm[i] = Mathf.Clamp((modal + NextSignedNoise() * 0.22f * clk) * env, -0.95f, 0.95f);
            }
            _charredCedarImpactClip = CreateCompatibleAudioClip("FWW_CharredCedarImpact", impPcm, false);

            int stmN = DspSampleRate * 2;
            float[] stmPcm = new float[stmN];
            float bp1 = 0f, bp2 = 0f;
            for (int i = 0; i < stmN; i++)
            {
                float t = i / (float)DspSampleRate;
                bp1 += 0.36f * (NextSignedNoise() - bp1 - 0.32f * bp2);
                bp2 += 0.36f * bp1;
                float chug = 0.55f + 0.45f * Mathf.Sin(2f * Mathf.PI * 2.5f * t);
                float fade = Mathf.Sin(Mathf.Clamp01(Mathf.Min(t, 2f - t) * 8f) * Mathf.PI * 0.5f);
                stmPcm[i] = Mathf.Clamp((bp1 * 0.42f * chug + 0.16f * Mathf.Sin(2f * Mathf.PI * 68f * t)) * fade, -0.85f, 0.85f);
            }
            _sawmillBronzeBoilerClip = CreateCompatibleAudioClip("FWW_SawmillBronzeSteam", stmPcm, true);

            int trbN = (int)(DspSampleRate * 0.55f);
            float[] trbPcm = new float[trbN];
            float ph = 0f;
            for (int i = 0; i < trbN; i++)
            {
                float t = i / (float)DspSampleRate;
                ph += (2f * Mathf.PI * (34f + 58f * Mathf.Exp(-t * 11.5f))) / DspSampleRate;
                float ring = 0.24f * Mathf.Sin(2f * Mathf.PI * 1420f * t) * Mathf.Exp(-t * 28f);
                trbPcm[i] = Mathf.Clamp(Mathf.Sin(ph) * Mathf.Exp(-t * 5.8f) * 0.82f + ring, -0.98f, 0.98f);
            }
            _trebuchetDiamondBassClip = CreateCompatibleAudioClip("FWW_TrebuchetMinusXBass", trbPcm, false);
        }

        private static AudioClip CreateCompatibleAudioClip(string clipName, float[] samples, bool is3D)
        {
#if UNITY_6000_0_OR_NEWER
            AudioClip clip = AudioClip.Create(clipName, samples.Length, 1, DspSampleRate, false);
#else
            AudioClip clip = AudioClip.Create(clipName, samples.Length, 1, DspSampleRate, is3D, false);
#endif
            clip.SetData(samples, 0);
            return clip;
        }

        private void HandleCombatAcousticTrigger(string specialName, Transform target)
        {
            if (_combatOneShotSource == null || _charredCedarImpactClip == null) return;
            _combatOneShotSource.pitch = specialName == "Crit" ? 0.92f : 1.04f;
            _combatOneShotSource.PlayOneShot(_charredCedarImpactClip, specialName == "Crit" ? 0.90f : 0.65f);
        }

        private void LateUpdate()
        {
            if (!_initialized) InitializeReadOnly();
            float now = Time.realtimeSinceStartup;
            if (now >= _nextFowStepRealtime) { _nextFowStepRealtime = now + 0.10f; StepSilverAshFowRaster(); }
            if (now >= _nextSceneBindRealtime)
            {
                _nextSceneBindRealtime = now + 0.50f;
                _activeEnvelope = ResolveCurrentMapEnvelope();
                BindSawmillBoilersAndTrebuchets();
            }
        }

        private void StepSilverAshFowRaster()
        {
            for (int i = 0; i < _fowPixels.Length; i++)
            {
                byte d = _fowPixels[i].r > 96 ? (byte)(_fowPixels[i].r - 14) : (byte)89;
                _fowPixels[i] = new Color32(d, d, (byte)Mathf.Min(255, d + 10), 255);
            }

            if (!FOW.isEnabled)
            {
                for (int i = 0; i < _fowPixels.Length; i++) _fowPixels[i] = new Color32(255, 255, 255, 255);
            }
            else
            {
                float simTime = Time.time;
                FOWScan[] scans = UnityEngine.Object.FindObjectsOfType<FOWScan>();
                for (int i = 0; i < scans.Length; i++)
                {
                    if (scans[i] != null && scans[i].fowUnit != null)
                        StampFowCircle(scans[i].fowUnit.transform.position, Mathf.Max(6f, scans[i].fowUnit.range), 1.0f);
                }

                FOWUnit[] units = UnityEngine.Object.FindObjectsOfType<FOWUnit>();
                for (int i = 0; i < units.Length; i++)
                {
                    FOWUnit u = units[i];
                    if (u == null) continue;
                    bool isEnemy = _fowIsEnemyField != null && (bool)_fowIsEnemyField.GetValue(u);
                    bool hidden = _fowHiddenField != null && (bool)_fowHiddenField.GetValue(u);
                    if (!isEnemy) StampFowCircle(u.transform.position, Mathf.Max(6f, u.range), 1.0f);
                    else if (!hidden && _fowLastUpdateField != null)
                    {
                        float remain = ((float)_fowLastUpdateField.GetValue(u) + FowHideDelaySeconds) - simTime;
                        if (remain > 0f) StampFowCircle(u.transform.position, Mathf.Max(4f, u.range * 0.5f), Mathf.Clamp01(remain / FowHideDelaySeconds));
                    }
                }
            }

            _fowStagingTex.SetPixels32(_fowPixels);
            _fowStagingTex.Apply(false);
            RenderTexture dst = _pingPongFlip ? _fowFrontRt : _fowBackRt;
            Graphics.Blit(_fowStagingTex, dst);
            _pingPongFlip = !_pingPongFlip;
            PublishFowGlobals(dst);
        }

        private void StampFowCircle(Vector3 worldPos, float radiusMeters, float visibility)
        {
            float spanX = Mathf.Max(1f, _activeEnvelope.MaxX - _activeEnvelope.MinX);
            float spanZ = Mathf.Max(1f, _activeEnvelope.MaxZ - _activeEnvelope.MinZ);
            int cx = Mathf.Clamp(Mathf.RoundToInt(((worldPos.x - _activeEnvelope.MinX) / spanX) * (FowGridResolution - 1)), 0, FowGridResolution - 1);
            int cz = Mathf.Clamp(Mathf.RoundToInt(((worldPos.z - _activeEnvelope.MinZ) / spanZ) * (FowGridResolution - 1)), 0, FowGridResolution - 1);
            int rx = Mathf.Max(2, Mathf.RoundToInt((radiusMeters / spanX) * FowGridResolution));
            int rz = Mathf.Max(2, Mathf.RoundToInt((radiusMeters / spanZ) * FowGridResolution));
            byte targetVal = (byte)Mathf.Clamp(Mathf.RoundToInt(Mathf.Lerp(89f, 255f, visibility)), 89, 255);

            for (int z = Mathf.Max(0, cz - rz); z <= Mathf.Min(FowGridResolution - 1, cz + rz); z++)
            {
                float dz = (z - cz) / (float)rz;
                for (int x = Mathf.Max(0, cx - rx); x <= Mathf.Min(FowGridResolution - 1, cx + rx); x++)
                {
                    float dx = (x - cx) / (float)rx, d2 = dx * dx + dz * dz;
                    if (d2 > 1.0f) continue;
                    byte soft = (byte)Mathf.Lerp(targetVal, 89f, d2 * d2);
                    int idx = z * FowGridResolution + x;
                    if (soft > _fowPixels[idx].r) _fowPixels[idx] = new Color32(soft, soft, soft, 255);
                }
            }
        }

        private void BindSawmillBoilersAndTrebuchets()
        {
            VillageMain[] villages = UnityEngine.Object.FindObjectsOfType<VillageMain>();
            for (int i = 0; i < villages.Length; i++)
            {
                VillageMain v = villages[i];
                if (v == null || v.type != VillageType.Village || _sawmillBoilerSources.ContainsKey(v.GetInstanceID())) continue;
                AudioSource src = v.gameObject.GetComponent<AudioSource>() ?? v.gameObject.AddComponent<AudioSource>();
                src.clip = _sawmillBronzeBoilerClip; src.loop = true; src.volume = 0.28f;
                src.minDistance = 8.0f; src.maxDistance = 55.0f; src.Play();
                _sawmillBoilerSources[v.GetInstanceID()] = src;
            }

            Trebuchet[] trebs = UnityEngine.Object.FindObjectsOfType<Trebuchet>();
            for (int i = 0; i < trebs.Length; i++)
            {
                Trebuchet tr = trebs[i];
                if (tr == null || _trebuchetReadyField == null) continue;
                int id = tr.GetInstanceID();
                bool isReady = (bool)_trebuchetReadyField.GetValue(tr);
                bool prevReady;
                if (_trebuchetWasReady.TryGetValue(id, out prevReady) && prevReady && !isReady && _trebuchetDiamondBassClip != null)
                {
                    AudioSource.PlayClipAtPoint(_trebuchetDiamondBassClip, tr.transform.position - tr.transform.right * 2.5f, 0.92f);
                }
                _trebuchetWasReady[id] = isReady;
            }
        }

#if UNITY_6000_0_OR_NEWER
        public sealed class SilverAshFowRenderGraphUploadPass : ScriptableRenderPass
        {
            private sealed class PassData { public Texture FowGpuTexture; public Vector4 WorldBounds; }
            private readonly FwwSilverAshFowAndPyroAcousticDsp _owner;
            public SilverAshFowRenderGraphUploadPass(FwwSilverAshFowAndPyroAcousticDsp owner)
            { _owner = owner; renderPassEvent = RenderPassEvent.BeforeRenderingOpaques; }

            public override void RecordRenderGraph(RenderGraph renderGraph, ContextContainer frameData)
            {
                if (_owner == null || _owner.ActiveSilverAshFowTexture == null) return;
                UniversalResourceData resourceData = frameData.Get<UniversalResourceData>();
                if (resourceData.isActiveTargetBackBuffer) return;
                using (var builder = renderGraph.AddRasterRenderPass<PassData>("FWW_PodIIIB_SilverAshFowSync", out var data))
                {
                    data.FowGpuTexture = _owner.ActiveSilverAshFowTexture;
                    data.WorldBounds = new Vector4(_owner._activeEnvelope.MinX, _owner._activeEnvelope.MinZ,
                        Mathf.Max(1f, _owner._activeEnvelope.MaxX - _owner._activeEnvelope.MinX),
                        Mathf.Max(1f, _owner._activeEnvelope.MaxZ - _owner._activeEnvelope.MinZ));
                    builder.SetRenderAttachment(resourceData.activeColorTexture, 0, AccessFlags.ReadWrite);
                    builder.AllowGlobalStateModification(true);
                    builder.SetRenderFunc((PassData d, RasterGraphContext ctx) =>
                    {
                        ctx.cmd.SetGlobalTexture(GlobalFowTexProperty, d.FowGpuTexture);
                        ctx.cmd.SetGlobalVector(GlobalFowBoundsProperty, d.WorldBounds);
                    });
                }
            }
        }
#endif

        private float NextSignedNoise()
        {
            uint x = _dspNoiseSeed; x ^= x << 13; x ^= x >> 17; x ^= x << 5; _dspNoiseSeed = x;
            return ((x & 0xFFFFu) / 32767.5f) - 1.0f;
        }
    }
}
