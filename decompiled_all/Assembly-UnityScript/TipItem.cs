using System;

[Serializable]
public class TipItem
{
	public string title;

	public string text;

	public virtual void publish()
	{
		PlayerPrefsExt.SetString("TipHeader", title);
		PlayerPrefsExt.SetString("TipText", text);
	}
}
