using System;
using System.Collections;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class QuotesConfig : MonoBehaviourExt
{
	[NonSerialized]
	private static QuotesConfig _quotesConfig;

	private QuoteItemConfig[] quotesList;

	public virtual void OnEnable()
	{
	}

	public virtual void Start()
	{
		UnityEngine.Object.DontDestroyOnLoad(this);
		_quotesConfig = this;
		QuoteItemConfig quoteItemConfig = null;
		int num = 0;
		IEnumerator enumerator = GetComponentsInChildren(typeof(QuoteItemConfig)).GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is QuoteItemConfig))
			{
				obj = RuntimeServices.Coerce(obj, typeof(QuoteItemConfig));
			}
			quoteItemConfig = (QuoteItemConfig)obj;
			num++;
		}
		quotesList = new QuoteItemConfig[num];
		num = 0;
		IEnumerator enumerator2 = GetComponentsInChildren(typeof(QuoteItemConfig)).GetEnumerator();
		while (enumerator2.MoveNext())
		{
			object obj2 = enumerator2.Current;
			if (!(obj2 is QuoteItemConfig))
			{
				obj2 = RuntimeServices.Coerce(obj2, typeof(QuoteItemConfig));
			}
			quoteItemConfig = (QuoteItemConfig)obj2;
			quotesList[num] = quoteItemConfig;
			num++;
		}
	}

	public static QuoteItemConfig getRandomQuote()
	{
		return _quotesConfig.quotesList[UnityEngine.Random.Range(0, _quotesConfig.quotesList.Length)];
	}
}
