using System;
using CompilerGenerated;

[Serializable]
public class HeroSalesWindow : MonoBehaviourExt
{
	public string containerTag;

	public HeroSalesWindow()
	{
		containerTag = string.Empty;
	}

	public virtual void OnHide(Window obj)
	{
		if (userWasToday())
		{
			return;
		}
		string text = PlayerPrefsExt.GetString("Sales.productIdentifierOld", string.Empty);
		string text2 = PlayerPrefsExt.GetString("Sales.productIdentifierNew", string.Empty);
		string text3 = PlayerPrefsExt.GetString("Sales.productIdentifierNewIcon", string.Empty);
		int num = PlayerPrefsExt.GetInt("Sales.productIdentifierNewValue", 0);
		if (!string.IsNullOrEmpty(text) && !string.IsNullOrEmpty(text2) && num > 0)
		{
			string value = PlayerPrefsExt.GetString("Shop.price." + text, string.Empty);
			string value2 = PlayerPrefsExt.GetString("Shop.price." + text2, string.Empty);
			if (!string.IsNullOrEmpty(value) && !string.IsNullOrEmpty(value2))
			{
				Window window = Windows.createWindow(Windows.Type.HeroSales, new object[0]);
				window.lockBackground();
				window.setBackgroundInactive();
				window.OnHide = new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(updateToday));
				window.show();
			}
		}
	}

	private bool userWasToday()
	{
		int result;
		if (PlayerPrefsExt.GetInt("LoadCounter", 0) <= 2)
		{
			result = 1;
		}
		else if (PlayerPrefsExt.GetInt("Level1Completed", 0) == 0)
		{
			result = 1;
		}
		else if (PlayerPrefsExt.GetInt("Level2Completed", 0) == 0)
		{
			result = 1;
		}
		else
		{
			string text = PlayerPrefsExt.GetString("System.date", string.Empty);
			result = ((text == string.Empty) ? 1 : ((PlayerPrefsExt.GetString("System.currentDate." + containerTag, string.Empty) == text) ? 1 : 0));
		}
		return (byte)result != 0;
	}

	private void updateToday()
	{
		string text = PlayerPrefsExt.GetString("System.date", string.Empty);
		if (!(text == string.Empty))
		{
			PlayerPrefsExt.SetString("System.currentDate." + containerTag, text);
		}
	}
}
