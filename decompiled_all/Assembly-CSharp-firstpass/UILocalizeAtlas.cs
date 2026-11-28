using UnityEngine;

[AddComponentMenu("NGUI/UI/Localize Atlas")]
public class UILocalizeAtlas : MonoBehaviourExt
{
	public string prefix;

	public string[] references;

	private string mLanguage = string.Empty;

	private UIAtlas w;

	private bool inited;

	public void Init()
	{
		if (!inited)
		{
			mLanguage = string.Empty;
			w = GetComponent<UIAtlas>();
			inited = true;
		}
	}

	public void Update()
	{
		Init();
		if (Localization.instance != null)
		{
			OnLocalize(Localization.instance);
		}
	}

	public void OnLocalize(Localization loc)
	{
		Init();
		if (mLanguage != loc.currentLanguage && w != null)
		{
			GameObject gameObject = Resources.Load(prefix + references[loc.currentIndex]) as GameObject;
			w.replacement = gameObject.GetComponent<UIAtlas>();
			mLanguage = loc.currentLanguage;
		}
	}
}
