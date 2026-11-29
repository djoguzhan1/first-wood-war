using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using CompilerGenerated;
using MEService;
using UnityEngine;

[Serializable]
public class MainLoader : NS
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024onPlayerTimeRPCBack_00242196 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal MainLoader _0024self__00242197;

			public _0024(MainLoader self_)
			{
				_0024self__00242197 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024self__00242197.ping = (Time.time - _0024self__00242197.localTime) / 2f;
					NetworkSolutionMain.ping = _0024self__00242197.ping;
					if (NetworkSolutionView.onlineMode)
					{
						result = (Yield(2, new WaitForSeconds(10f)) ? 1 : 0);
						break;
					}
					goto IL_0075;
				case 2:
					_0024self__00242197.sendStatusTime();
					goto IL_0075;
				case 1:
					{
						result = 0;
						break;
					}
					IL_0075:
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal MainLoader _0024self__00242198;

		public _0024onPlayerTimeRPCBack_00242196(MainLoader self_)
		{
			_0024self__00242198 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024self__00242198);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024OnPlayersReady_00242199 : GenericGenerator<WaitForSeconds>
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
					GlobalEvents.OnLevelStart(PlayerPrefsExt.GetInt("LastLevel", 0));
					result = (Yield(2, new WaitForSeconds(2f)) ? 1 : 0);
					break;
				case 2:
					Loader.hideLevelLoader();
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
	internal sealed class _0024LoadConfigYield_00242200 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal AsyncOperation _0024async_00242201;

			internal GameObject _0024go_00242202;

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024async_00242201 = Application.LoadLevelAsync("config");
					goto case 2;
				case 2:
					result = ((_0024async_00242201.isDone ? YieldDefault(3) : YieldDefault(2)) ? 1 : 0);
					break;
				case 3:
					result = (YieldDefault(4) ? 1 : 0);
					break;
				case 4:
					_0024go_00242202 = GameObject.Find("/UnitsList") as GameObject;
					if (_0024go_00242202 != null)
					{
						GlobalUnitList.unitDataConfig = ((UnitDataMain)_0024go_00242202.GetComponent(typeof(UnitDataMain))) as UnitDataMain;
					}
					Service.Init();
					Analytics.Initialize(Keys.flurryKey);
					PlayerPrefs.SetInt("LoadCounterGlobal", PlayerPrefs.GetInt("LoadCounterGlobal", 0) + 1);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		public override IEnumerator<object> GetEnumerator()
		{
			//yield-return decompiler failed: Method not found
			return new _0024();
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024startLoading_00242203 : GenericGenerator<YieldInstruction>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<YieldInstruction>, IEnumerator
		{
			internal string _0024lang_00242204;

			internal Window _0024win_00242205;

			internal LocalizationChange _0024lChange_00242206;

			internal int _0024_0024828_00242207;

			internal Component[] _0024_0024829_00242208;

			internal int _0024_0024830_00242209;

			internal MainLoader _0024self__00242210;

			public _0024(MainLoader self_)
			{
				_0024self__00242210 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (Yield(2, _0024self__00242210.StartCoroutine_Auto(_0024self__00242210.loadIntro())) ? 1 : 0);
					break;
				case 2:
					result = (Yield(3, new WaitForSeconds(0.5f)) ? 1 : 0);
					break;
				case 3:
					Server.Reset(((Server)_0024self__00242210.GetComponent(typeof(Server))) as Server);
					_0024lang_00242204 = PlayerPrefs.GetString("LastLanguage", string.Empty);
					if (PlayerPrefs.GetInt("LoadCounterGlobal", 0) == 1 || _0024lang_00242204 == string.Empty)
					{
						Localization.instance.currentLanguage = "English";
						Localization.instance.currentLanguagePostfix = string.Empty;
						_0024win_00242205 = Windows.createWindow(Windows.Type.Language, new object[0]);
						_0024win_00242205.lockBackground();
						_0024win_00242205.setBackgroundInactive();
						_0024_0024828_00242207 = 0;
						_0024_0024829_00242208 = _0024win_00242205.GetComponentsInChildren(typeof(LocalizationChange), includeInactive: true);
						for (_0024_0024830_00242209 = _0024_0024829_00242208.Length; _0024_0024828_00242207 < _0024_0024830_00242209; _0024_0024828_00242207++)
						{
							((LocalizationChange)_0024_0024829_00242208[_0024_0024828_00242207]).alwaysEnabled = true;
							((LocalizationChange)_0024_0024829_00242208[_0024_0024828_00242207]).OnEnable();
						}
						_0024win_00242205.OnHide = new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(_0024self__00242210.languageChoosed));
						_0024win_00242205.show();
					}
					else
					{
						_0024self__00242210.languageChoosed();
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

		internal MainLoader _0024self__00242211;

		public _0024startLoading_00242203(MainLoader self_)
		{
			_0024self__00242211 = self_;
		}

		public override IEnumerator<YieldInstruction> GetEnumerator()
		{
			return new _0024(_0024self__00242211);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024_restartGame_00242212 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal MainLoader _0024self__00242213;

			public _0024(MainLoader self_)
			{
				_0024self__00242213 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					Time.timeScale = 1f;
					(((Loader)_0024self__00242213.GetComponent(typeof(Loader))) as Loader).init();
					Loader.showStaticLoader();
					result = (Yield(2, new WaitForSeconds(1f)) ? 1 : 0);
					break;
				case 2:
					Loader.setProgressSteps(6);
					_0024self__00242213.onGameCenterAuth(null, "LoadGameSlot");
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal MainLoader _0024self__00242214;

		public _0024_restartGame_00242212(MainLoader self_)
		{
			_0024self__00242214 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024self__00242214);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024onStartWindowEvent_00242215 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal Window _0024window_00242216;

			internal string _0024buttonName_00242217;

			internal MainLoader _0024self__00242218;

			public _0024(Window window, string buttonName, MainLoader self_)
			{
				_0024window_00242216 = window;
				_0024buttonName_00242217 = buttonName;
				_0024self__00242218 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					Time.timeScale = 1f;
					(((Loader)_0024self__00242218.GetComponent(typeof(Loader))) as Loader).init();
					Loader.showStaticLoader();
					result = (Yield(2, new WaitForSeconds(1f)) ? 1 : 0);
					break;
				case 2:
					Loader.setProgressSteps(6);
					_0024self__00242218.gcPreAuth(_0024window_00242216, _0024buttonName_00242217);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal Window _0024window_00242219;

		internal string _0024buttonName_00242220;

		internal MainLoader _0024self__00242221;

		public _0024onStartWindowEvent_00242215(Window window, string buttonName, MainLoader self_)
		{
			_0024window_00242219 = window;
			_0024buttonName_00242220 = buttonName;
			_0024self__00242221 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024window_00242219, _0024buttonName_00242220, _0024self__00242221);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024loadIntro_00242222 : GenericGenerator<AsyncOperation>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<AsyncOperation>, IEnumerator
		{
			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					Garbage.PreloadScene();
					result = (Yield(2, Application.LoadLevelAsync("fww")) ? 1 : 0);
					break;
				case 2:
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		public override IEnumerator<AsyncOperation> GetEnumerator()
		{
			//yield-return decompiler failed: Method not found
			return new _0024();
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024loadMenu_00242223 : GenericGenerator<YieldInstruction>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<YieldInstruction>, IEnumerator
		{
			internal MainLoader _0024self__00242224;

			public _0024(MainLoader self_)
			{
				_0024self__00242224 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (Yield(2, new WaitForSeconds(1f)) ? 1 : 0);
					break;
				case 2:
					result = (Yield(3, _0024self__00242224.StartCoroutine_Auto(LoadMenu.instance.startMenuStaticYield())) ? 1 : 0);
					break;
				case 3:
					result = (Yield(4, new WaitForSeconds(1f)) ? 1 : 0);
					break;
				case 4:
					_0024self__00242224.tutorialLock.setHeader(Localization.instance.Get("Tutorial.lock.header"));
					_0024self__00242224.tutorialLock.setText(Localization.instance.Get("Tutorial.lock.text"));
					if (Application.platform == RuntimePlatform.Android)
					{
						AndroidJNI.AttachCurrentThread();
					}
					TapjoyPlugin.RequestTapjoyConnect(Keys.tapJoyId, Keys.tapJoyKey);
					result = (Yield(5, new WaitForSeconds(3f)) ? 1 : 0);
					break;
				case 5:
					PlayerPrefs.Save();
					Loader.addProgressValue();
					EtceteraExt.HideIndicator();
					Loader.hideStaticLoader();
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal MainLoader _0024self__00242225;

		public _0024loadMenu_00242223(MainLoader self_)
		{
			_0024self__00242225 = self_;
		}

		public override IEnumerator<YieldInstruction> GetEnumerator()
		{
			return new _0024(_0024self__00242225);
		}
	}

	[NonSerialized]
	public static bool started;

	[NonSerialized]
	private static MainLoader _mainLoader;

	private int savedTJValue;

	private float ping;

	private float localTime;

	private Window tutorialLock;

	public GameObject loaderBack;

	private bool gameCenterPassed;

	private Window iphone4warning;

	private int lastJailNutsValue;

	private int lastJailExpValue;

	private float currentMinute;

	private float currentSecond;

	private float minute;

	private float second;

	public MainLoader()
	{
		minute = 60f;
		second = 1f;
	}

	public virtual void OnEnable()
	{
		EtceteraAndroidManager.alertButtonClickedEvent += alertButtonClickedEvent;
		EtceteraAndroidManager.alertCancelledEvent += alertCancelledEvent;
		TapjoyPlugin.connectCallSucceeded += tapjoyConnectSuccess;
		TapjoyPlugin.getTapPointsSucceeded += getTapPointsSucceeded;
		TapjoyPlugin.spendTapPointsSucceeded += spendTapPointsSucceeded;
		TapjoyPlugin.tapPointsEarned += tapPointsEarned;
		Binding.OnRegisterCompleted += OnRegisterCompleted;
		Binding.OnServiceInited += OnServiceInited;
	}

	public virtual void OnDisable()
	{
		EtceteraAndroidManager.alertButtonClickedEvent -= alertButtonClickedEvent;
		EtceteraAndroidManager.alertCancelledEvent -= alertCancelledEvent;
		TapjoyPlugin.connectCallSucceeded -= tapjoyConnectSuccess;
		TapjoyPlugin.getTapPointsSucceeded -= getTapPointsSucceeded;
		TapjoyPlugin.spendTapPointsSucceeded -= spendTapPointsSucceeded;
		TapjoyPlugin.tapPointsEarned -= tapPointsEarned;
		Binding.OnRegisterCompleted -= OnRegisterCompleted;
		Binding.OnServiceInited -= OnServiceInited;
	}

	private void OnRegisterCompleted(MEService.WWW.ResponseState state, User user)
	{
		if (state == MEService.WWW.ResponseState.Success || state == MEService.WWW.ResponseState.OfflineMode)
		{
			Trebuchet.onRegisterUser(state, user);
			updateUserResources();
			if (App.inGame)
			{
				return;
			}
			updateUserLevelsProgress();
			Skills.onRegisterUser(state, user);
			UpgradesPlatformUnit.onRegisterUser(state, user);
			if (user.dataSent)
			{
				PlayerPrefs.SetInt("SlotsCount", Service.user.slots.count);
			}
		}
		if (!started)
		{
			afterInit();
		}
	}

	private void updateUserLevelsProgress()
	{
		int num = 0;
		for (int i = 0; i < 35; i++)
		{
			num = i + 1;
			PlayerPrefsExt.SetInt("Level" + num + "Completed", (int)Service.user.properties.getValue("Level" + num + "Completed"), PlayerPrefsExt.SetType.SaveCache);
			PlayerPrefsExt.SetInt("Level" + num + "Wins0", (int)Service.user.properties.getValue("Level" + num + "Wins0"), PlayerPrefsExt.SetType.SaveCache);
			PlayerPrefsExt.SetInt("Level" + num + "Wins1", (int)Service.user.properties.getValue("Level" + num + "Wins1"), PlayerPrefsExt.SetType.SaveCache);
			PlayerPrefsExt.SetInt("Level" + num + "Wins2", (int)Service.user.properties.getValue("Level" + num + "Wins2"), PlayerPrefsExt.SetType.SaveCache);
		}
		if (PlayerPrefsExt.GetInt("Level1Completed", 0) == 1 || PlayerPrefsExt.GetInt("Level2Completed", 0) == 1 || PlayerPrefsExt.GetInt("Level3Completed", 0) == 1)
		{
			PlayerPrefsExt.SetInt("NewGame", 0);
		}
		MenuPoints.updatePoints();
		GlobalEvents.OnSetKey();
	}

	public static void updateUserResources()
	{
		if ((long)(int)Service.user.slotId == PlayerPrefsExt.GetInt("SaveLoad.currentSlot", 0, PlayerPrefsExt.SlotType.LoadWithoutSlot))
		{
			PlayerPrefsExt.SetInt("PlayerLevelPoints", (int)Service.user.properties.getValue("PlayerLevelPoints"), PlayerPrefsExt.SetType.SaveCache);
			PlayerInfo.resources.gold = (int)Service.user.properties.getValue("ResourcesGold");
			PlayerInfo.resources.gems = (int)Service.user.properties.getValue("ResourcesGems");
			PlayerInfo.resources.update();
			PlayerPrefsExt.SetInt("ResourcesGold", PlayerInfo.resources.gold);
			PlayerPrefsExt.SetInt("ResourcesGems", PlayerInfo.resources.gems);
			PlayerInfo.checkLevel();
		}
	}

	private void OnServiceInited(MEService.WWW.ResponseState state, User user)
	{
		if (!user.dataSent && state == MEService.WWW.ResponseState.Success)
		{
			int value = PlayerPrefsExt.GetInt("SaveLoad.currentSlot", 0, PlayerPrefsExt.SlotType.LoadWithoutSlot);
			int num = PlayerPrefsExt.GetInt("SlotsCount", 0, PlayerPrefsExt.SlotType.LoadWithoutSlot);
			if (num == 0)
			{
				num = 1;
			}
			for (int i = 0; i < num; i++)
			{
				PlayerPrefsExt.SetInt("SaveLoad.currentSlot", i, PlayerPrefsExt.SetType.SaveGlobalAndSendEvent, PlayerPrefsExt.SlotType.SaveWithoutSlot);
				Service.SetInitValue("ResourcesGold", (uint)i, PlayerPrefsExt.GetInt("ResourcesGold", 0));
				Service.SetInitValue("ResourcesGems", (uint)i, PlayerPrefsExt.GetInt("ResourcesGems", 0));
				Service.SetInitValue("PlayerLevel", (uint)i, PlayerPrefsExt.GetInt("PlayerLevel", 0));
				Service.SetInitValue("PlayerLevelPoints", (uint)i, PlayerPrefsExt.GetInt("PlayerLevelPoints", 0));
				Skills.onInitUser(i);
				Trebuchet.onInitUser(i);
				int num2 = 0;
				for (int j = 0; j < 35; j++)
				{
					num2 = j + 1;
					if (PlayerPrefsExt.GetInt("Level" + num2 + "Completed", 0) == 1)
					{
						Service.SetInitValue("Level" + num2 + "Completed", (uint)i, PlayerPrefsExt.GetInt("Level" + num2 + "Completed", 0));
						if (PlayerPrefsExt.GetInt("Level" + num2 + "Wins0", 0) != 0)
						{
							Service.SetInitValue("Level" + num2 + "Wins0", (uint)i, PlayerPrefsExt.GetInt("Level" + num2 + "Wins0", 0));
						}
						if (PlayerPrefsExt.GetInt("Level" + num2 + "Wins1", 0) != 0)
						{
							Service.SetInitValue("Level" + num2 + "Wins1", (uint)i, PlayerPrefsExt.GetInt("Level" + num2 + "Wins1", 0));
						}
						if (PlayerPrefsExt.GetInt("Level" + num2 + "Wins2", 0) != 0)
						{
							Service.SetInitValue("Level" + num2 + "Wins2", (uint)i, PlayerPrefsExt.GetInt("Level" + num2 + "Wins2", 0));
						}
					}
				}
				if (GlobalUnitList.unitDataConfig != null)
				{
					string[] allUnlockedKeys = GlobalUnitList.unitDataConfig.getAllUnlockedKeys();
					for (int k = 0; k < allUnlockedKeys.Length; k++)
					{
						Service.SetInitValue(allUnlockedKeys[k], (uint)i, 1.0);
					}
				}
			}
			PlayerPrefsExt.SetInt("SaveLoad.currentSlot", value, PlayerPrefsExt.SetType.SaveGlobalAndSendEvent, PlayerPrefsExt.SlotType.SaveWithoutSlot);
			Service.SendInit(OnRegisterCompleted);
		}
		else
		{
			OnRegisterCompleted(state, user);
		}
	}

	public virtual void spendTapPointsSucceeded(int points)
	{
		if (savedTJValue != 0)
		{
			Window window = Windows.createWindow(Windows.Type.EarnedNuts, new object[0]);
			window.lockBackground();
			window.setBackgroundInactive();
			window.setHeader(Localization.instance.Get("Win24").Replace("##", savedTJValue.ToString()));
			window.setText(Localization.instance.Get("HeroFreeNuts5.1").Replace("##", savedTJValue.ToString()));
			window.OnHide = new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(earnNuts));
			window.show();
		}
	}

	private void earnNuts()
	{
		PlayerResources playerResources = new PlayerResources();
		playerResources.defaultGold = savedTJValue;
		PlayerInfo.addResources(playerResources);
		Service.user.properties.addValue("ResourcesGold", savedTJValue);
		Service.RegisterUser(_0024adaptor_0024__VillageMain_upgradeVillage_0024callable8_0024755_69___0024Action_00242.Adapt(updateUserResources));
		savedTJValue = 0;
	}

	public virtual void tapPointsEarned(int points)
	{
		TapjoyPlugin.GetTapPoints();
	}

	public virtual void tapjoyConnectSuccess()
	{
		TapjoyPlugin.GetTapPoints();
	}

	public virtual void getTapPointsSucceeded(int points)
	{
		savedTJValue = points;
		TapjoyPlugin.SpendTapPoints(savedTJValue);
	}

	public static void sendStatus(int playerId, SendStatus status)
	{
		if (NetworkSolutionView.onlineMode && !NetworkSolutionView.skirmishMode)
		{
			_mainLoader.sendStatusMain(playerId);
			_mainLoader.sendStatusTime();
		}
		else
		{
			_mainLoader.StartCoroutine(_mainLoader.OnPlayersReady());
		}
	}

	public virtual void sendStatusTime()
	{
		localTime = Time.time;
		NSView.RPC(this as MonoBehaviour, new __UnitMain_slow_0024callable10_00241109_61__(onPlayerTimeRPC).Method, NSTargets.Others, Time.time);
	}

	[RPC]
	public virtual void onPlayerTimeRPC(float time)
	{
		NSView.RPC(this as MonoBehaviour, new __MainLoader_onPlayerTimeRPC_0024callable17_0024269_61__(onPlayerTimeRPCBack).Method, NSTargets.Others, time);
	}

	[RPC]
	public virtual IEnumerator onPlayerTimeRPCBack(float time)
	{
		return new _0024onPlayerTimeRPCBack_00242196(this).GetEnumerator();
	}

	public virtual void sendStatusMain(int playerId)
	{
		NSView.RPC(this as MonoBehaviour, new __PathSwitcher_switchElement_0024callable3_0024536_61__(onPlayerReadyRPC).Method, NSTargets.All, playerId);
	}

	[RPC]
	public virtual void onPlayerReadyRPC(int playerId)
	{
		NS.PlayerReady(playerId, ping);
	}

	public virtual IEnumerator OnPlayersReady()
	{
		return new _0024OnPlayersReady_00242199().GetEnumerator();
	}

	public static void reset()
	{
		NetworkSolutionView.onlineMode = false;
		NS.Reset();
	}

	private void alertButtonClickedEvent(string button)
	{
		if (button == Localization.instance.Get("Quit.message.yes"))
		{
			Application.Quit();
		}
		if (!(button == Localization.instance.Get("Quit.message.no")))
		{
		}
	}

	private void alertCancelledEvent()
	{
	}

	public static void Quit()
	{
		EtceteraAndroid.showAlert(Localization.instance.Get("Quit.message.title"), Localization.instance.Get("Quit.message.text"), Localization.instance.Get("Quit.message.yes"), Localization.instance.Get("Quit.message.no"));
	}

	public virtual void OnApplicationQuit()
	{
		Analytics.Stop();
	}

	public virtual void Start()
	{
		UnityEngine.Object.DontDestroyOnLoad(gameObject);
		tutorialLock = Windows.createWindow(Windows.Type.MessageBoxTimed, new object[0]);
		UnityEngine.Object.DontDestroyOnLoad(tutorialLock.gameObject);
		Time.timeScale = 1f;
		_mainLoader = this;
		Application.targetFrameRate = 30;
		Application.runInBackground = true;
		started = false;
		LoadConfig();
	}

	private void LoadConfig()
	{
		StartCoroutine(LoadConfigYield());
	}

	private IEnumerator LoadConfigYield()
	{
		return new _0024LoadConfigYield_00242200().GetEnumerator();
	}

	private static void ChangeName(MEService.WWW.ResponseState rs, User user)
	{
		Service.user.username = user.username;
		PlayerPrefsExt.SetString("userName", string.Empty);
	}

	private static void afterInit()
	{
		if (string.IsNullOrEmpty(Service.user.username))
		{
			Service.SaveUserData(ChangeName, MEService.WWW.Method.SaveUserName);
		}
		started = true;
		_mainLoader.StartCoroutine(_mainLoader.startLoading());
	}

	private IEnumerator startLoading()
	{
		return new _0024startLoading_00242203(this).GetEnumerator();
	}

	private void languageChoosed()
	{
		if (PlayerPrefs.GetInt("SlotsCount", 0) == 0)
		{
			StartCoroutine_Auto(onStartWindowEvent(null, "LoadGameSlot"));
		}
		else
		{
			StartCoroutine_Auto(onStartWindowEvent(null, "LoadGameSlot"));
		}
	}

	private void playerAuthenticated(bool result)
	{
		if (result)
		{
			NetworkSolutionReference.multiplayerMode = MultiplayerMode.GameCenter;
		}
		gameCenterPassed = true;
	}

	public static void restartGame()
	{
		started = false;
		_mainLoader.StartCoroutine(_mainLoader._restartGame());
	}

	private IEnumerator _restartGame()
	{
		return new _0024_restartGame_00242212(this).GetEnumerator();
	}

	public static void StartWindowEvent(Window window, string buttonName)
	{
		_mainLoader.StartCoroutine(_mainLoader.onStartWindowEvent(window, buttonName));
	}

	private IEnumerator onStartWindowEvent(Window window, string buttonName)
	{
		return new _0024onStartWindowEvent_00242215(window, buttonName, this).GetEnumerator();
	}

	private void gcPreAuth(Window window, string buttonName)
	{
		NetworkSolutionReference.multiplayerMode = MultiplayerMode.NativeUnity;
		onGameCenterAuth(window, buttonName);
	}

	public static void ResetGameCenter()
	{
		GameCenter.reportScore(PlayerPrefsExt.GetInt("ResourcesGems", 0), "fww.lb.new.exp");
		GameCenter.reportScore(PlayerPrefsExt.GetInt("ResourcesGold", 0), "fww.lb.new.nuts");
		Achievements.RestoreToGameCenter();
	}

	private void onSlotCreated(MEService.WWW.ResponseState state, User.Slot slot)
	{
		Service.user.properties.setValue(MEService.Misc.GetSlotKey((uint)(Service.user.slots.count - 1), "PlayerLevel"), 0);
		string key = "SaveLoad.currentSlot." + (Service.user.slots.count - 1) + "PlayerLevel";
		PlayerPrefsExt.SetInt(key, 0, PlayerPrefsExt.SetType.SaveGlobalAndSendEvent, PlayerPrefsExt.SlotType.SaveWithoutSlot);
		PlayerPrefs.Save();
		if (state == MEService.WWW.ResponseState.Success)
		{
			PlayerPrefsExt.SetInt("CurrentGameTimer", 0);
			PlayerPrefsExt.SetInt("SaveLoad.currentSlot", Service.user.slots.count - 1, PlayerPrefsExt.SetType.SaveGlobalAndSendEvent, PlayerPrefsExt.SlotType.SaveWithoutSlot);
			PlayerPrefsExt.SetInt("SlotsCount", Service.user.slots.count, PlayerPrefsExt.SetType.SaveGlobalAndSendEvent, PlayerPrefsExt.SlotType.SaveWithoutSlot);
			PlayerPrefs.Save();
			onGameCenterAuth(null, "LoadGameSlot");
		}
		else if (Service.user.slots.count == 0)
		{
			onGameCenterAuth(null, "LoadGameSlot");
		}
		else
		{
			ShopMain.NeedInternet();
			onGameCenterAuth(null, "LoadGameSlot");
		}
	}

	private void onGameCenterAuth(Window window, string buttonName)
	{
		if (window != null)
		{
			window.hide();
		}
		if (buttonName == "StartNewGame")
		{
			Service.CreateSlot("Auto" + (Service.user.slots.count + 1).ToString(), onSlotCreated);
			PlayerPrefs.Save();
			return;
		}
		if (buttonName == "LoadGameSlot")
		{
		}
		Service.user.slotId = (uint)PlayerPrefsExt.GetInt("SaveLoad.currentSlot", 0, PlayerPrefsExt.SlotType.LoadWithoutSlot);
		Service.RegisterUser(continueLoadingAfterRegister);
	}

	public static void setLoadPrefs()
	{
		PlayerPrefsExt.SetInt("MenuTutorial1", 0);
		PlayerPrefsExt.SetInt("MenuTutorial2", 0);
		PlayerPrefsExt.SetInt("MenuTutorial3", 0);
		PlayerPrefsExt.SetInt("MenuTutorial4", 0);
		PlayerPrefsExt.SetInt("MenuTutorial5", 0);
		PlayerPrefsExt.SetInt("MenuTutorial6", 0);
		PlayerPrefsExt.SetInt("MenuTutorial6-1", 0);
		PlayerPrefsExt.SetInt("MenuTutorial7", 0);
		PlayerPrefsExt.SetInt("MenuTutorial8", 0);
		PlayerPrefsExt.SetInt("MenuTutorial9", 0);
		PlayerPrefsExt.SetInt("TutorialCompleted", 0);
		PlayerPrefsExt.SetInt("TutorialCompletedLevel2", 0);
		if (PlayerPrefsExt.GetInt("Level3Completed", 0) == 0)
		{
			if (PlayerPrefsExt.GetInt("Level1Completed", 0) != 0)
			{
				if (PlayerPrefsExt.GetInt("Unit_0-1", 0) == 0 && PlayerPrefsExt.GetInt("Level1Completed", 0) == 1)
				{
					PlayerPrefsExt.SetInt("MenuTutorial1", 1);
				}
				else if (PlayerPrefsExt.GetInt("Unit_0-1", 0) == 1 && PlayerPrefsExt.GetInt("Level2Completed", 0) == 0)
				{
					PlayerPrefsExt.SetInt("TutorialCompletedLevel2", 0);
					PlayerPrefsExt.SetInt("MenuTutorial5", 1);
				}
				else if (PlayerPrefsExt.GetInt("Level2Completed", 0) == 1 && PlayerPrefsExt.GetInt("PlayerLevelPoints", 0) > 0)
				{
					PlayerPrefsExt.SetInt("MenuTutorial6-1", 1);
				}
				else if (PlayerPrefsExt.GetInt("Level2Completed", 0) == 1 && PlayerPrefsExt.GetInt("PlayerLevelPoints", 0) == 0)
				{
					PlayerPrefsExt.SetInt("TutorialCompletedLevel3", 0);
					PlayerPrefsExt.SetInt("MenuTutorial9", 1);
				}
			}
		}
		else
		{
			PlayerPrefsExt.SetInt("TutorialCompleted", 1);
			PlayerPrefsExt.SetInt("TutorialCompletedLevel2", 1);
		}
	}

	private void testDevice()
	{
	}

	private void continueLoadingAfterRegister(MEService.WWW.ResponseState state, User user)
	{
		PlayerPrefsExt.SetInt("SaveLoad.currentSlot", (int)user.slotId, PlayerPrefsExt.SetType.SaveGlobalAndSendEvent, PlayerPrefsExt.SlotType.SaveWithoutSlot);
		PlayerPrefsExt.SetInt("CurrentGameTimer", 0);
		Loader.addProgressValue();
		started = true;
		OnRegisterCompleted(state, user);
		ShopMain.instance.Reset();
		PlayerPrefsExt.SetInt("Application.prefs.visualEffects", PlayerPrefsExt.GetInt("Application.prefs.visualEffects", 1));
		PlayerPrefsExt.SetFloat("Application.prefs.contrast", PlayerPrefsExt.GetFloat("Application.prefs.contrast", 0f));
		PlayerPrefsExt.SetInt("LoadCounter", PlayerPrefsExt.GetInt("LoadCounter", 0) + 1);
		PlayerResources playerResources = null;
		if (PlayerPrefsExt.GetInt("LoadCounter", 1) == 1 || PlayerPrefsExt.GetInt("Level1Completed", 0) == 0)
		{
			PlayerPrefsExt.SetInt("NewGame", 1);
			playerResources = new PlayerResources();
			playerResources.defaultWood = 0;
			playerResources.defaultMana = 0;
			playerResources.defaultGems = 0;
			playerResources.defaultGold = 0;
			PlayerInfo.setupResources(playerResources);
			PlayerInfo.checkLevel(new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(Skills.OnLevelUp)));
			PlayerPrefsExt.SetFloat("Application.prefs.musicVolume", 0.5f);
			PlayerPrefsExt.SetFloat("Application.prefs.soundVolume", 1f);
		}
		else
		{
			PlayerPrefsExt.SetInt("NewGame", 0);
			playerResources = new PlayerResources();
			playerResources.defaultWood = PlayerPrefsExt.GetInt("ResourcesWood", 0);
			playerResources.defaultMana = PlayerPrefsExt.GetInt("ResourcesMana", 0);
			playerResources.defaultGems = PlayerPrefsExt.GetInt("ResourcesGems", 0);
			playerResources.defaultGold = PlayerPrefsExt.GetInt("ResourcesGold", 0);
			playerResources.defaultLevel = PlayerInfo.getLevel();
			PlayerInfo.setupResources(playerResources);
			PlayerInfo.checkLevel(new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(Skills.OnLevelUp)));
			if (PlayerPrefsExt.GetInt("NewVersion1.6", 0) == 0)
			{
				PlayerPrefsExt.SetFloat("Application.prefs.musicVolume", 0.5f);
				PlayerPrefsExt.SetFloat("Application.prefs.soundVolume", 1f);
				PlayerPrefsExt.SetInt("NewVersion1.6", 1);
			}
		}
		string text = PlayerPrefs.GetString("LastLanguage", "Russian");
		string text2 = PlayerPrefs.GetString("LastLanguagePostfix", string.Empty);
		text = ((!string.IsNullOrEmpty(text)) ? text : "Russian");
		text2 = ((!string.IsNullOrEmpty(text2)) ? text2 : string.Empty);
		Localization.instance.currentLanguage = text;
		Localization.instance.currentLanguagePostfix = text2;
		testDevice();
		EtceteraExt.ShowIndicator();
		FPS.StartRecord();
		Loader.addProgressValue();
		AchievementsConfigRegister.Register();
		Loader.addProgressValue();
		loading();
	}

	public virtual void Update()
	{
		NS.update();
		GlobalEvents.OnUpdate();
		currentMinute += Time.deltaTime;
		currentSecond += Time.deltaTime;
		if (!(currentSecond <= second))
		{
			currentSecond = 0f;
			PlayerPrefsExt.SetFloat("CurrentGameTimerSeconds", PlayerPrefsExt.GetFloat("CurrentGameTimerSeconds", 0f) + 1f);
		}
		if (!(currentMinute <= minute))
		{
			currentMinute = 0f;
			PlayerPrefsExt.SetInt("CurrentGameTimer", PlayerPrefsExt.GetInt("CurrentGameTimer", 0) + 1);
		}
		if (TutorialMessage.showTutorialLock)
		{
			TutorialMessage.showTutorialLock = false;
			if (MenuPoints.instance != null && MenuPoints.instance._enabled)
			{
				setLoadPrefs();
			}
			tutorialLock.show(1f);
		}
	}

	private void loading()
	{
		Loader.addProgressValue();
		NS.Connect();
		Loader.addProgressValue();
		StartCoroutine(loadMenu());
	}

	private IEnumerator loadIntro()
	{
		return new _0024loadIntro_00242222().GetEnumerator();
	}

	private IEnumerator loadMenu()
	{
		return new _0024loadMenu_00242223(this).GetEnumerator();
	}
}
