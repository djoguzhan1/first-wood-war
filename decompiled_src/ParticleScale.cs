using System;
using UnityEngine;

[Serializable]
public class ParticleScale : MonoBehaviour
{
	public float particleScale;

	public ParticleScale()
	{
		particleScale = 1f;
	}

	public virtual void Start()
	{
		particleEmitter.minSize *= particleScale;
		particleEmitter.maxSize *= particleScale;
		particleEmitter.worldVelocity *= particleScale;
		particleEmitter.localVelocity *= particleScale;
		particleEmitter.rndVelocity *= particleScale;
		particleEmitter.angularVelocity *= particleScale;
		particleEmitter.rndAngularVelocity *= particleScale;
	}

	public virtual void Update()
	{
	}

	public virtual void Main()
	{
	}
}
