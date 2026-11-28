using System;
using MEService;
using UnityEngine;

[Serializable]
public class Shop : MonoBehaviourExt
{
	public ShopWindow shopWindow;

	private Window fastBox;

	private StorageBullet tempBullet;

	public bool initOnAwake;

	public virtual void Awake()
	{
		if (initOnAwake)
		{
			OnShow();
		}
	}

	public virtual void OnShow()
	{
		fastBox = Windows.createWindow(Windows.Type.MessageBoxTimed, new object[0]);
	}

	public virtual void OnHide()
	{
		if (fastBox != null)
		{
			fastBox.destroy();
		}
		ShopMain.OnHide();
	}

	public virtual void OnEvent(Window window, string buttonName)
	{
		if (buttonName == "close" && window != null)
		{
			window.hide();
		}
		if (buttonName == "buy")
		{
			if (window != null)
			{
				window.hide();
			}
			if (PlayerPrefsExt.GetInt("Temp.shop.type", 0) == 0)
			{
				ShopMain.BuyItem(PlayerPrefsExt.GetInt("Temp.shop.value", 0));
			}
			if (PlayerPrefsExt.GetInt("Temp.shop.type", 0) == 1)
			{
				ShopMain.BuyBullet(tempBullet);
			}
		}
	}

	public virtual void buyBullet(GameObject obj)
	{
		tempBullet = ((StorageBullet)obj.GetComponent(typeof(StorageBullet))) as StorageBullet;
		if (tempBullet != null && tempBullet.index > 1)
		{
			PlayerPrefsExt.SetInt("Temp.shop.type", 1);
			OnEvent(null, "buy");
		}
	}

	public virtual void freeNuts(GameObject obj)
	{
		if (Service.instance.internetState == InternetState.Disconnected)
		{
			ShopMain.NeedInternet();
		}
		else
		{
			Application.OpenURL(Keys.tapJoyURL);
		}
	}

	public virtual void buyItem(GameObject obj)
	{
		StorageInt storageInt = ((StorageInt)obj.GetComponent(typeof(StorageInt))) as StorageInt;
		StorageString storageString = ((StorageString)obj.GetComponent(typeof(StorageString))) as StorageString;
		if (storageInt == null)
		{
			return;
		}
		int value = storageInt.value;
		if (value > 0 && !string.IsNullOrEmpty(storageString.value))
		{
			if (PlayerPrefsExt.GetString("Temp.shop.name", string.Empty) == string.Empty)
			{
				PlayerPrefsExt.SetString("Temp.shop.name", gameObject.name);
			}
			PlayerPrefsExt.SetInt("Temp.shop.value", value);
			PlayerPrefsExt.SetString("Temp.shop.buyType", storageString.value);
			PlayerPrefsExt.SetInt("Temp.shop.type", 0);
			OnEvent(null, "buy");
		}
	}
}
