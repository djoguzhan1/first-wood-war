using System;
using UnityEngine;

[Serializable]
public class SetQuality : MonoBehaviourExt
{
	public ResolutionExt bestQuality;

	[NonSerialized]
	public static SetQuality instance;

	private ResolutionExt[] resolutions;

	private bool gotBest;

	public SetQuality()
	{
		resolutions = new ResolutionExt[0];
	}

	public virtual void Awake()
	{
		ResolutionsExt.minWidth = 500;
		instance = this;
		bestQuality = new ResolutionExt();
	}

	private void getBestResolution()
	{
		if (!gotBest)
		{
			gotBest = true;
			bestQuality.width = Screen.currentResolution.width;
			bestQuality.height = Screen.currentResolution.height;
		}
	}

	public virtual void OnEnable()
	{
		GlobalEventsExt.OnLoad += OnLoadLevel;
		GlobalEventsExt.OnLoadMenu += OnLoadMenu;
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnLoad -= OnLoadLevel;
		GlobalEventsExt.OnLoadMenu -= OnLoadMenu;
	}

	public virtual void OnLoadLevel()
	{
		if (PlayerPrefsExt.GetInt("Application.prefs.resolution", 0) == 0)
		{
			PlayerPrefsExt.SetInt("Application.prefs.resolution", 1);
		}
		float t = PlayerPrefsExt.GetFloat("Application.prefs.quality", 1f);
		int num = 0;
		int num2 = 0;
		num = Mathf.RoundToInt(Mathf.Lerp(ResolutionsExt.minWidth, instance.bestQuality.width, t));
		num2 = ResolutionsExt.GetHeight(num, instance.bestQuality.width, instance.bestQuality.height);
		if (num != Screen.currentResolution.width)
		{
			Screen.SetResolution(num, num2, fullscreen: true);
		}
	}

	public virtual void OnLoadMenu()
	{
		getBestResolution();
		float num = ((float)(Screen.currentResolution.width - ResolutionsExt.minWidth) + 0f) / ((float)(instance.bestQuality.width - ResolutionsExt.minWidth) + 0f);
		if (num != 1f)
		{
			PlayerPrefsExt.SetFloat("Application.prefs.quality", num);
			SetBestQualityEver();
		}
	}

	public static void SetAutoQuality()
	{
		SetAutoQuality(fromSettings: false);
	}

	public static void SetAutoQuality(bool fromSettings)
	{
		if (PlayerPrefsExt.GetInt("Application.prefs.resolution", 0) == 1)
		{
			SetBestQuality();
		}
	}

	public static void SetBestQuality()
	{
		QualitySettings.SetQualityLevel(5);
		Screen.SetResolution(instance.bestQuality.width, instance.bestQuality.height, fullscreen: true);
	}

	public static void SetBestQualityEver()
	{
		QualitySettings.SetQualityLevel(5);
		Screen.SetResolution(instance.bestQuality.width, instance.bestQuality.height, fullscreen: true);
	}
}
