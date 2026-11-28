using System;
using System.Collections;
using UnityEngine;

public class NGUIfixer : MonoBehaviour
{
	public static Action callback;

	public static NGUIfixer instance;

	public GameObject go;

	private void Awake()
	{
		if (!(instance != null))
		{
			instance = this;
		}
	}

	private IEnumerator Start()
	{
		yield return new WaitForSeconds(0.5f);
		if (go != null)
		{
			go.SetActive(value: true);
			if (callback != null)
			{
				callback();
			}
			UnityEngine.Object.Destroy(base.gameObject);
		}
	}
}
