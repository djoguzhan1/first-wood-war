using System;
using UnityEngine;

[Serializable]
public class UIRelative : MonoBehaviourExtHalf
{
	public Transform target;

	public Vector3Boolean change;

	public float minWidth;

	public float maxWidth;

	public Vector2 padding;

	public bool marginAuto;

	public Vector2 margin;
}
