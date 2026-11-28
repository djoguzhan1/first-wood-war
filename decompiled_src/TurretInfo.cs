using System;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class TurretInfo
{
	public string uniqueId;

	public int branch;

	public int level;

	public int iconIndex;

	public int prefabBranchIndex;

	public int prefabUnitIndex;

	public PlayerResources cost;

	public PlayerResources upgradeCost;

	public PlayerResources dieCost;

	public float buildingTime;

	public float destroyTime;

	public BuildingUnitHealth health;

	public BuildingUnitAttack attack;

	public BuildingUnitDamage damage;

	[HideInInspector]
	public int playerId;

	[HideInInspector]
	public Vector3 objectPosition;

	[HideInInspector]
	public Quaternion objectRotation;

	public BuildingMain buildingMain;

	public VillageMain villageMain;

	public BuildingPlace place;

	[HideInInspector]
	public int fullCost;

	public override string prefabPath => "Prefabs/Buildings/Turrets/Branch" + prefabBranchIndex + "/Turret" + prefabUnitIndex;

	public TurretInfo(TurretInfo turretInfo, int fullCost)
	{
		destroyTime = 3f;
		if (turretInfo != null)
		{
			if (Players._players.test)
			{
				this.fullCost = 100;
			}
			else
			{
				this.fullCost = fullCost + ((!RuntimeServices.EqualityOperator(turretInfo.upgradeCost, null) && turretInfo.upgradeCost.wood != 0) ? turretInfo.upgradeCost.wood : turretInfo.cost.wood);
			}
			uniqueId = turretInfo.uniqueId;
			branch = turretInfo.branch;
			level = turretInfo.level;
			prefabBranchIndex = turretInfo.prefabBranchIndex;
			prefabUnitIndex = turretInfo.prefabUnitIndex;
			cost = turretInfo.cost;
			iconIndex = turretInfo.iconIndex;
			upgradeCost = turretInfo.upgradeCost;
			dieCost = turretInfo.dieCost;
			buildingTime = turretInfo.buildingTime;
			destroyTime = turretInfo.destroyTime;
			playerId = turretInfo.playerId;
			objectPosition = turretInfo.objectPosition;
			objectRotation = turretInfo.objectRotation;
			buildingMain = turretInfo.buildingMain;
			villageMain = turretInfo.villageMain;
			place = turretInfo.place;
			attack = turretInfo.attack;
			damage = turretInfo.damage;
			health = turretInfo.health;
		}
	}

	public virtual string getUniqueId()
	{
		return uniqueId;
	}

	public virtual string icon()
	{
		return icon(1);
	}

	public virtual string icon(int playerId)
	{
		return "tower" + iconIndex;
	}

	public virtual int getFullCost()
	{
		return fullCost;
	}

	public virtual int getRepairCost()
	{
		int result;
		if (!buildingMain)
		{
			result = 0;
		}
		else
		{
			float num = 100f - getLifesProc();
			int num2 = ((upgradeCost.wood != 0) ? upgradeCost.wood : cost.wood);
			result = Mathf.CeilToInt((float)num2 * num / 100f);
		}
		return result;
	}

	public virtual float getLifesProc()
	{
		return buildingMain ? (100f * buildingMain.lifes / buildingMain.lifesMax) : 100f;
	}
}
