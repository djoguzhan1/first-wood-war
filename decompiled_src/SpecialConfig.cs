using System;
using System.Collections.Generic;
using UnityEngine;

[Serializable]
public class SpecialConfig : MonoBehaviourExt
{
	[NonSerialized]
	private static SpecialConfig instance;

	public SpecialItemConfig[] items;

	public bool collected;

	public static SpecialItemConfig getItem(int index)
	{
		int num = 0;
		object result;
		while (true)
		{
			if (num < instance.items.Length)
			{
				if (instance.items[num].index == index)
				{
					result = instance.items[num];
					break;
				}
				num++;
				continue;
			}
			result = null;
			break;
		}
		return (SpecialItemConfig)result;
	}

	public static SpecialItemConfig[] getItems(UnitDataBranchItem unit, List<SpecialItemConfig> unitSpecial)
	{
		List<SpecialItemConfig> list = new List<SpecialItemConfig>();
		if (unit.type == UnitDataBranchType.Unit)
		{
			BuildingUnit unitData = unit.getUnitData();
			int length = unitData.special.canBuyList.Length;
			for (int i = 0; i < length; i++)
			{
				if (unitData.special.canBuyList[i].checkLinked(unitSpecial))
				{
					list.Add(unitData.special.canBuyList[i]);
				}
			}
		}
		return list.ToArray();
	}

	public virtual void OnEnable()
	{
	}

	public virtual void Start()
	{
		UnityEngine.Object.DontDestroyOnLoad(this);
		instance = this;
	}
}
