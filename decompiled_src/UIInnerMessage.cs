using System;

[Serializable]
public class UIInnerMessage : MonoBehaviourExt
{
	public UIInner[] sliders;

	public virtual void OnShow()
	{
		int playTime = Skills.getPlayTime(PlayerPrefsExt.GetInt("SelectedLevel", 0), 0);
		int playTime2 = Skills.getPlayTime(PlayerPrefsExt.GetInt("SelectedLevel", 0), 1);
		int playTime3 = Skills.getPlayTime(PlayerPrefsExt.GetInt("SelectedLevel", 0), 2);
		int defaultStep = 1;
		if (playTime3 == 0)
		{
			defaultStep = 3;
		}
		if (playTime2 == 0)
		{
			defaultStep = 2;
		}
		if (playTime == 0)
		{
			defaultStep = 1;
		}
		int i = 0;
		UIInner[] array = sliders;
		for (int length = array.Length; i < length; i++)
		{
			if (array[i] != null)
			{
				array[i].defaultStep = defaultStep;
				array[i].OnShow();
			}
		}
	}

	public virtual void nextStep()
	{
		int i = 0;
		UIInner[] array = sliders;
		for (int length = array.Length; i < length; i++)
		{
			if (array[i] != null)
			{
				array[i].nextStepManual();
			}
		}
	}

	public virtual void prevStep()
	{
		int i = 0;
		UIInner[] array = sliders;
		for (int length = array.Length; i < length; i++)
		{
			if (array[i] != null)
			{
				array[i].prevStepManual();
			}
		}
	}
}
