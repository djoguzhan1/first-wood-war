using System;
using UnityEngine;

[Serializable]
public class SaveLoadSlot : MonoBehaviourExt
{
	public int slotIndex;

	public UISprite uiBack;

	public UILabel uiHeader;

	public UILabel uiLevel;

	public SaveLoad main;

	private BoxCollider bc;

	public virtual void Awake()
	{
		bc = ((BoxCollider)GetComponent(typeof(BoxCollider))) as BoxCollider;
	}

	public virtual void setEnabled(bool val)
	{
		if (val)
		{
			bc.enabled = true;
			uiBack.color = new Color32((byte)byte.MaxValue, (byte)byte.MaxValue, (byte)byte.MaxValue, (byte)byte.MaxValue);
		}
		else
		{
			bc.enabled = false;
			uiBack.color = new Color32((byte)byte.MaxValue, (byte)byte.MaxValue, (byte)byte.MaxValue, (byte)25);
		}
	}

	public virtual void LoadGameSlot()
	{
		Debug.LogError("SI " + slotIndex);
		main.StartCoroutine(main.LoadGameSlot(slotIndex));
	}

	public virtual void update()
	{
		string text = Localization.instance.Get("SaveSlot1");
		text = text.Replace("##", (slotIndex + 1).ToString());
		string text2 = Localization.instance.Get("SaveSlot2");
		text2 = text2.Replace("##", PlayerPrefsExt.GetIntSlot("ResourcesGold", 0, slotIndex).ToString());
		text2 = text2.Replace("%%", PlayerPrefsExt.GetIntSlot("PlayerLevel", 0, slotIndex).ToString());
		Debug.LogError("txt: " + text2);
		uiHeader.text = text;
		uiLevel.text = text2;
	}
}
