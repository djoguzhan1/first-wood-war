using System;
using UnityEngine;

[Serializable]
public class LocalizationSystem : NS
{
	[HideInInspector]
	public string _title;

	[HideInInspector]
	public string _text;

	public override string title
	{
		get
		{
			return (!(Localization.instance == null) && Application.isPlaying) ? Localization.instance.Get(_title) : _title;
		}
		set
		{
			_title = value;
		}
	}

	public override string text
	{
		get
		{
			return (!(Localization.instance == null) && Application.isPlaying) ? Localization.instance.Get(_text) : _text;
		}
		set
		{
			_text = value;
		}
	}

	public virtual void updateUI()
	{
		Transform transform = null;
		transform = this.transform.Find("Header");
		if ((bool)transform)
		{
			UILabel uILabel = ((UILabel)transform.GetComponent(typeof(UILabel))) as UILabel;
			if ((bool)uILabel)
			{
				uILabel.text = title;
			}
		}
		transform = this.transform.Find("Description");
		if ((bool)transform)
		{
			UILabel uILabel2 = ((UILabel)transform.GetComponent(typeof(UILabel))) as UILabel;
			if ((bool)uILabel2)
			{
				uILabel2.text = text;
			}
		}
	}

	public static string getPostfix()
	{
		return Localization.getPostfix();
	}

	public static string getDeclination(int count, string one, string two, string many)
	{
		return (Localization.instance.currentLanguage == "Russian") ? ((count == 1) ? (one + getPostfix()) : ((count <= 4) ? (two + getPostfix()) : (many + getPostfix()))) : ((count != 1) ? many : one);
	}
}
