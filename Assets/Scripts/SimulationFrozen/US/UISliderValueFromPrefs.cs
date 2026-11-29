using System;
using UnityEngine;

[Serializable]
[ExecuteInEditMode]
public class UISliderValueFromPrefs : MonoBehaviourExt
{
	public string key;

	public UISlider slider;

	public virtual void OnEnable()
	{
		if (slider == null)
		{
			slider = ((UISlider)GetComponent(typeof(UISlider))) as UISlider;
		}
	}

	public virtual void Start()
	{
		if (Application.isPlaying)
		{
			load();
		}
	}

	public virtual void save()
	{
		if ((bool)slider)
		{
			PlayerPrefsExt.SetFloat(key, slider.sliderValue);
		}
	}

	public virtual void load()
	{
		if ((bool)slider)
		{
			slider.sliderValue = PlayerPrefsExt.GetFloat(key, 0f);
		}
	}

	public virtual void Main()
	{
	}
}
