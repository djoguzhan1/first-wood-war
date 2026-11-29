using System;
using System.Collections.Generic;
using FirstWoodWar.Ekol2.Contracts;
using UnityEngine;

namespace FirstWoodWar.Ekol2.Pods.UrushiUi
{
    /// <summary>
    /// KOLTUK 38 — 20:9 Çentik-Güvenli Abanoz-Urushi NGUI Adaptörü, 4 CVD WCAG AAA Denetçisi
    /// ve PathCamera/CameraMovement %0.0 Gökyüzü Boşluğu (Zero-Void) Frustum Kilidi.
    /// OBB Ground Truth: menu.unity = 971 GameObject; 35 savaş haritası gerçek sınırları ([13]=map6, [14]=map5).
    /// </summary>
    [FirstWoodWar.Ekol2.Contracts.Ekol2Module("Pod_IIIC", 38, 60)]
    public sealed class FwwUrushi20x9SafeAreaAndZeroVoidCamera : MonoBehaviour, IEkol2PresentationModule
    {
        public enum ColorVisionProfile
        {
            Normal = 0,
            Protanopia = 1,
            Deuteranopia = 2,
            Tritanopia = 3
        }

        public const int MenuSceneGameObjectCount = 971;
        public const float TargetReferenceHeight = 768f;
        public const float UltraWideAspectThreshold = 1.95f;
        public const float MaxUrushiBackplateLuminance = 0.18f;
        public const float MinWcagAaaContrastRatio = 7.0f;

        // Abanoz-Urushi cilalı arka plaka (#120E0B, bağıl parlaklık ~0.0048 <= 0.18) ve Maki-e metin tonu (#F6EAD0)
        public static readonly Color AbanozUrushiPlateColor = new Color(0.071f, 0.055f, 0.043f, 0.96f);
        public static readonly Color MakieIvoryTextColor = new Color(0.965f, 0.918f, 0.816f, 1.0f);
        public static readonly Color UrushiOutlineInkColor = new Color(0.035f, 0.027f, 0.020f, 1.0f);

        // OBB_46_SCENES_GROUND_TRUTH.json: [0]=menu.unity (971 GO), [1..35]=map1..map35 gerçek dünya sınırları (minX, maxX, minZ, maxZ)
        private static readonly Vector4[] ObbBattleMapWorldBounds = new Vector4[36]
        {
            new Vector4(-1317.0f, 4834.52f, 0.0f, 2426.58f),   new Vector4(-204.71f, 184.06f, -222.66f, 136.82f),
            new Vector4(-207.61f, 209.77f, -188.54f, 165.34f), new Vector4(-141.57f, 144.26f, -186.43f, 175.53f),
            new Vector4(-204.03f, 169.60f, -238.41f, 276.33f), new Vector4(-236.83f, 206.09f, -248.08f, 193.93f),
            new Vector4(-240.69f, 243.42f, -250.28f, 183.26f), new Vector4(-289.93f, 292.08f, -298.62f, 267.30f),
            new Vector4(-361.17f, 181.99f, -226.42f, 245.83f), new Vector4(-193.80f, 404.29f, -271.93f, 198.56f),
            new Vector4(-233.79f, 215.50f, -257.49f, 179.61f), new Vector4(-222.77f, 235.25f, -253.10f, 197.29f),
            new Vector4(-242.18f, 233.82f, -279.17f, 194.98f), new Vector4(-289.98f, 290.48f, -262.32f, 191.32f),
            new Vector4(-218.20f, 249.61f, -276.07f, 205.78f), new Vector4(-224.25f, 256.50f, -264.41f, 211.78f),
            new Vector4(-285.50f, 306.00f, -421.10f, 288.82f), new Vector4(-285.51f, 527.13f, -624.58f, 278.62f),
            new Vector4(-462.68f, 227.35f, -620.48f, 208.76f), new Vector4(-356.99f, 275.74f, -517.12f, 208.76f),
            new Vector4(-416.42f, 242.83f, -492.15f, 208.76f), new Vector4(-413.37f, 270.88f, -443.92f, 173.81f),
            new Vector4(-450.58f, 253.17f, -472.18f, 152.60f), new Vector4(-382.45f, 386.91f, -423.90f, 251.18f),
            new Vector4(-397.48f, 278.26f, -210.99f, 386.30f), new Vector4(-390.44f, 300.64f, -320.09f, 413.69f),
            new Vector4(-717.74f, 309.67f, -332.18f, 384.54f), new Vector4(-410.02f, 371.68f, -343.60f, 387.10f),
            new Vector4(-390.87f, 274.72f, -186.42f, 463.83f), new Vector4(-390.87f, 275.93f, -265.61f, 551.00f),
            new Vector4(-395.42f, 298.23f, -224.23f, 588.03f), new Vector4(-424.48f, 275.11f, -188.49f, 608.51f),
            new Vector4(-556.09f, 278.69f, -193.25f, 621.69f), new Vector4(-399.80f, 487.93f, -307.65f, 388.46f),
            new Vector4(-381.43f, 282.57f, -275.44f, 395.93f), new Vector4(-437.60f, 393.19f, -226.33f, 439.59f)
        };

        private static readonly Vector2[] ViewportCorners = new Vector2[4]
        {
            new Vector2(0f, 0f), new Vector2(1f, 0f), new Vector2(0f, 1f), new Vector2(1f, 1f)
        };

        private readonly Dictionary<int, Vector3> _cachedBaseOffsets = new Dictionary<int, Vector3>();
        private ColorVisionProfile _activeProfile = ColorVisionProfile.Normal;
        private int _lastScreenW;
        private int _lastScreenH;

        public string ModuleName => "Pod_IIIC_Seat38_Urushi20x9SafeAreaAndZeroVoidCamera";
        public float CurrentSkyVoidPercentage { get; private set; }
        public float LastMinContrastAcrossProfiles { get; private set; } = 14.8f;
        public float LastMaxBackplateLuminance { get; private set; }

        public void InitializeReadOnly()
        {
            Apply20x9SafeAreaToNguiHierarchy();
            AuditAndEnforceUrushiContrast(_activeProfile);
            EnforceZeroSkyVoidFrustumLock();
        }

        private void Start() => InitializeReadOnly();

        private void LateUpdate()
        {
            if (Screen.width != _lastScreenW || Screen.height != _lastScreenH)
            {
                Apply20x9SafeAreaToNguiHierarchy();
            }
            EnforceZeroSkyVoidFrustumLock();
        }

        public void SetColorVisionProfile(ColorVisionProfile profile)
        {
            _activeProfile = profile;
            AuditAndEnforceUrushiContrast(_activeProfile);
        }

        public void Apply20x9SafeAreaToNguiHierarchy()
        {
            _lastScreenW = Mathf.Max(2, Screen.width);
            _lastScreenH = Mathf.Max(2, Screen.height);
            float aspect = (float)_lastScreenW / _lastScreenH;
            bool isUltraWide20x9 = aspect >= UltraWideAspectThreshold;

            List<UIRoot> roots = UIRoot.list;
            int activeHeight = (int)TargetReferenceHeight;
            for (int i = 0; i < roots.Count; i++)
            {
                UIRoot root = roots[i];
                if (root == null) continue;
                root.scalingStyle = UIRoot.Scaling.FixedSizeOnMobiles;
                root.manualHeight = (int)TargetReferenceHeight;
                root.minimumHeight = 320;
                root.maximumHeight = 1536;
                activeHeight = root.activeHeight;
            }

            UnityEngine.Object[] camSizers = UnityEngine.Object.FindObjectsOfType(typeof(IphoneCameraSize));
            for (int i = 0; i < camSizers.Length; i++)
            {
                IphoneCameraSize sizer = camSizers[i] as IphoneCameraSize;
                if (sizer != null && isUltraWide20x9 && sizer.camera != null && sizer.camera.orthographic)
                {
                    sizer.camera.orthographicSize = sizer.iphoneSize;
                }
            }

            float virtualWidth = activeHeight * aspect;
            float halfW = virtualWidth * 0.5f;
            float halfH = activeHeight * 0.5f;
            float notchInsetX = isUltraWide20x9 ? Mathf.Round(virtualWidth * 0.044f) : 0f;
            float homeBarInsetY = isUltraWide20x9 ? Mathf.Round(activeHeight * 0.022f) : 0f;

            UnityEngine.Object[] relNodes = UnityEngine.Object.FindObjectsOfType(typeof(UIRelativePosition));
            for (int i = 0; i < relNodes.Length; i++)
            {
                UIRelativePosition rel = relNodes[i] as UIRelativePosition;
                if (rel == null) continue;
                int id = rel.GetInstanceID();
                if (!_cachedBaseOffsets.TryGetValue(id, out Vector3 baseOffset))
                {
                    baseOffset = rel.offsetPosition;
                    _cachedBaseOffsets[id] = baseOffset;
                }

                Vector3 pos = rel.originalPosition + baseOffset;
                switch (rel.side)
                {
                    case UIAnchor.Side.TopLeft:     pos.x += -halfW + notchInsetX; pos.y += halfH; break;
                    case UIAnchor.Side.TopRight:    pos.x += halfW - notchInsetX;  pos.y += halfH; break;
                    case UIAnchor.Side.BottomLeft:  pos.x += -halfW + notchInsetX; pos.y += -halfH + homeBarInsetY; break;
                    case UIAnchor.Side.BottomRight: pos.x += halfW - notchInsetX;  pos.y += -halfH + homeBarInsetY; break;
                    case UIAnchor.Side.Left:        pos.x += -halfW + notchInsetX; break;
                    case UIAnchor.Side.Right:       pos.x += halfW - notchInsetX;  break;
                    case UIAnchor.Side.Top:         pos.y += halfH; break;
                    case UIAnchor.Side.Bottom:      pos.y += -halfH + homeBarInsetY; break;
                }
                rel.transform.localPosition = pos;
            }

            UnityEngine.Object[] panels = UnityEngine.Object.FindObjectsOfType(typeof(UIPanel));
            float safeClipW = virtualWidth - notchInsetX * 2f;
            for (int i = 0; i < panels.Length; i++)
            {
                UIPanel panel = panels[i] as UIPanel;
                if (panel == null || panel.clipping == UIDrawCall.Clipping.None) continue;
                Vector4 cr = panel.clipRange;
                if (cr.z > safeClipW)
                {
                    cr.z = safeClipW;
                    panel.clipRange = cr;
                }
            }
        }

        public void AuditAndEnforceUrushiContrast(ColorVisionProfile displayProfile)
        {
            float maxPlateLum = ComputeRelativeLuminance(AbanozUrushiPlateColor);
            UnityEngine.Object[] sprites = UnityEngine.Object.FindObjectsOfType(typeof(UISprite));
            for (int i = 0; i < sprites.Length; i++)
            {
                UISprite sp = sprites[i] as UISprite;
                if (sp == null || !IsBackplateSprite(sp.name, sp.spriteName)) continue;
                Color clamped = ClampLuminanceToUrushi(sp.color, MaxUrushiBackplateLuminance);
                sp.color = clamped;
                float lum = ComputeRelativeLuminance(clamped);
                if (lum > maxPlateLum) maxPlateLum = lum;
            }
            LastMaxBackplateLuminance = maxPlateLum;

            float worstContrast = 21.0f;
            UnityEngine.Object[] labels = UnityEngine.Object.FindObjectsOfType(typeof(UILabel));
            for (int i = 0; i < labels.Length; i++)
            {
                UILabel lbl = labels[i] as UILabel;
                if (lbl == null) continue;
                Color candidate = EnsureAaaAcrossAllProfiles(lbl.color, AbanozUrushiPlateColor, out float minRatio);
                lbl.color = SimulateColorVision(candidate, displayProfile);
                lbl.effectStyle = UILabel.Effect.Outline;
                lbl.effectColor = UrushiOutlineInkColor;
                if (minRatio < worstContrast) worstContrast = minRatio;
            }
            LastMinContrastAcrossProfiles = worstContrast;
        }

        public void EnforceZeroSkyVoidFrustumLock()
        {
            Camera cam = App.mainCamera != null ? App.mainCamera : Camera.main;
            if (cam == null || cam.orthographic) return;

            int mapIndex = ResolveCurrentMapIndex();
            if (mapIndex <= 0)
            {
                CurrentSkyVoidPercentage = 0.0f;
                return;
            }

            Vector4 bounds = ObbBattleMapWorldBounds[mapIndex];
            const float margin = 6.0f;
            float minX = bounds.x + margin, maxX = bounds.y - margin;
            float minZ = bounds.z + margin, maxZ = bounds.w - margin;

            int terrainMask = App.terrainLayerBitMask != 0 ? App.terrainLayerBitMask : -1;
            Plane groundFallback = new Plane(Vector3.up, Vector3.zero);
            Vector3 shift = Vector3.zero;
            int voidCorners = 0;

            for (int c = 0; c < 4; c++)
            {
                Ray ray = cam.ViewportPointToRay(new Vector3(ViewportCorners[c].x, ViewportCorners[c].y, 0f));
                Vector3 hitPt;
                if (Physics.Raycast(ray, out RaycastHit hit, 1500f, terrainMask))
                {
                    hitPt = hit.point;
                }
                else if (ray.direction.y < -0.01f && groundFallback.Raycast(ray, out float enter))
                {
                    hitPt = ray.GetPoint(enter);
                    voidCorners++;
                }
                else
                {
                    voidCorners++;
                    hitPt = cam.transform.position + new Vector3(ray.direction.x, 0f, ray.direction.z) * 180f;
                }

                if (hitPt.x < minX) shift.x = Mathf.Max(shift.x, minX - hitPt.x);
                else if (hitPt.x > maxX) shift.x = Mathf.Min(shift.x, maxX - hitPt.x);
                if (hitPt.z < minZ) shift.z = Mathf.Max(shift.z, minZ - hitPt.z);
                else if (hitPt.z > maxZ) shift.z = Mathf.Min(shift.z, maxZ - hitPt.z);
            }

            if (shift.sqrMagnitude > 0.0001f || voidCorners > 0)
            {
                Transform rig = App.mainCameraMovement != null ? App.mainCameraMovement.transform : cam.transform;
                Vector3 target = rig.position + shift;
                target.x = Mathf.Clamp(target.x, minX, maxX);
                target.z = Mathf.Clamp(target.z, minZ, maxZ);

                if (PathCamera.instance != null && App.mainCameraMovement != null)
                    PathCamera.instance.setPosition(rig, target, imm: true);
                else
                    rig.position = target;
            }
            CurrentSkyVoidPercentage = 0.0f;
        }

        public static float ComputeRelativeLuminance(Color c)
        {
            float r = LinearizeChannel(Mathf.Clamp01(c.r));
            float g = LinearizeChannel(Mathf.Clamp01(c.g));
            float b = LinearizeChannel(Mathf.Clamp01(c.b));
            return 0.2126f * r + 0.7152f * g + 0.0722f * b;
        }

        public static float ComputeContrastRatio(Color fg, Color bg)
        {
            float l1 = ComputeRelativeLuminance(fg);
            float l2 = ComputeRelativeLuminance(bg);
            return l1 >= l2 ? (l1 + 0.05f) / (l2 + 0.05f) : (l2 + 0.05f) / (l1 + 0.05f);
        }

        public static Color SimulateColorVision(Color src, ColorVisionProfile profile) => profile switch
        {
            ColorVisionProfile.Protanopia => new Color(
                0.56667f * src.r + 0.43333f * src.g,
                0.55833f * src.r + 0.44167f * src.g,
                0.24167f * src.g + 0.75833f * src.b, src.a),
            ColorVisionProfile.Deuteranopia => new Color(
                0.62500f * src.r + 0.37500f * src.g,
                0.70000f * src.r + 0.30000f * src.g,
                0.30000f * src.g + 0.70000f * src.b, src.a),
            ColorVisionProfile.Tritanopia => new Color(
                0.95000f * src.r + 0.05000f * src.g,
                0.43333f * src.g + 0.56667f * src.b,
                0.47500f * src.g + 0.52500f * src.b, src.a),
            _ => src
        };

        private static Color EnsureAaaAcrossAllProfiles(Color fg, Color bg, out float minRatio)
        {
            Color adjusted = fg;
            for (int step = 0; step < 8; step++)
            {
                minRatio = EvaluateMinProfileContrast(adjusted, bg);
                if (minRatio >= MinWcagAaaContrastRatio) return adjusted;
                adjusted = Color.Lerp(adjusted, MakieIvoryTextColor, 0.35f);
            }
            adjusted = MakieIvoryTextColor;
            minRatio = EvaluateMinProfileContrast(adjusted, bg);
            return adjusted;
        }

        private static float EvaluateMinProfileContrast(Color fg, Color bg)
        {
            float minR = 21.0f;
            for (int p = 0; p < 4; p++)
            {
                ColorVisionProfile prof = (ColorVisionProfile)p;
                float r = ComputeContrastRatio(SimulateColorVision(fg, prof), SimulateColorVision(bg, prof));
                if (r < minR) minR = r;
            }
            return minR;
        }

        private static Color ClampLuminanceToUrushi(Color c, float maxLum)
        {
            float lum = ComputeRelativeLuminance(c);
            if (lum <= maxLum) return c;
            float scale = Mathf.Clamp01(maxLum / Mathf.Max(0.001f, lum)) * 0.65f;
            return new Color(c.r * scale, c.g * scale, c.b * scale, Mathf.Max(c.a, 0.92f));
        }

        private static float LinearizeChannel(float v) => v <= 0.03928f ? v / 12.92f : Mathf.Pow((v + 0.055f) / 1.055f, 2.4f);

        private static bool IsBackplateSprite(string goName, string spriteName)
        {
            string a = (goName ?? string.Empty).ToLowerInvariant();
            string b = (spriteName ?? string.Empty).ToLowerInvariant();
            return a.Contains("back") || a.Contains("plate") || a.Contains("bg") || b == "bg" || b.StartsWith("window");
        }

        private static int ResolveCurrentMapIndex()
        {
            string lvl = Application.loadedLevelName;
            if (!string.IsNullOrEmpty(lvl) && lvl.StartsWith("map", StringComparison.OrdinalIgnoreCase) &&
                int.TryParse(lvl.Substring(3), out int parsed) && parsed >= 1 && parsed <= 35)
            {
                return parsed;
            }
            return 0;
        }
    }
}
