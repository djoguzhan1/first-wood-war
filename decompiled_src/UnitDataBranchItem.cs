using System;
using Boo.Lang.Runtime;
using MEService;
using UnityEngine;

[Serializable]
public class UnitDataBranchItem : UnitDataNode
{
	public int id;

	public int innerBranch;

	public int uiIndex;

	public bool canDowngrade;

	public UnitDataBranch unitDataBranch;

	public UnitDataBranch unitDataBranchTop;

	public UnitDataBranchType type;

	public BuildingUnit unitData;

	public TurretInfo towerData;

	public MagicEffect magicData;

	public UnitDataBranchItemUpgrade upgrade;

	private bool inGameCostBool;

	private PlayerResources inGameCost;

	private bool outGameCostBool;

	private PlayerResources outGameCost;

	private bool locked;

	private int unlockCost;

	public override int maxUnitCount => unitDataBranchTop.maxUnitCount;

	public virtual void OnEnable()
	{
		GlobalEventsExt.OnLoad += OnLoad;
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnLoad -= OnLoad;
	}

	public virtual void OnLoad()
	{
		locked = false;
		unlockCost = getUpgradeCost(UnitDataBranchType.Unit, inGame: true).wood;
		if (unitData.level == 0 && unlockCost > 0)
		{
			locked = true;
		}
	}

	public virtual UnitDataBranchItem getNextBranchItem()
	{
		UnitDataBranchItem[] array = getNextNodes();
		return (array.Length <= 0) ? unitDataBranchTop.getFirstItem() : array[UnityEngine.Random.Range(0, array.Length)];
	}

	public virtual bool checkDown(int checkBranch, int checkLevel, UnitDataBranchType type)
	{
		UnitDataBranchItem prevNode = getPrevNode();
		int result;
		while (true)
		{
			if (prevNode != null)
			{
				if (checkBranch == prevNode.getBranch() && checkLevel == prevNode.getLevel() && type == prevNode.type)
				{
					result = 1;
					break;
				}
				prevNode = prevNode.getPrevNode();
				continue;
			}
			result = 0;
			break;
		}
		return (byte)result != 0;
	}

	public virtual void addUnit(int playerId)
	{
		if (playerId != 0)
		{
			unitDataBranchTop.unitCount[playerId - 1] = unitDataBranchTop.unitCount[playerId - 1] + 1;
		}
	}

	public virtual void deleteUnit(int playerId)
	{
		if (playerId != 0)
		{
			unitDataBranchTop.unitCount[playerId - 1] = unitDataBranchTop.unitCount[playerId - 1] - 1;
			if (unitDataBranchTop.unitCount[playerId - 1] < 0)
			{
				unitDataBranchTop.unitCount[playerId - 1] = 0;
			}
		}
	}

	public virtual int getUnitCount(int playerId)
	{
		return (playerId != 0) ? unitDataBranchTop.unitCount[playerId - 1] : 0;
	}

	public virtual bool isMax(int playerId)
	{
		return GlobalUnitList.maxBranchLimit(this, playerId);
	}

	public virtual int getRandomUpgrade()
	{
		return UnityEngine.Random.Range(0, upgrade.count);
	}

	public virtual void updateNextNodes()
	{
		UnitDataBranchItem[] array = getNextNodes();
		int length = array.Length;
		upgrade.count = length;
		upgrade.nodes = array;
		upgrade.can = new bool[array.Length];
		upgrade.cost = new PlayerResources[array.Length];
	}

	public virtual bool canBuild(int playerId, int wood)
	{
		return (!locked && wood < getUnlockUnitCost(playerId)) ? true : false;
	}

	public virtual bool isUnitLocked()
	{
		return locked;
	}

	public virtual void unlockUnit()
	{
		locked = false;
	}

	public virtual int getUnlockUnitCost(int playerId)
	{
		return Skills.getValue(playerId, "units.upgrade.cost", unlockCost);
	}

	public virtual UnitDataBranchItem getPrevNode()
	{
		refreshConnection();
		return getPreviousNode();
	}

	public virtual UnitDataBranchItem getUpgradeItem()
	{
		updateNextNodes();
		return (RuntimeServices.EqualityOperator(upgrade, null) || RuntimeServices.EqualityOperator(upgrade.nodes, null) || upgrade.nodes.Length <= 0) ? null : (upgrade.nodes[0] as UnitDataBranchItem);
	}

	public virtual bool canUpgrade(UnitDataBranchType type, int playerId)
	{
		return canUpgrade(type, null, playerId);
	}

	public virtual bool canUpgrade(UnitDataBranchType type, PlayerResources playerResources)
	{
		return canUpgrade(type, playerResources, 0);
	}

	public virtual bool canUpgrade(UnitDataBranchType type, PlayerResources playerResources, int playerId)
	{
		updateNextNodes();
		int num = 0;
		bool flag = false;
		bool flag2 = false;
		int i = 0;
		UnitDataNode[] nodes = upgrade.nodes;
		for (int length = nodes.Length; i < length; i++)
		{
			upgrade.can[num] = false;
			if ((bool)(UnitDataBranchItem)nodes[i])
			{
				PlayerResources upgradeCost = ((UnitDataBranchItem)nodes[i]).getUpgradeCost(type, inGame: true);
				if (playerId > 0)
				{
					upgrade.cost[num] = Skills.getValue(playerId, "units.upgrade.cost", upgradeCost, SkillType.Minus);
				}
				else
				{
					upgrade.cost[num] = upgradeCost;
				}
				bool flag3 = ((UnitDataBranchItem)nodes[i]).isBought(type);
				if (flag3)
				{
					flag2 = true;
				}
				if (flag3 && (RuntimeServices.EqualityOperator(playerResources, null) || (!RuntimeServices.EqualityOperator(playerResources, null) && playerResources.canSpent(upgrade.cost[num]))))
				{
					upgrade.can[num] = true;
					flag = true;
				}
			}
			num++;
		}
		return (flag || (playerId > 0 && flag2)) ? true : false;
	}

	public virtual bool buyUpgrade(UnitDataBranchType type)
	{
		Service.user.properties.setValue(getKey(), 1);
		PlayerPrefsExt.SetIntSecure(getKey(), 1);
		return true;
	}

	public virtual void refreshConnection()
	{
		UnitDataBranchItem unitDataBranchItem = null;
		if (previousNodes.Length == 0)
		{
			unitDataBranchItem = ((UnitDataBranchItem)transform.parent.parent.GetComponent(typeof(UnitDataBranchItem))) as UnitDataBranchItem;
			if ((bool)unitDataBranchItem)
			{
				previousNodes = new UnitDataNode[1];
				previousNodes[0] = unitDataBranchItem;
			}
		}
	}

	public virtual bool isEnabledNode()
	{
		return isEnabledNode(type);
	}

	public virtual bool isEnabledNode(UnitDataBranchType type)
	{
		bool flag = false;
		UnitDataBranchItem unitDataBranchItem = null;
		refreshConnection();
		for (int i = 0; i < previousNodes.Length; i++)
		{
			unitDataBranchItem = previousNodes[i] as UnitDataBranchItem;
			if (unitDataBranchItem != null && !unitDataBranchItem.isBought(type))
			{
				flag = true;
			}
		}
		return !flag;
	}

	public virtual string getKey()
	{
		return type.ToString() + "_" + getUniqueId(type);
	}

	public virtual bool isBought()
	{
		return isBought(type);
	}

	public virtual bool isBought(UnitDataBranchType type)
	{
		bool flag = false;
		PlayerResources upgradeCost = getUpgradeCost(type, inGame: false);
		if (upgradeCost.gems == 0 && upgradeCost.gold == 0)
		{
			flag = true;
		}
		return (PlayerPrefsExt.GetIntSecure(getKey(), 0) == 1 || flag) ? true : false;
	}

	public virtual PlayerResources getUpgradeCost(UnitDataBranchType type, bool inGame)
	{
		PlayerResources result;
		if (outGameCostBool && !inGame)
		{
			result = outGameCost;
		}
		else if (RuntimeServices.EqualityOperator(inGameCost, true) && inGame)
		{
			result = inGameCost;
		}
		else
		{
			PlayerResources resources = null;
			PlayerResources playerResources = new PlayerResources();
			if (this.type == UnitDataBranchType.Unit)
			{
				resources = unitData.upgradeCost;
			}
			if (this.type == UnitDataBranchType.Tower)
			{
				resources = towerData.upgradeCost;
			}
			if (this.type == UnitDataBranchType.Magic)
			{
				resources = magicData.upgradeCost;
			}
			playerResources.start(resources);
			if (inGame)
			{
				inGameCostBool = true;
				inGameCost = playerResources;
				playerResources.gems = 0;
				playerResources.gold = 0;
				playerResources.defaultLevel = 0;
			}
			else
			{
				outGameCostBool = true;
				outGameCost = playerResources;
				playerResources.wood = 0;
				playerResources.mana = 0;
			}
			result = playerResources;
		}
		return result;
	}

	public virtual BuildingUnit getUnitData()
	{
		return unitData;
	}

	public virtual TurretInfo getTowerData()
	{
		return towerData;
	}

	public virtual MagicEffect getMagicData()
	{
		return magicData;
	}

	public virtual PlayerResources getCost(UnitDataBranchType type)
	{
		return type switch
		{
			UnitDataBranchType.Unit => unitData.cost, 
			UnitDataBranchType.Tower => towerData.cost, 
			UnitDataBranchType.Magic => magicData.cost, 
			_ => null, 
		};
	}

	public virtual void setUiIndex(int index)
	{
		uiIndex = index;
	}

	public virtual int getUiIndex()
	{
		return uiIndex;
	}

	public virtual string getPath()
	{
		return (type == UnitDataBranchType.Unit) ? unitData.prefabPath : ((type == UnitDataBranchType.Tower) ? towerData.prefabPath : ((type != UnitDataBranchType.Magic) ? string.Empty : magicData.prefabPath));
	}

	public virtual int getBranch()
	{
		return (type == UnitDataBranchType.Unit) ? unitData.branch : ((type == UnitDataBranchType.Tower) ? towerData.branch : ((type == UnitDataBranchType.Magic) ? magicData.branch : 0));
	}

	public virtual int getLevel()
	{
		return (type == UnitDataBranchType.Unit) ? unitData.level : ((type == UnitDataBranchType.Tower) ? towerData.level : ((type == UnitDataBranchType.Magic) ? magicData.level : 0));
	}

	public virtual void setUniqueId(UnitDataBranchType type, string uniqueId)
	{
		if (type == UnitDataBranchType.Unit)
		{
			unitData.uniqueId = uniqueId;
		}
		if (type == UnitDataBranchType.Tower)
		{
			towerData.uniqueId = uniqueId;
		}
		if (type == UnitDataBranchType.Magic)
		{
			magicData.uniqueId = uniqueId;
		}
	}

	public virtual string getUniqueId()
	{
		return (type == UnitDataBranchType.Unit) ? unitData.getUniqueId() : ((type == UnitDataBranchType.Tower) ? towerData.getUniqueId() : ((type != UnitDataBranchType.Magic) ? "none" : magicData.getUniqueId()));
	}

	public virtual string getUniqueId(UnitDataBranchType type)
	{
		return type switch
		{
			UnitDataBranchType.Unit => unitData.getUniqueId(), 
			UnitDataBranchType.Tower => towerData.getUniqueId(), 
			UnitDataBranchType.Magic => magicData.getUniqueId(), 
			_ => "none", 
		};
	}

	public virtual string getIconIndex(UnitDataBranchType type)
	{
		return type switch
		{
			UnitDataBranchType.Unit => unitData.icon(), 
			UnitDataBranchType.Tower => towerData.icon(), 
			UnitDataBranchType.Magic => magicData.icon(), 
			_ => "empty", 
		};
	}

	public virtual void refreshPosition()
	{
		transform.localPosition = new Vector3(4f + getPreviousPosition(), 0f, -3 * innerBranch);
	}
}
