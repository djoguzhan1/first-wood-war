using System;
using UnityEngine;

[Serializable]
public class HeroSales : MonoBehaviourExt
{
	public Window window;

	public UISprite icon;

	public UILabel costOld;

	public UILabel costNew;

	public bool unit;

	private StorageUnit unitInfo;

	private UnitDataBranchItem unitItem;

	private string id;

	private int currentValue;

	public HeroSales()
	{
		id = string.Empty;
	}

	public virtual void OnEnable()
	{
		Show();
	}

	public virtual void OnDisable()
	{
		Hide();
	}

	public virtual void Hide()
	{
	}

	public virtual void ShowUnit(StorageUnit unitInfo)
	{
		this.unitInfo = unitInfo;
		bool flag = true;
		unitItem = GlobalUnitList.getItemData(this.unitInfo.branch, this.unitInfo.level, this.unitInfo.type);
		if (unitItem != null && !unitItem.isBought() && unitItem.isEnabledNode())
		{
			PlayerResources upgradeCost = unitItem.getUpgradeCost(unitItem.type, inGame: false);
			if (upgradeCost.level > 0 && upgradeCost.gold > 0 && upgradeCost.level <= PlayerInfo.getLevel())
			{
				flag = false;
				costOld.text = Localization.instance.Get("Menu65").Replace("##", upgradeCost.gold.ToString());
				PlayerPrefsExt.SetString("Sales.object.key", unitItem.getPath());
			}
		}
		if (window != null && flag)
		{
			window.destroy();
		}
	}

	public virtual void Show()
	{
		if (unit)
		{
			return;
		}
		currentValue = 0;
		string text = PlayerPrefsExt.GetString("Sales.productIdentifierOld", string.Empty);
		string text2 = PlayerPrefsExt.GetString("Sales.productIdentifierNew", string.Empty);
		string spriteName = PlayerPrefsExt.GetString("Sales.productIdentifierNewIcon", string.Empty);
		int num = PlayerPrefsExt.GetInt("Sales.productIdentifierNewValue", 0);
		if (!string.IsNullOrEmpty(text) && !string.IsNullOrEmpty(text2) && num > 0)
		{
			string text3 = PlayerPrefsExt.GetString("Shop.price." + Keys.getShopKey(text), string.Empty);
			string text4 = PlayerPrefsExt.GetString("Shop.price." + Keys.getShopKey(text2), string.Empty);
			if (!string.IsNullOrEmpty(text3) && !string.IsNullOrEmpty(text4) && num > 0)
			{
				costOld.text = text3;
				costNew.text = text4;
				icon.spriteName = spriteName;
				icon.transform.localScale = new Vector3(icon.size.x, icon.size.y, 1f);
				id = text2;
				currentValue = num;
			}
		}
	}

	public virtual void buyItem(GameObject obj)
	{
		if (unit)
		{
			if (unitItem == null)
			{
				if (window != null)
				{
					window.hide();
				}
				return;
			}
			PlayerResources upgradeCost = unitItem.getUpgradeCost(unitItem.type, inGame: false);
			if (UpgradesPlatformUnit.BuyUnitDo(unitItem, upgradeCost))
			{
				if (window != null)
				{
					window.hide();
				}
			}
			else
			{
				ShopMain.NoMoney();
			}
		}
		else
		{
			if (currentValue > 0 && !string.IsNullOrEmpty(id))
			{
				PlayerPrefsExt.SetString("Temp.shop.buyType", "nuts");
				PlayerPrefsExt.SetInt("Temp.shop.value", currentValue);
				PlayerPrefsExt.SetString("Temp.shop.name", "Hero sales");
				ShopMain.instance.buyItem(currentValue, id);
			}
			if (window != null)
			{
				window.hide();
			}
		}
	}
}
