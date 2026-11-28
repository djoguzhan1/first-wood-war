using System;

[Serializable]
public class Statistic : MonoBehaviourExt
{
	[NonSerialized]
	private static string[] keys = new string[0];

	public static void init()
	{
		keys = new string[10];
		keys[0] = "unitsBuilded";
		keys[1] = "unitsKilled";
		keys[2] = "woodSpent";
		keys[3] = "pointsCatched";
		keys[4] = "gameTime";
		keys[5] = "nutsSpent";
		keys[6] = "experienceGained";
		clearLocal();
	}

	private static void insertKey(string key)
	{
		int num = 0;
		for (num = 0; num < keys.Length; num++)
		{
			if (keys[num] == key)
			{
				return;
			}
		}
		string[] array = new string[keys.Length + 1];
		for (num = 0; num < keys.Length; num++)
		{
			array[num] = keys[num];
		}
		array.SetValue(key, num);
		keys = array;
	}

	public static void clearLocal()
	{
		for (int i = 0; i < keys.Length; i++)
		{
			if (keys[i] != null)
			{
				PlayerPrefsExt.DeleteKey("Statistic." + keys[i].ToString() + ".local.value");
			}
		}
		keys = new string[0];
	}

	public static void addValueLocal(int playerId, string key)
	{
		addValueLocal(playerId, key, 1);
	}

	public static float getValueFloat(int playerId, string key)
	{
		return (!Players.isBot(playerId)) ? PlayerPrefsExt.GetFloat("Statistic." + key + ".local.value") : 0f;
	}

	public static void setValueLocal(int playerId, string key, float value)
	{
		if (!Players.isBot(playerId))
		{
			PlayerPrefsExt.SetFloat("Statistic." + key + ".local.value", value);
		}
	}

	public static void addValueLocal(int playerId, string key, int value)
	{
		if (!Players.isBot(playerId))
		{
			insertKey(key);
			PlayerPrefsExt.SetInt("Statistic." + key + ".local.value", PlayerPrefsExt.GetInt("Statistic." + key + ".local.value", 0) + value);
		}
	}

	public static void addValue(int playerId, string key)
	{
		addValue(playerId, key, 1);
	}

	public static void addValue(int playerId, string key, int value)
	{
		addValueLocal(playerId, key, value);
		if (!Players.isBot(playerId))
		{
			PlayerPrefsExt.SetInt("Statistic." + key + ".value", PlayerPrefsExt.GetInt("Statistic." + key + ".value", 0) + value);
		}
	}
}
