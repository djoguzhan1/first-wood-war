using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using Boo.Lang.Runtime;
using CompilerGenerated;
using UnityEngine;

[Serializable]
public class BuildingMain : UnitCommon
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024_upgradeUnit_00241442 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal int _0024buttonIndex_00241443;

			internal int _0024wood_00241444;

			internal StorageBranch _0024stBranch_00241445;

			internal BuildingMain _0024self__00241446;

			public _0024(int buttonIndex, int wood, StorageBranch stBranch, BuildingMain self_)
			{
				_0024buttonIndex_00241443 = buttonIndex;
				_0024wood_00241444 = wood;
				_0024stBranch_00241445 = stBranch;
				_0024self__00241446 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00241446.upgradingUnit)
					{
						goto case 1;
					}
					_0024self__00241446.upgradingUnit = true;
					_0024self__00241446.upgradeUnitDo(_0024buttonIndex_00241443, _0024wood_00241444, _0024stBranch_00241445);
					result = (YieldDefault(2) ? 1 : 0);
					break;
				case 2:
					_0024self__00241446.upgradingUnit = false;
					result = (Yield(3, new WaitForSeconds(0.1f)) ? 1 : 0);
					break;
				case 3:
					_0024self__00241446.refreshUpgradesPanelState();
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal int _0024buttonIndex_00241447;

		internal int _0024wood_00241448;

		internal StorageBranch _0024stBranch_00241449;

		internal BuildingMain _0024self__00241450;

		public _0024_upgradeUnit_00241442(int buttonIndex, int wood, StorageBranch stBranch, BuildingMain self_)
		{
			_0024buttonIndex_00241447 = buttonIndex;
			_0024wood_00241448 = wood;
			_0024stBranch_00241449 = stBranch;
			_0024self__00241450 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024buttonIndex_00241447, _0024wood_00241448, _0024stBranch_00241449, _0024self__00241450);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024unitCastTimed_00241451 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal Vector3 _0024position_00241452;

			internal StorageUnit _0024info_00241453;

			internal float _0024waitTime_00241454;

			internal BuildingMain _0024self__00241455;

			public _0024(Vector3 position, StorageUnit info, float waitTime, BuildingMain self_)
			{
				_0024position_00241452 = position;
				_0024info_00241453 = info;
				_0024waitTime_00241454 = waitTime;
				_0024self__00241455 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (Yield(2, new WaitForSeconds(_0024waitTime_00241454)) ? 1 : 0);
					break;
				case 2:
					_0024self__00241455.buildUnit(GlobalUnitList.convertToUID(_0024info_00241453.branch, _0024info_00241453.level), 0, _0024position_00241452, regen: true);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal Vector3 _0024position_00241456;

		internal StorageUnit _0024info_00241457;

		internal float _0024waitTime_00241458;

		internal BuildingMain _0024self__00241459;

		public _0024unitCastTimed_00241451(Vector3 position, StorageUnit info, float waitTime, BuildingMain self_)
		{
			_0024position_00241456 = position;
			_0024info_00241457 = info;
			_0024waitTime_00241458 = waitTime;
			_0024self__00241459 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024position_00241456, _0024info_00241457, _0024waitTime_00241458, _0024self__00241459);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024addUnitList_00241460 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal StorageBranch _0024stBranch_00241461;

			internal GameObject _0024obj_00241462;

			internal BuildingMain _0024self__00241463;

			public _0024(GameObject obj, BuildingMain self_)
			{
				_0024obj_00241462 = obj;
				_0024self__00241463 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024self__00241463.waitingUnitBuilding = true;
					_0024stBranch_00241461 = ((StorageBranch)_0024obj_00241462.GetComponent(typeof(StorageBranch))) as StorageBranch;
					_0024self__00241463.addUnitList(_0024stBranch_00241461.branchItem.getBranch(), _0024stBranch_00241461.branchItem.getLevel());
					result = (YieldDefault(2) ? 1 : 0);
					break;
				case 2:
					_0024self__00241463.waitingUnitBuilding = false;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal GameObject _0024obj_00241464;

		internal BuildingMain _0024self__00241465;

		public _0024addUnitList_00241460(GameObject obj, BuildingMain self_)
		{
			_0024obj_00241464 = obj;
			_0024self__00241465 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024obj_00241464, _0024self__00241465);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024addUnitListEnd_00241466 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal int _0024unitIndex_00241467;

			internal UnitDataBranchItem _0024uData_00241468;

			internal BuildingMain _0024self__00241469;

			public _0024(int unitIndex, UnitDataBranchItem uData, BuildingMain self_)
			{
				_0024unitIndex_00241467 = unitIndex;
				_0024uData_00241468 = uData;
				_0024self__00241469 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00241469.activeGUI)
					{
						_0024self__00241469.spriteButtons[_0024unitIndex_00241467].setProgress(100f);
						result = (Yield(2, new WaitForSeconds(0.5f)) ? 1 : 0);
						break;
					}
					goto IL_0077;
				case 2:
					_0024self__00241469.spriteButtons[_0024unitIndex_00241467].setProgress(0f);
					goto IL_0077;
				case 3:
					_0024self__00241469.list[_0024unitIndex_00241467] = _0024self__00241469.list[_0024unitIndex_00241467] - 1;
					_0024self__00241469.buildUnit(_0024uData_00241468.getUniqueId());
					YieldDefault(1);
					goto case 1;
				case 1:
					{
						result = 0;
						break;
					}
					IL_0077:
					result = (YieldDefault(3) ? 1 : 0);
					break;
				}
				return (byte)result != 0;
			}
		}

		internal int _0024unitIndex_00241470;

		internal UnitDataBranchItem _0024uData_00241471;

		internal BuildingMain _0024self__00241472;

		public _0024addUnitListEnd_00241466(int unitIndex, UnitDataBranchItem uData, BuildingMain self_)
		{
			_0024unitIndex_00241470 = unitIndex;
			_0024uData_00241471 = uData;
			_0024self__00241472 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024unitIndex_00241470, _0024uData_00241471, _0024self__00241472);
		}
	}

	public int castleUnitsMax;

	public int castleUnitsInside;

	public bool insideLocked;

	public float lifes;

	public float lifesMax;

	public int level;

	public int playerId;

	public float productionTime;

	public Transform spawnPoint;

	public Transform startingPosition;

	public UnitDataBranchItem[] buildingUnits;

	public UnitDataBranchItem[] buildingMagic;

	public UnitDataBranchItem[] buildingTowers;

	public BuildingType buildingType;

	public GameObject[] destroyOnCrash;

	public bool destroyObjectOnCrash;

	public BuildingMainCrashAnimations[] crashAnimations;

	public Animation animationObject;

	public int towerBranch;

	public int towerLevel;

	public ParticleSystem fireDestroy;

	public ParticleSystem fireEnter;

	public ParticleSystem fire25;

	public ParticleSystem fire50;

	public ParticleSystem fire75;

	private UnitInstance unitInstance;

	private bool started;

	private int touchOnIndex;

	public bool activeGUI;

	public GameObject playerPanel;

	public GameObject playerTowersPanel;

	public GameObject playerTowersUpgradesPanel;

	public GameObject playerMagicPanel;

	public UnitButton[] spriteButtons;

	public GateButton[] spriteTowersButtons;

	private UIFilledSprite[] spriteMagicBars;

	private Transform[] spriteMagicHighlights;

	private int[] listTime;

	private int[] list;

	private float[] currentProgress;

	public PlayerMain playerMain;

	public Trebuchet trebuchet;

	public MaterialChanger materialChanger;

	private LinkerTurretIcon linker;

	private BuildingSelector selector;

	public UISprite[] specialMagicSprites;

	private float winTimer;

	private bool resourcesChanged;

	private bool upgradesPanelStateShow;

	[HideInInspector]
	public bool[] specialMagicReady;

	[HideInInspector]
	public float[] specialMagicValues;

	[HideInInspector]
	public int[] specialMagicUsed;

	private float[] specialMagicMaxValues;

	private bool isNewUpgradesBlink;

	private bool forceCheckUpgradesPanel;

	private bool upgradingUnit;

	private bool waitingUnitBuilding;

	public BuildingMain()
	{
		castleUnitsMax = 10;
		destroyObjectOnCrash = true;
		specialMagicReady = new bool[3];
		specialMagicValues = new float[3];
		specialMagicUsed = new int[3];
		specialMagicMaxValues = new float[3] { 180f, 120f, 60f };
	}

	public virtual void OnEnable()
	{
		GlobalEventsExt.OnLoadBegin += OnLoadBegin;
		GlobalEventsExt.OnLateLoad += OnLateLoad;
		GlobalEventsExt.OnUnitDie += _0024adaptor_0024__Players_castSpecialMagicRPCRaise_0024callable18_0024195_61___0024OnUnitDieEventHandler_00244.Adapt(OnUnitDie);
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnLoadBegin -= OnLoadBegin;
		GlobalEventsExt.OnLateLoad -= OnLateLoad;
		GlobalEventsExt.OnUnitDie -= _0024adaptor_0024__Players_castSpecialMagicRPCRaise_0024callable18_0024195_61___0024OnUnitDieEventHandler_00244.Adapt(OnUnitDie);
	}

	public virtual void castSpecialMagic(int playerId, int index)
	{
		GameObject gameObject = ((GameObject)UnityEngine.Object.Instantiate(ObjectCache.getCache("Prefabs/SpecialEffects/Effect" + index) as GameObject)) as GameObject;
		SpecialEffect specialEffect = ((SpecialEffect)gameObject.GetComponent(typeof(SpecialEffect))) as SpecialEffect;
		specialEffect.Play(this, transform.position, index, playerId);
		specialEffect = null;
		gameObject = null;
	}

	public virtual void updateParticlesFire()
	{
		float num = 100f * (float)castleUnitsInside / (float)castleUnitsMax;
		if (!(num <= 25f) && fire25 != null)
		{
			fire25.Play();
		}
		if (!(num <= 50f) && fire50 != null)
		{
			fire50.Play();
		}
		if (!(num <= 75f) && fire75 != null)
		{
			fire75.Play();
		}
	}

	public virtual void setTimeToWin(float timeNow, int secondsToWin)
	{
		if (!NetworkSolutionView.onlineMode)
		{
			winTimer = 0f;
			if (!((float)secondsToWin <= 0f))
			{
				winTimer = timeNow + (float)secondsToWin;
			}
		}
	}

	private void checkTimer()
	{
		if (!NetworkSolutionView.onlineMode && !(winTimer <= 0f))
		{
			playerMain.updateTimer(winTimer);
		}
	}

	[RPC]
	public virtual void unitInsideRPC(int playerId, int unitCost, int count)
	{
		castleUnitsInside = count;
		updateParticlesFire();
		playerMain.updateMinimap();
	}

	public virtual bool unitInside(int playerId, int unitCost, int count)
	{
		int result;
		if (insideLocked)
		{
			result = 0;
		}
		else
		{
			if (buildingType == BuildingType.Castle)
			{
				castleUnitsInside += count;
				if (castleUnitsInside >= castleUnitsMax)
				{
					castleUnitsInside = castleUnitsMax;
				}
				NSView.RPC(this as MonoBehaviour, new __BuildingMain_unitInside_0024callable13_0024202_69__(unitInsideRPC).Method, NSTargets.All, playerId, unitCost, castleUnitsInside);
				if (castleUnitsInside >= castleUnitsMax)
				{
					if (fireDestroy != null)
					{
						fireDestroy.Play();
					}
					if (sfx != null)
					{
						sfx.OnManual();
					}
					result = 1;
					goto IL_00e3;
				}
			}
			result = 0;
		}
		goto IL_00e3;
		IL_00e3:
		return (byte)result != 0;
	}

	public override void OnHit(StorageUnit branchLevel, float hitDamage, string spec, float specValue)
	{
		showSpecial(spec, transform, building: true);
		lifes -= hitDamage;
		if (!(lifes <= lifesMax))
		{
			lifes = lifesMax;
		}
		updateLifes();
		if (!(lifes > 0f))
		{
			lifes = 0f;
			destroy();
		}
	}

	private void playCrashAnimation(float proc)
	{
		if (animationObject == null || crashAnimations == null)
		{
			return;
		}
		int i = 0;
		BuildingMainCrashAnimations[] array = crashAnimations;
		for (int length = array.Length; i < length; i++)
		{
			if (!RuntimeServices.EqualityOperator(array[i], null) && !(proc > array[i].lifes) && !array[i].played)
			{
				array[i].played = true;
				animationObject.CrossFade(array[i].animation, 0.1f, PlayMode.StopAll);
			}
		}
	}

	public virtual void updateLifes()
	{
		float proc = lifes * 100f / lifesMax;
		playCrashAnimation(proc);
		if (linker != null)
		{
			linker.setLifes(proc);
		}
		if ((bool)playerMain)
		{
			playerMain.turretUpgradeWindowUpdate();
		}
	}

	[RPC]
	public virtual void destroyRPC(bool forUpgrade)
	{
		if (this == null || !(gameObject != null))
		{
			return;
		}
		if (linker != null)
		{
			UnityEngine.Object.Destroy(linker.gameObject);
		}
		materialChanger.destroyObstacles();
		if (buildingType == BuildingType.Turret)
		{
			if (!destroyObjectOnCrash)
			{
				UnityEngine.Object.Destroy(((UnitInstance)GetComponent(typeof(UnitInstance))) as UnitInstance);
				if (collider != null)
				{
					collider.enabled = false;
				}
				if (RuntimeServices.EqualityOperator(destroyOnCrash, null) || destroyOnCrash.Length <= 0)
				{
					return;
				}
				int i = 0;
				GameObject[] array = destroyOnCrash;
				for (int length = array.Length; i < length; i++)
				{
					if (array[i] != null)
					{
						UnityEngine.Object.Destroy(array[i]);
					}
				}
				return;
			}
			TurretBuilding turretBuilding = ((TurretBuilding)GetComponent(typeof(TurretBuilding))) as TurretBuilding;
			turretBuilding.onDestroy(forUpgrade);
			turretBuilding = null;
		}
		else
		{
			UnityEngine.Object.Destroy(gameObject);
		}
		if (selector != null)
		{
			selector.destroy();
		}
	}

	public virtual void destroy()
	{
		destroy(forUpgrade: false);
	}

	public virtual void destroy(bool forUpgrade)
	{
		if (NetworkSolutionMain.isMe(playerId))
		{
			NSView.RPC(this as MonoBehaviour, new __UnitMain_destroyGlobalRPC_0024callable12_00241220_61__(destroyRPC).Method, NSTargets.All, forUpgrade);
		}
	}

	public virtual void setProductionTime(float time)
	{
		productionTime = time;
	}

	public virtual void showSelector()
	{
		if (!(selector == null))
		{
			selector.show();
		}
	}

	public virtual void hideSelector()
	{
		if (!(selector == null))
		{
			selector.hide();
		}
	}

	public virtual void initBuilding()
	{
		list = new int[buildingUnits.Length];
		currentProgress = new float[buildingUnits.Length];
		unitInstance = ((UnitInstance)GetComponent(typeof(UnitInstance))) as UnitInstance;
		lifesMax = lifes;
		playerMain = Players.getMain(playerId);
		catchBuilding(playerId);
		GameObject gameObject = (GameObject)UnityEngine.Object.Instantiate(ObjectCache.getCache("Prefabs/Buildings/Main/BuildingSelector") as GameObject, transform.position, Quaternion.identity);
		gameObject.transform.parent = App.barsPanel;
		gameObject.transform.localScale = Vector3.one * 0.07f;
		gameObject.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);
		float y = gameObject.transform.position.y + 0.5f;
		Vector3 position = gameObject.transform.position;
		float num = (position.y = y);
		Vector3 vector = (gameObject.transform.position = position);
		selector = ((BuildingSelector)gameObject.GetComponent(typeof(BuildingSelector))) as BuildingSelector;
		selector.init();
		selector.hide(imm: true);
		gameObject = null;
		updateLifes();
	}

	public virtual void showTurretWindow(GameObject castObject)
	{
		EventSendMessage eventSendMessage = ((EventSendMessage)GetComponent(typeof(EventSendMessage))) as EventSendMessage;
		if (eventSendMessage != null)
		{
			eventSendMessage.call(Vector3.zero);
		}
	}

	public virtual void startTurret(TurretInfo turretInfo)
	{
		initBuilding();
		LayerMask layerMask = this.gameObject.layer;
		LayerMask buildingsLayerMask = Players.getBuildingsLayerMask(playerId);
		Misc.setLayers(this.gameObject, buildingsLayerMask);
		this.gameObject.layer = layerMask;
		towerBranch = turretInfo.branch;
		towerLevel = turretInfo.level;
		materialChanger.initUnits(playerId, turretInfo);
		materialChanger.change(playerId);
		if (buildingType == BuildingType.Turret)
		{
			GameObject gameObject = null;
			gameObject = (GameObject)UnityEngine.Object.Instantiate(ObjectCache.getCache("Prefabs/Buildings/Turrets/TurretIcon") as GameObject, transform.position, Quaternion.Euler(-90f, 0f, 0f));
			gameObject.transform.parent = App.barsPanel3D;
			UnityEngine.Object.Destroy(((UIPanel)gameObject.GetComponent(typeof(UIPanel))) as UIPanel);
			gameObject.transform.position = transform.position + new Vector3(0f, 30f, 0f);
			gameObject.transform.localScale = Vector3.one;
			linker = ((LinkerTurretIcon)gameObject.GetComponent(typeof(LinkerTurretIcon))) as LinkerTurretIcon;
			linker.init();
			linker.setReceiver(this.gameObject);
			linker.setIcon(turretInfo.icon());
			linker.setLevel(turretInfo.level);
			linker.setPlayer(playerId);
			if (Tutorial.instance != null && turretInfo.villageMain.type == VillageType.Village)
			{
				linker.setReceiverTag("TutorialTurretIcon");
			}
			linker.show();
			gameObject = null;
		}
	}

	public virtual void catchBuilding(int playerId)
	{
		if (playerId != 0)
		{
			this.playerId = playerId;
			gameObject.layer = Players.getBuildingsLayerMask(this.playerId);
			if (materialChanger != null)
			{
				materialChanger.change(this.playerId);
			}
		}
	}

	private bool checkEnabled(UnitDataBranchItem unit)
	{
		UnitDataBranchType type = UnitDataBranchType.Unit;
		return (unit.isBought(type) && playerMain.resources.canSpent(Skills.getValue(playerId, "units.cost", unit.getCost(type)))) ? true : false;
	}

	public virtual bool checkTowerEnabled(UnitDataBranchItem unit)
	{
		UnitDataBranchType type = UnitDataBranchType.Tower;
		return (unit.isBought(type) && playerMain.resources.canSpent(Skills.getValue(playerId, "towers.cost", unit.getCost(type)))) ? true : false;
	}

	public virtual void OnLateLoad()
	{
		if (buildingType == BuildingType.Castle)
		{
			initBuilding();
		}
		if (trebuchet != null)
		{
			trebuchet.buildingMain = this;
		}
		GameObject gameObject = null;
		int num = 0;
		if (playerPanel != null)
		{
			spriteButtons = new UnitButton[buildingUnits.Length];
			BuildingUnit buildingUnit = null;
			UIGrid uIGrid = ((UIGrid)playerPanel.GetComponent(typeof(UIGrid))) as UIGrid;
			for (num = 0; num < buildingUnits.Length; num++)
			{
				buildingUnits[num].setUiIndex(num);
				buildingUnit = buildingUnits[num].getUnitData();
				gameObject = (GameObject)UnityEngine.Object.Instantiate(Resources.Load("Interface/Prefabs/PanelButton") as GameObject, Vector3.zero, Quaternion.identity);
				gameObject.transform.parent = playerPanel.transform;
				gameObject.name = "Button" + num;
				spriteButtons[num] = ((UnitButton)gameObject.GetComponent(typeof(UnitButton))) as UnitButton;
				if (spriteButtons[num] != null)
				{
					spriteButtons[num].index = num;
					spriteButtons[num].init(num, this, buildingUnits[num]);
					spriteButtons[num].setOpenCost(Skills.getValue(playerId, "units.cost", buildingUnit.upgradeCost.wood));
					spriteButtons[num].setCost(Skills.getValue(playerId, "units.cost", buildingUnit.cost.wood));
					spriteButtons[num].setIcon(buildingUnit.icon(playerId));
					if (num == 0)
					{
						spriteButtons[num].normal[0].button.gameObject.tag = "TutorialBuildUnit1";
					}
					if (num == 1)
					{
						spriteButtons[num].normal[0].button.gameObject.tag = "TutorialBuildUnit2";
					}
					spriteButtons[num].setProgress(getProgress(num));
					spriteButtons[num].setInactive();
				}
				gameObject.transform.localPosition = Vector3.zero;
				gameObject.transform.localRotation = Quaternion.identity;
				gameObject.transform.localScale = Vector3.one;
				if (!buildingUnits[num].isBought(UnitDataBranchType.Unit))
				{
					gameObject.SetActive(value: false);
				}
				gameObject = null;
			}
			uIGrid.Reposition();
			uIGrid.enabled = false;
			float y = NGUIMath.CalculateRelativeWidgetBounds(playerPanel.transform).size.y + 30f;
			Vector3 localPosition = playerMain.upgradesPanel.localPosition;
			float num2 = (localPosition.y = y);
			Vector3 vector = (playerMain.upgradesPanel.localPosition = localPosition);
			(((UIButtonMessage)playerMain.upgradesPanel.GetComponentInChildren(typeof(UIButtonMessage))) as UIButtonMessage).target = this.gameObject;
		}
		if (playerTowersPanel != null)
		{
			spriteTowersButtons = new GateButton[buildingTowers.Length];
			TurretInfo turretInfo = null;
			for (num = 0; num < buildingTowers.Length; num++)
			{
				buildingTowers[num].setUiIndex(num);
				turretInfo = buildingTowers[num].getTowerData();
				gameObject = (GameObject)UnityEngine.Object.Instantiate(Resources.Load("Interface/Prefabs/PanelButtonTower") as GameObject, Vector3.zero, Quaternion.identity);
				gameObject.transform.parent = playerTowersPanel.transform;
				UnityEngine.Object.Destroy(((UIPanel)gameObject.GetComponent(typeof(UIPanel))) as UIPanel);
				gameObject.name = "Button" + num;
				spriteTowersButtons[num] = ((GateButton)gameObject.GetComponent(typeof(GateButton))) as GateButton;
				if (spriteTowersButtons[num] != null)
				{
					(((ItemWindow)spriteTowersButtons[num].GetComponent(typeof(ItemWindow))) as ItemWindow).init();
					spriteTowersButtons[num].index = num;
					spriteTowersButtons[num].init(num, buildingTowers[num]);
					spriteTowersButtons[num].setCost(Skills.getValue(playerId, "towers.cost", turretInfo.cost.wood));
					spriteTowersButtons[num].setIcon(turretInfo.icon(playerId));
					spriteTowersButtons[num].setTitle(buildingTowers[num].title);
					spriteTowersButtons[num].setDescription(buildingTowers[num].text);
					spriteTowersButtons[num].setInactive();
					if (!buildingTowers[num].isBought(UnitDataBranchType.Tower))
					{
						spriteTowersButtons[num].lockBuild();
					}
					else
					{
						spriteTowersButtons[num].unlockBuild();
					}
				}
				gameObject.transform.localPosition = Vector3.zero;
				gameObject.transform.localRotation = Quaternion.identity;
				gameObject.transform.localScale = Vector3.one;
				gameObject = null;
			}
			ItemsWindow itemsWindow = ((ItemsWindow)playerTowersPanel.GetComponent(typeof(ItemsWindow))) as ItemsWindow;
			itemsWindow.buildingMain = this;
			itemsWindow.reinit();
			StartCoroutine_Auto(itemsWindow.hide(immediate: true));
		}
		started = true;
		forceCheckUpgradesPanel = true;
	}

	public virtual void OnLoadBegin()
	{
		if (fireEnter != null)
		{
			fireEnter.startColor = Players.getColor(playerId);
		}
	}

	public virtual void OnResourcesChange()
	{
		resourcesChanged = true;
	}

	public virtual void OnUnitDie(int ownerId, int killerId)
	{
		if (playerId == ownerId)
		{
			forceCheckUpgradesPanel = true;
		}
	}

	public virtual void resetBlink()
	{
		upgradesPanelStateShow = !upgradesPanelStateShow;
		refreshUpgradesPanelState();
	}

	public virtual void refreshUpgradesPanelState()
	{
		isNewUpgradesBlink = false;
		forceCheckUpgradesPanel = true;
		checkUpgrades();
		int i = 0;
		Component[] componentsInChildren = playerMain.upgradesPanel.GetComponentsInChildren(typeof(EmptyFlag1));
		for (int length = componentsInChildren.Length; i < length; i++)
		{
			(((UISprite)((EmptyFlag1)componentsInChildren[i]).GetComponent(typeof(UISprite))) as UISprite).enabled = false;
		}
		Bounds bounds = NGUIMath.CalculateRelativeWidgetBounds(playerPanel.transform);
		Transform transform = playerPanel.transform.parent.transform;
		Vector3 zero = Vector3.zero;
		Vector3 pos = new Vector3(0f, -50f, 0f);
		Vector3 localPosition = transform.localPosition;
		if (!(bounds.size.x > 300f))
		{
			if (!(bounds.size.x > 200f))
			{
				zero.x = 190f;
				pos.x = 0f;
			}
			else
			{
				zero.x = 90f;
				pos.x = -90f;
			}
		}
		else
		{
			pos.x = -90f;
		}
		if (!upgradesPanelStateShow)
		{
			zero.x = 200f;
			pos.x = 0f;
		}
		transform.localPosition = localPosition;
		TweenPosition.Begin(transform.gameObject, 1f, zero);
		TweenPosition.Begin(playerMain.resourcesPanelContainer.gameObject, 1f, zero);
		TweenPosition.Begin(playerMain.topPanel.gameObject, 1f, pos);
	}

	public virtual bool isSpecialMagicReady(int index)
	{
		return specialMagicReady[index];
	}

	public virtual bool isSpecialMagicUsed(int index)
	{
		return specialMagicUsed[index] > 0;
	}

	public virtual void Awake()
	{
		specialMagicReady = new bool[3];
		specialMagicValues = new float[3];
		specialMagicUsed = new int[3];
	}

	public virtual void Update()
	{
		if (!Application.isPlaying || buildingType == BuildingType.Turret || !started)
		{
			return;
		}
		updateProgress();
		int length = specialMagicValues.Length;
		for (int i = 0; i < length; i++)
		{
			if (!specialMagicReady[i] && specialMagicUsed[i] == 0)
			{
				specialMagicValues[i] += Time.deltaTime;
				if (!(specialMagicValues[i] <= specialMagicMaxValues[i]))
				{
					specialMagicValues[i] = specialMagicMaxValues[i];
				}
				if (activeGUI)
				{
					specialMagicSprites[i].fillAmount = 1f - specialMagicValues[i] / specialMagicMaxValues[i];
				}
				if (!(specialMagicValues[i] < specialMagicMaxValues[i]))
				{
					specialMagicReady[i] = true;
					if (activeGUI)
					{
						specialMagicSprites[i].fillAmount = 0f;
					}
				}
			}
			if (specialMagicReady[i] && specialMagicUsed[i] == 0 && activeGUI)
			{
				specialMagicSprites[i].fillAmount = 0f;
			}
		}
		if (playerId != 0 && activeGUI)
		{
			checkTimer();
			checkUpgrades();
		}
	}

	public virtual bool canOpenUnit(int wood)
	{
		return (playerMain.resources.wood >= wood) ? true : false;
	}

	public virtual void openUnit(int wood)
	{
		playerMain.resources.spent(wood, PlayerResources.ResourceType.Wood);
	}

	private void checkUpgrades()
	{
		playerMain.turretBuildWindowUpdate();
		playerMain.turretUpgradeWindowUpdate();
		playerMain.villageBuildWindowUpdate();
		if (!resourcesChanged && !forceCheckUpgradesPanel)
		{
			return;
		}
		resourcesChanged = false;
		int num = 0;
		BuildingUnit buildingUnit = null;
		for (num = 0; num < buildingUnits.Length; num++)
		{
			buildingUnits[num].setUiIndex(num);
			buildingUnit = buildingUnits[num].getUnitData();
			bool flag = true;
			if (!spriteButtons[num].isOpened())
			{
				flag = false;
			}
			if (!flag)
			{
				spriteButtons[num].setInactive();
				spriteButtons[num].unsetBranchLimit();
				spriteButtons[num].hideUpgrades();
				spriteButtons[num].setOpen(state: false);
				if (canOpenUnit(Skills.getValue(playerId, "units.cost", buildingUnit.upgradeCost.wood)))
				{
					spriteButtons[num].setOpenActive(state: true);
				}
				else
				{
					spriteButtons[num].setOpenActive(state: false);
				}
				spriteButtons[num].hideDowngrade();
				continue;
			}
			spriteButtons[num].setOpen(state: true);
			bool flag2 = false;
			if (GlobalUnitList.maxBranchLimit(buildingUnits[num], playerId))
			{
				flag2 = true;
			}
			bool flag3 = false;
			if (checkEnabled(buildingUnits[num]))
			{
				flag3 = true;
			}
			if (!flag2)
			{
				if (!flag3)
				{
					spriteButtons[num].setInactive();
				}
				else
				{
					spriteButtons[num].setActive();
				}
				spriteButtons[num].unsetBranchLimit();
			}
			else
			{
				spriteButtons[num].setInactive();
				spriteButtons[num].setBranchLimit();
			}
			if (upgradesPanelStateShow || forceCheckUpgradesPanel)
			{
				if (buildingUnits[num].canUpgrade(UnitDataBranchType.Unit, playerId))
				{
					bool[] array = new bool[buildingUnits[num].upgrade.nodes.Length];
					bool[] array2 = new bool[array.Length];
					int num2 = 0;
					if (!spriteButtons[num].upgradesInited())
					{
						int i = 0;
						UnitDataNode[] nodes = buildingUnits[num].upgrade.nodes;
						for (int length = nodes.Length; i < length; i++)
						{
							spriteButtons[num].startUpgrade(num2);
							spriteButtons[num].init(num2 + 1, this, (UnitDataBranchItem)nodes[i]);
							spriteButtons[num].setIcon(((UnitDataBranchItem)nodes[i]).getIconIndex(UnitDataBranchType.Unit));
							spriteButtons[num].setCost(buildingUnits[num].upgrade.cost[num2].wood);
							spriteButtons[num].endUpgrade();
							num2++;
						}
						spriteButtons[num].setUpgradesInited(num2);
					}
					num2 = 0;
					int j = 0;
					UnitDataNode[] nodes2 = buildingUnits[num].upgrade.nodes;
					for (int length2 = nodes2.Length; j < length2; j++)
					{
						if (buildingUnits[num].upgrade.can[num2] && playerMain.resources.canSpent(buildingUnits[num].upgrade.cost[num2]))
						{
							array[num2] = true;
						}
						else
						{
							array[num2] = false;
						}
						array2[num2] = false;
						if (!((UnitDataBranchItem)nodes2[j]).isBought(UnitDataBranchType.Unit))
						{
							array2[num2] = true;
						}
						num2++;
					}
					spriteButtons[num].setUpgradeStates(array, array2);
					if (spriteButtons[num].showUpgrades() && isNewUpgradesBlink)
					{
					}
				}
				else
				{
					spriteButtons[num].hideUpgrades();
				}
				forceCheckUpgradesPanel = false;
			}
			spriteButtons[num].startDowngrade(0);
			if (buildingUnits[num].canDowngrade)
			{
				if (!spriteButtons[num].downgradesInited())
				{
					UnitDataBranchItem prevNode = buildingUnits[num].getPrevNode();
					if (prevNode != null)
					{
						PlayerResources upgradeCost = buildingUnits[num].getUpgradeCost(UnitDataBranchType.Unit, inGame: true);
						spriteButtons[num].init(num, this, prevNode);
						spriteButtons[num].setIcon(prevNode.getIconIndex(UnitDataBranchType.Unit));
						spriteButtons[num].setCost(Mathf.RoundToInt((float)upgradeCost.wood / 2f));
					}
					spriteButtons[num].setDowngradesInited();
				}
				spriteButtons[num].showDowngrade();
			}
			else
			{
				spriteButtons[num].hideDowngrade();
			}
			spriteButtons[num].endDowngrade();
		}
	}

	public virtual bool checkUpgradeUnit(int wood)
	{
		return !upgradingUnit && ((playerMain.resources.wood >= wood) ? true : false);
	}

	public virtual void upgradeUnit(int buttonIndex, int wood, StorageBranch stBranch)
	{
		StartCoroutine(_upgradeUnit(buttonIndex, wood, stBranch));
	}

	private IEnumerator _upgradeUnit(int buttonIndex, int wood, StorageBranch stBranch)
	{
		return new _0024_upgradeUnit_00241442(buttonIndex, wood, stBranch, this).GetEnumerator();
	}

	public virtual PlayerResources getUpgradeCostUnitDo(StorageBranch stBranch)
	{
		return stBranch.branchItem.getUpgradeCost(UnitDataBranchType.Unit, inGame: true);
	}

	public virtual void upgradeUnitDo(int buttonIndex, int wood, StorageBranch stBranch)
	{
		upgradeUnitDo(buttonIndex, wood, stBranch.branchItem);
	}

	public virtual void upgradeUnitDo(int buttonIndex, int wood, UnitDataBranchItem branchItem)
	{
		PlayerResources upgradeCost = branchItem.getUpgradeCost(UnitDataBranchType.Unit, inGame: true);
		if (playerMain.resources.wood >= wood)
		{
			buildingUnits[buttonIndex] = branchItem;
			BuildingUnit unitData = branchItem.getUnitData();
			playerMain.resources.spent(wood, PlayerResources.ResourceType.Wood);
			GlobalEvents.OnResourcesSpent(playerId, Skills.getValue(playerId, "units.upgrade.cost", upgradeCost));
			GlobalEvents.OnUnitUpgrade(playerId, unitData);
			if (activeGUI && !RuntimeServices.EqualityOperator(spriteButtons, null) && spriteButtons[buttonIndex] != null)
			{
				StartCoroutine_Auto(spriteButtons[buttonIndex].updateNormal(buildingUnits[buttonIndex], unitData.icon(playerId)));
			}
		}
	}

	public virtual void buildUnit(string unitUID)
	{
		buildUnit(unitUID, 0, Vector3.zero);
	}

	public virtual void buildUnit(string unitUID, int roadId, Vector3 pos)
	{
		buildUnit(unitUID, roadId, pos, regen: false);
	}

	public virtual void buildUnit(string unitUID, int roadId, Vector3 pos, bool regen)
	{
		if (!(spawnPoint == null))
		{
			NSView.RPC(this as MonoBehaviour, new __BuildingMain_buildUnit_0024callable14_00241307_61__(buildUnitRPC).Method, NSTargets.All, NS.allocateViewID(), unitUID, roadId, pos, regen);
		}
	}

	public virtual void buildUnitWorker(string unitUID, VillageMain villageMain, Vector3 pos)
	{
		if (!(spawnPoint == null))
		{
			NSView.RPC(this as MonoBehaviour, new __BuildingMain_buildUnitWorker_0024callable15_00241315_61__(buildUnitWorkerRPC).Method, NSTargets.All, NS.allocateViewID(), unitUID, villageMain.NSView.getViewID(), pos, pos.z, false);
		}
	}

	[RPC]
	public virtual void buildUnitWorkerRPC(NetworkSolutionViewID viewID, string unitUID, NetworkSolutionViewID villageViewID, Vector3 pos, float z, bool regen)
	{
		pos.z = z;
		buildUnitRPC(viewID, unitUID, 0, pos, villageViewID, regen);
	}

	[RPC]
	public virtual void buildUnitRPC(NetworkSolutionViewID viewID, string unitUID, int roadId, Vector3 pos, bool regen)
	{
		buildUnitRPC(viewID, unitUID, roadId, pos, NS.allocateViewID(), regen);
	}

	private void buildUnitRPC(NetworkSolutionViewID viewID, string unitUID, int roadId, Vector3 pos, NetworkSolutionViewID villageViewID, bool regen)
	{
		BuildingUnit unit = GlobalUnitList.getUnit(unitUID);
		if (unit != null && unit.cost != null)
		{
			BuildingUnit buildingUnit = new BuildingUnit(unit);
			buildingUnit.cost = unit.cost;
			buildingUnit.cost.start();
			if (regen)
			{
				buildingUnit.health.regenerateCount = 0;
			}
			buildUnit(viewID, buildingUnit, Vector3.zero, roadId, pos, villageViewID);
		}
	}

	private void buildUnit(NetworkSolutionViewID viewID, BuildingUnit buildingUnit, Vector3 offset, int roadId, Vector3 pos, NetworkSolutionViewID villageViewID)
	{
		Vector3 vector = spawnPoint.position;
		if (pos != Vector3.zero)
		{
			vector = pos;
		}
		UnitCreator.createUnit(viewID, vector, offset, roadId, playerId, buildingUnit, villageViewID);
	}

	private void updateProgress()
	{
	}

	public virtual float getProgress(object i)
	{
		return currentProgress[RuntimeServices.UnboxInt32(i)] / 100f;
	}

	public virtual void unitCastWorker(Transform ownerTr, StorageUnit info, VillageMain villageMain)
	{
		buildUnitWorker(GlobalUnitList.convertToUID(info.branch, info.level), villageMain, ownerTr.position);
	}

	public virtual void unitCast(Transform ownerTr, StorageUnit info)
	{
		unitCast(ownerTr.position, info);
	}

	public virtual void unitCast(Vector3 position, StorageUnit info)
	{
		buildUnit(GlobalUnitList.convertToUID(info.branch, info.level), 0, position);
	}

	public virtual void unitCast(Vector3 position, StorageUnit info, float waitTime)
	{
		StartCoroutine(unitCastTimed(position, info, waitTime));
	}

	private IEnumerator unitCastTimed(Vector3 position, StorageUnit info, float waitTime)
	{
		return new _0024unitCastTimed_00241451(position, info, waitTime, this).GetEnumerator();
	}

	public virtual void unitBuildCast(Vector3 position, StorageBranch info)
	{
		UnitDataBranchItem branchItem = info.branchItem;
		BuildingUnit unitData = info.branchItem.unitData;
		if (playerMain.resources.canSpent(Skills.getValue(playerId, "units.cost", unitData.cost)))
		{
			playerMain.resources.spent(Skills.getValue(playerId, "units.cost", unitData.cost));
			GlobalEvents.OnResourcesSpent(playerId, Skills.getValue(playerId, "units.cost", unitData.cost));
			buildUnit(unitData.getUniqueId(), 0, position);
		}
	}

	public virtual IEnumerator addUnitList(GameObject obj)
	{
		return new _0024addUnitList_00241460(obj, this).GetEnumerator();
	}

	public virtual bool addUnitList(int branch, int level)
	{
		UnitDataBranchItem unitItemData = GlobalUnitList.getUnitItemData(branch, level);
		BuildingUnit unit = GlobalUnitList.getUnit(branch, level);
		int uiIndex = unitItemData.getUiIndex();
		int result;
		if (GlobalUnitList.maxBranchLimit(unitItemData, playerId))
		{
			result = 0;
		}
		else if (!playerMain.resources.canSpent(Skills.getValue(playerId, "units.cost", unit.cost)))
		{
			result = 0;
		}
		else if (list[uiIndex] > 0)
		{
			result = 0;
		}
		else
		{
			list[uiIndex]++;
			playerMain.resources.spent(Skills.getValue(playerId, "units.cost", unit.cost));
			GlobalEvents.OnResourcesSpent(playerId, Skills.getValue(playerId, "units.cost", unit.cost));
			GlobalUnitList.onUnitBuild(unitItemData, playerId);
			StartCoroutine(addUnitListEnd(uiIndex, unitItemData));
			result = 1;
		}
		return (byte)result != 0;
	}

	private IEnumerator addUnitListEnd(int unitIndex, UnitDataBranchItem uData)
	{
		return new _0024addUnitListEnd_00241466(unitIndex, uData, this).GetEnumerator();
	}

	public virtual bool isUnitInList(int branch, int level)
	{
		UnitDataBranchItem unitDataBranchItem = null;
		int num = 0;
		int result;
		while (true)
		{
			if (num < buildingUnits.Length)
			{
				unitDataBranchItem = buildingUnits[num];
				if (unitDataBranchItem.getBranch() == branch && unitDataBranchItem.getLevel() == level)
				{
					result = 1;
					break;
				}
				num++;
				continue;
			}
			result = 0;
			break;
		}
		return (byte)result != 0;
	}
}
