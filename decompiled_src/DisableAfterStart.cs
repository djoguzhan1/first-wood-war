using System;
using UnityEngine;

[Serializable]
public class DisableAfterStart : MonoBehaviour
{
	public virtual void Start()
	{
		gameObject.SetActive(value: false);
	}

	public virtual void Main()
	{
	}
}
