using System;
using UnityEngine;

[Serializable]
public class UIHideObjectsByPrefs : UIPrefs
{
	public string key;

	public int reqValue;

	public GameObject[] hideObjects;

	public UIHideObjectsByPrefs()
	{
		key = string.Empty;
	}

	public override void UpdateHalf()
	{
		OnPrefsUpdate();
	}

	protected override void OnPrefsUpdate()
	{
		if (string.IsNullOrEmpty(key))
		{
			return;
		}
		int i = 0;
		GameObject[] array = hideObjects;
		for (int length = array.Length; i < length; i++)
		{
			if (!(array[i] != null))
			{
				continue;
			}
			if (PlayerPrefsExt.GetInt(key, 0) == reqValue)
			{
				if (array[i].activeSelf)
				{
					array[i].SetActive(value: false);
				}
			}
			else if (!array[i].activeSelf)
			{
				array[i].SetActive(value: true);
			}
		}
	}
}
