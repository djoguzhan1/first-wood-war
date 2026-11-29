using System;
using System.Collections.Generic;
using Boo.Lang;
using CompilerGenerated;
using MEService;
using UnityEngine;

[Serializable]
public class ShopMain : ShopMainBridge
{
	private Window waitingWin;

	private Window fastBox;

	private bool canRequest;

	private bool billingSupported;

	[NonSerialized]
	public static ShopMain instance;

	public Window shopWin;

	private string lastPid;

	[NonSerialized]
	private static Window needInternetWindow;

	public ShopMain()
	{
		lastPid = string.Empty;
	}

	public virtual void Start()
	{
		instance = this;
		fastBox = Windows.createWindow(Windows.Type.MessageBoxTimed, new object[0]);
		waitingWin = Windows.createWindow(Windows.Type.WaitingCancel, new object[0]);
		fastBox.transform.parent = transform;
		waitingWin.transform.parent = transform;
		waitingWin.lockBackground();
		waitingWin.setBackgroundInactive();
	}

	public virtual void Update()
	{
		if (canRequest && billingSupported && Service.instance.internetState == InternetState.Connected)
		{
			queryProducts();
			canRequest = false;
		}
	}

	public virtual void Reset()
	{
		billingSupported = false;
		OnDisabled();
		OnEnabled();
	}

	private void showJailMessage()
	{
		Window window = Windows.createWindow(Windows.Type.MessageBox, new object[0]);
		window.lockBackground();
		window.setBackgroundActive();
		window.setHeader(Localization.instance.Get("JailBrake.header"));
		window.setText(Localization.instance.Get("JailBrake.text"));
		window.OnHided = new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(window.destroy));
		window.show();
	}

	private void onInternetStateChange(bool state)
	{
		if (state)
		{
			Reset();
		}
	}

	public virtual void OnEnabled()
	{
		if (Service.instance.internetState == InternetState.Connected)
		{
			for (int i = 0; i < Keys.shopKeys.Length; i++)
			{
				PlayerPrefsExt.SetString("Shop.price." + Keys.getShopKey(Keys.shopKeys[i]), string.Empty);
				PlayerPrefsExt.SetString("Shop.price.title." + Keys.getShopKey(Keys.shopKeys[i]), string.Empty, PlayerPrefsExt.SetType.SaveGlobal);
			}
		}
		GlobalEvents.OnSetKey();
		GoogleIABManager.queryInventorySucceededEvent += productListReceived;
		GoogleIABManager.queryInventoryFailedEvent += productListFailed;
		GoogleIABManager.billingNotSupportedEvent += billingNotSupportedEvent;
		GoogleIABManager.billingSupportedEvent += billingSupportedEvent;
		GoogleIABManager.purchaseSucceededEvent += purchaseSucceededEvent;
		GoogleIABManager.purchaseFailedEvent += purchaseFailedEvent;
		canRequest = true;
		GoogleIAB.init(Keys.googlePlayKey);
		GlobalEventsExt.OnInternetStateChange += onInternetStateChange;
	}

	public virtual void OnDisabled()
	{
		GoogleIABManager.queryInventorySucceededEvent -= productListReceived;
		GoogleIABManager.queryInventoryFailedEvent -= productListFailed;
		GoogleIABManager.billingNotSupportedEvent -= billingNotSupportedEvent;
		GoogleIABManager.billingSupportedEvent -= billingSupportedEvent;
		GoogleIABManager.purchaseSucceededEvent -= purchaseSucceededEvent;
		GoogleIABManager.purchaseFailedEvent -= purchaseFailedEvent;
		canRequest = false;
		GlobalEventsExt.OnInternetStateChange -= onInternetStateChange;
	}

	private void purchaseOnSuccess()
	{
		waitingWin.hide();
		int num = PlayerPrefsExt.GetInt("Temp.shop.value", 0);
		string text = PlayerPrefsExt.GetString("Temp.shop.buyType", string.Empty);
		PlayerPrefsExt.SetInt("Temp.shop.value", 0);
		PlayerPrefsExt.SetString("Temp.shop.buyType", string.Empty);
		if (num != 0 && !string.IsNullOrEmpty(text))
		{
			purchaseOnSuccess(num, text);
		}
	}

	private void purchaseOnSuccess(int val, string type)
	{
		PlayerResources playerResources = new PlayerResources();
		if (type == "nuts")
		{
			playerResources.defaultGold = val;
			PlayerInfo.addResources(playerResources);
			Service.user.properties.addValue("ResourcesGold", val);
			Service.RegisterUser(_0024adaptor_0024__VillageMain_upgradeVillage_0024callable8_0024755_69___0024Action_00242.Adapt(MainLoader.updateUserResources));
			GlobalEvents.OnShopBuy(PlayerInfo.resources.gold, playerResources.defaultGold);
		}
		fastBox.setHeader(Localization.instance.Get("Shop.main.header.done"));
		fastBox.setText(Localization.instance.Get("Shop.main.text.done"));
		fastBox.show(3f);
		PlayerPrefsExt.SetString("Temp.shop.name", string.Empty);
		PlayerPrefs.Save();
	}

	private void billingSupportedEvent()
	{
		billingSupported = true;
	}

	private void queryProducts()
	{
		GoogleIAB.queryInventory(Keys.shopKeys);
	}

	private void billingNotSupportedEvent(string error)
	{
		billingSupported = false;
	}

	public virtual void productListFailed(string error)
	{
	}

	public virtual void productListReceived(System.Collections.Generic.List<GooglePurchase> purchases, System.Collections.Generic.List<GoogleSkuInfo> productIdentifiers)
	{
		for (int i = 0; i < purchases.Count; i++)
		{
			if (purchases[i].purchaseState != GooglePurchase.GooglePurchaseState.Purchased)
			{
				continue;
			}
			string developerPayload = purchases[i].developerPayload;
			if (!string.IsNullOrEmpty(developerPayload))
			{
				string[] array = developerPayload.Split(";"[0]);
				int result = 0;
				string type = array[1];
				string text = array[2];
				if (text == PlayerPrefsExt.Md5Sum(purchases[i].productId + "plhfcmnt"))
				{
					int.TryParse(array[0], out result);
					purchaseOnSuccess(result, type);
				}
			}
			GoogleIAB.consumeProduct(purchases[i].productId);
		}
		for (int j = 0; j < productIdentifiers.Count; j++)
		{
			PlayerPrefsExt.SetString("Shop.price." + Keys.getShopKey(productIdentifiers[j].productId), productIdentifiers[j].price, PlayerPrefsExt.SetType.SaveGlobal);
			PlayerPrefsExt.SetString("Shop.price.title." + Keys.getShopKey(productIdentifiers[j].productId), productIdentifiers[j].description, PlayerPrefsExt.SetType.SaveGlobal);
		}
		GlobalEvents.OnSetKey();
	}

	private void purchaseFailedEvent(string error)
	{
		if (waitingWin != null)
		{
			waitingWin.hide();
		}
	}

	private void purchaseSucceededEvent(GooglePurchase purchase)
	{
		lastPid = purchase.productId;
		Service.CheckStoreTransaction(purchase.orderId, purchase.productId, 1, purchase.originalJson, purchase.signature, onTransactionChecked);
	}

	private void onTransactionChecked(MEService.WWW.ResponseState state)
	{
		if (state == MEService.WWW.ResponseState.Success)
		{
			purchaseOnSuccess();
			GoogleIAB.consumeProduct(lastPid);
		}
		else
		{
			purchaseFailedEvent("Try to hack?");
		}
	}

	private void payAutoMethod(int value, string productId)
	{
		GoogleIAB.purchaseProduct(productId, value + ";" + PlayerPrefsExt.GetString("Temp.shop.buyType", string.Empty) + ";" + PlayerPrefsExt.Md5Sum(productId + "plhfcmnt"));
	}

	public virtual void buyItem(int value)
	{
		string shopItem = Keys.getShopItem(value, "bottle");
		if (PlayerPrefsExt.GetString("Temp.shop.buyType", string.Empty) == "nuts")
		{
			shopItem = Keys.getShopItem(value, "bottle");
		}
		if (PlayerPrefsExt.GetString("Temp.shop.buyType", string.Empty) == "exp")
		{
			shopItem = Keys.getShopItem(value, "exp");
		}
		buyItem(value, shopItem);
	}

	public virtual void buyItem(int value, string productId)
	{
		if (Service.instance.internetState != InternetState.Connected)
		{
			NeedInternet();
			return;
		}
		waitingWin.show();
		payAutoMethod(value, productId);
	}

	public static void OnHide()
	{
		if (instance.shopWin != null)
		{
			instance.shopWin.hide();
		}
	}

	public static void BuyItem(int value)
	{
		instance.buyItem(value);
	}

	public virtual void buyBullet(StorageBullet bullet)
	{
		if (PlayerInfo.resources.canSpent(bullet.cost))
		{
			Service.user.properties.subValue("ResourcesGold", bullet.cost.gold);
			PlayerInfo.spentResources(bullet.cost);
			Trebuchet.addBullets(bullet.index, bullet.count);
			Service.RegisterUser(Trebuchet.onRegisterUser);
			GlobalEvents.OnShopBuy(PlayerInfo.resources.gold, bullet.cost.gold);
			fastBox.setHeader(Localization.instance.Get("Shop.bullet.header.done"));
			fastBox.setText(Localization.instance.Get("Shop.bullet.text.done"));
			fastBox.show(2f);
			Statistic.addValue(-1, "nutsSpent", bullet.cost.gold);
			GlobalEvents.OnSetKey();
			Analytics.logEvent("On trebuchet buy", new Hash
			{
				{
					"Level",
					string.Empty + PlayerPrefsExt.GetInt("LastLevel", 0)
				},
				{
					"Difficulty",
					string.Empty + PlayerPrefsExt.GetInt("LevelDifficulty", 0)
				},
				{
					"Level and difficulty",
					"Level: " + PlayerPrefsExt.GetInt("LastLevel", 0) + "; Difficulty: " + PlayerPrefsExt.GetInt("LevelDifficulty", 0)
				},
				{
					"Slots",
					string.Empty + bullet.index
				}
			});
		}
		else
		{
			NoMoney();
		}
	}

	public static void BuyBullet(StorageBullet bullet)
	{
		instance.buyBullet(bullet);
	}

	public virtual bool buySpecialItem(SpecialItemConfig item)
	{
		int result;
		if (PlayerInfo.resources.canSpent(item.cost))
		{
			Service.user.properties.subValue("ResourcesGold", item.cost.gold);
			Service.user.properties.setValue("Unit" + UpgradesSpecial.currentUnit.getUniqueId() + ".special.item" + UpgradesSpecial.currentShopItemNumber, item.index);
			PlayerInfo.spentResources(item.cost);
			Service.RegisterUser(buySpecialItemAfter);
			GlobalEvents.OnShopBuy(PlayerInfo.resources.gold, item.cost.gold);
			waitingWin.show();
			Statistic.addValue(-1, "nutsSpent", item.cost.gold);
			GlobalEvents.OnSetKey();
			Analytics.logEvent("On skill buy", new Hash
			{
				{ "Skill", item.index },
				{
					"Unit",
					UpgradesSpecial.currentUnit.ToString()
				},
				{
					"Skill and Unit",
					"Skill: " + item.index + "; Unit: " + UpgradesSpecial.currentUnit.ToString()
				}
			});
			result = 1;
		}
		else
		{
			NoMoney();
			result = 0;
		}
		return (byte)result != 0;
	}

	private void buySpecialItemAfter(MEService.WWW.ResponseState state, User user)
	{
		waitingWin.hide();
		UpgradesSpecial.onRegisterUser(state, user);
	}

	public static bool BuySpecialItem(SpecialItemConfig item)
	{
		return instance.buySpecialItem(item);
	}

	public override void showWaitingWindow()
	{
		waitingWin.show();
	}

	public override void hideWaitingWindow()
	{
		waitingWin.hide();
	}

	public override void showNoMoneyWindow()
	{
		NoMoney();
	}

	public override void showNeedInternetWindow()
	{
		NeedInternet();
	}

	public override void hideNeedInternetWindow()
	{
		HideNeedInternet();
	}

	public override void showNeedEmailWindow()
	{
		NeedEmail();
	}

	public override void showNeedGameCenterWindow()
	{
		NeedGameCenter();
	}

	public override void showNameSavedWindow()
	{
		ShowNameSaved();
	}

	public override void showNameIncorrectWindow()
	{
		ShowNameIncorrect();
	}

	public new static void ShowNameSaved()
	{
		Window window = Windows.createWindow(Windows.Type.MessageBoxTimed, new object[0]);
		window.lockBackground();
		window.setBackgroundInactive();
		window.setHeader(Localization.instance.Get("Username.saved.title"));
		window.setText(Localization.instance.Get("Username.saved.text"));
		window.OnHided = new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(window.destroy));
		window.show(2f);
	}

	public new static void ShowNameIncorrect()
	{
		Window window = Windows.createWindow(Windows.Type.MessageBoxTimed, new object[0]);
		window.lockBackground();
		window.setBackgroundInactive();
		window.setHeader(Localization.instance.Get("Username.incorrect.title"));
		window.setText(Localization.instance.Get("Username.incorrect.text"));
		window.OnHided = new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(window.destroy));
		window.show(2f);
	}

	public static void NoMoney(Windows.Type type)
	{
		NoMoney(type, null);
	}

	public static void NoMoney(Windows.Type type, ICallable callback)
	{
		if (type == Windows.Type.ShopExp)
		{
			instance.fastBox.setHeader(Localization.instance.Get("Shop.header.no.exp"));
			instance.fastBox.setText(Localization.instance.Get("Shop.text.no.exp"));
		}
		else
		{
			instance.fastBox.setHeader(Localization.instance.Get("Shop.header.no"));
			instance.fastBox.setText(Localization.instance.Get("Shop.text.no"));
		}
		instance.fastBox.show(2f);
		if (type != Windows.Type.ShopExp && !NetworkSolutionView.onlineMode)
		{
			instance.shopWin = Windows.createWindow(type, new object[0]);
			instance.shopWin.lockBackground();
			instance.shopWin.setBackgroundInactive();
			instance.shopWin.OnHide = callback;
			instance.shopWin.OnHided = new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(instance.shopWin.destroy));
			instance.shopWin.show();
		}
	}

	public static void NoMoney(PlayerResources cost)
	{
		NoMoney(cost, null);
	}

	public static void NoMoney(PlayerResources cost, ICallable callback)
	{
		if (PlayerInfo.resources.level < cost.level)
		{
			NoMoney(Windows.Type.ShopExp, callback);
		}
		else
		{
			NoMoney(Windows.Type.Shop, callback);
		}
	}

	public static void NoMoney()
	{
		NoMoney(Windows.Type.Shop);
	}

	public new static void HideNeedInternet()
	{
		if (needInternetWindow != null)
		{
			needInternetWindow.hide();
		}
	}

	public static void NeedInternet()
	{
		needInternetWindow = Windows.createWindow(Windows.Type.MessageBox, new object[0]);
		needInternetWindow.lockBackground();
		needInternetWindow.setBackgroundInactive();
		needInternetWindow.setHeader(Localization.instance.Get("NeedInternetConnectionAction.title"));
		needInternetWindow.setText(Localization.instance.Get("NeedInternetConnectionAction.text"));
		needInternetWindow.OnHided = new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(needInternetWindow.destroy));
		needInternetWindow.show();
	}

	public static void NeedEmail()
	{
		Window window = Windows.createWindow(Windows.Type.MessageBox, new object[0]);
		window.lockBackground();
		window.setBackgroundInactive();
		window.setHeader(Localization.instance.Get("NeedEmailAction.title"));
		window.setText(Localization.instance.Get("NeedEmailAction.text"));
		window.OnHided = new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(window.destroy));
		window.show();
	}

	public static void NeedGameCenter()
	{
		Window window = Windows.createWindow(Windows.Type.MessageBoxTimed, new object[0]);
		window.lockBackground();
		window.setBackgroundInactive();
		window.setHeader(Localization.instance.Get("NeedGameCenterAction.title"));
		window.setText(Localization.instance.Get("NeedGameCenterAction.text"));
		window.OnHided = new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(window.destroy));
		window.show(2f);
	}
}
