using System;

[Serializable]
public class Quotes : MonoBehaviourExt
{
	public static QuoteItem getQuote()
	{
		QuoteItem quoteItem = new QuoteItem();
		LocalizationSystem localizationSystem = QuotesConfig.getRandomQuote() as LocalizationSystem;
		quoteItem.text = localizationSystem.text;
		return quoteItem;
	}
}
