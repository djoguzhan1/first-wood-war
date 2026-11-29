using System;
using System.Collections;
using System.Collections.Generic;
using Boo.Lang.Runtime;
using UnityEngine;
using UnityScript.Lang;

[Serializable]
public class GlobalUnitList : MonoBehaviourExt
{
	[NonSerialized]
	private static Hashtable unitsList = new Hashtable();

	[NonSerialized]
	private static Hashtable towersList = new Hashtable();

	[NonSerialized]
	private static Hashtable magicList = new Hashtable();

	[NonSerialized]
	private static StorageUnit[] allUnits;

	[NonSerialized]
	public static UnitDataMain unitDataConfig;

	public static StorageUnit[] getAllUnits()
	{
		if (allUnits == null)
		{
			generateAllUnits();
		}
		return allUnits;
	}

	private static void generateAllUnits()
	{
		if (!RuntimeServices.EqualityOperator(allUnits, null))
		{
			return;
		}
		UnitDataBranchItem unitDataBranchItem = null;
		Dictionary<string, UnitDataBranchItem> dictionary = new Dictionary<string, UnitDataBranchItem>();
		StorageUnit storageUnit = null;
		string empty = string.Empty;
		IEnumerator enumerator = UnityRuntimeServices.GetEnumerator(unitsList.Values);
		while (enumerator.MoveNext())
		{
			object current = enumerator.Current;
			unitDataBranchItem = current as UnitDataBranchItem;
			UnityRuntimeServices.Update(enumerator, current);
			if (unitDataBranchItem != null && unitDataBranchItem.unitData.branch <= 15)
			{
				empty = unitDataBranchItem.type + "." + unitDataBranchItem.unitData.branch;
				if (!dictionary.ContainsKey(empty))
				{
					dictionary.Add(empty, unitDataBranchItem);
				}
				else if (dictionary[empty].unitData.level < unitDataBranchItem.unitData.level)
				{
					dictionary[empty] = unitDataBranchItem;
				}
			}
		}
		IEnumerator enumerator2 = UnityRuntimeServices.GetEnumerator(towersList.Values);
		while (enumerator2.MoveNext())
		{
			object current2 = enumerator2.Current;
			unitDataBranchItem = current2 as UnitDataBranchItem;
			UnityRuntimeServices.Update(enumerator2, current2);
			if (unitDataBranchItem != null && unitDataBranchItem.towerData.branch <= 15)
			{
				empty = unitDataBranchItem.type + "." + unitDataBranchItem.towerData.branch;
				if (!dictionary.ContainsKey(empty))
				{
					dictionary.Add(empty, unitDataBranchItem);
				}
				else if (dictionary[empty].towerData.level < unitDataBranchItem.towerData.level)
				{
					dictionary[empty] = unitDataBranchItem;
				}
			}
		}
		IEnumerator enumerator3 = UnityRuntimeServices.GetEnumerator(magicList.Values);
		while (enumerator3.MoveNext())
		{
			object current3 = enumerator3.Current;
			unitDataBranchItem = current3 as UnitDataBranchItem;
			UnityRuntimeServices.Update(enumerator3, current3);
			if (unitDataBranchItem != null && unitDataBranchItem.magicData.branch <= 15)
			{
				empty = unitDataBranchItem.type + "." + unitDataBranchItem.magicData.branch;
				if (!dictionary.ContainsKey(empty))
				{
					dictionary.Add(empty, unitDataBranchItem);
				}
				else if (dictionary[empty].magicData.level < unitDataBranchItem.magicData.level)
				{
					dictionary[empty] = unitDataBranchItem;
				}
			}
		}
		allUnits = new StorageUnit[dictionary.Count];
		int num = 0;
		IEnumerator enumerator4 = UnityRuntimeServices.GetEnumerator(dictionary);
		while (enumerator4.MoveNext())
		{
			KeyValuePair<string, UnitDataBranchItem> keyValuePair = (KeyValuePair<string, UnitDataBranchItem>)enumerator4.Current;
			UnitDataBranchType type = keyValuePair.Value.type;
			UnityRuntimeServices.Update(enumerator4, keyValuePair);
			switch (type)
			{
			case UnitDataBranchType.Unit:
				allUnits[num] = new StorageUnit(keyValuePair.Value.unitData);
				UnityRuntimeServices.Update(enumerator4, keyValuePair);
				break;
			case UnitDataBranchType.Tower:
				allUnits[num] = new StorageUnit(keyValuePair.Value.towerData.branch, keyValuePair.Value.towerData.level, keyValuePair.Value.type);
				UnityRuntimeServices.Update(enumerator4, keyValuePair);
				break;
			case UnitDataBranchType.Magic:
				allUnits[num] = new StorageUnit(keyValuePair.Value.magicData.branch, keyValuePair.Value.magicData.level, keyValuePair.Value.type);
				UnityRuntimeServices.Update(enumerator4, keyValuePair);
				break;
			}
			num++;
		}
	}

	public static bool isConfig()
	{
		return (unitDataConfig != null) ? true : false;
	}

	public static string convertToUID(int branch, int level)
	{
		return branch + "-" + level;
	}

	public static bool checkDown(bool armyDefaultCanBuild, StorageUnit stor, StorageUnit check, UnitDataBranchType type)
	{
		return checkDown(armyDefaultCanBuild, stor, check.branch, check.level, type);
	}

	public static bool checkDown(bool armyDefaultCanBuild, StorageUnit stor, int checkBranch, int checkLevel, UnitDataBranchType type)
	{
		int result;
		if (armyDefaultCanBuild)
		{
			result = ((stor.branch == checkBranch && stor.level == checkLevel && stor.type == type) ? 1 : 0);
		}
		else if (!armyDefaultCanBuild && stor.branch == checkBranch && stor.level == checkLevel && stor.type == type)
		{
			result = 1;
		}
		else
		{
			switch (type)
			{
			case UnitDataBranchType.Unit:
			{
				UnitDataBranchItem unitItemData = getUnitItemData(stor.branch, stor.level);
				result = (unitItemData.checkDown(checkBranch, checkLevel, type) ? 1 : 0);
				break;
			}
			case UnitDataBranchType.Tower:
			{
				UnitDataBranchItem towerItemData = getTowerItemData(stor.branch, stor.level);
				result = (towerItemData.checkDown(checkBranch, checkLevel, type) ? 1 : 0);
				break;
			}
			default:
				result = 0;
				break;
			}
		}
		return (byte)result != 0;
	}

	public static UnitDataBranchItem[] getFirstUnit()
	{
		UnitDataBranch unitDataBranch = null;
		int num = 0;
		Transform transform = unitDataConfig.unitsObjectBranches.transform;
		IEnumerator enumerator = transform.GetComponentsInChildren(typeof(UnitDataBranch), includeInactive: true).GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is UnitDataBranch))
			{
				obj = RuntimeServices.Coerce(obj, typeof(UnitDataBranch));
			}
			unitDataBranch = (UnitDataBranch)obj;
			if (unitDataBranch.transform.parent == transform && unitDataBranch.visible)
			{
				num++;
			}
		}
		UnitDataBranchItem[] array = new UnitDataBranchItem[num];
		num = 0;
		IEnumerator enumerator2 = transform.GetComponentsInChildren(typeof(UnitDataBranch), includeInactive: true).GetEnumerator();
		while (enumerator2.MoveNext())
		{
			object obj2 = enumerator2.Current;
			if (!(obj2 is UnitDataBranch))
			{
				obj2 = RuntimeServices.Coerce(obj2, typeof(UnitDataBranch));
			}
			unitDataBranch = (UnitDataBranch)obj2;
			if (unitDataBranch.transform.parent == transform && unitDataBranch.visible)
			{
				array[num] = unitDataBranch.GetComponentsInChildren(typeof(UnitDataBranchItem), includeInactive: true)[0] as UnitDataBranchItem;
				num++;
			}
		}
		return array;
	}

	public static UnitDataBranchItem[] getFirstTower()
	{
		UnitDataBranch unitDataBranch = null;
		int num = 0;
		Transform transform = unitDataConfig.towersObjectBranches.transform;
		IEnumerator enumerator = transform.GetComponentsInChildren(typeof(UnitDataBranch), includeInactive: true).GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is UnitDataBranch))
			{
				obj = RuntimeServices.Coerce(obj, typeof(UnitDataBranch));
			}
			unitDataBranch = (UnitDataBranch)obj;
			if (unitDataBranch.transform.parent == transform && unitDataBranch.visible)
			{
				num++;
			}
		}
		UnitDataBranchItem[] array = new UnitDataBranchItem[num];
		num = 0;
		IEnumerator enumerator2 = transform.GetComponentsInChildren(typeof(UnitDataBranch), includeInactive: true).GetEnumerator();
		while (enumerator2.MoveNext())
		{
			object obj2 = enumerator2.Current;
			if (!(obj2 is UnitDataBranch))
			{
				obj2 = RuntimeServices.Coerce(obj2, typeof(UnitDataBranch));
			}
			unitDataBranch = (UnitDataBranch)obj2;
			if (unitDataBranch.transform.parent == transform && unitDataBranch.visible)
			{
				array[num] = unitDataBranch.GetComponentsInChildren(typeof(UnitDataBranchItem), includeInactive: true)[0] as UnitDataBranchItem;
				num++;
			}
		}
		return array;
	}

	public static UnitDataBranchItem[] getFirstMagic()
	{
		UnitDataBranch unitDataBranch = null;
		int num = 0;
		Transform transform = unitDataConfig.magicObjectBranches.transform;
		IEnumerator enumerator = transform.GetComponentsInChildren(typeof(UnitDataBranch), includeInactive: true).GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is UnitDataBranch))
			{
				obj = RuntimeServices.Coerce(obj, typeof(UnitDataBranch));
			}
			unitDataBranch = (UnitDataBranch)obj;
			if (unitDataBranch.transform.parent == transform)
			{
				num++;
			}
		}
		UnitDataBranchItem[] array = new UnitDataBranchItem[num];
		num = 0;
		IEnumerator enumerator2 = transform.GetComponentsInChildren(typeof(UnitDataBranch), includeInactive: true).GetEnumerator();
		while (enumerator2.MoveNext())
		{
			object obj2 = enumerator2.Current;
			if (!(obj2 is UnitDataBranch))
			{
				obj2 = RuntimeServices.Coerce(obj2, typeof(UnitDataBranch));
			}
			unitDataBranch = (UnitDataBranch)obj2;
			if (unitDataBranch.transform.parent == transform)
			{
				array[num] = unitDataBranch.GetComponentsInChildren(typeof(UnitDataBranchItem), includeInactive: true)[0] as UnitDataBranchItem;
				num++;
			}
		}
		return array;
	}

	public static void generateList(UnitDataBranchType type)
	{
		if (!unitDataConfig)
		{
			return;
		}
		UnitDataBranchItem unitDataBranchItem = null;
		string empty = string.Empty;
		UnitDataBranchItem[] array = unitDataConfig.generateList(type) as UnitDataBranchItem[];
		if (type == UnitDataBranchType.Unit)
		{
			IEnumerator enumerator = array.GetEnumerator();
			while (enumerator.MoveNext())
			{
				object obj = enumerator.Current;
				if (!(obj is UnitDataBranchItem))
				{
					obj = RuntimeServices.Coerce(obj, typeof(UnitDataBranchItem));
				}
				unitDataBranchItem = (UnitDataBranchItem)obj;
				empty = unitDataBranchItem.getUniqueId(type);
				if (!unitsList.ContainsKey(empty))
				{
					unitsList.Add(empty, unitDataBranchItem);
				}
			}
		}
		if (type == UnitDataBranchType.Tower)
		{
			IEnumerator enumerator2 = array.GetEnumerator();
			while (enumerator2.MoveNext())
			{
				object obj2 = enumerator2.Current;
				if (!(obj2 is UnitDataBranchItem))
				{
					obj2 = RuntimeServices.Coerce(obj2, typeof(UnitDataBranchItem));
				}
				unitDataBranchItem = (UnitDataBranchItem)obj2;
				empty = unitDataBranchItem.getUniqueId(type);
				if (!towersList.ContainsKey(empty))
				{
					towersList.Add(empty, unitDataBranchItem);
				}
			}
		}
		if (type != UnitDataBranchType.Magic)
		{
			return;
		}
		IEnumerator enumerator3 = array.GetEnumerator();
		while (enumerator3.MoveNext())
		{
			object obj3 = enumerator3.Current;
			if (!(obj3 is UnitDataBranchItem))
			{
				obj3 = RuntimeServices.Coerce(obj3, typeof(UnitDataBranchItem));
			}
			unitDataBranchItem = (UnitDataBranchItem)obj3;
			empty = unitDataBranchItem.getUniqueId(type);
			if (!magicList.ContainsKey(empty))
			{
				magicList.Add(empty, unitDataBranchItem);
			}
		}
	}

	public static int getTowerCount()
	{
		return 0;
	}

	public static int getTowerBranchCount(int branch)
	{
		return 0;
	}

	public static int getUnitCount()
	{
		return 0;
	}

	public static int getUnitBranchCount(int branch)
	{
		return 0;
	}

	public static void onUnitBuild(UnitDataBranchItem unit, int playerId)
	{
		unit.addUnit(playerId);
	}

	public static void onUnitDestroy(UnitDataBranchItem unit, int playerId)
	{
		unit.deleteUnit(playerId);
	}

	public static BuildingUnit getNextUnit(string uid)
	{
		UnitDataBranchItem unitItemData = getUnitItemData(uid);
		return (!(unitItemData != null) || !unitItemData.unitDataBranchTop.visible) ? null : unitItemData.getNextBranchItem().getUnitData();
	}

	public static bool maxBranchLimit(UnitDataBranchItem unit, int playerId)
	{
		int unitCount = unit.getUnitCount(playerId);
		int maxUnitCount = unit.maxUnitCount;
		return (unitCount >= maxUnitCount) ? true : false;
	}

	public static BuildingUnit getUnit(int branch, int level)
	{
		UnitDataBranchItem unitItemData = getUnitItemData(branch, level);
		return (!unitItemData) ? new BuildingUnit(null) : unitItemData.getUnitData();
	}

	public static TurretInfo getTower(int branch, int level)
	{
		UnitDataBranchItem towerItemData = getTowerItemData(branch, level);
		return (!towerItemData) ? new TurretInfo(null, 0) : towerItemData.getTowerData();
	}

	public static MagicEffect getMagic(int branch, int level)
	{
		UnitDataBranchItem magicItemData = getMagicItemData(branch, level);
		return (!magicItemData) ? new MagicEffect(null, isEnemyTerritory: false) : magicItemData.getMagicData();
	}

	public static BuildingUnit getUnit(string uid)
	{
		UnitDataBranchItem unitItemData = getUnitItemData(uid);
		return (!unitItemData) ? new BuildingUnit(null) : unitItemData.getUnitData();
	}

	public static TurretInfo getTower(string uid)
	{
		UnitDataBranchItem towerItemData = getTowerItemData(uid);
		return (!towerItemData) ? new TurretInfo(null, 0) : towerItemData.getTowerData();
	}

	public static MagicEffect getMagic(string uid)
	{
		UnitDataBranchItem magicItemData = getMagicItemData(uid);
		return (!magicItemData) ? new MagicEffect(null, isEnemyTerritory: false) : magicItemData.getMagicData();
	}

	public static BuildingUnit getUnit(StorageBranch stBranch)
	{
		return getUnit(stBranch.branchItem.getUniqueId());
	}

	public static TurretInfo getTower(StorageBranch stBranch)
	{
		return getTower(stBranch.branchItem.getUniqueId());
	}

	public static MagicEffect getMagic(StorageBranch stBranch)
	{
		return getMagic(stBranch.branchItem.getUniqueId());
	}

	public static UnitDataBranchItem getItemData(int branch, int level, UnitDataBranchType type)
	{
		string uid = convertToUID(branch, level);
		return type switch
		{
			UnitDataBranchType.Unit => getUnitItemData(uid), 
			UnitDataBranchType.Tower => getTowerItemData(uid), 
			UnitDataBranchType.Magic => getMagicItemData(uid), 
			_ => null, 
		};
	}

	public static UnitDataBranchItem getUnitItemData(string uid)
	{
		return unitsList[uid] as UnitDataBranchItem;
	}

	public static UnitDataBranchItem getTowerItemData(string uid)
	{
		return towersList[uid] as UnitDataBranchItem;
	}

	public static UnitDataBranchItem getMagicItemData(string uid)
	{
		return magicList[uid] as UnitDataBranchItem;
	}

	public static UnitDataBranchItem getUnitItemData(int branch, int level)
	{
		return unitsList[convertToUID(branch, level)] as UnitDataBranchItem;
	}

	public static UnitDataBranchItem getTowerItemData(int branch, int level)
	{
		return towersList[convertToUID(branch, level)] as UnitDataBranchItem;
	}

	public static UnitDataBranchItem getMagicItemData(int branch, int level)
	{
		return magicList[convertToUID(branch, level)] as UnitDataBranchItem;
	}

	public static string getUnitIcon(StorageUnit unit)
	{
		UnitDataBranchItem unitDataBranchItem = null;
		if (unit.type == UnitDataBranchType.Unit)
		{
			unitDataBranchItem = getUnitItemData(unit.branch, unit.level) as UnitDataBranchItem;
		}
		if (unit.type == UnitDataBranchType.Tower)
		{
			unitDataBranchItem = getTowerItemData(unit.branch, unit.level) as UnitDataBranchItem;
		}
		if (unit.type == UnitDataBranchType.Magic)
		{
			unitDataBranchItem = getMagicItemData(unit.branch, unit.level) as UnitDataBranchItem;
		}
		return unitDataBranchItem.getIconIndex(unit.type);
	}
}
