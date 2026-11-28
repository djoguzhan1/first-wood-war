using System;
using UnityEngine;

[Serializable]
public class StorageBullet : MonoBehaviour
{
	public string goldCostKey;

	public UILabel goldLabel;

	public string goldLabelLangKey;

	public PlayerResources cost;

	public int index;

	public int count;

	public StorageBullet()
	{
		goldCostKey = string.Empty;
		goldLabelLangKey = string.Empty;
	}

	public virtual void OnLocalize(Localization loc)
	{
		OnEnable();
	}

	public virtual void OnEnable()
	{
		if (goldCostKey != string.Empty)
		{
			int gold = PlayerPrefs.GetInt(goldCostKey, 5);
			cost.gold = gold;
			string text = Localization.instance.Get(goldLabelLangKey).Replace("##", gold.ToString()).Replace("@@", count.ToString());
			goldLabel.text = text;
		}
	}

	public virtual void Main()
	{
	}
}
