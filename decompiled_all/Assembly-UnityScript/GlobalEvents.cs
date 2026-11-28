using System;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class GlobalEvents
{
	[NonSerialized]
	public static int levelId;

	[NonSerialized]
	private static float levelStartTime;

	[NonSerialized]
	private static int timeFromLevelStart;

	public static void OnUnitMenuUnlock()
	{
		GlobalEventsExt.OnUnitMenuUnlockEvent();
		Analytics.logEvent("On unit menu unlock", new Hash
		{
			{
				"Type",
				PlayerPrefsExt.GetString("Upgrades.selected.unit.type", string.Empty)
			},
			{
				"UID and type",
				"UID: " + PlayerPrefsExt.GetString("Upgrades.selected.unit.uid", string.Empty) + "; Type: " + PlayerPrefsExt.GetString("Upgrades.selected.unit.type", string.Empty)
			}
		});
	}

	public static void OnSkillMenuUp(string key, int currentStep)
	{
		GlobalEventsExt.OnSkillMenuUpEvent();
		Analytics.logEvent("On skill menu up", new Hash
		{
			{ "Skill", key },
			{
				"Skill level",
				"Skill: " + key + "; Level: " + currentStep
			}
		});
	}

	public static void OnVillageAdd()
	{
		GlobalEventsExt.OnVillageAddEvent();
	}

	public static void OnAchievementMake(string key)
	{
		GlobalEventsExt.OnAchievementMakeEvent(key);
		Analytics.logEvent("On achievement", new Hash
		{
			{ "Name", key },
			{
				"Level",
				"Level: " + PlayerPrefsExt.GetInt("LastLevel", 0) + "; Difficulty: " + PlayerPrefsExt.GetInt("LevelDifficulty", 0)
			},
			{
				"Level and name",
				"Level: " + PlayerPrefsExt.GetInt("LastLevel", 0) + "; Difficulty: " + PlayerPrefsExt.GetInt("LevelDifficulty", 0) + "; Key: " + key
			}
		});
	}

	public static void OnLevelDefeat()
	{
		AchievementsConfigEvents.OnLevelDefeat();
	}

	public static void OnLevelWin()
	{
		AchievementsConfigEvents.OnLevelWin();
	}

	public static void OnLevelEnd()
	{
		levelId = 0;
	}

	public static void OnLevelBegin(int levelId)
	{
		GlobalEventsExt.OnLevelEndEvent();
		GlobalEventsExt.OnLoadBeginEvent();
	}

	public static void OnLevelStart(int levelId)
	{
		GlobalEventsExt.OnFirstLoadEvent();
		GlobalEventsExt.OnLoadEvent();
		GlobalEventsExt.OnLateLoadEvent();
		GlobalEvents.levelId = levelId;
		levelStartTime = Time.time;
		Achievements.playerId = 1;
		Achievements.OnLevelStart(levelId);
		AchievementsConfigEvents.OnLevelStart();
		Analytics.logEvent("Level start", new Hash
		{
			{
				"Level",
				string.Empty + PlayerPrefsExt.GetInt("LastLevel", 0)
			},
			{
				"Difficulty",
				string.Empty + PlayerPrefsExt.GetInt("LevelDifficulty", 0)
			},
			{
				"Level and difficulty",
				"Level: " + PlayerPrefsExt.GetInt("LastLevel", 0) + "; Difficulty: " + PlayerPrefsExt.GetInt("LevelDifficulty", 0)
			},
			{
				"Level, difficulty and nuts",
				"Level: " + PlayerPrefsExt.GetInt("LastLevel", 0) + "; Difficulty: " + PlayerPrefsExt.GetInt("LevelDifficulty", 0) + "; Nuts: " + PlayerPrefsExt.GetInt("ResourcesGold", 0)
			}
		});
	}

	public static void OnUnitAttackCrit()
	{
		AchievementsConfigEvents.OnUnitAttackCrit();
	}

	public static void OnUnitDie(int unitOwnerId, int killerId, UnitCommon unitCommon)
	{
		Statistic.addValue(killerId, "unitsKilled", 1);
		UnitDataBranchItem unitItemData = GlobalUnitList.getUnitItemData((unitCommon as UnitMain).unit.branch, (unitCommon as UnitMain).unit.level);
		GlobalUnitList.onUnitDestroy(unitItemData, unitOwnerId);
		if (!Players.isBot(killerId) && killerId > 0)
		{
			Achievements.playerId = killerId;
			AchievementsConfigEvents.OnUnitDie((unitCommon as UnitMain).unit);
		}
		GlobalEventsExt.OnUnitDieEvent(unitOwnerId, killerId, unitCommon);
	}

	public static void OnUnitBuild(int playerId, UnitCommon unitCommon)
	{
		Statistic.addValue(playerId, "unitsBuilded", 1);
		if (!Players.isBot(playerId) && playerId > 0)
		{
			UnitMain unitMain = unitCommon as UnitMain;
			if (unitMain != null)
			{
				Achievements.playerId = playerId;
				AchievementsConfigEvents.OnUnitBuild(unitMain.unit);
			}
		}
		GlobalEventsExt.OnUnitBuildEvent(playerId, unitCommon);
	}

	public static void OnUnitUpgrade(int playerId, BuildingUnit toUnit)
	{
		if (!Players.isBot(playerId) && playerId > 0)
		{
			Achievements.playerId = playerId;
			AchievementsConfigEvents.OnUnitUpgrade(toUnit);
		}
	}

	public static void OnGateUpgrade(int playerId, TurretInfo toGate)
	{
		if (!Players.isBot(playerId) && playerId > 0)
		{
			Achievements.playerId = playerId;
			AchievementsConfigEvents.OnGateUpgrade(toGate);
		}
	}

	public static void OnGateBuild(int playerId, TurretInfo gate)
	{
		if (!Players.isBot(playerId) && playerId > 0)
		{
			Achievements.playerId = playerId;
			AchievementsConfigEvents.OnGateBuild(gate);
		}
	}

	public static void OnUnitFire(int playerId, BuildingUnit unit)
	{
		if (!Players.isBot(playerId) && playerId > 0)
		{
			Achievements.playerId = playerId;
			AchievementsConfigEvents.OnUnitFire(unit);
		}
	}

	public static void OnGateFire(int playerId, TurretInfo gate)
	{
	}

	public static void OnTrebuchetFire(int trebuchetSlotIndex)
	{
		AchievementsConfigEvents.OnTrebuchetFire();
	}

	public static void OnShopBuy(int currentValue, int value)
	{
		Achievements.playerId = 1;
		AchievementsConfigEvents.OnShopBuy(currentValue, value);
		if (PlayerPrefsExt.GetInt("Temp.shop.type", 0) == 1)
		{
			PlayerPrefsExt.SetString("Temp.shop.name", "Trebuchet");
			return;
		}
		Analytics.logEvent("Buy nuts", new Hash
		{
			{
				"From",
				PlayerPrefsExt.GetString("Temp.shop.name", "Unknown")
			},
			{
				"Bottles",
				string.Empty + value
			},
			{
				"From and bottles",
				"From: " + PlayerPrefsExt.GetString("Temp.shop.name", "Unknown") + "; Bottle: " + value
			}
		});
	}

	public static void OnShopBuyExp(int currentValue, int value)
	{
		Analytics.logEvent("Buy exp", new Hash
		{
			{
				"From",
				PlayerPrefsExt.GetString("Temp.shop.name", "Unknown")
			},
			{
				"Exp",
				string.Empty + value
			},
			{
				"From and exp",
				"From: " + PlayerPrefsExt.GetString("Temp.shop.name", "Unknown") + "; Exp: " + value
			}
		});
	}

	public static void OnSkillUp(string key, int maxSteps, int currentStep)
	{
		OnSkillMenuUp(key, currentStep);
		Achievements.playerId = 1;
		AchievementsConfigEvents.OnSkillUp(maxSteps, currentStep);
	}

	public static void OnGetNuts(int currentValue, int value)
	{
		Achievements.playerId = 1;
		AchievementsConfigEvents.OnGetNuts(currentValue, value);
	}

	public static void OnLevelUp(int currentLevel)
	{
		Achievements.playerId = 1;
		AchievementsConfigEvents.OnLevelUp(currentLevel);
	}

	public static void OnLevelUpGain(int value)
	{
		Statistic.addValue(1, "experienceGained", value);
	}

	public static void OnResourcesSpent(int playerId, PlayerResources cost)
	{
		if (!Players.isBot(playerId))
		{
			Statistic.addValue(1, "woodSpent", cost.wood);
			Statistic.addValue(1, "nutsSpent", cost.gold);
		}
	}

	public static void OnPointCatched(int playerId)
	{
		if (!Players.isBot(playerId))
		{
			Statistic.addValue(playerId, "pointsCatched", 1);
		}
	}

	public static void OnUpdate()
	{
		if (levelId != 0)
		{
			int num = Mathf.RoundToInt(Time.time - levelStartTime);
			if (timeFromLevelStart < num)
			{
				timeFromLevelStart = num;
				AchievementsConfigEvents.OnUpdate(timeFromLevelStart);
			}
		}
	}

	public static void OnSetKey()
	{
		GlobalEventsExt.OnSetKeyEvent();
	}

	public static void OnGetKey()
	{
	}

	public static void OnUpgradesUnitSelect()
	{
		GlobalEventsExt.OnUpgradesUnitSelectEvent();
	}
}
