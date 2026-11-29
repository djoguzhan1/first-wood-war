using System;

[Serializable]
public class QuoteItem
{
	public string text;

	public virtual void publish()
	{
		PlayerPrefsExt.SetString("QuoteText", text);
	}
}
