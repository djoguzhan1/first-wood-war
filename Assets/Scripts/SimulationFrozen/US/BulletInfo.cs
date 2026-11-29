using System;
using UnityEngine;

[Serializable]
public class BulletInfo
{
	public float fireStrength;

	public Color nextColor;

	public BulletInfo()
	{
		fireStrength = 500f;
		nextColor = Color.red;
	}
}
