using System;
using UnityEngine;

[Serializable]
[AddComponentMenu("Storage/Resources")]
public class StorageResources : MonoBehaviour
{
	public PlayerResources value;

	public virtual void Start()
	{
		value.start();
	}

	public virtual void Main()
	{
	}
}
