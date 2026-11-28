using System;
using UnityEngine;

[Serializable]
public class HeroMap : MonoBehaviourExt
{
	[Serializable]
	public enum Difficulty
	{
		Easy,
		Normal,
		Hard
	}

	public HeroMapDep[] dependences;

	public HeroMapUnit[] units;

	[NonSerialized]
	public static HeroMap instance;

	public virtual void Awake()
	{
		UnityEngine.Object.DontDestroyOnLoad(this);
		instance = this;
	}

	public static StorageUnit SearchUnit(int levelId, int dif)
	{
		int num = 0;
		HeroMapUnit[] array = instance.units;
		int length = array.Length;
		object result;
		while (true)
		{
			if (num < length)
			{
				if (array[num].map.mapId == levelId && array[num].map.difficultyIs(dif))
				{
					result = array[num].unit;
					break;
				}
				num++;
				continue;
			}
			result = null;
			break;
		}
		return (StorageUnit)result;
	}

	public static HeroMapItem Search(int levelId, int dif)
	{
		int num = 0;
		HeroMapDep[] array = instance.dependences;
		int length = array.Length;
		object result;
		while (true)
		{
			if (num < length)
			{
				if (array[num].fromMap.mapId == levelId && array[num].fromMap.difficultyIs(dif))
				{
					result = array[num].toMap;
					break;
				}
				num++;
				continue;
			}
			result = null;
			break;
		}
		return (HeroMapItem)result;
	}
}
