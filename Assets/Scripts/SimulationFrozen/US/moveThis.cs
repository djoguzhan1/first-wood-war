using System;
using UnityEngine;

[Serializable]
public class moveThis : MonoBehaviour
{
	public float translationSpeedX;

	public float translationSpeedY;

	public float translationSpeedZ;

	public moveThis()
	{
		translationSpeedY = 1f;
	}

	public virtual void Update()
	{
		transform.Translate(new Vector3(translationSpeedX, translationSpeedY, translationSpeedZ) * Time.deltaTime);
	}

	public virtual void Main()
	{
	}
}
