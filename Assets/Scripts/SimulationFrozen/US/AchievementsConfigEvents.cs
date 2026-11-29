using System;

[Serializable]
public class AchievementsConfigEvents
{
	public static int getCounter(string key)
	{
		return PlayerPrefsExt.GetInt("Achievements.localEventsKeys." + key, 0);
	}

	public static void addCounter(string key)
	{
		PlayerPrefsExt.SetInt("Achievements.localEventsKeys." + key, PlayerPrefsExt.GetInt("Achievements.localEventsKeys." + key, 0) + 1);
	}

	public static void setCounter(string key, int value)
	{
		PlayerPrefsExt.SetInt("Achievements.localEventsKeys." + key, value);
	}

	public static void OnLevelDefeat()
	{
		if (Achievements.check(Achievements.playerId, "Lose5times"))
		{
			Achievements.make(Achievements.playerId, "Lose5times");
		}
		if (Achievements.check(Achievements.playerId, "Lose10times"))
		{
			Achievements.make(Achievements.playerId, "Lose10times");
		}
		if (Achievements.check(Achievements.playerId, "Lose25times"))
		{
			Achievements.make(Achievements.playerId, "Lose25times");
		}
	}

	public static void OnLevelWin()
	{
		if (Achievements.playerId != 1)
		{
			Achievements.playerId = 1;
		}
		if (getCounter("BuildMelee") == 0 && Achievements.check(Achievements.playerId, "DoNotBuildMelee"))
		{
			Achievements.make(Achievements.playerId, "DoNotBuildMelee");
		}
		if (getCounter("BuildArcher") == 0 && Achievements.check(Achievements.playerId, "DoNotBuildArchers"))
		{
			Achievements.make(Achievements.playerId, "DoNotBuildArchers");
		}
		if (getCounter("BuildSpecial") == 0 && Achievements.check(Achievements.playerId, "DoNotBuildSpecial"))
		{
			Achievements.make(Achievements.playerId, "DoNotBuildSpecial");
		}
		if (getCounter("BuildMagician") == 0 && Achievements.check(Achievements.playerId, "DoNotBuildMagician"))
		{
			Achievements.make(Achievements.playerId, "DoNotBuildMagician");
		}
		if (getCounter("BuildHunters") == 0 && Achievements.check(Achievements.playerId, "DoNotBuildHunters"))
		{
			Achievements.make(Achievements.playerId, "DoNotBuildHunters");
		}
		if (getCounter("BuildSiege") == 0 && Achievements.check(Achievements.playerId, "DoNotBuildSiege"))
		{
			Achievements.make(Achievements.playerId, "DoNotBuildSiege");
		}
		if (Achievements.currentLevelId == 3 && Achievements.check(Achievements.playerId, "WinFirst3Levels"))
		{
			Achievements.make(Achievements.playerId, "WinFirst3Levels");
		}
		if (Achievements.currentLevelId == 5 && Achievements.check(Achievements.playerId, "WinFirst5Levels"))
		{
			Achievements.make(Achievements.playerId, "WinFirst5Levels");
		}
		if (Achievements.currentLevelId == 10 && Achievements.check(Achievements.playerId, "WinFirst10Levels"))
		{
			Achievements.make(Achievements.playerId, "WinFirst10Levels");
		}
		if (Players.getMain(Achievements.playerId).resources.wood >= 500 && Achievements.check(Achievements.playerId, "Win500wood"))
		{
			Achievements.make(Achievements.playerId, "Win500wood");
		}
		if (Players.getMain(Achievements.playerId).resources.wood >= 700 && Achievements.check(Achievements.playerId, "Win700wood"))
		{
			Achievements.make(Achievements.playerId, "Win700wood");
		}
		if (Players.getMain(Achievements.playerId).resources.wood >= 1000 && Achievements.check(Achievements.playerId, "Win1000wood"))
		{
			Achievements.make(Achievements.playerId, "Win1000wood");
		}
		if (Achievements.check(Achievements.playerId, "WinForSeconds"))
		{
			Achievements.make(Achievements.playerId, "WinForSeconds");
		}
	}

	public static void OnLevelStart()
	{
		setCounter("BuildMelee", 0);
		setCounter("BuildArcher", 0);
		setCounter("BuildSpecial", 0);
		setCounter("BuildMagician", 0);
		setCounter("BuildHunters", 0);
		setCounter("BuildSiege", 0);
		setCounter("UnitUpgrade", 0);
		setCounter("UnitBuild", 0);
		setCounter("GateBuild", 0);
		setCounter("TrebuchetShoot", 0);
	}

	public static void OnUnitAttackCrit()
	{
		if (Achievements.check(Achievements.playerId, "Attack10Crit"))
		{
			Achievements.make(Achievements.playerId, "Attack10Crit");
		}
		if (Achievements.check(Achievements.playerId, "Attack20Crit"))
		{
			Achievements.make(Achievements.playerId, "Attack20Crit");
		}
		if (Achievements.check(Achievements.playerId, "Attack50Crit"))
		{
			Achievements.make(Achievements.playerId, "Attack50Crit");
		}
		if (Achievements.check(Achievements.playerId, "Attack100Crit"))
		{
			Achievements.make(Achievements.playerId, "Attack100Crit");
		}
		if (Achievements.check(Achievements.playerId, "Attack500Crit"))
		{
			Achievements.make(Achievements.playerId, "Attack500Crit");
		}
		if (Achievements.check(Achievements.playerId, "Attack1000Crit"))
		{
			Achievements.make(Achievements.playerId, "Attack1000Crit");
		}
	}

	public static void OnUnitDie(BuildingUnit unit)
	{
		bool num = unit.branch == 0;
		if (!num)
		{
			num = unit.branch == 1;
		}
		bool flag = num;
		bool num2 = unit.branch == 3;
		if (!num2)
		{
			num2 = unit.branch == 4;
		}
		bool flag2 = num2;
		bool num3 = unit.branch == 6;
		if (!num3)
		{
			num3 = unit.branch == 7;
		}
		bool flag3 = num3;
		bool num4 = unit.branch == 9;
		if (!num4)
		{
			num4 = unit.branch == 10;
		}
		bool flag4 = num4;
		bool num5 = unit.branch == 12;
		if (!num5)
		{
			num5 = unit.branch == 13;
		}
		bool flag5 = num5;
		bool num6 = unit.branch == 15;
		if (!num6)
		{
			num6 = unit.branch == 16;
		}
		bool flag6 = num6;
		if (flag)
		{
			if (Achievements.check(Achievements.playerId, "Kill50melee"))
			{
				Achievements.make(Achievements.playerId, "Kill50melee");
			}
			if (Achievements.check(Achievements.playerId, "Kill100melee"))
			{
				Achievements.make(Achievements.playerId, "Kill100melee");
			}
			if (Achievements.check(Achievements.playerId, "Kill250melee"))
			{
				Achievements.make(Achievements.playerId, "Kill250melee");
			}
			if (Achievements.check(Achievements.playerId, "Kill500melee"))
			{
				Achievements.make(Achievements.playerId, "Kill500melee");
			}
			if (Achievements.check(Achievements.playerId, "Kill1000melee"))
			{
				Achievements.make(Achievements.playerId, "Kill1000melee");
			}
		}
		if (flag2)
		{
			if (Achievements.check(Achievements.playerId, "Kill50Archers"))
			{
				Achievements.make(Achievements.playerId, "Kill50Archers");
			}
			if (Achievements.check(Achievements.playerId, "Kill100Archers"))
			{
				Achievements.make(Achievements.playerId, "Kill100Archers");
			}
			if (Achievements.check(Achievements.playerId, "Kill250Archers"))
			{
				Achievements.make(Achievements.playerId, "Kill250Archers");
			}
			if (Achievements.check(Achievements.playerId, "Kill500Archers"))
			{
				Achievements.make(Achievements.playerId, "Kill500Archers");
			}
			if (Achievements.check(Achievements.playerId, "Kill1000Archers"))
			{
				Achievements.make(Achievements.playerId, "Kill1000Archers");
			}
		}
		if (flag3)
		{
			if (Achievements.check(Achievements.playerId, "Kill50Special"))
			{
				Achievements.make(Achievements.playerId, "Kill50Special");
			}
			if (Achievements.check(Achievements.playerId, "Kill100Special"))
			{
				Achievements.make(Achievements.playerId, "Kill100Special");
			}
			if (Achievements.check(Achievements.playerId, "Kill250Special"))
			{
				Achievements.make(Achievements.playerId, "Kill250Special");
			}
			if (Achievements.check(Achievements.playerId, "Kill500Special"))
			{
				Achievements.make(Achievements.playerId, "Kill500Special");
			}
			if (Achievements.check(Achievements.playerId, "Kill1000Special"))
			{
				Achievements.make(Achievements.playerId, "Kill1000Special");
			}
		}
		if (flag4)
		{
			if (Achievements.check(Achievements.playerId, "Kill50magician"))
			{
				Achievements.make(Achievements.playerId, "Kill50magician");
			}
			if (Achievements.check(Achievements.playerId, "Kill100magician"))
			{
				Achievements.make(Achievements.playerId, "Kill100magician");
			}
			if (Achievements.check(Achievements.playerId, "Kill250magician"))
			{
				Achievements.make(Achievements.playerId, "Kill250magician");
			}
			if (Achievements.check(Achievements.playerId, "Kill500magician"))
			{
				Achievements.make(Achievements.playerId, "Kill500magician");
			}
			if (Achievements.check(Achievements.playerId, "Kill1000magician"))
			{
				Achievements.make(Achievements.playerId, "Kill1000magician");
			}
		}
		if (flag5)
		{
			if (Achievements.check(Achievements.playerId, "Kill50Hunters"))
			{
				Achievements.make(Achievements.playerId, "Kill50Hunters");
			}
			if (Achievements.check(Achievements.playerId, "Kill100Hunters"))
			{
				Achievements.make(Achievements.playerId, "Kill100Hunters");
			}
			if (Achievements.check(Achievements.playerId, "Kill250Hunters"))
			{
				Achievements.make(Achievements.playerId, "Kill250Hunters");
			}
			if (Achievements.check(Achievements.playerId, "Kill500Hunters"))
			{
				Achievements.make(Achievements.playerId, "Kill500Hunters");
			}
			if (Achievements.check(Achievements.playerId, "Kill1000Hunters"))
			{
				Achievements.make(Achievements.playerId, "Kill1000Hunters");
			}
		}
		if (flag6)
		{
			if (Achievements.check(Achievements.playerId, "Kill50Siege"))
			{
				Achievements.make(Achievements.playerId, "Kill50Siege");
			}
			if (Achievements.check(Achievements.playerId, "Kill100Siege"))
			{
				Achievements.make(Achievements.playerId, "Kill100Siege");
			}
			if (Achievements.check(Achievements.playerId, "Kill250Siege"))
			{
				Achievements.make(Achievements.playerId, "Kill250Siege");
			}
			if (Achievements.check(Achievements.playerId, "Kill500Siege"))
			{
				Achievements.make(Achievements.playerId, "Kill500Siege");
			}
			if (Achievements.check(Achievements.playerId, "Kill1000Siege"))
			{
				Achievements.make(Achievements.playerId, "Kill1000Siege");
			}
		}
	}

	public static void OnUnitBuild(BuildingUnit unit)
	{
		bool num = unit.branch == 0;
		if (!num)
		{
			num = unit.branch == 1;
		}
		bool flag = num;
		bool num2 = unit.branch == 3;
		if (!num2)
		{
			num2 = unit.branch == 4;
		}
		bool flag2 = num2;
		bool num3 = unit.branch == 6;
		if (!num3)
		{
			num3 = unit.branch == 7;
		}
		bool flag3 = num3;
		bool num4 = unit.branch == 9;
		if (!num4)
		{
			num4 = unit.branch == 10;
		}
		bool flag4 = num4;
		bool num5 = unit.branch == 12;
		if (!num5)
		{
			num5 = unit.branch == 13;
		}
		bool flag5 = num5;
		bool num6 = unit.branch == 15;
		if (!num6)
		{
			num6 = unit.branch == 16;
		}
		bool flag6 = num6;
		addCounter("UnitBuild");
		if (flag)
		{
			if (Achievements.check(Achievements.playerId, "Build6UnitsDifferentBranches1"))
			{
				Achievements.waitGroup(Achievements.playerId, "Build6UnitsDifferentBranchesGroup", 1);
			}
			addCounter("BuildMelee");
			if (Achievements.check(Achievements.playerId, "Build50melee"))
			{
				Achievements.make(Achievements.playerId, "Build50melee");
			}
			if (Achievements.check(Achievements.playerId, "Build100melee"))
			{
				Achievements.make(Achievements.playerId, "Build100melee");
			}
			if (Achievements.check(Achievements.playerId, "Build250melee"))
			{
				Achievements.make(Achievements.playerId, "Build250melee");
			}
			if (Achievements.check(Achievements.playerId, "Build500melee"))
			{
				Achievements.make(Achievements.playerId, "Build500melee");
			}
			if (Achievements.check(Achievements.playerId, "Build1000melee"))
			{
				Achievements.make(Achievements.playerId, "Build1000melee");
			}
		}
		if (flag2)
		{
			if (Achievements.check(Achievements.playerId, "Build6UnitsDifferentBranches2"))
			{
				Achievements.waitGroup(Achievements.playerId, "Build6UnitsDifferentBranchesGroup", 1);
			}
			addCounter("BuildArcher");
			if (Achievements.check(Achievements.playerId, "Build50Archers"))
			{
				Achievements.make(Achievements.playerId, "Build50Archers");
			}
			if (Achievements.check(Achievements.playerId, "Build100Archers"))
			{
				Achievements.make(Achievements.playerId, "Build100Archers");
			}
			if (Achievements.check(Achievements.playerId, "Build250Archers"))
			{
				Achievements.make(Achievements.playerId, "Build250Archers");
			}
			if (Achievements.check(Achievements.playerId, "Build500Archers"))
			{
				Achievements.make(Achievements.playerId, "Build500Archers");
			}
			if (Achievements.check(Achievements.playerId, "Build1000Archers"))
			{
				Achievements.make(Achievements.playerId, "Build1000Archers");
			}
		}
		if (flag3)
		{
			if (Achievements.check(Achievements.playerId, "Build6UnitsDifferentBranches3"))
			{
				Achievements.waitGroup(Achievements.playerId, "Build6UnitsDifferentBranchesGroup", 1);
			}
			addCounter("BuildSpecial");
			if (Achievements.check(Achievements.playerId, "Build50Special"))
			{
				Achievements.make(Achievements.playerId, "Build50Special");
			}
			if (Achievements.check(Achievements.playerId, "Build100Special"))
			{
				Achievements.make(Achievements.playerId, "Build100Special");
			}
			if (Achievements.check(Achievements.playerId, "Build250Special"))
			{
				Achievements.make(Achievements.playerId, "Build250Special");
			}
			if (Achievements.check(Achievements.playerId, "Build500Special"))
			{
				Achievements.make(Achievements.playerId, "Build500Special");
			}
			if (Achievements.check(Achievements.playerId, "Build1000Special"))
			{
				Achievements.make(Achievements.playerId, "Build1000Special");
			}
		}
		if (flag4)
		{
			if (Achievements.check(Achievements.playerId, "Build6UnitsDifferentBranches4"))
			{
				Achievements.waitGroup(Achievements.playerId, "Build6UnitsDifferentBranchesGroup", 1);
			}
			addCounter("BuildMagician");
			if (Achievements.check(Achievements.playerId, "Build50magician"))
			{
				Achievements.make(Achievements.playerId, "Build50magician");
			}
			if (Achievements.check(Achievements.playerId, "Build100magician"))
			{
				Achievements.make(Achievements.playerId, "Build100magician");
			}
			if (Achievements.check(Achievements.playerId, "Build250magician"))
			{
				Achievements.make(Achievements.playerId, "Build250magician");
			}
			if (Achievements.check(Achievements.playerId, "Build500magician"))
			{
				Achievements.make(Achievements.playerId, "Build500magician");
			}
			if (Achievements.check(Achievements.playerId, "Build1000magician"))
			{
				Achievements.make(Achievements.playerId, "Build1000magician");
			}
		}
		if (flag5)
		{
			if (Achievements.check(Achievements.playerId, "Build6UnitsDifferentBranches5"))
			{
				Achievements.waitGroup(Achievements.playerId, "Build6UnitsDifferentBranchesGroup", 1);
			}
			addCounter("BuildHunters");
			if (Achievements.check(Achievements.playerId, "Build50Hunters"))
			{
				Achievements.make(Achievements.playerId, "Build50Hunters");
			}
			if (Achievements.check(Achievements.playerId, "Build100Hunters"))
			{
				Achievements.make(Achievements.playerId, "Build100Hunters");
			}
			if (Achievements.check(Achievements.playerId, "Build250Hunters"))
			{
				Achievements.make(Achievements.playerId, "Build250Hunters");
			}
			if (Achievements.check(Achievements.playerId, "Build500Hunters"))
			{
				Achievements.make(Achievements.playerId, "Build500Hunters");
			}
			if (Achievements.check(Achievements.playerId, "Build1000Hunters"))
			{
				Achievements.make(Achievements.playerId, "Build1000Hunters");
			}
		}
		if (flag6)
		{
			if (Achievements.check(Achievements.playerId, "Build6UnitsDifferentBranches6"))
			{
				Achievements.waitGroup(Achievements.playerId, "Build6UnitsDifferentBranchesGroup", 1);
			}
			addCounter("BuildSiege");
			if (Achievements.check(Achievements.playerId, "Build50Siege"))
			{
				Achievements.make(Achievements.playerId, "Build50Siege");
			}
			if (Achievements.check(Achievements.playerId, "Build100Siege"))
			{
				Achievements.make(Achievements.playerId, "Build100Siege");
			}
			if (Achievements.check(Achievements.playerId, "Build250Siege"))
			{
				Achievements.make(Achievements.playerId, "Build250Siege");
			}
			if (Achievements.check(Achievements.playerId, "Build500Siege"))
			{
				Achievements.make(Achievements.playerId, "Build500Siege");
			}
			if (Achievements.check(Achievements.playerId, "Build1000Siege"))
			{
				Achievements.make(Achievements.playerId, "Build1000Siege");
			}
		}
		if (Achievements.check(Achievements.playerId, "Build100Units"))
		{
			Achievements.make(Achievements.playerId, "Build100Units");
		}
		if (Achievements.check(Achievements.playerId, "Build300Units"))
		{
			Achievements.make(Achievements.playerId, "Build300Units");
		}
		if (Achievements.check(Achievements.playerId, "Build500Units"))
		{
			Achievements.make(Achievements.playerId, "Build500Units");
		}
		if (Achievements.check(Achievements.playerId, "Build1000Units"))
		{
			Achievements.make(Achievements.playerId, "Build1000Units");
		}
		if (Achievements.checkGroup(Achievements.playerId, "Build6UnitsDifferentBranchesGroup", 1))
		{
			Achievements.make(Achievements.playerId, "Build6UnitsDifferentBranchesGroup");
		}
	}

	public static void OnGateBuild(TurretInfo gate)
	{
		if (getCounter("GateBuild") == 0 && Achievements.check(Achievements.playerId, "DoNotBuildGates"))
		{
			Achievements.make(Achievements.playerId, "DoNotBuildGates");
		}
		if (Achievements.check(Achievements.playerId, "Build10Towers"))
		{
			Achievements.make(Achievements.playerId, "Build10Towers");
		}
		if (Achievements.check(Achievements.playerId, "Build20Towers"))
		{
			Achievements.make(Achievements.playerId, "Build20Towers");
		}
		if (Achievements.check(Achievements.playerId, "Build30Towers"))
		{
			Achievements.make(Achievements.playerId, "Build30Towers");
		}
		if (Achievements.check(Achievements.playerId, "Build250Towers"))
		{
			Achievements.make(Achievements.playerId, "Build250Towers");
		}
		if (Achievements.check(Achievements.playerId, "Build500Towers"))
		{
			Achievements.make(Achievements.playerId, "Build500Towers");
		}
	}

	public static void OnUnitFire(BuildingUnit unit)
	{
		if (unit.branch == 3 || unit.branch == 4)
		{
			if (Achievements.check(Achievements.playerId, "Shoot100times"))
			{
				Achievements.make(Achievements.playerId, "Shoot100times");
			}
			if (Achievements.check(Achievements.playerId, "Shoot250times"))
			{
				Achievements.make(Achievements.playerId, "Shoot250times");
			}
			if (Achievements.check(Achievements.playerId, "Shoot500times"))
			{
				Achievements.make(Achievements.playerId, "Shoot500times");
			}
			if (Achievements.check(Achievements.playerId, "Shoot1000times"))
			{
				Achievements.make(Achievements.playerId, "Shoot1000times");
			}
		}
	}

	public static void OnTrebuchetFire()
	{
		if (getCounter("TrebuchetShoot") == 0 && Achievements.check(Achievements.playerId, "DoNotUseTrebuchet"))
		{
			Achievements.make(Achievements.playerId, "DoNotUseTrebuchet");
		}
		if (Achievements.check(Achievements.playerId, "Trebuchet5Shoot"))
		{
			Achievements.make(Achievements.playerId, "Trebuchet5Shoot");
		}
		if (Achievements.check(Achievements.playerId, "Trebuchet25Shoot"))
		{
			Achievements.make(Achievements.playerId, "Trebuchet25Shoot");
		}
		if (Achievements.check(Achievements.playerId, "Trebuchet50Shoot"))
		{
			Achievements.make(Achievements.playerId, "Trebuchet50Shoot");
		}
		if (Achievements.check(Achievements.playerId, "Trebuchet100Shoot"))
		{
			Achievements.make(Achievements.playerId, "Trebuchet100Shoot");
		}
		if (Achievements.check(Achievements.playerId, "Trebuchet500Shoot"))
		{
			Achievements.make(Achievements.playerId, "Trebuchet500Shoot");
		}
		if (Achievements.check(Achievements.playerId, "Trebuchet1000Shoot"))
		{
			Achievements.make(Achievements.playerId, "Trebuchet1000Shoot");
		}
		if (Achievements.check(Achievements.playerId, "Trebuchet2000Shoot"))
		{
			Achievements.make(Achievements.playerId, "Trebuchet2000Shoot");
		}
	}

	public static void OnShopBuy(int currentValue, int value)
	{
		if (value == 20 && Achievements.check(Achievements.playerId, "Buy20nuts"))
		{
			Achievements.make(Achievements.playerId, "Buy20nuts");
		}
		if (value == 50 && Achievements.check(Achievements.playerId, "Buy50nuts"))
		{
			Achievements.make(Achievements.playerId, "Buy50nuts");
		}
		if (value == 120 && Achievements.check(Achievements.playerId, "Buy120nuts"))
		{
			Achievements.make(Achievements.playerId, "Buy120nuts");
		}
		if (value == 300 && Achievements.check(Achievements.playerId, "Buy300nuts"))
		{
			Achievements.make(Achievements.playerId, "Buy300nuts");
		}
	}

	public static void OnSkillUp(int maxSteps, int step)
	{
		if (maxSteps == step)
		{
			if (Achievements.check(Achievements.playerId, "5skillsUpTo10"))
			{
				Achievements.make(Achievements.playerId, "5skillsUpTo10");
			}
			if (Achievements.check(Achievements.playerId, "10skillsUpTo10"))
			{
				Achievements.make(Achievements.playerId, "10skillsUpTo10");
			}
			if (Achievements.check(Achievements.playerId, "15skillsUpTo10"))
			{
				Achievements.make(Achievements.playerId, "15skillsUpTo10");
			}
			if (Achievements.check(Achievements.playerId, "20skillsUpTo10"))
			{
				Achievements.make(Achievements.playerId, "20skillsUpTo10");
			}
		}
	}

	public static void OnGetNuts(int currentValue, int value)
	{
		if (currentValue >= 10 && Achievements.check(Achievements.playerId, "Get10nuts"))
		{
			Achievements.make(Achievements.playerId, "Get10nuts");
		}
		if (currentValue >= 50 && Achievements.check(Achievements.playerId, "Get50nuts"))
		{
			Achievements.make(Achievements.playerId, "Get50nuts");
		}
		if (currentValue >= 100 && Achievements.check(Achievements.playerId, "Get100nuts"))
		{
			Achievements.make(Achievements.playerId, "Get100nuts");
		}
		if (currentValue >= 300 && Achievements.check(Achievements.playerId, "Get300nuts"))
		{
			Achievements.make(Achievements.playerId, "Get300nuts");
		}
	}

	public static void OnLevelUp(int currentLevel)
	{
		if (currentLevel >= 5 && Achievements.check(Achievements.playerId, "LevelUp5"))
		{
			Achievements.make(Achievements.playerId, "LevelUp5");
		}
		if (currentLevel >= 10 && Achievements.check(Achievements.playerId, "LevelUp10"))
		{
			Achievements.make(Achievements.playerId, "LevelUp10");
		}
		if (currentLevel >= 15 && Achievements.check(Achievements.playerId, "LevelUp15"))
		{
			Achievements.make(Achievements.playerId, "LevelUp15");
		}
		if (currentLevel >= 20 && Achievements.check(Achievements.playerId, "LevelUp20"))
		{
			Achievements.make(Achievements.playerId, "LevelUp20");
		}
		if (currentLevel >= 25 && Achievements.check(Achievements.playerId, "LevelUp25"))
		{
			Achievements.make(Achievements.playerId, "LevelUp25");
		}
	}

	public static void OnUpdate(int timeFromLevelStart)
	{
		if (timeFromLevelStart >= 30 && getCounter("UnitBuild") == 0 && Achievements.check(Achievements.playerId, "DoNotBuild30Sec"))
		{
			Achievements.make(Achievements.playerId, "DoNotBuild30Sec");
		}
		if (timeFromLevelStart >= 45 && getCounter("UnitBuild") == 0 && Achievements.check(Achievements.playerId, "DoNotBuild45Sec"))
		{
			Achievements.make(Achievements.playerId, "DoNotBuild45Sec");
		}
		if (timeFromLevelStart >= 60 && getCounter("UnitBuild") == 0 && Achievements.check(Achievements.playerId, "DoNotBuild60Sec"))
		{
			Achievements.make(Achievements.playerId, "DoNotBuild60Sec");
		}
	}

	public static void OnUnitUpgrade(BuildingUnit toUnit)
	{
		if (toUnit.level == 5)
		{
			addCounter("UnitUpgrade");
		}
		if (getCounter("UnitUpgrade") >= 2 && Achievements.check(Achievements.playerId, "Upgrade2UnitsTo6Level"))
		{
			Achievements.make(Achievements.playerId, "Upgrade2UnitsTo6Level");
		}
		if (getCounter("UnitUpgrade") >= 4 && Achievements.check(Achievements.playerId, "Upgrade4UnitsTo6Level"))
		{
			Achievements.make(Achievements.playerId, "Upgrade4UnitsTo6Level");
		}
		if (getCounter("UnitUpgrade") >= 6 && Achievements.check(Achievements.playerId, "Upgrade6UnitsTo6Level"))
		{
			Achievements.make(Achievements.playerId, "Upgrade6UnitsTo6Level");
		}
	}

	public static void OnGateUpgrade(TurretInfo toGate)
	{
		if (toGate.level == 4 && Achievements.check(Achievements.playerId, "UpgradeTowerTo5Level"))
		{
			Achievements.make(Achievements.playerId, "UpgradeTowerTo5Level");
		}
	}
}
