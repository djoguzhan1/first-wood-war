using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using Boo.Lang.Runtime;
using CompilerGenerated;
using MEService;
using UnityEngine;

[Serializable]
public class MenuPoints : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024loadLevelSingle_00242249 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					Transition.play(TransitionStyle.Fade, 2f, autoDestruct: true);
					result = (Yield(2, new WaitForSeconds(1f)) ? 1 : 0);
					break;
				case 2:
					PlayerPrefsExt.SetInt("LevelMulti", 0);
					Application.LoadLevel("loader");
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			//yield-return decompiler failed: Method not found
			return new _0024();
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024loadLevelMulti_00242250 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal MenuPoints _0024self__00242251;

			public _0024(MenuPoints self_)
			{
				_0024self__00242251 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					Transition.play(TransitionStyle.Fade, 2f, autoDestruct: true);
					result = (Yield(2, new WaitForSeconds(1f)) ? 1 : 0);
					break;
				case 2:
					PlayerPrefsExt.SetInt("LevelMulti", 1);
					PlayerPrefs.Save();
					GlobalEventsExt.OnNetworkSolutionLoad -= _0024self__00242251.OnNetworkSolutionLoad;
					Application.LoadLevel("loader");
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal MenuPoints _0024self__00242252;

		public _0024loadLevelMulti_00242250(MenuPoints self_)
		{
			_0024self__00242252 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024self__00242252);
		}
	}

	private Window window;

	private Window multiplayerWindow;

	private bool shown;

	public bool _enabled;

	private MapItem currentMapItem;

	private int currentDif;

	private int currentLevelId;

	public int[] levels;

	public GameObject[] objects;

	private bool heroMapWinShown;

	private Window heroMapWin;

	[NonSerialized]
	public static MenuPoints instance;

	public UIDraggablePanel dragPanel;

	public Vector3 lastCompletedPosition;

	private HeroMapItem lastCompletedFound;

	public MenuPoints()
	{
		lastCompletedPosition = Vector3.zero;
	}

	public virtual void OnNetworkSolutionLoad()
	{
		if (instance != null)
		{
			StartCoroutine_Auto(instance.loadLevelMulti());
		}
	}

	public virtual void Awake()
	{
		if (instance != null)
		{
			UnityEngine.Object.Destroy(gameObject);
		}
		else
		{
			instance = this;
		}
	}

	public virtual void onEvent(Window win, string buttonName)
	{
		if (buttonName == "close" && win != null)
		{
			win.hide();
		}
		PlayerPrefsExt.SetInt("PlayerAsBot", 0);
		if (buttonName == "startSingleBot")
		{
			PlayerPrefsExt.SetInt("PlayerAsBot", 1);
			buttonName = "startSingle";
		}
		if (buttonName == "startSingle")
		{
			if (win != null)
			{
				win.hide();
			}
			StartCoroutine_Auto(loadLevelSingle());
		}
		if (buttonName == "startMulti")
		{
			if (win != null)
			{
				win.hide();
			}
			StartCoroutine_Auto(loadLevelMulti());
		}
		if (buttonName == "changeDifficulty")
		{
			updateLevelResources(currentMapItem);
		}
	}

	public virtual IEnumerator loadLevelSingle()
	{
		return new _0024loadLevelSingle_00242249().GetEnumerator();
	}

	public virtual IEnumerator loadLevelMulti()
	{
		return new _0024loadLevelMulti_00242250(this).GetEnumerator();
	}

	private void onHide()
	{
		currentMapItem = null;
		shown = false;
	}

	public virtual void showMultiplayerWindow(int levelId)
	{
		multiplayerWindow.show();
	}

	public virtual void showWindow(int levelId)
	{
		if (!shown)
		{
			shown = true;
			MapItem mapInfo = Maps.getMapInfo(levelId);
			mapInfo.publish();
			NetworkSolutionView.skirmishMode = false;
			NetworkSolutionView.onlineMode = false;
			PlayerPrefsExt.SetInt("SelectedLevel", mapInfo.levelId, PlayerPrefsExt.SetType.SaveGlobal);
			window.setText(mapInfo.title);
			currentMapItem = mapInfo;
			window.show();
			updateLevelResources(mapInfo);
		}
	}

	private void updateLevelResources(MapItem mapItem)
	{
		if (!RuntimeServices.EqualityOperator(mapItem, null))
		{
			int num = (currentDif = PlayerPrefsExt.GetInt("LevelDifficulty", 0));
			currentLevelId = mapItem.levelId;
			int playTime = Skills.getPlayTime(mapItem.levelId, num);
			PlayerResources playerResources = new PlayerResources();
			playerResources.mining(Maps.getLevelResources(num, mapItem.levelId));
			PlayerPrefsExt.SetIntSecure("CurrentLevel.playingTimes", playTime);
			PlayerPrefsExt.SetIntSecure("CurrentLevel.reward.gems.value", playerResources.gems);
			PlayerPrefsExt.SetIntSecure("CurrentLevel.reward.gold.value", playerResources.gold);
			string text = Localization.instance.Get("LevelsChooser5");
			PlayerPrefsExt.SetString("CurrentLevel.reward.string", text.Replace("##", playerResources.gold.ToString()).Replace("%%", playerResources.gems.ToString()));
		}
	}

	public static bool isLevelCompleted(int levelId)
	{
		return PlayerPrefsExt.GetIntSecure("Level" + levelId + "Completed", 0) == 1;
	}

	public static void setLevelCompleted(int levelId)
	{
		if (levelId > 0)
		{
			PlayerPrefsExt.SetIntSecure("Level" + levelId + "Completed", 1);
			Service.user.properties.setValue("Level" + levelId + "Completed", 1);
		}
	}

	public virtual void Start()
	{
		heroMapWin = Windows.createWindow(Windows.Type.HeroMap, new object[0]);
		heroMapWinShown = false;
		window = Windows.createWindow(Windows.Type.LevelsChooser, new object[0]);
		window.lockBackground();
		window.setBackgroundInactive();
		window.OnHide = new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(onHide));
		window.OnEvent = new FwwBooCallable(new __Windows_createWindow_0024callable0_002456_50__(onEvent));
		multiplayerWindow = Windows.createWindow(Windows.Type.MultiplayerMatching, new object[0]);
		multiplayerWindow.lockBackground();
		multiplayerWindow.setBackgroundInactive();
		multiplayerWindow.OnHide = new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(onHide));
		multiplayerWindow.OnEvent = new FwwBooCallable(new __Windows_createWindow_0024callable0_002456_50__(onEvent));
		instance = this;
		updatePoints();
		OnEnableStart();
	}

	public static void updatePoints()
	{
		if (instance == null)
		{
			return;
		}
		int i = 0;
		Component[] componentsInChildren = instance.GetComponentsInChildren(typeof(Transform), includeInactive: true);
		for (int length = componentsInChildren.Length; i < length; i++)
		{
			if (((Transform)componentsInChildren[i]).parent == instance.transform)
			{
				if (instance.isLevelCompleted((Transform)componentsInChildren[i]))
				{
					instance.setPointActive((Transform)componentsInChildren[i]);
					instance.setPointCompleted((Transform)componentsInChildren[i]);
					instance.hidePointNew((Transform)componentsInChildren[i]);
					instance.lastCompletedPosition = ((Transform)componentsInChildren[i]).localPosition;
					instance.lastCompletedPosition.x = instance.lastCompletedPosition.x - (float)Screen.width / 2f;
					instance.lastCompletedPosition.y = 0f;
					instance.lastCompletedPosition.z = 0f;
				}
				else if (instance.isNextLevel((Transform)componentsInChildren[i]))
				{
					instance.setPointActive((Transform)componentsInChildren[i]);
					instance.showPointNew((Transform)componentsInChildren[i]);
				}
				else
				{
					instance.setPointDisabled((Transform)componentsInChildren[i]);
					instance.hidePointNew((Transform)componentsInChildren[i]);
				}
			}
		}
	}

	public virtual void centerToMap()
	{
		float x = lastCompletedPosition.x;
		dragPanel.relativePositionOnReset.x = x * 100f / dragPanel.bounds.size.x / 100f;
	}

	public virtual void OnToggleDo(bool shown)
	{
		if (shown)
		{
			if (heroMapWin != null)
			{
				heroMapWin.hide();
			}
		}
		else if (heroMapWin != null && heroMapWinShown)
		{
			heroMapWin.show();
		}
	}

	public virtual void OnEnableStart()
	{
		centerToMap();
		heroMapWinShown = false;
		if (RuntimeServices.EqualityOperator(lastCompletedFound, null))
		{
			return;
		}
		int playTime = Skills.getPlayTime(lastCompletedFound.mapId, lastCompletedFound.getIntDifficulty());
		if (playTime <= 0)
		{
			int result = 0;
			int.TryParse(Localization.instance.Get("HeroMapCount"), out result);
			if (result > 0)
			{
				MapItem mapInfo = Maps.getMapInfo(lastCompletedFound.mapId);
				string text = Localization.instance.Get("HeroMap" + UnityEngine.Random.Range(0, result));
				string newValue = Localization.instance.Get("HeroMapDif" + lastCompletedFound.getIntDifficulty());
				text = text.Replace("##", lastCompletedFound.mapId.ToString());
				text = text.Replace("%%", mapInfo.title);
				text = text.Replace("@@", newValue);
				heroMapWin.setText(text);
				heroMapWin.show();
				heroMapWinShown = true;
			}
		}
	}

	public virtual void OnEnable()
	{
		GlobalEventsExt.OnNetworkSolutionLoad += OnNetworkSolutionLoad;
		if (heroMapWin != null)
		{
			OnEnableStart();
		}
		_enabled = true;
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnNetworkSolutionLoad -= OnNetworkSolutionLoad;
		if (heroMapWin != null)
		{
			heroMapWin.hide();
		}
		_enabled = false;
	}

	public virtual bool isLevelCompleted(Transform point)
	{
		ButtonLevelWindow buttonLevelWindow = ((ButtonLevelWindow)point.Find("Button").GetComponent(typeof(ButtonLevelWindow))) as ButtonLevelWindow;
		int result;
		if (isLevelCompleted(buttonLevelWindow.levelId))
		{
			openZone(buttonLevelWindow.levelId);
			result = 1;
		}
		else
		{
			result = 0;
		}
		return (byte)result != 0;
	}

	private void openZone(int levelId)
	{
		for (int i = 0; i < levels.Length; i++)
		{
			if (levels[i] == levelId)
			{
				objects[i].SetActive(value: false);
			}
		}
	}

	public virtual bool isNextLevel(Transform point)
	{
		ButtonLevelWindow buttonLevelWindow = ((ButtonLevelWindow)point.Find("Button").GetComponent(typeof(ButtonLevelWindow))) as ButtonLevelWindow;
		return buttonLevelWindow.levelId - 1 == 0 || isLevelCompleted(buttonLevelWindow.levelId - 1);
	}

	public virtual void setPointDisabled(Transform point)
	{
		setPointBackIcon(point, 2);
		setPointActiveIcon(point, 0, 0);
		point.Find("Button").gameObject.SetActive(value: false);
	}

	public virtual void setPointCompleted(Transform point)
	{
		ButtonLevelWindow buttonLevelWindow = ((ButtonLevelWindow)point.Find("Button").GetComponent(typeof(ButtonLevelWindow))) as ButtonLevelWindow;
		int playTime = Skills.getPlayTime(buttonLevelWindow.levelId, 0);
		int playTime2 = Skills.getPlayTime(buttonLevelWindow.levelId, 1);
		int playTime3 = Skills.getPlayTime(buttonLevelWindow.levelId, 2);
		int dif = 0;
		if (playTime > 0)
		{
			dif = 1;
		}
		if (playTime2 > 0)
		{
			dif = 2;
		}
		if (playTime3 > 0)
		{
			dif = 3;
		}
		setPointBackIcon(point, 1);
		setPointActiveIcon(point, 1, dif);
		lastCompletedLevel(buttonLevelWindow.levelId, dif);
	}

	public virtual void setPointActive(Transform point)
	{
		setPointBackIcon(point, 2);
		setPointActiveIcon(point, 2, 0);
		point.Find("Button").gameObject.SetActive(value: true);
	}

	public virtual void showPointNew(Transform point)
	{
		setPointBackIcon(point, 2);
		setPointActiveIcon(point, 2, 0);
		point.Find("Button").gameObject.SetActive(value: true);
		GameObject gameObject = point.Find("Active").gameObject;
		TweenScale tweenScale = TweenScale.Begin(gameObject, 0.8f, gameObject.transform.localScale * 1.1f);
		tweenScale.style = UITweener.Style.PingPong;
		tweenScale = null;
		gameObject = null;
	}

	public virtual void hidePointNew(Transform point)
	{
		UnityEngine.Object.Destroy(((TweenScale)point.Find("Active").GetComponent(typeof(TweenScale))) as TweenScale);
	}

	private void setPointBackIcon(Transform point, int playerId)
	{
		UISlicedSprite uISlicedSprite = ((UISlicedSprite)point.Find("Back").GetComponent(typeof(UISlicedSprite))) as UISlicedSprite;
		if (playerId == 0)
		{
			uISlicedSprite.spriteName = "empty";
		}
		else
		{
			uISlicedSprite.spriteName = "fire1player" + playerId;
		}
	}

	private void setPointActiveIcon(Transform point, int playerId, int dif)
	{
		UISlicedSprite uISlicedSprite = ((UISlicedSprite)point.Find("Active").GetComponent(typeof(UISlicedSprite))) as UISlicedSprite;
		switch (playerId)
		{
		case 0:
			uISlicedSprite.spriteName = "empty";
			return;
		case 2:
			dif = 1;
			break;
		}
		uISlicedSprite.spriteName = "flag" + dif + "player" + playerId;
	}

	private void lastCompletedLevel(int levelId, int dif)
	{
		HeroMapItem lhs = HeroMap.Search(levelId, dif - 1);
		if (!RuntimeServices.EqualityOperator(lhs, null))
		{
			lastCompletedFound = lhs;
		}
	}

	public virtual void OnDestroy()
	{
		GlobalEventsExt.OnNetworkSolutionLoad -= OnNetworkSolutionLoad;
		if (instance == this)
		{
			instance = null;
		}
	}
}
