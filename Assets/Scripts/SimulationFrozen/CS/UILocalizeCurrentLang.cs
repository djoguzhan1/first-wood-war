using UnityEngine;

public class UILocalizeCurrentLang : MonoBehaviour
{
	private string mLanguage;

	private bool mStarted;

	private void OnLocalize(Localization loc)
	{
		if (mLanguage != loc.currentLanguage)
		{
			UIWidget component = GetComponent<UIWidget>();
			UILabel uILabel = component as UILabel;
			if (uILabel != null)
			{
				uILabel.text = loc.currentLanguage;
			}
			mLanguage = loc.currentLanguage;
		}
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
		if (Localization.instance != null)
		{
			OnLocalize(Localization.instance);
		}
	}
}
