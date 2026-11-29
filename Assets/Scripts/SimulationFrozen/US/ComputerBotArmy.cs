using System;
using System.Collections;
using Boo.Lang.Runtime;
using CompilerGenerated;
using UnityEngine;
using UnityScript.Lang;

[Serializable]
public class ComputerBotArmy : ComputerBot
{
	[Serializable]
	public enum Type
	{
		Unit,
		Tower
	}

	[Serializable]
	public enum Tactics
	{
		Wait,
		WaitUpgrade,
		UpgradeUnit,
		UnlockUnit,
		BuildUnit,
		UpgradeTower,
		BuildTower
	}

	[Serializable]
	private class ItemSelector
	{
		public UnitDataBranchItem item;

		public float acc;

		public int upgradeIndex;

		public int uiIndex;

		public int cost;
	}

	[Serializable]
	private class BuildSelectionResult
	{
		public UnitDataBranchItem item;

		public bool waitForMoney;
	}

	[Serializable]
	private class UpgradeSelectionResult
	{
		public UnitDataBranchItem item;

		public int upgradeIndex;

		public bool waitForMoney;
	}

	public int decisionIndex;

	public ComputerBotDecision tempDecision;

	private bool buildUnitGroupKMaked;

	private bool upgradeUnitGroupKMaked;

	private bool towersUnitKMaked;

	public bool waitDecision;

	public float waitTime;

	public Tactics tactics;

	public float[] skirmishCosts;

	public float decCostPerc;

	private int buildAccum;

	private bool firstBuilt;

	public int waitUpgradeTries;

	private int lastUnitIndex;

	public UnitDataBranchItem lastSelectedBuild;

	public int lastSelectedCount;

	public UnitDataBranchItem buildLock;

	public ComputerBotArmy()
	{
		tactics = Tactics.Wait;
		skirmishCosts = new float[6];
		decCostPerc = 0.2f;
	}

	private UnitDataBranchItem getSatisfyingBuildUnit(float myK, float enemyK)
	{
		object result;
		if (myK == 0f)
		{
			firstBuilt = true;
			UnitDataBranchItem unitDataBranchItem = buildingMain.buildingUnits[0];
			unitDataBranchItem.setUiIndex(0);
			result = unitDataBranchItem;
		}
		else
		{
			result = null;
		}
		return (UnitDataBranchItem)result;
	}

	public virtual void Awake()
	{
		decCostPerc = ((!NetworkSolutionView.skirmishMode) ? 0.2f : UnityEngine.Random.Range(0.1f, 0.25f));
		skirmishCosts = new float[6];
		for (int i = 0; i < skirmishCosts.Length; i++)
		{
			if (NetworkSolutionView.skirmishMode)
			{
				skirmishCosts[i] = UnityEngine.Random.Range(1f, 3f);
			}
			else
			{
				skirmishCosts[i] = 1f;
			}
		}
	}

	public virtual int GetDecisionPrior()
	{
		int num = 0;
		ComputerBotDecision computerBotDecision = new ComputerBotDecision();
		float myUnitsK = getMyUnitsK();
		float enemyUnitsK = getEnemyUnitsK();
		int upgradeUnitIndex = 0;
		if (tactics != Tactics.WaitUpgrade || ++waitUpgradeTries == 3)
		{
			waitUpgradeTries = 0;
			tactics = Tactics.Wait;
		}
		UnitDataBranchItem unitDataBranchItem = null;
		unitDataBranchItem = getSatisfyingBuildUnit(myUnitsK, enemyUnitsK);
		if (unitDataBranchItem != null)
		{
			tactics = Tactics.BuildUnit;
		}
		else
		{
			UpgradeSelectionResult unitObjectForUpgrade = getUnitObjectForUpgrade();
			if (unitObjectForUpgrade.item != null)
			{
				tactics = Tactics.UpgradeUnit;
				unitDataBranchItem = unitObjectForUpgrade.item;
				upgradeUnitIndex = unitObjectForUpgrade.upgradeIndex;
				if (unitObjectForUpgrade.waitForMoney)
				{
					tactics = Tactics.WaitUpgrade;
				}
			}
			else if (tactics != Tactics.WaitUpgrade)
			{
				BuildSelectionResult unitObjectForBuild = getUnitObjectForBuild();
				if (unitObjectForBuild.item != null)
				{
					unitDataBranchItem = unitObjectForBuild.item;
					tactics = Tactics.BuildUnit;
				}
				if (unitObjectForBuild.waitForMoney)
				{
					tactics = Tactics.WaitUpgrade;
				}
			}
			else
			{
				tactics = Tactics.Wait;
			}
		}
		switch (tactics)
		{
		case Tactics.BuildUnit:
			computerBotDecision.unitBranch = unitDataBranchItem;
			computerBotDecision = TempDecision(computerBotDecision, Type.Unit, null, -1);
			computerBotDecision.prior = 100;
			break;
		case Tactics.UpgradeUnit:
			computerBotDecision.unitBranch = unitDataBranchItem;
			computerBotDecision.upgradeUnitIndex = upgradeUnitIndex;
			computerBotDecision = TempDecision(computerBotDecision, Type.Unit, null, 1);
			computerBotDecision.prior = 100;
			break;
		}
		int num2 = 0;
		int num3 = 0;
		bool flag = false;
		ComputerBotDecision computerBotDecision2 = new ComputerBotDecision();
		if (tactics == Tactics.Wait || tactics == Tactics.WaitUpgrade)
		{
			BuildingPlace buildingPlace = null;
			int itemIndex = default(int);
			collectVillages();
			if (myVillages.Length > 0)
			{
				VillageMain villageMain = null;
				int num4 = 0;
				for (num2 = 0; num2 < myVillages.Length; num2++)
				{
					if (myVillages[num2].type == VillageType.Village)
					{
						num3++;
					}
					if (myVillages[num2].level > num4 && myVillages[num2].canUpgrade && (myVillages[num2].level < myVillages[num2].maxUpgrade || myVillages[num2].maxUpgrade == 0))
					{
						villageMain = myVillages[num2];
					}
				}
				if (villageMain == null)
				{
					villageMain = myVillages[UnityEngine.Random.Range(0, myVillages.Length)];
				}
				if (villageMain != null && num3 != 0)
				{
					BuildingPlace[] buildingPlaces = villageMain.buildingPlaces;
					if (!RuntimeServices.EqualityOperator(buildingPlaces, null) && buildingPlaces.Length > 0)
					{
						for (num2 = 0; num2 < buildingPlaces.Length; num2++)
						{
							buildingPlace = buildingPlaces[num2];
							if (buildingPlace.playerIdCanCatch != playerId)
							{
								continue;
							}
							if (buildingPlace.canBuild(playerId))
							{
								int num5 = 3;
								while (num5 > 0 && (!canBuild(num5, 0, UnitDataBranchType.Tower) || UnityEngine.Random.Range(0, 100) <= 40))
								{
									num5--;
								}
								if (canBuild(num5, 0, UnitDataBranchType.Tower))
								{
									itemIndex = num5;
									tactics = Tactics.BuildTower;
									break;
								}
							}
							else
							{
								if (tactics == Tactics.WaitUpgrade || !(buildingPlace.turretBuilding != null) || RuntimeServices.EqualityOperator(buildingPlace.turretBuilding.turretInfo, null) || buildingPlace.turretBuilding.turretInfo.playerId != playerId)
								{
									continue;
								}
								UnitDataBranchItem upgradeItem = GlobalUnitList.getTowerItemData(buildingPlace.turretBuilding.turretInfo.branch, buildingPlace.turretBuilding.turretInfo.level).getUpgradeItem();
								if (upgradeItem != null && buildingPlace.turretBuilding.turretInfo.level <= 3)
								{
									TurretInfo towerData = upgradeItem.getTowerData();
									if (canUpgradeTo(towerData))
									{
										tactics = Tactics.UpgradeTower;
										break;
									}
								}
							}
						}
					}
				}
			}
			switch (tactics)
			{
			case Tactics.BuildTower:
				computerBotDecision = TempDecision(computerBotDecision, Type.Tower, buildingPlace as Component, itemIndex);
				computerBotDecision.prior = 100;
				break;
			case Tactics.UpgradeTower:
				computerBotDecision = TempDecision(computerBotDecision, Type.Tower, buildingPlace.turretBuilding as Component, 0);
				computerBotDecision.prior = 100;
				break;
			}
		}
		tempDecision = computerBotDecision;
		return 100;
	}

	private int getEnemyOpenedItemsK()
	{
		int num = 0;
		BuildingMain buildingMain = playerMainEnemy.getBuildingMain();
		for (int i = 0; i < buildingMain.buildingUnits.Length; i++)
		{
			if (buildingMain.spriteButtons[i].isOpened())
			{
				num += buildingMain.buildingUnits[i].getUnitData().unitK;
			}
		}
		return num;
	}

	private int getMyOpenedItemsK()
	{
		int num = 0;
		int i = 0;
		UnitDataBranchItem[] buildingUnits = buildingMain.buildingUnits;
		for (int length = buildingUnits.Length; i < length; i++)
		{
			if (!buildingUnits[i].isUnitLocked())
			{
				num += buildingUnits[i].getUnitData().unitK;
			}
		}
		return num;
	}

	private UnitDataBranchItem getCurrentUnitLevel(int index)
	{
		return buildingMain.buildingUnits[index];
	}

	private BuildSelectionResult getUnitObjectForBuild()
	{
		float num = float.MaxValue;
		UnitDataBranchItem unitDataBranchItem = null;
		int num2 = 0;
		int num3 = -1;
		UnityScript.Lang.Array array = new object[0];
		ItemSelector itemSelector = null;
		float num4 = 0f;
		float num5 = 0.4f;
		float procValue = playerMainEnemy.linkerCastleIcon.procValue;
		if (!(procValue <= 70f))
		{
			buildLock = null;
		}
		BuildSelectionResult buildSelectionResult = new BuildSelectionResult();
		buildSelectionResult.waitForMoney = false;
		BuildSelectionResult result;
		if (buildLock != null)
		{
			buildSelectionResult.item = buildLock;
			result = buildSelectionResult;
		}
		else
		{
			int i = 0;
			UnitDataBranchItem[] buildingUnits = buildingMain.buildingUnits;
			for (int length = buildingUnits.Length; i < length; i++)
			{
				num3++;
				if (!buildingUnits[i].isMax(playerId))
				{
					BuildingUnit unitData = buildingUnits[i].getUnitData();
					if (!buildingUnits[i].isUnitLocked() && canBuildUnit(unitData.branch, unitData.level) && (!(lastSelectedBuild == buildingUnits[i]) || lastSelectedCount <= 4))
					{
						float num6 = 1f / (buildingUnits[i].unitData.getRelevance() * skirmishCosts[num3]);
						itemSelector = new ItemSelector();
						itemSelector.item = buildingUnits[i];
						itemSelector.acc = num4;
						itemSelector.uiIndex = num3;
						array.push(itemSelector);
						num4 += num6;
					}
				}
			}
			if (num3 == 1)
			{
				lastSelectedCount = 0;
			}
			if (array.length == 0)
			{
				result = buildSelectionResult;
			}
			else
			{
				array = array.reverse();
				float num7 = UnityEngine.Random.Range(0f, num4);
				IEnumerator enumerator = UnityRuntimeServices.GetEnumerator(array);
				while (true)
				{
					if (enumerator.MoveNext())
					{
						object obj = enumerator.Current;
						if (!(obj is ItemSelector))
						{
							obj = RuntimeServices.Coerce(obj, typeof(ItemSelector));
						}
						ItemSelector itemSelector2 = (ItemSelector)obj;
						if (!(num7 <= itemSelector2.acc))
						{
							itemSelector2.item.setUiIndex(itemSelector2.uiIndex);
							UnityRuntimeServices.Update(enumerator, itemSelector2);
							if (lastSelectedBuild == itemSelector2.item)
							{
								lastSelectedCount++;
							}
							else
							{
								lastSelectedCount = 0;
							}
							lastSelectedBuild = itemSelector2.item;
							UnityRuntimeServices.Update(enumerator, itemSelector2);
							buildLock = itemSelector2.item;
							UnityRuntimeServices.Update(enumerator, itemSelector2);
							buildSelectionResult.item = itemSelector2.item;
							UnityRuntimeServices.Update(enumerator, itemSelector2);
							result = buildSelectionResult;
							break;
						}
						continue;
					}
					result = buildSelectionResult;
					break;
				}
			}
		}
		return result;
	}

	private UpgradeSelectionResult getUnitObjectForUpgrade()
	{
		int num = default(int);
		float num2 = float.MaxValue;
		UnitDataBranchItem unitDataBranchItem = null;
		int num3 = default(int);
		int num4 = -1;
		UnityScript.Lang.Array array = new object[0];
		ItemSelector itemSelector = null;
		float num5 = 0f;
		float num6 = decCostPerc;
		bool flag = false;
		float procValue = playerMainEnemy.linkerCastleIcon.procValue;
		UpgradeSelectionResult upgradeSelectionResult = new UpgradeSelectionResult();
		upgradeSelectionResult.upgradeIndex = -1;
		UpgradeSelectionResult result;
		if (getMyOpenedItemsK() > getEnemyOpenedItemsK() || !(procValue <= 85f))
		{
			result = upgradeSelectionResult;
		}
		else
		{
			int i = 0;
			UnitDataBranchItem[] buildingUnits = buildingMain.buildingUnits;
			for (int length = buildingUnits.Length; i < length; i++)
			{
				num4++;
				if (buildingUnits[i].isUnitLocked())
				{
					if ((float)playerMain.resources.wood >= num6 * (float)buildingUnits[i].getUnlockUnitCost(playerId) && checkUnitRestrictions(buildingUnits[i]))
					{
						float num7 = 1f / buildingUnits[i].unitData.getRelevance() * skirmishCosts[num4];
						itemSelector = new ItemSelector();
						itemSelector.item = buildingUnits[i];
						itemSelector.upgradeIndex = -1;
						itemSelector.acc = num5;
						itemSelector.uiIndex = num4;
						itemSelector.cost = buildingUnits[i].getUnlockUnitCost(playerId);
						array.push(itemSelector);
						num5 += num7;
					}
					continue;
				}
				buildingUnits[i].canUpgrade(UnitDataBranchType.Unit, playerId);
				for (int j = 0; j < buildingUnits[i].upgrade.nodes.Length; j++)
				{
					if ((float)playerMain.resources.wood >= num6 * (float)getUpgradeCost(buildingUnits[i], j))
					{
						UnitDataBranchItem unitDataBranchItem2 = buildingUnits[i].upgrade.nodes[j] as UnitDataBranchItem;
						if (checkUnitRestrictions(unitDataBranchItem2))
						{
							float num7 = 1f / unitDataBranchItem2.unitData.getRelevance() * skirmishCosts[num4];
							itemSelector = new ItemSelector();
							itemSelector.item = buildingUnits[i];
							itemSelector.upgradeIndex = j;
							itemSelector.acc = num5;
							itemSelector.uiIndex = num4;
							itemSelector.cost = getUpgradeCost(buildingUnits[i], j);
							array.push(itemSelector);
							num5 += num7;
						}
					}
				}
			}
			array = array.reverse();
			float num8 = UnityEngine.Random.Range(0f, num5);
			IEnumerator enumerator = UnityRuntimeServices.GetEnumerator(array);
			while (true)
			{
				if (enumerator.MoveNext())
				{
					object obj = enumerator.Current;
					if (!(obj is ItemSelector))
					{
						obj = RuntimeServices.Coerce(obj, typeof(ItemSelector));
					}
					ItemSelector itemSelector2 = (ItemSelector)obj;
					if (!(num8 <= itemSelector2.acc))
					{
						itemSelector2.item.setUiIndex(itemSelector2.uiIndex);
						UnityRuntimeServices.Update(enumerator, itemSelector2);
						upgradeSelectionResult.item = itemSelector2.item;
						UnityRuntimeServices.Update(enumerator, itemSelector2);
						upgradeSelectionResult.upgradeIndex = itemSelector2.upgradeIndex;
						UnityRuntimeServices.Update(enumerator, itemSelector2);
						upgradeSelectionResult.waitForMoney = playerMain.resources.wood < itemSelector2.cost;
						UnityRuntimeServices.Update(enumerator, itemSelector2);
						result = upgradeSelectionResult;
						break;
					}
					continue;
				}
				result = upgradeSelectionResult;
				break;
			}
		}
		return result;
	}

	private bool handleBuildUnit(ComputerBotDecision dec)
	{
		return buildUnit(dec.unitBranch);
	}

	private bool handleUpgradeUnit(ComputerBotDecision dec)
	{
		return upgradeUnit(dec.unitBranch, dec.upgradeUnitIndex);
	}

	private bool handleUnlockUnit(ComputerBotDecision dec)
	{
		return unlockUnit(dec.unitBranch);
	}

	private bool handleBuildTower(ComputerBotDecision dec)
	{
		return buildTower(dec.firstVar, dec.secondVar);
	}

	private bool handleUpgradeTower(ComputerBotDecision dec)
	{
		return upgradeTower(dec.firstVar, dec.secondVar);
	}

	public virtual bool DoDecision()
	{
		int result;
		if (tactics == Tactics.Wait)
		{
			result = 0;
		}
		else
		{
			decisionIndex = doDecision(this);
			if (RuntimeServices.EqualityOperator(currentDecision, null))
			{
				result = 0;
			}
			else if (currentDecision.canDo() && currentDecision.@event != null)
			{
				if (!RuntimeServices.EqualityOperator(currentDecision, null) && currentDecision.type == Type.Tower && RuntimeServices.EqualityOperator(currentDecision.@event.Call(new object[1] { currentDecision }), false))
				{
					currentDecision = null;
				}
				if (!RuntimeServices.EqualityOperator(currentDecision, null) && currentDecision.type == Type.Unit && RuntimeServices.EqualityOperator(currentDecision.@event.Call(new object[1] { currentDecision }), false))
				{
					currentDecision = null;
				}
				decisionIndex++;
				result = 1;
			}
			else
			{
				result = 0;
			}
		}
		return (byte)result != 0;
	}

	public virtual ComputerBotDecision TempDecision(ComputerBotDecision dec, Type type, Component comp, int itemIndex)
	{
		int num = 0;
		dec.type = type;
		if (type == Type.Unit)
		{
			if (itemIndex < 0)
			{
				dec.@event = new FwwBooCallable(new __ComputerBotArmy_TempDecision_0024callable29_0024728_50__(handleBuildUnit));
				dec.buttonIndex = lastUnitIndex;
				dec.cmd = "Build unit";
			}
			else if (dec.upgradeUnitIndex >= 0)
			{
				dec.@event = new FwwBooCallable(new __ComputerBotArmy_TempDecision_0024callable29_0024728_50__(handleUpgradeUnit));
				dec.buttonIndex = lastUnitIndex;
				dec.cmd = "Upgrade unit";
			}
			else
			{
				dec.@event = new FwwBooCallable(new __ComputerBotArmy_TempDecision_0024callable29_0024728_50__(handleUnlockUnit));
				dec.buttonIndex = lastUnitIndex;
				dec.cmd = "Unlock unit";
			}
		}
		if (type == Type.Tower)
		{
			BuildingPlace buildingPlace = comp as BuildingPlace;
			if (buildingPlace != null)
			{
				num = ComputerBot.CalcPrior(itemIndex, 0, 3);
				dec.firstVar = comp;
				dec.secondVar = itemIndex;
				dec.@event = new FwwBooCallable(new __ComputerBotArmy_TempDecision_0024callable29_0024728_50__(handleBuildTower));
				dec.cmd = "Build tower";
			}
			else
			{
				TurretBuilding turretBuilding = comp as TurretBuilding;
				if (turretBuilding != null)
				{
					dec.firstVar = comp;
					dec.secondVar = itemIndex;
					dec.@event = new FwwBooCallable(new __ComputerBotArmy_TempDecision_0024callable29_0024728_50__(handleUpgradeTower));
					dec.cost = GlobalUnitList.getTowerItemData(turretBuilding.turretInfo.branch, turretBuilding.turretInfo.level).getUpgradeItem().getUpgradeCost(UnitDataBranchType.Tower, inGame: true)
						.wood;
					dec.cmd = "Upgrade tower";
					if (num > 60)
					{
						num = 60;
					}
				}
			}
		}
		return dec;
	}

	private bool canBuildUnit(int branch, int level)
	{
		bool result;
		if (units == null)
		{
			result = armyDefaultCanBuild;
		}
		else
		{
			int num = 0;
			StorageUnit[] array = units;
			int length = array.Length;
			while (true)
			{
				if (num < length)
				{
					if (array[num].type == UnitDataBranchType.Unit && GlobalUnitList.checkDown(armyDefaultCanBuild, array[num], branch, level, UnitDataBranchType.Unit))
					{
						result = !armyDefaultCanBuild;
						break;
					}
					num++;
					continue;
				}
				result = armyDefaultCanBuild;
				break;
			}
		}
		return result;
	}

	private bool checkUnitRestrictions(UnitDataBranchItem item)
	{
		bool result;
		if (units == null)
		{
			result = armyDefaultCanBuild;
		}
		else
		{
			BuildingUnit unitData = item.getUnitData();
			int branch = unitData.branch;
			int checkLevel = unitData.level;
			int num = 0;
			StorageUnit[] array = units;
			int length = array.Length;
			while (true)
			{
				if (num < length)
				{
					if (array[num].type == UnitDataBranchType.Unit && GlobalUnitList.checkDown(armyDefaultCanBuild, array[num], branch, checkLevel, UnitDataBranchType.Unit))
					{
						result = !armyDefaultCanBuild;
						break;
					}
					num++;
					continue;
				}
				result = armyDefaultCanBuild;
				break;
			}
		}
		return result;
	}

	private bool buyUnit(int branch, int level)
	{
		return canBuildUnit(branch, level) && buildingMain != null && buildingMain.isUnitInList(branch, level) && buildingMain.addUnitList(branch, level);
	}

	private bool upgradeUnit(UnitDataBranchItem item, int index)
	{
		item.canUpgrade(UnitDataBranchType.Unit, playerId);
		UnitDataBranchItem branchItem = item.upgrade.nodes[index] as UnitDataBranchItem;
		if (buildingMain != null)
		{
			buildingMain.upgradeUnitDo(item.getUiIndex(), item.upgrade.cost[index].wood, branchItem);
		}
		return true;
	}

	private int getBuildCost(StorageUnit st)
	{
		return GlobalUnitList.getUnit(st.branch, st.level)?.cost.wood ?? 0;
	}

	private int getBuildCost(UnitDataBranchItem item)
	{
		BuildingUnit unitData = item.getUnitData();
		return (unitData != null) ? Skills.getValue(playerId, "units.cost", unitData.cost.wood) : 0;
	}

	private BuildingUnit getBuildUnitData(UnitDataBranchItem st)
	{
		return st.getUnitData();
	}

	private int getUpgradeCost(UnitDataBranchItem unitBranch, int upgradeUnitIndex)
	{
		return Skills.getValue(playerId, "units.upgrade.cost", unitBranch.upgrade.cost[upgradeUnitIndex].wood);
	}

	private bool upgradeUnit(object st, ComputerBotDecision dec)
	{
		dec.unitBranch.canUpgrade(UnitDataBranchType.Unit, playerId);
		UnitDataBranchItem unitBranch = dec.unitBranch;
		UnitDataBranchItem unitDataBranchItem = unitBranch.upgrade.nodes[dec.upgradeUnitIndex] as UnitDataBranchItem;
		BuildingUnit unitData = unitDataBranchItem.getUnitData();
		int branch = unitData.branch;
		int num = unitData.level;
		int result;
		if (!canBuild(branch, num, UnitDataBranchType.Unit))
		{
			result = 0;
		}
		else
		{
			if ((bool)buildingMain)
			{
				buildingMain.upgradeUnitDo(dec.buttonIndex, unitBranch.upgrade.cost[dec.upgradeUnitIndex].wood, unitDataBranchItem);
			}
			result = 1;
		}
		return (byte)result != 0;
	}

	private bool unlockUnit(StorageUnit st, ComputerBotDecision dec)
	{
		int result;
		if ((bool)buildingMain)
		{
			UnitDataBranchItem unitDataBranchItem = buildingMain.buildingUnits[dec.buttonIndex];
			if (unitDataBranchItem != null && playerMain.resources.wood >= unitDataBranchItem.getUnlockUnitCost(playerId))
			{
				buildingMain.openUnit(unitDataBranchItem.getUnlockUnitCost(playerId));
				unitDataBranchItem.unlockUnit();
				result = 1;
				goto IL_0074;
			}
		}
		result = 0;
		goto IL_0074;
		IL_0074:
		return (byte)result != 0;
	}

	private bool unlockUnit(UnitDataBranchItem item)
	{
		int result;
		if ((bool)buildingMain && item.isUnitLocked() && playerMain.resources.wood >= item.getUnlockUnitCost(playerId))
		{
			buildingMain.openUnit(item.getUnlockUnitCost(playerId));
			item.unlockUnit();
			result = 1;
		}
		else
		{
			result = 0;
		}
		return (byte)result != 0;
	}

	private bool unitUnlocked(int index)
	{
		int result;
		if ((bool)buildingMain)
		{
			UnitDataBranchItem unitDataBranchItem = buildingMain.buildingUnits[index];
			if (unitDataBranchItem != null && !unitDataBranchItem.isUnitLocked())
			{
				result = 1;
				goto IL_003c;
			}
		}
		result = 0;
		goto IL_003c;
		IL_003c:
		return (byte)result != 0;
	}

	private bool buildUnit(UnitDataBranchItem unitBranch)
	{
		BuildingUnit unitData = unitBranch.getUnitData();
		int result;
		if (!canBuild(unitData.branch, unitData.level, UnitDataBranchType.Unit))
		{
			result = 0;
		}
		else
		{
			if (buildingMain != null)
			{
				if (!buildingMain.isUnitInList(unitData.branch, unitData.level))
				{
					result = 0;
					goto IL_007e;
				}
				buildingMain.addUnitList(unitData.branch, unitData.level);
			}
			buildLock = null;
			result = 1;
		}
		goto IL_007e;
		IL_007e:
		return (byte)result != 0;
	}

	private bool buildTower(Component buildingPlace, int branch)
	{
		BuildingPlace buildingPlace2 = buildingPlace as BuildingPlace;
		playerMain.turretBuildingObjectViewID = buildingPlace2.NSView.getViewID();
		int result;
		if (!canBuild(branch, 0, UnitDataBranchType.Tower))
		{
			result = 0;
		}
		else if (!buildingPlace2.canBuild(playerId))
		{
			result = 0;
		}
		else
		{
			TurretInfo tower = GlobalUnitList.getTower(branch, 0);
			PlayerResources cost = tower.cost;
			if (!playerMain.resources.canSpent(Skills.getValue(playerId, "towers.cost", cost)))
			{
				result = 0;
			}
			else
			{
				playerMain.chooseTurret(branch, 0);
				result = 1;
			}
		}
		return (byte)result != 0;
	}

	private bool upgradeTower(Component turretBuilding, int branch)
	{
		TurretBuilding turretBuilding2 = turretBuilding as TurretBuilding;
		int result;
		if (turretBuilding2 == null)
		{
			result = 0;
		}
		else
		{
			playerMain.turretObject = turretBuilding2.turretInfo.buildingMain;
			playerMain.turretBuildingObjectViewID = turretBuilding2.turretInfo.place.NSView.getViewID();
			UnitDataBranchItem unitDataBranchItem = null;
			unitDataBranchItem = GlobalUnitList.getTowerItemData(turretBuilding2.turretInfo.branch, turretBuilding2.turretInfo.level);
			playerMain.turretCurrentObject = unitDataBranchItem;
			playerMain.turretCurrentInfo = turretBuilding2.turretInfo;
			unitDataBranchItem = unitDataBranchItem.getUpgradeItem();
			if (!canUpgradeTo(turretBuilding2.turretInfo))
			{
				result = 0;
			}
			else
			{
				StartCoroutine_Auto(playerMain.upgradeTower(unitDataBranchItem));
				result = 1;
			}
		}
		return (byte)result != 0;
	}

	private bool canUpgradeTo(StorageUnit unit)
	{
		bool result;
		if (units == null)
		{
			result = armyDefaultCanBuild;
		}
		else
		{
			int num = 0;
			StorageUnit[] array = units;
			int length = array.Length;
			while (true)
			{
				if (num < length)
				{
					if (array[num].type == UnitDataBranchType.Unit && GlobalUnitList.checkDown(armyDefaultCanBuild, array[num], unit, UnitDataBranchType.Unit))
					{
						result = !armyDefaultCanBuild;
						break;
					}
					num++;
					continue;
				}
				result = armyDefaultCanBuild;
				break;
			}
		}
		return result;
	}

	private bool canBuild(StorageUnit unit)
	{
		bool result;
		if (units == null)
		{
			result = armyDefaultCanBuild;
		}
		else
		{
			int num = 0;
			StorageUnit[] array = units;
			int length = array.Length;
			while (true)
			{
				if (num < length)
				{
					if (array[num].type == UnitDataBranchType.Unit && GlobalUnitList.checkDown(armyDefaultCanBuild, array[num], unit, UnitDataBranchType.Unit))
					{
						result = !armyDefaultCanBuild;
						break;
					}
					num++;
					continue;
				}
				result = armyDefaultCanBuild;
				break;
			}
		}
		return result;
	}

	private bool canUpgradeTo(TurretInfo unit)
	{
		bool result;
		if (units == null)
		{
			result = armyDefaultCanBuild;
		}
		else
		{
			int num = 0;
			StorageUnit[] array = units;
			int length = array.Length;
			while (true)
			{
				if (num < length)
				{
					if (array[num].type == UnitDataBranchType.Tower && GlobalUnitList.checkDown(armyDefaultCanBuild, array[num], unit.branch, unit.level, UnitDataBranchType.Tower))
					{
						result = !armyDefaultCanBuild;
						break;
					}
					num++;
					continue;
				}
				result = armyDefaultCanBuild;
				break;
			}
		}
		return result;
	}

	private bool canBuild(int branch, int level, UnitDataBranchType type)
	{
		bool result;
		if (units == null)
		{
			result = armyDefaultCanBuild;
		}
		else
		{
			int num = 0;
			StorageUnit[] array = units;
			int length = array.Length;
			while (true)
			{
				if (num < length)
				{
					if (array[num].type == type && GlobalUnitList.checkDown(armyDefaultCanBuild, array[num], branch, level, type))
					{
						result = !armyDefaultCanBuild;
						break;
					}
					num++;
					continue;
				}
				result = armyDefaultCanBuild;
				break;
			}
		}
		return result;
	}
}
