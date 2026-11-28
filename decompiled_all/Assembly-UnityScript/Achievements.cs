using System;
using UnityEngine;

[Serializable]
public class Achievements : MonoBehaviourExt
{
	[Serializable]
	public enum Type
	{
		Global,
		Local
	}

	[Serializable]
	public enum RepeatType
	{
		Once,
		Repeat
	}

	[Serializable]
	public enum CounterType
	{
		Normal,
		Timer
	}

	[NonSerialized]
	public static int playerId;

	[NonSerialized]
	public static int currentLevelId;

	[NonSerialized]
	private static float startTimer;

	[NonSerialized]
	private static int keyIndex;

	[NonSerialized]
	private static string[] keys = new string[0];

	[NonSerialized]
	private static int groupIndex;

	[NonSerialized]
	private static int[] groups = new int[0];

	public static string[] getKeys(bool all)
	{
		return AchievementsConfig.getKeys(all);
	}

	public static void RestoreToGameCenter()
	{
		int num = 0;
		for (num = 0; num < keys.Length; num++)
		{
			if (isCompleted(1, keys[num]))
			{
				GameCenter.reportAchievement(keys[num], 100f);
			}
		}
	}

	public static void register(Type type, RepeatType repeatType, CounterType counterType, string key, int count)
	{
		setInt(key, "count", count);
		setString(key, "type", type.ToString());
		setString(key, "repeatType", repeatType.ToString());
		setString(key, "counterType", counterType.ToString());
		insertKey(key);
	}

	public static void registerGroup(Type type, RepeatType repeatType, string key, int group, int groupCount)
	{
		if (group > 0)
		{
			setInt(key, "group." + group + ".count", groupCount);
			setString(key, "group." + group + ".repeatType", repeatType.ToString());
			setString(key, "group." + group + ".type", type.ToString());
			insertKey(key);
			groupIndex++;
			int[] array = new int[groups.Length + 1];
			int i;
			for (i = 0; i < groups.Length; i++)
			{
				array[i] = groups[i];
			}
			array.SetValue(group, i);
			groups = array;
		}
	}

	private static void insertKey(string key)
	{
		keyIndex++;
		string[] array = new string[keys.Length + 1];
		int i;
		for (i = 0; i < keys.Length; i++)
		{
			array[i] = keys[i];
		}
		array.SetValue(key, i);
		keys = array;
	}

	public static void make(int playerId, string key)
	{
		if (!NetworkSolutionView.onlineMode && !Players.isBot(playerId))
		{
			playerId = 1;
			setInt(key, playerId + ".completed", getInt(key, playerId + ".completed") + 1);
			AchievementsConfig.make(playerId, key);
			GlobalEvents.OnAchievementMake(key);
		}
	}

	public static bool isCompleted(int playerId, string key)
	{
		playerId = 1;
		return getInt(key, playerId + ".completed") >= 1;
	}

	public static bool isRecommended(int playerId, string key)
	{
		playerId = 1;
		int level = PlayerInfo.resources.level;
		int level2 = AchievementsConfig.getLevel(key);
		return (level > level2) ? true : false;
	}

	public static bool isLevelMap(int playerId, int levelId, string key)
	{
		playerId = 1;
		int levelMapId = AchievementsConfig.getLevelMapId(key);
		return (levelMapId == levelId) ? true : false;
	}

	public static void waitGroup(int playerId, string key, int groupId)
	{
		if (!Players.isBot(playerId))
		{
			int value = getInt(key, "group." + groupId + ".count." + playerId + ".current") + 1;
			setInt(key, "group." + groupId + ".count." + playerId + ".current", value);
		}
	}

	public static bool checkGroup(int playerId, string key, int groupId)
	{
		int result;
		if (NetworkSolutionView.onlineMode)
		{
			result = 0;
		}
		else if (Players.isBot(playerId))
		{
			result = 0;
		}
		else
		{
			playerId = 1;
			if (getInt(key, playerId + ".completed") > 0 && getString(key, "group." + groupId + ".repeatType") == RepeatType.Once.ToString())
			{
				result = 0;
			}
			else if (getInt(key, "group." + groupId + ".count." + playerId + ".current") == getInt(key, "group." + groupId + ".count"))
			{
				int value = getInt(key, "group." + groupId + ".count." + playerId + ".current") + 1;
				setInt(key, "group." + groupId + ".count." + playerId + ".current", value);
				if (getString(key, "group." + groupId + ".repeatType") == RepeatType.Repeat.ToString())
				{
					setInt(key, "group." + groupId + ".count." + playerId + ".current", 0);
				}
				result = 1;
			}
			else
			{
				result = 0;
			}
		}
		return (byte)result != 0;
	}

	public static bool check(int playerId, string key)
	{
		int result;
		if (NetworkSolutionView.onlineMode)
		{
			result = 0;
		}
		else if (Players.isBot(playerId))
		{
			result = 0;
		}
		else
		{
			playerId = 1;
			string text = getString(key, "counterType");
			string text2 = getString(key, "repeatType");
			if (getInt(key, playerId + ".completed") > 0 && text2 == RepeatType.Once.ToString())
			{
				result = 0;
			}
			else
			{
				if (text == CounterType.Timer.ToString())
				{
					float num = getInt(key, "count");
					if (!(Time.time - startTimer >= num) && !(num <= 0f))
					{
						result = 1;
						goto IL_0165;
					}
				}
				if (text == CounterType.Normal.ToString())
				{
					int num2 = getInt(key, "count." + playerId + ".current") + 1;
					setInt(key, "count." + playerId + ".current", num2);
					if (num2 == getInt(key, "count"))
					{
						if (text2 == RepeatType.Repeat.ToString())
						{
							setInt(key, "count." + playerId + ".current", 0);
						}
						result = 1;
						goto IL_0165;
					}
				}
				result = 0;
			}
		}
		goto IL_0165;
		IL_0165:
		return (byte)result != 0;
	}

	public static void OnLevelStart(int levelId)
	{
		currentLevelId = levelId;
		startTimer = Time.time;
		clear(Type.Local);
	}

	public static void OnLevelEnd(int levelId)
	{
		clear(Type.Local);
	}

	public static void OnLevelWin(int levelId)
	{
	}

	public static void OnLevelDefeat(int levelId)
	{
	}

	private static void clear(Type type)
	{
		int num = 0;
		int num2 = 0;
		int num3 = 0;
		for (num = 0; num < keys.Length; num++)
		{
			string rhs = keys[num];
			if (PlayerPrefsExt.GetString("Achievement." + rhs + ".type", string.Empty) == type.ToString())
			{
				for (num3 = 1; num3 <= 5; num3++)
				{
					PlayerPrefsExt.DeleteKey("Achievement." + rhs + ".count." + num3 + ".current");
				}
			}
			for (num2 = 0; num2 < groups.Length; num2++)
			{
				int num4 = groups[num2];
				if (PlayerPrefsExt.GetString("Achievement." + rhs + ".group." + num4 + ".type", string.Empty) == type.ToString())
				{
					for (num3 = 1; num3 <= 5; num3++)
					{
						PlayerPrefsExt.DeleteKey("Achievement." + rhs + ".group." + num4 + ".count." + num3 + ".current");
					}
				}
			}
		}
	}

	private static int getInt(string key, string option)
	{
		return PlayerPrefsExt.GetInt("Achievement." + key + "." + option, 0);
	}

	private static void setInt(string key, string option, int value)
	{
		PlayerPrefsExt.SetInt("Achievement." + key + "." + option, value);
	}

	private static string getString(string key, string option)
	{
		return PlayerPrefsExt.GetString("Achievement." + key + "." + option, string.Empty);
	}

	private static void setString(string key, string option, string value)
	{
		PlayerPrefsExt.SetString("Achievement." + key + "." + option, value);
	}
}
