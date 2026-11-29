using System;
using Boo.Lang.Runtime;

[Serializable]
public class LevelStartConditions : MonoBehaviourExt
{
	[NonSerialized]
	private static LevelStartConditions instance;

	private int levelId;

	private MapItem mapInfo;

	public virtual void Awake()
	{
		instance = this;
		levelId = PlayerPrefsExt.GetInt("LastLevel", 1);
		mapInfo = Maps.getMapInfo(levelId);
	}

	public static int getBotSkillValue(string key, int dif)
	{
		return (!RuntimeServices.EqualityOperator(instance.mapInfo.botSkills, null)) ? instance.mapInfo.botSkills.getValue(key, dif) : 0;
	}

	public static bool getDefaultArmyBuildPlayer(int dif)
	{
		return dif switch
		{
			3 => instance.mapInfo.botPlayer.nightMare.armyDefaultCanBuild, 
			2 => instance.mapInfo.botPlayer.hard.armyDefaultCanBuild, 
			1 => instance.mapInfo.botPlayer.normal.armyDefaultCanBuild, 
			_ => instance.mapInfo.botPlayer.easy.armyDefaultCanBuild, 
		};
	}

	public static StorageUnit[] getUnitsPlayer(int dif)
	{
		return dif switch
		{
			3 => instance.mapInfo.botPlayer.nightMare.getUnits(), 
			2 => instance.mapInfo.botPlayer.hard.getUnits(), 
			1 => instance.mapInfo.botPlayer.normal.getUnits(), 
			_ => instance.mapInfo.botPlayer.easy.getUnits(), 
		};
	}

	public static bool getDefaultArmyBuild(int dif)
	{
		return dif switch
		{
			3 => instance.mapInfo.bot.nightMare.armyDefaultCanBuild, 
			2 => instance.mapInfo.bot.hard.armyDefaultCanBuild, 
			1 => instance.mapInfo.bot.normal.armyDefaultCanBuild, 
			_ => instance.mapInfo.bot.easy.armyDefaultCanBuild, 
		};
	}

	public static bool getSkirmishArmyBuild()
	{
		return instance.mapInfo.skirmish.armyDefaultCanBuild;
	}

	public static StorageUnit[] getSkirmishUnits()
	{
		return instance.mapInfo.skirmish.getUnits();
	}

	public static StorageUnit[] getUnits(int dif)
	{
		return dif switch
		{
			3 => instance.mapInfo.bot.nightMare.getUnits(), 
			2 => instance.mapInfo.bot.hard.getUnits(), 
			1 => instance.mapInfo.bot.normal.getUnits(), 
			_ => instance.mapInfo.bot.easy.getUnits(), 
		};
	}

	public static PlayerResources getPlayerResources(int dif)
	{
		return dif switch
		{
			3 => instance.mapInfo.playerNightMare, 
			2 => instance.mapInfo.playerHard, 
			1 => instance.mapInfo.playerNormal, 
			_ => instance.mapInfo.playerEasy, 
		};
	}

	public static PlayerResources getBotResources(int dif)
	{
		return dif switch
		{
			3 => instance.mapInfo.bot.getNightMareResources(), 
			2 => instance.mapInfo.bot.getHardResources(), 
			1 => instance.mapInfo.bot.getNormalResources(), 
			_ => instance.mapInfo.bot.getEasyResources(), 
		};
	}
}
