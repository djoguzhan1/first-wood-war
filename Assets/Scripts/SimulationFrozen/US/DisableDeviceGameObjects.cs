using System;
using UnityEngine;

[Serializable]
public class DisableDeviceGameObjects : MonoBehaviourExt
{
	public GameObject[] gameobjects;

	public bool updateTable;

	private UITable uiTable;

	public bool onIphoneHide;

	public bool onAndroidShow;

	public virtual void Start()
	{
		uiTable = ((UITable)transform.parent.GetComponent(typeof(UITable))) as UITable;
		if (onAndroidShow)
		{
			show();
		}
		else
		{
			hide();
		}
		if (uiTable != null)
		{
			uiTable.Reposition();
		}
	}

	private void show()
	{
		int i = 0;
		GameObject[] array = gameobjects;
		for (int length = array.Length; i < length; i++)
		{
			array[i].SetActive(value: true);
		}
	}

	private void hide()
	{
		int i = 0;
		GameObject[] array = gameobjects;
		for (int length = array.Length; i < length; i++)
		{
			array[i].SetActive(value: false);
		}
	}
}
