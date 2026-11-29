using System;
using UnityEngine;

[Serializable]
public class ScaleDeviceRestrictions : MonoBehaviourExt
{
	public Vector3 defaultScale;

	public Vector3 deviceScale;

	public Vector3 deviceDeltaPosition;

	public ScaleDeviceRestrictions()
	{
		defaultScale = Vector3.one;
		deviceScale = Vector3.one;
		deviceDeltaPosition = Vector3.zero;
	}

	public virtual void Start()
	{
		int num = 0;
		bool flag = false;
		float num2 = Mathf.Sqrt(Mathf.Pow(Screen.width, 2f) + Mathf.Pow(Screen.height, 2f)) / Screen.dpi;
		if (!(num2 > 6f))
		{
			flag = true;
		}
		if (flag)
		{
			transform.localScale = deviceScale;
			transform.localPosition += deviceDeltaPosition;
		}
		else
		{
			transform.localScale = defaultScale;
		}
	}
}
