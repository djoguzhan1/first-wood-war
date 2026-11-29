using System;
using UnityEngine;

[Serializable]
public class OpenSourceExt : MonoBehaviourExt
{
	[NonSerialized]
	public static int currentLevel;

	public int level;

	private void askedForReview(int type)
	{
		if (currentLevel == level)
		{
			switch (type)
			{
			case 1:
				PlayerPrefsExt.SetInt("askForReview.value", 1);
				Application.OpenURL(App.getAppStoreLink());
				return;
			case 2:
				PlayerPrefsExt.SetInt("askForReview.value", 2);
				break;
			}
			if (type == 3)
			{
				PlayerPrefsExt.SetInt("askForReview.value", 3);
			}
			if (type == 2 || type == 3)
			{
				PlayerPrefsExt.SetInt("askForReview.asked" + level, 1);
			}
		}
	}

	public virtual void AskForReview(GameObject castObject)
	{
		currentLevel = level;
		switch (PlayerPrefsExt.GetInt("askForReview.value", 0))
		{
		case 1:
		case 3:
			return;
		case 2:
		{
			int num = PlayerPrefsExt.GetInt("askForReview.asked" + level, 0);
			if (num == 1)
			{
				return;
			}
			break;
		}
		}
		EtceteraExt.askForReview(askedForReview);
	}
}
