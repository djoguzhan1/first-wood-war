using System;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class BuildingUnit
{
	public string uniqueId;

	public int branch;

	public int level;

	[HideInInspector]
	private StorageUnit branchLevelInit;

	public int unitKDanger;

	public int iconIndex;

	[HideInInspector]
	public int unitsInGroup;

	[HideInInspector]
	public Vector3 offset;

	[HideInInspector]
	public int roadId;

	public int prefabBranchIndex;

	public int prefabUnitIndex;

	public int prefabDieBranchIndex;

	public int prefabDieUnitIndex;

	public int castleCount;

	public float productionSpeed;

	public PlayerResources cost;

	public PlayerResources upgradeCost;

	public PlayerResources dieCost;

	public BuildingUnitAttack attack;

	public BuildingUnitSpecial special;

	public BuildingUnitHealth health;

	public BuildingUnitDamage damage;

	public BuildingUnitMovement movement;

	public bool envNeutral;

	private bool _0024initialized__BuildingUnit_0024;

	public override StorageUnit branchLevel
	{
		get
		{
			if (RuntimeServices.EqualityOperator(branchLevelInit, null))
			{
				branchLevelInit = new StorageUnit(branch, level, UnitDataBranchType.Unit);
			}
			return branchLevelInit;
		}
	}

	public override int unitK
	{
		get
		{
			int num = 0;
			num = (int)((float)num + health.lifes);
			num = (int)((float)num + damage.from * damage.countInSecond);
			num = (int)((float)num + attack.maxRange);
			return num + unitKDanger;
		}
	}

	public override string prefabPath => "Prefabs/Units/Branch" + prefabBranchIndex + "/Unit" + prefabUnitIndex;

	public override string diePrefabPath => "Prefabs/Units/UnitsDie/DieBranch." + prefabDieBranchIndex + "." + prefabDieUnitIndex;

	public BuildingUnit(BuildingUnitAttack attack, BuildingUnitDamage damage)
	{
		if (!_0024initialized__BuildingUnit_0024)
		{
			unitsInGroup = 1;
			offset = Vector3.zero;
			castleCount = 1;
			_0024initialized__BuildingUnit_0024 = true;
		}
		if (attack != null && damage != null)
		{
			this.attack = new BuildingUnitAttack();
			this.attack.sightRange = attack.sightRange;
			this.attack.minRange = attack.minRange;
			this.attack.maxRange = attack.maxRange;
			this.damage = new BuildingUnitDamage();
			this.damage.from = damage.from;
			this.damage.to = damage.to;
			this.damage.countInSecond = damage.countInSecond;
		}
	}

	public BuildingUnit(BuildingUnit @params)
	{
		if (!_0024initialized__BuildingUnit_0024)
		{
			unitsInGroup = 1;
			offset = Vector3.zero;
			castleCount = 1;
			_0024initialized__BuildingUnit_0024 = true;
		}
		if (@params != null && !string.IsNullOrEmpty(@params.uniqueId))
		{
			unitKDanger = @params.unitKDanger;
			uniqueId = @params.uniqueId;
			branch = @params.branch;
			level = @params.level;
			prefabBranchIndex = @params.prefabBranchIndex;
			prefabUnitIndex = @params.prefabUnitIndex;
			productionSpeed = @params.productionSpeed;
			offset = @params.offset;
			roadId = @params.roadId;
			iconIndex = @params.iconIndex;
			castleCount = @params.castleCount;
			prefabDieBranchIndex = @params.prefabDieBranchIndex;
			prefabDieUnitIndex = @params.prefabDieUnitIndex;
			cost = @params.cost;
			dieCost = @params.dieCost;
			upgradeCost = @params.upgradeCost;
			special = new BuildingUnitSpecial(@params.special);
			attack = new BuildingUnitAttack();
			attack.sightRange = @params.attack.sightRange;
			attack.minRange = @params.attack.minRange;
			attack.maxRange = @params.attack.maxRange;
			health = new BuildingUnitHealth();
			health.lifes = @params.health.lifes;
			health.shield = @params.health.shield;
			health.regenerateCount = @params.health.regenerateCount;
			health.regenerateTime = @params.health.regenerateTime;
			damage = new BuildingUnitDamage();
			damage.from = @params.damage.from;
			damage.to = @params.damage.to;
			damage.countInSecond = @params.damage.countInSecond;
			movement = new BuildingUnitMovement();
			movement.speedFrom = @params.movement.speedFrom;
			movement.speedTo = @params.movement.speedTo;
			movement.angularSpeed = @params.movement.angularSpeed;
			movement.acceleration = @params.movement.acceleration;
			envNeutral = @params.envNeutral;
		}
	}

	public override string ToString()
	{
		return getUniqueId();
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
		return "unit" + iconIndex;
	}

	public virtual void addSpecial(SpecialItemConfig item)
	{
		special.list = special.list.AddItemToArray(item);
	}

	public virtual float getRelevance()
	{
		float num = health.lifes + damage.from * damage.countInSecond * attack.maxRange + (float)unitKDanger;
		return (num <= 0f) ? float.MaxValue : ((float)cost.wood / num);
	}
}
