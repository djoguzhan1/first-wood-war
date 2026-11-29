using System;

[Serializable]
public class InGameState : MonoBehaviourExt
{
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

	private void OnLoadLevel()
	{
		ObjectCache.Reset();
		App.inGame = true;
	}

	private void OnLoadMenu()
	{
		ObjectCache.Reset();
		App.inGame = false;
	}
}
