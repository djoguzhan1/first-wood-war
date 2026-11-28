using System;
using UnityEngine;

[Serializable]
[AddComponentMenu("FOW/Scan")]
public class FOWScan : MonoBehaviourExt
{
	public FOWUnit fowUnit;

	public virtual void OnTriggerStay(Collider other)
	{
		fowUnit.onTriggerStay(other.collider);
	}

	public virtual void Main()
	{
	}
}
