using System;

[Serializable]
public class MenuTutorialTrigger : MenuTutorial
{
	public string[] keys;

	public int[] values;

	public string setTag;

	public MenuTutorialTrigger()
	{
		setTag = string.Empty;
	}

	public virtual void OnEnable()
	{
		if (!string.IsNullOrEmpty(setTag))
		{
			gameObject.tag = setTag;
		}
	}

	public virtual void OnAction()
	{
		int num = 0;
		int i = 0;
		string[] array = keys;
		for (int length = array.Length; i < length; i++)
		{
			if (!string.IsNullOrEmpty(array[i]))
			{
				if (PlayerPrefsExt.GetInt(array[i], 0) == 0 && num == 0)
				{
					break;
				}
				PlayerPrefsExt.SetInt(array[i], values[num]);
			}
			num++;
		}
	}
}
