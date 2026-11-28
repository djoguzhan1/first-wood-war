using System;
using System.Collections.Generic;
using System.IO;
using System.Security.Cryptography;
using System.Text;
using UnityEngine;

public class PlayerPrefsExt
{
	public enum SetType
	{
		SaveGlobal,
		SaveCache,
		SaveGlobalAndSendEvent,
		SaveCacheAndSendEvent
	}

	public enum SlotType
	{
		LoadWithSlot,
		SaveWithSlot,
		LoadWithoutSlot,
		SaveWithoutSlot
	}

	public static string secretKey = "plhfcmnt";

	private static Dictionary<string, int> intCache = new Dictionary<string, int>();

	private static Dictionary<string, string> stringCache = new Dictionary<string, string>();

	private static Dictionary<string, float> floatCache = new Dictionary<string, float>();

	public static string Md5Sum(string strToEncrypt)
	{
		UTF8Encoding uTF8Encoding = new UTF8Encoding();
		byte[] bytes = uTF8Encoding.GetBytes(strToEncrypt);
		MD5CryptoServiceProvider mD5CryptoServiceProvider = new MD5CryptoServiceProvider();
		byte[] array = mD5CryptoServiceProvider.ComputeHash(bytes);
		string text = string.Empty;
		for (int i = 0; i < array.Length; i++)
		{
			text += Convert.ToString(array[i], 16).PadLeft(2, '0');
		}
		return text.PadLeft(32, '0');
	}

	public static void DeleteAll()
	{
		string persistentDataPath = Application.persistentDataPath;
		string text = persistentDataPath + "/assemblyData.unity3d";
		FileInfo fileInfo = new FileInfo(text);
		if (fileInfo.Exists)
		{
			File.Delete(text);
		}
		text = persistentDataPath + "/updateData.unity3d";
		fileInfo = new FileInfo(text);
		if (fileInfo.Exists)
		{
			File.Delete(text);
		}
		PlayerPrefs.DeleteAll();
	}

	public static void DeleteKey(string key)
	{
		key = "SaveLoad.currentSlot." + GetInt("SaveLoad.currentSlot", 0, SlotType.LoadWithoutSlot) + key;
		if (intCache.ContainsKey(key))
		{
			intCache.Remove(key);
		}
		if (stringCache.ContainsKey(key))
		{
			stringCache.Remove(key);
		}
		if (floatCache.ContainsKey(key))
		{
			floatCache.Remove(key);
		}
		if (PlayerPrefs.HasKey(key))
		{
			PlayerPrefs.DeleteKey(key);
		}
	}

	public static bool HasKey(string key)
	{
		return PlayerPrefs.HasKey(key);
	}

	public static void firstRunPassed()
	{
		string persistentDataPath = Application.persistentDataPath;
		string text = persistentDataPath + "/updateData.unity3d";
		FileInfo fileInfo = new FileInfo(text);
		if (!fileInfo.Exists)
		{
			FileStream fileStream = new FileStream(text, FileMode.Create);
			fileStream.WriteByte(0);
			fileStream.Close();
		}
	}

	public static bool isFirstRun()
	{
		string persistentDataPath = Application.persistentDataPath;
		string fileName = persistentDataPath + "/updateData.unity3d";
		FileInfo fileInfo = new FileInfo(fileName);
		if (fileInfo.Exists)
		{
			return false;
		}
		return true;
	}

	public static void saveHacked()
	{
		string persistentDataPath = Application.persistentDataPath;
		string text = persistentDataPath + "/assemblyData.unity3d";
		FileInfo fileInfo = new FileInfo(text);
		if (!fileInfo.Exists)
		{
			FileStream fileStream = new FileStream(text, FileMode.Create);
			fileStream.WriteByte(7);
			fileStream.Close();
		}
	}

	public static bool isHacked()
	{
		if (Application.platform != RuntimePlatform.OSXEditor && Application.platform != RuntimePlatform.WindowsEditor)
		{
			string persistentDataPath = Application.persistentDataPath;
			string fileName = persistentDataPath + "/assemblyData.unity3d";
			FileInfo fileInfo = new FileInfo(fileName);
			if (fileInfo.Exists)
			{
				return true;
			}
		}
		return false;
	}

	public static void SetIntSecure(string key, int value)
	{
		if (GetInt(key, 0) != value)
		{
			SetInt(key, value);
		}
	}

	public static int GetIntSecure(string key, int defaultValue)
	{
		return GetInt(key, defaultValue);
	}

	public static void SetInt(string key, int value)
	{
		SetInt(key, value, SetType.SaveGlobalAndSendEvent);
	}

	public static void SetInt(string key, int value, SetType type)
	{
		SetInt(key, value, SetType.SaveGlobalAndSendEvent, SlotType.SaveWithSlot);
	}

	public static void SetInt(string key, int value, SetType type, SlotType slotType)
	{
		if (slotType == SlotType.SaveWithSlot)
		{
			key = "SaveLoad.currentSlot." + GetInt("SaveLoad.currentSlot", 0, SlotType.LoadWithoutSlot) + key;
		}
		if (intCache.ContainsKey(key))
		{
			intCache[key] = value;
		}
		else
		{
			intCache.Add(key, value);
		}
		if (type == SetType.SaveGlobal || type == SetType.SaveGlobalAndSendEvent)
		{
			PlayerPrefs.SetInt(key, value);
		}
		if (type == SetType.SaveCacheAndSendEvent || type == SetType.SaveGlobalAndSendEvent)
		{
			GlobalEventsExt.OnSetKeyEvent();
		}
	}

	public static int GetInt(string key)
	{
		return GetInt(key, 0);
	}

	public static int GetInt(string key, int defaultValue)
	{
		return GetInt(key, defaultValue, SlotType.LoadWithSlot);
	}

	public static int GetIntSlot(string key, int defaultValue, int slot)
	{
		key = "SaveLoad.currentSlot." + slot + string.Empty + key;
		return GetInt(key, defaultValue, SlotType.LoadWithoutSlot);
	}

	public static int GetInt(string key, int defaultValue, SlotType slotType)
	{
		if (slotType == SlotType.LoadWithSlot)
		{
			key = "SaveLoad.currentSlot." + GetInt("SaveLoad.currentSlot", 0, SlotType.LoadWithoutSlot) + key;
		}
		if (!intCache.ContainsKey(key))
		{
			intCache.Add(key, PlayerPrefs.GetInt(key, defaultValue));
		}
		if (intCache[key] == -15)
		{
			intCache[key] = 15;
		}
		return intCache[key];
	}

	public static void SetString(string key, string value)
	{
		SetString(key, value, SetType.SaveGlobalAndSendEvent);
	}

	public static void SetString(string key, string value, SetType type)
	{
		SetString(key, value, SetType.SaveGlobalAndSendEvent, SlotType.SaveWithSlot);
	}

	public static void SetString(string key, string value, SetType type, SlotType slotType)
	{
		if (slotType == SlotType.SaveWithSlot)
		{
			key = "SaveLoad.currentSlot." + GetInt("SaveLoad.currentSlot", 0, SlotType.LoadWithoutSlot) + key;
		}
		if (stringCache.ContainsKey(key))
		{
			stringCache[key] = value;
		}
		else
		{
			stringCache.Add(key, value);
		}
		if (type == SetType.SaveCacheAndSendEvent || type == SetType.SaveGlobalAndSendEvent)
		{
			PlayerPrefs.SetString(key, value);
		}
		if (type == SetType.SaveCacheAndSendEvent || type == SetType.SaveGlobalAndSendEvent)
		{
			GlobalEventsExt.OnSetKeyEvent();
		}
	}

	public static string GetString(string key)
	{
		return GetString(key, string.Empty);
	}

	public static string GetString(string key, string defaultValue)
	{
		return GetString(key, defaultValue, SlotType.LoadWithSlot);
	}

	public static string GetString(string key, string defaultValue, SlotType slotType)
	{
		if (slotType == SlotType.LoadWithSlot)
		{
			key = "SaveLoad.currentSlot." + GetInt("SaveLoad.currentSlot", 0, SlotType.LoadWithoutSlot) + key;
		}
		if (!stringCache.ContainsKey(key))
		{
			stringCache[key] = PlayerPrefs.GetString(key, defaultValue);
		}
		return stringCache[key];
	}

	public static void SetFloat(string key, float value)
	{
		SetFloat(key, value, SetType.SaveGlobalAndSendEvent);
	}

	public static void SetFloat(string key, float value, SetType type)
	{
		SetFloat(key, value, SetType.SaveGlobalAndSendEvent, SlotType.SaveWithSlot);
	}

	public static void SetFloat(string key, float value, SetType type, SlotType slotType)
	{
		if (slotType == SlotType.SaveWithSlot)
		{
			key = "SaveLoad.currentSlot." + GetInt("SaveLoad.currentSlot", 0, SlotType.LoadWithoutSlot) + key;
		}
		if (floatCache.ContainsKey(key))
		{
			floatCache[key] = value;
		}
		else
		{
			floatCache.Add(key, value);
		}
		if (type == SetType.SaveCacheAndSendEvent || type == SetType.SaveGlobalAndSendEvent)
		{
			PlayerPrefs.SetFloat(key, value);
		}
		if (type == SetType.SaveCacheAndSendEvent || type == SetType.SaveGlobalAndSendEvent)
		{
			GlobalEventsExt.OnSetKeyEvent();
		}
	}

	public static float GetFloat(string key)
	{
		return GetFloat(key, 0f);
	}

	public static float GetFloat(string key, float defaultValue)
	{
		return GetFloat(key, defaultValue, SlotType.LoadWithSlot);
	}

	public static float GetFloat(string key, float defaultValue, SlotType slotType)
	{
		if (slotType == SlotType.LoadWithSlot)
		{
			key = "SaveLoad.currentSlot." + GetInt("SaveLoad.currentSlot", 0, SlotType.LoadWithoutSlot) + key;
		}
		if (!floatCache.ContainsKey(key))
		{
			floatCache[key] = PlayerPrefs.GetFloat(key, defaultValue);
		}
		return floatCache[key];
	}
}
