using UnityEngine;

[AddComponentMenu("NGUI/UI/Localize")]
public class UILocalize : MonoBehaviour
{
	public string key;

	private string mLanguage;

	private bool mStarted;

	private UITable uiTable;

	private void OnLocalize(Localization loc)
	{
		if (!(mLanguage != loc.currentLanguage))
		{
			return;
		}
		UIWidget component = GetComponent<UIWidget>();
		UILabel uILabel = component as UILabel;
		UISprite uISprite = component as UISprite;
		UILabelFromPrefsBridge component2 = GetComponent<UILabelFromPrefsBridge>();
		if (string.IsNullOrEmpty(mLanguage) && string.IsNullOrEmpty(key) && uILabel != null)
		{
			key = uILabel.text;
		}
		string text = ((!string.IsNullOrEmpty(key)) ? loc.Get(key) : loc.Get(component.name));
		Component component3 = null;
		if (uILabel != null)
		{
			component3 = uILabel.font;
			if (component3 != null)
			{
				UILocalizeFont component4 = component3.GetComponent<UILocalizeFont>();
				if (component4 != null)
				{
					component4.OnLocalize(loc);
				}
			}
		}
		else if (uISprite != null)
		{
			component3 = uISprite.atlas;
			if (component3 != null)
			{
				UILocalizeAtlas component5 = component3.GetComponent<UILocalizeAtlas>();
				if (component5 != null)
				{
					component5.OnLocalize(loc);
				}
			}
		}
		if (component2 != null)
		{
			component2.text = text;
		}
		else if (uILabel != null)
		{
			uILabel.text = text;
		}
		else if (uISprite != null)
		{
			uISprite.spriteName = text;
			uISprite.cachedTransform.localScale = uISprite.size;
			uISprite.MakePixelPerfect();
			if (uiTable != null)
			{
				uiTable.Reposition();
			}
		}
		mLanguage = loc.currentLanguage;
	}

	private void OnEnable()
	{
		if (mStarted && Localization.instance != null)
		{
			OnLocalize(Localization.instance);
		}
	}

	private void Start()
	{
		mStarted = true;
		uiTable = NGUITools.FindInParents<UITable>(base.gameObject);
		if (Localization.instance != null)
		{
			OnLocalize(Localization.instance);
		}
	}
}
