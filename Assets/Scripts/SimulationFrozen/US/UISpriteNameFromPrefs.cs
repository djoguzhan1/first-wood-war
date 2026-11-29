using System;
using UnityEngine;

[Serializable]
public class UISpriteNameFromPrefs : MonoBehaviourExtHalf
{
	public string spriteName;

	public string key;

	private UISprite uiSprite;

	private UITexture uiTexture;

	public bool canBeNull;

	private Material mat;

	private int oldValue;

	public UISpriteNameFromPrefs()
	{
		spriteName = string.Empty;
		key = string.Empty;
		oldValue = -1;
	}

	private string replace()
	{
		int num = PlayerPrefsExt.GetInt(key, 0);
		string result;
		if (oldValue != num)
		{
			if (uiTexture != null)
			{
				uiTexture.material.mainTexture = null;
			}
			oldValue = num;
			if (num != 0 || canBeNull)
			{
				result = spriteName.Replace("##", num.ToString());
				goto IL_0096;
			}
			if (uiTexture != null)
			{
				uiTexture.color = Color.black;
			}
		}
		result = string.Empty;
		goto IL_0096;
		IL_0096:
		return result;
	}

	public virtual void Start()
	{
		uiSprite = ((UISprite)GetComponent(typeof(UISprite))) as UISprite;
		uiTexture = ((UITexture)GetComponent(typeof(UITexture))) as UITexture;
		if (uiTexture != null)
		{
			uiTexture.color = Color.black;
		}
		mat = new Material(Shader.Find("Unlit/Transparent Colored") as Shader);
	}

	public override void UpdateHalf()
	{
		string text = replace();
		if (!string.IsNullOrEmpty(key) && text != string.Empty)
		{
			if (uiTexture != null)
			{
				mat.mainTexture = Resources.Load(text) as Texture;
				uiTexture.material = null;
				uiTexture.material = mat;
				uiTexture.material.mainTexture = mat.mainTexture;
				uiTexture.color = Color.white;
			}
			else
			{
				uiSprite.spriteName = text;
			}
		}
	}
}
