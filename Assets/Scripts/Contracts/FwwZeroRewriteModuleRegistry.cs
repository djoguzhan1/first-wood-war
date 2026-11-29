using System;
using System.Collections.Generic;
using UnityEngine;

namespace FirstWoodWar.Ekol2.Contracts
{
    /// <summary>
    /// KOLTUK 05 — Sıfır Yeniden Yazımlı Otomatik Modül Kayıt Sözleşmesi.
    /// Hiçbir Python betiği alt hücre kodlarını birleştirmez veya özetlemez;
    /// her dikey hücre kendi izole sınıfına [Ekol2Module] özniteliği koyar.
    /// </summary>
    [AttributeUsage(AttributeTargets.Class, AllowMultiple = false, Inherited = false)]
    public sealed class Ekol2ModuleAttribute : Attribute
    {
        public string PodId { get; }
        public int SeatNumber { get; }
        public int ExecutionOrder { get; }

        public Ekol2ModuleAttribute(string podId, int seatNumber, int executionOrder = 0)
        {
            PodId = podId;
            SeatNumber = seatNumber;
            ExecutionOrder = executionOrder;
        }
    }

    public interface IEkol2PresentationModule
    {
        string ModuleName { get; }
        void InitializeReadOnly();
    }

    public static class FwwEkol2VisualDispatch
    {
        public static event Action<string, Transform> OnSpecialTriggered;
        public static void NotifySpecial(string specialName, Transform target)
        {
            var handler = OnSpecialTriggered;
            if (handler != null) handler(specialName, target);
        }
    }
}
