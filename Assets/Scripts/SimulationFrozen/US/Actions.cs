using System;
using UnityEngine;

[Serializable]
public class Actions : MonoBehaviourExt
{
	public GameObject targetAll;

	public GameObject targetMainWindow;

	public virtual void show()
	{
		targetMainWindow.SetActive(value: true);
		targetAll.SetActive(value: true);
	}

	public virtual void hide()
	{
		targetAll.SetActive(value: false);
		targetAll.SetActive(value: true);
	}

	public virtual void LoadMapMulti()
	{
		PlayerPrefsExt.SetInt("LevelMulti", 1);
		Application.LoadLevel("loader");
	}

	public virtual void LoadMap()
	{
		PlayerPrefsExt.SetInt("LevelMulti", 0);
		Application.LoadLevel("loader");
	}

	public virtual void setLevelId(GameObject obj)
	{
		StorageInt storageInt = ((StorageInt)obj.GetComponent(typeof(StorageInt))) as StorageInt;
		if ((bool)storageInt)
		{
			PlayerPrefsExt.SetInt("Level", storageInt.value);
		}
	}
}
