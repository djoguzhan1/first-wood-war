using System;
using FirstWoodWar.Ekol2.Contracts;
using UnityEngine;

namespace FirstWoodWar.Ekol2.Pods.UrushiUi
{
    /// <summary>
    /// KOLTUK 40 — Bronz Tutulma Halkalı Usturlap 200f Düz Koridor Minimap ve Sahte Seçim Halkası Temizleyici.
    /// Orijinal Minimap.cs 16 derinlik katmanını ve 200f düz koridor ortografik projeksiyonunu (%0 elmas döndürme:
    /// 45 derece izometrik/elmas döndürme kesinlikle yasak, Yaw = 0.0f kilitli) korur ve sahnedeki
    /// sahte selection_ring halkalarını ayıklar.
    /// </summary>
    [FirstWoodWar.Ekol2.Contracts.Ekol2Module("Pod_IIIC", 40, 62)]
    public sealed class FwwBronzeAstrolabe200fCorridorMinimap : MonoBehaviour, IEkol2PresentationModule
    {
        public const float StraightCorridorOrthoSize = 200.0f;
        public const float LockedCorridorYawDegrees = 0.0f; // 45 derece AoE elmas döndürmesi kesinlikle yasak!
        public const int TotalCorridorDepthLayers = 16;
        public const int AstrolabeTextureSize = 256;

        // Orijinal Minimap.cs 16 katmanlı derinlik hiyerarşisi (0..15 koridor katmanları + 120..121 üst çubuklar)
        public static readonly int[] Canonical16MinimapDepths = new int[TotalCorridorDepthLayers]
        {
            0,  // [0]  Minimap.roadsDepth (0)
            1,  // [1]  Minimap.roadsColoredDepth (1)
            2,  // [2]  Minimap.pointsDepth (2)
            3,  // [3]  Astrolabe Obsidian Backplate Depth (3)
            4,  // [4]  Minimap.switchersDepth (4)
            5,  // [5]  Minimap.switchersCheckedDepth (5)
            6,  // [6]  Minimap.castlesDepth & Minimap.villagesDepth (6)
            7,  // [7]  Minimap.pointsIconDepth (7)
            8,  // [8]  Minimap.pointsProgressDepth (8)
            9,  // [9]  Minimap.towersDepth (9)
            10, // [10] Minimap.buildingPlacesDepth (10)
            11, // [11] Astrolabe Bronze Outer Eclipse Ring (11)
            12, // [12] Astrolabe Vernier Azimuth Ring (12)
            13, // [13] 200f Corridor Reticle & Horizon Line (13)
            14, // [14] Minimap.unitsArrowsDepth (14)
            15  // [15] Minimap.unitsDepth (15) — ayrıca HUD Bar: barDepth=120, barScaleDepth=121
        };

        private static readonly string[] ForbiddenSelectionRingTokens = new string[6]
        {
            "selection_ring",
            "selectionring",
            "selection_circle",
            "selectioncircle",
            "aoe_ring",
            "unit_selection_ring"
        };

        private Camera _corridorOrthoCamera;
        private RenderTexture _corridorRenderTexture;
        private Texture2D _bronzeBezelTexture;
        private UITexture _corridorMapFeedWidget;
        private UITexture _outerEclipseRingWidget;
        private UITexture _innerVernierRingWidget;
        private float _eclipsePhaseDegrees;
        private float _sanitizeTimer;

        public string ModuleName => "Pod_IIIC_Seat40_BronzeAstrolabe200fCorridorMinimap";
        public int TotalPurgedSelectionRings { get; private set; }
        public float CurrentAstrolabeRingAngle { get; private set; }

        public void InitializeReadOnly()
        {
            SyncOriginalMinimapDepthConstants();
            EnsureStraight200fOrthographicProjection();
            BuildOrAttachBronzeAstrolabeFrame();
            TotalPurgedSelectionRings += PurgeFakeSelectionRingsInScene();
        }

        private void Start() => InitializeReadOnly();

        private void LateUpdate()
        {
            EnforceZeroDiamondRotationLock();
            UpdateBronzeEclipseRingRotation(Time.deltaTime);

            _sanitizeTimer += Time.deltaTime;
            if (_sanitizeTimer >= 0.35f)
            {
                _sanitizeTimer = 0f;
                TotalPurgedSelectionRings += PurgeFakeSelectionRingsInScene();
            }
        }

        private void OnDestroy()
        {
            if (_corridorRenderTexture != null)
            {
                if (_corridorOrthoCamera != null) _corridorOrthoCamera.targetTexture = null;
                _corridorRenderTexture.Release();
                UnityEngine.Object.Destroy(_corridorRenderTexture);
                _corridorRenderTexture = null;
            }
            if (_bronzeBezelTexture != null)
            {
                UnityEngine.Object.Destroy(_bronzeBezelTexture);
                _bronzeBezelTexture = null;
            }
        }

        public static void SyncOriginalMinimapDepthConstants()
        {
            Minimap.roadsDepth = Canonical16MinimapDepths[0];
            Minimap.roadsColoredDepth = Canonical16MinimapDepths[1];
            Minimap.pointsDepth = Canonical16MinimapDepths[2];
            Minimap.switchersDepth = Canonical16MinimapDepths[4];
            Minimap.switchersCheckedDepth = Canonical16MinimapDepths[5];
            Minimap.castlesDepth = Canonical16MinimapDepths[6];
            Minimap.villagesDepth = Canonical16MinimapDepths[6];
            Minimap.pointsIconDepth = Canonical16MinimapDepths[7];
            Minimap.pointsProgressDepth = Canonical16MinimapDepths[8];
            Minimap.towersDepth = Canonical16MinimapDepths[9];
            Minimap.buildingPlacesDepth = Canonical16MinimapDepths[10];
            Minimap.unitsArrowsDepth = Canonical16MinimapDepths[14];
            Minimap.unitsDepth = Canonical16MinimapDepths[15];
            Minimap.barDepth = 120;
            Minimap.barScaleDepth = 121;
        }

        /// <summary>
        /// Dünya koordinatını 200f düz koridor eksenine (-100f .. +100f) doğrusal izdüşürür;
        /// 45 derece elmas matrisi kesinlikle uygulanmaz.
        /// </summary>
        public static Vector2 ProjectWorldToStraight200fCorridor(Vector3 worldPos, Vector3 castle1Pos, Vector3 castle2Pos)
        {
            Vector2 a = new Vector2(castle1Pos.x, castle1Pos.z);
            Vector2 b = new Vector2(castle2Pos.x, castle2Pos.z);
            Vector2 p = new Vector2(worldPos.x, worldPos.z);
            Vector2 ab = b - a;
            float lenSq = ab.sqrMagnitude;
            if (lenSq < 0.001f)
            {
                return new Vector2(
                    Mathf.Clamp(worldPos.x, -StraightCorridorOrthoSize * 0.5f, StraightCorridorOrthoSize * 0.5f),
                    Mathf.Clamp(worldPos.z, -24f, 24f));
            }

            float len = Mathf.Sqrt(lenSq);
            Vector2 axis = ab / len;
            Vector2 perp = new Vector2(-axis.y, axis.x);
            Vector2 rel = p - a;
            float along01 = Mathf.Clamp01(Vector2.Dot(rel, axis) / len);
            float lateral = Mathf.Clamp(Vector2.Dot(rel, perp) / StraightCorridorOrthoSize, -0.25f, 0.25f);
            return new Vector2((along01 - 0.5f) * StraightCorridorOrthoSize, lateral * StraightCorridorOrthoSize);
        }

        public void EnsureStraight200fOrthographicProjection()
        {
            if (_corridorRenderTexture == null && SystemInfo.supportsRenderTextures)
            {
                _corridorRenderTexture = new RenderTexture(AstrolabeTextureSize, AstrolabeTextureSize, 16);
                _corridorRenderTexture.name = "FwwAstrolabe200fCorridorRT";
                _corridorRenderTexture.hideFlags = HideFlags.DontSave;
                _corridorRenderTexture.isPowerOfTwo = true;
                _corridorRenderTexture.Create();
            }

            if (_corridorOrthoCamera == null)
            {
                Transform existing = transform.Find("FwwCorridor200fOrthoCam");
                GameObject camGo = existing != null ? existing.gameObject : new GameObject("FwwCorridor200fOrthoCam");
                camGo.transform.parent = transform;
                _corridorOrthoCamera = camGo.GetComponent<Camera>();
                if (_corridorOrthoCamera == null) _corridorOrthoCamera = camGo.AddComponent<Camera>();
            }

            _corridorOrthoCamera.orthographic = true;
            _corridorOrthoCamera.orthographicSize = StraightCorridorOrthoSize;
            _corridorOrthoCamera.nearClipPlane = 1.0f;
            _corridorOrthoCamera.farClipPlane = 800.0f;
            _corridorOrthoCamera.clearFlags = CameraClearFlags.SolidColor;
            _corridorOrthoCamera.backgroundColor = new Color(0.055f, 0.043f, 0.035f, 1.0f);
            _corridorOrthoCamera.transform.position = ResolveCorridorCenterTopDown();
            _corridorOrthoCamera.transform.rotation = Quaternion.Euler(90.0f, LockedCorridorYawDegrees, 0.0f);
            if (_corridorRenderTexture != null)
            {
                _corridorOrthoCamera.targetTexture = _corridorRenderTexture;
            }
        }

        public void BuildOrAttachBronzeAstrolabeFrame()
        {
            GameObject hostPanelGo = GameObject.FindWithTag("MinimapLineBarsPanel");
            Transform uiParent = hostPanelGo != null ? hostPanelGo.transform : transform;
            UIPanel panel = uiParent.GetComponent<UIPanel>();
            if (panel == null) panel = NGUITools.FindInParents<UIPanel>(uiParent.gameObject);
            if (panel == null) panel = uiParent.gameObject.AddComponent<UIPanel>();

            if (_bronzeBezelTexture == null)
            {
                _bronzeBezelTexture = SynthesizeBronzeAstrolabeRingTexture(128);
            }

            Shader unlitShader = Shader.Find("Unlit/Transparent Colored");
            if (unlitShader == null) unlitShader = Shader.Find("Unlit/Texture");

            if (_corridorMapFeedWidget == null && _corridorRenderTexture != null)
            {
                _corridorMapFeedWidget = CreateNguiTextureNode(
                    uiParent.gameObject, "AstrolabeCorridorFeed200f",
                    _corridorRenderTexture, unlitShader,
                    Canonical16MinimapDepths[3], new Vector3(200f, 56f, 1f), Color.white);
            }

            if (_outerEclipseRingWidget == null)
            {
                _outerEclipseRingWidget = CreateNguiTextureNode(
                    uiParent.gameObject, "AstrolabeOuterBronzeEclipseRing",
                    _bronzeBezelTexture, unlitShader,
                    Canonical16MinimapDepths[11], new Vector3(88f, 88f, 1f),
                    new Color(0.82f, 0.63f, 0.34f, 0.96f));
            }

            if (_innerVernierRingWidget == null)
            {
                _innerVernierRingWidget = CreateNguiTextureNode(
                    uiParent.gameObject, "AstrolabeInnerVernierRing",
                    _bronzeBezelTexture, unlitShader,
                    Canonical16MinimapDepths[12], new Vector3(68f, 68f, 1f),
                    new Color(0.96f, 0.82f, 0.48f, 0.88f));
            }

            // LinkerCastleIcon koridor mesafesini 200f düz eksenle senkronla
            UnityEngine.Object[] castleIcons = UnityEngine.Object.FindObjectsOfType(typeof(LinkerCastleIcon));
            for (int i = 0; i < castleIcons.Length; i++)
            {
                LinkerCastleIcon icon = castleIcons[i] as LinkerCastleIcon;
                if (icon != null && icon.road != null)
                {
                    icon.road.depth = Minimap.roadsDepth;
                    if (icon.uiPoint != null) icon.uiPoint.depth = Minimap.pointsIconDepth;
                }
            }
        }

        public int PurgeFakeSelectionRingsInScene()
        {
            int purged = 0;
            if (App.gameUnitSelection != null && App.gameUnitSelection.gameObject.activeSelf)
            {
                if (MatchesForbiddenRingName(App.gameUnitSelection.name))
                {
                    App.gameUnitSelection.gameObject.SetActive(value: false);
                    purged++;
                }
            }

            UnityEngine.Object[] units = UnityEngine.Object.FindObjectsOfType(typeof(UnitCommon));
            for (int i = 0; i < units.Length; i++)
            {
                UnitCommon uc = units[i] as UnitCommon;
                if (uc == null) continue;
                Transform root = uc.transform;
                for (int c = root.childCount - 1; c >= 0; c--)
                {
                    Transform child = root.GetChild(c);
                    if (child != null && child.gameObject.activeSelf && MatchesForbiddenRingName(child.name))
                    {
                        Renderer ren = child.renderer;
                        if (ren != null) ren.enabled = false;
                        child.gameObject.SetActive(value: false);
                        purged++;
                    }
                }
            }
            return purged;
        }

        private void EnforceZeroDiamondRotationLock()
        {
            if (_corridorOrthoCamera != null)
            {
                _corridorOrthoCamera.orthographic = true;
                _corridorOrthoCamera.orthographicSize = StraightCorridorOrthoSize;
                _corridorOrthoCamera.transform.rotation = Quaternion.Euler(90.0f, LockedCorridorYawDegrees, 0.0f);
            }
            if (_corridorMapFeedWidget != null)
            {
                _corridorMapFeedWidget.transform.localRotation = Quaternion.identity;
            }
        }

        private void UpdateBronzeEclipseRingRotation(float dt)
        {
            _eclipsePhaseDegrees = Mathf.Repeat(_eclipsePhaseDegrees + dt * 9.0f, 360.0f);
            float camBias = 0f;
            if (App.mainCamera != null)
            {
                camBias = App.mainCamera.transform.position.z * 0.15f;
            }
            CurrentAstrolabeRingAngle = Mathf.Repeat(_eclipsePhaseDegrees + camBias, 360.0f);

            if (_outerEclipseRingWidget != null)
            {
                _outerEclipseRingWidget.transform.localRotation = Quaternion.Euler(0f, 0f, CurrentAstrolabeRingAngle);
            }
            if (_innerVernierRingWidget != null)
            {
                _innerVernierRingWidget.transform.localRotation = Quaternion.Euler(0f, 0f, -CurrentAstrolabeRingAngle * 0.5f);
            }
        }

        private static Vector3 ResolveCorridorCenterTopDown()
        {
            if (Players.castle1 != null && Players.castle2 != null)
            {
                Vector3 mid = (Players.castle1.transform.position + Players.castle2.transform.position) * 0.5f;
                return new Vector3(mid.x, 320.0f, mid.z);
            }
            return new Vector3(0f, 320.0f, 0f);
        }

        private static UITexture CreateNguiTextureNode(
            GameObject parent, string nodeName, Texture tex, Shader shader,
            int depth, Vector3 scale, Color tint)
        {
            Transform existing = parent.transform.Find(nodeName);
            GameObject go = existing != null ? existing.gameObject : NGUITools.AddChild(parent);
            go.name = nodeName;
            UITexture widget = go.GetComponent<UITexture>();
            if (widget == null) widget = go.AddComponent<UITexture>();
            if (shader != null) widget.shader = shader;
            widget.mainTexture = tex;
            widget.depth = depth;
            widget.color = tint;
            widget.transform.localScale = scale;
            return widget;
        }

        private static Texture2D SynthesizeBronzeAstrolabeRingTexture(int size)
        {
            Texture2D tex = new Texture2D(size, size, TextureFormat.ARGB32, mipmap: false);
            tex.name = "FwwBronzeAstrolabeEclipseBezel";
            tex.hideFlags = HideFlags.DontSave;
            tex.wrapMode = TextureWrapMode.Clamp;
            tex.filterMode = FilterMode.Bilinear;

            float half = (size - 1) * 0.5f;
            Color32[] pixels = new Color32[size * size];
            for (int y = 0; y < size; y++)
            {
                for (int x = 0; x < size; x++)
                {
                    float dx = (x - half) / half;
                    float dy = (y - half) / half;
                    float r = Mathf.Sqrt(dx * dx + dy * dy);
                    if (r < 0.72f || r > 0.98f)
                    {
                        pixels[y * size + x] = new Color32(0, 0, 0, 0);
                        continue;
                    }
                    float angle = Mathf.Atan2(dy, dx) * Mathf.Rad2Deg + 180f;
                    bool isTick = r > 0.84f && (Mathf.Abs(angle % 15f) < 1.8f);
                    byte lumR = (byte)(isTick ? 242 : 168);
                    byte lumG = (byte)(isTick ? 204 : 126);
                    byte lumB = (byte)(isTick ? 112 : 64);
                    pixels[y * size + x] = new Color32(lumR, lumG, lumB, 240);
                }
            }
            tex.SetPixels32(pixels);
            tex.Apply(updateMipmaps: false, makeNoLongerReadable: false);
            return tex;
        }

        private static bool MatchesForbiddenRingName(string rawName)
        {
            if (string.IsNullOrEmpty(rawName)) return false;
            string lower = rawName.ToLowerInvariant();
            for (int i = 0; i < ForbiddenSelectionRingTokens.Length; i++)
            {
                if (lower.Contains(ForbiddenSelectionRingTokens[i])) return true;
            }
            return false;
        }
    }
}
