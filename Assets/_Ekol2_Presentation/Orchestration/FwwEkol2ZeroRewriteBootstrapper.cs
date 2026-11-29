using System;
using System.Collections.Generic;
using System.Reflection;
using UnityEngine;
using FirstWoodWar.Ekol2.Contracts;
#if UNITY_6000_0_OR_NEWER
using UnityEngine.SceneManagement;
#endif

namespace FirstWoodWar.Ekol2.Orchestration
{
    /// <summary>
    /// KOLTUK 05 & FAZ 4 — Sıfır Yeniden Yazımlı Otomatik [Ekol2Module] Keşif ve Sahne Bağlayıcısı.
    /// Alt hücrelerin ürettiği 21 C# modülüne tek satır dokunmadan Reflection ile keşfeder,
    /// ExecutionOrder -> SeatNumber -> FullName sırasıyla deterministik olarak başlatır.
    /// </summary>
    public sealed class FwwEkol2ModuleDescriptor
    {
        public Type ModuleType { get; private set; }
        public string PodId { get; private set; }
        public int SeatNumber { get; private set; }
        public int ExecutionOrder { get; private set; }
        public bool IsMonoBehaviour { get; private set; }

        public FwwEkol2ModuleDescriptor(Type moduleType, string podId, int seatNumber, int executionOrder, bool isMonoBehaviour)
        {
            ModuleType = moduleType;
            PodId = podId;
            SeatNumber = seatNumber;
            ExecutionOrder = executionOrder;
            IsMonoBehaviour = isMonoBehaviour;
        }
    }

    public sealed class FwwEkol2ZeroRewriteBootstrapper : MonoBehaviour
    {
        private static FwwEkol2ZeroRewriteBootstrapper _instance;
        private readonly List<IEkol2PresentationModule> _activeModules = new List<IEkol2PresentationModule>();
        private string _lastInitializedScene = string.Empty;

        public IList<IEkol2PresentationModule> ActiveModules
        {
            get { return _activeModules.AsReadOnly(); }
        }

#if UNITY_6000_0_OR_NEWER || UNITY_5_3_OR_NEWER
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
#endif
        public static void EnsureBootstrapped()
        {
            if (_instance != null) return;
            GameObject host = GameObject.Find("Ekol2ZeroRewriteBootstrapHost");
            if (host == null)
            {
                host = new GameObject("Ekol2ZeroRewriteBootstrapHost");
                host.layer = 2; // Layer 2: Ignore Raycast (Sıfır Fizik Müdahalesi)
            }
            DontDestroyOnLoad(host);
            _instance = host.GetComponent<FwwEkol2ZeroRewriteBootstrapper>();
            if (_instance == null)
            {
                _instance = host.AddComponent<FwwEkol2ZeroRewriteBootstrapper>();
            }
        }

        public static List<FwwEkol2ModuleDescriptor> DiscoverAllModuleDescriptors()
        {
            var results = new List<FwwEkol2ModuleDescriptor>();
            var seenTypes = new HashSet<string>(StringComparer.Ordinal);
            Assembly[] assemblies = AppDomain.CurrentDomain.GetAssemblies();

            for (int a = 0; a < assemblies.Length; a++)
            {
                Type[] types;
                try
                {
                    types = assemblies[a].GetTypes();
                }
                catch (ReflectionTypeLoadException ex)
                {
                    types = ex.Types;
                }
                if (types == null) continue;

                for (int i = 0; i < types.Length; i++)
                {
                    Type t = types[i];
                    if (t == null || t.IsAbstract || t.IsInterface) continue;
                    if (!typeof(IEkol2PresentationModule).IsAssignableFrom(t)) continue;

                    object[] attrs = t.GetCustomAttributes(typeof(Ekol2ModuleAttribute), false);
                    if (attrs == null || attrs.Length == 0) continue;

                    string fullName = t.FullName ?? t.Name;
                    if (!seenTypes.Add(fullName)) continue;

                    var attr = (Ekol2ModuleAttribute)attrs[0];
                    bool isMb = typeof(MonoBehaviour).IsAssignableFrom(t);
                    results.Add(new FwwEkol2ModuleDescriptor(
                        t,
                        attr.PodId ?? "UnknownPod",
                        attr.SeatNumber,
                        attr.ExecutionOrder,
                        isMb));
                }
            }

            results.Sort(CompareDescriptors);
            return results;
        }

        private static int CompareDescriptors(FwwEkol2ModuleDescriptor a, FwwEkol2ModuleDescriptor b)
        {
            int cmp = a.ExecutionOrder.CompareTo(b.ExecutionOrder);
            if (cmp != 0) return cmp;
            cmp = a.SeatNumber.CompareTo(b.SeatNumber);
            if (cmp != 0) return cmp;
            return string.CompareOrdinal(a.ModuleType.FullName, b.ModuleType.FullName);
        }

        private void Awake()
        {
            if (_instance != null && _instance != this)
            {
                Destroy(this);
                return;
            }
            _instance = this;
            DontDestroyOnLoad(gameObject);
#if UNITY_6000_0_OR_NEWER
            SceneManager.sceneLoaded += OnUnity6SceneLoaded;
#endif
            MountAndInitializeModules(GetCurrentSceneName());
        }

        private void OnDestroy()
        {
#if UNITY_6000_0_OR_NEWER
            SceneManager.sceneLoaded -= OnUnity6SceneLoaded;
#endif
        }

#if UNITY_6000_0_OR_NEWER
        private void OnUnity6SceneLoaded(Scene scene, LoadSceneMode mode)
        {
            MountAndInitializeModules(scene.name);
        }
#else
        private void OnLevelWasLoaded(int level)
        {
            MountAndInitializeModules(Application.loadedLevelName);
        }
#endif

        private static string GetCurrentSceneName()
        {
#if UNITY_6000_0_OR_NEWER
            return SceneManager.GetActiveScene().name;
#else
            return Application.loadedLevelName ?? string.Empty;
#endif
        }

        public void MountAndInitializeModules(string sceneName)
        {
            if (_activeModules.Count == 0)
            {
                List<FwwEkol2ModuleDescriptor> descriptors = DiscoverAllModuleDescriptors();
                for (int i = 0; i < descriptors.Count; i++)
                {
                    FwwEkol2ModuleDescriptor d = descriptors[i];
                    IEkol2PresentationModule mod = null;
                    if (d.IsMonoBehaviour)
                    {
                        Component existing = gameObject.GetComponent(d.ModuleType);
                        if (existing == null) existing = gameObject.AddComponent(d.ModuleType);
                        mod = existing as IEkol2PresentationModule;
                    }
                    else
                    {
                        mod = Activator.CreateInstance(d.ModuleType) as IEkol2PresentationModule;
                    }
                    if (mod != null) _activeModules.Add(mod);
                }
            }

            if (_lastInitializedScene == sceneName && _activeModules.Count > 0) return;
            _lastInitializedScene = sceneName ?? string.Empty;

            for (int i = 0; i < _activeModules.Count; i++)
            {
                try
                {
                    _activeModules[i].InitializeReadOnly();
                }
                catch (Exception ex)
                {
                    Debug.LogWarning("[Ekol2Bootstrapper] Modül başlatma uyarısı (" + _activeModules[i].ModuleName + "): " + ex.Message);
                }
            }
        }
    }
}
