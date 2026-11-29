using System;
using UnityEngine;

[Serializable]
public class BuildingEffect : MonoBehaviourExt
{
	public ParticleSystem buildAnimation;

	public ParticleSystem destroyAnimation;

	private float waitTime;

	private bool started;

	public virtual void start(float time, bool destroy)
	{
		if (destroy)
		{
			destroyAnimation.startLifetime = time + 2f;
			destroyAnimation.Play();
		}
		else
		{
			buildAnimation.startLifetime = time + 2f;
			buildAnimation.Play();
		}
		waitTime = Time.time + time + 3f;
		started = true;
	}

	public virtual void Update()
	{
		if (started && !(Time.time <= waitTime))
		{
			started = false;
			UnityEngine.Object.Destroy(gameObject);
		}
	}
}
