using System;
using System.Collections.Generic;
using UnityEngine;

[Serializable]
public class SpecialItemConfig : LocalizationSystem
{
	public int index;

	public string icon;

	public PlayerResources cost;

	public StorageUnit[] notForUnits;

	public SpecialItemConfig[] linkedItems;

	public BuildingUnitSpecial.Type type;

	public float specialChance;

	public BuildingUnitSpecial.ValueType specialValueType;

	public float specialValue;

	public float specialRadius;

	public bool randomUnit;

	public BuildingUnitSpecial.UnitFilter unitFilter;

	public StorageUnit[] units;

	public BuildingUnitSpecial.HitType actionType;

	public PlayerResources actionResources;

	private bool calcSpecialResultChance;

	private int calcUnit;

	private bool calcResultChance;

	public SpecialItemConfig()
	{
		specialValueType = BuildingUnitSpecial.ValueType.Percent;
		randomUnit = true;
		unitFilter = BuildingUnitSpecial.UnitFilter.None;
		actionType = BuildingUnitSpecial.HitType.OnKill;
		calcUnit = -1;
	}

	public virtual PlayerResources getResources()
	{
		return actionResources;
	}

	public virtual StorageUnit getUnit()
	{
		if (calcUnit < 0)
		{
			calcUnit = 0;
		}
		if (calcUnit >= units.Length)
		{
			calcUnit = units.Length;
		}
		return units[calcUnit];
	}

	public virtual float getValue()
	{
		return specialValue;
	}

	public virtual float getValue(float value)
	{
		return (specialValueType != BuildingUnitSpecial.ValueType.AsDefined) ? Math.pc(value, specialValue) : specialValue;
	}

	public virtual float getRadius()
	{
		return specialRadius;
	}

	public virtual bool getResultChance()
	{
		return calcResultChance;
	}

	public virtual bool getSpecialResultChance()
	{
		return calcSpecialResultChance;
	}

	public virtual void calcSpecial(BuildingUnit currentUnit, float lifesMax)
	{
		bool flag = false;
		BuildingUnitSpecial.Type type = this.type;
		if (type == BuildingUnitSpecial.Type.Rage)
		{
			float percent = Math.getPercent(lifesMax, currentUnit.health.lifes);
			if (!(percent > 50f))
			{
				flag = true;
			}
		}
		calcSpecialResultChance = flag;
	}

	public virtual void calcSpecial(BuildingUnit currentUnit, StorageUnit enemyUnit)
	{
		bool flag = false;
		BuildingUnitSpecial.Type type = this.type;
		if ((type == BuildingUnitSpecial.Type.Block || type == BuildingUnitSpecial.Type.Hit) && UnitSpecial.filterUnit(enemyUnit, units, unitFilter))
		{
			flag = true;
		}
		calcSpecialResultChance = flag;
	}

	public virtual void calcSpecial(BuildingUnit currentUnit, float damage, float enemyLifes)
	{
		bool flag = false;
		BuildingUnitSpecial.Type type = this.type;
		if (type == BuildingUnitSpecial.Type.Resources || type == BuildingUnitSpecial.Type.Healing)
		{
			if (!(enemyLifes - damage > 0f) && actionType == BuildingUnitSpecial.HitType.OnKill)
			{
				flag = true;
			}
			if (!(enemyLifes - damage <= 0f) && actionType == BuildingUnitSpecial.HitType.OnHit)
			{
				flag = true;
			}
		}
		calcSpecialResultChance = flag;
	}

	public virtual void calc(BuildingUnit unit)
	{
		bool flag = UnitSpecial.chance(specialChance);
		BuildingUnitSpecial.Type type = this.type;
		if (type == BuildingUnitSpecial.Type.CreateUnit && flag)
		{
			if (randomUnit)
			{
				calcUnit = UnityEngine.Random.Range(0, units.Length);
			}
			else
			{
				calcUnit++;
				if (calcUnit >= units.Length)
				{
					calcUnit = 0;
				}
			}
		}
		calcResultChance = flag;
	}

	public virtual bool checkLinked(List<SpecialItemConfig> unitSpecial)
	{
		int num = 0;
		int result;
		while (true)
		{
			if (num < unitSpecial.Count)
			{
				int num2 = 0;
				while (num2 < unitSpecial[num].linkedItems.Length)
				{
					if (unitSpecial[num].linkedItems[num2].index != index)
					{
						num2++;
						continue;
					}
					goto IL_002c;
				}
				num++;
				continue;
			}
			result = 1;
			break;
			IL_002c:
			result = 0;
			break;
		}
		return (byte)result != 0;
	}
}
