using System;
using System.Collections;
using System.Collections.Generic;
using Boo.Lang.Runtime;
using UnityEngine;
using UnityScript.Lang;

[Serializable]
public class ComputerBot : MonoBehaviourExt
{
	public int playerId;

	public bool armyDefaultCanBuild;

	public VillageMain castle;

	public PlayerMain playerMain;

	public PlayerMain playerMainEnemy;

	public BuildingMain buildingMain;

	public PathPoints pathPoints;

	public VillageMain[] villages;

	public VillageMain[] myVillages;

	public PathSwitcher[] switchers;

	public PathSwitcher[] mySwitchers;

	[SerializeField]
	public ComputerBotDecision currentDecision;

	[SerializeField]
	public ComputerBotDecision currentTempDecision;

	private int index;

	public int difficulty;

	public int level;

	public StorageUnit[] units;

	public List<UnitMain> myUnits;

	public List<UnitMain> enemyUnits;

	public List<BuildingMain> enemyTowers;

	private bool botInited;

	public ComputerBot()
	{
		index = -1;
		myUnits = new List<UnitMain>();
		enemyUnits = new List<UnitMain>();
		enemyTowers = new List<BuildingMain>();
	}

	public virtual void Init(PlayerMain playerMain, PlayerMain playerMainEnemy, BuildingMain buildingMain, VillageMain castle)
	{
		this.playerMainEnemy = playerMainEnemy;
		this.playerMain = playerMain;
		this.buildingMain = buildingMain;
		this.castle = castle;
		playerId = this.playerMain.playerId;
		pathPoints = PathPoints._pathPoints;
		villages = pathPoints.getVillages();
		switchers = pathPoints.getSwitchers();
		collectSwitchers();
		if (NetworkSolutionView.skirmishMode)
		{
			units = LevelStartConditions.getSkirmishUnits();
			armyDefaultCanBuild = LevelStartConditions.getSkirmishArmyBuild();
		}
		else if (playerId == 1)
		{
			units = LevelStartConditions.getUnitsPlayer(difficulty);
			armyDefaultCanBuild = LevelStartConditions.getDefaultArmyBuildPlayer(difficulty);
		}
		else
		{
			units = LevelStartConditions.getUnits(difficulty);
			armyDefaultCanBuild = LevelStartConditions.getDefaultArmyBuild(difficulty);
		}
		botInited = true;
	}

	public virtual void Start()
	{
		if (NetworkSolutionView.skirmishMode)
		{
			difficulty = 3;
			level = 35;
		}
		else
		{
			difficulty = PlayerPrefsExt.GetInt("LevelDifficulty", 0);
			level = PlayerPrefsExt.GetInt("LastLevel", 1);
		}
	}

	public virtual void reset()
	{
		createDecision(++index, currentTempDecision);
	}

	public virtual void Update()
	{
		if (botInited && !RuntimeServices.EqualityOperator(currentDecision, null))
		{
			currentDecision.time += Time.deltaTime;
			if (currentDecision.timeout == 0f)
			{
				currentDecision.timeout = 0.5f;
			}
			if (!(currentDecision.time <= currentDecision.timeout))
			{
				reset();
			}
		}
	}

	public virtual float getMyUnitsK()
	{
		return getUnitsK(myUnits);
	}

	public virtual float getEnemyUnitsK()
	{
		return getUnitsK(enemyUnits);
	}

	private float getUnitsK(List<UnitMain> list)
	{
		float num = 0f;
		float result;
		if (RuntimeServices.EqualityOperator(list, null))
		{
			result = num;
		}
		else
		{
			UnitMain unitMain = null;
			IEnumerator enumerator = UnityRuntimeServices.GetEnumerator(list);
			while (enumerator.MoveNext())
			{
				object obj = enumerator.Current;
				if (!(obj is UnitMain))
				{
					obj = RuntimeServices.Coerce(obj, typeof(UnitMain));
				}
				unitMain = (UnitMain)obj;
				if (unitMain != null)
				{
					num += (float)unitMain.unit.unitK;
					UnityRuntimeServices.Update(enumerator, unitMain);
				}
			}
			result = num;
		}
		return result;
	}

	public virtual int doDecision(ComputerBotArmy dec)
	{
		if (index != dec.decisionIndex && !RuntimeServices.EqualityOperator(dec.tempDecision, null))
		{
			createDecision(dec.decisionIndex, dec.tempDecision);
		}
		return index;
	}

	private void createDecision(int decisionIndex, ComputerBotDecision tempDecision)
	{
		index = decisionIndex;
		currentDecision = copyDecision(tempDecision);
	}

	public virtual ComputerBotDecision copyDecision(ComputerBotDecision tempDecision)
	{
		ComputerBotDecision computerBotDecision = new ComputerBotDecision();
		computerBotDecision.resources = playerMain.resources;
		computerBotDecision.resources.defaultLevel = 0;
		computerBotDecision.time = 0f;
		computerBotDecision.cost = tempDecision.cost;
		computerBotDecision.prior = tempDecision.prior;
		computerBotDecision.@event = tempDecision.@event;
		computerBotDecision.unitObject = tempDecision.unitObject;
		computerBotDecision.firstVar = tempDecision.firstVar;
		computerBotDecision.secondVar = tempDecision.secondVar;
		computerBotDecision.type = tempDecision.type;
		computerBotDecision.cmd = tempDecision.cmd;
		computerBotDecision.unitBranch = tempDecision.unitBranch;
		computerBotDecision.upgradeUnitIndex = tempDecision.upgradeUnitIndex;
		computerBotDecision.buttonIndex = tempDecision.buttonIndex;
		computerBotDecision.unitGroup = tempDecision.unitGroup;
		computerBotDecision.index = index;
		return computerBotDecision;
	}

	public static int CalcPrior(int val, int from, int to)
	{
		int num = 0;
		float num2 = (float)val * 100f / (float)to;
		if (!(num2 >= 10f))
		{
			num2 = 10f;
		}
		if (!(num2 <= 90f))
		{
			num2 = 90f;
		}
		return Mathf.RoundToInt(num2);
	}

	public virtual void collectVillages()
	{
		int num = 0;
		VillageMain villageMain = null;
		IEnumerator enumerator = villages.GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is VillageMain))
			{
				obj = RuntimeServices.Coerce(obj, typeof(VillageMain));
			}
			villageMain = (VillageMain)obj;
			if (villageMain != null && villageMain.playerId == playerId)
			{
				num++;
			}
		}
		VillageMain[] array = new VillageMain[num + 1];
		num = 0;
		IEnumerator enumerator2 = villages.GetEnumerator();
		while (enumerator2.MoveNext())
		{
			object obj2 = enumerator2.Current;
			if (!(obj2 is VillageMain))
			{
				obj2 = RuntimeServices.Coerce(obj2, typeof(VillageMain));
			}
			villageMain = (VillageMain)obj2;
			if (villageMain != null && villageMain.playerId == playerId)
			{
				array[num] = villageMain;
				num++;
			}
		}
		array[num] = castle;
		myVillages = array;
	}

	public virtual void collectSwitchers()
	{
		int num = 0;
		PathSwitcher pathSwitcher = null;
		IEnumerator enumerator = switchers.GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is PathSwitcher))
			{
				obj = RuntimeServices.Coerce(obj, typeof(PathSwitcher));
			}
			pathSwitcher = (PathSwitcher)obj;
			if (pathSwitcher != null && pathSwitcher.playerId == playerId)
			{
				num++;
			}
		}
		PathSwitcher[] array = new PathSwitcher[num];
		num = 0;
		IEnumerator enumerator2 = switchers.GetEnumerator();
		while (enumerator2.MoveNext())
		{
			object obj2 = enumerator2.Current;
			if (!(obj2 is PathSwitcher))
			{
				obj2 = RuntimeServices.Coerce(obj2, typeof(PathSwitcher));
			}
			pathSwitcher = (PathSwitcher)obj2;
			if (pathSwitcher != null && pathSwitcher.playerId == playerId)
			{
				array[num] = pathSwitcher;
				num++;
			}
		}
		mySwitchers = array;
	}
}
