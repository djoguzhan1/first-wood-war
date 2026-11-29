using System;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class UnitSpecial
{
	[NonSerialized]
	public static string critPrefab = "Crit";

	[NonSerialized]
	public static string hitDamagePrefab = "HitDamage";

	[NonSerialized]
	public static string rageDamagePrefab = "RageDamage";

	[NonSerialized]
	public static string blockDamagePrefab = "BlockDamage";

	[NonSerialized]
	public static string healingPrefab = "Healing";

	[NonSerialized]
	public static string healingRadiusPrefab = "HealingRadius";

	[NonSerialized]
	public static string teleportPrefab = "Teleport";

	[NonSerialized]
	public static string castUnitPrefab = "CastUnit";

	[NonSerialized]
	public static string captureUnitPrefab = "CaptureUnit";

	[NonSerialized]
	public static string uncaptureUnitPrefab = "UncaptureUnit";

	[NonSerialized]
	public static string resourcesOnKillPrefab = "ResourcesOnKill";

	[NonSerialized]
	public static string freezePrefab = "Freeze";

	public static bool chance(float value)
	{
		bool num = !(UnityEngine.Random.Range(1f, 100f) > value);
		if (num)
		{
			num = value > 0f;
		}
		return num;
	}

	public static bool filterUnit(StorageUnit unit, StorageUnit[] include, BuildingUnitSpecial.UnitFilter filter)
	{
		int result;
		if (filter == BuildingUnitSpecial.UnitFilter.None)
		{
			result = 1;
		}
		else
		{
			int num = 0;
			int length = include.Length;
			while (true)
			{
				if (num < length)
				{
					if (filter == BuildingUnitSpecial.UnitFilter.Branch && include[num].branch == unit.branch && (unit.type == UnitDataBranchType.Any || unit.type == include[num].type))
					{
						result = 1;
						break;
					}
					if (filter == BuildingUnitSpecial.UnitFilter.BranchAndLevel && include[num].branch == unit.branch && include[num].level == unit.level && (unit.type == UnitDataBranchType.Any || unit.type == include[num].type))
					{
						result = 1;
						break;
					}
					num++;
					continue;
				}
				result = 0;
				break;
			}
		}
		return (byte)result != 0;
	}

	public static void showSpecial(string name, Transform tr)
	{
		FirstWoodWar.Ekol2.Contracts.FwwEkol2VisualDispatch.NotifySpecial(name, tr);
	}

	public static SpecialItemConfig getSpecial(BuildingUnit currentUnit, BuildingUnitSpecial.Type type)
	{
		object result;
		if (RuntimeServices.EqualityOperator(currentUnit, null))
		{
			result = null;
		}
		else
		{
			BuildingUnitSpecial special = currentUnit.special;
			if (RuntimeServices.EqualityOperator(special, null))
			{
				result = null;
			}
			else if (special.list == null)
			{
				result = null;
			}
			else
			{
				int num = 0;
				while (true)
				{
					if (num < special.list.Length)
					{
						if (special.list[num] != null && special.list[num].type == type)
						{
							special.list[num].calc(currentUnit);
							result = (special.list[num].getResultChance() ? special.list[num] : null);
							break;
						}
						num++;
						continue;
					}
					result = null;
					break;
				}
			}
		}
		return (SpecialItemConfig)result;
	}

	public static SpecialItemConfig getAuraSpeed(BuildingUnit currentUnit)
	{
		return getSpecial(currentUnit, BuildingUnitSpecial.Type.AuraSpeed);
	}

	public static SpecialItemConfig getAuraDamage(BuildingUnit currentUnit)
	{
		return getSpecial(currentUnit, BuildingUnitSpecial.Type.AuraDamage);
	}

	public static SpecialItemConfig getAuraShield(BuildingUnit currentUnit)
	{
		return getSpecial(currentUnit, BuildingUnitSpecial.Type.AuraShield);
	}

	public static SpecialItemConfig getFreeze(BuildingUnit currentUnit)
	{
		return getSpecial(currentUnit, BuildingUnitSpecial.Type.Freeze);
	}

	public static SpecialItemConfig getTeleport(BuildingUnit currentUnit)
	{
		return getSpecial(currentUnit, BuildingUnitSpecial.Type.Teleport);
	}

	public static SpecialItemConfig getHealing(BuildingUnit currentUnit, float damage, float enemyLifes)
	{
		SpecialItemConfig special = getSpecial(currentUnit, BuildingUnitSpecial.Type.Healing);
		object result;
		if (special == null)
		{
			result = null;
		}
		else
		{
			if (special.getResultChance())
			{
				special.calcSpecial(currentUnit, damage, enemyLifes);
			}
			result = special;
		}
		return (SpecialItemConfig)result;
	}

	public static SpecialItemConfig getHitDamage(BuildingUnit currentUnit, StorageUnit enemyUnit)
	{
		SpecialItemConfig special = getSpecial(currentUnit, BuildingUnitSpecial.Type.Hit);
		object result;
		if (special == null)
		{
			result = null;
		}
		else
		{
			if (special.getResultChance())
			{
				special.calcSpecial(currentUnit, enemyUnit);
			}
			result = special;
		}
		return (SpecialItemConfig)result;
	}

	public static SpecialItemConfig getResourcesOnKill(BuildingUnit currentUnit, float damage, float enemyLifes)
	{
		SpecialItemConfig special = getSpecial(currentUnit, BuildingUnitSpecial.Type.Resources);
		object result;
		if (special == null)
		{
			result = null;
		}
		else
		{
			if (special.getResultChance())
			{
				special.calcSpecial(currentUnit, damage, enemyLifes);
			}
			result = special;
		}
		return (SpecialItemConfig)result;
	}

	public static SpecialItemConfig getBlockDamage(BuildingUnit currentUnit, StorageUnit enemyUnit)
	{
		SpecialItemConfig special = getSpecial(currentUnit, BuildingUnitSpecial.Type.Block);
		object result;
		if (special == null)
		{
			result = null;
		}
		else
		{
			if (special.getResultChance())
			{
				special.calcSpecial(currentUnit, enemyUnit);
			}
			result = special;
		}
		return (SpecialItemConfig)result;
	}

	public static SpecialItemConfig getRageDamage(BuildingUnit currentUnit, float lifesMax)
	{
		SpecialItemConfig special = getSpecial(currentUnit, BuildingUnitSpecial.Type.Rage);
		object result;
		if (special == null)
		{
			result = null;
		}
		else
		{
			if (special.getResultChance())
			{
				special.calcSpecial(currentUnit, lifesMax);
			}
			result = special;
		}
		return (SpecialItemConfig)result;
	}

	public static SpecialItemConfig getHealingFriends(BuildingUnit currentUnit)
	{
		return getSpecial(currentUnit, BuildingUnitSpecial.Type.HealingFriends);
	}

	public static SpecialItemConfig getCastUnit(BuildingUnit currentUnit)
	{
		return getSpecial(currentUnit, BuildingUnitSpecial.Type.CreateUnit);
	}

	public static SpecialItemConfig getCaptureUnit(BuildingUnit currentUnit)
	{
		return getSpecial(currentUnit, BuildingUnitSpecial.Type.Capture);
	}

	public static SpecialItemConfig getUncaptureUnit(BuildingUnit currentUnit)
	{
		return getSpecial(currentUnit, BuildingUnitSpecial.Type.BlockCapture);
	}
}
