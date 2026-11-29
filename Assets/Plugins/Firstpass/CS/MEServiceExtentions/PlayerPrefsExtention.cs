using UnityEngine;
namespace MEServiceExtentions
{
	public static class PlayerPrefsExtention
	{
		public static void SetBool(string key, bool value)
		{
			PlayerPrefs.SetInt(key, value ? 1 : 0);
		}

		public static bool GetBool(string key, bool defaultValue)
		{
			return PlayerPrefs.GetInt(key, defaultValue ? 1 : 0) == 1;
		}

		public static void SetUInt(string key, uint value)
		{
			PlayerPrefs.SetInt(key, (int)value);
		}

		public static uint GetUInt(string key, uint defaultValue)
		{
			return (uint)PlayerPrefs.GetInt(key, (int)defaultValue);
		}
	}
}
