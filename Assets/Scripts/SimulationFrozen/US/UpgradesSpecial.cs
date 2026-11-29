using System;
using System.Collections.Generic;
using CompilerGenerated;
using MEService;
using UnityEngine;

[Serializable]
public class UpgradesSpecial : MonoBehaviourExt
{
	public UITable uiTable;

	public UITable uiTableUnit;

	public UpgradesMain main;

	public GameObject unlockButton;

	public GameObject lockBack;

	public BoxCollider back;

	private Window window;

	private Window windowShop;

	[NonSerialized]
	public static UpgradesSpecialItem currentShopItemSpecial;

	[NonSerialized]
	public static SpecialItemConfig currentShopItem;

	[NonSerialized]
	public static int currentShopItemNumber;

	[NonSerialized]
	public static UnitDataBranchItem currentUnit;

	[NonSerialized]
	public static List<SpecialItemConfig> currentUnitSpecial;

	[NonSerialized]
	private static UpgradesSpecial instance;

	public virtual void HideAll(GameObject castObject)
	{
		main.ShowCurrentBranch();
	}

	public virtual void OnHide()
	{
		if (window != null)
		{
			window.destroy();
		}
	}

	public static void UpdateUnit(BuildingUnit unit)
	{
		for (int i = 0; i < 6; i++)
		{
			setSpecial(i, unit);
		}
	}

	private static void setSpecial(int i, BuildingUnit unit)
	{
		int num = PlayerPrefsExt.GetInt("Unit" + unit.getUniqueId() + ".special.item" + i, 0);
		if (num > 0)
		{
			SpecialItemConfig item = SpecialConfig.getItem(num);
			if (item != null)
			{
				unit.addSpecial(item);
			}
		}
	}

	private void init()
	{
		Component[] componentsInChildren = uiTable.GetComponentsInChildren(typeof(Transform), includeInactive: true);
		int i = 0;
		Component[] array = componentsInChildren;
		for (int length = array.Length; i < length; i++)
		{
			if ((Transform)array[i] != null && ((Transform)array[i]).parent == uiTable.transform)
			{
				UnityEngine.Object.DestroyImmediate(((Transform)array[i]).gameObject);
			}
		}
		if (currentUnit.type != UnitDataBranchType.Unit)
		{
			return;
		}
		currentUnitSpecial = new List<SpecialItemConfig>();
		BuildingUnit unitData = currentUnit.getUnitData();
		int num = 0;
		int length2 = unitData.special.list.Length;
		for (int j = 0; j < length2; j++)
		{
			num = createSpecial(num, unitData.special.list[j]);
		}
		if (num < 6)
		{
			for (int k = 0; k < 6 - num; k++)
			{
				createEmptySpecial(num + k + 1);
			}
		}
	}

	public virtual void onWindowShow()
	{
		uiTable.Start();
		uiTableUnit.Start();
	}

	public virtual void setUnit(UnitDataBranchItem item)
	{
		currentUnit = item;
		if (currentUnit.isBought(currentUnit.type))
		{
			unlockButton.SetActive(value: false);
		}
		else
		{
			unlockButton.SetActive(value: true);
		}
		init();
	}

	public virtual void ShowSpecialShop(UpgradesSpecialItem item)
	{
		if (windowShop == null)
		{
			windowShop = Windows.createWindow(Windows.Type.UpgradesSpecialItems, new object[0]);
		}
		currentShopItemSpecial = item;
		currentShopItem = item.item;
		currentShopItemNumber = item.itemNumber;
		windowShop.lockBackground();
		windowShop.setBackgroundInactive();
		windowShop.OnEvent = new FwwBooCallable(new __UpgradesSpecial_ShowSpecialShop_0024callable36_0024151_48__(buySpecialItem));
		windowShop.show();
	}

	public static void onRegisterUser(MEService.WWW.ResponseState state, User user)
	{
		if (state == MEService.WWW.ResponseState.Success)
		{
			PlayerInfo.resources.gold = (int)Service.user.properties.getValue("ResourcesGold");
			PlayerInfo.resources.gems = (int)Service.user.properties.getValue("ResourcesGems");
			PlayerInfo.resources.update();
			PlayerInfo.checkLevel();
			string key = "Unit" + currentUnit.getUniqueId() + ".special.item" + currentShopItemNumber;
			PlayerPrefsExt.SetInt(key, (int)Service.user.properties.getValue(key));
		}
		if (state == MEService.WWW.ResponseState.Success || state == MEService.WWW.ResponseState.OfflineMode)
		{
			instance.buySpecialVisual();
		}
	}

	private void buySpecialItem(UpgradesSpecialItem item)
	{
		if (ShopMain.BuySpecialItem(item.item))
		{
			currentUnitSpecial.Add(item.item);
			instance = this;
		}
	}

	private void buySpecialVisual()
	{
		string key = "Unit" + currentUnit.getUniqueId() + ".special.item" + currentShopItemNumber;
		PlayerPrefsExt.SetInt(key, (int)Service.user.properties.getValue(key));
		currentShopItemSpecial.update();
		if (windowShop != null)
		{
			windowShop.hide();
		}
	}

	public virtual void ShowSpecialItem(SpecialItemConfig item)
	{
		if (window == null)
		{
			window = Windows.createWindow(Windows.Type.UpgradesSpecialItem, new object[0]);
		}
		window.setHeader(item.title);
		window.setText(item.text);
		window.setIcon(item.icon);
		window.lockBackground();
		window.setBackgroundActive();
		window.show();
	}

	private void createEmptySpecial(int count)
	{
		GameObject gameObject = ((GameObject)UnityEngine.Object.Instantiate(Resources.Load("Prefabs/UI/Upgrades/SpecialItem") as GameObject)) as GameObject;
		gameObject.name = "SpecialItem" + count.ToString("00");
		gameObject.transform.parent = uiTable.transform;
		gameObject.transform.localScale = Vector3.one;
		gameObject.transform.localPosition = Vector3.zero;
		UpgradesSpecialItem upgradesSpecialItem = ((UpgradesSpecialItem)gameObject.GetComponent(typeof(UpgradesSpecialItem))) as UpgradesSpecialItem;
		upgradesSpecialItem.setEmpty(count - 1, currentUnit.isBought(currentUnit.type));
		upgradesSpecialItem.main = this;
		if (upgradesSpecialItem.item != null)
		{
			currentUnitSpecial.Add(upgradesSpecialItem.item);
		}
		upgradesSpecialItem = null;
		gameObject = null;
	}

	private int createSpecial(int count, SpecialItemConfig spec)
	{
		int result;
		if (spec == null)
		{
			result = count;
		}
		else
		{
			GameObject gameObject = ((GameObject)UnityEngine.Object.Instantiate(Resources.Load("Prefabs/UI/Upgrades/SpecialItem") as GameObject)) as GameObject;
			gameObject.name = "SpecialItem" + count.ToString("00");
			gameObject.transform.parent = uiTable.transform;
			gameObject.transform.localScale = Vector3.one;
			gameObject.transform.localPosition = Vector3.zero;
			UpgradesSpecialItem upgradesSpecialItem = ((UpgradesSpecialItem)gameObject.GetComponent(typeof(UpgradesSpecialItem))) as UpgradesSpecialItem;
			upgradesSpecialItem.setIcon(spec.icon);
			upgradesSpecialItem.item = spec;
			upgradesSpecialItem.main = this;
			currentUnitSpecial.Add(spec);
			upgradesSpecialItem = null;
			gameObject = null;
			count++;
			result = count;
		}
		return result;
	}
}
