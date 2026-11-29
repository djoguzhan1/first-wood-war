using System;
using UnityEngine;

[Serializable]
[AddComponentMenu("FOW/Unit")]
public class FOWUnit : FOW
{
	public float range;

	public FOWShowType showType;

	public FOWType type;

	private bool isEnemy;

	private float lastUpdate;

	private int shownCounter;

	private SphereCollider sphereCollider;

	private bool hidden;

	public virtual void init()
	{
		if (FOW.isEnabled)
		{
			check();
			if (!isEnemy || type == FOWType.Static)
			{
				GameObject gameObject = new GameObject("FOW");
				gameObject.transform.parent = transform;
				gameObject.transform.localPosition = Vector3.zero;
				gameObject.transform.localRotation = Quaternion.identity;
				(((FOWScan)gameObject.AddComponent(typeof(FOWScan))) as FOWScan).fowUnit = this;
				sphereCollider = (SphereCollider)gameObject.AddComponent(typeof(SphereCollider));
				sphereCollider.isTrigger = true;
				refresh();
				gameObject = null;
			}
			if (type == FOWType.Dynamic)
			{
				this.gameObject.AddComponent(typeof(Rigidbody));
				rigidbody.useGravity = false;
				rigidbody.constraints = RigidbodyConstraints.FreezeAll;
			}
		}
	}

	public virtual void refresh()
	{
		if ((bool)sphereCollider)
		{
			sphereCollider.radius = range;
		}
	}

	public virtual void check()
	{
		if ((alliesLayerMask().value & (1 << gameObject.layer)) != 0)
		{
			show();
			isEnemy = false;
		}
		else
		{
			hide();
			isEnemy = true;
		}
	}

	public virtual void onTriggerStay(Collider other)
	{
		if (!FOW.isEnabled)
		{
			return;
		}
		FOWUnit fOWUnit = null;
		if (type == FOWType.Static)
		{
			if (!isEnemy)
			{
				fOWUnit = ((FOWUnit)other.GetComponent(typeof(FOWUnit))) as FOWUnit;
				if ((bool)fOWUnit && fOWUnit.isEnemy)
				{
					fOWUnit.show();
				}
			}
		}
		else if (!isEnemy)
		{
			fOWUnit = ((FOWUnit)other.GetComponent(typeof(FOWUnit))) as FOWUnit;
			if ((bool)fOWUnit && fOWUnit.isEnemy)
			{
				fOWUnit.show();
			}
		}
	}

	public virtual void Update()
	{
		if (FOW.isEnabled && isEnemy && !(Time.time <= lastUpdate + 3f) && !hidden)
		{
			hide();
		}
	}

	public virtual void hide()
	{
		if (showType != FOWShowType.ShowAlways && (shownCounter <= 0 || showType != FOWShowType.ShowAlwaysAfterFirstShow))
		{
			hidden = true;
			int i = 0;
			Component[] componentsInChildren = GetComponentsInChildren(typeof(Renderer));
			for (int length = componentsInChildren.Length; i < length; i++)
			{
				((Renderer)componentsInChildren[i]).enabled = false;
			}
			int j = 0;
			Component[] componentsInChildren2 = GetComponentsInChildren(typeof(UIPanel));
			for (int length2 = componentsInChildren2.Length; j < length2; j++)
			{
				((UIPanel)componentsInChildren2[j]).enabled = false;
			}
		}
	}

	public virtual void show()
	{
		shownCounter++;
		hidden = false;
		int i = 0;
		Component[] componentsInChildren = GetComponentsInChildren(typeof(Renderer));
		for (int length = componentsInChildren.Length; i < length; i++)
		{
			((Renderer)componentsInChildren[i]).enabled = true;
		}
		int j = 0;
		Component[] componentsInChildren2 = GetComponentsInChildren(typeof(UIPanel));
		for (int length2 = componentsInChildren2.Length; j < length2; j++)
		{
			((UIPanel)componentsInChildren2[j]).enabled = true;
		}
		lastUpdate = Time.time;
	}

	public virtual void Main()
	{
	}
}
