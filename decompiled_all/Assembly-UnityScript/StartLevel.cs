using System;

[Serializable]
public class StartLevel : MonoBehaviourExt
{
	public virtual void OnEnable()
	{
		GlobalEventsExt.OnFirstLoad += OnFirstLoad;
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnFirstLoad -= OnFirstLoad;
	}

	public virtual void OnFirstLoad()
	{
		App.playGame();
	}
}
