using System;

[Serializable]
public class ButtonLevelWindow : MonoBehaviourExt
{
	public int levelId;

	public MenuPoints menuPoints;

	public virtual void showWindow()
	{
		PlayerPrefsExt.SetInt("LevelMulti", 0);
		PlayerPrefsExt.SetInt("Level", levelId);
		menuPoints.showWindow(levelId);
	}

	public virtual void showMultiplayerWindow()
	{
		PlayerPrefsExt.SetInt("Level", levelId);
		PlayerPrefsExt.SetInt("LevelMulti", 1);
		menuPoints.showMultiplayerWindow(levelId);
	}
}
