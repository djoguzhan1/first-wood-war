using System;
using UnityEngine;

[Serializable]
public class activateWithDelay : MonoBehaviour
{
	public GameObject activateThis;

	public float delay;

	private float delayTime;

	public activateWithDelay()
	{
		delay = 2f;
	}

	public virtual void Update()
	{
		delayTime += Time.deltaTime;
		if (!(delayTime <= delay))
		{
			activateThis.SetActive(value: true);
		}
	}

	public virtual void Main()
	{
	}
}
