using System;
using UnityEngine;

[Serializable]
[RequireComponent(typeof(Camera))]
public class CameraFog : MonoBehaviourExt
{
	public bool fogEnabled;

	private bool revertFogState;

	public virtual void OnPreRender()
	{
		revertFogState = RenderSettings.fog;
		RenderSettings.fog = fogEnabled;
	}

	public virtual void OnPostRender()
	{
		RenderSettings.fog = revertFogState;
	}

	public virtual void Main()
	{
	}
}
