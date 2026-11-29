using System.Collections.Generic;
using UnityEngine;

[AddComponentMenu("NGUI/Internal/Localization")]
public class Localization : MonoBehaviour
{
	private static Localization mInst;

	public Texture[] langAtlases;

	public int currentIndex;

	public string startingLanguage;

	public UILocalizeAtlas langAtlas;

	public UILocalizeFont[] langFonts;

	public TextAsset[] languages;

	private Dictionary<string, string> mDictionary = new Dictionary<string, string>();

	private string mLanguage;

	private string mLanguagePostfix;

	public static Localization instance
	{
		get
		{
			if (mInst == null)
			{
				mInst = Object.FindObjectOfType(typeof(Localization)) as Localization;
				if (mInst == null)
				{
					GameObject gameObject = new GameObject("_Localization");
					Object.DontDestroyOnLoad(gameObject);
					mInst = gameObject.AddComponent<Localization>();
				}
			}
			return mInst;
		}
	}

	public string currentLanguagePostfix
	{
		get
		{
			return mLanguagePostfix;
		}
		set
		{
			if (mLanguagePostfix != value)
			{
				PlayerPrefs.SetString("LanguagePostfix", value);
				mLanguagePostfix = value;
			}
		}
	}

	public string currentLanguage
	{
		get
		{
			if (string.IsNullOrEmpty(mLanguage))
			{
				currentLanguage = PlayerPrefs.GetString("Language");
				if (string.IsNullOrEmpty(mLanguage))
				{
					currentLanguage = startingLanguage;
					if (string.IsNullOrEmpty(mLanguage) && languages != null && languages.Length > 0)
					{
						currentLanguage = languages[0].name;
					}
				}
			}
			return mLanguage;
		}
		set
		{
			if (!(mLanguage != value))
			{
				return;
			}
			startingLanguage = value;
			if (!string.IsNullOrEmpty(value))
			{
				if (languages != null)
				{
					int i = 0;
					for (int num = languages.Length; i < num; i++)
					{
						TextAsset textAsset = languages[i];
						if (textAsset != null && textAsset.name == value)
						{
							Load(textAsset);
							return;
						}
					}
				}
				TextAsset textAsset2 = Resources.Load(value, typeof(TextAsset)) as TextAsset;
				if (textAsset2 != null)
				{
					Load(textAsset2);
					return;
				}
			}
			mDictionary.Clear();
			PlayerPrefs.DeleteKey("Language");
		}
	}

	public static string getPostfix()
	{
		return string.Empty;
	}

	public static int getIndex(string lang)
	{
		if (instance.languages != null)
		{
			int i = 0;
			for (int num = instance.languages.Length; i < num; i++)
			{
				TextAsset textAsset = instance.languages[i];
				if (textAsset != null && textAsset.name == lang)
				{
					instance.currentIndex = i;
					break;
				}
			}
		}
		return instance.currentIndex;
	}

	public void ReInit()
	{
		mDictionary.Clear();
		PlayerPrefs.DeleteKey("Language");
		mInst = null;
	}

	private void Awake()
	{
		if (mInst == null)
		{
			mInst = this;
			Object.DontDestroyOnLoad(base.gameObject);
		}
		else
		{
			Object.Destroy(base.gameObject);
		}
	}

	private void OnEnable()
	{
		if (mInst == null)
		{
			mInst = this;
		}
	}

	private void OnDestroy()
	{
		if (mInst == this)
		{
			mInst = null;
		}
	}

	private void Load(TextAsset asset)
	{
		mLanguage = asset.name;
		PlayerPrefs.SetString("Language", mLanguage);
		getIndex(mLanguage);
		if (langFonts != null)
		{
			for (int i = 0; i < langFonts.Length; i++)
			{
				langFonts[i].Update();
			}
		}
		if (langAtlas != null)
		{
			langAtlas.Update();
		}
		if (langAtlases != null)
		{
			int num = 0;
			Texture[] array = langAtlases;
			foreach (Texture assetToUnload in array)
			{
				if (num != instance.currentIndex)
				{
					Resources.UnloadAsset(assetToUnload);
				}
				num++;
			}
		}
		ByteReader byteReader = new ByteReader(asset);
		mDictionary = byteReader.ReadDictionary();
		UIRoot.Broadcast("OnLocalize", this);
	}

	public string Get(string key)
	{
		string value;
		return (!mDictionary.TryGetValue(key, out value)) ? key : value;
	}
}
