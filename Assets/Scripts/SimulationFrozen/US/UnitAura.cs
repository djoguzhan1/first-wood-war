using System;
using UnityEngine;

[Serializable]
public class UnitAura : MonoBehaviourExt
{
	public Transform childObject;

	public UnitMain unitMain;

	public string type;

	public float radius;

	public float value;

	public LayerMask layerMask;

	private Transform tr;

	private float checkAuraTime;

	public UnitAura()
	{
		type = string.Empty;
	}

	public virtual void init()
	{
		tr = transform;
		tr.localPosition = Vector3.zero;
	}

	public virtual void Update()
	{
		if (App.isPaused() || tr == null || !(Time.time >= checkAuraTime))
		{
			return;
		}
		checkAuraTime = Time.time + 2f;
		Collider[] array = Physics.OverlapSphere(tr.position, radius, layerMask);
		UnitInstance unitInstance = null;
		if (array.Length <= 0)
		{
			return;
		}
		int i = 0;
		Collider[] array2 = array;
		for (int length = array2.Length; i < length; i++)
		{
			unitInstance = ((UnitInstance)array2[i].GetComponent(typeof(UnitInstance))) as UnitInstance;
			if (unitInstance != null && unitInstance.getOwner() != 0 && unitInstance.getOwner() == unitMain.playerId)
			{
				unitInstance.updateAura(type, value);
			}
		}
	}
}
