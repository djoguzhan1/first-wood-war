using System;
using System.Collections;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class UnitDataMain : MonoBehaviourExt
{
	public Vector2 platformSizeUnits;

	public Vector2 platformSizeTowers;

	public Vector2 platformSizeMagic;

	public Vector2 platformPaddingUnits;

	public Vector2 platformPaddingTowers;

	public Vector2 platformPaddingMagic;

	public Transform unitsObjectBranches;

	public Transform towersObjectBranches;

	public Transform magicObjectBranches;

	private string[] allKeys;

	public UnitDataMain()
	{
		platformSizeUnits = new Vector2(50f, 20f);
		platformSizeTowers = new Vector2(50f, 20f);
		platformSizeMagic = new Vector2(50f, 20f);
		platformPaddingUnits = new Vector2(0f, 2f);
		platformPaddingTowers = new Vector2(0f, 2f);
		platformPaddingMagic = new Vector2(0f, 2f);
	}

	public virtual void OnEnable()
	{
		GlobalEventsExt.OnLoad += OnLoad;
		GlobalEventsExt.OnLevelEnd += OnLoad;
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnLoad -= OnLoad;
		GlobalEventsExt.OnLevelEnd -= OnLoad;
	}

	public virtual void OnLoad()
	{
		int i = 0;
		Component[] componentsInChildren = GetComponentsInChildren(typeof(UnitDataBranchItem), includeInactive: true);
		for (int length = componentsInChildren.Length; i < length; i++)
		{
			((UnitDataBranchItem)componentsInChildren[i]).OnLoad();
		}
	}

	public virtual void Awake()
	{
		if (Application.isPlaying)
		{
			UnityEngine.Object.DontDestroyOnLoad(this);
			getAllKeys();
		}
	}

	public virtual int countBranches(Transform parent)
	{
		int num = 0;
		int i = 0;
		Component[] componentsInChildren = parent.GetComponentsInChildren(typeof(UnitDataBranch), includeInactive: true);
		for (int length = componentsInChildren.Length; i < length; i++)
		{
			if (((UnitDataBranch)componentsInChildren[i]).transform.parent == parent)
			{
				num++;
			}
		}
		return num;
	}

	public virtual string[] getAllKeys()
	{
		if (allKeys == null || allKeys.Length == 0)
		{
			Transform transform = this.transform;
			UnitDataBranchItem unitDataBranchItem = null;
			int num = 0;
			IEnumerator enumerator = transform.GetComponentsInChildren(typeof(UnitDataBranchItem), includeInactive: true).GetEnumerator();
			while (enumerator.MoveNext())
			{
				object obj = enumerator.Current;
				if (!(obj is UnitDataBranchItem))
				{
					obj = RuntimeServices.Coerce(obj, typeof(UnitDataBranchItem));
				}
				unitDataBranchItem = (UnitDataBranchItem)obj;
				if (unitDataBranchItem.unitDataBranchTop.visible)
				{
					num++;
				}
			}
			allKeys = new string[num];
			num = 0;
			IEnumerator enumerator2 = transform.GetComponentsInChildren(typeof(UnitDataBranchItem), includeInactive: true).GetEnumerator();
			while (enumerator2.MoveNext())
			{
				object obj2 = enumerator2.Current;
				if (!(obj2 is UnitDataBranchItem))
				{
					obj2 = RuntimeServices.Coerce(obj2, typeof(UnitDataBranchItem));
				}
				unitDataBranchItem = (UnitDataBranchItem)obj2;
				if (unitDataBranchItem.unitDataBranchTop.visible)
				{
					allKeys[num] = unitDataBranchItem.getKey();
					num++;
				}
			}
		}
		return allKeys;
	}

	public virtual string[] getAllUnlockedKeys()
	{
		string[] array = null;
		Transform transform = this.transform;
		UnitDataBranchItem unitDataBranchItem = null;
		int num = 0;
		IEnumerator enumerator = transform.GetComponentsInChildren(typeof(UnitDataBranchItem), includeInactive: true).GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is UnitDataBranchItem))
			{
				obj = RuntimeServices.Coerce(obj, typeof(UnitDataBranchItem));
			}
			unitDataBranchItem = (UnitDataBranchItem)obj;
			if (unitDataBranchItem.unitDataBranchTop.visible && unitDataBranchItem.isBought())
			{
				num++;
			}
		}
		array = new string[num];
		num = 0;
		IEnumerator enumerator2 = transform.GetComponentsInChildren(typeof(UnitDataBranchItem), includeInactive: true).GetEnumerator();
		while (enumerator2.MoveNext())
		{
			object obj2 = enumerator2.Current;
			if (!(obj2 is UnitDataBranchItem))
			{
				obj2 = RuntimeServices.Coerce(obj2, typeof(UnitDataBranchItem));
			}
			unitDataBranchItem = (UnitDataBranchItem)obj2;
			if (unitDataBranchItem.unitDataBranchTop.visible && unitDataBranchItem.isBought())
			{
				array[num] = unitDataBranchItem.getKey();
				num++;
			}
		}
		return array;
	}

	public virtual UnitDataBranchItem[] generateList(UnitDataBranchType type)
	{
		UnitDataBranchItem[] array = null;
		Transform transform = null;
		if (type == UnitDataBranchType.Unit)
		{
			transform = unitsObjectBranches;
		}
		if (type == UnitDataBranchType.Tower)
		{
			transform = towersObjectBranches;
		}
		if (type == UnitDataBranchType.Magic)
		{
			transform = magicObjectBranches;
		}
		UnitDataBranchItem unitDataBranchItem = null;
		int num = 0;
		IEnumerator enumerator = transform.GetComponentsInChildren(typeof(UnitDataBranchItem), includeInactive: true).GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is UnitDataBranchItem))
			{
				obj = RuntimeServices.Coerce(obj, typeof(UnitDataBranchItem));
			}
			unitDataBranchItem = (UnitDataBranchItem)obj;
			if (unitDataBranchItem.type == type)
			{
				num++;
			}
		}
		array = new UnitDataBranchItem[num];
		num = 0;
		IEnumerator enumerator2 = transform.GetComponentsInChildren(typeof(UnitDataBranchItem), includeInactive: true).GetEnumerator();
		while (enumerator2.MoveNext())
		{
			object obj2 = enumerator2.Current;
			if (!(obj2 is UnitDataBranchItem))
			{
				obj2 = RuntimeServices.Coerce(obj2, typeof(UnitDataBranchItem));
			}
			unitDataBranchItem = (UnitDataBranchItem)obj2;
			if (unitDataBranchItem.type == type)
			{
				array.SetValue(unitDataBranchItem, num);
				num++;
			}
		}
		return array;
	}
}
