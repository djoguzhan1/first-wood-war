using System;
using System.Collections.Generic;
using Boo.Lang;
using CompilerGenerated;
using MEService;
using UnityEngine;

[Serializable]
public class Skills : MonoBehaviourExt
{
	[NonSerialized]
	private static PlayerResources resources;

	[NonSerialized]
	private static PlayerResources miningOnLevel;

	[NonSerialized]
	private static int pointsOnLevelUp = 10;

	[NonSerialized]
	private static bool checkIteration;

	[NonSerialized]
	private static int saveIteration;

	[NonSerialized]
	private static int lastSaveIteration;

	[NonSerialized]
	private static Dictionary<string, int> skillsValueDic = new Dictionary<string, int>();

	[NonSerialized]
	private static string[] skillsKeys = new string[21]
	{
		"units.cost", "units.upgrade.cost", "units.health.lifes", "units.damage.range", "units.movement.speed", "units.attack.range", "units.movement.slowSpeed", "units.special.value", "units.special.chance", "towers.cost",
		"towers.upgrade.cost", "towers.health.lifes", "towers.attack.range", "towers.damage.range", "trebuchet.reload.time", "trebuchet.fire.destroyRadius", "trebuchet.fire.speed", "trebuchet.fire.damage", "resources.woodMax", "workers.movement.speed",
		"workers.attack.damage"
	};

	public static float calcSpecialValue(int playerId, float value)
	{
		return getValue(playerId, "units.special.value", value, SkillType.Plus);
	}

	public static bool calcSpecialChance(int playerId, float value)
	{
		int result;
		if (value == 0f)
		{
			result = 0;
		}
		else
		{
			int num = UnityEngine.Random.Range(1, 100);
			float value2 = getValue(playerId, "units.special.chance", value, SkillType.Plus);
			result = ((!((float)num > value2) && !(value2 <= 0f)) ? 1 : 0);
		}
		return (byte)result != 0;
	}

	public static void addValue(int playerId, SkillItem skillItem, int value)
	{
		if (canSpentLevelPoints(value) && skillItem.addValue())
		{
			spentLevelPoints(value);
			skillItem.save();
		}
	}

	public static int getValue(int playerId, string key, int val)
	{
		return getValue(playerId, key, val, SkillType.Minus);
	}

	public static float getValueProc(int playerId, string key)
	{
		return getValue(playerId, key);
	}

	public static int getValue(int playerId, string key, int val, SkillType skillType)
	{
		float num = getValue(playerId, key);
		float num2 = Mathf.CeilToInt((float)val / 100f * num);
		return (skillType != SkillType.Minus) ? ((int)((float)val + num2)) : ((int)((float)val - num2));
	}

	public static float getValue(int playerId, string key, float val)
	{
		return getValue(playerId, key, val, SkillType.Minus);
	}

	public static float getValue(int playerId, string key, float val, SkillType skillType)
	{
		float num = getValue(playerId, key);
		float num2 = val / 100f * num;
		return (skillType != SkillType.Minus) ? (val + num2) : (val - num2);
	}

	public static PlayerResources getValue(int playerId, string key, PlayerResources val)
	{
		return getValue(playerId, key, val, SkillType.Minus, ResourcesType.Wood);
	}

	public static PlayerResources getValue(int playerId, string key, PlayerResources val, SkillType skillType)
	{
		return getValue(playerId, key, val, skillType, ResourcesType.Wood);
	}

	public static PlayerResources getValue(int playerId, string key, PlayerResources val, ResourcesType resourcesType)
	{
		return getValue(playerId, key, val, SkillType.Minus, resourcesType);
	}

	public static PlayerResources getValue(int playerId, string key, PlayerResources val, SkillType skillType, ResourcesType resourcesType)
	{
		int num = 0;
		int num2 = 0;
		PlayerResources playerResources = new PlayerResources();
		playerResources.mining(val);
		switch (resourcesType)
		{
		case ResourcesType.Wood:
			num = val.wood;
			num2 = playerResources.wood;
			break;
		case ResourcesType.Mana:
			num = val.mana;
			num2 = playerResources.mana;
			break;
		case ResourcesType.Gold:
			num = val.gold;
			num2 = playerResources.gold;
			break;
		case ResourcesType.Gems:
			num = val.gems;
			num2 = playerResources.gems;
			break;
		}
		int value = getValue(playerId, key);
		int num3 = Mathf.CeilToInt((float)num / 100f * (float)value);
		if (skillType == SkillType.Minus)
		{
			num2 -= num3;
		}
		if (skillType == SkillType.Plus)
		{
			num2 += num3;
		}
		switch (resourcesType)
		{
		case ResourcesType.Wood:
			playerResources.wood = num2;
			break;
		case ResourcesType.Mana:
			playerResources.mana = num2;
			break;
		case ResourcesType.Gold:
			playerResources.gold = num2;
			break;
		case ResourcesType.Gems:
			playerResources.gems = num2;
			break;
		}
		return playerResources;
	}

	public static void updateValueKeyCache(string key, int v)
	{
		if (!skillsValueDic.ContainsKey(key))
		{
			skillsValueDic.Add(key, v);
		}
		else
		{
			skillsValueDic[key] = v;
		}
	}

	private static int getValue(int playerId, string key)
	{
		return getValueLocal(playerId, key);
	}

	private static int getValueLocal(int playerId, string key)
	{
		int result;
		if (!NetworkSolutionView.skirmishMode && Players.isBot(playerId))
		{
			result = LevelStartConditions.getBotSkillValue(key, PlayerPrefsExt.GetInt("LevelDifficulty", 0));
		}
		else
		{
			int intSecure = PlayerPrefsExt.GetIntSecure("Skills." + key + ".value", 0);
			result = intSecure;
		}
		return result;
	}

	public static bool canSpentLevelPoints(int value)
	{
		return (getLevelPoints() >= value) ? true : false;
	}

	public static int getLevelPoints()
	{
		return (int)Service.user.properties.getValue("PlayerLevelPoints");
	}

	public static void spentLevelPoints(int value)
	{
		Service.user.properties.subValue("PlayerLevelPoints", value);
		PlayerPrefsExt.SetIntSecure("PlayerLevelPoints", PlayerPrefsExt.GetIntSecure("PlayerLevelPoints", 0) - value);
	}

	public static void addLevelPoints(int value)
	{
		Service.user.properties.addValue("PlayerLevelPoints", value);
		Service.RegisterUser(onRegisterUser);
		PlayerPrefsExt.SetIntSecure("PlayerLevelPoints", PlayerPrefsExt.GetIntSecure("PlayerLevelPoints", 0) + value);
	}

	public static void onInitUser(int slotId)
	{
		int i = 0;
		string[] array = skillsKeys;
		for (int length = array.Length; i < length; i++)
		{
			if (PlayerPrefsExt.GetInt(array[i] + ".currentValue", 0) != 0)
			{
				Service.SetInitValue(array[i] + ".currentValue", (uint)slotId, PlayerPrefsExt.GetInt(array[i] + ".currentValue", 0));
			}
			if (PlayerPrefsExt.GetInt(array[i] + ".currentValue", 0) == 10)
			{
				PlayerPrefsExt.SetInt("Skills." + array[i] + ".completed", 1);
			}
			else
			{
				PlayerPrefsExt.SetInt("Skills." + array[i] + ".completed", 0);
			}
			PlayerPrefsExt.SetInt(array[i] + ".currentValue", 0);
		}
	}

	public static void onRegisterUser(MEService.WWW.ResponseState state, User user)
	{
		PlayerPrefsExt.SetIntSecure("PlayerLevelPoints", (int)Service.user.properties.getValue("PlayerLevelPoints"));
		int num = 0;
		int i = 0;
		string[] array = skillsKeys;
		for (int length = array.Length; i < length; i++)
		{
			num = (int)Service.user.properties.getValue(array[i] + ".currentValue");
			PlayerPrefsExt.SetInt(array[i] + ".currentValue", num, PlayerPrefsExt.SetType.SaveCache);
			if (num == 10)
			{
				PlayerPrefsExt.SetInt("Skills." + array[i] + ".completed", 1);
			}
		}
		GlobalEvents.OnSetKey();
	}

	public static void OnLevelEnd()
	{
		float valueFloat = Statistic.getValueFloat(1, "gameTime");
		Statistic.setValueLocal(1, "gameTime", Time.time - valueFloat);
	}

	public static void OnLevelWin()
	{
		string key = "Level" + PlayerPrefsExt.GetInt("LastLevel", 0) + "Wins" + PlayerPrefsExt.GetInt("LevelDifficulty", 0);
		int value = PlayerPrefsExt.GetIntSecure(key, 0) + 1;
		PlayerPrefsExt.SetIntSecure(key, value);
		Service.user.properties.addValue(key, 1);
		float num = 0f;
		float num2 = 0f;
		if (resources != null)
		{
			num = resources.gems;
			num2 = resources.gold;
			Service.user.properties.addValue("ResourcesGold", num2);
			Service.user.properties.addValue("ResourcesGems", num);
			PlayerInfo.addResources(resources, PlayerResourcesAddType.AddGlobalResources);
			resources = null;
			if (!(num2 <= 0f))
			{
				Analytics.logEvent("Win level", new Hash { 
				{
					"Difficulty",
					"Level: " + PlayerPrefsExt.GetInt("LastLevel", 0) + "; Difficulty: " + PlayerPrefsExt.GetInt("LevelDifficulty", 0)
				} });
			}
		}
		Service.RegisterUser();
		PlayerInfo.checkLevel(miningOnLevel, new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(OnLevelUp)));
		PlayerPrefsExt.SetIntSecure("CurrentLevel.gained.gems", (int)((float)miningOnLevel.gems + num));
		PlayerPrefsExt.SetIntSecure("CurrentLevel.gained.gold", (int)((float)miningOnLevel.gold + num2));
	}

	public static void OnLevelUp()
	{
		addLevelPoints(pointsOnLevelUp);
	}

	public static void OnUnitDie(int playerId, PlayerResources resources)
	{
		PlayerResources value = getValue(playerId, "unit.die.cost", resources, SkillType.Plus, ResourcesType.Gems);
		miningOnLevel.mining(value);
		PlayerInfo.addResources(value, PlayerResourcesAddType.AddAll);
	}

	public static void OnLevelStart(PlayerResources resources)
	{
		Skills.resources = new PlayerResources();
		if (NetworkSolutionView.onlineMode)
		{
			miningOnLevel = new PlayerResources();
			Statistic.init();
			Statistic.setValueLocal(1, "gameTime", Time.time);
		}
		else
		{
			miningOnLevel = new PlayerResources();
			miningOnLevel.start();
			Statistic.init();
			Statistic.setValueLocal(1, "gameTime", Time.time);
			Skills.resources.mining(resources);
		}
	}

	public static int getPlayTime()
	{
		return getPlayTime(PlayerPrefsExt.GetInt("LastLevel", 0), PlayerPrefsExt.GetInt("LevelDifficulty", 0));
	}

	public static int getPlayTime(int levelId)
	{
		return getPlayTime(levelId, PlayerPrefsExt.GetInt("LevelDifficulty", 0));
	}

	public static int getPlayTime(int levelId, int diff)
	{
		string key = "Level" + levelId + "Wins" + diff;
		return PlayerPrefsExt.GetIntSecure(key, 0);
	}
}
