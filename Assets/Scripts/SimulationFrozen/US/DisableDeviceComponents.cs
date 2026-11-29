using System;
using UnityEngine;

[Serializable]
public class DisableDeviceComponents : MonoBehaviourExt
{
	public MonoBehaviour[] components;

	public virtual void Start()
	{
		hide();
	}

	private void show()
	{
		int i = 0;
		MonoBehaviour[] array = components;
		for (int length = array.Length; i < length; i++)
		{
			array[i].enabled = true;
		}
	}

	private void hide()
	{
		int i = 0;
		MonoBehaviour[] array = components;
		for (int length = array.Length; i < length; i++)
		{
			array[i].enabled = false;
		}
	}
}
