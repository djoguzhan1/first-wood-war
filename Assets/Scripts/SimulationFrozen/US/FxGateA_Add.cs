using System;
using UnityEngine;

[Serializable]
public class FxGateA_Add : MonoBehaviour
{
	public virtual void LateUpdate()
	{
		Particle[] particles = particleEmitter.particles;
		for (int i = 0; i < particles.Length; i++)
		{
			float num = Mathf.Sin(Time.time * 1.5f) * Time.deltaTime;
			float num2 = Mathf.Sin(Time.time * 2f) * Time.deltaTime;
			float num3 = Mathf.Sin(Time.time * 2.5f) * Time.deltaTime;
			particles[i].position = particles[i].position + new Vector3(num + Mathf.Cos(particles[i].position.x * 5f) / 150f, num2 + Mathf.Cos(particles[i].position.z * 5f) / 100f, num3 + Mathf.Cos(particles[i].position.y * 5f) / 100f);
			particles[i].color = Color.red;
		}
		particleEmitter.particles = particles;
	}

	public virtual void Main()
	{
	}
}
