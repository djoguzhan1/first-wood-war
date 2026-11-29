using System;

[Serializable]
public class UICheckboxValueFromPrefs : MonoBehaviourExt
{
	public string key;

	private UICheckbox checkbox;

	public virtual void Start()
	{
		checkbox = ((UICheckbox)GetComponent(typeof(UICheckbox))) as UICheckbox;
		load();
	}

	public virtual void OnActivate()
	{
		if ((bool)checkbox)
		{
			PlayerPrefsExt.SetInt(key, checkbox.isChecked ? 1 : 0);
		}
	}

	public virtual void load()
	{
		if ((bool)checkbox)
		{
			checkbox.isChecked = PlayerPrefsExt.GetInt(key, 0) == 1;
		}
	}
}
