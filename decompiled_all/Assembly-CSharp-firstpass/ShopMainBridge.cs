using UnityEngine;

public abstract class ShopMainBridge : MonoBehaviourExt
{
	public static ShopMainBridge instanceBridge;

	public void Awake()
	{
		instanceBridge = this;
	}

	public static void ShowNoMoney()
	{
		if (instanceBridge != null)
		{
			instanceBridge.showNoMoney();
		}
	}

	public static void HideNeedInternet()
	{
		if (instanceBridge != null)
		{
			instanceBridge.hideNeedInternetWindow();
		}
	}

	public static void ShowNeedInternet()
	{
		if (instanceBridge != null)
		{
			instanceBridge.showNeedInternetWindow();
		}
	}

	public static void ShowNeedEmail()
	{
		if (instanceBridge != null)
		{
			instanceBridge.showNeedEmail();
		}
	}

	public static void ShowNeedGameCenter()
	{
		if (instanceBridge != null)
		{
			instanceBridge.showNeedGameCenter();
		}
	}

	public static void ShowNameIncorrect()
	{
		if (instanceBridge != null)
		{
			instanceBridge.showNameIncorrect();
		}
	}

	public static void ShowNameSaved()
	{
		if (instanceBridge != null)
		{
			instanceBridge.showNameSaved();
		}
	}

	public static void ShowLoader()
	{
		Debug.Log("SHOW LOADER");
		if (instanceBridge != null)
		{
			instanceBridge.showWaiting();
		}
	}

	public static void HideLoader()
	{
		if (instanceBridge != null)
		{
			instanceBridge.hideWaiting();
		}
	}

	public void showNoMoney()
	{
		showNoMoneyWindow();
	}

	public void showNeedInternet()
	{
		showNeedInternetWindow();
	}

	public void showNeedEmail()
	{
		showNeedEmailWindow();
	}

	public void showNeedGameCenter()
	{
		showNeedGameCenterWindow();
	}

	public void showNameSaved()
	{
		showNameSavedWindow();
	}

	public void showNameIncorrect()
	{
		showNameIncorrectWindow();
	}

	public void showWaiting()
	{
		showWaitingWindow();
	}

	public void hideWaiting()
	{
		hideWaitingWindow();
	}

	protected abstract void showNoMoneyWindow();

	protected abstract void showNeedInternetWindow();

	protected abstract void hideNeedInternetWindow();

	protected abstract void showNeedEmailWindow();

	protected abstract void showNeedGameCenterWindow();

	protected abstract void showNameSavedWindow();

	protected abstract void showNameIncorrectWindow();

	protected abstract void showWaitingWindow();

	protected abstract void hideWaitingWindow();
}
