using System;
using System.Collections;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class TipsConfig : MonoBehaviourExt
{
	[NonSerialized]
	private static TipsConfig _tipsConfig;

	private TipItemConfig[] tipsList;

	public virtual void OnEnable()
	{
	}

	public virtual void Start()
	{
		UnityEngine.Object.DontDestroyOnLoad(this);
		_tipsConfig = this;
		TipItemConfig tipItemConfig = null;
		int num = 0;
		IEnumerator enumerator = GetComponentsInChildren(typeof(TipItemConfig)).GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is TipItemConfig))
			{
				obj = RuntimeServices.Coerce(obj, typeof(TipItemConfig));
			}
			tipItemConfig = (TipItemConfig)obj;
			num++;
		}
		tipsList = new TipItemConfig[num];
		num = 0;
		IEnumerator enumerator2 = GetComponentsInChildren(typeof(TipItemConfig)).GetEnumerator();
		while (enumerator2.MoveNext())
		{
			object obj2 = enumerator2.Current;
			if (!(obj2 is TipItemConfig))
			{
				obj2 = RuntimeServices.Coerce(obj2, typeof(TipItemConfig));
			}
			tipItemConfig = (TipItemConfig)obj2;
			tipsList[num] = tipItemConfig;
			num++;
		}
	}

	public static TipItemConfig getRandomTip()
	{
		return _tipsConfig.tipsList[UnityEngine.Random.Range(0, _tipsConfig.tipsList.Length)];
	}
}
