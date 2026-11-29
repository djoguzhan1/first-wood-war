using UnityEngine;

[AddComponentMenu("NGUI/UI/Localize Font")]
public class UILocalizeFont : MonoBehaviourExt
{
	public string prefix;

	public string[] references;

	public int size;

	private string mLanguage = string.Empty;

	private UIFont w;

	private bool inited;

	public void Init()
	{
		if (!inited)
		{
			mLanguage = string.Empty;
			w = GetComponent<UIFont>();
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
			GameObject gameObject = Resources.Load(prefix + references[loc.currentIndex] + size) as GameObject;
			w.replacement = gameObject.GetComponent<UIFont>();
			mLanguage = loc.currentLanguage;
		}
	}
}
