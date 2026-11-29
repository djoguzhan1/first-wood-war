using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using CompilerGenerated;
using MEService;
using UnityEngine;

[Serializable]
public class App : IgnoreTime
{
	[Serializable]
	public enum GodMode
	{
		None,
		All,
		AllWithoutTrebuchet,
		AllEnemies,
		AllFriends
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024onLoadBeginYield_00241203 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal int _0024level_00241204;

			internal float _0024time_00241205;

			internal App _0024self__00241206;

			public _0024(int level, float time, App self_)
			{
				_0024level_00241204 = level;
				_0024time_00241205 = time;
				_0024self__00241206 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (Yield(2, _0024self__00241206.StartCoroutine_Auto(_0024self__00241206.WaitForSecondsIgnore(_0024time_00241205))) ? 1 : 0);
					break;
				case 2:
					GlobalEvents.OnLevelBegin(_0024level_00241204);
					result = (Yield(3, _0024self__00241206.StartCoroutine_Auto(_0024self__00241206.WaitForSecondsIgnore(5f))) ? 1 : 0);
					break;
				case 3:
					if (NetworkSolutionView.onlineMode)
					{
						payForMultiplayer();
					}
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal int _0024level_00241207;

		internal float _0024time_00241208;

		internal App _0024self__00241209;

		public _0024onLoadBeginYield_00241203(int level, float time, App self_)
		{
			_0024level_00241207 = level;
			_0024time_00241208 = time;
			_0024self__00241209 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024level_00241207, _0024time_00241208, _0024self__00241209);
		}
	}

	[NonSerialized]
	public static bool testVersion;

	[NonSerialized]
	public static bool inGame;

	[NonSerialized]
	public static GodMode godMode = GodMode.None;

	[NonSerialized]
	public static int unitsCount;

	[NonSerialized]
	public static int placerLength = 32;

	[NonSerialized]
	public static int playerId = 1;

	[NonSerialized]
	public static PlayerMain playerMain;

	[NonSerialized]
	public static float levelFactor = 2f;

	[NonSerialized]
	public static int unitLayerBitMask;

	[NonSerialized]
	public static int unitLayer;

	[NonSerialized]
	public static int unitsLayerBitMask;

	[NonSerialized]
	public static int unitsLayer;

	[NonSerialized]
	public static int buildingLayerBitMask;

	[NonSerialized]
	public static int buildingLayer;

	[NonSerialized]
	public static int pathLayerBitMask;

	[NonSerialized]
	public static int pathLayer = 10;

	[NonSerialized]
	public static int terrainLayerBitMask;

	[NonSerialized]
	public static int terrainLayer;

	[NonSerialized]
	public static int terrainObjectsLayerBitMask;

	[NonSerialized]
	public static int terrainObjectsLayer;

	[NonSerialized]
	public static int terrainDragLayerBitMask;

	[NonSerialized]
	public static int terrainDragLayer = 28;

	[NonSerialized]
	public static int terrainPointLayerBitMask;

	[NonSerialized]
	public static int terrainPointLayer;

	[NonSerialized]
	public static int trebuchetPlaceLayerBitMask;

	[NonSerialized]
	public static int trebuchetPlaceLayer;

	[NonSerialized]
	public static int workerTreeLayerBitMask;

	[NonSerialized]
	public static int workerTreeLayer;

	[NonSerialized]
	public static Camera mainCamera;

	[NonSerialized]
	public static Camera uiCamera;

	[NonSerialized]
	public static int uiCameraCullingMask;

	[NonSerialized]
	public static int uiCameraCullingMaskBuilding;

	[NonSerialized]
	public static int uiCameraCullingMaskGameMenu;

	public LayerMask environmentLayers;

	public LayerMask _uiCameraCullingMask;

	public LayerMask _uiCameraCullingMaskBuilding;

	public LayerMask _uiCameraCullingMaskGameMenu;

	public LayerMask _unitLayerBitMask;

	public string _unitLayer;

	public LayerMask _unitsLayerBitMask;

	public string _unitsLayer;

	[NonSerialized]
	public static Transform gameUnitSelection;

	[NonSerialized]
	private static float catchZoneSize = 25f;

	[NonSerialized]
	private static float catchZonePointSize = 1.5f;

	[NonSerialized]
	private static Transform mainCameraObject;

	[NonSerialized]
	public static CameraMovement mainCameraMovement;

	[NonSerialized]
	public static float gamePoint;

	[NonSerialized]
	private static GameObject lineRendererGO;

	[NonSerialized]
	private static LineRenderer lineRenderer;

	[NonSerialized]
	private static int lengthOfLineRenderer;

	[NonSerialized]
	public static ComputerBotMain computerBotMain;

	public Color32 switcherLineStartColor;

	public Color32 switcherLineEndColor;

	[NonSerialized]
	private static Color32 _switcherLineStartColor;

	[NonSerialized]
	private static Color32 _switcherLineEndColor;

	[NonSerialized]
	public static Transform barsPanel;

	[NonSerialized]
	public static Transform barsPanel3D;

	[NonSerialized]
	public static Transform trebuchetPlace;

	[NonSerialized]
	public static Transform unitsPanel;

	[NonSerialized]
	public static Transform towersPanel;

	[NonSerialized]
	public static Transform switchersPanel;

	[NonSerialized]
	private static bool gameEnds;

	[NonSerialized]
	public static bool noPauseMenu;

	[NonSerialized]
	public static App instance;

	[NonSerialized]
	public static System.Collections.Generic.List<UnitCommon> unitsList = new System.Collections.Generic.List<UnitCommon>();

	[NonSerialized]
	private static int savedCullingMask;

	[NonSerialized]
	private static bool savedUIEnabled;

	[NonSerialized]
	private static bool savedControlActive;

	[NonSerialized]
	private static int savedCullingMaskGameMenu;

	[NonSerialized]
	private static bool savedControlActiveGameMenu;

	[NonSerialized]
	private static string lastView = string.Empty;

	[NonSerialized]
	public static GameObject speedUI;

	[NonSerialized]
	public static bool currentGameSpeedUp;

	[NonSerialized]
	public static float currentGameSpeed = 1f;

	public static string getAppStoreLink()
	{
		return Localization.instance.Get("askForReview.link").Replace("##", Keys.appId.ToString());
	}

	public static void Show3DPanel()
	{
		TweenAlpha.Begin(barsPanel3D.gameObject, 0.5f, 1f);
		int i = 0;
		Component[] componentsInChildren = barsPanel3D.gameObject.GetComponentsInChildren(typeof(TextMesh), includeInactive: true);
		for (int length = componentsInChildren.Length; i < length; i++)
		{
			((TextMesh)componentsInChildren[i]).gameObject.SetActive(value: true);
		}
	}

	public static void Hide3DPanel()
	{
		TweenAlpha.Begin(barsPanel3D.gameObject, 0.5f, 0f);
		int i = 0;
		Component[] componentsInChildren = barsPanel3D.gameObject.GetComponentsInChildren(typeof(TextMesh), includeInactive: true);
		for (int length = componentsInChildren.Length; i < length; i++)
		{
			((TextMesh)componentsInChildren[i]).gameObject.SetActive(value: false);
		}
	}

	public static void Reset()
	{
		instance = null;
		unitsList = new System.Collections.Generic.List<UnitCommon>();
		mainCameraMovement = null;
		computerBotMain = null;
		playerMain = null;
	}

	public virtual void Awake()
	{
		instance = this;
	}

	public static void Quit()
	{
		MainLoader.Quit();
	}

	public virtual void OnEnable()
	{
		GlobalEventsExt.OnFirstLoad += OnFirstLoad;
		GlobalEventsExt.OnUnitBuild += _0024adaptor_0024__App_OnEnable_0024callable22_0024175_53___0024OnUnitBuildEventHandler_00240.Adapt(OnUnitBuild);
		GlobalEventsExt.OnUnitDie += _0024adaptor_0024__App_OnEnable_0024callable24_0024176_51___0024OnUnitDieEventHandler_00241.Adapt(OnUnitDie);
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnFirstLoad -= OnFirstLoad;
		GlobalEventsExt.OnUnitBuild -= _0024adaptor_0024__App_OnEnable_0024callable22_0024175_53___0024OnUnitBuildEventHandler_00240.Adapt(OnUnitBuild);
		GlobalEventsExt.OnUnitDie -= _0024adaptor_0024__App_OnEnable_0024callable24_0024176_51___0024OnUnitDieEventHandler_00241.Adapt(OnUnitDie);
	}

	private void OnUnitBuild(int playerId, UnitCommon unitCommon)
	{
		unitsList.Add(unitCommon);
	}

	private void OnUnitDie(int playerId, int killerId, UnitCommon unitCommon)
	{
		unitsList.Remove(unitCommon);
	}

	public virtual IEnumerator onLoadBeginYield(int level, float time)
	{
		return new _0024onLoadBeginYield_00241203(level, time, this).GetEnumerator();
	}

	public static void onLoadBegin(int level, float time)
	{
		resetSpeed();
		instance.StartCoroutine(instance.onLoadBeginYield(level, time));
	}

	public static bool isPaused()
	{
		return (Time.timeScale == 0f) ? true : false;
	}

	public static void setCameraViewTo(Vector3 position)
	{
		setCameraViewTo(position, imm: true);
	}

	public static void setCameraViewTo(Vector3 position, bool imm)
	{
		Vector3 position2 = mainCameraObject.position;
		position2.x = position.x;
		position2.z = position.z;
		mainCameraMovement.cameraPath.setPosition(mainCameraObject, position2, imm);
	}

	public static void showPauseScreen()
	{
		(((GrayscaleSaturationEffect)CameraEffect.current.GetComponent(typeof(GrayscaleSaturationEffect))) as GrayscaleSaturationEffect).saturation = 0f;
	}

	public static void restoreView()
	{
		uiCamera.cullingMask = savedCullingMask;
		uiCamera.enabled = savedUIEnabled;
		mainCameraMovement.controlActive = savedControlActive;
	}

	public static void restoreViewAuto()
	{
		if (lastView == "fullVideoView")
		{
			if (!InGameSubmenu.submenu.isShown())
			{
				normalView();
			}
			else
			{
				restoreView();
			}
		}
		else
		{
			uiCamera.cullingMask = savedCullingMaskGameMenu;
			mainCameraMovement.controlActive = savedControlActiveGameMenu;
		}
	}

	public static void saveView()
	{
		savedCullingMask = uiCamera.cullingMask;
		savedUIEnabled = uiCamera.enabled;
		savedControlActive = mainCameraMovement.controlActive;
	}

	public static void gameMenuView()
	{
		if (!(uiCamera == null))
		{
			string text = "gameMenuView";
			if (lastView != text)
			{
				saveView();
			}
			lastView = text;
			savedCullingMaskGameMenu = uiCamera.cullingMask;
			savedControlActiveGameMenu = mainCameraMovement.controlActive;
			uiCamera.cullingMask = uiCameraCullingMaskGameMenu;
			uiCamera.enabled = true;
		}
	}

	public static void videoBuildingView()
	{
		uiCamera.cullingMask = uiCameraCullingMaskBuilding;
		uiCamera.enabled = true;
		mainCameraMovement.controlActive = false;
		string text = "videoBuildingView";
		if (lastView != text)
		{
			saveView();
		}
		lastView = text;
	}

	public static void fullVideoView()
	{
		string text = "fullVideoView";
		if (lastView != text)
		{
			saveView();
		}
		lastView = text;
		uiCamera.cullingMask = default(LayerMask);
		uiCamera.enabled = true;
		mainCameraMovement.controlActive = false;
	}

	public static void videoView()
	{
		uiCamera.cullingMask = uiCameraCullingMaskGameMenu;
		uiCamera.enabled = true;
		mainCameraMovement.controlActive = false;
		string text = "videoView";
		if (lastView != text)
		{
			saveView();
		}
		lastView = text;
	}

	public static void normalView()
	{
		if (!(uiCamera == null))
		{
			uiCamera.cullingMask = uiCameraCullingMask;
			uiCamera.enabled = true;
			mainCameraMovement.controlActive = true;
			string text = "normalView";
			if (lastView != text)
			{
				saveView();
			}
			lastView = text;
		}
	}

	public static void playGame()
	{
		playGame(inMultiplayer: false);
		SFXPlayer.PlayLast();
	}

	public static void playGame(bool inMultiplayer)
	{
		if (!NetworkSolutionView.onlineMode || inMultiplayer)
		{
			if ((bool)mainCameraMovement)
			{
				mainCameraMovement.controlActive = true;
			}
			Time.timeScale = currentGameSpeed;
		}
	}

	public static void pauseGame()
	{
		pauseGame(cameraStop: false, inMultiplayer: false);
		SFXPlayer.PlayMusic(SFXPlayer.instance.onPause, save: false);
	}

	public static void pauseGame(bool cameraStop, bool inMultiplayer)
	{
		if (!NetworkSolutionView.onlineMode || inMultiplayer)
		{
			if (cameraStop && (bool)mainCameraMovement)
			{
				mainCameraMovement.controlActive = false;
			}
			if (inMultiplayer)
			{
				Time.timeScale = 1f;
			}
			else
			{
				Time.timeScale = 0f;
			}
		}
	}

	public static void resetSpeed()
	{
		currentGameSpeedUp = false;
		currentGameSpeed = 1f;
		Time.timeScale = currentGameSpeed;
		applySpeedUI();
	}

	public static void toggleSpeed()
	{
		currentGameSpeedUp = !currentGameSpeedUp;
		if (currentGameSpeedUp)
		{
			currentGameSpeed = 2f;
		}
		else
		{
			currentGameSpeed = 1f;
		}
		Time.timeScale = currentGameSpeed;
		applySpeedUI();
	}

	public static void applySpeedUI()
	{
		if (speedUI == null)
		{
			speedUI = GameObject.FindWithTag("MenuSpeed");
		}
		if (speedUI != null)
		{
			UISprite uISprite = ((UISprite)speedUI.GetComponent(typeof(UISprite))) as UISprite;
			if (uISprite != null)
			{
				uISprite.spriteName = (currentGameSpeedUp ? "x2" : "x1");
			}
		}
	}

	public static void restartCurrentLevel()
	{
		PlayerPrefsExt.SetInt("Level", PlayerPrefsExt.GetInt("LastLevel", 0));
		Application.LoadLevel("loader");
	}

	public static void openMainMenu()
	{
		Transition.@event = new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(openMainMenuYield));
		Transition.play(TransitionStyle.Fade, 1f, autoDestruct: true);
	}

	public static void openMainMenuYield()
	{
		LoadMenu.startMenu();
	}

	public static void payForMultiplayer()
	{
		int intSecure = PlayerPrefsExt.GetIntSecure("Multiplayer.cost", 0);
		if (intSecure > 0)
		{
			Service.user.properties.subValue("ResourcesGold", intSecure);
			Service.RegisterUser(_0024adaptor_0024__VillageMain_upgradeVillage_0024callable8_0024755_69___0024Action_00242.Adapt(MainLoader.updateUserResources));
			PlayerInfo.spentResources(new PlayerResources(0, 0, intSecure, 0, 0));
		}
	}

	public static void awardMultiplayer()
	{
		int intSecure = PlayerPrefsExt.GetIntSecure("Multiplayer.awardCost", 0);
		int intSecure2 = PlayerPrefsExt.GetIntSecure("Multiplayer.awardExp", 0);
		PlayerPrefsExt.SetIntSecure("CurrentLevel.gained.gems", intSecure2);
		PlayerPrefsExt.SetIntSecure("CurrentLevel.gained.gold", intSecure);
		Service.user.properties.addValue("ResourcesGold", intSecure);
		Service.user.properties.addValue("ResourcesGems", intSecure2);
		Service.RegisterUser(_0024adaptor_0024__VillageMain_upgradeVillage_0024callable8_0024755_69___0024Action_00242.Adapt(MainLoader.updateUserResources));
		PlayerPrefsExt.SetIntSecure("Multiplayer.awardCost.global", PlayerPrefsExt.GetIntSecure("Multiplayer.awardCost.global", 0) + PlayerPrefsExt.GetIntSecure("Multiplayer.awardCost", 0));
		if (GameCenter.isPlayerAuthenticated())
		{
			GameCenter.reportScore(PlayerPrefsExt.GetIntSecure("Multiplayer.awardCost.global", 0), "fww.lb.nuts");
		}
		PlayerPrefsExt.SetIntSecure("Multiplayer.awardCost", 0);
		PlayerPrefsExt.SetIntSecure("Multiplayer.awardExp", 0);
	}

	public static bool isGameEnds()
	{
		return gameEnds;
	}

	private static void OnLevelEnd()
	{
		gameEnds = true;
		resetSpeed();
		pauseCamera();
		uiCamera.enabled = true;
		if (CameraEffect.current != null)
		{
			CameraEffect.current.StartCoroutine(CameraEffect.current.play(CameraEffectList.SmoothGrayscale, 0.5f, 1f, 0f));
		}
		if (!NetworkSolutionView.onlineMode && !NetworkSolutionView.skirmishMode)
		{
			pauseGame(cameraStop: true, inMultiplayer: true);
			Achievements.OnLevelEnd(PlayerPrefsExt.GetInt("LastLevel", 0));
		}
		else
		{
			pauseGame(cameraStop: true, inMultiplayer: true);
		}
		Skills.OnLevelEnd();
	}

	public static void defeat()
	{
		if (gameEnds)
		{
			return;
		}
		GlobalEvents.OnLevelDefeat();
		OnLevelEnd();
		if (!NetworkSolutionView.onlineMode && !NetworkSolutionView.skirmishMode)
		{
			Achievements.OnLevelDefeat(PlayerPrefsExt.GetInt("LastLevel", 0));
		}
		else
		{
			if (NetworkSolutionView.skirmishMode)
			{
				Service.instance.updateWin(InstanceExtension.bot.id, Service.user.id, botwon: true, userwon: false, gameEnds: true);
			}
			else
			{
				Service.instance.updateWin(0u, Service.user.id, botwon: false, userwon: false, gameEnds: true);
			}
			Analytics.logEvent("Multiplayer", new Hash
			{
				{
					"Type",
					(PlayerPrefsExt.GetInt("Multiplayer.awardCost", 0) <= 0) ? "Free" : "Payed"
				},
				{
					"Level",
					"Level: " + PlayerPrefsExt.GetInt("Multiplayer.awardCost", 0)
				},
				{
					"Type and Level",
					"Type: " + ((PlayerPrefsExt.GetInt("Multiplayer.awardCost", 0) <= 0) ? "Free" : "Payed") + "; Level: " + PlayerPrefsExt.GetInt("Multiplayer.awardCost", 0)
				}
			});
			PlayerPrefsExt.SetInt("Multiplayer.defeat", PlayerPrefsExt.GetInt("Multiplayer.defeat", 0) + 1);
			if (GameCenter.isPlayerAuthenticated())
			{
				GameCenter.reportScore(PlayerPrefsExt.GetInt("Multiplayer.defeat", 0), "fww.lb.exp");
			}
		}
		QuoteItem quote = Quotes.getQuote();
		quote.publish();
		Window window = Windows.createWindow(Windows.Type.Defeat, new FwwBooCallable(new __Windows_createWindow_0024callable0_002456_50__(OnWindowEvent)));
		window.lockBackground();
		window.setBackgroundInactive();
		window.show();
		NetworkSolutionView.onlineMode = false;
		NetworkSolutionView.skirmishMode = false;
	}

	public static void win()
	{
		if (gameEnds)
		{
			return;
		}
		OnLevelEnd();
		if (NetworkSolutionView.onlineMode || NetworkSolutionView.skirmishMode)
		{
			Analytics.logEvent("Multiplayer", new Hash
			{
				{
					"Type",
					(PlayerPrefsExt.GetInt("Multiplayer.awardCost", 0) <= 0) ? "Free" : "Payed"
				},
				{
					"Level",
					"Level: " + PlayerPrefsExt.GetInt("Multiplayer.awardCost", 0)
				},
				{
					"Type and Level",
					"Type: " + ((PlayerPrefsExt.GetInt("Multiplayer.awardCost", 0) <= 0) ? "Free" : "Payed") + "; Level: " + PlayerPrefsExt.GetInt("Multiplayer.awardCost", 0)
				}
			});
			awardMultiplayer();
			if (NetworkSolutionView.skirmishMode)
			{
				Service.instance.updateWin(InstanceExtension.bot.id, Service.user.id, botwon: false, userwon: true, gameEnds: true);
			}
			else
			{
				Service.instance.updateWin(0u, Service.user.id, botwon: false, userwon: true, gameEnds: true);
			}
			PlayerPrefsExt.SetInt("Multiplayer.win", PlayerPrefsExt.GetInt("Multiplayer.win", 0) + 1);
			if (GameCenter.isPlayerAuthenticated())
			{
				GameCenter.reportScore(PlayerPrefsExt.GetInt("Multiplayer.win", 0), "fww.lb.new.mpwin");
			}
		}
		else
		{
			PlayerPrefsExt.SetInt("MenuTutorial1", 0);
			if (PlayerPrefsExt.GetInt("LastLevel", 0) == 1 && PlayerPrefsExt.GetInt("Level1Completed", 0) == 0)
			{
				PlayerPrefsExt.SetInt("MenuTutorial1", 1);
			}
			if (PlayerPrefsExt.GetInt("LastLevel", 0) == 2 && PlayerPrefsExt.GetInt("Level2Completed", 0) == 0)
			{
				PlayerPrefsExt.SetInt("MenuTutorial6", 0);
				PlayerPrefsExt.SetInt("MenuTutorial6-1", 1);
			}
			if (PlayerPrefsExt.GetInt("LastLevel", 0) == 3 && PlayerPrefsExt.GetInt("Level3Completed", 0) == 0)
			{
				PlayerPrefsExt.SetInt("MenuTutorial9", 0);
			}
			MenuPoints.setLevelCompleted(PlayerPrefsExt.GetInt("LastLevel", 0));
			GlobalEvents.OnLevelWin();
			Skills.OnLevelWin();
			Achievements.OnLevelWin(PlayerPrefsExt.GetInt("LastLevel", 0));
		}
		QuoteItem quote = Quotes.getQuote();
		quote.publish();
		Window window = Windows.createWindow(Windows.Type.Win, new FwwBooCallable(new __Windows_createWindow_0024callable0_002456_50__(OnWindowEvent)));
		window.lockBackground();
		window.setBackgroundInactive();
		window.show();
		NetworkSolutionView.onlineMode = false;
		NetworkSolutionView.skirmishMode = false;
	}

	public static void OnWindowEvent(Window window, string buttonName)
	{
		GlobalEvents.OnLevelEnd();
		playGame();
		if (GameCenter.isPlayerAuthenticated())
		{
			GameCenter.reportScore(PlayerPrefsExt.GetInt("ResourcesGems", 0), "fww.lb.new.exp");
			GameCenter.reportScore(PlayerPrefsExt.GetInt("ResourcesGold", 0), "fww.lb.new.nuts");
			GameCenter.reportScore(PlayerPrefsExt.GetInt("CurrentGameTimer", 0), "fww.lb.time");
		}
		if (buttonName == "menu")
		{
			if (PlayerPrefsExt.GetInt("LastLevel", 0) == 2)
			{
				PlayerPrefsExt.SetInt("MenuTutorial6", 0);
			}
			PlayerPrefsExt.SetInt("LastLevel", 0);
			openMainMenu();
		}
		if (buttonName == "repeat")
		{
			restartCurrentLevel();
		}
	}

	public static Color32 getSwitcherLineStartColor()
	{
		return _switcherLineStartColor;
	}

	public static Color32 getSwitcherLineEndColor()
	{
		return _switcherLineEndColor;
	}

	public static CameraMovement getMainCamera()
	{
		return mainCameraMovement;
	}

	public static void pauseCamera()
	{
		if ((bool)mainCameraMovement)
		{
			mainCameraMovement.controlActive = false;
		}
	}

	public static void playCamera()
	{
		if ((bool)mainCameraMovement)
		{
			mainCameraMovement.controlActive = true;
		}
	}

	public static bool drawLine(Vector3 point)
	{
		int result;
		if (!lineRenderer)
		{
			result = 0;
		}
		else
		{
			lineRenderer.SetVertexCount(lengthOfLineRenderer + 1);
			lineRenderer.SetPosition(lengthOfLineRenderer, point);
			lengthOfLineRenderer++;
			result = 1;
		}
		return (byte)result != 0;
	}

	public static float getCatchZoneSize()
	{
		return catchZoneSize;
	}

	public static float getCatchZonePointSize()
	{
		return catchZonePointSize;
	}

	private void putLayers()
	{
		unitLayerBitMask = _unitLayerBitMask;
		unitsLayerBitMask = _unitsLayerBitMask;
		unitLayer = LayerMask.NameToLayer(_unitLayer);
		buildingLayerBitMask = 1 << LayerMask.NameToLayer("Building");
		buildingLayer = LayerMask.NameToLayer("Building");
		pathLayerBitMask = 1 << LayerMask.NameToLayer("PathPoint");
		pathLayer = LayerMask.NameToLayer("PathPoint");
		terrainLayerBitMask = 1 << LayerMask.NameToLayer("Terrain");
		terrainLayer = LayerMask.NameToLayer("Terrain");
		terrainObjectsLayerBitMask = 1 << LayerMask.NameToLayer("TerrainObjects");
		terrainObjectsLayer = LayerMask.NameToLayer("TerrainObjects");
		terrainDragLayerBitMask = 1 << LayerMask.NameToLayer("TerrainDrag");
		terrainDragLayer = LayerMask.NameToLayer("TerrainDrag");
		terrainPointLayerBitMask = 1 << LayerMask.NameToLayer("TerrainPoint");
		terrainPointLayer = LayerMask.NameToLayer("TerrainPoint");
		trebuchetPlaceLayerBitMask = 1 << LayerMask.NameToLayer("TrebuchetPlace");
		trebuchetPlaceLayer = LayerMask.NameToLayer("TrebuchetPlace");
		workerTreeLayerBitMask = 1 << LayerMask.NameToLayer("WorkerTree");
		workerTreeLayer = LayerMask.NameToLayer("WorkerTree");
		uiCameraCullingMaskGameMenu = _uiCameraCullingMaskGameMenu;
		uiCameraCullingMaskBuilding = _uiCameraCullingMaskBuilding;
		uiCameraCullingMask = _uiCameraCullingMask;
	}

	public static void initialize()
	{
		(((App)UnityEngine.Object.FindObjectOfType(typeof(App))) as App).OnFirstLoad();
	}

	public static void InitPanels()
	{
		GameObject gameObject = null;
		gameObject = GameObject.FindWithTag("MinimapLineBarsPanel");
		if (gameObject != null)
		{
			barsPanel = gameObject.transform;
		}
		gameObject = GameObject.FindWithTag("MinimapLineBarsPanel3D");
		if (gameObject != null)
		{
			barsPanel3D = gameObject.transform;
		}
		gameObject = GameObject.FindWithTag("TrebuchetPlace");
		if (gameObject != null)
		{
			trebuchetPlace = gameObject.transform;
		}
		gameObject = GameObject.FindWithTag("UnitsPanel");
		if (gameObject != null)
		{
			unitsPanel = gameObject.transform;
		}
		gameObject = GameObject.FindWithTag("TowersPanel");
		if (gameObject != null)
		{
			towersPanel = gameObject.transform;
		}
		gameObject = GameObject.Find("/LevelPath/Switchers");
		if (gameObject != null)
		{
			switchersPanel = gameObject.transform;
		}
		gameObject = null;
	}

	public virtual void OnFirstLoad()
	{
		unitsList = new System.Collections.Generic.List<UnitCommon>();
		gameEnds = false;
		inGame = true;
		putLayers();
		mainCamera = (GameObject.FindWithTag("MainCamera") as GameObject).camera;
		GameObject gameObject = GameObject.FindWithTag("UICamera");
		if (gameObject != null)
		{
			uiCamera = gameObject.camera;
		}
		_switcherLineStartColor = switcherLineStartColor;
		_switcherLineEndColor = switcherLineEndColor;
		CameraMovement cameraMovement = ((CameraMovement)UnityEngine.Object.FindObjectOfType(typeof(CameraMovement))) as CameraMovement;
		if (cameraMovement != null)
		{
			mainCameraObject = cameraMovement.transform;
			mainCameraMovement = cameraMovement;
			gamePoint = mainCameraObject.position.y;
		}
		normalView();
	}

	public static bool isMiss(int agility)
	{
		return UnityEngine.Random.Range(1, 10 * agility) == 1;
	}

	public static float getHitDamage(int level, float damage)
	{
		return damage * ((float)level / levelFactor);
	}

	public static int getTerrainPointLayer(bool bitMask)
	{
		return (!bitMask) ? terrainPointLayer : getTerrainPointLayer();
	}

	public static int getTerrainPointLayer()
	{
		return terrainPointLayerBitMask;
	}

	public static int getTerrainObjectsLayer(bool bitMask)
	{
		return (!bitMask) ? terrainObjectsLayer : getTerrainObjectsLayer();
	}

	public static int getTerrainObjectsLayer()
	{
		return terrainObjectsLayerBitMask;
	}

	public static int getTerrainLayer(bool bitMask)
	{
		return (!bitMask) ? terrainLayer : getTerrainLayer();
	}

	public static int getTerrainLayer()
	{
		return terrainLayerBitMask;
	}

	public static int getTerrainDragLayer(bool bitMask)
	{
		return (!bitMask) ? terrainDragLayer : getTerrainDragLayer();
	}

	public static int getTerrainDragLayer()
	{
		return terrainDragLayerBitMask;
	}

	public static int getPathLayer(bool bitMask)
	{
		return (!bitMask) ? pathLayer : getPathLayer();
	}

	public static int getPathLayer()
	{
		return pathLayerBitMask;
	}

	public static int getUnitsLayer(bool bitMask)
	{
		return (!bitMask) ? unitsLayer : getUnitsLayer();
	}

	public static int getUnitsLayer()
	{
		return unitsLayerBitMask;
	}

	public static int getUnitLayer(bool bitMask)
	{
		return (!bitMask) ? unitLayer : getUnitLayer();
	}

	public static int getUnitLayer()
	{
		return unitLayerBitMask;
	}

	public static int getBuildingLayer(bool bitMask)
	{
		return (!bitMask) ? buildingLayer : getBuildingLayer();
	}

	public static int getBuildingLayer()
	{
		return buildingLayerBitMask;
	}

	public static int getTrebuchetPlaceLayer(bool bitMask)
	{
		return (!bitMask) ? trebuchetPlaceLayer : getTrebuchetPlaceLayer();
	}

	public static int getTrebuchetPlaceLayer()
	{
		return trebuchetPlaceLayerBitMask;
	}

	public static int getEnvironmentLayers()
	{
		return instance.environmentLayers;
	}

	public static int getWorkerTreeLayer(bool bitMask)
	{
		return (!bitMask) ? workerTreeLayer : getWorkerTreeLayer();
	}

	public static int getWorkerTreeLayer()
	{
		return workerTreeLayerBitMask;
	}

	public static bool isMine(int pid)
	{
		return (playerId == pid) ? true : false;
	}

	public static int getPlayerId()
	{
		return playerId;
	}

	public static bool isMe(int playerId)
	{
		return App.playerId == playerId;
	}
}
