using System;
using System.Collections;
using MEService;
using UnityEngine;

public class NetworkSolutionMatching : NetworkSolution
{
	public static NetworkSolutionMatching instance;

	public static uint experience = 0u;

	public static uint groupId = 0u;

	public static bool activityFindInProgress = false;

	public static int activityFindInProgressGroup = 0;

	public static int[] multiplayerMaps = new int[13]
	{
		3, 4, 5, 6, 7, 8, 9, 10, 11, 12,
		13, 14, 15
	};

	public static Color disabledColor = new Color(1f, 1f, 1f, 0.5f);

	public static Color enabledColor = new Color(1f, 1f, 1f, 1f);

	public static Color invisibleColor = new Color(1f, 1f, 1f, 0f);

	public static string[] allPlayers;

	private Texture2D currentPlayerImage;

	private Texture2D otherPlayerImage;

	public UITexture currentPlayerTexture;

	public UITexture otherPlayerTexture;

	private bool currentPlayerReady;

	private bool otherPlayerReady;

	public static string myPlayerId = string.Empty;

	public static string otherPlayerId = string.Empty;

	public static int playerSlot = 0;

	private static int otherDefeatCount = 0;

	private static int otherWinCount = 0;

	private static int myMaxLevelId = 0;

	private static int otherMaxLevelId = 0;

	private static int otherPlayerLevel = 0;

	private static int myRandomLevelId = 0;

	private static int otherRandomLevelId = 0;

	private static string otherPlayerName = string.Empty;

	public GameObject otherSideLoader;

	public UITweener otherSideUIMainBlock;

	public UITweener otherSideUICostBlock;

	public UITweener otherSideUIAvatarBlock;

	public GameObject otherSideGO;

	public GameObject mySideGO;

	public UIWidget buttonReadyMy;

	public UIWidget buttonReadyOther;

	public UIWidget myWing;

	public UIWidget otherWing;

	public UIWidget myWingGray;

	public UIWidget otherWingGray;

	public UILabel mySide;

	public UILabel otherSide;

	public UILabel myTop;

	public UILabel otherTop;

	public UILabel myCost;

	public UILabel otherCost;

	public UILabel myName;

	public UILabel otherName;

	private int waitSkirmishIteration;

	private bool levelFound;

	public static int getPlayerLevel()
	{
		int num = PlayerPrefsExt.GetInt("PlayerLevel", 0);
		num -= num % 5;
		if (num >= 10)
		{
			num = 10;
		}
		return num;
	}

	public static uint getCurrentGroupKey()
	{
		return getGroupKey(groupId);
	}

	public static uint getGroupKey(uint groupId)
	{
		return (uint)(Keys.appMultiplayerVersion * 1000 + groupId + getPlayerLevel());
	}

	public void OnShow()
	{
		NetworkSolutionView.skirmishMode = false;
		if (base.sfx != null)
		{
			base.sfx.Play();
		}
		NetworkSolutionReference.multiplayerMode = MultiplayerMode.GameCenter;
		UnityEngine.Object.DestroyImmediate(myWingGray.GetComponent<UITweener>());
		UnityEngine.Object.DestroyImmediate(otherWingGray.GetComponent<UITweener>());
		myWingGray.color = enabledColor;
		otherWingGray.color = enabledColor;
		experience = (uint)getPlayerLevel();
		groupId = (uint)PlayerPrefsExt.GetInt("Multiplayer.group", 0);
		base.NSView.viewId.id = -10001;
		base.NSView.viewId.player.id = -1;
		base.NSView.setup = true;
		NetworkSolutionMain.RegisterNetworkSolutionView(base.NSView);
		base.gameObject.name = GetType().ToString();
		instance = this;
		myPlayerId = Service.user.id.ToString();
		allPlayers = new string[2];
		updateImage(currentPlayerTexture, currentPlayerImage);
		disconnectFromMatch();
		NetworkSolutionView.lobbyMode = true;
		findMatch();
		updatePropertiesLocal();
		StartCoroutine(showAnimation());
	}

	public void receivedRemoteName(string name)
	{
		otherName.text = name;
	}

	public void receivedRemoteImage(Texture2D image)
	{
		otherPlayerImage = image;
		updateImage(otherPlayerTexture, otherPlayerImage);
	}

	private void updateImage(UITexture place, Texture2D image)
	{
		place.material = null;
		place.material = new Material(Shader.Find("Unlit/Transparent Colored"));
		place.material.mainTexture = image;
	}

	public void OnHide()
	{
		hideAnimation();
		disconnectFromMatch();
	}

	private void disconnectFromMatch()
	{
		PlayerPrefsExt.SetInt("Level", 0);
		NetworkSolutionView.lobbyMode = false;
		levelFound = false;
		buttonReadyMy.color = disabledColor;
		buttonReadyOther.color = invisibleColor;
		otherPlayerId = string.Empty;
		playerSlot = 0;
		currentPlayerReady = false;
		if (NetworkSolutionView.skirmishMode)
		{
			onPlayerDisconnected("Bot");
		}
		otherPlayerImage = null;
		updateImage(otherPlayerTexture, otherPlayerImage);
		EtceteraExt.HideIndicator();
	}

	private void findMatch()
	{
		EtceteraExt.ShowIndicator();
		StartCoroutine(waitSkirmish());
	}

	private IEnumerator waitSkirmish()
	{
		if (!NetworkSolutionView.skirmishMode)
		{
			waitSkirmishIteration++;
			int iteration = waitSkirmishIteration;
			yield return new WaitForSeconds(3f + UnityEngine.Random.Range(0f, 5f));
			if (iteration == waitSkirmishIteration)
			{
				OnSkirmish();
			}
		}
	}

	public void OnEnable()
	{
		Binding.OnInternetStateChanged += onInternetStateChanged;
	}

	public void OnDisable()
	{
		Binding.OnInternetStateChanged -= onInternetStateChanged;
		NetworkSolutionView.lobbyMode = false;
		levelFound = false;
		EtceteraExt.HideIndicator();
	}

	private void onInternetStateChanged(InternetState state)
	{
		if (state == InternetState.Connected)
		{
			ShopMainBridge.HideNeedInternet();
			OnShow();
		}
		else
		{
			ShopMainBridge.ShowNeedInternet();
			OnHide();
		}
	}

	[RPC]
	public void TopReceived(string username, int defeatCount, int winCount, int maxLevelId, int otherRandomLevelId, int otherPlayerLevel)
	{
		otherDefeatCount = defeatCount;
		otherWinCount = winCount;
		otherMaxLevelId = maxLevelId;
		NetworkSolutionMatching.otherRandomLevelId = otherRandomLevelId;
		NetworkSolutionMatching.otherPlayerLevel = otherPlayerLevel;
		otherPlayerName = username;
		updatePropertiesTop();
		correctLevelId();
	}

	public void correctLevelId()
	{
		if (otherMaxLevelId > 0 && myMaxLevelId > 0)
		{
			int num = 0;
			num = ((otherMaxLevelId != myMaxLevelId) ? ((otherMaxLevelId <= myMaxLevelId) ? otherRandomLevelId : myRandomLevelId) : ((playerSlot != 1) ? otherRandomLevelId : myRandomLevelId));
			MapsConfigExt.getAndPublishMap(num);
			PlayerPrefsExt.SetString("Multiplayer.mapTitle", PlayerPrefsExt.GetString("MapHeader", string.Empty));
			PlayerPrefsExt.SetInt("Level", num);
			levelFound = true;
		}
	}

	[RPC]
	public void CommandReceived(string cmd)
	{
		if (cmd == "PlayerReady" + myPlayerId)
		{
			instance.buttonReadyMy.color = disabledColor;
			instance.currentPlayerReady = true;
		}
		if (cmd == "PlayerReady" + otherPlayerId)
		{
			instance.buttonReadyOther.color = enabledColor;
			instance.otherPlayerReady = true;
		}
		StartCoroutine(instance.checkPlayersReady());
	}

	public IEnumerator checkPlayersReady()
	{
		while (!levelFound && NetworkSolutionView.lobbyMode)
		{
			yield return false;
		}
		if (levelFound && currentPlayerReady && otherPlayerReady)
		{
			GlobalEventsExt.OnNetworkSolutionLoadEvent();
		}
	}

	public void OnReady()
	{
		if (!currentPlayerReady && otherPlayerId != string.Empty)
		{
			NetworkSolutionMain.instance.waitingWin.showExt(1f);
			currentPlayerReady = !currentPlayerReady;
			string text = "PlayerReady" + myPlayerId;
			if (NetworkSolutionView.skirmishMode)
			{
				CommandReceived(text);
				return;
			}
			base.NSView.RPC("CommandReceived", NSTargets.All, text);
		}
	}

	public static int maxLevelCompleted()
	{
		int result = 0;
		int num = 0;
		int[] array = multiplayerMaps;
		foreach (int num2 in array)
		{
			if (!isLevelCompleted(num2))
			{
				break;
			}
			result = num2;
			num++;
		}
		myRandomLevelId = multiplayerMaps[UnityEngine.Random.Range(0, num)];
		return result;
	}

	public static bool isLevelCompleted(int levelId)
	{
		if (PlayerPrefsExt.GetInt("Level" + levelId + "Completed", 0) == 1)
		{
			return true;
		}
		return false;
	}

	public void OnSkirmish()
	{
		NetworkSolutionView.skirmishMode = true;
		Service.instance.getBot(onBotInfo, PlayerPrefsExt.GetInt("PlayerLevel", 0));
	}

	private void onBotInfo(MEService.WWW.ResponseState state, Bot bot)
	{
		if (state != MEService.WWW.ResponseState.Success)
		{
			NetworkSolutionView.skirmishMode = false;
			findMatch();
		}
		else
		{
			onPlayerConnected(bot.name, bot.name + bot.id);
			TopReceived(bot.name, (int)bot.defeats, (int)bot.wins, myMaxLevelId, myRandomLevelId, (int)bot.level);
			StartCoroutine(PressOnReady(bot));
		}
	}

	private IEnumerator PressOnReady(Bot bot)
	{
		yield return new WaitForSeconds(2f + UnityEngine.Random.Range(0f, 7f));
		int level = PlayerPrefsExt.GetInt("PlayerLevel", 0);
		if ((int)bot.level < level && UnityEngine.Random.Range(0f, 1f) < 0.7f)
		{
			NetworkSolutionView.skirmishMode = false;
			NetworkSolutionView.lobbyMode = true;
			onPlayerDisconnected(string.Empty);
			yield break;
		}
		CommandReceived("PlayerReady" + otherPlayerId);
		yield return new WaitForSeconds(5f + UnityEngine.Random.Range(0f, 10f));
		if (!instance.currentPlayerReady)
		{
			NetworkSolutionView.skirmishMode = false;
			NetworkSolutionView.lobbyMode = true;
			onPlayerDisconnected(string.Empty);
		}
	}

	private void onPlayerConnected(string playerName, string playerId)
	{
		EtceteraExt.HideIndicator();
		otherSideUICostBlock.Play(forward: true);
		otherSideUIAvatarBlock.Play(forward: true);
		UITweener[] componentsInChildren = otherSideGO.GetComponentsInChildren<UITweener>();
		foreach (UITweener uITweener in componentsInChildren)
		{
			uITweener.Play(forward: true);
		}
		TweenScale[] componentsInChildren2 = otherSideLoader.GetComponentsInChildren<TweenScale>();
		foreach (TweenScale tweenScale in componentsInChildren2)
		{
			tweenScale.Play(forward: false);
		}
		otherPlayerId = playerId;
		instance.buttonReadyMy.color = enabledColor;
		if (NetworkSolutionView.skirmishMode)
		{
			int num = UnityEngine.Random.Range(0, 2);
			if (num == 1)
			{
				allPlayers[0] = myPlayerId;
				allPlayers[1] = otherPlayerId;
				playerSlot = 1;
			}
			else
			{
				allPlayers[1] = myPlayerId;
				allPlayers[0] = otherPlayerId;
				playerSlot = 2;
			}
		}
		else
		{
			allPlayers[0] = myPlayerId;
			allPlayers[1] = otherPlayerId;
			Array.Sort(allPlayers);
			playerSlot = ((allPlayers[0] == myPlayerId) ? 1 : 2);
		}
		myMaxLevelId = maxLevelCompleted();
		if (NetworkSolutionView.skirmishMode)
		{
			receivedRemoteImage(null);
			receivedRemoteName(playerName);
			updateProperties(NetworkSolution.isServer());
		}
		else
		{
			updateProperties(NetworkSolution.isServer());
			StartCoroutine(sendInfo());
		}
	}

	private IEnumerator sendInfo()
	{
		yield return new WaitForSeconds(2f);
		base.NSView.RPC("TopReceived", NSTargets.Others, Service.user.username, PlayerPrefsExt.GetInt("Multiplayer.defeat", 0), PlayerPrefsExt.GetInt("Multiplayer.win", 0), myMaxLevelId, myRandomLevelId, PlayerPrefsExt.GetInt("PlayerLevel", 0));
	}

	private void updatePropertiesTop()
	{
		otherName.text = otherPlayerName;
		otherTop.text = Localization.instance.Get("Multiplayer.matching.top").Replace("##", otherDefeatCount.ToString()).Replace("%%", otherWinCount.ToString())
			.Replace("@@", otherPlayerLevel.ToString());
	}

	private void updatePropertiesLocal()
	{
		PlayerPrefsExt.SetInt("Level", 0);
		PlayerPrefsExt.SetString("Multiplayer.mapTitle", Localization.instance.Get("Multiplayer.waiting"));
		PlayerPrefsExt.SetString("CurrentLevel.reward.string", Localization.instance.Get("LevelsChooser5").Replace("##", PlayerPrefsExt.GetInt("Multiplayer.awardCost", 0).ToString()).Replace("%%", PlayerPrefsExt.GetInt("Multiplayer.awardExp", 0).ToString()));
		myCost.text = Localization.instance.Get("Multiplayer.matching.cost").Replace("##", PlayerPrefsExt.GetInt("Multiplayer.cost", 0).ToString());
		myTop.text = Localization.instance.Get("Multiplayer.matching.top").Replace("##", PlayerPrefsExt.GetInt("Multiplayer.defeat", 0).ToString()).Replace("%%", PlayerPrefsExt.GetInt("Multiplayer.win", 0).ToString())
			.Replace("@@", PlayerPrefsExt.GetInt("PlayerLevel", 0).ToString());
		myName.text = Service.user.username;
		mySide.text = string.Empty;
		showGrayWing(myWingGray);
		showGrayWing(otherWingGray);
	}

	private void updateProperties(bool isRed)
	{
		if (isRed)
		{
			updateWing(isRed, isRed: true, myWing);
			updateWing(isRed, isRed: false, otherWing);
			mySide.text = Localization.instance.Get("Multiplayer.matching.sideRed");
			otherSide.text = Localization.instance.Get("Multiplayer.matching.sideBlue");
		}
		else
		{
			updateWing(isRed, isRed: false, myWing);
			updateWing(isRed, isRed: true, otherWing);
			otherSide.text = Localization.instance.Get("Multiplayer.matching.sideRed");
			mySide.text = Localization.instance.Get("Multiplayer.matching.sideBlue");
		}
		hideGrayWing(myWingGray);
		hideGrayWing(otherWingGray);
		otherCost.text = Localization.instance.Get("Multiplayer.matching.cost").Replace("##", PlayerPrefsExt.GetInt("Multiplayer.cost", 0).ToString());
	}

	private void hideGrayWing(UIWidget wid)
	{
		TweenColor.Begin(wid.gameObject, 0.5f, invisibleColor);
	}

	private void showGrayWing(UIWidget wid)
	{
		TweenColor.Begin(wid.gameObject, 0.5f, enabledColor);
	}

	private void updateWing(bool isServer, bool isRed, UIWidget wid)
	{
		(wid as UISprite).spriteName = ((!isRed) ? "BlueWing" : "RedWing");
		if (isServer)
		{
			wid.pivot = ((!isRed) ? UIWidget.Pivot.Left : UIWidget.Pivot.Right);
			wid.transform.localPosition = Vector3.zero;
			wid.transform.localEulerAngles = Vector3.zero;
		}
		else
		{
			wid.pivot = ((!isRed) ? UIWidget.Pivot.Left : UIWidget.Pivot.Right);
			wid.transform.localPosition = Vector3.zero;
			wid.transform.localEulerAngles = new Vector3(0f, 180f, 0f);
		}
	}

	private IEnumerator showAnimation()
	{
		yield return false;
		UITweener[] componentsInChildren = mySideGO.GetComponentsInChildren<UITweener>();
		foreach (UITweener uit in componentsInChildren)
		{
			uit.Play(forward: true);
		}
		showOtherSideLoader();
	}

	private void showOtherSideLoader()
	{
		otherSideUIMainBlock.Play(forward: true);
		otherSideUICostBlock.Play(forward: false);
		otherSideUIAvatarBlock.Play(forward: false);
		TweenScale[] componentsInChildren = otherSideLoader.GetComponentsInChildren<TweenScale>();
		foreach (TweenScale tweenScale in componentsInChildren)
		{
			tweenScale.Play(forward: true);
		}
		TweenRotation[] componentsInChildren2 = otherSideLoader.GetComponentsInChildren<TweenRotation>();
		foreach (TweenRotation tweenRotation in componentsInChildren2)
		{
			tweenRotation.Play(forward: true);
		}
	}

	private void hideAnimation()
	{
		UITweener[] componentsInChildren = mySideGO.GetComponentsInChildren<UITweener>();
		foreach (UITweener uITweener in componentsInChildren)
		{
			uITweener.Play(forward: false, 0f);
		}
		UITweener[] componentsInChildren2 = otherSideGO.GetComponentsInChildren<UITweener>();
		foreach (UITweener uITweener2 in componentsInChildren2)
		{
			uITweener2.Play(forward: false, 0f);
		}
	}

	private void onPlayerDisconnected(string playerId)
	{
		UnityEngine.Object.DestroyImmediate(myWingGray.GetComponent<UITweener>());
		UnityEngine.Object.DestroyImmediate(otherWingGray.GetComponent<UITweener>());
		TweenColor[] componentsInChildren = otherSideGO.GetComponentsInChildren<TweenColor>();
		foreach (TweenColor tweenColor in componentsInChildren)
		{
			tweenColor.Play(forward: false, 0f);
		}
		TweenScale[] componentsInChildren2 = otherSideLoader.GetComponentsInChildren<TweenScale>();
		foreach (TweenScale tweenScale in componentsInChildren2)
		{
			tweenScale.Play(forward: true, 0f);
		}
		updatePropertiesLocal();
		otherSideUICostBlock.Play(forward: false);
		otherSideUIAvatarBlock.Play(forward: false);
		if (NetworkSolutionView.lobbyMode)
		{
			disconnectFromMatch();
			findMatch();
		}
	}
}
