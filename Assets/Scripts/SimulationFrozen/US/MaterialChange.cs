using System;
using UnityEngine;

[Serializable]
public class MaterialChange : MonoBehaviourExt
{
	public virtual void setMaterial(Material material)
	{
		renderer.sharedMaterial = material;
	}
}
