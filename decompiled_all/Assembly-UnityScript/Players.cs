using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using CompilerGenerated;
using UnityEngine;

[Serializable]
public class Players : NS
{
	[Serializable]
	public struct Player
	{
		public bool bot;

		public PlayerMain main;

		public Player(bool bot, PlayerMain main)
		{
			this.bot = bot;
			this.main = main;
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024StartTrebuchet_00241269 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal int _0024slot_00241270;

			public _0024(int slot)
			{
				_0024slot_00241270 = slot;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					PlayerPrefsExt.SetString("Temp.shop.name", string.Empty);
					if (!Trebuchet.isBullet(_0024slot_00241270))
					{
						Analytics.logEvent("On trebuchet locked", new Hash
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
								"Slot",
								string.Empty + _0024slot_00241270
							},
							{
								"Nuts",
								string.Empty + PlayerPrefsExt.GetInt("ResourcesGold", 0)
							},
							{
								"Level and difficulty",
								"Level: " + PlayerPrefsExt.GetInt("LastLevel", 0) + "; Difficulty: " + PlayerPrefsExt.GetInt("LevelDifficulty", 0)
							}
						});
						PlayerPrefsExt.SetString("Temp.shop.name", "InGameTrebuchetShop");
						InGameSubmenu.submenu.show();
						goto case 1;
					}
					App.switchersPanel.gameObject.SetActive(value: false);
					App.barsPanel3D.gameObject.SetActive(value: false);
					trebuchetPlaceRenderer.enabled = true;
					trebuchetSlotIndex = _0024slot_00241270;
					result = (Yield(2, new WaitForSeconds(0.1f)) ? 1 : 0);
					break;
				case 2:
					waitTrebuchetTarget = true;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal int _0024slot_00241271;

		public _0024StartTrebuchet_00241269(int slot)
		{
			_0024slot_00241271 = slot;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024slot_00241271);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024endGameRPC_00241272 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal Transform _0024castleObject_00241273;

			internal int _0024winnerId_00241274;

			internal Players _0024self__00241275;

			public _0024(int winnerId, Players self_)
			{
				_0024winnerId_00241274 = winnerId;
				_0024self__00241275 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					Time.timeScale = 1f;
					_0024castleObject_00241273 = _0024self__00241275.playersLinks.mainObject[getOtherPlayerId(_0024winnerId_00241274) - 1];
					result = (Yield(2, _0024self__00241275.StartCoroutine_Auto(CameraEffect.current.play(_0024castleObject_00241273, CameraEffectList.SlowMotionRotation, CameraEffectStartEnd.NoLoad))) ? 1 : 0);
					break;
				case 2:
					App.playGame(inMultiplayer: true);
					if (App.isMe(_0024winnerId_00241274))
					{
						App.win();
					}
					else
					{
						App.defeat();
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

		internal int _0024winnerId_00241276;

		internal Players _0024self__00241277;

		public _0024endGameRPC_00241272(int winnerId, Players self_)
		{
			_0024winnerId_00241276 = winnerId;
			_0024self__00241277 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024winnerId_00241276, _0024self__00241277);
		}
	}

	public bool test;

	public bool inited;

	[NonSerialized]
	private static GameObject[] list;

	[NonSerialized]
	private static PlayerMain[] listMain;

	[NonSerialized]
	public static Players _players;

	public PlayersLinks playersLinks;

	private bool gameEnds;

	private bool gameEndsAll;

	private GameObject pl1;

	private GameObject pl2;

	[NonSerialized]
	private static Renderer trebuchetPlaceRenderer;

	[NonSerialized]
	public static bool waitTrebuchetTarget;

	[NonSerialized]
	public static int trebuchetSlotIndex;

	[NonSerialized]
	public static BuildingMain castle1;

	[NonSerialized]
	public static BuildingMain castle2;

	[NonSerialized]
	public static int levelTimerSeconds;

	[NonSerialized]
	public static bool isLastMap;

	public UISprite[] specialMagicSprites;

	public GameObject[] specialMagicButtons;

	[NonSerialized]
	public static Player[] playersList = new Player[5];

	[NonSerialized]
	private static Transform bulletItem;

	[NonSerialized]
	public static float lastMapTimeScale;

	public new static void Reset()
	{
		_players = null;
		castle1 = null;
		castle2 = null;
		listMain = null;
		playersList = new Player[5];
	}

	public virtual void OnEnable()
	{
		GlobalEventsExt.OnLoad += OnLoad;
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnLoad -= OnLoad;
	}

	public virtual void Awake()
	{
		if (_players != null)
		{
			return;
		}
		_players = this;
		if (test)
		{
			init();
			return;
		}
		App.InitPanels();
		for (int i = 0; i < playersLinks.mainObject.Length; i++)
		{
			VillageMain castle = LevelInfo.GetCastle(i);
			if (castle != null)
			{
				playersLinks.mainObject[i] = castle.transform;
			}
		}
		if (NetworkSolutionView.onlineMode || NetworkSolutionView.skirmishMode)
		{
			initBot(5);
			PlayerPrefsExt.SetInt("PlayerAsBot", 0);
			if (NetworkSolution.isServer())
			{
				App.playerId = 1;
				NetworkSolutionMain.currentPlayer.id = 1;
				initPlayer(1, activePlayer: true);
				if (NetworkSolutionView.skirmishMode)
				{
					PlayerPrefsExt.SetInt("PlayerAsBot", 1);
					initPlayer(2, activePlayer: false);
				}
				else
				{
					initPlayer(2, activePlayer: false);
				}
			}
			else
			{
				App.playerId = 2;
				NetworkSolutionMain.currentPlayer.id = 2;
				if (NetworkSolutionView.skirmishMode)
				{
					initPlayer(2, activePlayer: true);
					PlayerPrefsExt.SetInt("PlayerAsBot", 1);
					initPlayer(1, activePlayer: false);
				}
				else
				{
					initPlayer(2, activePlayer: true);
					initPlayer(1, activePlayer: false);
				}
			}
		}
		else
		{
			App.playerId = 1;
			NetworkSolutionMain.currentPlayer.id = 1;
			initBot(5);
			initPlayer(App.playerId, activePlayer: true);
			initBot(2);
		}
		init();
	}

	public virtual void OnLoad()
	{
		trebuchetPlaceRenderer = App.trebuchetPlace.renderer;
		trebuchetPlaceRenderer.collider.enabled = true;
	}

	public virtual void castSpecialMagic(GameObject obj)
	{
		StorageInt storageInt = ((StorageInt)obj.GetComponent(typeof(StorageInt))) as StorageInt;
		if (storageInt != null)
		{
			BuildingMain bMain = getBuildingMain(App.playerId) as BuildingMain;
			castSpecialMagicRPCRaise(bMain, storageInt.value);
		}
	}

	public virtual void castSpecialMagicRPCRaise(BuildingMain bMain, int index)
	{
		NSView.RPC(this as MonoBehaviour, new __Players_castSpecialMagicRPCRaise_0024callable18_0024195_61__(castSpecialMagicRPC).Method, NSTargets.All, bMain.playerId, index);
	}

	[RPC]
	private void castSpecialMagicRPC(int playerId, int index)
	{
		BuildingMain buildingMain = getBuildingMain(playerId) as BuildingMain;
		if (buildingMain.isSpecialMagicReady(index))
		{
			buildingMain.specialMagicReady[index] = false;
			buildingMain.specialMagicValues[index] = 0f;
			buildingMain.specialMagicUsed[index] = buildingMain.specialMagicUsed[index] + 1;
			if (buildingMain.activeGUI && specialMagicButtons[index] != null)
			{
				Vector3 pos = specialMagicButtons[index].transform.localPosition + new Vector3(0f, -100f, 0f);
				TweenPosition.Begin(specialMagicButtons[index], 0.5f, pos);
			}
			buildingMain.castSpecialMagic(playerId, index);
		}
	}

	public static void OnDragMove()
	{
		StopTrebuchet();
	}

	public virtual void StartTrebuchetItem(GameObject obj)
	{
		StorageInt storageInt = ((StorageInt)obj.GetComponent(typeof(StorageInt))) as StorageInt;
		if (storageInt != null)
		{
			bulletItem = obj.transform.Find("Icon");
			if (bulletItem != null)
			{
				TweenColor.Begin(bulletItem.gameObject, 0.5f, new Color(0.5f, 0.5f, 0.5f, 1f));
			}
			StartCoroutine(StartTrebuchet(storageInt.value));
		}
	}

	public static void StopTrebuchet()
	{
		if (App.switchersPanel != null)
		{
			App.switchersPanel.gameObject.SetActive(value: true);
		}
		if (App.barsPanel3D != null)
		{
			App.barsPanel3D.gameObject.SetActive(value: true);
		}
		if (trebuchetPlaceRenderer != null)
		{
			trebuchetPlaceRenderer.enabled = false;
			waitTrebuchetTarget = false;
			if (bulletItem != null)
			{
				TweenColor.Begin(bulletItem.gameObject, 0.5f, Color.white);
			}
		}
	}

	public virtual IEnumerator StartTrebuchet(int slot)
	{
		return new _0024StartTrebuchet_00241269(slot).GetEnumerator();
	}

	public static void addBonus(int playerId, PlayerResources cost)
	{
		if (playerId > 0)
		{
			(getMain(playerId) as PlayerMain).resources.mining(cost);
			if (App.isMe(playerId))
			{
				Skills.OnUnitDie(playerId, cost);
			}
		}
	}

	public static void sendQuitState()
	{
		_players.NSView.RPC(_players as MonoBehaviour, new __VillageMain_upgradeVillage_0024callable8_0024755_69__(_players.sendQuitStateRPC).Method, NSTargets.Others);
	}

	[RPC]
	public virtual void sendQuitStateRPC()
	{
	}

	public static void buildTurretRPC(int playerId, NSTargets targets, NetworkSolutionViewID newID, NetworkSolutionViewID viewID, int towerBranch, int towerIndex, bool towerUpgrade)
	{
		_players.NSView.RPC(_players as MonoBehaviour, new __Players_buildTurretRPC_0024callable19_0024341_97__(_players.buildTurretRPCCall).Method, targets, playerId, newID, viewID, towerBranch, towerIndex, towerUpgrade);
	}

	[RPC]
	public virtual void buildTurretRPCCall(int playerId, NetworkSolutionViewID newID, NetworkSolutionViewID viewID, int towerBranch, int towerIndex, bool towerUpgrade)
	{
		getMain(playerId).buildTurretRPC(newID, viewID, towerBranch, towerIndex, towerUpgrade);
	}

	public static void completeGame()
	{
		if (_players.gameEndsAll)
		{
			_players.gameEndsAll = false;
			Application.LoadLevelAdditive("lastgamevideo");
		}
	}

	public static void endGame(int winnerId)
	{
		_players.endGameSend(winnerId);
	}

	public virtual void endGameSend(int winnerId)
	{
		if (gameEndsAll && gameEnds && winnerId != 1)
		{
			gameEnds = false;
		}
		if (!gameEnds)
		{
			gameEnds = true;
			gameEndsAll = false;
			if (isLastMap && winnerId == 1)
			{
				gameEndsAll = true;
				afterLastMap();
			}
			else
			{
				NSView.RPC(this as MonoBehaviour, new __Players_endGameSend_0024callable20_0024390_69__(endGameRPC).Method, NSTargets.All, winnerId);
			}
		}
	}

	public static void afterLastMap()
	{
		App.computerBotMain.Stop();
		int i = 0;
		Component[] componentsInChildren = App.unitsPanel.GetComponentsInChildren(typeof(UnitMain));
		for (int length = componentsInChildren.Length; i < length; i++)
		{
			((UnitMain)componentsInChildren[i]).destroy();
		}
		float timeScale = Time.timeScale;
		Time.timeScale = 0f;
		lastMapTimeScale = timeScale;
		Application.LoadLevelAdditive("lastmapvideo");
	}

	public static void afterLastGameVideo()
	{
		Time.timeScale = 1f;
		App.win();
	}

	public static void afterLastMapVideo()
	{
		Time.timeScale = lastMapTimeScale;
		SFXPlayer.PlayMusic(Resources.Load("Data/Sfx/maps/35") as AudioClip, 36f);
		LastMapTrigger.Do();
	}

	public static int getOtherPlayerId(int playerId)
	{
		return (playerId != 1) ? 1 : 2;
	}

	[RPC]
	public virtual IEnumerator endGameRPC(int winnerId)
	{
		return new _0024endGameRPC_00241272(winnerId, this).GetEnumerator();
	}

	[RPC]
	public virtual void initPlayer(int playerId, bool activePlayer)
	{
		GameObject gameObject = ((GameObject)UnityEngine.Object.Instantiate(Resources.Load("Prefabs/Player/Player" + playerId) as GameObject)) as GameObject;
		gameObject.transform.parent = transform;
		PlayerMain playerMain = ((PlayerMain)gameObject.GetComponent(typeof(PlayerMain))) as PlayerMain;
		if (PlayerPrefsExt.GetInt("PlayerAsBot", 0) == 0)
		{
			ComputerBotMain computerBotMain = ((ComputerBotMain)gameObject.GetComponent(typeof(ComputerBotMain))) as ComputerBotMain;
			if (computerBotMain != null)
			{
				UnityEngine.Object.Destroy(computerBotMain);
			}
			ComputerBot computerBot = ((ComputerBotArmy)gameObject.GetComponent(typeof(ComputerBotArmy))) as ComputerBot;
			if (computerBot != null)
			{
				UnityEngine.Object.Destroy(computerBot);
			}
			computerBot = ((ComputerBotFinance)gameObject.GetComponent(typeof(ComputerBotFinance))) as ComputerBot;
			if (computerBot != null)
			{
				UnityEngine.Object.Destroy(computerBot);
			}
			computerBot = ((ComputerBotSwitcher)gameObject.GetComponent(typeof(ComputerBotSwitcher))) as ComputerBot;
			if (computerBot != null)
			{
				UnityEngine.Object.Destroy(computerBot);
			}
			computerBot = ((ComputerBotTrebuchet)gameObject.GetComponent(typeof(ComputerBotTrebuchet))) as ComputerBot;
			if (computerBot != null)
			{
				UnityEngine.Object.Destroy(computerBot);
			}
			computerBot = ((ComputerBotSpecial)gameObject.GetComponent(typeof(ComputerBotSpecial))) as ComputerBot;
			if (computerBot != null)
			{
				UnityEngine.Object.Destroy(computerBot);
			}
			computerBot = ((ComputerBotEvents)gameObject.GetComponent(typeof(ComputerBotEvents))) as ComputerBot;
			if (computerBot != null)
			{
				UnityEngine.Object.Destroy(computerBot);
			}
		}
		playerMain.mainObject = playersLinks.mainObject[playerId - 1];
		playerMain.topPanel = playersLinks.topPanel;
		playerMain.trebuchetPlace = App.trebuchetPlace.transform;
		BuildingMain buildingMain = ((BuildingMain)playerMain.mainObject.GetComponentInChildren(typeof(BuildingMain))) as BuildingMain;
		buildingMain.playerMain = playerMain;
		buildingMain.specialMagicSprites = specialMagicSprites;
		playerMain.setBuildingMain(buildingMain);
		if (activePlayer)
		{
			Achievements.playerId = playerId;
			App.playerMain = playerMain;
			playerMain.manaObject = playersLinks.manaObject;
			playerMain.unitsObject = playersLinks.buildingPanel;
			playerMain.panelTurrets = playersLinks.panelTurrets;
			playerMain.panelUpgradesTurrets = playersLinks.panelUpgradesTurrets;
			playerMain.panelVillages = playersLinks.panelVillages;
			playerMain.resourcesPanel = playersLinks.resourcesPanel;
			playerMain.upgradesPanel = playersLinks.upgradesPanel;
			playerMain.resourcesPanelContainer = playersLinks.resourcesPanelContainer;
			playerMain.resourcesPanelNuts = playersLinks.resourcesPanelNuts;
			playerMain.resources = LevelStartConditions.getPlayerResources(PlayerPrefsExt.GetInt("LevelDifficulty", 0));
			buildingMain.playerPanel = playersLinks.buildingPanel.gameObject;
			buildingMain.playerTowersPanel = playersLinks.panelTurrets.gameObject;
			buildingMain.playerTowersUpgradesPanel = playersLinks.panelUpgradesTurrets.gameObject;
			buildingMain.playerMagicPanel = playersLinks.manaObject.gameObject;
			buildingMain.playerMain = playerMain;
			buildingMain.activeGUI = true;
		}
		if (playerId == 1)
		{
			pl1 = gameObject;
			playerMain.reverse = false;
			castle1 = buildingMain;
		}
		else
		{
			pl2 = gameObject;
			playerMain.reverse = true;
			castle2 = buildingMain;
		}
		if (PlayerPrefsExt.GetInt("PlayerAsBot", 0) == 1)
		{
			playerMain.bot = true;
		}
		gameObject.name = "Player" + playerId + "Inst";
		gameObject = null;
	}

	private void initBot(int playerId)
	{
		GameObject gameObject = (GameObject)UnityEngine.Object.Instantiate(Resources.Load("Prefabs/Player/Player" + playerId) as GameObject);
		gameObject.transform.parent = transform;
		PlayerMain playerMain = ((PlayerMain)gameObject.GetComponent(typeof(PlayerMain))) as PlayerMain;
		playerMain.mainObject = playersLinks.mainObject[playerId - 1];
		playerMain.topPanel = playersLinks.topPanel;
		playerMain.bot = true;
		playerMain.resources = LevelStartConditions.getBotResources(PlayerPrefsExt.GetInt("LevelDifficulty", 0));
		playerMain.trebuchetPlace = App.trebuchetPlace.transform;
		gameObject.name = "Bot" + playerId + "Inst";
		if ((bool)playerMain.mainObject)
		{
			BuildingMain buildingMain = ((BuildingMain)playerMain.mainObject.GetComponentInChildren(typeof(BuildingMain))) as BuildingMain;
			buildingMain.playerMain = playerMain;
			playerMain.setBuildingMain(buildingMain);
			if (playerId == 1)
			{
				pl1 = gameObject;
				castle1 = buildingMain;
				playerMain.reverse = false;
			}
			else
			{
				pl2 = gameObject;
				castle2 = buildingMain;
				playerMain.reverse = true;
			}
		}
		App.computerBotMain = ((ComputerBotMain)playerMain.GetComponent(typeof(ComputerBotMain))) as ComputerBotMain;
		gameObject = null;
	}

	public virtual void init()
	{
		initInternal();
		inited = true;
	}

	private void initInternal()
	{
		list = GameObject.FindGameObjectsWithTag("PlayerMain");
		listMain = new PlayerMain[list.Length];
		int num = 0;
		int i = 0;
		GameObject[] array = list;
		for (int length = array.Length; i < length; i++)
		{
			if (array[i] != null)
			{
				listMain[num] = ((PlayerMain)array[i].GetComponent(typeof(PlayerMain))) as PlayerMain;
				num++;
			}
		}
		initPlayers();
	}

	public static Transform cameraToCastle(int playerId)
	{
		Transform transform = _players.playersLinks.mainObject[playerId - 1];
		Vector3 position = transform.position;
		App.setCameraViewTo(position);
		return transform;
	}

	public static void initPlayers()
	{
		playersList = new Player[5];
		int i = 0;
		PlayerMain[] array = listMain;
		for (int length = array.Length; i < length; i++)
		{
			if (array[i] != null)
			{
				array[i].init();
				ref Player reference = ref playersList[array[i].playerId - 1];
				reference = new Player(array[i].bot, array[i]);
			}
		}
	}

	private static Player getStruct(int playerId)
	{
		return (playerId > 0) ? playersList[playerId - 1] : default(Player);
	}

	public static bool isNeutral(int playerId)
	{
		return playerId < 0 || (listMain != null && listMain.Length != 0 && playerId > playersList.Length);
	}

	public static bool isBot(int playerId)
	{
		return playerId > 0 && listMain != null && listMain.Length != 0 && getStruct(playerId).bot;
	}

	public static void setLevelInfo(int difficulty, bool isLastMap, int levelTimerSeconds, PlayerResources resourcesOnWin, int maxUnitsCastle1, int maxUnitsCastle2, UnitDataBranchItem[] units, UnitDataBranchItem[] magic, UnitDataBranchItem[] towers)
	{
		Skills.OnLevelStart(resourcesOnWin);
		Players.isLastMap = isLastMap;
		Players.levelTimerSeconds = levelTimerSeconds;
		int i = 0;
		PlayerMain[] array = listMain;
		for (int length = array.Length; i < length; i++)
		{
			if (!(array[i] != null))
			{
				continue;
			}
			int num = 0;
			UnitDataBranchItem[] array2 = new UnitDataBranchItem[units.Length];
			for (num = 0; num < units.Length; num++)
			{
				array2[num] = units[num];
			}
			UnitDataBranchItem[] array3 = new UnitDataBranchItem[magic.Length];
			for (num = 0; num < magic.Length; num++)
			{
				array3[num] = magic[num];
			}
			UnitDataBranchItem[] array4 = new UnitDataBranchItem[towers.Length];
			for (num = 0; num < towers.Length; num++)
			{
				array4[num] = towers[num];
			}
			if (array[i].mainObject != null)
			{
				BuildingMain buildingMain = ((BuildingMain)array[i].mainObject.GetComponentInChildren(typeof(BuildingMain))) as BuildingMain;
				if (buildingMain != null)
				{
					buildingMain.buildingUnits = array2;
					buildingMain.buildingMagic = array3;
					buildingMain.buildingTowers = array4;
					if (NetworkSolutionView.onlineMode || NetworkSolutionView.skirmishMode)
					{
						if (array[i].playerId == 1)
						{
							buildingMain.castleUnitsMax = 10;
						}
						if (array[i].playerId == 2)
						{
							buildingMain.castleUnitsMax = 10;
						}
					}
					else
					{
						if (array[i].playerId == 1)
						{
							buildingMain.castleUnitsMax = maxUnitsCastle1;
						}
						if (array[i].playerId == 2)
						{
							buildingMain.castleUnitsMax = maxUnitsCastle2;
						}
					}
				}
			}
			array[i].initOnPlay();
		}
	}

	public static string getMaterialCommon()
	{
		return "Materials/Buildings/Map1Diffuse";
	}

	public static string getMaterialBuilding(int playerId)
	{
		return "Materials/Common/Player" + playerId.ToString();
	}

	public static string getMaterialUnit(int playerId)
	{
		return getMaterialUnit(playerId, bump: false);
	}

	public static string getMaterialUnit(int playerId, bool bump)
	{
		return "Materials/Units/Player" + playerId.ToString() + ((!bump) ? string.Empty : "Bump");
	}

	public static Vector3 getCameraInitPosition()
	{
		return (!(App.playerMain != null)) ? Vector3.zero : (App.playerMain.getBuildingMain().startingPosition.position + new Vector3(0f, App.gamePoint, 0f));
	}

	public static Quaternion getCameraInitRotation()
	{
		return (!(App.playerMain != null)) ? Quaternion.identity : App.playerMain.getBuildingMain().startingPosition.rotation;
	}

	public static LayerMask getBuildingsLayerMask(int playerId)
	{
		PlayerMain main = getMain(playerId);
		return (!(main != null)) ? ((LayerMask)LayerMask.NameToLayer("Building")) : ((LayerMask)main.getBuildingsLayer().value);
	}

	public static LayerMask getUnitsLayerMask(int playerId)
	{
		PlayerMain main = getMain(playerId);
		return (!(main != null)) ? ((LayerMask)LayerMask.NameToLayer("Unit")) : main.getUnitsLayer();
	}

	public static LayerMask getUnitLayerMask(int playerId)
	{
		PlayerMain main = getMain(playerId);
		return (!(main != null)) ? ((LayerMask)LayerMask.NameToLayer("Unit")) : main.getUnitLayer();
	}

	public static LayerMask getEnemiesLayerMask(int playerId)
	{
		PlayerMain main = getMain(playerId);
		return (!(main != null)) ? ((LayerMask)LayerMask.NameToLayer("Unit")) : main.getEnemiesLayer();
	}

	public static bool reversePath(int playerId)
	{
		PlayerMain main = getMain(playerId);
		return (main != null) ? main.getReverse() : (playerId switch
		{
			1 => false, 
			2 => true, 
			_ => false, 
		});
	}

	public static Color getColor(int playerId)
	{
		PlayerMain main = getMain(playerId);
		return (!(main != null)) ? Color.black : main.getColor();
	}

	public static Material getColorMaterial(int playerId)
	{
		PlayerMain main = getMain(playerId);
		return (!(main != null)) ? null : main.getColorMaterial();
	}

	public static BuildingMain getBuildingMain(int playerId)
	{
		PlayerMain main = getMain(playerId);
		return (!(main != null)) ? null : main.getBuildingMain();
	}

	public static PlayerMain getMain(int playerId)
	{
		return (listMain == null) ? null : ((listMain.Length != 0) ? getStruct(playerId).main : null);
	}
}
