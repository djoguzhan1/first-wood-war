using System;
using UnityEngine;

[Serializable]
public class DestroyObject : MonoBehaviour
{
	public virtual void DestroyThis()
	{
		UnityEngine.Object.Destroy(gameObject);
	}

	public virtual void Main()
	{
	}
}
