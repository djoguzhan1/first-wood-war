using System;
using Boo.Lang;
using UnityEngine;

[Serializable]
[AddComponentMenu("Storage/Button")]
public class StorageButton : MonoBehaviour
{
	public string buttonName;

	public ICallable @event;

	public virtual void Main()
	{
	}
}
