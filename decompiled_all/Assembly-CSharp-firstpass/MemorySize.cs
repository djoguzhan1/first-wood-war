using System;
using UnityEngine;

public class MemorySize : MonoBehaviourExt
{
	private void OnGUI()
	{
		GUILayout.Label("Memory: " + (float)GC.GetTotalMemory(forceFullCollection: true) / 1024f / 1024f + "MB");
		int num = 0;
		UnityEngine.Object[] array = Resources.FindObjectsOfTypeAll(typeof(Texture));
		UnityEngine.Object[] array2 = array;
		foreach (UnityEngine.Object o in array2)
		{
			num += Profiler.GetRuntimeMemorySize(o);
		}
		UnityEngine.Object[] array3 = Resources.FindObjectsOfTypeAll(typeof(Mesh));
		UnityEngine.Object[] array4 = array3;
		foreach (UnityEngine.Object o2 in array4)
		{
			num += Profiler.GetRuntimeMemorySize(o2);
		}
		UnityEngine.Object[] array5 = Resources.FindObjectsOfTypeAll(typeof(AudioSource));
		UnityEngine.Object[] array6 = array5;
		foreach (UnityEngine.Object o3 in array6)
		{
			num += Profiler.GetRuntimeMemorySize(o3);
		}
		UnityEngine.Object[] array7 = Resources.FindObjectsOfTypeAll(typeof(Animation));
		UnityEngine.Object[] array8 = array7;
		foreach (UnityEngine.Object o4 in array8)
		{
			num += Profiler.GetRuntimeMemorySize(o4);
		}
		UnityEngine.Object[] array9 = Resources.FindObjectsOfTypeAll(typeof(Material));
		UnityEngine.Object[] array10 = array9;
		foreach (UnityEngine.Object o5 in array10)
		{
			num += Profiler.GetRuntimeMemorySize(o5);
		}
		GUILayout.Label("Profiler total: " + (float)num / 1024f / 1024f + "MB");
		GUILayout.Label("Profiler: " + (float)Profiler.usedHeapSize / 1024f / 1024f + "MB\n" + (float)Profiler.GetMonoUsedSize() / 1024f / 1024f + "MB\n" + (float)Profiler.GetMonoHeapSize() / 1024f / 1024f + "MB\n");
	}
}
