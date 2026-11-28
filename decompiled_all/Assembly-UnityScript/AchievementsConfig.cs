using System;
using System.Collections;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class AchievementsConfig : MonoBehaviourExt
{
	public int index;

	[NonSerialized]
	public static AchievementsConfig _achievements;

	public virtual void OnEnable()
	{
	}

	public static string getIcon(string key)
	{
		AchievementConfigItem item = _achievements.getItem(key);
		return (!(item == null)) ? item.getIcon() : null;
	}

	public static string getDescription(string key)
	{
		AchievementConfigItem item = _achievements.getItem(key);
		return (!(item == null)) ? item.getDescription() : null;
	}

	public static string getTitle(string key)
	{
		AchievementConfigItem item = _achievements.getItem(key);
		return (!(item == null)) ? item.getTitle() : null;
	}

	public static int getLevelMapId(string key)
	{
		AchievementConfigItem item = _achievements.getItem(key);
		return (!(item == null)) ? item.getLevelMapId() : 0;
	}

	public static int getLevel(string key)
	{
		AchievementConfigItem item = _achievements.getItem(key);
		return (!(item == null)) ? item.getLevel() : 0;
	}

	public static bool isSeparator(string key)
	{
		AchievementConfigItem item = _achievements.getItem(key);
		return !(item == null) && item.separator;
	}

	public static bool isHeader(string key)
	{
		AchievementConfigItem item = _achievements.getItem(key);
		return !(item == null) && item.headerOnly;
	}

	public static void make(int playerId, string key)
	{
		if (!(_achievements == null))
		{
			AchievementConfigItem item = _achievements.getItem(key);
			if (!(item == null))
			{
				item.make(playerId);
			}
		}
	}

	public static string[] getKeys(bool getAll)
	{
		return _achievements.getItemsKeys(getAll);
	}

	private string[] getItemsKeys(bool getAll)
	{
		AchievementConfigItem achievementConfigItem = null;
		int num = 0;
		IEnumerator enumerator = GetComponentsInChildren(typeof(AchievementConfigItem)).GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is AchievementConfigItem))
			{
				obj = RuntimeServices.Coerce(obj, typeof(AchievementConfigItem));
			}
			achievementConfigItem = (AchievementConfigItem)obj;
			if ((!getAll && !achievementConfigItem.separator && !achievementConfigItem.headerOnly) || getAll)
			{
				num++;
			}
		}
		string[] array = new string[num];
		num = 0;
		IEnumerator enumerator2 = GetComponentsInChildren(typeof(AchievementConfigItem)).GetEnumerator();
		while (enumerator2.MoveNext())
		{
			object obj2 = enumerator2.Current;
			if (!(obj2 is AchievementConfigItem))
			{
				obj2 = RuntimeServices.Coerce(obj2, typeof(AchievementConfigItem));
			}
			achievementConfigItem = (AchievementConfigItem)obj2;
			if ((!getAll && !achievementConfigItem.separator && !achievementConfigItem.headerOnly) || getAll)
			{
				array[num++] = achievementConfigItem.key;
			}
		}
		return array;
	}

	public virtual AchievementConfigItem getItem(string key)
	{
		int num = 0;
		Component[] componentsInChildren = GetComponentsInChildren(typeof(AchievementConfigItem));
		int length = componentsInChildren.Length;
		object result;
		while (true)
		{
			if (num < length)
			{
				if (((AchievementConfigItem)componentsInChildren[num]).key == key)
				{
					result = (AchievementConfigItem)componentsInChildren[num];
					break;
				}
				num++;
				continue;
			}
			result = null;
			break;
		}
		return (AchievementConfigItem)result;
	}

	public virtual void Awake()
	{
		if (Application.isPlaying)
		{
			UnityEngine.Object.DontDestroyOnLoad(this);
			_achievements = this;
		}
	}
}
