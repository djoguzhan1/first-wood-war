using System;
using UnityEngine;

[Serializable]
public class MapsConfig : MapsConfigExt
{
	[NonSerialized]
	private static MapsConfig _mapsConfig;

	public virtual void OnEnable()
	{
	}

	public virtual void Start()
	{
		UnityEngine.Object.DontDestroyOnLoad(this);
		_mapsConfig = this;
	}

	public override void _getAndPublishMap(int level)
	{
		MapItem mapItem = Maps.getMapInfo(level) as MapItem;
		mapItem.publish();
	}

	public virtual void copyInfo(LevelStartConditions cond)
	{
	}

	public static MapItemConfig getMapInfo(int level)
	{
		int num = 0;
		Component[] componentsInChildren = _mapsConfig.GetComponentsInChildren(typeof(MapItemConfig));
		int length = componentsInChildren.Length;
		object result;
		while (true)
		{
			if (num < length)
			{
				if (((MapItemConfig)componentsInChildren[num]).info.levelId == level)
				{
					result = (MapItemConfig)componentsInChildren[num];
					break;
				}
				num++;
				continue;
			}
			result = ((MapItemConfig)_mapsConfig.GetComponent(typeof(MapItemConfig))) as MapItemConfig;
			break;
		}
		return (MapItemConfig)result;
	}
}
