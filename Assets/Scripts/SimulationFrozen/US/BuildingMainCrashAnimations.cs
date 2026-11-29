using System;
using UnityEngine;

[Serializable]
public class BuildingMainCrashAnimations
{
	public float lifes;

	public string animation;

	[HideInInspector]
	public bool played;

	public BuildingMainCrashAnimations()
	{
		animation = string.Empty;
	}
}
