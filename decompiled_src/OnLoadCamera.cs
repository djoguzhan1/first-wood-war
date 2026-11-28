using System;

[Serializable]
public class OnLoadCamera : MonoBehaviourExt
{
	public virtual void OnEnable()
	{
		GlobalEventsExt.OnLoad += OnLoad;
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnLoad -= OnLoad;
	}

	public virtual void OnLoad()
	{
		camera.enabled = true;
	}
}
