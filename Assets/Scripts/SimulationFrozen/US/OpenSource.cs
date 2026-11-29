using System;
using Boo.Lang;
using CompilerGenerated;
using MEService;
using UnityEngine;

[Serializable]
public class OpenSource : MonoBehaviourExt
{
	public GameObject obj;

	public GameObject closeButton;

	public GameObject gamecenter;

	private Window savedGamesWin;

	private Window settingsWin;

	private Window needInternetConnectionWin;

	private bool networkConnection;

	public virtual void Awake()
	{
		settingsWin = Windows.createWindow(Windows.Type.Settings, new object[0]);
		savedGamesWin = Windows.createWindow(Windows.Type.SavedGames, new object[0]);
		needInternetConnectionWin = Windows.createWindow(Windows.Type.MessageBox, new object[0]);
		needInternetConnectionWin.lockBackground();
		needInternetConnectionWin.setBackgroundInactive();
		needInternetConnectionWin.setHeader(Localization.instance.Get("NeedInternetConnectionAction.title"));
		needInternetConnectionWin.setText(Localization.instance.Get("NeedInternetConnectionAction.text"));
	}

	public virtual void OnEnable()
	{
		settingsWin.lockBackground();
		settingsWin.setBackgroundActive();
		savedGamesWin.lockBackground();
		savedGamesWin.setBackgroundActive();
		savedGamesWin.OnEvent = new FwwBooCallable(new __Windows_createWindow_0024callable0_002456_50__(MainLoader.StartWindowEvent));
	}

	public virtual void CloseWeb()
	{
		EtceteraExt.inlineWebViewClose();
		closeButton.SetActive(value: false);
	}

	private void playerAuthenticated(bool result)
	{
		if (result)
		{
			NetworkSolutionReference.multiplayerMode = MultiplayerMode.GameCenter;
			MainLoader.ResetGameCenter();
			TweenColor.Begin(gamecenter, 0.5f, Color.white);
		}
	}

	private void GameCenterAuth()
	{
		if (GameCenter.isGameCenterAvailable() && !GameCenter.isPlayerAuthenticated())
		{
			GameCenter.authenticateLocalPlayer(playerAuthenticated);
		}
	}

	public virtual void ShowAchievementsGameCenter()
	{
		if (Service.instance.internetState != InternetState.Connected)
		{
			needInternetConnectionWin.show();
			return;
		}
		if (GameCenter.isGameCenterAvailable() && !GameCenter.isPlayerAuthenticated())
		{
			GameCenterAuth();
			return;
		}
		CloseWeb();
		GameCenter.showAchievements();
	}

	public virtual void OpenSettings()
	{
		CloseWeb();
		settingsWin.show();
	}

	public virtual void OpenSavedGames()
	{
		CloseWeb();
		savedGamesWin.show();
	}

	public virtual void OpenFacebook()
	{
		if (Service.instance.internetState != InternetState.Connected)
		{
			needInternetConnectionWin.show();
			return;
		}
		CloseWeb();
		Analytics.logEvent("Social", new Hash { { "What", "Facebook" } });
		showPage("http://facebook.com/FirstWoodWar");
	}

	public virtual void OpenVK()
	{
		if (Service.instance.internetState != InternetState.Connected)
		{
			needInternetConnectionWin.show();
			return;
		}
		CloseWeb();
		Analytics.logEvent("Social", new Hash { { "What", "VK" } });
		showPage("http://vk.com/FirstWoodWar");
	}

	private void showPage(string page)
	{
		float num = default(float);
		float num2 = default(float);
		float num3 = 4f;
		float num4 = 8f;
		num = ScreenExt.uiWidth;
		num2 = ScreenExt.uiHeight;
		int x = Mathf.RoundToInt(num / num3);
		int y = Mathf.RoundToInt(num2 / num4);
		int mx = Mathf.RoundToInt(num - num / num3 * 2f);
		int my = Mathf.RoundToInt(num2 - num2 / num4 * 2f);
		EtceteraExt.inlineWebViewShow(x, y, mx, my);
		EtceteraExt.inlineWebViewSetUrl(page);
		closeButton.SetActive(value: true);
	}

	public virtual void OpenMail()
	{
		if (Service.instance.internetState != InternetState.Connected)
		{
			needInternetConnectionWin.show();
			return;
		}
		CloseWeb();
		Analytics.logEvent("Social", new Hash { { "What", "E-mail" } });
		EtceteraExt.showMailComposer(Localization.instance.Get("Support.email"), Localization.instance.Get("Support.header"), Localization.instance.Get("Support.text").Replace("##", Keys.appVersion.ToString()).Replace("%%", SystemInfo.deviceModel.ToString())
			.Replace("@@", SystemInfo.operatingSystem.ToString()), isHTML: false);
	}
}
