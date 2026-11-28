using System;
using UnityEngine;

[Serializable]
[ExecuteInEditMode]
public class NeutralTriggerEvent : MonoBehaviourExt
{
	public bool checkSphere;

	public float checkSphereRadius;

	public bool checkEveryFrame;

	public bool checkOnce;

	public LayerMask mask;

	private Transform tr;

	private BoxCollider boxCollider;

	private Vector3 checkVector1;

	private Vector3 checkVector2;

	public bool notStatic;

	public virtual void OnEnable()
	{
		if (particleSystem != null)
		{
			particleSystem.Play();
		}
		tr = transform;
		boxCollider = ((BoxCollider)GetComponent(typeof(BoxCollider))) as BoxCollider;
		reCalcVectors();
	}

	public virtual void OnDisable()
	{
		if (particleSystem != null)
		{
			particleSystem.Stop();
		}
	}

	public virtual void reCalcVectors()
	{
		if (!checkSphere)
		{
			checkVector1 = tr.position + new Vector3(0f, (0f - boxCollider.size.y) / 2f + 0.5f, boxCollider.size.z / 2f);
			checkVector2 = new Vector3(0f, 0f, 0f - boxCollider.size.z);
		}
	}

	public virtual void Check()
	{
		Collider[] array = Physics.OverlapSphere(tr.position, checkSphereRadius, mask);
		if (array.Length > 0)
		{
			OnTrigger(array);
		}
	}

	public virtual void Update()
	{
		if (checkSphere)
		{
			if (checkEveryFrame)
			{
				Check();
			}
			return;
		}
		if (notStatic && !checkSphere)
		{
			reCalcVectors();
		}
		RaycastHit[] array = null;
		array = Physics.RaycastAll(checkVector1, checkVector2, Vector3.Distance(checkVector1, tr.position + checkVector2), mask);
		if (array.Length > 0)
		{
			OnTrigger(array);
		}
	}

	private void OnTrigger(RaycastHit[] hitsInfo)
	{
		int i = 0;
		for (int length = hitsInfo.Length; i < length; i++)
		{
			UnitMain unitMain = ((UnitMain)hitsInfo[i].collider.GetComponent(typeof(UnitMain))) as UnitMain;
			if (unitMain != null)
			{
				unitMain.destroy();
			}
		}
	}

	private void OnTrigger(Collider[] hitsInfo)
	{
		int i = 0;
		for (int length = hitsInfo.Length; i < length; i++)
		{
			UnitMain unitMain = ((UnitMain)hitsInfo[i].GetComponent(typeof(UnitMain))) as UnitMain;
			if (unitMain != null)
			{
				unitMain.destroy();
			}
		}
	}

	public virtual void Main()
	{
	}
}
